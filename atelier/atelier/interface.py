"""Interface Web locale : consulter, corriger et exporter les résultats.

Un serveur HTTP de la bibliothèque standard, qui n'écoute que sur la boucle
locale et n'appelle jamais le modèle : il lit les `resultat.json` déjà produits
par `atelier extraire` ou `atelier banc`, garde les décisions du correcteur
dans un `corrections.json` voisin, et exporte le résultat corrigé.

Défenses, parce qu'un serveur local reste joignable par n'importe quelle page
ouverte dans le navigateur : l'en-tête `Host` doit nommer la boucle locale (ce
qui défait le rebond DNS), et une écriture venue d'une autre origine est
refusée (ce qui défait la falsification de requête). Un résultat n'est servi que
s'il a été trouvé dans les dossiers donnés au lancement : l'adresse porte une
empreinte, jamais un chemin.
"""

from __future__ import annotations

import hashlib
import ipaddress
import json
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from atelier import corrections as corr
from atelier.domaine import charge_domaine
from atelier.schemas import erreurs, schema_resultat

TAILLE_MAX_FORMULAIRE = 64 * 1024
ORDRES = {"narratif": "ordre du récit", "historique": "ordre historique"}
FILTRES = {"tous": "tous", "alertes": "avec alertes", "non_dates": "sans date", "a_examiner": "non décidés"}
LIBELLES_DECISION = {"a_examiner": "à examiner", "valide": "validé", "rejete": "rejeté"}


def boucle_locale(hote: str) -> bool:
    if hote == "localhost":
        return True
    try:
        return ipaddress.ip_address(hote).is_loopback
    except ValueError:
        return False


class Introuvable(LookupError):
    """Une adresse qui ne désigne ni un résultat du catalogue ni un de ses événements."""


class Catalogue:
    """Les résultats trouvés sous les dossiers donnés, par empreinte de chemin."""

    def __init__(self, dossiers: list[Path], racines_documents: list[Path]) -> None:
        self.dossiers = [d.resolve() for d in dossiers]
        self.racines = racines_documents

    def resultats(self) -> dict[str, Path]:
        trouves = {}
        for dossier in self.dossiers:
            for chemin in sorted(dossier.rglob("resultat.json")):
                trouves[hashlib.sha256(str(chemin.resolve()).encode()).hexdigest()[:12]] = chemin.resolve()
        return trouves

    def charge(self, identifiant: str) -> tuple[Path, dict]:
        chemin = self.resultats().get(identifiant)
        if chemin is None:
            raise Introuvable(identifiant)
        return chemin.parent, json.loads(chemin.read_text(encoding="utf-8"))


def categories(resultat: dict) -> list[str]:
    try:
        return list(charge_domaine(resultat["domaine"]["nom"]).categories)
    except (OSError, ValueError):
        # Domaine introuvable ici : on s'en tient aux catégories que le résultat emploie.
        return sorted({e["categorie"] for e in resultat["evenements"]})


def types_entite(resultat: dict) -> list[str]:
    try:
        return list(charge_domaine(resultat["domaine"]["nom"]).types_entite)
    except (OSError, ValueError):
        return sorted({n["type"] for n in resultat["entites"]})


def ecarts_au_schema(resultat: dict) -> list[str]:
    """Écarts au schéma actuel du domaine : un résultat d'une version antérieure en a."""
    try:
        domaine = charge_domaine(resultat["domaine"]["nom"])
    except (OSError, ValueError):
        return []
    return erreurs(schema_resultat(domaine), resultat)


def export(resultat: dict, dossier: Path, racines: list[Path]) -> dict:
    """Le résultat corrigé, revérifié contre le schéma de son domaine.

    Seuls les écarts que la correction ajoute sont refusés : un résultat
    produit avant un changement de schéma — les `alias` d'entité sont du
    8 novembre 2026 — reste corrigeable, et garde ses écarts d'origine.
    """
    texte, _ = corr.texte_verifie(resultat, racines)
    corrige = corr.applique(resultat, corr.charge(dossier, resultat), texte)
    d_origine = set(ecarts_au_schema(resultat))
    nouveaux = [e for e in ecarts_au_schema(corrige) if e not in d_origine]
    if nouveaux:
        raise ValueError("la correction rend le résultat non conforme au schéma : " + " ; ".join(nouveaux[:5]))
    return corrige


# --- Rendu ------------------------------------------------------------------

