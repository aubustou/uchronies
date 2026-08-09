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
import shutil
from dataclasses import dataclass
from pathlib import Path

import yaml

SOURCE_DIR = Path.cwd() / "scenarios_par_classe"
SCENARIO_FILENAMES = ("scenario.md", "scenario-complet.md", "developpement.md")
SOURCES_FILENAME = "sources.md"
URL_DEPOT = "https://gitlab.com/aubustou-group/uchronies"
URL_SITE_DEFAUT = "https://aubustou-group.gitlab.io/uchronies"
MOTIF_SCENARIO_VARIE = re.compile(r"scenario-(\d+)\.md$")
CHAMPS_REQUIS_FICHE = frozenset(
    {
        "schema_version",
        "numero",
        "slug",
        "titre",
        "resume",
        "date_divergence",
        "precision_date",
        "source_idee",
        "publication",
        "classement",
        "relations",
    }
)
CHAMPS_FICHE = CHAMPS_REQUIS_FICHE | {
    "premisse_complete",
    "lieux_divergence",
    "editorial",
    "entites",
    "revision",
    "jaquette",
    "apport_original",
}
PRECISIONS_DATE = frozenset({"annee", "mois", "jour"})
FORMATS_PUBLICATION = frozenset({"premisse", "scenario"})
STATUTS_PUBLICATION = frozenset({"brouillon", "a_developper", "a_revoir", "publie", "archive"})
NIVEAUX_EDITORIAUX = frozenset({"atelier", "bibliotheque", "canon"})
PLAUSIBILITES = frozenset({"historique", "speculative", "science_impossible", "fantastique", "metahistorique"})
ECHELLES = frozenset({"locale", "regionale", "francaise", "europeenne", "mondiale", "cosmique"})
DOMINANTES = frozenset(
    {
        "politique",
        "militaire",
        "economique",
        "sociale",
        "scientifique",
        "culturelle",
        "religieuse",
        "institutionnelle",
        "infrastructurelle",
    }
)
TONALITES = frozenset({"optimiste", "pessimiste", "ambigue", "satirique", "tragique", "epique"})
TYPES_SOURCE_IDEE = frozenset({"originale", "inspiration", "adaptation", "autre"})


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


@dataclass(frozen=True)
class JaquettePubliee:
    """Chemin public et empreinte d'une jaquette générée."""

    chemin: str
    version: str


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
    """Lit une fiche YAML complète avec le chargeur sûr de PyYAML."""
    fiche = dossier / "fiche.yaml"
    if not fiche.is_file():
        return {}
    try:
        valeurs = yaml.safe_load(fiche.read_text(encoding="utf-8"))
    except yaml.YAMLError as erreur:
        raise ValueError(f"{fiche}: YAML invalide.") from erreur
    if valeurs is None:
        return {}
    if not isinstance(valeurs, dict) or not all(isinstance(cle, str) for cle in valeurs):
        raise ValueError(f"{fiche}: la fiche doit être un mapping YAML.")
    return valeurs


def trouve_dossiers_sans_fiche(source: Path = SOURCE_DIR) -> list[Path]:
    """Retourne les dossiers de scénarios dépourvus de leur fiche obligatoire."""
    if not source.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {source}")
    return [
        dossier
        for classe in sorted(dossier for dossier in source.iterdir() if dossier.is_dir())
        for dossier in sorted(enfant for enfant in classe.iterdir() if enfant.is_dir())
        if not (dossier / "fiche.yaml").is_file()
    ]


def verifie_dossiers_sans_fiche(source: Path = SOURCE_DIR) -> None:
    """Refuse les scénarios incomplets au lieu de les ignorer silencieusement."""
    dossiers = trouve_dossiers_sans_fiche(source)
    if dossiers:
        liste = "\n".join(f"- {dossier}" for dossier in dossiers)
        raise ValueError(f"Dossier(s) de scénario sans fiche.yaml :\n{liste}")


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
        champs_inattendus = set(lieu) - {"nom", "commune", "pays", "latitude", "longitude"}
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


