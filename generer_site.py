#!/usr/bin/env python3
"""Génère un site statique à partir des fiches et des scénarios d'uchronies.

Le site n'a aucune dépendance externe : il suffit d'avoir Python 3.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "scenarios_par_classe"
DEFAULT_OUTPUT = ROOT / "site_uchronies"
SCENARIO_FILENAMES = ("scenario.md", "scenario-complet.md", "developpement.md")
SOURCES_FILENAME = "sources.md"
JAQUETTES_DEFAUT_DIR = ROOT / "assets" / "jaquettes-defaut"
CARTE_MONDE_SOURCE = ROOT / "donnees" / "ne_110m_land.geojson"
URL_DEPOT = "https://gitlab.com/aubustou-group/uchronies"
URL_SITE_DEFAUT = "https://aubustou-group.gitlab.io/uchronies"
MOTIF_SCENARIO_VARIE = re.compile(r"scenario-(\d+)\.md$")
CHAMPS_REQUIS_FICHE = frozenset({"numero", "titre", "resume", "date_divergence"})
CHAMPS_FICHE = CHAMPS_REQUIS_FICHE | {"source_idee", "premisse_complete", "lieux_divergence"}


@dataclass
class ScenarioDeveloppe:
    etiquette: str
    contenu: str


@dataclass
class LieuDivergence:
    """Lieu géographique associé au point de divergence."""

    nom: str
    latitude: float
    longitude: float


@dataclass
class Uchronie:
    identifiant: str
    slug: str
    titre: str
    classe: str
    dossier: Path
    resume: str
    date_divergence: str
    source_idee: str
    annee_divergence: int
    premisse_complete: str | None
    lieux_divergence: list[LieuDivergence]
    scenarios: list[ScenarioDeveloppe]
    sources: str | None
    jaquette: Path | None


def trouve_scenarios(dossier: Path) -> list[ScenarioDeveloppe]:
    """Retourne le scénario principal et ses variantes numérotées."""
    resultat = []
    for nom in SCENARIO_FILENAMES:
        chemin = dossier / nom
        if chemin.is_file():
            resultat.append(ScenarioDeveloppe("Scénario 1", chemin.read_text(encoding="utf-8")))
            break
    variantes = []
    for chemin in dossier.glob("scenario-*.md"):
        correspondance = MOTIF_SCENARIO_VARIE.fullmatch(chemin.name)
        if correspondance:
            variantes.append((int(correspondance.group(1)), chemin))
    for numero, chemin in sorted(variantes):
        resultat.append(ScenarioDeveloppe(f"Scénario {numero}", chemin.read_text(encoding="utf-8")))
    return resultat


def lit_fiche(dossier: Path) -> dict[str, object]:
    """Lit le sous-ensemble volontairement simple de YAML utilisé par fiche.yaml.

    Les valeurs sont encodées sous forme de chaînes JSON, qui sont aussi des
    scalaires YAML valides. Le générateur reste donc sans dépendance externe.
    """
    fiche = dossier / "fiche.yaml"
    if not fiche.is_file():
        return {}
    valeurs: dict[str, object] = {}
    for ligne in fiche.read_text(encoding="utf-8").splitlines():
        if not ligne.strip() or ligne.lstrip().startswith("#") or ":" not in ligne:
            continue
        cle, valeur = ligne.split(":", 1)
        try:
            valeurs[cle.strip()] = json.loads(valeur.strip())
        except json.JSONDecodeError as erreur:
            raise ValueError(f"{fiche}: valeur YAML invalide pour {cle!r}") from erreur
    return valeurs


def valeur_texte(metadata: dict[str, object], champ: str, fiche: Path) -> str:
    """Retourne un champ texte de fiche en produisant une erreur explicite sinon."""
    valeur = metadata.get(champ)
    if not isinstance(valeur, str):
        raise ValueError(f"{fiche}: {champ} doit être une chaîne JSON.")
    return valeur


def lit_lieux_divergence(metadata: dict[str, object], fiche: Path) -> list[LieuDivergence]:
    """Valide et charge la liste optionnelle de lieux géolocalisés."""
    lieux = metadata.get("lieux_divergence", [])
    if not isinstance(lieux, list):
        raise ValueError(f"{fiche}: lieux_divergence doit être une liste JSON.")

    resultat = []
    for index, lieu in enumerate(lieux, start=1):
        if not isinstance(lieu, dict):
            raise ValueError(f"{fiche}: lieux_divergence[{index}] doit être un objet JSON.")
        champs_inattendus = set(lieu) - {"nom", "latitude", "longitude"}
        if champs_inattendus:
            raise ValueError(
                f"{fiche}: lieux_divergence[{index}] contient des champ(s) inconnu(s) : "
                f"{', '.join(sorted(champs_inattendus))}"
            )
        nom = lieu.get("nom")
        latitude = lieu.get("latitude")
        longitude = lieu.get("longitude")
        if not isinstance(nom, str) or not nom.strip():
            raise ValueError(f"{fiche}: lieux_divergence[{index}].nom doit être une chaîne non vide.")
        if isinstance(latitude, bool) or not isinstance(latitude, (int, float)) or not -90 <= latitude <= 90:
            raise ValueError(f"{fiche}: lieux_divergence[{index}].latitude doit être comprise entre -90 et 90.")
        if isinstance(longitude, bool) or not isinstance(longitude, (int, float)) or not -180 <= longitude <= 180:
            raise ValueError(f"{fiche}: lieux_divergence[{index}].longitude doit être comprise entre -180 et 180.")
        resultat.append(LieuDivergence(nom.strip(), float(latitude), float(longitude)))
    return resultat


def verifie_fiche(metadata: dict[str, object], fiche: Path) -> None:
    """Vérifie les règles décrites par schemas/fiche.schema.json."""
    champs_manquants = CHAMPS_REQUIS_FICHE - metadata.keys()
    if champs_manquants:
        raise ValueError(f"{fiche}: champ(s) requis manquant(s) : {', '.join(sorted(champs_manquants))}")
    champs_inattendus = set(metadata) - CHAMPS_FICHE
    if champs_inattendus:
        raise ValueError(f"{fiche}: champ(s) inconnu(s) : {', '.join(sorted(champs_inattendus))}")

    for champ in CHAMPS_REQUIS_FICHE | {"source_idee", "premisse_complete"}:
        if champ in metadata and not valeur_texte(metadata, champ, fiche).strip():
            raise ValueError(f"{fiche}: {champ} ne doit pas être vide.")
    if not re.fullmatch(r"\d+", valeur_texte(metadata, "numero", fiche)):
        raise ValueError(f"{fiche}: numero ne doit contenir que des chiffres.")
    annee_de_date_divergence(valeur_texte(metadata, "date_divergence", fiche), fiche)
    lit_lieux_divergence(metadata, fiche)


def annee_de_date_divergence(date: str, fiche: Path) -> int:
    """Extrait l'année d'une date ISO, y compris pour les années avant J.-C."""
    correspondance = re.fullmatch(r"(-?\d{1,4})(?:-\d{2}(?:-\d{2})?)?", date)
    if not correspondance:
        raise ValueError(
            f"{fiche}: date_divergence doit être une année ou une date ISO "
            "(par exemple 1789, 1914-07-31 ou -0052)."
        )
    return int(correspondance.group(1))


def charge_uchronies() -> list[Uchronie]:
    if not SOURCE_DIR.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {SOURCE_DIR}")

    resultat = []
    for fiche_path in sorted(SOURCE_DIR.glob("*/*/fiche.yaml")):
        metadata = lit_fiche(fiche_path.parent)
        verifie_fiche(metadata, fiche_path)
        titre = valeur_texte(metadata, "titre", fiche_path)
        classe_dossier = fiche_path.parent.parent
        classe = re.sub(r"^\d+\s*-\s*", "", classe_dossier.name)
        identifiant = valeur_texte(metadata, "numero", fiche_path)
        classe_id_match = re.match(r"(\d+)", classe_dossier.name)
        classe_id = classe_id_match.group(1) if classe_id_match else "00"
        scenarios = trouve_scenarios(fiche_path.parent)
        resultat.append(
            Uchronie(
                identifiant=identifiant,
                slug=f"{classe_id}-{identifiant}",
                titre=titre,
                classe=classe,
                dossier=fiche_path.parent,
                resume=valeur_texte(metadata, "resume", fiche_path),
                date_divergence=valeur_texte(metadata, "date_divergence", fiche_path),
                source_idee=valeur_texte(metadata, "source_idee", fiche_path)
                if "source_idee" in metadata
                else "moi",
                annee_divergence=annee_de_date_divergence(valeur_texte(metadata, "date_divergence", fiche_path), fiche_path),
                premisse_complete=valeur_texte(metadata, "premisse_complete", fiche_path)
                if "premisse_complete" in metadata
                else None,
                lieux_divergence=lit_lieux_divergence(metadata, fiche_path),
                scenarios=scenarios,
                sources=(fiche_path.parent / SOURCES_FILENAME).read_text(encoding="utf-8")
                if (fiche_path.parent / SOURCES_FILENAME).is_file()
                else None,
                jaquette=prochaine_jaquette(fiche_path.parent, int(classe_id)) if scenarios else None,
            )
        )
    return resultat


def prochaine_jaquette(dossier: Path, classe_id: int) -> Path | None:
    """Choisit une jaquette dediee ou le modele partage de sa periode."""
    jaquette_dediee = dossier / "jaquette.png"
    if jaquette_dediee.is_file():
        return jaquette_dediee
    if classe_id <= 6:
        modele = "historique"
    elif classe_id <= 8:
        modele = "guerre"
    elif classe_id <= 12 or classe_id == 15:
        modele = "contemporain"
    else:
        modele = "metahistoire"
    jaquette_defaut = JAQUETTES_DEFAUT_DIR / f"{modele}.png"
    return jaquette_defaut if jaquette_defaut.is_file() else None


def charge_classes() -> list[str]:
    """Retourne les classes dans l'ordre de leurs dossiers, y compris les vides."""
    if not SOURCE_DIR.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {SOURCE_DIR}")
    return [
        re.sub(r"^\d+\s*-\s*", "", dossier.name)
        for dossier in sorted(dossier for dossier in SOURCE_DIR.iterdir() if dossier.is_dir())
    ]