STYLE = """
:root{--fond:#fbfaf7;--texte:#1d1b18;--doux:#6b655c;--trait:#e2ddd4;--carte:#fff;--accent:#7a3e12;
--alerte:#9a3412;--alerte-fond:#fff3e8;--ok:#166534;--ok-fond:#ecfdf3;--rejet:#991b1b;--rejet-fond:#fef2f2;--marque:#fde68a}
@media (prefers-color-scheme:dark){:root{--fond:#161513;--texte:#ece8e1;--doux:#a39d93;--trait:#34312c;--carte:#1f1d1a;
--accent:#e0a36b;--alerte:#fdba74;--alerte-fond:#2b1d12;--ok:#86efac;--ok-fond:#12261a;--rejet:#fca5a5;--rejet-fond:#2a1414;--marque:#6b5310}}
*{box-sizing:border-box}body{margin:0;background:var(--fond);color:var(--texte);font:15px/1.5 system-ui,sans-serif}
main{max-width:980px;margin:0 auto;padding:16px}main.large{max-width:none}a{color:var(--accent)}h1{font-size:1.4rem;margin:.2em 0}
h2{font-size:1.1rem;margin-top:2em;border-bottom:1px solid var(--trait)}.doux{color:var(--doux)}
table{border-collapse:collapse;width:100%}td,th{padding:4px 8px;border-bottom:1px solid var(--trait);text-align:left;vertical-align:top}
.ev{background:var(--carte);border:1px solid var(--trait);border-radius:8px;padding:12px;margin:12px 0}
.ev.valide{border-left:4px solid var(--ok)}.ev.rejete{border-left:4px solid var(--rejet);opacity:.75}
.tete{display:flex;gap:8px;flex-wrap:wrap;align-items:baseline}.id{font-family:monospace;color:var(--doux)}
.date{font-weight:600}.cat{font-size:.85em;padding:1px 6px;border-radius:4px;background:var(--trait)}
blockquote{margin:8px 0;padding:6px 10px;border-left:3px solid var(--trait);color:var(--doux);white-space:pre-wrap}
mark{background:var(--marque);color:inherit}.alertes{margin:6px 0;padding:6px 10px 6px 26px;background:var(--alerte-fond);color:var(--alerte);border-radius:6px}
form.corr{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:6px;margin-top:8px}
form.corr .large{grid-column:1/-1}details{margin-top:8px}summary{cursor:pointer;color:var(--accent)}
fieldset{border:1px solid var(--trait);border-radius:6px;margin:6px 0;padding:6px}textarea{font:inherit;width:100%;
background:var(--fond);color:var(--texte);border:1px solid var(--trait);border-radius:4px}
.ev.scinde{border-left:4px solid var(--accent)}.partie{margin:8px 0 8px 12px}form.ligne{display:flex;gap:4px;flex-wrap:wrap}
form.ligne>*{width:auto;flex:1 1 120px}
.deux{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px;align-items:start}
.texte{position:sticky;top:0;height:100vh;overflow:auto;padding:12px 16px;background:var(--carte);border-left:1px solid var(--trait);white-space:pre-wrap;line-height:1.6;scroll-behavior:smooth}
.texte mark{background:none;border-bottom:2px solid var(--marque);cursor:pointer}
.texte mark.actif{background:var(--marque);outline:2px solid var(--accent)}
[data-cible].actif{box-shadow:0 0 0 2px var(--accent)}
.vers{font-size:.85em}
@media (max-width:1100px){.deux{grid-template-columns:1fr}.texte{position:static;height:auto;max-height:60vh}}input,select,button{font:inherit;padding:4px 6px;width:100%;
background:var(--fond);color:var(--texte);border:1px solid var(--trait);border-radius:4px}
button{cursor:pointer;background:var(--accent);color:var(--fond);border:0}.barre{display:flex;gap:12px;flex-wrap:wrap;margin:8px 0}
.erreur{background:var(--rejet-fond);color:var(--rejet);padding:8px;border-radius:6px}
"""


def page(titre: str, corps: str, large: bool = False) -> str:
    script = '<script src="/atelier.js" defer></script>' if large else ""
    return (
        f'<!doctype html><html lang="fr"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{escape(titre)}</title><style>{STYLE}</style>{script}</head>"
        f"<body><main{' class=large' if large else ''}>{corps}</main></body></html>"
    )


