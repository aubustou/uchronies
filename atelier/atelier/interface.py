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
main{max-width:980px;margin:0 auto;padding:16px}a{color:var(--accent)}h1{font-size:1.4rem;margin:.2em 0}
h2{font-size:1.1rem;margin-top:2em;border-bottom:1px solid var(--trait)}.doux{color:var(--doux)}
table{border-collapse:collapse;width:100%}td,th{padding:4px 8px;border-bottom:1px solid var(--trait);text-align:left;vertical-align:top}
.ev{background:var(--carte);border:1px solid var(--trait);border-radius:8px;padding:12px;margin:12px 0}
.ev.valide{border-left:4px solid var(--ok)}.ev.rejete{border-left:4px solid var(--rejet);opacity:.75}
.tete{display:flex;gap:8px;flex-wrap:wrap;align-items:baseline}.id{font-family:monospace;color:var(--doux)}
.date{font-weight:600}.cat{font-size:.85em;padding:1px 6px;border-radius:4px;background:var(--trait)}
blockquote{margin:8px 0;padding:6px 10px;border-left:3px solid var(--trait);color:var(--doux);white-space:pre-wrap}
mark{background:var(--marque);color:inherit}.alertes{margin:6px 0;padding:6px 10px 6px 26px;background:var(--alerte-fond);color:var(--alerte);border-radius:6px}
form.corr{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:6px;margin-top:8px}
form.corr .large{grid-column:1/-1}input,select,button{font:inherit;padding:4px 6px;width:100%;
background:var(--fond);color:var(--texte);border:1px solid var(--trait);border-radius:4px}
button{cursor:pointer;background:var(--accent);color:var(--fond);border:0}.barre{display:flex;gap:12px;flex-wrap:wrap;margin:8px 0}
.erreur{background:var(--rejet-fond);color:var(--rejet);padding:8px;border-radius:6px}
"""


def page(titre: str, corps: str) -> str:
    return (
        f'<!doctype html><html lang="fr"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{escape(titre)}</title><style>{STYLE}</style></head><body><main>{corps}</main></body></html>"
    )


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
    e: dict, entree: dict | None, cats: list[str], texte: str | None, identifiant: str, ajoutees: list[str]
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
    return (
        f"<article class='ev {decision}' id='{e['id']}'><div class='tete'><span class='id'>{e['id']}</span>"
        f"<span class='date'>{escape(e['date']['iso'] or 'sans date')}</span>"
        f"<span class='cat'>{escape(e['categorie'])}</span><span>{escape(e['description'])}</span></div>"
        f"{source}{bloc_alertes}{bloc_ajoutees}<div class='doux'>Entités : {entites} · position {p['debut']}–{p['fin']}"
        f"{' · ' + str(len(e['provenances'])) + ' provenances' if len(e['provenances']) > 1 else ''}</div>"
        f"<form class='corr' method='post' action='/resultat/{identifiant}/evenement/{e['id']}'>"
        f"<label>Décision<select name='decision'>{options_dec}</select></label>"
        f"<label>Catégorie<select name='categorie'>{options_cat}</select></label>"
        f"<label>Date ISO<input name='date_iso' value='{escape(iso or '')}' placeholder='vide : sans date'></label>"
        f"<label class='large'>Description<input name='description' value='{escape(description)}'></label>"
        f"<label class='large'>Note<input name='note' value='{escape(entree.get('note', ''))}'></label>"
        f"<button>Enregistrer</button></form></article>"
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
    bloc_erreur = f"<p class='erreur'>{escape(erreur)}</p>" if erreur else ""
    apres = {e["id"]: e["alertes"] for e in corr.applique(resultat, corrections, texte)["evenements"]}
    corps_ev = "".join(
        _evenement(
            e,
            corrections["evenements"].get(e["id"]),
            cats,
            texte,
            identifiant,
            apres.get(e["id"], [])[len(e["alertes"]) :],
        )
        for e in choisis
    )
    entites = "".join(
        f"<tr><td class='id'>{escape(n['id'])}</td><td>{escape(n['nom'])}</td><td>{escape(n['type'])}</td>"
        f"<td>{escape(', '.join(n.get('alias', [])))}</td><td>{len(n['provenances'])}</td></tr>"
        for n in resultat["entites"]
    )
    rejets = "".join(
        f"<tr><td>{r['segment']}</td><td>{escape(r['nature'])}</td><td>{escape(r['motif'])}</td>"
        f"<td>{escape((r['element'] or {}).get('description') or (r['element'] or {}).get('nom') or '')}</td></tr>"
        for r in resultat["rejets"]
    )
    manques = "".join(f"<li>(segment {m['segment']}) {escape(m['texte'])}</li>" for m in resultat["manques"])
    return page(
        f"Atelier — {resultat['document']['chemin']}",
        entete
        + bloc_erreur
        + barre
        + f"<h2>Événements ({len(choisis)} affichés)</h2>{corps_ev or '<p>Aucun.</p>'}"
        + "<h2>Entités</h2><table><tr><th></th><th>Nom</th><th>Type</th><th>Noms courts rattachés</th>"
        + f"<th>Mentions</th></tr>{entites}</table>"
        + "<h2>Rejets du code</h2><table><tr><th>Segment</th><th>Nature</th><th>Motif</th><th>Élément</th></tr>"
        + f"{rejets}</table>"
        + (f"<h2>Informations absentes signalées</h2><ul>{manques}</ul>" if manques else ""),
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
                "Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'"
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
            saisie = {c: v[0] for c, v in parse_qs(corps).items()}
            chemin, _ = self._route()
            try:
                if len(chemin) < 3 or chemin[0] != "resultat":
                    raise Introuvable(self.path)
                dossier, resultat = catalogue.charge(chemin[1])
                if chemin[2:3] == ["evenement"] and len(chemin) == 4:
                    corrections = corr.charge(dossier, resultat)
                    try:
                        corr.decide(corrections, resultat, categories(resultat), chemin[3], saisie)
                    except KeyError as erreur:
                        raise Introuvable(chemin[3]) from erreur
                    except ValueError as erreur:
                        corps = page_resultat(catalogue, chemin[1], {}, f"{chemin[3]} non enregistré : {erreur}")
                        return self._envoie(422, corps)
                    corr.enregistre(dossier, corrections)
                    return self._envoie(303, "", extra={"Location": f"/resultat/{chemin[1]}#{chemin[3]}"})
                if chemin[2:] == ["exporter"]:
                    corrige = export(resultat, dossier, catalogue.racines)
                    (dossier / "resultat.corrige.json").write_text(
                        json.dumps(corrige, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                    )
                    (dossier / "frise.csv").write_text(corr.frise_csv(corrige), encoding="utf-8")
                    return self._envoie(303, "", extra={"Location": f"/resultat/{chemin[1]}"})
            except Introuvable:
                pass
            except ValueError as erreur:
                return self._envoie(409, str(erreur), "text/plain; charset=utf-8")
            self._envoie(404, "Introuvable.", "text/plain; charset=utf-8")

    return Gestionnaire


def _piece(nom: str) -> dict:
    return {"Content-Disposition": f'attachment; filename="{nom}"'}


def serveur(
    dossiers: list[Path], racines: list[Path], hote: str = "127.0.0.1", port: int = 8765
) -> ThreadingHTTPServer:
    """Le serveur, prêt à tourner. Refuse toute adresse hors de la boucle locale."""
    if not boucle_locale(hote):
        raise ValueError(f"L'interface n'écoute que sur la boucle locale, pas sur {hote}.")
    return ThreadingHTTPServer((hote, port), gestionnaire(Catalogue(dossiers, racines)))