def markdown_en_ligne_vers_html(texte: str) -> str:
    """Rend les éléments Markdown utilisables au sein d'une ligne."""
    contenu = html.escape(texte)
    contenu = re.sub(
        r"\[([^\]]+)\]\((https?://[^\s)]+)\)",
        r'<a href="\2" rel="noopener noreferrer" target="_blank">\1</a>',
        contenu,
    )
    contenu = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", contenu)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", contenu)


def markdown_vers_html(markdown: str) -> str:
    """Rendu volontairement léger pour les scénarios Markdown usuels."""
    sortie: list[str] = []
    dans_liste = False
    dans_code = False
    for ligne in markdown.splitlines():
        if ligne.startswith("```"):
            if dans_liste:
                sortie.append("</ul>")
                dans_liste = False
            sortie.append("</code></pre>" if dans_code else "<pre><code>")
            dans_code = not dans_code
            continue
        if dans_code:
            sortie.append(html.escape(ligne) + "\n")
            continue
        if not ligne.strip():
            if dans_liste:
                sortie.append("</ul>")
                dans_liste = False
            continue
        contenu = markdown_en_ligne_vers_html(ligne.strip())
        if ligne.startswith("### "):
            sortie.append(f"<h3>{contenu[4:]}</h3>")
        elif ligne.startswith("## "):
            sortie.append(f"<h2>{contenu[3:]}</h2>")
        elif ligne.startswith("# "):
            sortie.append(f"<h1>{contenu[2:]}</h1>")
        elif re.match(r"^[-*] ", ligne):
            if not dans_liste:
                sortie.append("<ul>")
                dans_liste = True
            sortie.append(f"<li>{contenu[2:]}</li>")
        elif ligne.startswith("> "):
            sortie.append(f"<blockquote>{markdown_en_ligne_vers_html(ligne.strip()[2:])}</blockquote>")
        elif ligne.startswith("---"):
            sortie.append("<hr>")
        else:
            sortie.append(f"<p>{contenu}</p>")
    if dans_liste:
        sortie.append("</ul>")
    if dans_code:
        sortie.append("</code></pre>")
    return "\n".join(sortie)