# Le texte suit la lecture : l'événement en haut de la liste amène son passage
# au tiers du panneau et le surligne ; un clic sur un événement ou sur un
# passage fait de même. Sans script, les liens « dans le texte » y mènent.
SCRIPT = """
(() => {
  const panneau = document.querySelector(".texte");
  if (!panneau) return;
  const cartes = [...document.querySelectorAll("[data-cible]")];
  let actif = null;
  const marques = (id) => panneau.querySelectorAll(`mark[data-ev~="${CSS.escape(id)}"]`);
  function montre(id) {
    if (id === actif) return;
    if (actif) {
      marques(actif).forEach((m) => m.classList.remove("actif"));
      cartes.filter((c) => c.dataset.cible === actif).forEach((c) => c.classList.remove("actif"));
    }
    actif = id;
    cartes.filter((c) => c.dataset.cible === id).forEach((c) => c.classList.add("actif"));
    const ms = marques(id);
    ms.forEach((m) => m.classList.add("actif"));
    if (ms.length) panneau.scrollTo({ top: ms[0].offsetTop - panneau.clientHeight / 3, behavior: "smooth" });
  }
  let prevu = false;
  function suit() {
    prevu = false;
    const seuil = innerHeight * 0.3;
    const carte = cartes.find((c) => c.getBoundingClientRect().bottom > seuil);
    if (carte) montre(carte.dataset.cible);
  }
  addEventListener("scroll", () => { if (!prevu) { prevu = true; requestAnimationFrame(suit); } }, { passive: true });
  cartes.forEach((c) => c.addEventListener("click", (e) => {
    if (!e.target.closest("form, details, a")) montre(c.dataset.cible);
  }));
  panneau.addEventListener("click", (e) => {
    const m = e.target.closest("mark[data-ev]");
    if (!m) return;
    const id = m.dataset.ev.split(" ")[0];
    const carte = cartes.find((c) => c.dataset.cible === id);
    if (carte) carte.scrollIntoView({ behavior: "smooth", block: "start" });
    montre(id);
  });
  suit();
})();
"""


def texte_annote(texte: str, evenements: list[dict]) -> str:
    """Le document entier, chaque passage cité marqué des événements qui le citent.

    Deux citations peuvent se recouvrir : le texte est découpé à chaque borne,
    et chaque morceau porte la liste des événements qui le couvrent. Le début
    de la première citation d'un événement porte l'ancre `t-<id>`.
    """
    bornes = {0, len(texte)}
    couvertures = []
    for e in evenements:
        for rang, p in enumerate(e["provenances"]):
            if 0 <= p["debut"] < p["fin"] <= len(texte):
                bornes |= {p["debut"], p["fin"]}
                couvertures.append((p["debut"], p["fin"], e["id"], rang == 0))
    ancres: dict[int, list[str]] = {}
    for debut, _, ident, premiere in couvertures:
        if premiere:
            ancres.setdefault(debut, []).append(ident)
    morceaux = []
    points = sorted(bornes)
    for a, b in zip(points, points[1:], strict=False):
        morceau = escape(texte[a:b])
        ids = list(dict.fromkeys(i for d, f, i, _ in couvertures if d <= a and b <= f))
        morceaux.append("".join(f"<span id='t-{i}'></span>" for i in ancres.get(a, [])))
        morceaux.append(f"<mark data-ev='{' '.join(ids)}'>{morceau}</mark>" if ids else morceau)
    return "".join(morceaux)


def page_index(catalogue: Catalogue) -> str:
    lignes = []
    for identifiant, chemin in catalogue.resultats().items():
        # `rglob` ramasse tout fichier de ce nom : un seul mal formé ne doit pas
        # emporter la liste entière.
        try:
            resultat = json.loads(chemin.read_text(encoding="utf-8"))
            nb = len(corr.charge(chemin.parent, resultat)["evenements"])
            ligne = (
                f'<tr><td><a href="/resultat/{identifiant}">{escape(resultat["document"]["chemin"])}</a>'
                f'<div class="doux">{escape(str(chemin.parent))}</div></td>'
                f"<td>{escape(resultat['domaine']['version'])}<div class='doux'>"
                f"{escape(resultat['modele']['empreinte_consigne'])}</div></td>"
                f"<td>{len(resultat['evenements'])}</td><td>{len(resultat['entites'])}</td><td>{nb}</td></tr>"
            )
        except (OSError, ValueError, KeyError, TypeError) as erreur:
            ligne = f"<tr><td colspan=5>{escape(str(chemin))} : illisible ({escape(repr(erreur))})</td></tr>"
        lignes.append(ligne)
    dossiers = "".join(f"<li>{escape(str(d))}</li>" for d in catalogue.dossiers)
    tableau = (
        "<table><tr><th>Document</th><th>Domaine · consigne</th><th>Événements</th><th>Entités</th>"
        f"<th>Corrections</th></tr>{''.join(lignes)}</table>"
        if lignes
        else "<p>Aucun <code>resultat.json</code> sous ces dossiers.</p>"
    )
    return page(
        "Atelier — résultats",
        f"<h1>Résultats d'extraction</h1><p class='doux'>Lus sous :</p><ul>{dossiers}</ul>{tableau}",
    )


def _passage(texte: str, debut: int, fin: int) -> str:
    avant = texte.rfind("\n\n", 0, debut)
    apres = texte.find("\n\n", fin)
    a, b = (avant + 2 if avant >= 0 else 0), (apres if apres >= 0 else len(texte))
    return f"{escape(texte[a:debut])}<mark>{escape(texte[debut:fin])}</mark>{escape(texte[fin:b])}"