def verifie_choix(valeur: object, champ: str, valeurs_autorisees: frozenset[str], fiche: Path) -> None:
    if valeur not in valeurs_autorisees:
        valeurs = ", ".join(sorted(valeurs_autorisees))
        raise ValueError(f"{fiche}: {champ} doit être l'une des valeurs suivantes : {valeurs}.")


def verifie_liste_texte(
    valeur: object, champ: str, fiche: Path, valeurs_autorisees: frozenset[str] | None = None
) -> None:
    if not isinstance(valeur, list) or not all(isinstance(element, str) and element.strip() for element in valeur):
        raise ValueError(f"{fiche}: {champ} doit être une liste de chaînes non vides.")
    if valeurs_autorisees:
        for element in valeur:
            verifie_choix(element, champ, valeurs_autorisees, fiche)


def verifie_mapping(valeur: object, champ: str, fiche: Path) -> dict[str, object]:
    if not isinstance(valeur, dict):
        raise ValueError(f"{fiche}: {champ} doit être un mapping YAML.")
    return valeur


def verifie_fiche(metadata: dict[str, object], fiche: Path) -> None:
    """Vérifie les règles décrites par schemas/fiche.schema.json."""
    champs_manquants = CHAMPS_REQUIS_FICHE - metadata.keys()
    if champs_manquants:
        raise ValueError(f"{fiche}: champ(s) requis manquant(s) : {', '.join(sorted(champs_manquants))}")
    champs_inattendus = set(metadata) - CHAMPS_FICHE
    if champs_inattendus:
        raise ValueError(f"{fiche}: champ(s) inconnu(s) : {', '.join(sorted(champs_inattendus))}")

    for champ in {"numero", "slug", "titre", "resume", "date_divergence", "precision_date", "premisse_complete"}:
        if champ in metadata and not valeur_texte(metadata, champ, fiche).strip():
            raise ValueError(f"{fiche}: {champ} ne doit pas être vide.")
    if metadata["schema_version"] != 2:
        raise ValueError(f"{fiche}: schema_version doit valoir 2.")
    if not re.fullmatch(r"\d+", valeur_texte(metadata, "numero", fiche)):
        raise ValueError(f"{fiche}: numero ne doit contenir que des chiffres.")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", valeur_texte(metadata, "slug", fiche)):
        raise ValueError(f"{fiche}: slug doit être en minuscules ASCII, séparé par des tirets.")
    annee_de_date_divergence(valeur_texte(metadata, "date_divergence", fiche), fiche)
    verifie_choix(metadata["precision_date"], "precision_date", PRECISIONS_DATE, fiche)
    lit_lieux_divergence(metadata, fiche)
    source_idee = verifie_mapping(metadata["source_idee"], "source_idee", fiche)
    if set(source_idee) - {"type", "auteur", "oeuvre", "element"} or "type" not in source_idee:
        raise ValueError(f"{fiche}: source_idee contient une clé inconnue ou manque de type.")
    verifie_choix(source_idee["type"], "source_idee.type", TYPES_SOURCE_IDEE, fiche)
    if source_idee["type"] == "originale" and not isinstance(source_idee.get("auteur"), str):
        raise ValueError(f"{fiche}: source_idee.auteur est requis pour une idée originale.")
    publication = verifie_mapping(metadata["publication"], "publication", fiche)
    if set(publication) - {"format", "statut", "niveau_editorial", "mise_en_avant", "date_creation", "date_revision"}:
        raise ValueError(f"{fiche}: publication contient une clé inconnue.")
    for champ, vocabulaire in (
        ("format", FORMATS_PUBLICATION),
        ("statut", STATUTS_PUBLICATION),
        ("niveau_editorial", NIVEAUX_EDITORIAUX),
    ):
        if champ not in publication:
            raise ValueError(f"{fiche}: publication.{champ} est requis.")
        verifie_choix(publication[champ], f"publication.{champ}", vocabulaire, fiche)
    if "mise_en_avant" in publication and not isinstance(publication["mise_en_avant"], bool):
        raise ValueError(f"{fiche}: publication.mise_en_avant doit être un booléen.")
    classement = verifie_mapping(metadata["classement"], "classement", fiche)
    if set(classement) - {"classe", "periode", "plausibilite", "echelle", "dominantes", "tonalites"}:
        raise ValueError(f"{fiche}: classement contient une clé inconnue.")
    if not isinstance(classement.get("classe"), str) or not classement["classe"].strip():
        raise ValueError(f"{fiche}: classement.classe est requis.")
    for champ, vocabulaire in (("plausibilite", PLAUSIBILITES), ("echelle", ECHELLES)):
        if champ in classement:
            verifie_choix(classement[champ], f"classement.{champ}", vocabulaire, fiche)
    for champ, vocabulaire in (("dominantes", DOMINANTES), ("tonalites", TONALITES)):
        if champ in classement:
            verifie_liste_texte(classement[champ], f"classement.{champ}", fiche, vocabulaire)
    relations = verifie_mapping(metadata["relations"], "relations", fiche)
    if set(relations) - {"variantes", "scenarios_apparentes", "collections"}:
        raise ValueError(f"{fiche}: relations contient une clé inconnue.")
    for champ in ("variantes", "scenarios_apparentes", "collections"):
        if champ not in relations:
            raise ValueError(f"{fiche}: relations.{champ} est requis.")
        verifie_liste_texte(relations[champ], f"relations.{champ}", fiche)
    editorial = metadata.get("editorial")
    if publication["niveau_editorial"] in {"canon", "bibliotheque"}:
        editorial = verifie_mapping(editorial, "editorial", fiche)
        for champ in ("question_centrale", "singularite", "motifs"):
            if champ not in editorial:
                raise ValueError(f"{fiche}: editorial.{champ} est requis pour ce niveau éditorial.")
    if editorial is not None:
        editorial = verifie_mapping(editorial, "editorial", fiche)
        if set(editorial) - {"question_centrale", "singularite", "conflit_structurant", "motifs"}:
            raise ValueError(f"{fiche}: editorial contient une clé inconnue.")
        for champ in ("question_centrale", "singularite", "conflit_structurant"):
            if champ in editorial:
                valeur_texte(editorial, champ, fiche)
        if "motifs" in editorial:
            verifie_liste_texte(editorial["motifs"], "editorial.motifs", fiche)