def lieux_divergence_vers_html(lieux: list[LieuDivergence]) -> str:
    """Rend des liens vers les coordonnées pour préparer une future carte."""
    if not lieux:
        return ""
    elements = []
    for lieu in lieux:
        url = (
            "https://www.openstreetmap.org/?mlat="
            f"{lieu.latitude:.6f}&mlon={lieu.longitude:.6f}#map=12/"
            f"{lieu.latitude:.6f}/{lieu.longitude:.6f}"
        )
        elements.append(
            f'<li><a href="{url}" rel="noopener noreferrer" target="_blank">'
            f"{html.escape(lieu.nom)}</a> "
            f'<span class="coordonnees">({lieu.latitude:.4f}, {lieu.longitude:.4f})</span></li>'
        )
    return f'<section class="lieux-divergence"><h2>Lieux de divergence</h2><ul>{"".join(elements)}</ul></section>'


def fond_mappemonde_vers_svg() -> str:
    """Projette les contours Natural Earth dans un SVG équirectangulaire."""
    donnees = json.loads(CARTE_MONDE_SOURCE.read_text(encoding="utf-8"))
    contours = []
    for entite in donnees["features"]:
        for polygone in entite["geometry"]["coordinates"]:
            points = [
                f"{(longitude + 180) / 360 * 1000:.2f},{(90 - latitude) / 180 * 500:.2f}"
                for longitude, latitude in polygone
            ]
            chemin = " L".join(points)
            contours.append(f'<path class="terre" d="M{chemin}Z" />')
    return f'''<svg class="fond-mappemonde" viewBox="0 0 1000 500" aria-hidden="true" focusable="false">
<path class="graticule" d="M0 125h1000M0 250h1000M0 375h1000M250 0v500M500 0v500M750 0v500" />
{''.join(contours)}</svg>'''


def mappemonde_vers_html(uchronies: list[Uchronie]) -> str:
    """Rend une projection mondiale et les repères géographiques des scénarios."""
    fond = fond_mappemonde_vers_svg()
    decalages = ((0, 0), (8, 0), (-8, 0), (0, 8), (0, -8), (6, 6), (-6, 6), (6, -6), (-6, -6))
    occurrences: dict[tuple[float, float], int] = {}
    reperes = []
    for uchronie in uchronies:
        for lieu in uchronie.lieux_divergence:
            cle = (lieu.latitude, lieu.longitude)
            position = occurrences.get(cle, 0)
            occurrences[cle] = position + 1
            decalage_x, decalage_y = decalages[position % len(decalages)]
            longitude = (lieu.longitude + 180) / 360 * 100
            latitude = (90 - lieu.latitude) / 180 * 100
            recherche = html.escape(f"{uchronie.titre} {uchronie.resume} {lieu.nom}", quote=True)
            etiquette = html.escape(f"{uchronie.titre} — {lieu.nom}", quote=True)
            reperes.append(
                f'<a class="repere-carte" href="scenarios/{uchronie.slug}.html" '
                f'data-annee-divergence="{uchronie.annee_divergence}" '
                f'data-disponible="{str(bool(uchronie.scenarios)).lower()}" '
                f'data-recherche="{recherche}" aria-label="{etiquette}" '
                f'style="left:{longitude:.4f}%;top:{latitude:.4f}%;--decalage-x:{decalage_x}px;--decalage-y:{decalage_y}px"></a>'
            )
    nombre_scenarios = len({uchronie.identifiant for uchronie in uchronies if uchronie.lieux_divergence})
    return f"""<section class=\"mappemonde\" aria-labelledby=\"titre-mappemonde\"><h2 id=\"titre-mappemonde\">Mappemonde des divergences</h2><p>{nombre_scenarios} scénarios géolocalisés ; chaque point ouvre sa fiche. La frise ci-dessous filtre aussi la carte. Contours : <a href=\"https://www.naturalearthdata.com/\" rel=\"noopener noreferrer\" target=\"_blank\">Natural Earth</a> (domaine public).</p><div class=\"mappemonde-cadre\">{fond}<div class=\"reperes-carte\">{''.join(reperes)}</div></div></section>"""