def _evenement(
    e: dict,
    entree: dict | None,
    cats: list[str],
    texte: str | None,
    identifiant: str,
    ajoutees: list[str],
    parties: list[dict] | None = None,
) -> str:
    entree = entree or {"decision": "a_examiner"}
    decision = entree["decision"]
    categorie = entree.get("categorie", e["categorie"])
    description = entree.get("description", e["description"])
    iso = entree["date_iso"] if "date_iso" in entree else e["date"]["iso"]
    p = e["provenances"][0]
    source = (
        f"<blockquote>{_passage(texte, p['debut'], p['fin'])}</blockquote>"
        if texte is not None
        else f"<blockquote>{escape(e['citation'])}</blockquote>"
    )
    alertes = e["alertes"] + ([f"incertitude déclarée : {e['incertitude']}"] if e["incertitude"] else [])
    # Ce que le code dit de la correction elle-même, et qui partira dans l'export.
    bloc_ajoutees = (
        "<ul class='alertes'><li><b>À l'export, après correction :</b></li>"
        + "".join(f"<li>{escape(a)}</li>" for a in ajoutees)
        + "</ul>"
        if ajoutees
        else ""
    )
    bloc_alertes = (
        "<ul class='alertes'>" + "".join(f"<li>{escape(a)}</li>" for a in alertes) + "</ul>" if alertes else ""
    )
    # Une catégorie d'une version antérieure du domaine reste proposée : sans
    # elle, aucune option ne serait choisie, et enregistrer une simple note
    # enverrait la première de la liste, donc recatégoriserait en silence.
    proposees = cats if categorie in cats else [*cats, categorie]
    options_cat = "".join(f"<option{' selected' if c == categorie else ''}>{escape(c)}</option>" for c in proposees)
    options_dec = "".join(
        f"<option value='{d}'{' selected' if d == decision else ''}>{escape(libelle)}</option>"
        for d, libelle in LIBELLES_DECISION.items()
    )
    entites = ", ".join(escape(n) for n in e["entites"]) or "—"
    tete = (
        f"<div class='tete'><span class='id'>{e['id']}</span>"
        f"<span class='date'>{escape(e['date']['iso'] or 'sans date')}</span>"
        f"<span class='cat'>{escape(e['categorie'])}</span><span>{escape(e['description'])}</span></div>"
        f"{source}{bloc_alertes}<div class='doux'>Entités : {entites} · position {p['debut']}–{p['fin']}"
        f"{' · ' + str(len(e['provenances'])) + ' provenances' if len(e['provenances']) > 1 else ''}</div>"
    )
    action = f"/resultat/{identifiant}/evenement/{e['id']}"
    vers = f" · <a class='vers' href='#t-{e['id']}'>dans le texte</a>" if texte is not None else ""
    tete = tete[: tete.rindex("</div>")] + vers + "</div>"
    if parties is not None:
        # Scindé : l'événement d'origine ne compte plus, ses parties le remplacent.
        return (
            f"<article class='ev scinde' id='{e['id']}'>{tete}<p><b>Scindé à la main en {len(parties)} parties :</b></p>"
            + "".join(_partie(x) for x in parties)
            + f"<form method='post' action='{action}/scinder'><input type='hidden' name='annuler' value='1'>"
            f"<button>Annuler la scission</button></form></article>"
        )
    return (
        f"<article class='ev {decision}' id='{e['id']}' data-cible='{e['id']}'>{tete}{bloc_ajoutees}"
        f"<form class='corr' method='post' action='{action}'>"
        f"<label>Décision<select name='decision'>{options_dec}</select></label>"
        f"<label>Catégorie<select name='categorie'>{options_cat}</select></label>"
        f"<label>Date ISO<input name='date_iso' value='{escape(iso or '')}' placeholder='vide : sans date'></label>"
        f"<label class='large'>Description<input name='description' value='{escape(description)}'></label>"
        f"<label class='large'>Note<input name='note' value='{escape(entree.get('note', ''))}'></label>"
        f"<button>Enregistrer</button></form>{_form_scission(e, cats, action)}</article>"
    )


def _options(valeurs: list[str], choisie: str | None, vide: str | None = None) -> str:
    debut = f"<option value=''>{escape(vide)}</option>" if vide is not None else ""
    return debut + "".join(
        f"<option value='{escape(v)}'{' selected' if v == choisie else ''}>{escape(v)}</option>" for v in valeurs
    )


def _partie(e: dict) -> str:
    """Un événement tiré d'une saisie, tel que l'export le portera."""
    alertes = "".join(f"<li>{escape(a)}</li>" for a in e["alertes"])
    return (
        f"<div class='partie' id='{e['id']}' data-cible='{e['id']}'><div class='tete'><span class='id'>{e['id']}</span>"
        f"<span class='date'>{escape(e['date']['iso'] or 'sans date')}</span>"
        f"<span class='cat'>{escape(e['categorie'])}</span><span>{escape(e['description'])}</span></div>"
        f"<blockquote>{escape(e['citation'])}</blockquote><ul class='alertes'>{alertes}</ul>"
        f"<div class='doux'>Entités : {', '.join(escape(n) for n in e['entites']) or '—'}</div></div>"
    )