def annee_de_date_divergence(date: str, fiche: Path) -> int:
    """Extrait l'année d'une date ISO, y compris pour les années avant J.-C."""
    correspondance = re.fullmatch(r"(-?\d{1,4})(?:-\d{2}(?:-\d{2})?)?", date)
    if not correspondance:
        raise ValueError(
            f"{fiche}: date_divergence doit être une année ou une date ISO (par exemple 1789, 1914-07-31 ou -0052)."
        )
    return int(correspondance.group(1))


def source_idee_vers_texte(source_idee: object) -> str:
    """Produit un libellé compact pour l'outil d'atelier."""
    if not isinstance(source_idee, dict):
        return ""
    if source_idee.get("type") == "originale":
        return str(source_idee.get("auteur", "moi"))
    return str(source_idee.get("oeuvre") or source_idee.get("auteur") or source_idee.get("type"))


def charge_uchronies(source: Path = SOURCE_DIR) -> list[Uchronie]:
    """Charge les uchronies depuis un corpus dont la racine est configurable."""
    if not source.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {source}")
    verifie_dossiers_sans_fiche(source)
    jaquettes_defaut_dir = source.parent / "assets" / "jaquettes-defaut"

    resultat = []
    for fiche_path in sorted(source.glob("*/*/fiche.yaml")):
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
                source_idee=source_idee_vers_texte(metadata["source_idee"]),
                annee_divergence=annee_de_date_divergence(
                    valeur_texte(metadata, "date_divergence", fiche_path), fiche_path
                ),
                premisse_complete=valeur_texte(metadata, "premisse_complete", fiche_path)
                if "premisse_complete" in metadata
                else None,
                lieux_divergence=lit_lieux_divergence(metadata, fiche_path),
                scenarios=scenarios,
                sources=(fiche_path.parent / SOURCES_FILENAME).read_text(encoding="utf-8")
                if (fiche_path.parent / SOURCES_FILENAME).is_file()
                else None,
                jaquette=prochaine_jaquette(fiche_path.parent, int(classe_id), jaquettes_defaut_dir),
            )
        )
    return resultat