def scenarios_vers_html(scenarios: list[ScenarioDeveloppe], slug: str) -> str:
    """Rend une ou plusieurs versions d'un scénario, avec onglets si besoin."""
    if not scenarios:
        return "<p>Ce scénario n’a pas encore été rédigé. Ajoutez un fichier <code>scenario.md</code> dans son dossier, puis relancez le générateur.</p>"
    if len(scenarios) == 1:
        return markdown_vers_html(scenarios[0].contenu)

    onglets = []
    contenus = []
    for index, scenario in enumerate(scenarios, start=1):
        identifiant_onglet = f"onglet-{slug}-{index}"
        identifiant_contenu = f"contenu-{slug}-{index}"
        actif = index == 1
        selection = "true" if actif else "false"
        masque = "" if actif else " hidden"
        onglets.append(
            f"<button class=\"onglet-scenario\" id=\"{identifiant_onglet}\" type=\"button\" "
            f"role=\"tab\" aria-selected=\"{selection}\" aria-controls=\"{identifiant_contenu}\" "
            f"tabindex=\"{'0' if actif else '-1'}\">{html.escape(scenario.etiquette)}</button>"
        )
        contenus.append(
            f"<div class=\"scenario-version\" id=\"{identifiant_contenu}\" role=\"tabpanel\" "
            f"aria-labelledby=\"{identifiant_onglet}\"{masque}>{markdown_vers_html(scenario.contenu)}</div>"
        )
    return (
        f"<div class=\"onglets-scenarios\" role=\"tablist\" aria-label=\"Versions du scénario\">{''.join(onglets)}</div>"
        f"{''.join(contenus)}"
    )


def url_site() -> str:
    """Retourne l'URL publique, y compris pour une instance GitLab personnalisée."""
    return os.environ.get("CI_PAGES_URL", URL_SITE_DEFAUT).rstrip("/")


def page_html(
    titre: str,
    contenu: str,
    description: str,
    chemin_public: str,
    image_partage: str | None = None,
    prefixe: str = "",
    version_assets: str = "",
) -> str:
    """Construit une page avec les métadonnées nécessaires à son partage."""
    suffixe_assets = f"?v={version_assets}" if version_assets else ""
    titre_complet = f"{titre} — Uchronies"
    url_publique = f"{url_site()}/{chemin_public.lstrip('/')}"
    image_html = (
        f'<meta property="og:image" content="{html.escape(image_partage, quote=True)}">'
        f'<meta name="twitter:card" content="summary_large_image">'
        f'<meta name="twitter:image" content="{html.escape(image_partage, quote=True)}">'
        if image_partage
        else '<meta name="twitter:card" content="summary">'
    )
    return f"""<!doctype html>
<html lang=\"fr\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
<title>{html.escape(titre_complet)}</title><meta name=\"description\" content=\"{html.escape(description, quote=True)}\"><link rel=\"canonical\" href=\"{html.escape(url_publique, quote=True)}\"><meta property=\"og:type\" content=\"website\"><meta property=\"og:locale\" content=\"fr_FR\"><meta property=\"og:site_name\" content=\"Uchronies françaises\"><meta property=\"og:title\" content=\"{html.escape(titre_complet, quote=True)}\"><meta property=\"og:description\" content=\"{html.escape(description, quote=True)}\"><meta property=\"og:url\" content=\"{html.escape(url_publique, quote=True)}\">{image_html}<meta name=\"twitter:title\" content=\"{html.escape(titre_complet, quote=True)}\"><meta name=\"twitter:description\" content=\"{html.escape(description, quote=True)}\"><script>try{{if(localStorage.getItem('theme')==='clair')document.documentElement.dataset.theme='clair';}}catch{{}}</script><link rel=\"stylesheet\" href=\"{prefixe}assets/style.css{suffixe_assets}\"></head>
<body><header><a class=\"marque\" href=\"{prefixe}index.html\">Uchronies françaises</a><span>Atlas de divergences historiques</span><button class=\"theme-toggle\" type=\"button\" aria-pressed=\"false\">Passer au mode clair</button></header>
<main>{contenu}</main><footer>Site généré depuis les dossiers de scénarios. <a href=\"{URL_DEPOT}\" rel=\"noopener noreferrer\" target=\"_blank\">Voir le dépôt sur GitLab</a>.</footer><script src="{prefixe}assets/app.js{suffixe_assets}"></script></body></html>"""