def _ajout_brut(identifiant: str, element: dict) -> str:
    """Un ajout tel que saisi, quand le code n'a pas pu le revérifier."""
    return (
        f"<div class='partie' id='{identifiant}'><div class='tete'><span class='id'>{identifiant}</span>"
        f"<span class='date'>{escape(element.get('date_iso') or 'sans date')}</span>"
        f"<span class='cat'>{escape(element.get('categorie', ''))}</span>"
        f"<span>{escape(element.get('description', ''))}</span></div>"
        f"<blockquote>{escape(element.get('citation', ''))}</blockquote>"
        "<ul class='alertes'><li>non revérifié : l'export est bloqué</li></ul></div>"
    )


def _champs_evenement(cats: list[str], categorie: str | None, suffixe: str = "", entites: str = "") -> str:
    vide = "catégorie d'origine" if suffixe else None
    return (
        f"<label class='large'>Citation exacte du texte<textarea name='citation{suffixe}' rows='2'></textarea></label>"
        f"<label class='large'>Description<input name='description{suffixe}'></label>"
        f"<label>Catégorie<select name='categorie{suffixe}'>{_options(cats, categorie, vide)}</select></label>"
        f"<label>Date ISO<input name='date_iso{suffixe}' placeholder='vide : sans date'></label>"
        f"<label>Entités (virgules)<input name='entites{suffixe}' value='{escape(entites)}'></label>"
    )


def _form_scission(e: dict, cats: list[str], action: str) -> str:
    """Formulaire replié : des parties qui citent chacune le paragraphe de l'événement."""
    entites = ", ".join(e["entites"])
    parties = "".join(
        f"<fieldset class='corr'><legend>Partie {rang}</legend>"
        f"{_champs_evenement(cats, None, f'_{rang}', entites)}</fieldset>"
        for rang in range(1, corr.PARTIES_MAX + 1)
    )
    return (
        "<details><summary>Scinder cet événement fondu</summary>"
        "<p class='doux'>Chaque partie cite un passage du même paragraphe. Les parties laissées vides sont "
        "ignorées ; il en faut deux au moins.</p>"
        f"<form class='corr' method='post' action='{action}/scinder'>{parties}"
        "<label class='large'>Note<input name='note'></label><button>Scinder</button></form></details>"
    )


def _entite(n: dict, entree: dict | None, types: list[str], resultat: dict, identifiant: str) -> str:
    entree = entree or {"decision": "a_examiner"}
    decision = entree["decision"]
    type_ = entree.get("type", n["type"])
    proposes = types if type_ in types else [*types, type_]
    cibles = [m["id"] for m in resultat["entites"] if m["id"] != n["id"]]
    noms = {m["id"]: m["nom"] for m in resultat["entites"]}
    options_fusion = "<option value=''>—</option>" + "".join(
        f"<option value='{c}'{' selected' if c == entree.get('fusion_vers') else ''}>{c} · {escape(noms[c])}</option>"
        for c in cibles
    )
    options_dec = "".join(
        f"<option value='{d}'{' selected' if d == decision else ''}>{escape(libelle)}</option>"
        for d, libelle in LIBELLES_DECISION.items()
    )
    changes = [f"→ {entree['nom']}"] if "nom" in entree else []
    changes += [f"→ {entree['type']}"] if "type" in entree else []
    changes += [f"→ fondue dans {entree['fusion_vers']}"] if entree.get("fusion_vers") else []
    changes += ["→ rejetée"] if decision == "rejete" else []
    etat = " " + " ".join(changes) if changes else ""
    return (
        f"<tr id='{n['id']}' class='{decision}'><td class='id'>{escape(n['id'])}</td><td>{escape(n['nom'])}"
        f"<span class='doux'>{escape(etat)}</span></td><td>{escape(n['type'])}</td>"
        f"<td>{escape(', '.join(n.get('alias', [])))}</td><td>{len(n['provenances'])}</td><td>"
        f"<details><summary>Corriger</summary><form class='corr' method='post' "
        f"action='/resultat/{identifiant}/entite/{n['id']}'>"
        f"<label>Décision<select name='decision'>{options_dec}</select></label>"
        f"<label>Type<select name='type'>{_options(proposes, type_)}</select></label>"
        f"<label class='large'>Nom (écrit dans le document)<input name='nom' "
        f"value='{escape(entree.get('nom', n['nom']))}'></label>"
        f"<label class='large'>Fondre dans<select name='fusion_vers'>{options_fusion}</select></label>"
        f"<label class='large'>Note<input name='note' value='{escape(entree.get('note', ''))}'></label>"
        f"<button>Enregistrer</button></form></details></td></tr>"
    )