def prochaine_jaquette(dossier: Path, classe_id: int, jaquettes_defaut_dir: Path) -> Path | None:
    """Choisit une jaquette dediee ou le modele partage de sa periode."""
    for nom in ("jaquette.webp", "jaquette.png"):
        jaquette_dediee = dossier / nom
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
    jaquette_defaut = jaquettes_defaut_dir / f"{modele}.webp"
    if jaquette_defaut.is_file():
        return jaquette_defaut
    return None


def charge_classes(source: Path = SOURCE_DIR) -> list[str]:
    """Retourne les classes dans l'ordre de leurs dossiers, y compris les vides."""
    if not source.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {source}")
    return [
        re.sub(r"^\d+\s*-\s*", "", dossier.name)
        for dossier in sorted(dossier for dossier in source.iterdir() if dossier.is_dir())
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


def fond_mappemonde_vers_svg(carte_monde_source: Path) -> str:
    """Projette les contours Natural Earth dans un SVG équirectangulaire."""
    donnees = json.loads(carte_monde_source.read_text(encoding="utf-8"))
    contours = []
    for entite in donnees["features"]:
        for polygone in entite["geometry"]["coordinates"]:
            points = [
                f"{(longitude + 180) / 360 * 1000:.2f},{(90 - latitude) / 180 * 500:.2f}"
                for longitude, latitude in polygone
            ]
            chemin = " L".join(points)
            contours.append(f'<path class="terre" d="M{chemin}Z" />')
    return f"""<svg class="fond-mappemonde" viewBox="0 0 1000 500" aria-hidden="true" focusable="false">
<path class="graticule" d="M0 125h1000M0 250h1000M0 375h1000M250 0v500M500 0v500M750 0v500" />
{"".join(contours)}</svg>"""


def mappemonde_vers_html(uchronies: list[Uchronie], carte_monde_source: Path) -> str:
    """Rend une projection mondiale et les repères géographiques des scénarios."""
    fond = fond_mappemonde_vers_svg(carte_monde_source)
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
    return f"""<section class=\"mappemonde\" aria-labelledby=\"titre-mappemonde\"><h2 id=\"titre-mappemonde\">Mappemonde des divergences</h2><p>{nombre_scenarios} scénarios géolocalisés ; chaque point ouvre sa fiche. La frise ci-dessous filtre aussi la carte. Contours : <a href=\"https://www.naturalearthdata.com/\" rel=\"noopener noreferrer\" target=\"_blank\">Natural Earth</a> (domaine public).</p><div class=\"mappemonde-cadre\">{fond}<div class=\"reperes-carte\">{"".join(reperes)}</div></div></section>"""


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
            f'<button class="onglet-scenario" id="{identifiant_onglet}" type="button" '
            f'role="tab" aria-selected="{selection}" aria-controls="{identifiant_contenu}" '
            f'tabindex="{"0" if actif else "-1"}">{html.escape(scenario.etiquette)}</button>'
        )
        contenus.append(
            f'<div class="scenario-version" id="{identifiant_contenu}" role="tabpanel" '
            f'aria-labelledby="{identifiant_onglet}"{masque}>{markdown_vers_html(scenario.contenu)}</div>'
        )
    return (
        f'<div class="onglets-scenarios" role="tablist" aria-label="Versions du scénario">{"".join(onglets)}</div>'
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
    mode: str = "publication",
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
    script_atelier = f'<script src="{prefixe}assets/atelier.js{suffixe_assets}"></script>' if mode == "atelier" else ""
    return f"""<!doctype html>
<html lang=\"fr\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
<title>{html.escape(titre_complet)}</title><meta name=\"description\" content=\"{html.escape(description, quote=True)}\"><link rel=\"canonical\" href=\"{html.escape(url_publique, quote=True)}\"><meta property=\"og:type\" content=\"website\"><meta property=\"og:locale\" content=\"fr_FR\"><meta property=\"og:site_name\" content=\"Uchronies françaises\"><meta property=\"og:title\" content=\"{html.escape(titre_complet, quote=True)}\"><meta property=\"og:description\" content=\"{html.escape(description, quote=True)}\"><meta property=\"og:url\" content=\"{html.escape(url_publique, quote=True)}\">{image_html}<meta name=\"twitter:title\" content=\"{html.escape(titre_complet, quote=True)}\"><meta name=\"twitter:description\" content=\"{html.escape(description, quote=True)}\"><script>try{{if(localStorage.getItem('theme')==='clair')document.documentElement.dataset.theme='clair';}}catch{{}}</script><link rel=\"stylesheet\" href=\"{prefixe}assets/style.css{suffixe_assets}\"></head>
<body><header><a class=\"marque\" href=\"{prefixe}index.html\">Uchronies françaises</a><span>Atlas de divergences historiques</span><button class=\"theme-toggle\" type=\"button\" aria-pressed=\"false\">Passer au mode clair</button></header>
<main>{contenu}</main><footer>Site généré depuis les dossiers de scénarios. <a href=\"{URL_DEPOT}\" rel=\"noopener noreferrer\" target=\"_blank\">Voir le dépôt sur GitLab</a>.</footer><script src="{prefixe}assets/app.js{suffixe_assets}"></script>{script_atelier}</body></html>"""


def ecrit_ressources(sortie: Path, mode: str, ressources_source_dir: Path) -> str:
    """Copie les ressources statiques et retourne leur empreinte de cache."""
    assets = sortie / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    noms = ["style.css", "app.js"]
    if mode == "atelier":
        noms.append("atelier.js")
    else:
        atelier = assets / "atelier.js"
        if atelier.is_file():
            atelier.unlink()
    contenu = b""
    for nom in noms:
        source = ressources_source_dir / nom
        if not source.is_file():
            raise FileNotFoundError(f"Ressource introuvable : {source}")
        destination = assets / nom
        shutil.copyfile(source, destination)
        contenu += source.read_bytes()
    return hashlib.sha256(contenu).hexdigest()[:12]


def copie_jaquettes(uchronies: list[Uchronie], sortie: Path, jaquettes_defaut_dir: Path) -> dict[str, JaquettePubliee]:
    """Copie les jaquettes dédiées et mutualise les modèles de période."""
    dossier_jaquettes = sortie / "assets" / "jaquettes"
    dossier_jaquettes.mkdir(exist_ok=True)
    noms_attendus: set[str] = set()
    resultat: dict[str, JaquettePubliee] = {}

    for uchronie in uchronies:
        if not uchronie.jaquette:
            continue
        est_modele = uchronie.jaquette.parent == jaquettes_defaut_dir
        nom = f"defaut-{uchronie.jaquette.name}" if est_modele else f"{uchronie.slug}{uchronie.jaquette.suffix.lower()}"
        noms_attendus.add(nom)
        contenu = uchronie.jaquette.read_bytes()
        destination = dossier_jaquettes / nom
        if not destination.is_file() or destination.read_bytes() != contenu:
            destination.write_bytes(contenu)
        resultat[uchronie.slug] = JaquettePubliee(
            chemin=f"assets/jaquettes/{nom}",
            version=hashlib.sha256(contenu).hexdigest()[:12],
        )

    for ancienne_jaquette in dossier_jaquettes.iterdir():
        if ancienne_jaquette.is_file() and ancienne_jaquette.name not in noms_attendus:
            ancienne_jaquette.unlink()
    return resultat


def jaquette_partageable(uchronie: Uchronie, jaquettes_defaut_dir: Path) -> bool:
    """Réserve les aperçus sociaux aux jaquettes dédiées au format PNG."""
    return bool(
        uchronie.jaquette
        and uchronie.jaquette.parent != jaquettes_defaut_dir
        and uchronie.jaquette.suffix.lower() == ".png"
    )


def genere(sortie: Path, mode: str = "publication", source: Path = SOURCE_DIR) -> None:
    """Génère le site public ou sa variante locale d'atelier."""
    if mode not in {"publication", "atelier"}:
        raise ValueError("Le mode doit être 'publication' ou 'atelier'.")
    source = source.resolve()
    racine = source.parent
    jaquettes_defaut_dir = racine / "assets" / "jaquettes-defaut"
    ressources_source_dir = racine / "assets" / "site"
    carte_monde_source = racine / "donnees" / "ne_110m_land.geojson"
    uchronies = charge_uchronies(source)
    classes = charge_classes(source)
    if not classes:
        raise RuntimeError("Aucune classe n'a été trouvée.")
    sortie.mkdir(parents=True, exist_ok=True)
    version_assets = ecrit_ressources(sortie, mode, ressources_source_dir)
    jaquettes = copie_jaquettes(uchronies, sortie, jaquettes_defaut_dir)
    jaquette_accueil = next(
        (uchronie for uchronie in uchronies if jaquette_partageable(uchronie, jaquettes_defaut_dir)), None
    )
    image_accueil = f"{url_site()}/{jaquettes[jaquette_accueil.slug].chemin}" if jaquette_accueil else None
    pages = sortie / "scenarios"
    pages.mkdir(exist_ok=True)
    pages_attendues = {uchronie.slug for uchronie in uchronies}
    for ancienne_page in pages.glob("*.html"):
        if ancienne_page.stem not in pages_attendues:
            ancienne_page.unlink()

    par_classe: dict[str, list[Uchronie]] = {}
    for uchronie in uchronies:
        par_classe.setdefault(uchronie.classe, []).append(uchronie)
        etat = "Scénario disponible" if uchronie.scenarios else "Prémisse"
        scenario_html = scenarios_vers_html(uchronie.scenarios, uchronie.slug)
        titre_attr = html.escape(uchronie.titre, quote=True)
        premisse = uchronie.premisse_complete or uchronie.resume
        premisse_html = markdown_vers_html(premisse)
        lieux_html = lieux_divergence_vers_html(uchronie.lieux_divergence)
        sources_html = (
            f'<section class="sources"><h2>Sources et bibliographie</h2>{markdown_vers_html(uchronie.sources)}</section>'
            if uchronie.sources
            else ""
        )
        jaquette_html = (
            f'<figure class="jaquette-fiche"><img src="../{jaquettes[uchronie.slug].chemin}?v={jaquettes[uchronie.slug].version}" '
            f'alt="Jaquette du scénario : {titre_attr}"></figure>'
            if uchronie.jaquette
            else ""
        )
        outils_atelier = (
            f'''<details class="outils-atelier"><summary>Outils d’atelier</summary>
<p class="source-idee">Source de l’idée : {html.escape(uchronie.source_idee)}</p>
<button class="action generer-prompt" type="button" data-titre="{titre_attr}" data-premisse="{html.escape(premisse, quote=True)}" data-classe="{html.escape(uchronie.classe, quote=True)}">Générer le prompt</button>
<section class="prompt-genere" hidden aria-live="polite"><h2>Prompt de génération</h2><textarea class="prompt-texte" readonly aria-label="Prompt de génération"></textarea><button class="action copier-prompt" type="button">Copier le prompt</button></section></details>'''
            if mode == "atelier"
            else ""
        )
        fiche = f"""<article class=\"fiche\"><p class=\"numero\">Scénario {uchronie.identifiant} · {html.escape(uchronie.classe)}</p>
<h1>{html.escape(uchronie.titre)}</h1>{jaquette_html}<p class=\"resume\">{html.escape(uchronie.resume)}</p><p class=\"date-divergence\">Point de divergence : {html.escape(uchronie.date_divergence)}</p>{lieux_html}
<section class=\"premisse\"><h2>Prémisse complète</h2>{premisse_html}</section>
<p class=\"etat\">{etat}</p>{outils_atelier}<section class=\"scenario\"><h2>Scénario</h2>{scenario_html}</section>{sources_html}</article>"""
        (pages / f"{uchronie.slug}.html").write_text(
            page_html(
                uchronie.titre,
                fiche,
                uchronie.resume,
                f"scenarios/{uchronie.slug}.html",
                f"{url_site()}/{jaquettes[uchronie.slug].chemin}"
                if jaquette_partageable(uchronie, jaquettes_defaut_dir)
                else None,
                "../",
                version_assets,
                mode,
            ),
            encoding="utf-8",
        )

    sections = []
    for classe in classes:
        elements = par_classe.get(classe, [])
        cartes = []
        for uchronie in elements:
            etat = "Scénario disponible" if uchronie.scenarios else "Prémisse"
            jaquette_html = (
                f'<img class="jaquette-carte" src="{jaquettes[uchronie.slug].chemin}?v={jaquettes[uchronie.slug].version}" '
                f'alt="Jaquette du scénario : {html.escape(uchronie.titre, quote=True)}" loading="lazy">'
                if uchronie.jaquette
                else ""
            )
            cartes.append(f"""<a class=\"carte\" href=\"scenarios/{uchronie.slug}.html\" data-disponible=\"{str(bool(uchronie.scenarios)).lower()}\" data-annee-divergence=\"{uchronie.annee_divergence}\"><span class=\"numero\">{uchronie.identifiant}</span>
{jaquette_html}<h3>{html.escape(uchronie.titre)}</h3><p>{html.escape(uchronie.resume)}</p><span class=\"point-divergence\">Divergence : {html.escape(uchronie.date_divergence)}</span><span class=\"etat\">{etat}</span></a>""")
        contenu = (
            "".join(cartes) or '<p class="classe-vide">Aucune uchronie n’est encore classée dans cette catégorie.</p>'
        )
        sections.append(
            f'<section class="classe"><h2>{html.escape(classe)}</h2><div class="grille">{contenu}</div></section>'
        )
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
    mappemonde = mappemonde_vers_html(uchronies, carte_monde_source)
    accueil = f"""<h1>Atlas des uchronies françaises</h1><p class=\"intro\">{len(uchronies)} divergences historiques classées. {disponibles} scénario(s) développé(s) sont actuellement disponibles.</p>
{mappemonde}<section class=\"frise\" aria-labelledby=\"titre-frise\"><h2 id=\"titre-frise\">Frise des points de divergence</h2><p>Choisissez une période ou cliquez sur un repère pour n’afficher que les scénarios correspondants.</p><div class=\"frise-controles\"><label class=\"frise-controle\" for=\"frise-debut\">À partir de <input id=\"frise-debut\" type=\"range\" min=\"{annee_min}\" max=\"{annee_max}\" value=\"{annee_min}\"></label><label class=\"frise-controle\" for=\"frise-fin\">Jusqu’à <input id=\"frise-fin\" type=\"range\" min=\"{annee_min}\" max=\"{annee_max}\" value=\"{annee_max}\"></label><output class=\"frise-sortie\" id=\"frise-sortie\" for=\"frise-debut frise-fin\"></output></div><div class=\"frise-rail\" aria-hidden=\"true\">{boutons_reperes}</div><div class=\"frise-bornes\"><span>{annee_min}</span><span>{annee_max}</span></div></section>
<input class=\"filtre-input\" id=\"filtre-disponibles\" type=\"checkbox\"><div class=\"outils\"><input id=\"recherche\" type=\"search\" aria-label=\"Rechercher un scénario\" placeholder=\"Rechercher : Minitel, Commune, nucléaire…\"><label for=\"filtre-disponibles\" class=\"filtre\">Scénarios disponibles</label></div>{"".join(sections)}"""
    (sortie / "index.html").write_text(
        page_html(
            "Atlas des uchronies",
            accueil,
            "Atlas de divergences historiques imaginées, classées et développées en français.",
            "",
            image_accueil,
            version_assets=version_assets,
            mode=mode,
        ),
        encoding="utf-8",
    )
    print(f"Site généré : {sortie / 'index.html'} ({len(uchronies)} fiches, {disponibles} scénarios développés).")


def main() -> None:
    """Point d'entrée de génération."""
    parser = argparse.ArgumentParser(description="Génère le site des uchronies.")
    parser.add_argument("--source", type=Path, default=SOURCE_DIR, help="dossier scenarios_par_classe à utiliser")
    parser.add_argument("--sortie", type=Path, help="dossier de sortie (défaut : site_uchronies)")
    parser.add_argument("--mode", choices=("publication", "atelier"), default="publication")
    args = parser.parse_args()
    source = args.source.resolve()
    sortie = args.sortie.resolve() if args.sortie else source.parent / "site_uchronies"
    genere(sortie, args.mode, source)


if __name__ == "__main__":
    main()