def ecrit_ressources(sortie: Path) -> str:
    assets = sortie / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    (assets / "style.css").write_text(
        """:root { color-scheme:dark; --fond:#10131a; --panneau:#1b2130; --texte:#edf0f6; --doux:#adb7ca; --accent:#e7ba63; --bordure:#30394b; --bordure-forte:#596782; --champ:#151a25; --filtre-actif:#4b3c1e; --filtre-texte:#fff2cf; --code:#090c12; }
:root[data-theme="clair"] { color-scheme:light; --fond:#f7f3eb; --panneau:#fffdf8; --texte:#27241f; --doux:#625d54; --accent:#8a5a17; --bordure:#d8d0c2; --bordure-forte:#a89b8a; --champ:#fffdf8; --filtre-actif:#f2dfbb; --filtre-texte:#45300e; --code:#f0ece4; }
* { box-sizing:border-box; } body { margin:0; background:var(--fond); color:var(--texte); font:16px/1.55 system-ui,sans-serif; }
[hidden] { display:none !important; }
header, main, footer { max-width:1180px; margin:auto; padding-left:24px; padding-right:24px; } header { padding-top:28px; padding-bottom:25px; display:flex; gap:20px; align-items:baseline; border-bottom:1px solid var(--bordure); } .marque { color:var(--accent); font:700 1.35rem Georgia,serif; text-decoration:none; } header span, footer { color:var(--doux); } .theme-toggle { margin-left:auto; background:transparent; color:var(--texte); border:1px solid var(--bordure-forte); border-radius:7px; padding:8px 11px; cursor:pointer; font:600 .85rem system-ui,sans-serif; white-space:nowrap; } .theme-toggle:hover { border-color:var(--accent); } main { padding-top:38px; padding-bottom:54px; } h1,h2,h3 { font-family:Georgia,serif; line-height:1.2; } h1 { font-size:clamp(2rem,4vw,3.5rem); max-width:900px; } .intro { color:var(--doux); max-width:760px; font-size:1.08rem; } .outils { display:flex; gap:12px; align-items:center; margin:20px 0 30px; } #recherche { flex:1; min-width:0; border:1px solid var(--bordure-forte); border-radius:8px; background:var(--champ); color:var(--texte); padding:13px 15px; font:inherit; } .filtre-input { position:absolute; inline-size:1px; block-size:1px; opacity:0; } .filtre { background:transparent; color:var(--texte); border:1px solid var(--bordure-forte); border-radius:7px; padding:12px 14px; cursor:pointer; font:600 .9rem system-ui,sans-serif; white-space:nowrap; } .filtre-input:checked ~ .outils .filtre { border-color:var(--accent); background:var(--filtre-actif); color:var(--filtre-texte); } .frise { margin:28px 0 34px; padding:20px; background:var(--panneau); border:1px solid var(--bordure); border-radius:10px; } .frise h2 { margin:0; font-size:1.25rem; } .frise p { margin:5px 0 16px; color:var(--doux); font-size:.92rem; } .frise-controles { display:grid; grid-template-columns:1fr 1fr auto; gap:12px; align-items:end; } .frise-controle { display:grid; gap:4px; color:var(--doux); font-size:.85rem; } .frise input { accent-color:var(--accent); width:100%; } .frise-sortie { color:var(--accent); font-weight:700; white-space:nowrap; } .frise-rail { position:relative; height:44px; margin:18px 5px 0; border-bottom:2px solid var(--bordure-forte); } .repere-frise { position:absolute; bottom:-7px; width:14px; height:14px; transform:translateX(-50%); border:2px solid var(--panneau); border-radius:50%; background:var(--accent); cursor:pointer; } .repere-frise:hover, .repere-frise:focus-visible { outline:2px solid var(--texte); outline-offset:3px; } .frise-bornes { display:flex; justify-content:space-between; color:var(--doux); font-size:.8rem; margin-top:7px; } .classe { margin:44px 0; } .classe h2 { border-bottom:1px solid var(--bordure); padding-bottom:10px; } .grille { display:grid; grid-template-columns:repeat(auto-fit,minmax(275px,1fr)); gap:16px; } .carte { display:block; color:inherit; text-decoration:none; background:var(--panneau); border:1px solid var(--bordure); border-radius:10px; padding:19px; transition:transform .15s,border-color .15s; } .carte:hover { transform:translateY(-3px); border-color:var(--accent); } .jaquette-carte { display:block; width:auto; max-width:100%; max-height:300px; margin:0 auto 15px; border-radius:6px; box-shadow:0 3px 12px #0005; } .numero,.etat,.point-divergence { color:var(--accent); font-size:.78rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; } .carte h3 { margin:7px 0 10px; } .carte p { color:var(--doux); font-size:.94rem; margin:0 0 16px; } .point-divergence { display:block; margin-bottom:10px; } .fiche { max-width:820px; } .jaquette-fiche { margin:24px 0; } .jaquette-fiche img { display:block; width:min(100%,360px); height:auto; border-radius:9px; box-shadow:0 5px 18px #0006; } .resume { border-left:3px solid var(--accent); padding:10px 17px; color:var(--doux); } .date-divergence { color:var(--accent); font-weight:700; } .action { background:var(--accent); color:#17120a; border:0; border-radius:7px; padding:11px 15px; cursor:pointer; font:700 .95rem system-ui,sans-serif; } .action:hover { filter:brightness(1.08); } .prompt-genere { margin-top:22px; background:var(--panneau); border:1px solid var(--bordure-forte); border-radius:10px; padding:18px; } .prompt-genere[hidden] { display:none; } .prompt-texte { display:block; width:100%; min-height:360px; margin:12px 0; resize:vertical; border:1px solid var(--bordure-forte); border-radius:6px; background:var(--champ); color:var(--texte); padding:12px; font:14px/1.45 ui-monospace,monospace; } .scenario { margin-top:36px; } .onglets-scenarios { display:flex; gap:8px; margin:20px 0 22px; border-bottom:1px solid var(--bordure-forte); overflow-x:auto; } .onglet-scenario { border:0; border-bottom:3px solid transparent; background:transparent; color:var(--doux); cursor:pointer; font:700 .95rem system-ui,sans-serif; padding:10px 13px; white-space:nowrap; } .onglet-scenario:hover, .onglet-scenario:focus-visible { color:var(--texte); outline:none; } .onglet-scenario[aria-selected="true"] { border-bottom-color:var(--accent); color:var(--accent); } .scenario-version:focus { outline:0; } blockquote { border-left:3px solid var(--bordure-forte); margin:1em 0; padding-left:1em; color:var(--doux); } pre { overflow:auto; background:var(--code); padding:16px; } footer { border-top:1px solid var(--bordure); padding-top:22px; padding-bottom:30px; font-size:.9rem; } @media(max-width:620px) { header { display:block; } header span { display:block; margin-top:5px; } .theme-toggle { margin:12px 0 0; } .outils { align-items:stretch; flex-direction:column; } .frise-controles { grid-template-columns:1fr; } .filtre { white-space:normal; } }""",
        encoding="utf-8",
    )
    with (assets / "style.css").open("a", encoding="utf-8") as feuille:
        feuille.write(
            """\n.mappemonde { margin:28px 0 34px; padding:20px; background:var(--panneau); border:1px solid var(--bordure); border-radius:10px; }
.mappemonde h2 { margin:0; font-size:1.25rem; }
.mappemonde p { margin:5px 0 16px; color:var(--doux); font-size:.92rem; }
.mappemonde-cadre { position:relative; min-height:180px; aspect-ratio:2/1; overflow:hidden; background:var(--champ); border:1px solid var(--bordure-forte); border-radius:8px; }
.fond-mappemonde { display:block; width:100%; height:100%; }
.terre { fill:var(--panneau); stroke:var(--bordure-forte); stroke-width:2; }
.graticule { fill:none; stroke:var(--bordure); stroke-width:1; }
.reperes-carte { position:absolute; inset:0; pointer-events:none; }
.repere-carte { position:absolute; width:12px; height:12px; transform:translate(-50%,-50%) translate(var(--decalage-x),var(--decalage-y)); border:2px solid var(--panneau); border-radius:50%; background:var(--accent); box-shadow:0 1px 4px #0008; pointer-events:auto; }
.repere-carte:hover, .repere-carte:focus-visible { outline:2px solid var(--texte); outline-offset:3px; z-index:1; }
"""
        )
    (assets / "app.js").write_text(
        """const boutonTheme=document.querySelector('.theme-toggle');
function appliqueTheme() {
  const clair=document.documentElement.dataset.theme==='clair';
  boutonTheme?.setAttribute('aria-pressed',String(clair));
  if(boutonTheme) boutonTheme.textContent=clair?'Passer au mode sombre':'Passer au mode clair';
}
appliqueTheme();
boutonTheme?.addEventListener('click',()=>{
  const clair=document.documentElement.dataset.theme!=='clair';
  document.documentElement.dataset.theme=clair?'clair':'';
  try { localStorage.setItem('theme',clair?'clair':'sombre'); } catch {}
  appliqueTheme();
});

const input=document.querySelector('#recherche');
const filtreDisponibles=document.querySelector('#filtre-disponibles');
const friseDebut=document.querySelector('#frise-debut');
const friseFin=document.querySelector('#frise-fin');
const friseSortie=document.querySelector('#frise-sortie');
document.querySelector('.frise-rail')?.removeAttribute('aria-hidden');
function normaliseRecherche(texte) {
  return (texte||'').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLocaleLowerCase('fr');
}
function appliqueFiltres() {
  const q=normaliseRecherche(input?.value);
  let debut=Number(friseDebut?.value);
  let fin=Number(friseFin?.value);
  if(debut>fin) [debut,fin]=[fin,debut];
  if(friseSortie) friseSortie.textContent=`${formatAnnee(debut)} — ${formatAnnee(fin)}`;
  document.querySelectorAll('.carte').forEach(carte=>{
    const correspond=normaliseRecherche(carte.textContent).includes(q);
    const dansPeriode=!friseDebut || (Number(carte.dataset.anneeDivergence)>=debut && Number(carte.dataset.anneeDivergence)<=fin);
    const disponible=!filtreDisponibles?.checked || carte.dataset.disponible==='true';
    carte.hidden=!(correspond && dansPeriode && disponible);
  });
  document.querySelectorAll('.classe').forEach(classe=>{
    const contientCarteVisible=classe.querySelector('.carte:not([hidden])');
    const estVide=classe.querySelector('.classe-vide');
    classe.hidden=!contientCarteVisible && (!estVide || Boolean(q));
  });
}
function formatAnnee(annee) {
  return annee < 0 ? `${Math.abs(annee)} av. J.-C.` : String(annee);
}
if(input) ['input','search','keyup'].forEach(evenement=>input.addEventListener(evenement,appliqueFiltres));
filtreDisponibles?.addEventListener('change',appliqueFiltres);
[friseDebut,friseFin].forEach(controle=>controle?.addEventListener('input',appliqueFiltres));
document.querySelectorAll('.repere-frise').forEach(repere=>repere.addEventListener('click',()=>{
  const annee=repere.dataset.annee;
  friseDebut.value=annee;
  friseFin.value=annee;
  appliqueFiltres();
}));
appliqueFiltres();

document.querySelectorAll('.onglets-scenarios').forEach(groupe=>{
  const boutons=[...groupe.querySelectorAll('[role="tab"]')];
  function active(bouton) {
    boutons.forEach(candidat=>{
      const estActif=candidat===bouton;
      candidat.setAttribute('aria-selected',String(estActif));
      candidat.tabIndex=estActif?0:-1;
      document.getElementById(candidat.getAttribute('aria-controls')).hidden=!estActif;
    });
  }
  boutons.forEach((bouton,index)=>{
    bouton.addEventListener('click',()=>active(bouton));
    bouton.addEventListener('keydown',evenement=>{
      let prochain=index;
      if(evenement.key==='ArrowRight') prochain=(index+1)%boutons.length;
      else if(evenement.key==='ArrowLeft') prochain=(index-1+boutons.length)%boutons.length;
      else if(evenement.key==='Home') prochain=0;
      else if(evenement.key==='End') prochain=boutons.length-1;
      else return;
      evenement.preventDefault();
      boutons[prochain].focus();
      active(boutons[prochain]);
    });
  });
});

function promptPour(titre, premisse, classe) {
  return `Rédige en français un scénario complet d’uchronie à partir de la divergence suivante.\n\nTitre : ${titre}\nClasse : ${classe}\n\nPrémisse\n${premisse}\n\nProduis une histoire cohérente, incarnée et politiquement plausible dans les limites de cette prémisse. Développe explicitement :\n\n- le point de divergence et ses causes immédiates ;\n- une chronologie détaillée des conséquences à court, moyen et long terme ;\n- les personnages, institutions, factions et pays décisifs ;\n- les transformations sociales, économiques, culturelles, militaires et géopolitiques ;\n- les résistances, contradictions et effets imprévus ;\n- un état final situé à une date précise, avec ses tensions encore ouvertes ;\n- une conclusion narrative forte montrant ce que cette France a gagné, perdu ou déformé.\n\nÉcris un véritable scénario développé, structuré par périodes, avec des scènes ou épisodes concrets lorsque cela éclaire les enjeux. Distingue les faits établis de la branche alternative et évite les anachronismes non justifiés.`;
}

document.querySelectorAll('.generer-prompt').forEach(bouton=>bouton.addEventListener('click',()=>{
  const bloc=document.querySelector('.prompt-genere');
  const texte=bloc.querySelector('textarea');
  texte.value=promptPour(bouton.dataset.titre, bouton.dataset.premisse, bouton.dataset.classe);
  bloc.hidden=false;
  texte.focus();
}));
document.querySelectorAll('.copier-prompt').forEach(bouton=>bouton.addEventListener('click',async()=>{
  const texte=document.querySelector('.prompt-texte');
  try { await navigator.clipboard.writeText(texte.value); bouton.textContent='Prompt copié'; }
  catch { texte.select(); document.execCommand('copy'); bouton.textContent='Prompt copié'; }
}));""",
        encoding="utf-8",
    )
    with (assets / "app.js").open("a", encoding="utf-8") as feuille:
        feuille.write(
            """

function appliqueFiltresCarte() {
  const q=normaliseRecherche(input?.value);
  let debut=Number(friseDebut?.value);
  let fin=Number(friseFin?.value);
  if(debut>fin) [debut,fin]=[fin,debut];
  document.querySelectorAll('.repere-carte').forEach(repere=>{
    const correspond=normaliseRecherche(repere.dataset.recherche).includes(q);
    const dansPeriode=!friseDebut || (Number(repere.dataset.anneeDivergence)>=debut && Number(repere.dataset.anneeDivergence)<=fin);
    const disponible=!filtreDisponibles?.checked || repere.dataset.disponible==='true';
    repere.hidden=!(correspond && dansPeriode && disponible);
  });
}
if(input) ['input','search','keyup'].forEach(evenement=>input.addEventListener(evenement,appliqueFiltresCarte));
filtreDisponibles?.addEventListener('change',appliqueFiltresCarte);
[friseDebut,friseFin].forEach(controle=>controle?.addEventListener('input',appliqueFiltresCarte));
appliqueFiltresCarte();
"""
        )
    contenu = (assets / "style.css").read_bytes() + (assets / "app.js").read_bytes()
    return hashlib.sha256(contenu).hexdigest()[:12]