def page_resultat(catalogue: Catalogue, identifiant: str, requete: dict, erreur: str | None = None) -> str:
    dossier, resultat = catalogue.charge(identifiant)
    corrections = corr.charge(dossier, resultat)
    texte, origine = corr.texte_verifie(resultat, catalogue.racines)
    ecarts = ecarts_au_schema(resultat)
    cats = categories(resultat)
    evenements = {e["id"]: e for e in resultat["evenements"]}
    # Seules les valeurs connues sont reprises dans la page : le reste de la
    # requête n'y est jamais réécrit.
    ordre = requete.get("ordre", ["narratif"])[0]
    ordre = ordre if ordre in ORDRES else "narratif"
    filtre = requete.get("filtre", ["tous"])[0]
    filtre = filtre if filtre in FILTRES else "tous"
    chrono = resultat["chronologie"]
    ids = chrono["ordre_historique"] + chrono["non_dates"] if ordre == "historique" else chrono["ordre_narratif"]
    decisions = {i: c["decision"] for i, c in corrections["evenements"].items()}
    garder = {
        "tous": lambda e: True,
        "alertes": lambda e: bool(e["alertes"] or e["incertitude"]),
        "non_dates": lambda e: not e["date"]["iso"],
        "a_examiner": lambda e: decisions.get(e["id"], "a_examiner") == "a_examiner",
    }[filtre]
    choisis = [evenements[i] for i in ids if garder(evenements[i])]
    modele = resultat["modele"]
    raisonnement = modele["parametres"].get("chat_template_kwargs")
    entete = (
        f"<p><a href='/'>← tous les résultats</a></p><h1>{escape(resultat['document']['chemin'])}</h1>"
        f"<p class='doux'>Domaine {escape(resultat['domaine']['nom'])} {escape(resultat['domaine']['version'])}"
        f" · consigne <code>{escape(modele['empreinte_consigne'])}</code> · modèle {escape(modele['nom'])}"
        f" · température {escape(str(modele['parametres'].get('temperature')))}"
        f" · gabarit {escape(json.dumps(raisonnement, ensure_ascii=False))}"
        f" · atelier {escape(resultat['atelier'])}<br>Texte : {escape(origine)}</p>"
        + (
            f"<p class='erreur'>Produit par une version antérieure de l'atelier : {len(ecarts)} écarts au schéma "
            f"actuel du domaine (premier : {escape(ecarts[0])}). L'export les garde et refuse d'en ajouter.</p>"
            if ecarts
            else ""
        )
        + f"<p>{len(evenements)} événements, {len(resultat['entites'])} entités, {len(resultat['rejets'])} rejets, "
        f"{len(corrections['evenements'])} décisions du correcteur "
        f"({sum(d == 'rejete' for d in decisions.values())} rejets, "
        f"{sum(d == 'valide' for d in decisions.values())} validations).</p>"
    )
    liens_ordre = " · ".join(
        f"<a href='?ordre={o}&amp;filtre={filtre}'>{'<b>' + lib + '</b>' if o == ordre else lib}</a>"
        for o, lib in ORDRES.items()
    )
    liens_filtre = " · ".join(
        f"<a href='?ordre={ordre}&amp;filtre={f}'>{'<b>' + lib + '</b>' if f == filtre else lib}</a>"
        for f, lib in FILTRES.items()
    )
    barre = (
        f"<div class='barre'><span>{liens_ordre}</span><span>{liens_filtre}</span></div>"
        f"<div class='barre'><a href='/resultat/{identifiant}/resultat.corrige.json'>Exporter le JSON corrigé</a>"
        f"<a href='/resultat/{identifiant}/frise.csv'>Exporter la frise (CSV)</a>"
        f"<form method='post' action='/resultat/{identifiant}/exporter' style='display:inline'>"
        f"<button>Écrire les exports dans le dossier du résultat</button></form></div>"
    )
    try:
        corrige = corr.applique(resultat, corrections, texte)
    except ValueError as defaut:
        # Le correcteur doit voir la page pour défaire ce qui bloque l'export.
        corrige = None
        erreur = f"{erreur} — " if erreur else ""
        erreur += f"l'export est bloqué : {defaut}"
    bloc_erreur = f"<p class='erreur'>{escape(erreur)}</p>" if erreur else ""
    apres = {e["id"]: e for e in corrige["evenements"]} if corrige else {}
    scindes = corrections["scissions"]
    corps_ev = "".join(
        _evenement(
            e,
            corrections["evenements"].get(e["id"]),
            cats,
            texte,
            identifiant,
            apres[e["id"]]["alertes"][len(e["alertes"]) :] if e["id"] in apres else [],
            [apres[i] for i in apres if i[:-1] == e["id"]] if e["id"] in scindes else None,
        )
        for e in choisis
    )
    # Un ajout reste affiché, et retirable, même quand l'export est bloqué : le
    # correcteur doit pouvoir défaire ce qui le bloque.
    ajouts = "".join(
        (_partie(apres[i]) if i in apres else _ajout_brut(i, a))
        + f"<form method='post' action='/resultat/{identifiant}/ajout/{i}/retirer'><button>Retirer {i}</button></form>"
        for i, a in corrections["ajouts"].items()
    )
    form_ajout = (
        "<details><summary>Ajouter un événement omis</summary>"
        "<p class='doux'>La citation doit se trouver telle quelle dans le document, une seule fois ; les entités "
        "doivent être écrites dans son paragraphe.</p>"
        f"<form class='corr' method='post' action='/resultat/{identifiant}/ajout'>{_champs_evenement(cats, None)}"
        "<label class='large'>Note<input name='note'></label><button>Ajouter</button></form></details>"
    )
    types = types_entite(resultat)
    entites = "".join(
        _entite(n, corrections["entites"].get(n["id"]), types, resultat, identifiant) for n in resultat["entites"]
    )
    rejets = "".join(
        f"<tr><td>{r['segment']}</td><td>{escape(r['nature'])}</td><td>{escape(r['motif'])}</td>"
        f"<td>{escape((r['element'] or {}).get('description') or (r['element'] or {}).get('nom') or '')}</td></tr>"
        for r in resultat["rejets"]
    )
    manques = "".join(f"<li>(segment {m['segment']}) {escape(m['texte'])}</li>" for m in resultat["manques"])
    liste = (
        f"<h2>Événements ({len(choisis)} affichés)</h2>{corps_ev or '<p>Aucun.</p>'}"
        + f"<h2 id='ajouts'>Événements ajoutés à la main ({len(corrections['ajouts'])})</h2>{ajouts}{form_ajout}"
        + "<h2 id='entites'>Entités</h2><table><tr><th></th><th>Nom</th><th>Type</th><th>Noms courts rattachés</th>"
        + f"<th>Mentions</th><th>Correction</th></tr>{entites}</table>"
        + "<h2>Rejets du code</h2><table><tr><th>Segment</th><th>Nature</th><th>Motif</th><th>Élément</th></tr>"
        + f"{rejets}</table>"
        + (f"<h2>Informations absentes signalées</h2><ul>{manques}</ul>" if manques else "")
    )
    if texte is not None:
        # Les événements du modèle, rejetés compris puisqu'ils restent dans la
        # liste, et ceux que le correcteur a saisis.
        cites = resultat["evenements"] + [e for i, e in apres.items() if i not in evenements]
        liste = (
            f"<div class='deux'><div>{liste}</div>"
            f"<div class='texte' aria-label='Texte du document'>{texte_annote(texte, cites)}</div></div>"
        )
    return page(
        f"Atelier — {resultat['document']['chemin']}",
        entete + bloc_erreur + barre + liste,
        large=texte is not None,
    )


# --- Serveur ------------------------------------------------------------------


def gestionnaire(catalogue: Catalogue) -> type[BaseHTTPRequestHandler]:
    class Gestionnaire(BaseHTTPRequestHandler):
        server_version = "atelier"

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002 — signature imposée
            pass

        def _envoie(self, code: int, corps: str, type_contenu: str = "text/html; charset=utf-8", extra=None) -> None:
            donnees = corps.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", type_contenu)
            self.send_header("Content-Length", str(len(donnees)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; style-src 'unsafe-inline'; script-src 'self'; form-action 'self'",
            )
            for cle, valeur in (extra or {}).items():
                self.send_header(cle, valeur)
            self.end_headers()
            self.wfile.write(donnees)

        def _hote_admis(self) -> bool:
            hote = urlsplit("//" + (self.headers.get("Host") or "")).hostname or ""
            return boucle_locale(hote)

        def _origine_admise(self) -> bool:
            origine = self.headers.get("Origin")
            if origine is None:
                return True
            return origine != "null" and urlsplit(origine).netloc == self.headers.get("Host")

        def _route(self) -> tuple[list[str], dict]:
            morceaux = urlsplit(self.path)
            return [m for m in morceaux.path.split("/") if m], parse_qs(morceaux.query)

        def do_GET(self) -> None:
            if not self._hote_admis():
                return self._envoie(421, "Hôte refusé : l'interface ne répond qu'à la boucle locale.", "text/plain")
            chemin, requete = self._route()
            try:
                if chemin == ["atelier.js"]:
                    return self._envoie(200, SCRIPT, "text/javascript; charset=utf-8")
                if not chemin:
                    return self._envoie(200, page_index(catalogue))
                if chemin[0] == "resultat" and len(chemin) == 2:
                    return self._envoie(200, page_resultat(catalogue, chemin[1], requete))
                if chemin[0] == "resultat" and len(chemin) == 3:
                    dossier, resultat = catalogue.charge(chemin[1])
                    corrige = export(resultat, dossier, catalogue.racines)
                    if chemin[2] == "resultat.corrige.json":
                        corps = json.dumps(corrige, ensure_ascii=False, indent=2) + "\n"
                        return self._envoie(200, corps, "application/json; charset=utf-8", _piece(chemin[2]))
                    if chemin[2] == "frise.csv":
                        return self._envoie(200, corr.frise_csv(corrige), "text/csv; charset=utf-8", _piece(chemin[2]))
            except Introuvable:
                pass
            except ValueError as erreur:
                return self._envoie(409, str(erreur), "text/plain; charset=utf-8")
            self._envoie(404, "Introuvable.", "text/plain; charset=utf-8")

        def do_POST(self) -> None:
            if not self._hote_admis():
                return self._envoie(421, "Hôte refusé : l'interface ne répond qu'à la boucle locale.", "text/plain")
            if not self._origine_admise():
                return self._envoie(403, "Origine refusée.", "text/plain; charset=utf-8")
            try:
                longueur = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                longueur = -1
            if longueur < 0:
                return self._envoie(400, "Longueur de requête invalide.", "text/plain; charset=utf-8")
            if longueur > TAILLE_MAX_FORMULAIRE:
                return self._envoie(413, "Formulaire trop long.", "text/plain; charset=utf-8")
            try:
                corps = self.rfile.read(longueur).decode("utf-8")
            except UnicodeDecodeError:
                return self._envoie(400, "Formulaire illisible : UTF-8 attendu.", "text/plain; charset=utf-8")
            # Les champs vides sont gardés : vider la date d'un événement, c'est le dire sans date.
            saisie = {c: v[0] for c, v in parse_qs(corps, keep_blank_values=True).items()}
            chemin, _ = self._route()
            try:
                if len(chemin) < 3 or chemin[0] != "resultat":
                    raise Introuvable(self.path)
                dossier, resultat = catalogue.charge(chemin[1])
                corrections = corr.charge(dossier, resultat)
                texte, _ = corr.texte_verifie(resultat, catalogue.racines)
                ancre = _modifie(corrections, resultat, texte, chemin[2:], saisie)
                if ancre is not None:
                    corr.enregistre(dossier, corrections)
                    return self._envoie(303, "", extra={"Location": f"/resultat/{chemin[1]}#{ancre}"})
                if chemin[2:] == ["exporter"]:
                    corrige = export(resultat, dossier, catalogue.racines)
                    (dossier / "resultat.corrige.json").write_text(
                        json.dumps(corrige, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                    )
                    (dossier / "frise.csv").write_text(corr.frise_csv(corrige), encoding="utf-8")
                    return self._envoie(303, "", extra={"Location": f"/resultat/{chemin[1]}"})
            except Introuvable:
                pass
            except Refus as refus:
                return self._envoie(422, page_resultat(catalogue, chemin[1], {}, str(refus)))
            except ValueError as erreur:
                return self._envoie(409, str(erreur), "text/plain; charset=utf-8")
            self._envoie(404, "Introuvable.", "text/plain; charset=utf-8")

    return Gestionnaire


class Refus(ValueError):
    """Une saisie du correcteur que le code refuse : la page la redit avec le motif."""


def _modifie(corrections: dict, resultat: dict, texte: str | None, route: list[str], saisie: dict) -> str | None:
    """Applique la correction que désigne la route ; rend l'ancre où revenir, None si la route est inconnue."""
    try:
        match route:
            case ["evenement", ident]:
                corr.decide(corrections, resultat, categories(resultat), ident, saisie)
                return ident
            case ["evenement", ident, "scinder"]:
                if saisie.get("annuler"):
                    corr.annule_scission(corrections, ident)
                else:
                    corr.scinde(corrections, resultat, categories(resultat), ident, saisie, texte)
                return ident
            case ["ajout"]:
                return corr.ajoute(corrections, categories(resultat), saisie, texte)
            case ["ajout", ident, "retirer"]:
                corr.retire_ajout(corrections, ident)
                return "ajouts"
            case ["entite", ident]:
                corr.decide_entite(corrections, resultat, types_entite(resultat), ident, saisie, texte)
                return ident
    except KeyError as erreur:
        raise Introuvable(str(erreur)) from erreur
    except ValueError as erreur:
        raise Refus(f"{'/'.join(route)} non enregistré : {erreur}") from erreur
    return None


def _piece(nom: str) -> dict:
    return {"Content-Disposition": f'attachment; filename="{nom}"'}


def serveur(
    dossiers: list[Path], racines: list[Path], hote: str = "127.0.0.1", port: int = 8765
) -> ThreadingHTTPServer:
    """Le serveur, prêt à tourner. Refuse toute adresse hors de la boucle locale."""
    if not boucle_locale(hote):
        raise ValueError(f"L'interface n'écoute que sur la boucle locale, pas sur {hote}.")
    return ThreadingHTTPServer((hote, port), gestionnaire(Catalogue(dossiers, racines)))