def copie_jaquettes(uchronies: list[Uchronie], sortie: Path) -> dict[str, str]:
    """Copie les jaquettes dans le site et retourne leur empreinte de cache."""
    dossier_jaquettes = sortie / "assets" / "jaquettes"
    dossier_jaquettes.mkdir(exist_ok=True)
    noms_attendus = {f"{uchronie.slug}.png" for uchronie in uchronies if uchronie.jaquette}
    for ancienne_jaquette in dossier_jaquettes.glob("*.png"):
        if ancienne_jaquette.name not in noms_attendus:
            ancienne_jaquette.unlink()

    versions = {}
    for uchronie in uchronies:
        if not uchronie.jaquette:
            continue
        contenu = uchronie.jaquette.read_bytes()
        (dossier_jaquettes / f"{uchronie.slug}.png").write_bytes(contenu)
        versions[uchronie.slug] = hashlib.sha256(contenu).hexdigest()[:12]
    return versions


def genere(sortie: Path) -> None:
    uchronies = charge_uchronies()
    classes = charge_classes()
    if not classes:
        raise RuntimeError("Aucune classe n'a été trouvée.")
    sortie.mkdir(parents=True, exist_ok=True)
    version_assets = ecrit_ressources(sortie)
    versions_jaquettes = copie_jaquettes(uchronies, sortie)
    jaquette_accueil = next((uchronie for uchronie in uchronies if uchronie.jaquette), None)
    image_accueil = (
        f"{url_site()}/assets/jaquettes/{jaquette_accueil.slug}.png"
        if jaquette_accueil
        else None
    )
    pages = sortie / "scenarios"
    pages.mkdir(exist_ok=True)
    pages_attendues = {uchronie.slug for uchronie in uchronies}
    for ancienne_page in pages.glob("*.html"):
        if ancienne_page.stem not in pages_attendues:
            ancienne_page.unlink()

    par_classe: dict[str, list[Uchronie]] = {}
    for uchronie in uchronies:
        par_classe.setdefault(uchronie.classe, []).append(uchronie)
        etat = "Scénario disponible" if uchronie.scenarios else "À générer"
        scenario_html = scenarios_vers_html(uchronie.scenarios, uchronie.slug)
        titre_attr = html.escape(uchronie.titre, quote=True)
        premisse = uchronie.premisse_complete or uchronie.resume
        premisse_attr = html.escape(premisse, quote=True)
        classe_attr = html.escape(uchronie.classe, quote=True)
        premisse_html = markdown_vers_html(premisse)
        lieux_html = lieux_divergence_vers_html(uchronie.lieux_divergence)
        sources_html = (
            f"<section class=\"sources\"><h2>Sources et bibliographie</h2>{markdown_vers_html(uchronie.sources)}</section>"
            if uchronie.sources
            else ""
        )
        jaquette_html = (
            f'<figure class="jaquette-fiche"><img src="../assets/jaquettes/{uchronie.slug}.png?v={versions_jaquettes[uchronie.slug]}" '
            f'alt="Jaquette du scénario : {titre_attr}"></figure>'
            if uchronie.jaquette
            else ""
        )
        fiche = f"""<article class=\"fiche\"><p class=\"numero\">Scénario {uchronie.identifiant} · {html.escape(uchronie.classe)}</p>
<h1>{html.escape(uchronie.titre)}</h1>{jaquette_html}<p class=\"resume\">{html.escape(uchronie.resume)}</p><p class=\"date-divergence\">Point de divergence : {html.escape(uchronie.date_divergence)}</p>{lieux_html}<p class=\"source-idee\">Source de l’idée : {html.escape(uchronie.source_idee)}</p>
<section class=\"premisse\"><h2>Prémisse complète</h2>{premisse_html}</section>
<p class=\"etat\">{etat}</p><button class=\"action generer-prompt\" type=\"button\" data-titre=\"{titre_attr}\" data-premisse=\"{premisse_attr}\" data-classe=\"{classe_attr}\">Générer le prompt</button>
<section class=\"prompt-genere\" hidden aria-live=\"polite\"><h2>Prompt de génération</h2><textarea class=\"prompt-texte\" readonly aria-label=\"Prompt de génération\"></textarea><button class=\"action copier-prompt\" type=\"button\">Copier le prompt</button></section>
<section class=\"scenario\"><h2>Scénario</h2>{scenario_html}</section>{sources_html}</article>"""
        (pages / f"{uchronie.slug}.html").write_text(
            page_html(
                uchronie.titre,
                fiche,
                uchronie.resume,
                f"scenarios/{uchronie.slug}.html",
                f"{url_site()}/assets/jaquettes/{uchronie.slug}.png" if uchronie.jaquette else None,
                "../",
                version_assets,
            ),
            encoding="utf-8",
        )

    sections = []
    for classe in classes:
        elements = par_classe.get(classe, [])
        cartes = []
        for uchronie in elements:
            etat = "Scénario disponible" if uchronie.scenarios else "À générer"
            jaquette_html = (
                f'<img class="jaquette-carte" src="assets/jaquettes/{uchronie.slug}.png?v={versions_jaquettes[uchronie.slug]}" '
                f'alt="Jaquette du scénario : {html.escape(uchronie.titre, quote=True)}" loading="lazy">'
                if uchronie.jaquette
                else ""
            )
            cartes.append(f"""<a class=\"carte\" href=\"scenarios/{uchronie.slug}.html\" data-disponible=\"{str(bool(uchronie.scenarios)).lower()}\" data-annee-divergence=\"{uchronie.annee_divergence}\"><span class=\"numero\">{uchronie.identifiant}</span>
{jaquette_html}<h3>{html.escape(uchronie.titre)}</h3><p>{html.escape(uchronie.resume)}</p><span class=\"point-divergence\">Divergence : {html.escape(uchronie.date_divergence)}</span><span class=\"etat\">{etat}</span></a>""")
        contenu = ''.join(cartes) or "<p class=\"classe-vide\">Aucune uchronie n’est encore classée dans cette catégorie.</p>"
        sections.append(f"<section class=\"classe\"><h2>{html.escape(classe)}</h2><div class=\"grille\">{contenu}</div></section>")
    disponibles = sum(bool(u.scenarios) for u in uchronies)
    annee_min = min(u.annee_divergence for u in uchronies)
    annee_max = max(u.annee_divergence for u in uchronies)
    reperes: dict[int, int] = {}
    for uchronie in uchronies:
        reperes[uchronie.annee_divergence] = reperes.get(uchronie.annee_divergence, 0) + 1
    amplitude = max(annee_max - annee_min, 1)
    boutons_reperes = "".join(
        f'<button class="repere-frise" type="button" style="left:{(annee - annee_min) / amplitude * 100:.3f}%" '
        f'data-annee="{annee}" aria-label="Afficher {nombre} scénario(s) dont la divergence date de {annee}"></button>'
        for annee, nombre in sorted(reperes.items())
    )
    mappemonde = mappemonde_vers_html(uchronies)
    accueil = f"""<h1>Atlas des uchronies françaises</h1><p class=\"intro\">{len(uchronies)} divergences historiques classées. {disponibles} scénario(s) développé(s) sont actuellement disponibles.</p>
{mappemonde}<section class=\"frise\" aria-labelledby=\"titre-frise\"><h2 id=\"titre-frise\">Frise des points de divergence</h2><p>Choisissez une période ou cliquez sur un repère pour n’afficher que les scénarios correspondants.</p><div class=\"frise-controles\"><label class=\"frise-controle\" for=\"frise-debut\">À partir de <input id=\"frise-debut\" type=\"range\" min=\"{annee_min}\" max=\"{annee_max}\" value=\"{annee_min}\"></label><label class=\"frise-controle\" for=\"frise-fin\">Jusqu’à <input id=\"frise-fin\" type=\"range\" min=\"{annee_min}\" max=\"{annee_max}\" value=\"{annee_max}\"></label><output class=\"frise-sortie\" id=\"frise-sortie\" for=\"frise-debut frise-fin\"></output></div><div class=\"frise-rail\" aria-hidden=\"true\">{boutons_reperes}</div><div class=\"frise-bornes\"><span>{annee_min}</span><span>{annee_max}</span></div></section>
<input class=\"filtre-input\" id=\"filtre-disponibles\" type=\"checkbox\"><div class=\"outils\"><input id=\"recherche\" type=\"search\" aria-label=\"Rechercher un scénario\" placeholder=\"Rechercher : Minitel, Commune, nucléaire…\"><label for=\"filtre-disponibles\" class=\"filtre\">Scénarios disponibles</label></div>{''.join(sections)}"""
    (sortie / "index.html").write_text(
        page_html(
            "Atlas des uchronies",
            accueil,
            "Atlas de divergences historiques imaginées, classées et développées en français.",
            "",
            image_accueil,
            version_assets=version_assets,
        ),
        encoding="utf-8",
    )
    print(f"Site généré : {sortie / 'index.html'} ({len(uchronies)} fiches, {disponibles} scénarios développés).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Génère le site des uchronies.")
    parser.add_argument("--sortie", type=Path, default=DEFAULT_OUTPUT, help="dossier de sortie (défaut : site_uchronies)")
    args = parser.parse_args()
    genere(args.sortie.resolve())
