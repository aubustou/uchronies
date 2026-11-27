#!/usr/bin/env python3
"""Génère un site statique à partir des fiches et des scénarios d'uchronies."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass, field
from functools import cache
from importlib import resources
from math import log1p
from pathlib import Path

import jsonschema
import yaml
from PIL import Image

SOURCE_DIR = Path.cwd() / "scenarios_par_classe"
REDIRECTIONS_SCENARIOS = "redirections-scenarios.yaml"
SCENARIO_FILENAMES = ("scenario.md", "scenario-complet.md", "developpement.md")
SOURCES_FILENAME = "sources.md"
VIGNETTES_DIRNAME = "vignettes"
VIGNETTES_FILENAME = "vignettes.yaml"
PERSONNAGES_DIRNAME = "personnages"
ENTITES_DIRNAME = "entites"
PARCOURS_DIRNAME = "parcours"
TRONC_COMMUN_FILENAME = "tronc-commun.md"
NOTICE_FILENAME = "notice.md"
URL_DEPOT = "https://gitlab.com/aubustou-group/uchronies"
URL_SITE_DEFAUT = "https://aubustou-group.gitlab.io/uchronies"
VERSION_LEAFLET = "1.9.4"
EMPREINTES_LEAFLET = {
    "leaflet.css": "sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=",
    "leaflet.js": "sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=",
}
MOTIF_SCENARIO_VARIE = re.compile(r"scenario-(\d+)\.md$")

MOIS = (
    "janvier",
    "février",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "août",
    "septembre",
    "octobre",
    "novembre",
    "décembre",
)

NIVEAUX = ("canon", "bibliotheque", "atelier")
LIBELLES_NIVEAU = {"canon": "Canon", "bibliotheque": "Bibliothèque", "atelier": "Atelier"}
LIBELLES_RELATION_PARCOURS = {
    "principal": "Récit principal",
    "parallele": "Récit parallèle",
    "spin_off": "Spin-off",
}
LIBELLES_PLAUSIBILITE = {
    "historique": "historique",
    "speculative": "spéculative",
    "science_impossible": "science impossible",
    "fantastique": "fantastique",
    "metahistorique": "métahistorique",
}
LIBELLES_ECHELLE = {
    "locale": "locale",
    "regionale": "régionale",
    "francaise": "française",
    "europeenne": "européenne",
    "mondiale": "mondiale",
    "cosmique": "cosmique",
}
LIBELLES_DOMINANTE = {
    "politique": "politique",
    "militaire": "militaire",
    "economique": "économique",
    "sociale": "sociale",
    "scientifique": "scientifique",
    "culturelle": "culturelle",
    "religieuse": "religieuse",
    "institutionnelle": "institutionnelle",
    "infrastructurelle": "infrastructurelle",
}
LIBELLES_TONALITE = {
    "optimiste": "optimiste",
    "pessimiste": "pessimiste",
    "ambigue": "ambiguë",
    "satirique": "satirique",
    "tragique": "tragique",
    "epique": "épique",
}
LIBELLES_TYPE_ENTITE = {
    "organisation": "Organisation",
    "institution": "Institution",
    "entreprise": "Entreprise",
    "mouvement": "Mouvement",
    "groupe": "Groupe",
    "etat": "État",
    "media": "Média",
    "lieu": "Lieu",
}
PERIODES = (
    ("avant1500", "Avant 1500"),
    ("moderne", "1500–1789"),
    ("xixe", "XIXe siècle"),
    ("xxe", "XXe siècle"),
    ("xxie", "XXIe siècle"),
    ("meta", "Métahistoire & anticipations"),
)
STATUTS = ("brouillon", "a_developper", "a_revoir", "publie", "archive")
LIBELLES_STATUT = {
    "brouillon": "Brouillon",
    "a_developper": "À développer",
    "a_revoir": "À reprendre",
    "publie": "Publiée",
    "archive": "Archivée",
}
CLASSE_METAHISTOIRE = 14
LARGEUR_JAQUETTE_WEBP = 720
ANNEE_REFERENCE_FRISE = 2025
PART_PASSE_FRISE = 90.0
UNITE_LOGARITHMIQUE_FRISE = 100.0
POSITION_MAX_FRISE = 100.0
QUALITE_JAQUETTE_WEBP = 82
LARGEUR_COUVERTURE_PARCOURS_WEBP = 1200
QUALITE_COUVERTURE_PARCOURS_WEBP = 80
LARGEUR_VIGNETTE_WEBP = 1200
QUALITE_VIGNETTE_WEBP = 82
NOMS_INTRO_JAQUETTE = ("video-intro.webm", "video-intro.mp4")
VOYELLES = frozenset("AEIOUYÀÂÄÉÈÊËÎÏÔÖÙÛÜaeiouyàâäéèêëîïôöùûü")
NOMS_PORTRAIT = ("portrait.png", "portrait.jpg", "portrait.jpeg", "portrait.webp")
LARGEUR_PORTRAIT_WEBP = 480
QUALITE_PORTRAIT_WEBP = 82
# À incrémenter si l'encodeur change sans que ses paramètres n'entrent dans la clé.
VERSION_CACHE_IMAGES = "1"
LONGUEUR_PROSE_REPLIEE = 80
# Un numéro « classe-rang » reste une chaîne : les guillemets le disent au lecteur.
MOTIF_NUMERO_CLASSE = re.compile(r"\d+-\d+")
# Forme d'un numéro de fiche : « classe-rang », sans zéro de tête.
MOTIF_NUMERO_FICHE = re.compile(r"(0|[1-9][0-9]*)-(0|[1-9][0-9]*)")


@dataclass
class ScenarioDeveloppe:
    etiquette: str
    contenu: str
    nom_fichier: str = "scenario.md"


@dataclass(frozen=True)
class Vignette:
    """Illustration rattachée à un chapitre d'une version du récit."""

    nom: str
    legende: str
    position: str
    scenario: str


@dataclass
class CacheImages:
    """Réemploie les WebP déterministes entre deux générations du site."""

    dossier: Path
    reemplois: int = 0
    optimisations: int = 0

    def cle(self, source: Path, largeur: int, qualite: int) -> str:
        """Empreinte le contenu source et tous les paramètres de rendu utiles."""
        empreinte = hashlib.sha256()
        empreinte.update(
            (f"uchronies-images\0{VERSION_CACHE_IMAGES}\0webp\0{largeur}\0{qualite}\0method=6\0lanczos\0").encode()
        )
        with source.open("rb") as fichier:
            for bloc in iter(lambda: fichier.read(1024 * 1024), b""):
                empreinte.update(bloc)
        return empreinte.hexdigest()

    @staticmethod
    def webp_valide(chemin: Path) -> bool:
        """Évite de republier une entrée de cache vide ou manifestement illisible."""
        try:
            with Image.open(chemin) as image:
                return image.format == "WEBP" and image.size[0] > 0 and image.size[1] > 0
        except (OSError, SyntaxError, ValueError):
            return False

    @staticmethod
    def publie(source: Path, destination: Path) -> bytes:
        """Lie le fichier quand c'est possible, sinon le copie dans la sortie."""
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.unlink(missing_ok=True)
        try:
            os.link(source, destination)
        except OSError:
            shutil.copyfile(source, destination)
        return destination.read_bytes()

    def genere(self, source: Path, destination: Path, largeur: int, qualite: int) -> bytes:
        """Publie un WebP depuis le cache ou le calcule une seule fois."""
        cle = self.cle(source, largeur, qualite)
        cache = self.dossier / f"{cle}.webp"
        if cache.is_file() and self.webp_valide(cache):
            self.reemplois += 1
            return self.publie(cache, destination)

        self.optimisations += 1
        self.dossier.mkdir(parents=True, exist_ok=True)
        temporaire = self.dossier / f".{cle}.{os.getpid()}.tmp"
        try:
            optimise_image_webp(source, temporaire, largeur, qualite)
            os.replace(temporaire, cache)
        finally:
            temporaire.unlink(missing_ok=True)
        return self.publie(cache, destination)


@dataclass
class LieuDivergence:
    """Lieu géographique associé au point de divergence."""

    nom: str
    latitude: float
    longitude: float


@dataclass
class Titre:
    """Section de premier niveau d'un scénario, utilisée par le sommaire."""

    ancre: str
    texte: str


@dataclass(frozen=True)
class Motif:
    """Motif structurant, employé comme étiquette sémantique de fiche."""

    identifiant: str
    titre: str
    question: str
    resume: str | None = None


@dataclass(frozen=True)
class MembreParcours:
    """Un scénario dans un cycle ou un miroir éditorial."""

    scenario: str
    role: str
    numero: str | None = None
    relation: str | None = None
    rattache_a: str | None = None

    @property
    def cle_numero(self) -> tuple[int, ...]:
        """Donne l'ordre de lecture d'un numéro hiérarchique de cycle."""
        return tuple(int(partie) for partie in (self.numero or "").split(".") if partie)


@dataclass(frozen=True)
class Parcours:
    """Ensemble narratif indépendant des motifs structurants."""

    identifiant: str
    type_parcours: str
    titre: str
    question: str
    dossier: Path
    resume: str | None = None
    tronc_commun: str | None = None
    niveau_editorial: str = "atelier"
    membres: tuple[MembreParcours, ...] = ()
    redirections: tuple[str, ...] = ()
    couverture: str | None = None

    @property
    def libelle_type(self) -> str:
        return "Cycle" if self.type_parcours == "cycle" else "Miroir"


@dataclass(frozen=True)
class Personnage:
    """Personnage documenté du corpus, que les fiches citent par son slug."""

    slug: str
    nom: str
    fictif: bool
    alias: tuple[str, ...] = ()
    nom_de_tri: str | None = None
    qualite: str | None = None
    naissance: str | None = None
    mort: str | None = None
    inspire_de: str | None = None
    wikipedia: str | None = None
    wikidata: str | None = None
    notice: str | None = None
    portrait: Path | None = None
    credit_portrait: str | None = None

    @property
    def libelles(self) -> tuple[str, ...]:
        """Tous les libellés qui désignent ce personnage, dont la recherche se sert."""
        return (self.nom, *self.alias)

    @property
    def cle_de_tri(self) -> str:
        """Le libellé sous lequel l'index range le personnage : « Hitler, Adolf » plutôt que « Adolf »."""
        return self.nom_de_tri or self.nom


@dataclass(frozen=True)
class Entite:
    """Organisation ou institution documentée du corpus, citée par son slug."""

    slug: str
    nom: str
    type_entite: str
    alias: tuple[str, ...] = ()
    nom_de_tri: str | None = None
    qualite: str | None = None
    wikipedia: str | None = None
    wikidata: str | None = None
    notice: str | None = None

    @property
    def libelles(self) -> tuple[str, ...]:
        """Tous les libellés qui désignent l'entité, dont la recherche se sert."""
        return (self.nom, *self.alias)

    @property
    def cle_de_tri(self) -> str:
        """Le libellé sous lequel l'index range l'entité."""
        return self.nom_de_tri or self.nom


@dataclass
class Uchronie:
    identifiant: str
    slug: str
    slug_editorial: str
    titre: str
    classe: str
    classe_id: int
    dossier: Path
    resume: str
    date_divergence: str
    precision_date: str
    source_idee: str
    annee_divergence: int
    premisse_complete: str | None
    notes_conception: str | None
    lieux_divergence: list[LieuDivergence]
    lieux_cites: list[Entite]
    lieux_libres: list[str]
    personnages: list[Personnage]
    personnages_libres: list[str]
    organisations: list[Entite]
    organisations_libres: list[str]
    scenarios: list[ScenarioDeveloppe]
    sources: str | None
    jaquette: Path | None
    intro_jaquette: Path | None
    niveau: str
    format_editorial: str
    statut: str
    mise_en_avant: bool
    date_publication: str
    date_ajout: str
    periode: str | None
    plausibilite: str | None
    echelle: str | None
    dominantes: list[str] = field(default_factory=list)
    tonalites: list[str] = field(default_factory=list)
    question_centrale: str | None = None
    singularite: str | None = None
    conflit_structurant: str | None = None
    motifs: list[str] = field(default_factory=list)
    variantes: list[str] = field(default_factory=list)
    apparentes: list[str] = field(default_factory=list)
    revision_categorie: str | None = None
    revision_priorites: list[str] = field(default_factory=list)
    revision_problemes: list[str] = field(default_factory=list)
    nature_date: str = "divergence"
    origine_alternative: str | None = None
    vignettes: list[Vignette] = field(default_factory=list)

    @property
    def libelle_ancrage_temporel(self) -> str:
        return "Révélation" if self.nature_date == "revelation" else "Divergence"

    @property
    def developpe(self) -> bool:
        return bool(self.scenarios)

    @property
    def cle_numero(self) -> tuple[int, int]:
        """Classe et rang du numéro, pour trier sans dépendre du texte du dossier."""
        classe, _, rang = self.identifiant.partition("-")
        return (int(classe) if classe.isdigit() else 0, int(rang) if rang.isdigit() else 0)

    @property
    def periode_filtre(self) -> str:
        return periode_filtre(self.classe_id, self.annee_divergence)


@dataclass(frozen=True)
class GroupeFiltre:
    """Facette de la barre de filtres : son axe, son libellé et les valeurs présentes."""

    filtre: str
    titre: str
    neutre: str
    valeurs: list[tuple[str, str]]


@dataclass(frozen=True)
class JaquettePubliee:
    """Chemin public et empreinte d'une jaquette générée."""

    chemin: str
    version: str


@dataclass(frozen=True)
class VignettePubliee:
    vignette: Vignette
    image: JaquettePubliee
    largeur: int
    hauteur: int


def trouve_scenarios(dossier: Path) -> list[ScenarioDeveloppe]:
    """Retourne le scénario principal et ses variantes numérotées."""
    resultat = []
    for nom in SCENARIO_FILENAMES:
        chemin = dossier / nom
        if chemin.is_file():
            resultat.append(ScenarioDeveloppe("Scénario 1", chemin.read_text(encoding="utf-8"), chemin.name))
            break
    variantes = []
    for chemin in dossier.glob("scenario-*.md"):
        correspondance = MOTIF_SCENARIO_VARIE.fullmatch(chemin.name)
        if correspondance:
            variantes.append((int(correspondance.group(1)), chemin))
    for numero, chemin in sorted(variantes):
        resultat.append(ScenarioDeveloppe(f"Scénario {numero}", chemin.read_text(encoding="utf-8"), chemin.name))
    return resultat


class LecteurStrict(yaml.SafeLoader):
    """Chargeur YAML qui refuse une clé répétée dans un même mapping.

    PyYAML ne retient silencieusement que la dernière : un bloc périmé laissé
    au-dessus d'un bloc corrigé passe alors inaperçu, et la fiche ment.
    """


def _mapping_sans_doublon(loader: LecteurStrict, noeud: yaml.MappingNode) -> dict[object, object]:
    vues: set[object] = set()
    for cle_noeud, _ in noeud.value:
        cle = loader.construct_object(cle_noeud, deep=True)
        if cle in vues:
            ligne = cle_noeud.start_mark.line + 1
            raise yaml.YAMLError(f"clé dupliquée {cle!r} ligne {ligne}")
        vues.add(cle)
    return loader.construct_mapping(noeud, deep=True)


LecteurStrict.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping_sans_doublon)


def lit_fiche(dossier: Path) -> dict[str, object]:
    """Lit une fiche YAML complète, en refusant les clés répétées."""
    fiche = dossier / "fiche.yaml"
    if not fiche.is_file():
        return {}
    try:
        valeurs = yaml.load(fiche.read_text(encoding="utf-8"), LecteurStrict)
    except yaml.YAMLError as erreur:
        raise ValueError(f"{fiche}: YAML invalide : {erreur}") from erreur
    if valeurs is None:
        return {}
    if not isinstance(valeurs, dict) or not all(isinstance(cle, str) for cle in valeurs):
        raise ValueError(f"{fiche}: la fiche doit être un mapping YAML.")
    return valeurs


class EcrivainFiche(yaml.SafeDumper):
    """Émetteur YAML qui replie la prose longue en bloc `>-`, comme les fiches écrites à la main."""


def _represente_texte(dumper: EcrivainFiche, texte: str) -> yaml.ScalarNode:
    style = ">" if len(texte) > LONGUEUR_PROSE_REPLIEE or "\n" in texte else None
    if style is None and MOTIF_NUMERO_CLASSE.fullmatch(texte):
        style = '"'
    return dumper.represent_scalar("tag:yaml.org,2002:str", texte, style=style)


EcrivainFiche.add_representer(str, _represente_texte)


def ecrit_fiche(dossier: Path, metadata: dict[str, object]) -> None:
    """Écrit une fiche en YAML bloc, avec des fins de ligne stables sur toute plateforme."""
    (dossier / "fiche.yaml").write_text(
        yaml.dump(metadata, Dumper=EcrivainFiche, allow_unicode=True, sort_keys=False, width=1000),
        encoding="utf-8",
        newline="\n",
    )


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
        raise ValueError(f"{fiche}: {champ} doit être une chaîne YAML.")
    return valeur


def sous_mapping(metadata: dict[str, object], champ: str) -> dict[str, object]:
    """Retourne un bloc imbriqué déjà validé par le schéma, ou un bloc vide."""
    valeur = metadata.get(champ)
    return valeur if isinstance(valeur, dict) else {}


def liste_de_textes(bloc: dict[str, object], champ: str) -> list[str]:
    """Retourne une liste de chaînes déjà validée par le schéma."""
    valeur = bloc.get(champ)
    return [str(element) for element in valeur] if isinstance(valeur, list) else []


def texte_optionnel(bloc: dict[str, object], champ: str) -> str | None:
    """Retourne un champ texte facultatif d'un bloc imbriqué."""
    valeur = bloc.get(champ)
    return valeur if isinstance(valeur, str) and valeur.strip() else None


def lit_lieux_divergence(metadata: dict[str, object], fiche: Path) -> list[LieuDivergence]:
    """Charge les lieux déjà vérifiés par le schéma JSON."""
    lieux = metadata.get("lieux_divergence", [])
    if not isinstance(lieux, list):
        raise ValueError(f"{fiche}: lieux_divergence doit être une liste YAML.")
    return [
        LieuDivergence(str(lieu["nom"]).strip(), float(lieu["latitude"]), float(lieu["longitude"])) for lieu in lieux
    ]


def trouve_schema(origine: Path, nom: str) -> Path | None:
    """Trouve un contrat présent à côté du corpus."""
    for parent in origine.resolve().parents:
        candidat = parent / "schemas" / nom
        if candidat.is_file():
            return candidat
    candidat = Path.cwd() / "schemas" / nom
    if candidat.is_file():
        return candidat
    return None


@cache
def charge_schema_fichier(chemin: Path) -> dict[str, object]:
    """Charge une unique fois un contrat trouvé dans le corpus."""
    return json.loads(chemin.read_text(encoding="utf-8"))


@cache
def charge_schema_embarque(nom: str) -> dict[str, object]:
    """Charge une unique fois un contrat distribué avec le paquet."""
    ressource = resources.files("uchronies").joinpath("schemas", nom)
    if ressource.is_file():
        return json.loads(ressource.read_text(encoding="utf-8"))
    raise FileNotFoundError(f"schemas/{nom} est introuvable dans le corpus et le paquet.")


def charge_schema(origine: Path, nom: str) -> dict[str, object]:
    """Charge le contrat du corpus ou celui embarqué dans le paquet."""
    chemin = trouve_schema(origine, nom)
    return charge_schema_fichier(chemin) if chemin else charge_schema_embarque(nom)


def charge_vignettes(dossier: Path, scenarios: list[ScenarioDeveloppe] | None = None) -> list[Vignette]:
    """Valide le manifeste, les images et les chapitres auxquels elles se rattachent."""
    chemin = dossier / VIGNETTES_DIRNAME / VIGNETTES_FILENAME
    if not chemin.is_file():
        return []
    try:
        contenu = yaml.load(chemin.read_text(encoding="utf-8"), LecteurStrict)
    except yaml.YAMLError as erreur:
        raise ValueError(f"{chemin}: YAML invalide : {erreur}") from erreur
    validateur = jsonschema.Draft202012Validator(charge_schema(chemin, "vignettes.schema.json"))
    erreurs_schema = list(validateur.iter_errors(contenu))
    if erreurs_schema:
        raise ValueError(f"{chemin}:\n" + "\n".join(message_erreur_schema(erreur) for erreur in erreurs_schema))

    scenarios = trouve_scenarios(dossier) if scenarios is None else scenarios
    if not scenarios:
        raise ValueError(f"{chemin}: les vignettes nécessitent un scénario développé.")
    chapitres: dict[str, list[str]] = {}
    for scenario in scenarios:
        _, titres = rend_markdown(scenario.contenu, prefixe_ancre="section-")
        chapitres[scenario.nom_fichier] = [titre.texte for titre in titres]
    resultat: list[Vignette] = []
    erreurs: list[str] = []
    deja_vues: set[tuple[str, str, str]] = set()
    for entree in contenu["vignettes"]:
        vignette = Vignette(
            nom=entree["nom"],
            legende=entree["legende"],
            position=entree["position"],
            scenario=entree.get("scenario", scenarios[0].nom_fichier),
        )
        image = chemin.parent / vignette.nom
        if not image.resolve().is_relative_to(chemin.parent.resolve()):
            erreurs.append(f"{chemin}: image hors du dossier vignettes : {vignette.nom}.")
        elif not image.is_file():
            erreurs.append(f"{chemin}: image introuvable : {vignette.nom}.")
        if vignette.scenario not in chapitres:
            erreurs.append(f"{chemin}: récit introuvable ou non retenu : {vignette.scenario}.")
        else:
            occurrences = chapitres[vignette.scenario].count(vignette.position)
            if occurrences != 1:
                diagnostic = "introuvable" if occurrences == 0 else "ambigu"
                erreurs.append(f"{chemin}: chapitre {diagnostic} dans {vignette.scenario} : {vignette.position}.")
        cle = (vignette.scenario, vignette.position, vignette.nom)
        if cle in deja_vues:
            erreurs.append(f"{chemin}: vignette dupliquée au même chapitre : {vignette.nom}.")
        deja_vues.add(cle)
        resultat.append(vignette)
    if erreurs:
        raise ValueError("\n".join(erreurs))
    return resultat


def precision_date(date: str) -> str:
    """Retourne la précision induite par une date de divergence ISO."""
    if re.fullmatch(r"-?\d+-\d{2}-\d{2}", date):
        return "jour"
    if re.fullmatch(r"-?\d+-\d{2}", date):
        return "mois"
    return "annee"


def message_erreur_schema(erreur: jsonschema.ValidationError) -> str:
    """Traduit les diagnostics stables du validateur JSON Schema."""
    chemin = ".".join(str(partie) for partie in erreur.absolute_path) or "racine"
    messages = {
        "additionalProperties": "champ non autorisé",
        "const": "valeur attendue non respectée",
        "enum": "valeur non autorisée",
        "minItems": "liste trop courte",
        "minLength": "texte vide",
        "maxLength": "texte trop long",
        "minimum": "valeur inférieure au minimum",
        "pattern": "format invalide",
        "required": "champ requis",
        "type": "type invalide",
    }
    detail = messages.get(erreur.validator, "valeur invalide")
    if erreur.validator == "required":
        champ = re.search(r"'([^']+)'", erreur.message)
        detail = f"champ requis : {champ.group(1)}" if champ else detail
    if erreur.validator == "additionalProperties":
        champ = re.search(r"'([^']+)'", erreur.message)
        detail = f"champ non autorisé : {champ.group(1)}" if champ else detail
    return f"{chemin}: {detail}."


def verifie_fiche(metadata: dict[str, object], fiche: Path) -> None:
    """Vérifie les règles décrites par schemas/fiche.schema.json."""
    validateur = jsonschema.Draft202012Validator(charge_schema(fiche, "fiche.schema.json"))
    erreurs = list(validateur.iter_errors(metadata))
    if erreurs:
        principale = jsonschema.exceptions.best_match(erreurs)
        ordonnees = [principale, *(erreur for erreur in erreurs if erreur is not principale)]
        raise ValueError(f"{fiche}:\n" + "\n".join(message_erreur_schema(erreur) for erreur in ordonnees))
    date = valeur_texte(metadata, "date_divergence", fiche)
    precision_attendue = precision_date(date)
    if metadata["precision_date"] != precision_attendue:
        raise ValueError(f"{fiche}: precision_date doit valoir {precision_attendue} pour {date}.")


def annee_de_date_divergence(date: str, fiche: Path) -> int:
    """Extrait l'année d'une date ISO, y compris pour les années avant J.-C."""
    correspondance = re.fullmatch(r"(-?\d+)(?:-\d{2}(?:-\d{2})?)?", date)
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


def libelle_annee(annee: int) -> str:
    """Rend une année signée dans la forme attendue par les lecteurs francophones."""
    return f"{-annee} av. J.-C." if annee < 0 else str(annee)


def parametres_echelle_frise(annee_min: int, annee_max: int) -> tuple[int, float]:
    """Choisit le pivot contemporain et la part réservée au passé de la frise."""
    annee_pivot = min(max(ANNEE_REFERENCE_FRISE, annee_min), annee_max)
    if annee_pivot == annee_max:
        return annee_pivot, POSITION_MAX_FRISE
    if annee_pivot == annee_min:
        return annee_pivot, 0.0
    return annee_pivot, PART_PASSE_FRISE


def position_logarithmique_frise(annee: int, annee_min: int, annee_max: int) -> float:
    """Place une année sur une frise log, resserrée autour du passé lointain."""
    if annee_min == annee_max:
        return 0.0

    annee_pivot, part_passe = parametres_echelle_frise(annee_min, annee_max)
    if annee <= annee_pivot:
        if annee_pivot == annee_min:
            return 0.0
        distance = log1p((annee_pivot - annee) / UNITE_LOGARITHMIQUE_FRISE)
        amplitude = log1p((annee_pivot - annee_min) / UNITE_LOGARITHMIQUE_FRISE)
        return part_passe * (1 - distance / amplitude)

    if annee_pivot == annee_max:
        return POSITION_MAX_FRISE
    distance = log1p((annee - annee_pivot) / UNITE_LOGARITHMIQUE_FRISE)
    amplitude = log1p((annee_max - annee_pivot) / UNITE_LOGARITHMIQUE_FRISE)
    return part_passe + (POSITION_MAX_FRISE - part_passe) * distance / amplitude


def format_position_frise(position: float) -> str:
    """Produit une position CSS et HTML compacte, sans perdre la précision utile."""
    return f"{position:.3f}".rstrip("0").rstrip(".")


def libelle_date_divergence(date: str, precision: str) -> str:
    """Rend une date ISO de divergence en français, selon sa précision déclarée."""
    correspondance = re.fullmatch(r"(-?\d+)(?:-(\d{2})(?:-(\d{2}))?)?", date)
    if not correspondance:
        return date
    annee = libelle_annee(int(correspondance.group(1)))
    mois = correspondance.group(2)
    jour = correspondance.group(3)
    if precision == "jour" and mois and jour:
        return f"{int(jour)}{'er' if int(jour) == 1 else ''} {MOIS[int(mois) - 1]} {annee}"
    if precision in {"jour", "mois"} and mois:
        return f"{MOIS[int(mois) - 1]} {annee}"
    return annee


def libelle_date(date: str) -> str:
    """Rend une date ISO en français, sa précision étant déduite de sa forme."""
    return libelle_date_divergence(date, precision_date(date))


def periode_filtre(classe_id: int, annee: int) -> str:
    """Range une uchronie dans la tranche utilisée par les filtres du catalogue."""
    if classe_id >= CLASSE_METAHISTOIRE:
        return "meta"
    if annee < 1500:
        return "avant1500"
    if annee < 1789:
        return "moderne"
    if annee < 1900:
        return "xixe"
    if annee < 2000:
        return "xxe"
    return "xxie"


def slugifie(texte: str) -> str:
    """Produit un identifiant d'ancre stable à partir d'un titre français."""
    sans_accent = unicodedata.normalize("NFD", texte).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", sans_accent.lower())).strip("-") or "section"


def charge_motifs(source: Path) -> dict[str, Motif]:
    """Charge le vocabulaire des motifs structurants déclaré à côté du corpus."""
    chemin = source.parent / "motifs.yaml"
    if not chemin.is_file():
        return {}
    contenu = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    validateur = jsonschema.Draft202012Validator(charge_schema(chemin, "motifs.schema.json"))
    erreurs = list(validateur.iter_errors(contenu))
    if erreurs:
        raise ValueError(f"{chemin}:\n" + "\n".join(message_erreur_schema(erreur) for erreur in erreurs))
    resultat: dict[str, Motif] = {}
    for entree in contenu:
        identifiant = str(entree["id"])
        if identifiant in resultat:
            raise ValueError(f"{chemin}: motif dupliqué : {identifiant}.")
        resultat[identifiant] = Motif(
            identifiant,
            str(entree["titre"]),
            str(entree["question"]),
            str(entree["resume"]) if "resume" in entree else None,
        )
    return resultat


def charge_parcours(source: Path) -> dict[str, Parcours]:
    """Charge les cycles et miroirs, chacun rangé dans son propre dossier."""
    dossier = source.parent / PARCOURS_DIRNAME
    if not dossier.is_dir():
        return {}
    resultat: dict[str, Parcours] = {}
    erreurs: list[str] = []
    for chemin in sorted(dossier.glob("*/fiche.yaml")):
        try:
            contenu = yaml.safe_load(chemin.read_text(encoding="utf-8"))
        except yaml.YAMLError:
            erreurs.append(f"{chemin}: YAML invalide.")
            continue
        validateur = jsonschema.Draft202012Validator(charge_schema(chemin, "parcours.schema.json"))
        erreurs_schema = list(validateur.iter_errors(contenu))
        if erreurs_schema:
            erreurs.append(f"{chemin}:\n" + "\n".join(message_erreur_schema(erreur) for erreur in erreurs_schema))
            continue
        identifiant = str(contenu["id"])
        if identifiant != chemin.parent.name:
            erreurs.append(
                f"{chemin}: l’identifiant {identifiant!r} ne correspond pas au dossier {chemin.parent.name!r}."
            )
            continue
        if identifiant in resultat:
            erreurs.append(f"{chemin}: parcours dupliqué : {identifiant}.")
            continue
        membres = tuple(
            MembreParcours(
                scenario=str(membre["scenario"]),
                role=str(membre["role"]),
                numero=str(membre["numero"]) if "numero" in membre else None,
                relation=str(membre["relation"]) if "relation" in membre else None,
                rattache_a=str(membre["rattache_a"]) if "rattache_a" in membre else None,
            )
            for membre in contenu["membres"]
        )
        chemin_tronc_commun = chemin.parent / TRONC_COMMUN_FILENAME
        resultat[identifiant] = Parcours(
            identifiant=identifiant,
            type_parcours=str(contenu["type"]),
            titre=str(contenu["titre"]),
            question=str(contenu["question"]),
            dossier=chemin.parent,
            resume=str(contenu["resume"]) if "resume" in contenu else None,
            tronc_commun=(chemin_tronc_commun.read_text(encoding="utf-8") if chemin_tronc_commun.is_file() else None),
            niveau_editorial=str(contenu.get("niveau_editorial", "atelier")),
            membres=membres,
            redirections=tuple(str(redirection) for redirection in contenu.get("redirections", [])),
            couverture=str(contenu["couverture"]) if "couverture" in contenu else None,
        )
    for parcours in resultat.values():
        scenarios = [membre.scenario for membre in parcours.membres]
        if len(scenarios) != len(set(scenarios)):
            erreurs.append(f"Parcours {parcours.identifiant}: un scénario ne peut apparaître qu’une fois.")
        if parcours.type_parcours == "miroir":
            for membre in parcours.membres:
                if membre.numero or membre.relation or membre.rattache_a:
                    erreurs.append(
                        f"Parcours {parcours.identifiant}: un miroir ne déclare ni numéro, ni relation, ni rattachement."
                    )
                    break
            continue
        numeros = [membre.numero for membre in parcours.membres]
        if any(numero is None for numero in numeros):
            erreurs.append(f"Parcours {parcours.identifiant}: chaque épisode d’un cycle doit avoir un numéro.")
        elif len(numeros) != len(set(numeros)):
            erreurs.append(f"Parcours {parcours.identifiant}: les numéros d’un cycle doivent être uniques.")
        if not any(membre.relation == "principal" for membre in parcours.membres):
            erreurs.append(f"Parcours {parcours.identifiant}: un cycle doit déclarer au moins un épisode principal.")
        for membre in parcours.membres:
            if membre.relation is None:
                erreurs.append(
                    f"Parcours {parcours.identifiant}: l’épisode {membre.scenario} doit déclarer sa relation au cycle."
                )
            elif membre.relation == "principal" and membre.rattache_a:
                erreurs.append(
                    f"Parcours {parcours.identifiant}: un épisode principal ne peut pas être rattaché à un autre épisode."
                )
            elif membre.relation != "principal":
                if not membre.rattache_a:
                    erreurs.append(
                        f"Parcours {parcours.identifiant}: l’épisode {membre.scenario} doit déclarer son rattachement."
                    )
                elif membre.rattache_a not in scenarios:
                    erreurs.append(
                        f"Parcours {parcours.identifiant}: {membre.rattache_a} n’est pas un épisode du cycle."
                    )
                elif membre.rattache_a == membre.scenario:
                    erreurs.append(f"Parcours {parcours.identifiant}: un épisode ne peut pas se rattacher à lui-même.")
    redirections = [redirection for parcours in resultat.values() for redirection in parcours.redirections]
    if len(redirections) != len(set(redirections)):
        erreurs.append(f"{dossier}: une redirection historique est déclarée par plusieurs parcours.")
    if erreurs:
        raise ValueError("\n".join(erreurs))
    return resultat


def prochain_portrait(dossier: Path) -> Path | None:
    """Retourne le portrait déposé dans le dossier d'un personnage, s'il en porte un."""
    return next((dossier / nom for nom in NOMS_PORTRAIT if (dossier / nom).is_file()), None)


def lit_personnage(chemin: Path) -> Personnage:
    """Lit et valide la fiche d'un personnage, notice comprise."""
    try:
        metadata = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    except yaml.YAMLError as erreur:
        raise ValueError(f"{chemin}: YAML invalide.") from erreur
    validateur = jsonschema.Draft202012Validator(charge_schema(chemin, "personnage.schema.json"))
    erreurs = list(validateur.iter_errors(metadata))
    if erreurs:
        raise ValueError(f"{chemin}:\n" + "\n".join(message_erreur_schema(erreur) for erreur in erreurs))
    slug = str(metadata["slug"])
    if slug != chemin.parent.name:
        raise ValueError(f"{chemin}: le slug {slug!r} ne correspond pas au dossier {chemin.parent.name!r}.")
    liens = metadata.get("liens") or {}
    notice = chemin.parent / NOTICE_FILENAME
    portrait = prochain_portrait(chemin.parent)
    if metadata.get("credit_portrait") and portrait is None:
        raise ValueError(f"{chemin}: credit_portrait est renseigné mais le dossier n'a pas de portrait.")
    return Personnage(
        slug=slug,
        nom=str(metadata["nom"]),
        fictif=bool(metadata["fictif"]),
        alias=tuple(str(alias) for alias in metadata.get("alias", [])),
        nom_de_tri=texte_optionnel(metadata, "nom_de_tri"),
        qualite=texte_optionnel(metadata, "qualite"),
        naissance=texte_optionnel(metadata, "naissance"),
        mort=texte_optionnel(metadata, "mort"),
        inspire_de=texte_optionnel(metadata, "inspire_de"),
        wikipedia=texte_optionnel(liens, "wikipedia"),
        wikidata=texte_optionnel(liens, "wikidata"),
        notice=notice.read_text(encoding="utf-8") if notice.is_file() else None,
        portrait=portrait,
        credit_portrait=texte_optionnel(metadata, "credit_portrait"),
    )


def charge_personnages(source: Path) -> dict[str, Personnage]:
    """Charge les fiches de personnages du corpus, indexées par leur slug."""
    dossier = source.parent / PERSONNAGES_DIRNAME
    if not dossier.is_dir():
        return {}
    personnages: dict[str, Personnage] = {}
    libelles: dict[str, str] = {}
    articles: dict[str, str] = {}
    erreurs: list[str] = []
    for chemin in sorted(dossier.glob("*/fiche.yaml")):
        try:
            personnage = lit_personnage(chemin)
        except ValueError as erreur:
            erreurs.append(str(erreur))
            continue
        personnages[personnage.slug] = personnage
        for libelle in personnage.libelles:
            if libelle in libelles:
                erreurs.append(f"{chemin}: le libellé {libelle!r} désigne déjà {libelles[libelle]}.")
                continue
            libelles[libelle] = personnage.slug
        # Deux fiches sur le même article Wikipédia sont le même personnage écrit deux fois :
        # c'est ce que l'ancien référentiel, indexé sur le libellé, ne pouvait pas voir.
        if personnage.wikipedia:
            if personnage.wikipedia in articles:
                erreurs.append(
                    f"{chemin}: {articles[personnage.wikipedia]} renvoie déjà à {personnage.wikipedia} ; "
                    "fusionnez les deux fiches et gardez l'autre libellé en alias."
                )
            else:
                articles[personnage.wikipedia] = personnage.slug
    for personnage in personnages.values():
        chemin = dossier / personnage.slug / "fiche.yaml"
        if personnage.inspire_de == personnage.slug:
            erreurs.append(f"{chemin}: inspire_de ne peut pas s'auto-référencer.")
        elif personnage.inspire_de and personnage.inspire_de not in personnages:
            erreurs.append(f"{chemin}: inspire_de cible un personnage inconnu : {personnage.inspire_de}.")
    if erreurs:
        raise ValueError("\n".join(erreurs))
    return personnages


def lit_entite(chemin: Path) -> Entite:
    """Lit et valide la fiche d'une organisation ou institution."""
    try:
        metadata = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    except yaml.YAMLError as erreur:
        raise ValueError(f"{chemin}: YAML invalide.") from erreur
    validateur = jsonschema.Draft202012Validator(charge_schema(chemin, "entite.schema.json"))
    erreurs = list(validateur.iter_errors(metadata))
    if erreurs:
        raise ValueError(f"{chemin}:\n" + "\n".join(message_erreur_schema(erreur) for erreur in erreurs))
    slug = str(metadata["slug"])
    if slug != chemin.parent.name:
        raise ValueError(f"{chemin}: le slug {slug!r} ne correspond pas au dossier {chemin.parent.name!r}.")
    liens = metadata.get("liens") or {}
    notice = chemin.parent / NOTICE_FILENAME
    return Entite(
        slug=slug,
        nom=str(metadata["nom"]),
        type_entite=str(metadata["type"]),
        alias=tuple(str(alias) for alias in metadata.get("alias", [])),
        nom_de_tri=texte_optionnel(metadata, "nom_de_tri"),
        qualite=texte_optionnel(metadata, "qualite"),
        wikipedia=texte_optionnel(liens, "wikipedia"),
        wikidata=texte_optionnel(liens, "wikidata"),
        notice=notice.read_text(encoding="utf-8") if notice.is_file() else None,
    )


def charge_entites(source: Path) -> dict[str, Entite]:
    """Charge les fiches d'entités du corpus, indexées par leur slug."""
    dossier = source.parent / ENTITES_DIRNAME
    if not dossier.is_dir():
        return {}
    entites: dict[str, Entite] = {}
    libelles: dict[str, str] = {}
    articles: dict[str, str] = {}
    erreurs: list[str] = []
    for chemin in sorted(dossier.glob("*/fiche.yaml")):
        try:
            entite = lit_entite(chemin)
        except ValueError as erreur:
            erreurs.append(str(erreur))
            continue
        entites[entite.slug] = entite
        for libelle in entite.libelles:
            if libelle in libelles:
                erreurs.append(f"{chemin}: le libellé {libelle!r} désigne déjà {libelles[libelle]}.")
                continue
            libelles[libelle] = entite.slug
        if entite.wikipedia:
            if entite.wikipedia in articles:
                erreurs.append(
                    f"{chemin}: {articles[entite.wikipedia]} renvoie déjà à {entite.wikipedia} ; "
                    "fusionnez les deux fiches et gardez l'autre libellé en alias."
                )
            else:
                articles[entite.wikipedia] = entite.slug
    if erreurs:
        raise ValueError("\n".join(erreurs))
    return entites


def verifie_motifs(uchronies: list[Uchronie], motifs: dict[str, Motif]) -> None:
    """Refuse les motifs structurants inconnus."""
    erreurs = [
        f"{uchronie.dossier / 'fiche.yaml'}: editorial.motifs cible un motif non déclaré : {motif}."
        for uchronie in uchronies
        for motif in uchronie.motifs
        if motif not in motifs
    ]
    if erreurs:
        raise ValueError("\n".join(erreurs))


def erreurs_personnages_libres(
    citations: dict[str, list[str]],
    personnages: dict[str, Personnage],
) -> list[str]:
    """Refuse le texte libre qui double une fiche ou qui revient d'un scénario à l'autre."""
    par_libelle = {libelle: personnage for personnage in personnages.values() for libelle in personnage.libelles}
    erreurs: list[str] = []
    for libelle, origines in sorted(citations.items()):
        connu = par_libelle.get(libelle)
        if connu is not None:
            erreurs.append(
                f"{origines[0]}: entites.personnages_libres reprend un personnage documenté : "
                f"{libelle} doit être cité par son slug {connu.slug}."
            )
        elif len(origines) > 1:
            erreurs.append(
                f"entites.personnages_libres: {libelle} revient dans {len(origines)} scénarios "
                f"({', '.join(origines)}) et doit devenir une fiche de personnage."
            )
    return erreurs


def verifie_personnages(uchronies: list[Uchronie], personnages: dict[str, Personnage]) -> None:
    """Refuse les figurants récurrents et signale les fiches de personnage inutilisées."""
    citations: dict[str, list[str]] = {}
    for uchronie in uchronies:
        for libelle in uchronie.personnages_libres:
            citations.setdefault(libelle, []).append(uchronie.slug_editorial)
    erreurs = erreurs_personnages_libres(citations, personnages)
    if erreurs:
        raise ValueError("\n".join(erreurs))
    cites = {personnage.slug for uchronie in uchronies for personnage in uchronie.personnages}
    sources = {personnage.inspire_de for personnage in personnages.values() if personnage.inspire_de}
    orphelins = sorted(set(personnages) - cites - sources)
    if orphelins:
        print(
            f"Remarque : {len(orphelins)} fiche(s) de personnage citée(s) par aucun scénario : {', '.join(orphelins)}."
        )


def erreurs_entites_libres(citations: dict[str, list[str]], entites: dict[str, Entite], champ: str) -> list[str]:
    """Refuse le texte libre qui double une fiche d'entité ou revient dans plusieurs récits."""
    par_libelle = {libelle: entite for entite in entites.values() for libelle in entite.libelles}
    erreurs: list[str] = []
    for libelle, origines in sorted(citations.items()):
        connue = par_libelle.get(libelle)
        if connue is not None:
            erreurs.append(
                f"{origines[0]}: entites.{champ} reprend une entité documentée : "
                f"{libelle} doit être cité par son slug {connue.slug}."
            )
        elif len(origines) > 1:
            erreurs.append(
                f"entites.{champ}: {libelle} revient dans {len(origines)} scénarios "
                f"({', '.join(origines)}) et doit devenir une fiche d'entité."
            )
    return erreurs


def verifie_entites(uchronies: list[Uchronie], entites: dict[str, Entite]) -> None:
    """Refuse les organisations libres récurrentes et signale les fiches d'entité inutilisées."""
    citations_organisations: dict[str, list[str]] = {}
    citations_lieux: dict[str, list[str]] = {}
    for uchronie in uchronies:
        for libelle in uchronie.organisations_libres:
            citations_organisations.setdefault(libelle, []).append(uchronie.slug_editorial)
        for libelle in uchronie.lieux_libres:
            citations_lieux.setdefault(libelle, []).append(uchronie.slug_editorial)
    erreurs = erreurs_entites_libres(citations_organisations, entites, "organisations_libres")
    erreurs += erreurs_entites_libres(citations_lieux, entites, "lieux_libres")
    if erreurs:
        raise ValueError("\n".join(erreurs))
    cites = {entite.slug for uchronie in uchronies for entite in [*uchronie.organisations, *uchronie.lieux_cites]}
    orphelins = sorted(set(entites) - cites)
    if orphelins:
        print(f"Remarque : {len(orphelins)} fiche(s) d'entité citée(s) par aucun scénario : {', '.join(orphelins)}.")


def verifie_parcours_references(slugs: set[str], parcours: dict[str, Parcours]) -> None:
    """Refuse les parcours qui pointent vers une fiche ou une couverture absente."""
    erreurs: list[str] = [
        f"Parcours {ensemble.identifiant}: scénario inconnu : {membre.scenario}."
        for ensemble in parcours.values()
        for membre in ensemble.membres
        if membre.scenario not in slugs
    ]
    erreurs.extend(
        f"Parcours {ensemble.identifiant}: couverture introuvable : {ensemble.dossier / ensemble.couverture}."
        for ensemble in parcours.values()
        if ensemble.couverture and not (ensemble.dossier / ensemble.couverture).is_file()
    )
    if erreurs:
        raise ValueError("\n".join(erreurs))


def verifie_parcours(uchronies: list[Uchronie], parcours: dict[str, Parcours]) -> None:
    """Valide les références de parcours à partir des fiches chargées."""
    verifie_parcours_references({uchronie.slug_editorial for uchronie in uchronies}, parcours)


def libelle_motif(motif: str, motifs: dict[str, Motif]) -> str:
    """Rend le titre déclaré d'un motif, ou son identifiant s'il est inconnu."""
    declaration = motifs.get(motif)
    return declaration.titre if declaration else motif


def resout_personnages(
    entites: dict[str, object], personnages: dict[str, Personnage], fiche_path: Path
) -> list[Personnage]:
    """Remplace les slugs cités par les fiches de personnages correspondantes."""
    resolus: list[Personnage] = []
    for slug in liste_de_textes(entites, "personnages"):
        personnage = personnages.get(slug)
        if personnage is None:
            raise ValueError(f"{fiche_path}: entites.personnages cible un personnage inconnu : {slug}.")
        resolus.append(personnage)
    return resolus


def resout_organisations(
    entites: dict[str, object], organisations: dict[str, Entite], fiche_path: Path
) -> list[Entite]:
    """Remplace les slugs cités par les fiches d'entités correspondantes."""
    resolues: list[Entite] = []
    for slug in liste_de_textes(entites, "organisations"):
        organisation = organisations.get(slug)
        if organisation is None:
            raise ValueError(f"{fiche_path}: entites.organisations cible une entité inconnue : {slug}.")
        resolues.append(organisation)
    return resolues


def resout_lieux(entites: dict[str, object], lieux: dict[str, Entite], fiche_path: Path) -> list[Entite]:
    """Remplace les slugs de lieux cités par leurs fiches d'entités."""
    resolus: list[Entite] = []
    for slug in liste_de_textes(entites, "lieux"):
        lieu = lieux.get(slug)
        if lieu is None:
            raise ValueError(f"{fiche_path}: entites.lieux cible une entité inconnue : {slug}.")
        resolus.append(lieu)
    return resolus


def charge_uchronie(
    fiche_path: Path,
    jaquettes_defaut_dir: Path,
    personnages: dict[str, Personnage] | None = None,
    organisations: dict[str, Entite] | None = None,
) -> Uchronie:
    """Construit une uchronie à partir d'une fiche déjà validée."""
    if personnages is None:
        personnages = charge_personnages(fiche_path.parents[2])
    if organisations is None:
        organisations = charge_entites(fiche_path.parents[2])
    metadata = lit_fiche(fiche_path.parent)
    verifie_fiche(metadata, fiche_path)
    classe_dossier = fiche_path.parent.parent
    classe = re.sub(r"^\d+\s*-\s*", "", classe_dossier.name)
    classe_id_match = re.match(r"(\d+)", classe_dossier.name)
    classe_id_texte = classe_id_match.group(1) if classe_id_match else "00"
    identifiant = valeur_texte(metadata, "numero", fiche_path)
    date_divergence = valeur_texte(metadata, "date_divergence", fiche_path)
    publication = sous_mapping(metadata, "publication")
    classement = sous_mapping(metadata, "classement")
    editorial = sous_mapping(metadata, "editorial")
    entites = sous_mapping(metadata, "entites")
    relations = sous_mapping(metadata, "relations")
    revision = sous_mapping(metadata, "revision")
    ancrage = sous_mapping(metadata, "ancrage_temporel")
    scenarios = trouve_scenarios(fiche_path.parent)
    return Uchronie(
        identifiant=identifiant,
        slug=identifiant,
        slug_editorial=valeur_texte(metadata, "slug", fiche_path),
        titre=valeur_texte(metadata, "titre", fiche_path),
        classe=classe,
        classe_id=int(classe_id_texte),
        dossier=fiche_path.parent,
        resume=valeur_texte(metadata, "resume", fiche_path),
        date_divergence=date_divergence,
        precision_date=valeur_texte(metadata, "precision_date", fiche_path),
        source_idee=source_idee_vers_texte(metadata["source_idee"]),
        annee_divergence=annee_de_date_divergence(date_divergence, fiche_path),
        premisse_complete=valeur_texte(metadata, "premisse_complete", fiche_path)
        if "premisse_complete" in metadata
        else None,
        notes_conception=valeur_texte(metadata, "notes_conception", fiche_path)
        if "notes_conception" in metadata
        else None,
        lieux_divergence=lit_lieux_divergence(metadata, fiche_path),
        lieux_cites=resout_lieux(entites, organisations, fiche_path),
        lieux_libres=liste_de_textes(entites, "lieux_libres"),
        personnages=resout_personnages(entites, personnages, fiche_path),
        personnages_libres=liste_de_textes(entites, "personnages_libres"),
        organisations=resout_organisations(entites, organisations, fiche_path),
        organisations_libres=liste_de_textes(entites, "organisations_libres"),
        scenarios=scenarios,
        vignettes=charge_vignettes(fiche_path.parent, scenarios),
        sources=(fiche_path.parent / SOURCES_FILENAME).read_text(encoding="utf-8")
        if (fiche_path.parent / SOURCES_FILENAME).is_file()
        else None,
        jaquette=prochaine_jaquette(fiche_path.parent, int(classe_id_texte), jaquettes_defaut_dir),
        intro_jaquette=prochaine_intro_jaquette(fiche_path.parent),
        niveau=str(publication.get("niveau_editorial", "atelier")),
        format_editorial=str(publication.get("format", "premisse")),
        statut=str(publication.get("statut", "brouillon")),
        mise_en_avant=bool(publication.get("mise_en_avant", False)),
        date_publication=str(publication.get("date_revision") or publication.get("date_creation") or ""),
        date_ajout=str(publication.get("date_creation") or ""),
        periode=texte_optionnel(classement, "periode"),
        plausibilite=texte_optionnel(classement, "plausibilite"),
        echelle=texte_optionnel(classement, "echelle"),
        dominantes=liste_de_textes(classement, "dominantes"),
        tonalites=liste_de_textes(classement, "tonalites"),
        question_centrale=texte_optionnel(editorial, "question_centrale"),
        singularite=texte_optionnel(editorial, "singularite"),
        conflit_structurant=texte_optionnel(editorial, "conflit_structurant"),
        motifs=liste_de_textes(editorial, "motifs"),
        variantes=liste_de_textes(relations, "variantes"),
        apparentes=liste_de_textes(relations, "scenarios_apparentes"),
        revision_categorie=texte_optionnel(revision, "categorie"),
        revision_priorites=liste_de_textes(revision, "priorites"),
        revision_problemes=liste_de_textes(revision, "problemes"),
        nature_date=str(ancrage.get("nature", "divergence")),
        origine_alternative=texte_optionnel(ancrage, "origine"),
    )


def charge_redirections_scenarios(source: Path = SOURCE_DIR) -> dict[str, str]:
    """Anciennes adresses de scénarios, à rediriger vers leur numéro actuel."""
    chemin = source.parent / REDIRECTIONS_SCENARIOS
    if not chemin.is_file():
        return {}
    contenu = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
    if not isinstance(contenu, dict):
        raise ValueError(f"{chemin}: la table doit associer une ancienne adresse à un numéro.")
    redirections: dict[str, str] = {}
    for ancienne, numero in contenu.items():
        if not isinstance(ancienne, str) or not isinstance(numero, str):
            raise ValueError(f"{chemin}: entrée invalide {ancienne!r} → {numero!r}.")
        if MOTIF_NUMERO_CLASSE.fullmatch(ancienne) is None:
            raise ValueError(f"{chemin}: l'ancienne adresse {ancienne!r} doit avoir la forme <classe>-<numéro>.")
        redirections[ancienne] = numero
    return redirections


def charge_uchronies(source: Path = SOURCE_DIR) -> list[Uchronie]:
    """Charge les uchronies depuis un corpus dont la racine est configurable."""
    source = source.resolve()
    if not source.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {source}")
    verifie_dossiers_sans_fiche(source)
    jaquettes_defaut_dir = source.parent / "assets" / "jaquettes-defaut"
    dates_git = dates_publication_git(source)
    dates_ajout = dates_ajout_git(source)
    personnages = charge_personnages(source)
    organisations = charge_entites(source)
    uchronies = [
        charge_uchronie(fiche_path, jaquettes_defaut_dir, personnages, organisations)
        for fiche_path in sorted(source.glob("*/*/fiche.yaml"))
    ]
    # Le nom de dossier ne dit plus l'ordre : « 1-10 » y précède « 1-2 ».
    uchronies.sort(key=lambda item: (item.classe_id, item.cle_numero))
    for uchronie in uchronies:
        # Une entrée absente est un dossier non encore suivi par Git : la date déclarée
        # reste alors utile lors de la préparation locale d'une publication.
        date_git = dates_git.get(uchronie.dossier)
        if date_git:
            uchronie.date_publication = date_git
        date_ajout = dates_ajout.get(uchronie.dossier)
        if date_ajout:
            uchronie.date_ajout = date_ajout
        elif not uchronie.date_ajout:
            uchronie.date_ajout = uchronie.date_publication
    return uchronies


def dossier_uchronie_depuis_chemin_git(chemin: str, racine_git: Path, source: Path) -> Path | None:
    """Retrouve le dossier d'une fiche depuis un chemin relatif au dépôt Git."""
    try:
        relatif = (racine_git / chemin).resolve().relative_to(source)
    except ValueError:
        return None
    if len(relatif.parts) < 3:
        return None
    return source / relatif.parts[0] / relatif.parts[1]


def _chemin_actuel(chemin: str, fichiers: dict[str, str], dossiers: dict[str, str]) -> str:
    """Suit les renommages de fichiers et de dossiers jusqu'au chemin d'aujourd'hui."""
    if chemin in fichiers:
        return fichiers[chemin]
    parent, _, nom = chemin.rpartition("/")
    if parent in dossiers:
        return f"{dossiers[parent]}/{nom}"
    return chemin


def _entrees_historique(flux: bytes) -> list[tuple[str, list[tuple[str, ...]]]]:
    """Découpe une sortie `git log -z --format=%x00%H%x00%cI --name-status`.

    Chaque commit donne sa date et ses entrées : `(statut, chemin)` pour une
    modification, `(statut, ancien, nouveau)` pour un renommage ou une copie.
    """
    jetons = flux.decode("utf-8").split("\0")
    commits: list[tuple[str, list[tuple[str, ...]]]] = []
    index = 0
    while index < len(jetons):
        if jetons[index]:
            index += 1
            continue
        if index + 2 >= len(jetons):
            break
        date = jetons[index + 2]
        index += 3
        entrees: list[tuple[str, ...]] = []
        while index < len(jetons) and jetons[index]:
            statut = jetons[index].lstrip("\n")
            nombre = 2 if statut[0] in "RC" else 1
            entrees.append((statut, *(jetons[index + rang] for rang in range(1, nombre + 1))))
            index += 1 + nombre
        commits.append((date, entrees))
    return commits


def dates_publication_git(source: Path) -> dict[Path, str]:
    """Associe chaque scénario à la date de sa dernière modification Git.

    La section « Dernières publications » suit ainsi les seules reprises du
    texte principal (``scenario.md``), sans être affectée par la fiche, les
    sources ou tout autre fichier du dossier. Les scénarios absents d'un
    historique superficiel sont conservés avec une date vide afin de ne pas les
    confondre avec les fichiers locaux encore non suivis.
    """
    try:
        racine = subprocess.run(
            ["git", "-C", str(source), "rev-parse", "--show-toplevel"],
            capture_output=True,
            check=False,
            text=True,
        )
    except OSError:
        return {}
    if racine.returncode:
        return {}
    racine_git = Path(racine.stdout.strip()).resolve()
    try:
        chemin_source = source.relative_to(racine_git).as_posix()
    except ValueError:
        return {}
    arguments_git = ["git", "-C", str(racine_git)]
    try:
        fichiers_suivis = subprocess.run(
            [*arguments_git, "ls-files", "-z", "--", chemin_source], capture_output=True, check=False
        )
        historique = subprocess.run(
            [
                *arguments_git,
                "log",
                "-z",
                "--format=%x00%H%x00%cI",
                "--name-status",
                "-M",
                "-l5000",
                "--",
                chemin_source,
            ],
            capture_output=True,
            check=False,
        )
    except OSError:
        return {}
    if fichiers_suivis.returncode or historique.returncode:
        return {}

    dates = {
        dossier: ""
        for entree in fichiers_suivis.stdout.decode("utf-8").split("\0")
        if entree
        if Path(entree).name == "scenario.md"
        if (dossier := dossier_uchronie_depuis_chemin_git(entree, racine_git, source)) is not None
    }
    fichiers: dict[str, str] = {}
    dossiers: dict[str, str] = {}
    for date, entrees in _entrees_historique(historique.stdout):
        for entree in entrees:
            statut, *chemins = entree
            if statut[0] != "R":
                continue
            ancien, nouveau = chemins
            fichiers[ancien] = _chemin_actuel(nouveau, fichiers, dossiers)
            ancien_dossier, _, _ = ancien.rpartition("/")
            nouveau_dossier, _, _ = nouveau.rpartition("/")
            if ancien_dossier and nouveau_dossier and ancien_dossier != nouveau_dossier:
                dossiers[ancien_dossier] = dossiers.get(nouveau_dossier, nouveau_dossier)
        supprimes = {_chemin_actuel(entree[1], fichiers, dossiers) for entree in entrees if entree[0] == "D"}
        for entree in entrees:
            statut, *chemins = entree
            chemin = chemins[0]
            if statut == "R100":
                # Un renommage pur ne révise pas le texte : la date reste celle du contenu.
                continue
            if statut == "A" and chemin in supprimes:
                # Un dossier renommé sans appariement apparaît comme A + D.
                continue
            cible = _chemin_actuel(chemin, fichiers, dossiers)
            if Path(cible).name != "scenario.md":
                continue
            dossier = dossier_uchronie_depuis_chemin_git(cible, racine_git, source)
            if dossier in dates and not dates[dossier]:
                dates[dossier] = date
    return dates


def dates_ajout_git(source: Path) -> dict[Path, str]:
    """Associe chaque fiche à la date de son premier ajout Git."""
    try:
        racine = subprocess.run(
            ["git", "-C", str(source), "rev-parse", "--show-toplevel"],
            capture_output=True,
            check=False,
            text=True,
        )
    except OSError:
        return {}
    if racine.returncode:
        return {}
    racine_git = Path(racine.stdout.strip()).resolve()
    try:
        chemin_source = source.relative_to(racine_git).as_posix()
    except ValueError:
        return {}
    try:
        historique = subprocess.run(
            [
                "git",
                "-C",
                str(racine_git),
                "log",
                "-z",
                "--format=%x00%H%x00%cI",
                "--name-status",
                "-M",
                "-l5000",
                "--",
                chemin_source,
            ],
            capture_output=True,
            check=False,
        )
    except OSError:
        return {}
    if historique.returncode:
        return {}

    dates: dict[Path, str] = {}
    fichiers: dict[str, str] = {}
    dossiers: dict[str, str] = {}
    # La lecture va du plus récent au plus ancien : le dernier « A » rencontré
    # pour une fiche est celui de sa création.
    for date, entrees in _entrees_historique(historique.stdout):
        for entree in entrees:
            statut, *chemins = entree
            if statut[0] != "R":
                continue
            ancien, nouveau = chemins
            fichiers[ancien] = _chemin_actuel(nouveau, fichiers, dossiers)
            ancien_dossier, _, _ = ancien.rpartition("/")
            nouveau_dossier, _, _ = nouveau.rpartition("/")
            if ancien_dossier and nouveau_dossier and ancien_dossier != nouveau_dossier:
                dossiers[ancien_dossier] = dossiers.get(nouveau_dossier, nouveau_dossier)
        supprimes = {_chemin_actuel(entree[1], fichiers, dossiers) for entree in entrees if entree[0] == "D"}
        for entree in entrees:
            if entree[0] != "A":
                continue
            chemin = entree[1]
            if chemin in supprimes:
                continue
            cible = _chemin_actuel(chemin, fichiers, dossiers)
            if not cible.endswith("/fiche.yaml"):
                continue
            dossier = dossier_uchronie_depuis_chemin_git(cible, racine_git, source)
            if dossier is not None:
                dates[dossier] = date
    return dates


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


def prochaine_intro_jaquette(dossier: Path) -> Path | None:
    """Retourne la vidéo qui ouvre la jaquette d'un scénario, si le dossier en porte une."""
    for nom in NOMS_INTRO_JAQUETTE:
        intro = dossier / nom
        if intro.is_file():
            return intro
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


def rend_markdown(
    markdown: str,
    decalage: int = 0,
    prefixe_ancre: str = "",
    titre_deja_retire: bool = False,
    vignettes: dict[str, list[str]] | None = None,
) -> tuple[str, list[Titre]]:
    """Rendu léger des scénarios ; retourne aussi leurs sections de premier niveau.

    `decalage` abaisse les niveaux de titre pour que le corps d'un scénario reste
    sous le `h1` de sa page. Le sommaire retient les titres `#` situés après le
    titre initial, ainsi que les `##` qui les précèdent.
    """
    sortie: list[str] = []
    titres: list[Titre] = []
    ancres: dict[str, int] = {}
    dans_liste = False
    dans_code = False
    lignes_paragraphe: list[str] = []
    premier_titre_vu = titre_deja_retire
    premier_chapitre_vu = False
    vignettes_chapitre: list[str] = []

    def ferme_chapitre() -> None:
        sortie.extend(vignettes_chapitre)
        vignettes_chapitre.clear()

    def ancre_unique(texte: str) -> str:
        base = f"{prefixe_ancre}{slugifie(texte)}"
        occurrences = ancres.get(base, 0)
        ancres[base] = occurrences + 1
        return base if not occurrences else f"{base}-{occurrences + 1}"

    def ferme_liste() -> None:
        nonlocal dans_liste
        if dans_liste:
            sortie.append("</ul>")
            dans_liste = False

    def ferme_paragraphe() -> None:
        """Rend un paragraphe en réunissant ses retours Markdown simples."""
        if lignes_paragraphe:
            texte = " ".join(lignes_paragraphe)
            sortie.append(f"<p>{markdown_en_ligne_vers_html(texte)}</p>")
            lignes_paragraphe.clear()

    for ligne in markdown.splitlines():
        if ligne.startswith("```"):
            ferme_paragraphe()
            ferme_liste()
            sortie.append("</code></pre>" if dans_code else "<pre><code>")
            dans_code = not dans_code
            continue
        if dans_code:
            sortie.append(html.escape(ligne) + "\n")
            continue
        if not ligne.strip():
            ferme_paragraphe()
            ferme_liste()
            continue
        contenu = markdown_en_ligne_vers_html(ligne.strip())
        correspondance = re.match(r"(#{1,3}) ", ligne)
        if correspondance:
            ferme_paragraphe()
            ferme_liste()
            niveau = len(correspondance.group(1))
            texte = ligne.strip()[niveau + 1 :]
            chapitre = niveau == 1 and premier_titre_vu
            preambule = niveau == 2 and not premier_chapitre_vu
            retenu = bool(prefixe_ancre) and (chapitre or preambule)
            premier_chapitre_vu = premier_chapitre_vu or chapitre
            premier_titre_vu = premier_titre_vu or niveau == 1
            ancre = ancre_unique(texte) if retenu else ""
            if retenu:
                ferme_chapitre()
                vignettes_chapitre.extend((vignettes or {}).get(texte, []))
                titres.append(Titre(ancre, texte))
            balise = f"h{min(niveau + decalage, 6)}"
            attribut = f' id="{ancre}"' if ancre else ""
            sortie.append(f"<{balise}{attribut}>{contenu[niveau + 1 :]}</{balise}>")
        elif re.match(r"^[-*] ", ligne):
            ferme_paragraphe()
            if not dans_liste:
                sortie.append("<ul>")
                dans_liste = True
            sortie.append(f"<li>{contenu[2:]}</li>")
        elif ligne.startswith("> "):
            ferme_paragraphe()
            ferme_liste()
            sortie.append(f"<blockquote>{markdown_en_ligne_vers_html(ligne.strip()[2:])}</blockquote>")
        elif ligne.startswith("---"):
            ferme_paragraphe()
            ferme_liste()
            sortie.append("<hr>")
        else:
            ferme_liste()
            lignes_paragraphe.append(ligne.strip())
    ferme_paragraphe()
    ferme_liste()
    if dans_code:
        sortie.append("</code></pre>")
    ferme_chapitre()
    return "\n".join(sortie), titres


def markdown_vers_html(markdown: str) -> str:
    """Rendu volontairement léger pour les prémisses et les bibliographies."""
    return rend_markdown(markdown)[0]


def retire_titre_redondant(markdown: str, titre: str) -> tuple[str, bool]:
    """Supprime le titre de tête d'un scénario lorsqu'il répète celui de la fiche."""
    lignes = markdown.splitlines()
    for index, ligne in enumerate(lignes):
        if not ligne.strip():
            continue
        if ligne.startswith("# ") and slugifie(ligne[2:]) == slugifie(titre):
            return "\n".join(lignes[index + 1 :]), True
        break
    return markdown, False


def lieux_divergence_vers_html(lieux: list[LieuDivergence]) -> str:
    """Rend des liens vers les coordonnées des lieux de divergence."""
    if not lieux:
        return ""
    elements = []
    for lieu in lieux:
        url = (
            "https://www.openstreetmap.org/?mlat="
            f"{lieu.latitude:.6f}&mlon={lieu.longitude:.6f}#map=12/"
            f"{lieu.latitude:.6f}/{lieu.longitude:.6f}"
        )
        elements.append(f'<a href="{url}" rel="noopener noreferrer" target="_blank">{html.escape(lieu.nom)}</a>')
    return f'<span class="fait"><span class="fait-cle">Lieu</span> {" · ".join(elements)}</span>'


def de_elide(nom: str) -> str:
    """Accorde la préposition au nom qui suit : « d’Adolphe Thiers », « de Charles VII »."""
    return f"d’{nom}" if nom[:1] in VOYELLES else f"de {nom}"


def noms_personnages(uchronie: Uchronie) -> list[str]:
    """Les libellés affichés par une fiche : noms retenus, puis figurants sans fiche."""
    return [personnage.nom for personnage in uchronie.personnages] + list(uchronie.personnages_libres)


def noms_organisations(uchronie: Uchronie) -> list[str]:
    """Les libellés affichés pour les organisations documentées ou libres d'une fiche."""
    return [organisation.nom for organisation in uchronie.organisations] + list(uchronie.organisations_libres)


def noms_lieux_cites(uchronie: Uchronie) -> list[str]:
    """Les libellés affichés pour les lieux documentés ou libres d'une fiche."""
    return [lieu.nom for lieu in uchronie.lieux_cites] + list(uchronie.lieux_libres)


def libelles_personnages(uchronie: Uchronie) -> list[str]:
    """Les libellés sur lesquels la recherche d'une fiche porte, alias compris."""
    alias = [alias for personnage in uchronie.personnages for alias in personnage.alias]
    return noms_personnages(uchronie) + alias


def ressources_carte_html() -> str:
    """Charge Leaflet, empreinte vérifiée, pour les pages qui portent une carte."""
    base = f"https://unpkg.com/leaflet@{VERSION_LEAFLET}/dist"
    return (
        f'<link rel="stylesheet" href="{base}/leaflet.css" '
        f'integrity="{EMPREINTES_LEAFLET["leaflet.css"]}" crossorigin="anonymous">'
        f'<script src="{base}/leaflet.js" '
        f'integrity="{EMPREINTES_LEAFLET["leaflet.js"]}" crossorigin="anonymous"></script>'
    )


def mappemonde_vers_html(uchronies: list[Uchronie]) -> str:
    """Rend l'index des lieux dont le script fait les repères d'une carte OpenStreetMap."""
    reperes = []
    for uchronie in uchronies:
        for lieu in uchronie.lieux_divergence:
            recherche = html.escape(f"{uchronie.titre} {uchronie.resume} {lieu.nom}", quote=True)
            personnages = html.escape(" | ".join(libelles_personnages(uchronie)), quote=True)
            reperes.append(
                f'<li><a class="repere-carte" href="scenarios/{uchronie.slug}.html" '
                f'data-latitude="{lieu.latitude:.6f}" data-longitude="{lieu.longitude:.6f}" '
                f'data-annee-divergence="{uchronie.annee_divergence}" '
                f'data-disponible="{str(uchronie.developpe).lower()}" '
                f'data-niveau="{uchronie.niveau}" data-periode="{uchronie.periode_filtre}" '
                f'data-personnages="{personnages}" '
                f'data-recherche="{recherche}">'
                f"{html.escape(uchronie.titre)} — {html.escape(lieu.nom)}</a></li>"
            )
    nombre_scenarios = len({uchronie.identifiant for uchronie in uchronies if uchronie.lieux_divergence})
    return (
        '<div class="mappemonde">'
        f'<p class="mappemonde-legende">{nombre_scenarios} scénarios géolocalisés ; chaque repère ouvre '
        "sa fiche, et la frise filtre aussi la carte.</p>"
        '<div class="mappemonde-cadre" id="carte-divergences"></div>'
        f'<ul class="reperes-carte" id="index-lieux">{"".join(reperes)}</ul></div>'
    )


def vignette_vers_html(vignette: VignettePubliee, prefixe: str) -> str:
    """Rend une illustration dont la description est portée une seule fois par sa légende."""
    source = html.escape(f"{prefixe}{vignette.image.chemin}?v={vignette.image.version}", quote=True)
    legende = html.escape(vignette.vignette.legende, quote=True)
    return (
        f'<figure class="vignette-scenario"><img src="{source}" alt="" '
        f'width="{vignette.largeur}" height="{vignette.hauteur}" loading="lazy" decoding="async">'
        f"<figcaption>{legende}</figcaption></figure>"
    )


def scenarios_vers_html(
    scenarios: list[ScenarioDeveloppe],
    slug: str,
    titre: str,
    vignettes: list[VignettePubliee] | None = None,
    prefixe: str = "",
) -> tuple[str, list[Titre]]:
    """Rend une ou plusieurs versions d'un scénario, avec onglets si besoin."""

    def illustre(scenario: ScenarioDeveloppe, prefixe_ancre: str) -> tuple[str, list[Titre]]:
        illustrations: dict[str, list[str]] = {}
        for vignette in vignettes or []:
            if vignette.vignette.scenario == scenario.nom_fichier:
                illustrations.setdefault(vignette.vignette.position, []).append(vignette_vers_html(vignette, prefixe))
        corps, retire = retire_titre_redondant(scenario.contenu, titre)
        return rend_markdown(
            corps, decalage=1, prefixe_ancre=prefixe_ancre, titre_deja_retire=retire, vignettes=illustrations
        )

    if not scenarios:
        return (
            "<p>Ce scénario n’a pas encore été rédigé. Ajoutez un fichier <code>scenario.md</code> dans son dossier, "
            "puis relancez le générateur.</p>",
            [],
        )
    if len(scenarios) == 1:
        return illustre(scenarios[0], "section-")

    onglets = []
    contenus = []
    sommaire: list[Titre] = []
    for index, scenario in enumerate(scenarios, start=1):
        identifiant_onglet = f"onglet-{slug}-{index}"
        identifiant_contenu = f"contenu-{slug}-{index}"
        actif = index == 1
        selection = "true" if actif else "false"
        masque = "" if actif else " hidden"
        corps, titres = illustre(scenario, f"section-{index}-")
        if actif:
            sommaire = titres
        onglets.append(
            f'<button class="onglet-scenario" id="{identifiant_onglet}" type="button" '
            f'role="tab" aria-selected="{selection}" aria-controls="{identifiant_contenu}" '
            f'tabindex="{"0" if actif else "-1"}">{html.escape(scenario.etiquette)}</button>'
        )
        contenus.append(
            f'<div class="scenario-version" id="{identifiant_contenu}" role="tabpanel" '
            f'aria-labelledby="{identifiant_onglet}"{masque}>{corps}</div>'
        )
    return (
        f'<div class="onglets-scenarios" role="tablist" aria-label="Versions du scénario">{"".join(onglets)}</div>'
        f"{''.join(contenus)}",
        sommaire,
    )


def url_site() -> str:
    """Retourne l'URL publique, y compris pour une instance GitLab personnalisée."""
    return os.environ.get("CI_PAGES_URL", URL_SITE_DEFAUT).rstrip("/")


def navigation_html(prefixe: str, active: str) -> str:
    """Construit la navigation principale."""
    entrees = [
        ("accueil", f"{prefixe}index.html", "Accueil"),
        ("catalogue", f"{prefixe}index.html#catalogue", "Catalogue"),
        ("parcours", f"{prefixe}index.html#parcours", "Parcours"),
        ("personnages", f"{prefixe}personnages.html", "Personnages"),
        ("entites", f"{prefixe}entites.html", "Entités"),
        ("atelier", f"{prefixe}atelier.html", "Atelier"),
    ]
    courant = ' aria-current="page"'
    liens = "".join(
        f'<a href="{lien}"{courant if cle == active else ""}>{libelle}</a>' for cle, lien, libelle in entrees
    )
    return f'<nav class="navigation" aria-label="Navigation principale">{liens}</nav>'


def page_html(
    titre: str,
    contenu: str,
    description: str,
    chemin_public: str,
    image_partage: str | None = None,
    prefixe: str = "",
    version_assets: str = "",
    nav_active: str = "",
    redirection: str | None = None,
    tete: str = "",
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
    if redirection:
        image_html = f'<meta http-equiv="refresh" content="0; url={html.escape(redirection, quote=True)}">{image_html}'
    lien_atelier = f' <a href="{prefixe}atelier.html">Atelier &amp; coulisses</a>.'
    return f"""<!doctype html>
<html lang=\"fr\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
<title>{html.escape(titre_complet)}</title><meta name=\"description\" content=\"{html.escape(description, quote=True)}\"><link rel=\"canonical\" href=\"{html.escape(url_publique, quote=True)}\"><meta property=\"og:type\" content=\"website\"><meta property=\"og:locale\" content=\"fr_FR\"><meta property=\"og:site_name\" content=\"Uchronies françaises\"><meta property=\"og:title\" content=\"{html.escape(titre_complet, quote=True)}\"><meta property=\"og:description\" content=\"{html.escape(description, quote=True)}\"><meta property=\"og:url\" content=\"{html.escape(url_publique, quote=True)}\">{image_html}<meta name=\"twitter:title\" content=\"{html.escape(titre_complet, quote=True)}\"><meta name=\"twitter:description\" content=\"{html.escape(description, quote=True)}\"><script>try{{if(localStorage.getItem('theme')==='clair')document.documentElement.dataset.theme='clair';}}catch{{}}</script>{tete}<link rel=\"stylesheet\" href=\"{prefixe}assets/style.css{suffixe_assets}\"></head>
<body><header><a class=\"marque\" href=\"{prefixe}index.html\">Uchronies</a><span>Atlas de divergences historiques</span>{navigation_html(prefixe, nav_active)}<button class=\"theme-toggle\" type=\"button\" aria-pressed=\"false\">Passer au mode clair</button></header>
<main>{contenu}</main><footer>Site statique généré depuis les dossiers de scénarios.{lien_atelier} <a href=\"{URL_DEPOT}\" rel=\"noopener noreferrer\" target=\"_blank\">Voir le dépôt sur GitLab</a>.</footer><script src="{prefixe}assets/app.js{suffixe_assets}"></script></body></html>"""


def ecrit_ressources(sortie: Path, ressources_source_dir: Path) -> str:
    """Copie les ressources statiques et retourne leur empreinte de cache."""
    assets = sortie / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    contenu = b""
    noms = ["style.css", "app.js"]
    for nom in noms:
        source = ressources_source_dir / nom
        if not source.is_file():
            raise FileNotFoundError(f"Ressource introuvable : {source}")
        destination = assets / nom
        shutil.copyfile(source, destination)
        contenu += source.read_bytes()
    return hashlib.sha256(contenu).hexdigest()[:12]


def copie_intros_jaquette(uchronies: list[Uchronie], sortie: Path) -> dict[str, JaquettePubliee]:
    """Publie telles quelles les vidéos qui ouvrent les jaquettes des scénarios."""
    dossier_intros = sortie / "assets" / "intros"
    dossier_intros.mkdir(exist_ok=True)
    noms_attendus: set[str] = set()
    resultat: dict[str, JaquettePubliee] = {}

    for uchronie in uchronies:
        if not uchronie.intro_jaquette:
            continue
        nom = f"{uchronie.slug}{uchronie.intro_jaquette.suffix.lower()}"
        noms_attendus.add(nom)
        contenu = uchronie.intro_jaquette.read_bytes()
        destination = dossier_intros / nom
        if not destination.is_file() or destination.read_bytes() != contenu:
            destination.write_bytes(contenu)
        resultat[uchronie.slug] = JaquettePubliee(
            chemin=f"assets/intros/{nom}",
            version=hashlib.sha256(contenu).hexdigest()[:12],
        )

    for ancienne_intro in dossier_intros.iterdir():
        if ancienne_intro.is_file() and ancienne_intro.name not in noms_attendus:
            ancienne_intro.unlink()
    return resultat


def optimise_image_webp(source: Path, destination: Path, largeur: int, qualite: int) -> None:
    """Encode une image en WebP, à la taille adaptée à son usage."""
    with Image.open(source) as image:
        image.thumbnail((largeur, image.height), Image.Resampling.LANCZOS)
        if image.mode not in {"RGB", "RGBA"}:
            image = image.convert("RGBA" if "transparency" in image.info else "RGB")
        image.save(destination, "WEBP", quality=qualite, method=6)


def genere_image_webp(
    source: Path,
    destination: Path,
    largeur: int,
    qualite: int,
    cache_images: CacheImages | None = None,
) -> bytes:
    """Convertit une image en WebP, ou réemploie sa version optimisée."""
    if cache_images:
        return cache_images.genere(source, destination, largeur, qualite)
    optimise_image_webp(source, destination, largeur, qualite)
    return destination.read_bytes()


def genere_jaquette_webp(source: Path, destination: Path, cache_images: CacheImages | None = None) -> bytes:
    """Convertit une jaquette PNG en WebP adaptée aux affichages du site."""
    return genere_image_webp(source, destination, LARGEUR_JAQUETTE_WEBP, QUALITE_JAQUETTE_WEBP, cache_images)


def copie_jaquettes(
    uchronies: list[Uchronie],
    sortie: Path,
    jaquettes_defaut_dir: Path,
    cache_images: CacheImages | None = None,
) -> dict[str, JaquettePubliee]:
    """Publie les jaquettes dédiées en WebP et mutualise les modèles de période."""
    dossier_jaquettes = sortie / "assets" / "jaquettes"
    dossier_jaquettes.mkdir(exist_ok=True)
    noms_attendus: set[str] = set()
    resultat: dict[str, JaquettePubliee] = {}

    for uchronie in uchronies:
        if not uchronie.jaquette:
            continue
        est_modele = uchronie.jaquette.parent == jaquettes_defaut_dir
        nom = f"defaut-{uchronie.jaquette.name}" if est_modele else f"{uchronie.slug}.webp"
        noms_attendus.add(nom)
        destination = dossier_jaquettes / nom
        if est_modele or uchronie.jaquette.suffix.lower() == ".webp":
            contenu = uchronie.jaquette.read_bytes()
            if not destination.is_file() or destination.read_bytes() != contenu:
                destination.write_bytes(contenu)
        else:
            contenu = genere_jaquette_webp(uchronie.jaquette, destination, cache_images)
        resultat[uchronie.slug] = JaquettePubliee(
            chemin=f"assets/jaquettes/{nom}",
            version=hashlib.sha256(contenu).hexdigest()[:12],
        )

    for ancienne_jaquette in dossier_jaquettes.iterdir():
        if ancienne_jaquette.is_file() and ancienne_jaquette.name not in noms_attendus:
            ancienne_jaquette.unlink()
    return resultat


def copie_vignettes(
    uchronies: list[Uchronie], sortie: Path, cache_images: CacheImages | None = None
) -> dict[str, list[VignettePubliee]]:
    """Publie les illustrations déclarées, avec cache et suppression des anciens dérivés."""
    dossier_vignettes = sortie / "assets" / VIGNETTES_DIRNAME
    dossier_vignettes.mkdir(exist_ok=True)
    noms_attendus: set[str] = set()
    resultat: dict[str, list[VignettePubliee]] = {}
    for uchronie in uchronies:
        for index, vignette in enumerate(uchronie.vignettes, start=1):
            nom = f"{uchronie.slug}-{index}.webp"
            noms_attendus.add(nom)
            destination = dossier_vignettes / nom
            contenu = genere_image_webp(
                uchronie.dossier / VIGNETTES_DIRNAME / vignette.nom,
                destination,
                LARGEUR_VIGNETTE_WEBP,
                QUALITE_VIGNETTE_WEBP,
                cache_images,
            )
            with Image.open(destination) as image:
                largeur, hauteur = image.size
            resultat.setdefault(uchronie.slug, []).append(
                VignettePubliee(
                    vignette,
                    JaquettePubliee(f"assets/{VIGNETTES_DIRNAME}/{nom}", hashlib.sha256(contenu).hexdigest()[:12]),
                    largeur,
                    hauteur,
                )
            )
    for ancien_visuel in dossier_vignettes.iterdir():
        if ancien_visuel.is_file() and ancien_visuel.name not in noms_attendus:
            ancien_visuel.unlink()
    return resultat


def copie_portraits(
    personnages: dict[str, Personnage], sortie: Path, cache_images: CacheImages | None = None
) -> dict[str, JaquettePubliee]:
    """Publie en WebP les portraits des personnages auxquels le site donne une page."""
    dossier_portraits = sortie / "assets" / "portraits"
    dossier_portraits.mkdir(exist_ok=True)
    noms_attendus: set[str] = set()
    resultat: dict[str, JaquettePubliee] = {}

    for personnage in personnages.values():
        if not personnage.portrait:
            continue
        nom = f"{personnage.slug}.webp"
        noms_attendus.add(nom)
        destination = dossier_portraits / nom
        contenu = genere_image_webp(
            personnage.portrait, destination, LARGEUR_PORTRAIT_WEBP, QUALITE_PORTRAIT_WEBP, cache_images
        )
        resultat[personnage.slug] = JaquettePubliee(
            chemin=f"assets/portraits/{nom}",
            version=hashlib.sha256(contenu).hexdigest()[:12],
        )

    for ancien_portrait in dossier_portraits.iterdir():
        if ancien_portrait.is_file() and ancien_portrait.name not in noms_attendus:
            ancien_portrait.unlink()
    return resultat


def copie_couvertures_parcours(
    parcours: dict[str, Parcours], sortie: Path, cache_images: CacheImages | None = None
) -> dict[str, JaquettePubliee]:
    """Publie les PNG de parcours découverts à côté de leur fiche.

    ``couverture.png`` suffit pour les nouveaux parcours. Le champ facultatif
    ``couverture`` conserve la prise en charge des anciens noms de fichiers.
    """
    dossier_couvertures = sortie / "assets" / "parcours"
    dossier_couvertures.mkdir(exist_ok=True)
    noms_attendus: set[str] = set()
    resultat_parcours: dict[str, JaquettePubliee] = {}

    for ensemble in parcours.values():
        source = ensemble.dossier / (ensemble.couverture or "couverture.png")
        if not source.is_file():
            continue
        nom = f"{ensemble.identifiant}.webp"
        noms_attendus.add(nom)
        destination = dossier_couvertures / nom
        contenu = genere_image_webp(
            source,
            destination,
            LARGEUR_COUVERTURE_PARCOURS_WEBP,
            QUALITE_COUVERTURE_PARCOURS_WEBP,
            cache_images,
        )
        resultat_parcours[ensemble.identifiant] = JaquettePubliee(
            chemin=f"assets/parcours/{nom}",
            version=hashlib.sha256(contenu).hexdigest()[:12],
        )

    for ancienne_couverture in dossier_couvertures.iterdir():
        if ancienne_couverture.is_file() and ancienne_couverture.name not in noms_attendus:
            ancienne_couverture.unlink()
    return resultat_parcours


def copie_visuels_motifs(
    motifs: dict[str, Motif], racine: Path, sortie: Path, cache_images: CacheImages | None = None
) -> dict[str, JaquettePubliee]:
    """Publie les visuels facultatifs déposés dans ``motifs/<id>.png``.

    Les motifs restent entièrement déclarés dans ``motifs.yaml`` : le visuel
    est découvert par son identifiant, sans champ supplémentaire dans ce
    fichier. Une image sans motif correspondant n'est pas publiée.
    """
    dossier_sources = racine / "motifs"
    dossier_visuels = sortie / "assets" / "motifs"
    dossier_visuels.mkdir(exist_ok=True)
    noms_attendus: set[str] = set()
    resultat: dict[str, JaquettePubliee] = {}

    for identifiant in motifs:
        source = dossier_sources / f"{identifiant}.png"
        if not source.is_file():
            continue
        nom = f"{identifiant}.webp"
        noms_attendus.add(nom)
        destination = dossier_visuels / nom
        contenu = genere_image_webp(
            source,
            destination,
            LARGEUR_COUVERTURE_PARCOURS_WEBP,
            QUALITE_COUVERTURE_PARCOURS_WEBP,
            cache_images,
        )
        resultat[identifiant] = JaquettePubliee(
            chemin=f"assets/motifs/{nom}",
            version=hashlib.sha256(contenu).hexdigest()[:12],
        )

    for ancien_visuel in dossier_visuels.iterdir():
        if ancien_visuel.is_file() and ancien_visuel.name not in noms_attendus:
            ancien_visuel.unlink()
    return resultat


def jaquette_partageable(uchronie: Uchronie, jaquettes_defaut_dir: Path) -> bool:
    """Réserve les aperçus sociaux aux jaquettes dédiées publiées en WebP."""
    return bool(uchronie.jaquette and uchronie.jaquette.parent != jaquettes_defaut_dir)


class Rendu:
    """Assemble les fragments HTML partagés par les pages du site."""

    def __init__(
        self,
        jaquettes: dict[str, JaquettePubliee],
        motifs: dict[str, Motif],
        parcours: dict[str, Parcours],
        couvertures_parcours: dict[str, JaquettePubliee],
        visuels_motifs: dict[str, JaquettePubliee],
        prefixe: str = "",
        personnages: dict[str, Personnage] | None = None,
        entites: dict[str, Entite] | None = None,
        intros_jaquette: dict[str, JaquettePubliee] | None = None,
        portraits: dict[str, JaquettePubliee] | None = None,
        personnages_publies: set[str] | None = None,
        entites_publiees: set[str] | None = None,
        vignettes: dict[str, list[VignettePubliee]] | None = None,
    ) -> None:
        self.jaquettes = jaquettes
        self.motifs = motifs
        self.parcours = parcours
        self.couvertures_parcours = couvertures_parcours
        self.visuels_motifs = visuels_motifs
        self.prefixe = prefixe
        self.personnages = personnages or {}
        self.entites = entites or {}
        self.intros_jaquette = intros_jaquette or {}
        self.portraits = portraits or {}
        self.personnages_publies = personnages_publies
        self.entites_publiees = entites_publiees
        self.vignettes = vignettes or {}

    def libelle_motif(self, motif: str) -> str:
        return libelle_motif(motif, self.motifs)

    def parcours_de(self, scenario: str) -> list[tuple[Parcours, MembreParcours]]:
        """Retourne les parcours auxquels appartient un scénario."""
        return [
            (ensemble, membre)
            for ensemble in self.parcours.values()
            for membre in ensemble.membres
            if membre.scenario == scenario
        ]

    def lien_fiche(self, uchronie: Uchronie) -> str:
        return f"{self.prefixe}scenarios/{uchronie.slug}.html"

    def source_jaquette(self, uchronie: Uchronie) -> str | None:
        jaquette = self.jaquettes.get(uchronie.slug)
        return f"{self.prefixe}{jaquette.chemin}?v={jaquette.version}" if jaquette else None

    def source_intro_jaquette(self, uchronie: Uchronie) -> str | None:
        intro = self.intros_jaquette.get(uchronie.slug)
        return f"{self.prefixe}{intro.chemin}?v={intro.version}" if intro else None

    def source_couverture_parcours(self, identifiant: str) -> str | None:
        couverture = self.couvertures_parcours.get(identifiant)
        return f"{self.prefixe}{couverture.chemin}?v={couverture.version}" if couverture else None

    def source_visuel_motif(self, identifiant: str) -> str | None:
        visuel = self.visuels_motifs.get(identifiant)
        return f"{self.prefixe}{visuel.chemin}?v={visuel.version}" if visuel else None

    def lien_parcours(self, identifiant: str) -> str:
        return f"{self.prefixe}parcours/{identifiant}.html"

    def lien_motif(self, identifiant: str) -> str:
        """Retourne la page générée d'un motif structurant."""
        return self.lien_parcours(identifiant)

    def source_portrait(self, personnage: Personnage) -> str | None:
        portrait = self.portraits.get(personnage.slug)
        return f"{self.prefixe}{portrait.chemin}?v={portrait.version}" if portrait else None

    def portrait_html(self, personnage: Personnage, classe: str) -> str:
        """Rend le portrait d'un personnage, ou rien lorsque son dossier n'en porte pas."""
        source = self.source_portrait(personnage)
        if not source:
            return ""
        texte = html.escape(f"Portrait {de_elide(personnage.nom)}", quote=True)
        return f'<img class="{classe}" src="{source}" alt="{texte}" loading="lazy">'

    def lien_personnage(self, personnage: Personnage) -> str:
        return f"{self.prefixe}{PERSONNAGES_DIRNAME}/{personnage.slug}.html"

    def lien_entite(self, entite: Entite) -> str:
        return f"{self.prefixe}{ENTITES_DIRNAME}/{entite.slug}.html"

    def est_publie(self, personnage: Personnage) -> bool:
        """Dit si le personnage reçoit une page : seul le catalogue en obtient une."""
        return self.personnages_publies is None or personnage.slug in self.personnages_publies

    def personnage_html(self, personnage: Personnage) -> str:
        """Rend un personnage, lié à sa page lorsque le site lui en publie une.

        Une fiche que le catalogue écarte ne paraît nulle part : son nom se lit
        alors comme celui d'un figurant de `personnages_libres`.
        """
        if not self.est_publie(personnage):
            return html.escape(personnage.nom)
        return f'<a class="personnage-lien" href="{self.lien_personnage(personnage)}">{html.escape(personnage.nom)}</a>'

    def est_entite_publiee(self, entite: Entite) -> bool:
        """Dit si l'entité reçoit une page dans l'index documentaire."""
        return self.entites_publiees is None or entite.slug in self.entites_publiees

    def entite_html(self, entite: Entite) -> str:
        """Rend une entité, liée à sa page lorsque le site la publie."""
        if not self.est_entite_publiee(entite):
            return html.escape(entite.nom)
        return f'<a class="entite-lien" href="{self.lien_entite(entite)}">{html.escape(entite.nom)}</a>'

    def badge_niveau(self, uchronie: Uchronie) -> str:
        return f'<span class="badge badge-{uchronie.niveau}">{LIBELLES_NIVEAU.get(uchronie.niveau, uchronie.niveau)}</span>'

    def image(self, uchronie: Uchronie, classe: str, alt: str | None = None) -> str:
        source = self.source_jaquette(uchronie)
        if not source:
            return ""
        texte = alt if alt is not None else f"Jaquette du scénario : {uchronie.titre}"
        return f'<img class="{classe}" src="{source}" alt="{html.escape(texte, quote=True)}" loading="lazy">'

    def image_parcours(self, ensemble: Parcours, membres: list[Uchronie], classe: str) -> str:
        """Retourne la couverture dédiée d'un parcours, ou la jaquette d'un scénario."""
        source = self.source_couverture_parcours(ensemble.identifiant)
        titre = ensemble.titre
        if source:
            return f'<img class="{classe}" src="{source}" alt="{html.escape(f"Couverture du parcours : {titre}", quote=True)}" loading="lazy">'
        if membres:
            return self.image(membres[0], classe, f"Visuel du parcours : {titre}")
        return ""

    def image_motif(self, motif: Motif, membres: list[Uchronie], classe: str) -> str:
        """Retourne le visuel dédié d'un motif, ou une jaquette représentative."""
        source = self.source_visuel_motif(motif.identifiant)
        if source:
            return f'<img class="{classe}" src="{source}" alt="{html.escape(f"Visuel du motif : {motif.titre}", quote=True)}" loading="lazy">'
        if not membres:
            return ""
        return self.image(membres[0], classe, f"Visuel du motif : {motif.titre}")

    def attributs_filtre(self, uchronie: Uchronie) -> str:
        jaquette = self.source_jaquette(uchronie)
        personnages = html.escape(" | ".join(libelles_personnages(uchronie)), quote=True)
        return (
            f' data-slug-editorial="{html.escape(uchronie.slug_editorial, quote=True)}"'
            f' data-numero="{html.escape(uchronie.identifiant, quote=True)}"'
            f' data-disponible="{str(uchronie.developpe).lower()}"'
            f' data-annee-divergence="{uchronie.annee_divergence}"'
            f' data-date-ajout="{html.escape(uchronie.date_ajout, quote=True)}"'
            f' data-niveau="{uchronie.niveau}" data-periode="{uchronie.periode_filtre}"'
            f' data-statut="{uchronie.statut}"'
            f' data-personnages="{personnages}"'
            + (f' data-jaquette="{html.escape(jaquette, quote=True)}"' if jaquette else "")
        )

    def date_courte(self, uchronie: Uchronie) -> str:
        prefixe = "Révélation : " if uchronie.nature_date == "revelation" else ""
        return html.escape(prefixe + libelle_annee(uchronie.annee_divergence))

    def tuile_canon(self, uchronie: Uchronie) -> str:
        """Vignette compacte du canon : jaquette, numéro, année et titre."""
        return f"""<a class="tuile" href="{self.lien_fiche(uchronie)}">
<span class="tuile-visuel">{self.image(uchronie, "tuile-image", "")}{self.badge_niveau(uchronie)}</span>
<span class="tuile-texte"><span class="meta">N<sup>o</sup> {html.escape(uchronie.identifiant)} <span class="meta-date">— {self.date_courte(uchronie)}</span></span>
<span class="tuile-titre">{html.escape(uchronie.titre)}</span></span></a>"""

    def tuile_vedette(self, uchronie: Uchronie, classe: str = "vedette") -> str:
        """Grande vignette d'ouverture du canon, réutilisable dans le carrousel."""
        question = (
            f'<p class="question">{html.escape(uchronie.question_centrale)}</p>' if uchronie.question_centrale else ""
        )
        return f"""<a class="{classe}" href="{self.lien_fiche(uchronie)}">
<span class="vedette-visuel">{self.image(uchronie, "vedette-image", "")}{self.badge_niveau(uchronie)}</span>
<span class="vedette-texte"><span class="meta">Scénario {html.escape(uchronie.identifiant)} · {html.escape(uchronie.classe)} <span class="meta-date">— {self.date_courte(uchronie)}</span></span>
<span class="vedette-titre">{html.escape(uchronie.titre)}</span>
<span class="vedette-resume">{html.escape(uchronie.resume)}</span>{question}</span></a>"""

    def bandeau(self, uchronie: Uchronie) -> str:
        """Ligne discrète : petite vignette et titre."""
        return (
            f'<a class="bandeau" href="{self.lien_fiche(uchronie)}">{self.image(uchronie, "bandeau-image", "")}'
            f"<span>{html.escape(uchronie.titre)}</span></a>"
        )

    def affiche(self, uchronie: Uchronie) -> str:
        """Vignette portrait des dernières publications."""
        return f"""<a class="affiche" href="{self.lien_fiche(uchronie)}">{self.image(uchronie, "affiche-image", "")}
<span class="meta meta-douce">Scénario · {html.escape(uchronie.classe)}</span>
<span class="affiche-titre">{html.escape(uchronie.titre)}</span></a>"""

    def carte(self, uchronie: Uchronie, role: str | None = None) -> str:
        """Carte d'un scénario : jaquette, prémisse courte et repères éditoriaux.

        Le même format sert au catalogue et aux parcours. Un parcours peut y
        ajouter le rôle du scénario dans sa composition.
        """
        etat = "Scénario disponible" if uchronie.developpe else "Prémisse"
        role_html = f'<span class="carte-role">{html.escape(role)}</span>' if role else ""
        return f"""<a class="carte" href="{self.lien_fiche(uchronie)}"{self.attributs_filtre(uchronie)}>
<span class="carte-visuel">{self.image(uchronie, "carte-image", "")}</span>
<span class="carte-corps">{role_html}
<span class="meta">{html.escape(uchronie.identifiant)} · {html.escape(uchronie.classe)} <span class="meta-date">— {self.date_courte(uchronie)}</span> {self.badge_niveau(uchronie)}</span>
<span class="carte-titre">{html.escape(uchronie.titre)}</span>
<span class="carte-resume">{html.escape(uchronie.resume)}</span>
<span class="etat">{etat}</span></span></a>"""


def section_canon(rendu: Rendu, uchronies: list[Uchronie]) -> str:
    """Rend le noyau canonique dans un carrousel pilotable au clavier et au toucher."""
    canon = [uchronie for uchronie in uchronies if uchronie.niveau == "canon"]
    if not canon:
        return ""
    vedette = next((uchronie for uchronie in canon if uchronie.mise_en_avant), canon[0])
    autres = [uchronie for uchronie in canon if uchronie is not vedette]
    proches = [uchronie for uchronie in uchronies if uchronie.niveau == "bibliotheque" and uchronie.mise_en_avant]
    bandeaux = (
        f'<div class="bandeaux">{"".join(rendu.bandeau(uchronie) for uchronie in proches[:8])}</div>' if proches else ""
    )
    diapositives = "".join(
        rendu.tuile_vedette(uchronie, "canon-diapositive vedette" if index == 0 else "canon-diapositive")
        for index, uchronie in enumerate([vedette, *autres])
    )
    navigation = f"""<div class="carrousel-navigation">
<button class="carrousel-controle" type="button" data-carrousel-precedent aria-controls="canon-piste">Précédent</button>
<output class="carrousel-position" aria-live="polite">1 / {len(canon)}</output>
<button class="carrousel-controle" type="button" data-carrousel-suivant aria-controls="canon-piste">Suivant</button></div>"""
    return f"""<section class="section" id="canon">
<div class="section-tete"><h2>Le canon</h2><p>Le cœur du corpus — les divergences les plus travaillées.</p><span class="compteur">{len(canon)} scénario(s)</span></div>
<div class="carrousel-canon" role="region" aria-roledescription="carrousel" aria-label="Scénarios canoniques">
<div class="carrousel-piste" id="canon-piste" tabindex="0">{diapositives}</div>{navigation}</div>
{bandeaux}</section>"""


def section_dernieres_publications(rendu: Rendu, uchronies: list[Uchronie]) -> str:
    """Rend les scénarios développés les plus récemment publiés ou révisés."""
    developpes = [uchronie for uchronie in uchronies if uchronie.developpe and uchronie.statut != "a_revoir"]
    if not developpes:
        return ""
    recents = sorted(developpes, key=lambda item: (item.date_publication, item.cle_numero), reverse=True)[:4]
    return f"""<section class="section" id="publications">
<div class="section-tete"><h2>Dernières publications</h2><a class="lien-section" href="#catalogue">Tout le catalogue →</a></div>
<div class="grille-affiches">{"".join(rendu.affiche(uchronie) for uchronie in recents)}</div></section>"""


def membres_parcours(
    ensemble: Parcours, par_slug_editorial: dict[str, Uchronie]
) -> list[tuple[MembreParcours, Uchronie]]:
    """Résout et ordonne les membres d'un parcours validé."""
    membres = ensemble.membres
    if ensemble.type_parcours == "cycle":
        membres = tuple(sorted(membres, key=lambda membre: membre.cle_numero))
    return [(membre, par_slug_editorial[membre.scenario]) for membre in membres]


def role_membre_parcours(membre: MembreParcours, ensemble: Parcours) -> str:
    """Produit la légende éditoriale d'un épisode dans une carte ou une fiche."""
    if ensemble.type_parcours == "miroir":
        return membre.role
    etiquette = f"Épisode {membre.numero} · {LIBELLES_RELATION_PARCOURS[membre.relation or 'principal']}"
    if membre.rattache_a:
        parent = next(item for item in ensemble.membres if item.scenario == membre.rattache_a)
        etiquette += f" de l’épisode {parent.numero}"
    return f"{etiquette} — {membre.role}"


def section_parcours(rendu: Rendu, par_slug_editorial: dict[str, Uchronie], uchronies: list[Uchronie]) -> str:
    """Rend les cycles, miroirs et les pages générées des motifs structurants."""
    groupes: list[str] = []
    for type_parcours, titre, introduction in (
        ("cycle", "Cycles", "Des continuités à lire dans leur ordre narratif."),
        ("miroir", "Miroirs", "Des scénarios qui se répondent sans former une suite."),
    ):
        cartes = []
        for ensemble in sorted(
            (parcours for parcours in rendu.parcours.values() if parcours.type_parcours == type_parcours),
            key=lambda parcours: parcours.titre,
        ):
            membres = [uchronie for _, uchronie in membres_parcours(ensemble, par_slug_editorial)]
            compteur = f"{len(membres)} épisodes" if type_parcours == "cycle" else f"{len(membres)} scénarios en regard"
            cartes.append(
                f"""<a class="parcours" href="{rendu.lien_parcours(ensemble.identifiant)}">
<span class="parcours-visuel">{rendu.image_parcours(ensemble, membres, "parcours-image")}</span>
<span class="parcours-corps"><p class="meta">{ensemble.libelle_type} <span class="badge badge-{ensemble.niveau_editorial}">{LIBELLES_NIVEAU.get(ensemble.niveau_editorial, ensemble.niveau_editorial)}</span></p>
<h3>{html.escape(ensemble.titre)}</h3>
<p class="question">{html.escape(ensemble.question)}</p>
<p class="compteur">{html.escape(compteur)}</p></span></a>"""
            )
        if cartes:
            groupes.append(
                f'<div class="parcours-groupe"><div class="section-tete"><h3>{titre}</h3><p>{introduction}</p></div>'
                f'<div class="grille-parcours">{"".join(cartes)}</div></div>'
            )
    motifs = scenarios_par_motif(uchronies, rendu.motifs)
    cartes_motifs = []
    for motif in sorted(rendu.motifs.values(), key=lambda item: item.titre):
        membres = motifs.get(motif.identifiant, [])
        if not membres:
            continue
        cartes_motifs.append(
            f"""<a class="parcours motif-carte" href="{rendu.lien_motif(motif.identifiant)}">
<span class="parcours-visuel">{rendu.image_motif(motif, membres, "parcours-image")}</span>
<span class="parcours-corps"><p class="meta">Motif structurant</p>
<h3>{html.escape(motif.titre)}</h3>
<p class="question">{html.escape(motif.question)}</p>
<p class="compteur">{len(membres)} {"scénario tagué" if len(membres) == 1 else "scénarios tagués"}</p></span></a>"""
        )
    if cartes_motifs:
        groupes.append(
            '<div class="parcours-groupe motifs-groupe"><div class="section-tete"><h3>Motifs</h3>'
            "<p>Les lignes de force transversales du corpus, indépendantes des parcours narratifs.</p></div>"
            f'<div class="grille-parcours">{"".join(cartes_motifs)}</div></div>'
        )
    if not groupes:
        return ""
    return f"""<section class="section" id="parcours">
<div class="section-tete"><h2>Parcours</h2><p>Les ensembles narratifs du corpus, distincts des motifs structurants.</p></div>
{"".join(groupes)}</section>"""


def section_carte_et_frise(uchronies: list[Uchronie]) -> str:
    """Rend la carte et la frise dans un unique panneau filtrant."""
    annee_min = min(uchronie.annee_divergence for uchronie in uchronies)
    annee_max = max(uchronie.annee_divergence for uchronie in uchronies)
    annee_pivot, part_passe = parametres_echelle_frise(annee_min, annee_max)
    reperes: dict[int, int] = {}
    for uchronie in uchronies:
        reperes[uchronie.annee_divergence] = reperes.get(uchronie.annee_divergence, 0) + 1
    boutons_reperes = "".join(
        f'<button class="repere-frise" type="button" '
        f'style="left:{format_position_frise(position_logarithmique_frise(annee, annee_min, annee_max))}%" '
        f'data-annee="{annee}" '
        f'data-position="{format_position_frise(position_logarithmique_frise(annee, annee_min, annee_max))}" '
        f'aria-label="Afficher {nombre} scénario(s) dont la date repère est {libelle_annee(annee)}"></button>'
        for annee, nombre in sorted(reperes.items())
    )
    return f"""<section class="section" id="carte" aria-labelledby="titre-carte">
<div class="section-tete"><h2 id="titre-carte">Carte &amp; frise des divergences</h2><p>La frise filtre la carte, le catalogue et la recherche. Chaque date repère une divergence ou une révélation, selon la fiche.</p></div>
<div class="panneau">{mappemonde_vers_html(uchronies)}
<p class="frise-echelle">Échelle logarithmique : le passé lointain est resserré pour préserver la lisibilité des périodes récentes.</p>
<div class="frise-controles"><label class="frise-controle" for="frise-debut">De l’an <input id="frise-debut" type="range" min="0" max="{POSITION_MAX_FRISE:g}" step="0.01" value="0" data-annee-min="{annee_min}" data-annee-max="{annee_max}" data-annee-pivot="{annee_pivot}" data-part-passe="{part_passe:g}" aria-valuetext="{html.escape(libelle_annee(annee_min))}"></label><label class="frise-controle" for="frise-fin">à l’an <input id="frise-fin" type="range" min="0" max="{POSITION_MAX_FRISE:g}" step="0.01" value="{POSITION_MAX_FRISE:g}" data-annee-min="{annee_min}" data-annee-max="{annee_max}" data-annee-pivot="{annee_pivot}" data-part-passe="{part_passe:g}" aria-valuetext="{html.escape(libelle_annee(annee_max))}"></label><output class="frise-sortie" id="frise-sortie" for="frise-debut frise-fin"></output></div>
<div class="frise-rail" aria-hidden="true">{boutons_reperes}</div>
<div class="frise-bornes"><span>{html.escape(libelle_annee(annee_min))}</span><span>{html.escape(libelle_annee(annee_max))}</span></div></div></section>"""


def groupe_filtre(
    filtre: str,
    titre: str,
    neutre: str,
    vocabulaire: Sequence[tuple[str, str]],
    presentes: set[str],
) -> GroupeFiltre:
    """Ne retient que les valeurs réellement présentes, dans l'ordre du vocabulaire."""
    return GroupeFiltre(
        filtre, titre, neutre, [(valeur, libelle) for valeur, libelle in vocabulaire if valeur in presentes]
    )


def chips_html(groupe: GroupeFiltre) -> str:
    """Rend un groupe de boutons de filtre ; le bouton neutre, actif par défaut, ne filtre rien."""
    boutons = [
        f'<button class="chip" type="button" data-filtre="{groupe.filtre}" data-valeur="" '
        f'aria-pressed="true">{html.escape(groupe.neutre)}</button>'
    ]
    boutons += [
        f'<button class="chip" type="button" data-filtre="{groupe.filtre}" data-valeur="{valeur}" '
        f'aria-pressed="false">{html.escape(libelle)}</button>'
        for valeur, libelle in groupe.valeurs
    ]
    return (
        f'<div class="chips-groupe"><span class="chips-titre">{html.escape(groupe.titre)}</span>'
        f"{''.join(boutons)}</div>"
    )


def personnages_filtres(uchronies: Sequence[Uchronie]) -> list[str]:
    """Retourne les personnages disponibles, dans un ordre de recherche naturel."""
    personnages = {nom for uchronie in uchronies for nom in noms_personnages(uchronie)}
    return sorted(personnages, key=lambda nom: unicodedata.normalize("NFD", nom).casefold())


def filtre_personnage_html(personnages: Sequence[str]) -> str:
    """Rend une saisie avec suggestions, plutôt qu'une longue liste de puces libres."""
    if not personnages:
        return ""
    options = "".join(f'<option value="{html.escape(personnage, quote=True)}"></option>' for personnage in personnages)
    return f"""<label class="filtre-personnage" for="personnage"><span>Personnage</span>
<input id="personnage" type="search" list="personnages" autocomplete="off" placeholder="Ex. de Gaulle">
</label><datalist id="personnages">{options}</datalist>"""


def barre_filtres_html(
    groupes: list[GroupeFiltre],
    placeholder: str,
    libelle_compteur: str,
    avec_disponibles: bool = True,
    personnages: Sequence[str] = (),
    avec_ordre: bool = False,
    chips_supplementaires: str = "",
) -> str:
    """Rend la barre partagée par le catalogue et l'atelier : recherche, facettes et compteur vivant.

    L'ordre du DOM est contraint par `.filtre-input:checked ~ .outils .filtre` : la case
    à cocher doit précéder `.outils` et rester sa sœur.
    """
    bascule = '<input class="filtre-input" id="filtre-disponibles" type="checkbox">' if avec_disponibles else ""
    etiquette = (
        '<label for="filtre-disponibles" class="filtre">Scénarios disponibles</label>' if avec_disponibles else ""
    )
    ordre = (
        '<div class="chips-groupe chips-ordre"><span class="chips-titre">Classer</span>'
        '<button class="chip critere-catalogue" type="button" data-critere-catalogue="divergence" '
        'aria-pressed="true">Date de divergence</button>'
        '<button class="chip critere-catalogue" type="button" data-critere-catalogue="ajout" '
        'aria-pressed="false">Date d’ajout</button>'
        '<button class="chip ordre-catalogue" id="ordre-catalogue" type="button" '
        'aria-pressed="false">Divergences : anciennes d’abord</button></div>'
        if avec_ordre
        else ""
    )
    filtre_personnage = filtre_personnage_html(personnages)
    return (
        f'{bascule}<div class="outils"><input id="recherche" type="search" '
        f'aria-label="Rechercher un scénario" placeholder="{html.escape(placeholder, quote=True)}">'
        f"{filtre_personnage}{etiquette}</div>"
        f'<div class="chips">{"".join(chips_html(groupe) for groupe in groupes)}{ordre}{chips_supplementaires}'
        f'<output class="chips-sortie" data-libelle="{html.escape(libelle_compteur, quote=True)}"></output></div>'
    )


def sections_par_classe_html(
    rendu: Rendu,
    uchronies: list[Uchronie],
    classes: list[str],
    avec_message_vide: bool = True,
) -> str:
    """Groupe les cartes filtrables par classe ; le JS masque les groupes devenus vides."""
    par_classe: dict[str, list[Uchronie]] = {}
    for uchronie in uchronies:
        par_classe.setdefault(uchronie.classe, []).append(uchronie)
    sections = []
    for classe in classes:
        elements = par_classe.get(classe, [])
        if not elements and not avec_message_vide:
            continue
        contenu = "".join(rendu.carte(uchronie) for uchronie in elements) or (
            '<p class="classe-vide">Aucune uchronie n’est encore classée dans cette catégorie.</p>'
        )
        sections.append(
            f'<section class="classe"><h3>{html.escape(classe)}</h3><div class="grille">{contenu}</div></section>'
        )
    return "".join(sections)


def section_catalogue(rendu: Rendu, uchronies: list[Uchronie], classes: list[str]) -> str:
    """Rend le catalogue intégral, groupé par classe et filtrable."""
    groupes = [
        groupe_filtre(
            "niveau",
            "Niveau",
            "Tous",
            [(niveau, LIBELLES_NIVEAU[niveau]) for niveau in NIVEAUX],
            {item.niveau for item in uchronies},
        ),
        groupe_filtre("periode", "Période", "Toutes", PERIODES, {item.periode_filtre for item in uchronies}),
    ]
    return f"""<section class="section" id="catalogue">
<div class="section-tete"><h2>Catalogue intégral</h2><p>Les {len(uchronies)} fiches du corpus, filtrables par niveau éditorial, période et personnage.</p></div>
{barre_filtres_html(groupes, "Rechercher : Minitel, Commune, nucléaire…", "scénario(s)", personnages=personnages_filtres(uchronies), avec_ordre=True)}
{sections_par_classe_html(rendu, uchronies, classes)}</section>"""


def page_accueil(
    rendu: Rendu,
    uchronies: list[Uchronie],
    classes: list[str],
    par_slug_editorial: dict[str, Uchronie],
) -> str:
    """Assemble la page d'accueil comme une entrée éditoriale."""
    developpes = sum(1 for uchronie in uchronies if uchronie.developpe)
    hero = f"""<section class="hero">
<p class="surtitre">Histoires alternatives du monde</p>
<h1>Ce qui aurait pu<br>advenir.</h1>
<p class="intro">{len(uchronies)} divergences historiques imaginées, classées et développées en français — de la nuit d’Alésia aux capitales suspendues en orbite. Un canon resserré, une bibliothèque abondante, un atelier ouvert.</p>
<div class="hero-actions"><button class="action" id="tirage-aleatoire" type="button">Scénario aléatoire</button><a class="action-secondaire" href="#catalogue">Catalogue intégral</a><span class="hero-chiffres">{developpes} scénarios développés · {len(rendu.parcours)} parcours</span></div>
<a class="tirage" id="tirage-resultat" href="#" hidden><span class="tirage-vignette"></span><span class="tirage-texte"><span class="meta">Le hasard propose · <span class="tirage-numero"></span></span><span class="tirage-titre"></span></span><span class="tirage-action">Lire →</span></a>
</section>"""
    return "".join(
        (
            hero,
            section_canon(rendu, uchronies),
            section_dernieres_publications(rendu, uchronies),
            section_parcours(rendu, par_slug_editorial, uchronies),
            section_carte_et_frise(uchronies),
            section_catalogue(rendu, uchronies, classes),
        )
    )


def couche_editoriale_html(rendu: Rendu, uchronie: Uchronie) -> str:
    """Rend la question centrale, la singularité, le conflit et les motifs."""
    blocs = []
    if uchronie.question_centrale:
        blocs.append(
            f'<div class="editorial-question"><p class="etiquette">Question centrale</p>'
            f'<p class="question">{html.escape(uchronie.question_centrale)}</p></div>'
        )
    paires = []
    if uchronie.singularite:
        paires.append(("Singularité", uchronie.singularite))
    if uchronie.conflit_structurant:
        paires.append(("Conflit structurant", uchronie.conflit_structurant))
    if paires:
        colonnes = "".join(
            f'<div><p class="etiquette">{etiquette}</p><p class="editorial-texte">{html.escape(texte)}</p></div>'
            for etiquette, texte in paires
        )
        blocs.append(f'<div class="editorial-colonnes">{colonnes}</div>')
    if uchronie.motifs:
        puces = "".join(
            f'<a class="puce" href="{rendu.lien_motif(motif)}">{html.escape(rendu.libelle_motif(motif))}</a>'
            for motif in uchronie.motifs
        )
        blocs.append(f'<div><p class="etiquette">Motifs structurants</p><div class="puces">{puces}</div></div>')
    return f'<div class="editorial">{"".join(blocs)}</div>' if blocs else ""


def parcours_fiche_html(rendu: Rendu, uchronie: Uchronie) -> str:
    """Rend les appartenances explicites d'une fiche à des parcours."""
    appartenances = rendu.parcours_de(uchronie.slug_editorial)
    if not appartenances:
        return ""
    lignes = "".join(
        f'<li><span class="etiquette">{ensemble.libelle_type}</span> '
        f'<a href="{rendu.lien_parcours(ensemble.identifiant)}">{html.escape(ensemble.titre)}</a>'
        f'<span class="parcours-role">{html.escape(role_membre_parcours(membre, ensemble))}</span></li>'
        for ensemble, membre in appartenances
    )
    return f'<section class="parcours-fiche"><h2>Dans les parcours</h2><ul>{lignes}</ul></section>'


def faits_html(rendu: Rendu, uchronie: Uchronie) -> str:
    """Rend la ligne de faits : date, lieu, personnages et classifications."""
    faits = [
        f'<span class="fait"><span class="fait-cle">{uchronie.libelle_ancrage_temporel}</span> '
        f"{html.escape(libelle_date_divergence(uchronie.date_divergence, uchronie.precision_date))}</span>"
    ]
    lieux = lieux_divergence_vers_html(uchronie.lieux_divergence)
    if lieux:
        faits.append(lieux)
    if uchronie.personnages or uchronie.personnages_libres:
        cites = [rendu.personnage_html(personnage) for personnage in uchronie.personnages]
        cites += [html.escape(libelle) for libelle in uchronie.personnages_libres]
        faits.append(f'<span class="fait"><span class="fait-cle">Personnages</span> {" · ".join(cites)}</span>')
    if uchronie.organisations or uchronie.organisations_libres:
        cites = [rendu.entite_html(organisation) for organisation in uchronie.organisations]
        cites += [html.escape(libelle) for libelle in uchronie.organisations_libres]
        faits.append(f'<span class="fait"><span class="fait-cle">Organisations</span> {" · ".join(cites)}</span>')
    if uchronie.lieux_cites or uchronie.lieux_libres:
        cites = [rendu.entite_html(lieu) for lieu in uchronie.lieux_cites]
        cites += [html.escape(libelle) for libelle in uchronie.lieux_libres]
        faits.append(f'<span class="fait"><span class="fait-cle">Lieux cités</span> {" · ".join(cites)}</span>')
    if uchronie.echelle:
        faits.append(
            '<span class="fait"><span class="fait-cle">Échelle</span> '
            f"{html.escape(LIBELLES_ECHELLE.get(uchronie.echelle, uchronie.echelle))}</span>"
        )
    if uchronie.plausibilite:
        faits.append(
            '<span class="fait"><span class="fait-cle">Plausibilité</span> '
            f"{html.escape(LIBELLES_PLAUSIBILITE.get(uchronie.plausibilite, uchronie.plausibilite))}</span>"
        )
    if uchronie.dominantes:
        dominantes = ", ".join(LIBELLES_DOMINANTE.get(valeur, valeur) for valeur in uchronie.dominantes)
        faits.append(f'<span class="fait"><span class="fait-cle">Dominantes</span> {html.escape(dominantes)}</span>')
    if uchronie.origine_alternative:
        faits.append(
            '<span class="fait"><span class="fait-cle">Origine de la réalité alternative</span> '
            f"{html.escape(uchronie.origine_alternative)}</span>"
        )
    return f'<div class="faits">{"".join(faits)}</div>'


def sommaire_html(titres: list[Titre], premisse: bool, sources: bool) -> str:
    """Rend le sommaire repliable des scénarios longs."""
    entrees = ['<a href="#premisse">Prémisse complète</a>'] if premisse else []
    entrees += [f'<a href="#{titre.ancre}">{html.escape(titre.texte)}</a>' for titre in titres]
    if sources:
        entrees.append('<a href="#sources">Sources et bibliographie</a>')
    if len(entrees) < 2:
        return ""
    return f"""<aside class="sommaire">
<button class="sommaire-bascule" type="button" aria-expanded="true" aria-controls="sommaire-liens">Sommaire <span aria-hidden="true">−</span></button>
<nav id="sommaire-liens" aria-label="Sommaire du scénario">{"".join(entrees)}</nav></aside>"""


def trouve_apparentes(
    rendu: Rendu,
    uchronie: Uchronie,
    par_slug_editorial: dict[str, Uchronie],
    motifs: dict[str, list[Uchronie]],
) -> list[tuple[str, Uchronie]]:
    """Rassemble les voisins d'une fiche et la raison qui les rapproche d'elle.

    Les rapprochements sont lus dans les motifs plutôt que recopiés dans chaque
    fiche. Un lien explicite reste prioritaire lorsqu'une fiche en déclare un.
    """
    voisins: dict[str, tuple[str, Uchronie]] = {}

    def retiens(raison: str, voisin: Uchronie) -> None:
        if voisin.slug_editorial != uchronie.slug_editorial:
            voisins.setdefault(voisin.slug_editorial, (raison, voisin))

    for slug in uchronie.apparentes:
        if slug in par_slug_editorial:
            retiens("Scénario apparenté", par_slug_editorial[slug])
    for motif in uchronie.motifs:
        raison = f"Même motif · {rendu.libelle_motif(motif)}"
        for voisin in motifs.get(motif, []):
            retiens(raison, voisin)
    return list(voisins.values())


def apparentes_html(
    rendu: Rendu,
    uchronie: Uchronie,
    par_slug_editorial: dict[str, Uchronie],
    motifs: dict[str, list[Uchronie]],
) -> str:
    """Rend les scénarios apparentés, chacun accompagné de ce qui le rapproche."""
    voisins = trouve_apparentes(rendu, uchronie, par_slug_editorial, motifs)
    if not voisins:
        return ""
    cartes = "".join(
        f'<a class="voisin" href="{rendu.lien_fiche(voisin)}">{rendu.image(voisin, "voisin-image", "")}'
        f'<span><span class="meta">{html.escape(raison)}</span>'
        f'<span class="voisin-titre">{html.escape(voisin.titre)}</span></span></a>'
        for raison, voisin in voisins[:3]
    )
    return f'<section class="section apparentes"><h2>Scénarios apparentés</h2><div class="grille-voisins">{cartes}</div></section>'


def dossier_relatif(uchronie: Uchronie) -> str:
    """Chemin du dossier de la fiche, tel qu'on le désigne dans le dépôt."""
    return f"scenarios_par_classe/{uchronie.dossier.parent.name}/{uchronie.dossier.name}"


def entete_prompt(uchronie: Uchronie) -> str:
    """Identité de la fiche, commune aux prompts de production."""
    lignes = [
        f"Fiche : n° {uchronie.identifiant} — {uchronie.titre}",
        f"Classe : {uchronie.classe}",
        f"Dossier : {dossier_relatif(uchronie)}/",
        f"{uchronie.libelle_ancrage_temporel} : {libelle_date_divergence(uchronie.date_divergence, uchronie.precision_date)}",
    ]
    if uchronie.origine_alternative:
        lignes.append(f"Origine de la réalité alternative : {uchronie.origine_alternative}")
    if uchronie.nature_date == "revelation":
        lignes.append(
            "La révélation ne crée pas cette réalité : ne confonds pas sa date avec l’origine du monde alternatif."
        )
    if uchronie.lieux_divergence:
        lignes.append("Lieux : " + " · ".join(lieu.nom for lieu in uchronie.lieux_divergence))
    if uchronie.personnages or uchronie.personnages_libres:
        lignes.append("Personnages : " + " · ".join(noms_personnages(uchronie)))
    if uchronie.organisations or uchronie.organisations_libres:
        lignes.append("Organisations : " + " · ".join(noms_organisations(uchronie)))
    if uchronie.lieux_cites or uchronie.lieux_libres:
        lignes.append("Lieux cités : " + " · ".join(noms_lieux_cites(uchronie)))
    return "\n".join(lignes)


def consignes_personnages_fictifs() -> str:
    """Règles éditoriales communes à la création et à la reprise des personnages."""
    return """Personnages fictifs et groupes humains
- Pars du contexte historique et sociologique — époque, territoire, milieu social, profession et institution — avant d'inventer les individus. Ne compose jamais un groupe pour atteindre une parité ou une diversité visible, et ne l'homogénéise pas non plus par réflexe.
- Examine la composition globale de tout collectif fictif : équipe, administration, unité militaire, laboratoire, entreprise, rédaction, famille, village ou mouvement politique. Des personnes chacune possibles peuvent former ensemble un groupe statistiquement invraisemblable.
- Respecte les biais réels du cadre : métiers très masculins ou très féminins, viviers administratifs fermés, régions peu immigrées, espaces urbains métissés, hiérarchies et endogamies professionnelles. Une anomalie importante doit avoir une raison diégétique explicite ; une divergence ancienne peut naturellement modifier ce cadre.
- Conserve les femmes et les personnes minoritaires là où leur présence est normale ou où leur parcours individuel est plausible. Ne les réduis ni à un signe de diversité, ni à des porte-parole obligés de leur origine, de leur religion ou de leur sexe ; un personnage peut simplement exercer son métier.
- Respecte la géographie et les générations : migrations, concentrations locales, prénoms, patronymes, études, métiers, nombre d'enfants et rapports hiérarchiques doivent correspondre autant que possible au lieu, à l'année de naissance et au milieu. Une concentration inhabituelle comme une absence notable doit être justifiée par le récit.
- Choisis les noms à partir de l'année de naissance, de la région, de l'origine familiale éventuelle, de la classe sociale, de la génération migratoire et du contexte linguistique ou religieux pertinent. Évite les automatismes et les répétitions : ni une succession de Claire, Anne, Marie, Isabelle ou Catherine, ni des personnages maghrébins systématiquement nommés Karim, Samir, Bensaïd, Benali, Haddad ou Mansour. Évite aussi les patronymes français passe-partout répétés sans raison, tels que Martin, Dupont ou Durand.
- Ne modifie jamais un personnage historique pour ajuster une distribution. Quand un groupe doit être corrigé, conserve si possible le personnage atypique qui fonctionne et corrige plutôt les autres membres ou explicite sa place dans le monde alternatif."""


def consignes_entites() -> str:
    """Règles communes de création des fiches d'organisations et institutions."""
    return """Entités documentées
- Cite chaque organisation, institution, entreprise, mouvement, groupe, État ou média décisif dans `entites.organisations`, et chaque lieu cité dans `entites.lieux`, par le slug d'un dossier `entites/<slug>/`.
- Crée ou réemploie cette fiche avec `schema_version: 1`, `slug`, `nom` et `type`. Ajoute les variantes de nom en `alias`, une `qualite` brève si elle éclaire le rôle de l'entité, et ses liens Wikipédia ou Wikidata lorsqu'ils sont sûrs.
- Une entité locale, inventée ou de passage peut rester dans `entites.organisations_libres` ou `entites.lieux_libres` sous son nom affiché, mais dès qu'elle revient dans un second scénario elle doit obtenir sa propre fiche. Ne laisse jamais en texte libre le `nom` ou l'`alias` d'une entité documentée."""


def prompt_scenario(uchronie: Uchronie, premisse: str) -> str:
    """Prompt de rédaction du scénario, interpolé avec les données de la fiche.

    Le texte ne contient volontairement aucune accolade littérale : c'est une f-string.
    """
    notes_conception = (
        f"""

Notes de conception
{uchronie.notes_conception}
"""
        if uchronie.notes_conception
        else ""
    )

    return f"""Tu travailles dans le dépôt des Uchronies. Rédige le scénario complet de cette fiche, en français, dans le fichier `scenario.md` de son dossier. La prémisse est le contrat du texte : elle ne se réécrit pas, elle se déploie.

{entete_prompt(uchronie)}

Prémisse
{premisse}{notes_conception}

Plan attendu
Le corpus suit un plan constant, du plus ancien scénario au plus récent. Respecte-le.

1. Première ligne : `# {uchronie.titre}`, identique au titre de la fiche. Le générateur le retire pour ne pas le répéter sous le titre de la page.
2. Un préambule en `##` — `## Prologue — …` ou `## Principe général` — qui pose l'enjeu en quelques paragraphes. Ajoute au besoin `## Repères historiques établis avant la divergence` pour séparer nettement le socle réel de la branche alternative.
3. `# I. Le point de divergence — …`, avec `## La situation historique établie` puis `## La divergence`, datée et située précisément. C'est le seul endroit où l'écart au réel est décidé ; tout le reste doit en découler. Pour une fiche dont l’ancrage est une révélation, distingue dans ce chapitre l’origine de la réalité alternative et sa découverte, sans faire de la publication la création de cette réalité ni inventer une date d’origine inconnue.
4. Des chapitres chronologiques, de `# II.` à `# XII.` environ, titrés `# <chiffre romain>. <plage d'années> — <thème>`. Chaque chapitre se découpe en `##`, et en `###` lorsqu'une scène concrète éclaire mieux qu'un exposé. Avance par périodes : conséquences immédiates, moyen terme, long terme.
5. Un ou deux chapitres thématiques quand la matière l'exige — les factions en présence, la société et la culture transformées, ou les effets imprévus et les résistances. Ils portent un chiffre romain comme les autres.
6. `# État final — <date précise>` : le monde arrêté à un jour donné. Institutions, société, économie, armée, place de la France, et les tensions restées ouvertes.
7. `# Conclusion — Ce que la France a gagné, perdu et déformé` : le bilan narratif, sans morale plaquée.

Écriture
- Vise 600 à 900 lignes. Un texte court n'est pas un scénario développé, c'est une prémisse allongée.
- Incarne : des personnes nommées, des institutions, des lois, des dates, des lieux, des chiffres. Évite le résumé encyclopédique désincarné.
- Reste politiquement et matériellement plausible dans les limites de la prémisse. Pas d'anachronisme non justifié, pas de seconde divergence gratuite pour se sortir d'une impasse.
- Distingue toujours ce qui est historiquement établi de ce qui bifurque.
- Montre les résistances, les contradictions et les effets imprévus : une réussite doit coûter quelque chose à quelqu'un.
- Écris en français ; tiens le même régime de temps d'un bout à l'autre du texte.

{consignes_personnages_fictifs()}

{consignes_entites()}

Markdown accepté
Le rendu du site ne comprend que : les titres `#`, `##` et `###`, les paragraphes, les listes commençant par un tiret ou une astérisque, les citations introduites par un chevron, les séparateurs faits de trois tirets, le gras, l'italique, les liens HTTP(S) et les blocs de code délimités par trois accents graves. Pas de tableaux, pas de `####`, pas de HTML. Et seuls les `#` placés après le titre initial, ainsi que les `##` qui les précèdent, alimentent le sommaire de la page : les chapitres doivent donc être des `#`, jamais des `##`.

Fiche à mettre à jour
Quand le texte est écrit, ouvre `fiche.yaml` et mets `publication.format` à `scenario`. Un scénario développé ne peut pas rester en `publication.statut: a_developper` — `uchronies-verifier` le refuse : passe-le à `publie`, ou à `a_revoir` si tu sais déjà que le texte devra être repris, et renseigne alors son bloc `revision`. Ne touche ni à `numero`, ni à `slug`, ni à `publication.niveau_editorial` sans décision éditoriale explicite : une promotion en `bibliotheque` ou en `canon` exige `editorial.question_centrale`, `editorial.singularite` et des motifs structurants déclarés dans `motifs.yaml`. Le reste de la fiche — date, lieux, personnages, classement, relations, jaquette — se prépare avec le second prompt de ce bloc.

Vérification
Lance `uchronies-verifier`, puis `uchronies-generer --sortie public`. Ne modifie jamais à la main `public/` ni `site_uchronies/`.

Termine par un compte rendu concis : longueur du texte, chapitres retenus, date de l'état final, champs de fiche modifiés, et incertitudes historiques éventuelles."""


def prompt_fiche(uchronie: Uchronie, premisse: str) -> str:
    """Prompt d'habillage : la fiche v2, la jaquette, les lieux et les relations autour du scénario.

    Le texte ne contient volontairement aucune accolade littérale : c'est une f-string.
    """
    ouverture = (
        "Le scénario de cette fiche est écrit : produis maintenant tout ce qui l'entoure — "
        "fiche, jaquette, lieux, personnages, couche éditoriale et relations."
        if uchronie.developpe
        else "Ce prompt suppose que le `scenario.md` de cette fiche existe : écris-le d'abord "
        "avec le prompt précédent, puis reviens ici pour produire tout ce qui l'entoure — "
        "fiche, jaquette, lieux, personnages, couche éditoriale et relations."
    )
    return f"""Tu travailles dans le dépôt des Uchronies. {ouverture} Écris en français et ne touche pas au texte du scénario.

{entete_prompt(uchronie)}

Prémisse de départ
{premisse}

1. Lis `README.md`, `schemas/fiche.schema.json`, `schemas/personnage.schema.json`, `schemas/entite.schema.json`, `motifs.yaml`, le dossier `parcours/`, les dossiers `personnages/` et `entites/`, le `fiche.yaml` existant et le scénario du dossier. Mets la fiche au schéma YAML v2 ; n'ajoute aucun champ hors schéma.
2. Renseigne tous les champs de premier niveau requis : `schema_version: 2`, `numero`, `slug`, `titre`, `resume`, `date_divergence`, `precision_date`, `source_idee`, `publication`, `classement` et `relations`. Reprends le numéro et le slug existants ; n'en invente pas. Les deux listes `relations.variantes` et `relations.scenarios_apparentes` sont toujours présentes, même vides.
3. Respecte les vocabulaires fermés du schéma : `source_idee.type` et son `support`, `publication.format`, `publication.statut`, `publication.niveau_editorial`, puis `classement.plausibilite`, `classement.echelle`, `classement.dominantes` et `classement.tonalites`. Si aucune autre origine n'est connue, `source_idee` vaut `type: originale` avec `auteur: moi`.
4. Le `resume` et la `premisse_complete` doivent décrire le scénario réellement écrit, et non l'intention de départ. Relis le texte avant de les rédiger. Le résumé reste bref et précis : la divergence, puis sa conséquence principale.
5. Détermine le véritable point de divergence — celui du chapitre I — et non la date où se déroule l'essentiel du récit. Vérifie-la lorsqu'il s'agit d'un fait réel. Utilise la date ISO la plus précise qui soit certaine, `AAAA`, `AAAA-MM` ou `AAAA-MM-JJ`, avec une année négative comme `-0052` pour 52 av. J.-C., et accorde `precision_date` : `annee`, `mois` ou `jour`. N'invente jamais un jour ni un mois. Préserve le bloc `ancrage_temporel` lorsqu’il existe : si sa `nature` est `revelation`, `date_divergence` date cette révélation et son `origine` décrit la réalité antérieure, sans les confondre.
6. Ajoute un ou plusieurs `lieux_divergence` : le lieu exact, ou le plus représentatif, de l'événement divergent. Chaque entrée porte `nom`, `latitude` et `longitude` en degrés décimaux vérifiés, la latitude entre -90 et 90 et la longitude entre -180 et 180 ; `commune` et `pays` restent facultatifs. N'utilise pas un lieu vague quand un lieu précis est identifiable. Renseigne les personnes décisives du récit. Chacune se cite dans `entites.personnages` par le slug d'un dossier `personnages/<slug>/` : crée ou réemploie sa fiche, avec `schema_version: 1`, `slug`, `nom`, `fictif`, la `qualite` en une ligne d'au plus 100 caractères, `naissance` et `mort` si elles sont sûres, les `alias` qui la désignent ailleurs, le `nom_de_tri` sous lequel l'index doit la ranger lorsque ce n'est pas son nom affiché, et `liens.wikipedia` pour une personne réelle connue. Un personnage inventé qui décalque une figure réelle ou une autre fiche déclare `inspire_de`. Le site ne publie un personnage fictif que s'il est une incarnation ou apparaît dans au moins deux scénarios ; sinon son dossier reste dans le dépôt sans page ni lien, et la fiche du scénario affiche son nom en clair. Deux fiches ne peuvent pas renvoyer au même article Wikipédia : c'est le même personnage, à fusionner en gardant l'autre libellé en `alias`. Un portrait se dépose sous `portrait.png`, `portrait.jpg` ou `portrait.webp` dans le dossier du personnage, avec sa provenance dans `credit_portrait` ; ne publie une photographie que si sa licence le permet. Les figurants d'un seul récit restent dans `entites.personnages_libres` sous leur nom affiché — mais un figurant cité par deux scénarios doit devenir une fiche, sans quoi `uchronies-verifier` échoue.
7. Renseigne `classement` d'après le texte : la plausibilité, l'échelle, les dominantes et les tonalités que le scénario porte effectivement, pas celles qu'on aurait aimé lui donner.
8. Ne promeus pas la fiche sans décision éditoriale explicite. En `bibliotheque` ou en `canon`, le bloc `editorial` est obligatoire : `question_centrale`, `singularite`, et un à trois `motifs` structurants pris parmi les identifiants déclarés dans `motifs.yaml`. Choisis-les parce qu'ils décrivent réellement la tension du scénario, jamais pour le rattacher artificiellement à une collection. N'en invente aucun : un motif inconnu fait échouer la vérification et la génération. `conflit_structurant` est vivement recommandé. Si la fiche est `a_revoir`, renseigne son bloc `revision` avec sa `categorie`, `format` ou `developpement`, et ses `problemes`.
9. Relie la fiche au corpus. `relations.variantes` est directionnel : une variante pointe vers son scénario canonique. `relations.scenarios_apparentes` est réciproque : le lien se déclare dans les deux fiches. Les proximités éditoriales ordinaires se déclarent dans `editorial.motifs`, avec un identifiant présent dans `motifs.yaml`. Un cycle ou un miroir se déclare seulement dans son propre dossier `parcours/<id>/fiche.yaml` ; ne le recopie jamais dans la fiche du scénario.
10. Crée une jaquette originale au format portrait, environ 2:3, évocatrice de cette uchronie et cohérente avec son époque. Ni titre, ni texte, ni logo, ni signature. Enregistre-la en PNG sous le nom `jaquette.png` dans le dossier du scénario ; le générateur conserve ce fichier source et publie automatiquement une version WebP redimensionnée. Si tu ne peux pas produire l'image, fournis un prompt d'image détaillé prêt à l'emploi et signale clairement que `jaquette.png` reste à créer.
11. Ajoute un fichier `sources.md` dans le dossier lorsque le scénario s'appuie sur des faits vérifiables : sa bibliographie s'affiche au bas de la fiche.
12. Vérifie avec `uchronies-verifier`, puis génère avec `uchronies-generer --sortie public`. Ne modifie jamais à la main `public/` ni `site_uchronies/`.

Termine par un compte rendu concis : champs renseignés ou corrigés, date et précision retenues, lieux et coordonnées, motifs et relations ajoutés, statut éditorial conservé ou modifié, et incertitudes éventuelles."""


def prompt_revision(uchronie: Uchronie, premisse: str) -> str:
    """Prompt de remise à niveau d'un scénario existant jusqu'à publication."""
    diagnostic = ""
    if uchronie.revision_problemes or uchronie.revision_priorites:
        remarques = uchronie.revision_problemes + uchronie.revision_priorites
        diagnostic = (
            "\nDiagnostic déjà signalé dans la fiche\n" + "\n".join(f"- {remarque}" for remarque in remarques) + "\n"
        )
    return f"""Tu travailles dans le dépôt des Uchronies. Remets à niveau ce scénario déjà rédigé pour qu'il soit publiable : réécris ce qui doit l'être, corrige ce qui est faux ou faible, mets tous les fichiers de son dossier en cohérence et ne considère la tâche terminée qu'après les vérifications. Écris en français. La prémisse est le contrat éditorial : ne la remplace pas par une autre idée ; si le texte s'en est écarté, ramène-le à elle par une chaîne causale convaincante.

{entete_prompt(uchronie)}

Prémisse de départ
{premisse}

{consignes_personnages_fictifs()}

{consignes_entites()}

État éditorial actuel
- `publication.format` : `{uchronie.format_editorial}`
- `publication.statut` : `{uchronie.statut}`
- `publication.niveau_editorial` : `{uchronie.niveau}`
{diagnostic}
Méthode de reprise
1. Lis d'abord `README.md`, `schemas/fiche.schema.json`, `schemas/personnage.schema.json`, `schemas/entite.schema.json`, `motifs.yaml`, le dossier `parcours/`, les dossiers `personnages/` et `entites/`, le `fiche.yaml`, tous les textes du scénario — `scenario.md`, les noms historiques pris en charge et les variantes `scenario-<n>.md` — ainsi que `sources.md` s'il existe. Lis aussi quelques scénarios publiés comparables de la même période ou de la même échelle : ils servent de niveau d'exigence, pas de texte à imiter ou à recopier.
2. Établis un diagnostic de travail avant de réécrire : promesse de la prémisse, point de divergence réel et daté, maillons causaux manquants, passages génériques, anachronismes, effets sans coût, personnages ou institutions sans rôle, fins qui n'arrêtent pas réellement le monde décrit. Traite en priorité le diagnostic déjà présent dans la fiche, sans t'y limiter.
3. Vérifie les faits qui conditionnent la branche alternative. Ne forge ni citation, ni chiffre, ni loi, ni source. Lorsqu'une donnée reste incertaine, reformule prudemment ou signale l'incertitude dans `sources.md` plutôt que d'inventer une précision.
4. Audite les personnages fictifs et les collectifs avant de les réécrire : composition globale, noms répétés ou génériques, cohérence avec l'époque, le lieu, la profession et l'institution. Préserve les personnages historiques et les exceptions individuelles qui fonctionnent ; corrige le groupe, le nom ou l'explication diégétique lorsque c'est nécessaire.
5. Réécris `scenario.md` en profondeur là où c'est nécessaire. Le résultat doit être un véritable scénario de 600 à 900 lignes, pas une succession de conséquences affirmées. Il commence exactement par `# {uchronie.titre}`, puis comprend un préambule en `##`, `# I. Le point de divergence — …` avec le socle réel et la divergence précise, des chapitres chronologiques de `# II.` à environ `# XII.`, `# État final — <date précise>`, puis `# Conclusion — Ce que la France a gagné, perdu et déformé`.
6. Fais porter chaque bascule par des acteurs, des institutions, des contraintes matérielles et des choix datés. Distingue le réel de la branche alternative ; montre résistances, inerties, intérêts opposés, coûts et effets imprévus. Ne fais ni de la France le centre automatique du monde, ni d'une victoire une solution sans contrepartie. L'état final doit être situé à un jour donné et décrire concrètement institutions, société, économie, armée, place internationale et tensions ouvertes.
7. Respecte le Markdown pris en charge : titres `#`, `##`, `###`, paragraphes, listes, citations, séparateurs, emphase, liens HTTP(S) et blocs de code. Pas de tableaux, pas de `####`, pas de HTML. Les chapitres du sommaire sont les titres `#` : ne les remplace pas par des `##`.
8. Mets à jour `fiche.yaml` à partir du scénario corrigé, sans inventer de métadonnées. Vérifie le schéma v2, le résumé, la prémisse complète, la date et sa précision, les lieux et coordonnées, les personnages, le classement, les relations, l'éditorial et les motifs. Conserve `numero`, `slug` et le niveau éditorial ; ne promeus jamais en `bibliotheque` ou en `canon` sans décision éditoriale explicite. Mets `publication.format` à `scenario`, `publication.statut` à `publie` et `publication.date_revision` à la date réelle de la reprise ; si la remise à niveau est complète, retire le bloc `revision` devenu caduc.
9. Complète ou corrige `sources.md` quand le scénario s'appuie sur des faits vérifiables. Assure-toi qu'une `jaquette.png` portrait, originale, sans texte ni logo, existe et correspond au scénario ; crée-la si elle manque. Ne touche jamais manuellement à `public/` ni à `site_uchronies/`.
10. Lance, dans cet ordre, `uchronies-verifier`, `ruff check .`, `ruff format --check .`, `python -m pytest`, puis `uchronies-generer --sortie public`. Inspecte la page générée de cette fiche pour contrôler le sommaire, les accents et les liens. Corrige tout échec avant de terminer.

Termine par un compte rendu concis : diagnostic initial, réparations narratives et factuelles, longueur et plan final, état final retenu, fichiers et métadonnées modifiés, contrôles exécutés, et incertitudes qui subsistent."""


def outil_prompt_html(identifiant: str, resume: str, note: str, prompt: str) -> str:
    """Rend un prompt de production repliable, avec son bouton de copie."""
    return f"""<details class="prompt-outil" id="prompt-{identifiant}"><summary>{html.escape(resume)}</summary>
<p class="note">{html.escape(note)}</p>
<textarea class="prompt-texte" readonly aria-label="{html.escape(resume, quote=True)}">{html.escape(prompt)}</textarea>
<button class="action copier-prompt" type="button">Copier le prompt</button></details>"""


def page_fiche(
    rendu: Rendu,
    uchronie: Uchronie,
    par_slug_editorial: dict[str, Uchronie],
    motifs: dict[str, list[Uchronie]],
) -> str:
    """Assemble une fiche : en-tête éditorial, sommaire, texte et apparentés."""
    scenario_html, titres = scenarios_vers_html(
        uchronie.scenarios, uchronie.slug, uchronie.titre, rendu.vignettes.get(uchronie.slug), rendu.prefixe
    )
    premisse = uchronie.premisse_complete or uchronie.resume
    premisse_html = markdown_vers_html(premisse)
    jaquette = rendu.source_jaquette(uchronie)
    intro = rendu.source_intro_jaquette(uchronie)
    video = (
        f'<video class="jaquette-intro" src="{intro}" muted playsinline preload="auto" aria-hidden="true"></video>'
        if intro
        else ""
    )
    figure = (
        f'<figure class="jaquette-fiche"><div class="jaquette-cadre"><img src="{jaquette}" '
        f'alt="Jaquette du scénario : {html.escape(uchronie.titre, quote=True)}">{video}</div>'
        f"<figcaption>Jaquette du scénario</figcaption></figure>"
        if jaquette
        else ""
    )
    sources_html = (
        f'<section class="sources" id="sources"><h2>Sources et bibliographie</h2>'
        f"{markdown_vers_html(uchronie.sources)}</section>"
        if uchronie.sources
        else ""
    )
    outil_scenario = outil_prompt_html(
        "scenario",
        "Générer le prompt de rédaction du scénario",
        "Écrire scenario.md en suivant le plan du corpus.",
        prompt_scenario(uchronie, premisse),
    )
    outil_fiche = outil_prompt_html(
        "fiche",
        "Générer le prompt de fiche et d’habillage",
        "Produire la fiche, la jaquette, les lieux et les relations autour du scénario écrit.",
        prompt_fiche(uchronie, premisse),
    )
    outil_revision = (
        outil_prompt_html(
            "revision",
            "Générer le prompt de remise à niveau éditoriale",
            "Réécrire un scénario existant, compléter son habillage et le rendre publiable.",
            prompt_revision(uchronie, premisse),
        )
        if uchronie.developpe
        else ""
    )
    coulisses = f"""<details class="coulisses"><summary>Coulisses de production — source de l’idée, prompts de génération, pipeline</summary>
<div class="coulisses-corps">
<p><span class="fait-cle">Source de l’idée</span> · {html.escape(uchronie.source_idee)}</p>
<p><span class="fait-cle">Pipeline</span> · fiche validée par <code>uchronies-verifier</code>, site généré par <code>uchronies-generer</code>.</p>
{outil_scenario}
{outil_fiche}
{outil_revision}
</div></details>"""
    etat = "Scénario disponible" if uchronie.developpe else "Prémisse publiée"
    return f"""<article class="fiche" data-slug-editorial="{html.escape(uchronie.slug_editorial, quote=True)}">
<p class="fil"><a href="../index.html">Accueil</a> · <a href="../index.html#catalogue">{html.escape(uchronie.classe)}</a> · <span>Scénario {html.escape(uchronie.identifiant)}</span></p>
<div class="fiche-tete">
<div>
<p class="meta">Scénario {html.escape(uchronie.identifiant)} · {html.escape(uchronie.classe)} {rendu.badge_niveau(uchronie)}</p>
<h1>{html.escape(uchronie.titre)}</h1>
<p class="resume">{html.escape(uchronie.resume)}</p>
{faits_html(rendu, uchronie)}
{couche_editoriale_html(rendu, uchronie)}
{parcours_fiche_html(rendu, uchronie)}
</div>
{figure}
</div>
<div class="fiche-corps">
{sommaire_html(titres, bool(premisse_html), bool(uchronie.sources))}
<div class="texte">
<section class="premisse" id="premisse"><h2>Prémisse complète</h2>{premisse_html}</section>
<p class="etat">{etat}</p>
<section class="scenario"><h2>Scénario</h2>{scenario_html}</section>
{sources_html}
</div>
</div>
{apparentes_html(rendu, uchronie, par_slug_editorial, motifs)}
{coulisses}
</article>"""


def page_parcours(
    ensemble: Parcours,
    par_slug_editorial: dict[str, Uchronie],
    rendu: Rendu,
) -> str:
    """Assemble la page autonome d'un cycle ou d'un miroir."""
    membres = membres_parcours(ensemble, par_slug_editorial)
    nature = "épisodes" if ensemble.type_parcours == "cycle" else "scénarios en regard"
    tronc_commun = (
        f'<section class="texte tronc-commun">{rend_markdown(ensemble.tronc_commun, decalage=1)[0]}</section>'
        if ensemble.tronc_commun
        else ""
    )
    return f"""<article class="parcours-page">
<p class="fil"><a href="../index.html">Accueil</a> · <a href="../index.html#parcours">Parcours</a> · <span>{ensemble.libelle_type}</span></p>
<p class="meta">{ensemble.libelle_type} <span class="badge badge-{ensemble.niveau_editorial}">{LIBELLES_NIVEAU.get(ensemble.niveau_editorial, ensemble.niveau_editorial)}</span></p>
<h1>{html.escape(ensemble.titre)}</h1>
<p class="resume">{html.escape(ensemble.resume or ensemble.question)}</p>
<section class="question-motif"><h2>Question centrale</h2><p class="question">{html.escape(ensemble.question)}</p></section>
{tronc_commun}
<section class="selection-motif"><h2>{"Ordre de lecture" if ensemble.type_parcours == "cycle" else "Scénarios en regard"}</h2><p class="compteur">{len(membres)} {nature}</p><div class="grille">{"".join(rendu.carte(uchronie, role_membre_parcours(membre, ensemble)) for membre, uchronie in membres)}</div></section>
</article>"""


def page_motif(motif: Motif, membres: list[Uchronie], rendu: Rendu) -> str:
    """Assemble la page automatique qui rassemble les scénarios d'un motif."""
    return f"""<article class="parcours-page motif-page">
<p class="fil"><a href="../index.html">Accueil</a> · <a href="../index.html#parcours">Parcours</a> · <span>Motif structurant</span></p>
<p class="meta">Motif structurant</p>
<h1>{html.escape(motif.titre)}</h1>
<p class="resume">Des scénarios reliés par une même ligne de force, sans ordre de lecture imposé.</p>
<section class="question-motif"><h2>Question centrale</h2><p class="question">{html.escape(motif.question)}</p></section>
<section class="selection-motif"><h2>Scénarios reliés</h2><p class="compteur">{len(membres)} {"scénario tagué" if len(membres) == 1 else "scénarios tagués"}</p><div class="grille">{"".join(rendu.carte(uchronie) for uchronie in membres)}</div></section>
</article>"""


def apparitions_par_personnage(uchronies: list[Uchronie]) -> dict[str, list[Uchronie]]:
    """Regroupe les scénarios de chaque personnage, du plus ancien au plus récent."""
    apparitions: dict[str, list[Uchronie]] = {}
    for uchronie in sorted(uchronies, key=lambda item: (item.annee_divergence, item.cle_numero)):
        for personnage in uchronie.personnages:
            apparitions.setdefault(personnage.slug, []).append(uchronie)
    return apparitions


def dates_personnage(personnage: Personnage) -> str:
    """Rend les dates connues d'un personnage, sans rien supposer de celles qui manquent."""
    naissance = libelle_date(personnage.naissance) if personnage.naissance else ""
    mort = libelle_date(personnage.mort) if personnage.mort else ""
    if not naissance and not mort:
        return ""
    return f"{naissance} – {mort}".strip()


def pluriel(nombre: int, singulier: str, pluriel_: str | None = None) -> str:
    """Accorde un décompte figé, là où « (s) » est réservé aux compteurs vivants."""
    return f"{nombre} {singulier if abs(nombre) < 2 else (pluriel_ or singulier + 's')}"


def libelle_nature(personnage: Personnage) -> str:
    """Dit d'un mot ce que le personnage est pour le corpus."""
    return "Personnage inventé" if personnage.fictif else "Personnage historique"


def liens_personnage_html(personnage: Personnage) -> str:
    """Rend les puces de liens externes d'un personnage."""
    liens = []
    if personnage.wikipedia:
        liens.append((personnage.wikipedia, "Wikipédia"))
    if personnage.wikidata:
        liens.append((f"https://www.wikidata.org/wiki/{personnage.wikidata}", "Wikidata"))
    if not liens:
        return ""
    puces = "".join(
        f'<a class="puce" href="{html.escape(url, quote=True)}" rel="noopener noreferrer" target="_blank">{libelle}</a>'
        for url, libelle in liens
    )
    return f'<div class="puces">{puces}</div>'


def incarnations_par_personnage(personnages: dict[str, Personnage]) -> dict[str, list[Personnage]]:
    """Retourne, pour chaque figure, les personnages qui la décalquent.

    `inspire_de` est directionnel — seul le décalque nomme sa source — mais la
    figure d'origine a besoin de rassembler sa descendance.
    """
    incarnations: dict[str, list[Personnage]] = {}
    for personnage in sorted(personnages.values(), key=lambda item: item.cle_de_tri):
        if personnage.inspire_de:
            incarnations.setdefault(personnage.inspire_de, []).append(personnage)
    return incarnations


def portee_par_personnage(
    personnages: dict[str, Personnage],
    apparitions: dict[str, list[Uchronie]],
    incarnations: dict[str, list[Personnage]],
) -> dict[str, list[Uchronie]]:
    """Retourne les scénarios que chaque figure couvre, ses décalques compris.

    Une figure ne paraît pas elle-même dans les scénarios de ses incarnations,
    mais elle les traverse : l'index la compte et la classe sur cette portée.
    Un scénario qui citerait la figure et son décalque n'est compté qu'une fois.
    """
    portee: dict[str, list[Uchronie]] = {}
    for slug in personnages:
        couvertes = list(apparitions.get(slug, []))
        for incarnation in incarnations.get(slug, []):
            couvertes += apparitions.get(incarnation.slug, [])
        uniques = {uchronie.slug: uchronie for uchronie in couvertes}
        portee[slug] = sorted(uniques.values(), key=lambda item: (item.annee_divergence, item.cle_numero))
    return portee


def personnages_du_catalogue(
    personnages: dict[str, Personnage], apparitions: dict[str, list[Uchronie]]
) -> dict[str, Personnage]:
    """Retient les personnages que le site publie.

    Les figures historiques appartiennent toujours au catalogue. Une création
    fictive n'y entre que si elle est une incarnation déclarée ou si elle
    traverse au moins deux scénarios. Les autres gardent leur dossier dans le
    dépôt — le scénario en a besoin — mais ne reçoivent ni page ni lien : leur
    nom se lit en clair dans la fiche qui les cite.
    """
    return {
        slug: personnage
        for slug, personnage in personnages.items()
        if not personnage.fictif or personnage.inspire_de is not None or len(apparitions.get(slug, [])) >= 2
    }


def section_incarnations_html(
    rendu: Rendu,
    incarnations: list[Personnage],
    apparitions: dict[str, list[Uchronie]],
) -> str:
    """Rend les décalques d'une figure et les scénarios où ils paraissent."""
    if not incarnations:
        return ""
    liens = "".join(
        f'<a class="puce" href="{rendu.lien_personnage(incarnation)}">{html.escape(incarnation.nom)}</a>'
        for incarnation in incarnations
    )
    cartes = "".join(
        rendu.carte(uchronie, incarnation.nom)
        for incarnation in incarnations
        for uchronie in apparitions.get(incarnation.slug, [])
    )
    scenarios = sum(len(apparitions.get(incarnation.slug, [])) for incarnation in incarnations)
    return f"""<section class="section"><div class="section-tete"><h2>Incarnations</h2><p>Les personnages que cette figure inspire, et les scénarios où ils paraissent.</p><span class="compteur">{pluriel(len(incarnations), "personnage")} · {pluriel(scenarios, "scénario")}</span></div>
<div class="puces">{liens}</div>
<div class="grille">{cartes}</div></section>"""


def page_personnage(
    rendu: Rendu,
    personnage: Personnage,
    apparitions: dict[str, list[Uchronie]],
    incarnations: list[Personnage],
) -> str:
    """Assemble la page d'un personnage : son identité, sa notice, ses apparitions et ses décalques."""
    faits = [f'<span class="fait"><span class="fait-cle">Nature</span> {libelle_nature(personnage)}</span>']
    if personnage.naissance:
        faits.append(
            f'<span class="fait"><span class="fait-cle">Naissance</span> {libelle_date(personnage.naissance)}</span>'
        )
    if personnage.mort:
        faits.append(f'<span class="fait"><span class="fait-cle">Mort</span> {libelle_date(personnage.mort)}</span>')
    if personnage.alias:
        alias = " · ".join(html.escape(alias) for alias in personnage.alias)
        faits.append(f'<span class="fait"><span class="fait-cle">Aussi appelé</span> {alias}</span>')
    source = rendu.personnages.get(personnage.inspire_de) if personnage.inspire_de else None
    if source is not None:
        faits.append(f'<span class="fait"><span class="fait-cle">D’après</span> {rendu.personnage_html(source)}</span>')
    qualite = f'<p class="resume">{html.escape(personnage.qualite)}</p>' if personnage.qualite else ""
    notice = (
        f'<div class="texte"><section class="notice">{rend_markdown(personnage.notice, decalage=1)[0]}</section></div>'
        if personnage.notice
        else ""
    )
    siennes = apparitions.get(personnage.slug, [])
    cartes = "".join(rendu.carte(uchronie) for uchronie in siennes)
    portrait = rendu.portrait_html(personnage, "portrait-image")
    credit = (
        f'<figcaption class="portrait-credit">{markdown_en_ligne_vers_html(personnage.credit_portrait)}</figcaption>'
        if personnage.credit_portrait
        else ""
    )
    figure = f'<figure class="portrait">{portrait}{credit}</figure>' if portrait else ""
    return f"""<article class="personnage-page">
<p class="fil"><a href="../index.html">Accueil</a> · <a href="../personnages.html">Personnages</a> · <span>Personnage</span></p>
<div class="personnage-tete">
<div>
<p class="meta">{libelle_nature(personnage)}</p>
<h1>{html.escape(personnage.nom)}</h1>
{qualite}
<div class="faits">{"".join(faits)}</div>
{liens_personnage_html(personnage)}
</div>
{figure}
</div>
{notice}
<section class="section"><div class="section-tete"><h2>Apparitions</h2><p>Les scénarios où ce personnage joue un rôle, du plus ancien point de divergence au plus récent.</p><span class="compteur">{pluriel(len(siennes), "scénario")}</span></div>
<div class="grille">{cartes}</div></section>
{section_incarnations_html(rendu, incarnations, apparitions)}
</article>"""


def carte_personnage_html(rendu: Rendu, personnage: Personnage, apparitions: list[Uchronie]) -> str:
    """Vignette d'index : portrait éventuel, identité, qualité et nombre d'apparitions."""
    dates = dates_personnage(personnage)
    dates_html = f' <span class="meta-date">— {html.escape(dates)}</span>' if dates else ""
    qualite = f'<span class="carte-resume">{html.escape(personnage.qualite)}</span>' if personnage.qualite else ""
    libelles = html.escape(" | ".join(personnage.libelles), quote=True)
    portrait = rendu.portrait_html(personnage, "carte-image")
    visuel = f'<span class="carte-visuel">{portrait}</span>' if portrait else ""
    illustree = " carte-illustree" if portrait else ""
    return f"""<a class="carte carte-personnage{illustree}" href="{PERSONNAGES_DIRNAME}/{personnage.slug}.html" data-personnages="{libelles}" data-apparitions="{len(apparitions)}">{visuel}
<span class="carte-corps">
<span class="meta">{libelle_nature(personnage)}{dates_html}</span>
<span class="carte-titre">{html.escape(personnage.nom)}</span>
{qualite}
<span class="etat">{pluriel(len(apparitions), "scénario")}</span></span></a>"""


def chips_ordre_personnages() -> str:
    """Rend les deux puces de classement de l'index des personnages."""
    puces = "".join(
        f'<button class="chip ordre-personnages" type="button" data-ordre-personnages="{cle}" '
        f'aria-pressed="{"true" if cle == "alphabetique" else "false"}">{libelle}</button>'
        for cle, libelle in (("alphabetique", "Ordre alphabétique"), ("apparitions", "Nombre d’apparitions"))
    )
    return f'<div class="chips-groupe"><span class="chips-titre">Classer</span>{puces}</div>'


def page_index_personnages(
    rendu: Rendu, catalogue: dict[str, Personnage], apparitions: dict[str, list[Uchronie]]
) -> str:
    """Assemble l'index alphabétique des personnages que le site publie."""
    ordonnes = sorted(catalogue.values(), key=lambda item: unicodedata.normalize("NFD", item.cle_de_tri).casefold())
    par_initiale: dict[str, list[Personnage]] = {}
    for personnage in ordonnes:
        initiale = (slugifie(personnage.cle_de_tri) or "?")[0].upper()
        par_initiale.setdefault(initiale, []).append(personnage)
    sections = "".join(
        f'<section class="classe"><h3>{initiale}</h3><div class="grille">'
        + "".join(
            carte_personnage_html(rendu, personnage, apparitions.get(personnage.slug, [])) for personnage in membres
        )
        + "</div></section>"
        for initiale, membres in sorted(par_initiale.items())
    )
    documentes = sum(1 for personnage in catalogue.values() if personnage.wikipedia)
    inventes = sum(1 for personnage in catalogue.values() if personnage.fictif)
    return f"""<section class="hero">
<p class="surtitre">Qui traverse les divergences</p>
<h1>Personnages</h1>
<p class="intro">Les personnes réelles, ainsi que les personnages fictifs qui sont des incarnations ou traversent au moins deux scénarios. Les autres ne sont pas publiés : leur scénario les cite sous leur seul nom.</p>
<div class="chiffres"><span><strong>{len(catalogue)}</strong>personnages</span><span><strong>{documentes}</strong>liés à Wikipédia</span><span><strong>{inventes}</strong>inventés</span></div>
</section>
<section class="section" id="index-personnages"><div class="section-tete"><h2>Index des personnages</h2><p>Chaque fiche mène aux scénarios où le personnage apparaît.</p><span class="compteur">{len(catalogue)} personnages</span></div>
{barre_filtres_html([], "Rechercher : Vercingétorix, de Gaulle, Jacob…", "personnage(s)", avec_disponibles=False, chips_supplementaires=chips_ordre_personnages())}
{sections}
</section>"""


def apparitions_par_entite(uchronies: list[Uchronie]) -> dict[str, list[Uchronie]]:
    """Regroupe les scénarios de chaque entité, du plus ancien au plus récent."""
    apparitions: dict[str, list[Uchronie]] = {}
    for uchronie in sorted(uchronies, key=lambda item: (item.annee_divergence, item.cle_numero)):
        for entite in [*uchronie.organisations, *uchronie.lieux_cites]:
            apparitions.setdefault(entite.slug, []).append(uchronie)
    return apparitions


def libelle_type_entite(entite: Entite) -> str:
    """Rend le type éditorial d'une entité."""
    return LIBELLES_TYPE_ENTITE.get(entite.type_entite, entite.type_entite)


def liens_entite_html(entite: Entite) -> str:
    """Rend les puces de liens externes d'une entité."""
    liens = []
    if entite.wikipedia:
        liens.append((entite.wikipedia, "Wikipédia"))
    if entite.wikidata:
        liens.append((f"https://www.wikidata.org/wiki/{entite.wikidata}", "Wikidata"))
    if not liens:
        return ""
    puces = "".join(
        f'<a class="puce" href="{html.escape(url, quote=True)}" rel="noopener noreferrer" target="_blank">{libelle}</a>'
        for url, libelle in liens
    )
    return f'<div class="puces">{puces}</div>'


def page_entite(rendu: Rendu, entite: Entite, apparitions: dict[str, list[Uchronie]]) -> str:
    """Assemble la page d'une entité : identité, notice et scénarios associés."""
    faits = [f'<span class="fait"><span class="fait-cle">Type</span> {libelle_type_entite(entite)}</span>']
    if entite.alias:
        alias = " · ".join(html.escape(alias) for alias in entite.alias)
        faits.append(f'<span class="fait"><span class="fait-cle">Aussi appelée</span> {alias}</span>')
    qualite = f'<p class="resume">{html.escape(entite.qualite)}</p>' if entite.qualite else ""
    notice = (
        f'<div class="texte"><section class="notice">{rend_markdown(entite.notice, decalage=1)[0]}</section></div>'
        if entite.notice
        else ""
    )
    siennes = apparitions.get(entite.slug, [])
    cartes = "".join(rendu.carte(uchronie) for uchronie in siennes)
    return f"""<article class="entite-page">
<p class="fil"><a href="../index.html">Accueil</a> · <a href="../entites.html">Entités</a> · <span>Entité</span></p>
<div>
<p class="meta">{libelle_type_entite(entite)}</p>
<h1>{html.escape(entite.nom)}</h1>
{qualite}
<div class="faits">{"".join(faits)}</div>
{liens_entite_html(entite)}
</div>
{notice}
<section class="section"><div class="section-tete"><h2>Apparitions</h2><p>Les scénarios où cette entité joue un rôle, du plus ancien point de divergence au plus récent.</p><span class="compteur">{pluriel(len(siennes), "scénario")}</span></div>
<div class="grille">{cartes}</div></section>
</article>"""


def carte_entite_html(rendu: Rendu, entite: Entite, apparitions: list[Uchronie]) -> str:
    """Vignette d'index : identité, type et nombre d'apparitions d'une entité."""
    libelles = html.escape(" | ".join(entite.libelles), quote=True)
    return f"""<a class="carte carte-entite" href="{ENTITES_DIRNAME}/{entite.slug}.html" data-entites="{libelles}" data-apparitions="{len(apparitions)}">
<span class="carte-corps">
<span class="meta">{libelle_type_entite(entite)}</span>
<span class="carte-titre">{html.escape(entite.nom)}</span>
{f'<span class="carte-resume">{html.escape(entite.qualite)}</span>' if entite.qualite else ""}
<span class="etat">{pluriel(len(apparitions), "scénario")}</span></span></a>"""


def chips_ordre_entites() -> str:
    """Rend les deux puces de classement de l'index des entités."""
    puces = "".join(
        f'<button class="chip ordre-entites" type="button" data-ordre-entites="{cle}" '
        f'aria-pressed="{"true" if cle == "alphabetique" else "false"}">{libelle}</button>'
        for cle, libelle in (("alphabetique", "Ordre alphabétique"), ("apparitions", "Nombre d’apparitions"))
    )
    return f'<div class="chips-groupe"><span class="chips-titre">Classer</span>{puces}</div>'


def page_index_entites(rendu: Rendu, catalogue: dict[str, Entite], apparitions: dict[str, list[Uchronie]]) -> str:
    """Assemble l'index alphabétique des entités documentées."""
    ordonnees = sorted(catalogue.values(), key=lambda item: unicodedata.normalize("NFD", item.cle_de_tri).casefold())
    par_initiale: dict[str, list[Entite]] = {}
    for entite in ordonnees:
        initiale = (slugifie(entite.cle_de_tri) or "?")[0].upper()
        par_initiale.setdefault(initiale, []).append(entite)
    sections = "".join(
        f'<section class="classe"><h3>{initiale}</h3><div class="grille">'
        + "".join(carte_entite_html(rendu, entite, apparitions.get(entite.slug, [])) for entite in membres)
        + "</div></section>"
        for initiale, membres in sorted(par_initiale.items())
    )
    documentees = sum(1 for entite in catalogue.values() if entite.wikipedia or entite.wikidata)
    return f"""<section class="hero">
<p class="surtitre">Institutions, groupes et organisations</p>
<h1>Entités</h1>
<p class="intro">Les organisations qui structurent les divergences, regroupées en fiches réutilisables et reliées aux scénarios où elles apparaissent.</p>
<div class="chiffres"><span><strong>{len(catalogue)}</strong>entités</span><span><strong>{documentees}</strong>liées à une source externe</span></div>
</section>
<section class="section" id="index-entites"><div class="section-tete"><h2>Index des entités</h2><p>Chaque fiche mène aux scénarios où l'organisation apparaît.</p><span class="compteur">{len(catalogue)} entités</span></div>
{barre_filtres_html([], "Rechercher : Sénat, CGT, France libre…", "entité(s)", avec_disponibles=False, chips_supplementaires=chips_ordre_entites())}
{sections}
</section>"""


def page_atelier(rendu: Rendu, uchronies: list[Uchronie], classes: list[str]) -> str:
    """Assemble l'atelier : diagnostics, index filtrable des fiches en chantier et fabrique du site."""
    atelier = [uchronie for uchronie in uchronies if uchronie.niveau == "atelier"]
    a_developper = [uchronie for uchronie in atelier if uchronie.statut == "a_developper"]
    a_reprendre = [uchronie for uchronie in uchronies if uchronie.statut == "a_revoir"]
    colonnes = []
    for categorie, titre in (
        ("format", "Problème de format"),
        ("developpement", "Bonnes prémisses insuffisamment développées"),
    ):
        elements = [uchronie for uchronie in a_reprendre if uchronie.revision_categorie == categorie]
        if not elements:
            continue
        lignes = "".join(
            f'<li><a href="{rendu.lien_fiche(uchronie)}">{html.escape(uchronie.titre)}</a>'
            f'<span class="diagnostic">{html.escape(" · ".join(uchronie.revision_problemes or uchronie.revision_priorites))}</span></li>'
            for uchronie in elements
        )
        colonnes.append(
            f'<div class="panneau"><p class="etiquette">{titre}</p><ul class="diagnostics">{lignes}</ul></div>'
        )
    reprise = (
        f"""<section class="section"><div class="section-tete"><h2>À reprendre en priorité</h2>
<p>Les fiches faibles ne sont pas supprimées : elles sont diagnostiquées.</p></div>
<div class="grille-diagnostics">{"".join(colonnes)}</div></section>"""
        if colonnes
        else ""
    )
    # L'index réunit tout ce qui reste à faire : les fiches d'atelier et celles à reprendre,
    # y compris lorsque ces dernières sont déjà passées en bibliothèque ou en canon.
    chantiers = sorted(
        {uchronie.slug: uchronie for uchronie in atelier + a_reprendre}.values(),
        key=lambda item: (item.classe_id, item.cle_numero),
    )
    classes_presentes = [classe for classe in classes if any(item.classe == classe for item in chantiers)]
    groupes = [
        groupe_filtre(
            "statut",
            "Statut",
            "Tous",
            [(statut, LIBELLES_STATUT[statut]) for statut in STATUTS],
            {item.statut for item in chantiers},
        ),
        groupe_filtre("periode", "Période", "Toutes", PERIODES, {item.periode_filtre for item in chantiers}),
    ]
    prompt = """<div class="panneau panneau-accent">
<p class="etiquette">Prompts de production et de reprise</p>
<p class="note">Les deux prompts de production sont générés fiche par fiche, avec son titre, sa classe, son dossier, sa date de divergence et sa prémisse déjà en place : le premier rédige son <code>scenario.md</code>, le second produit la fiche et son habillage. Une fiche ayant déjà un scénario propose en plus un prompt de remise à niveau qui réécrit le texte, complète son dossier et le rend publiable. Ouvrez une fiche en chantier, dépliez son bloc « Coulisses de production » au bas de la page, puis copiez le prompt correspondant à l’étape.</p>
<a class="action-secondaire" href="#chantiers">Choisir une fiche en chantier</a>
</div>"""
    return f"""<section class="hero">
<p class="surtitre">Coulisses du projet</p>
<h1>L’Atelier</h1>
<p class="intro">Idées brutes, expériences, variantes, textes incomplets et scénarios à reprendre. La production continue de prémisses reste libre : l’atelier est son moteur de prospection. Rien ici n’est présenté comme une œuvre finie.</p>
<div class="chiffres"><span><strong>{len(atelier)}</strong>fiches d’atelier</span><span><strong>{len(a_developper)}</strong>à développer</span><span><strong>{len(a_reprendre)}</strong>à reprendre en priorité</span></div>
</section>
{reprise}
<section class="section" id="chantiers"><div class="section-tete"><h2>Fiches en chantier</h2><p>Les prémisses de l’atelier et les fiches à reprendre, filtrables par statut, période et personnage.</p><span class="compteur">{len(chantiers)} fiches</span></div>
{barre_filtres_html(groupes, "Rechercher : Minitel, Commune, nucléaire…", "fiche(s)", avec_disponibles=False, personnages=personnages_filtres(chantiers))}
{sections_par_classe_html(rendu, chantiers, classes_presentes, avec_message_vide=False)}</section>
<section class="section"><div class="section-tete"><h2>Fabrique du site</h2><p>Comment une fiche passe de l’idée au site publié.</p></div>
<div class="grille-outils">
{prompt}
<div class="colonne-outils">
<div class="panneau"><p class="etiquette">Pipeline</p><p class="note"><code>uchronies-verifier</code> valide les fiches à chaque push ; <code>uchronies-generer</code> produit le site statique ; GitLab Pages publie la branche par défaut.</p></div>
<div class="panneau"><p class="etiquette">Validation automatique</p><p class="note">Numéros et slugs dupliqués · relations vers des fiches inexistantes · catégories inconnues · incohérences date/période · coordonnées invalides · scénarios développés encore marqués « à développer ».</p></div>
</div>
</div></section>"""


def scenarios_par_motif(uchronies: list[Uchronie], motifs: dict[str, Motif]) -> dict[str, list[Uchronie]]:
    """Regroupe les uchronies partageant un motif pour les rapprochements de fiches."""
    groupes: dict[str, list[Uchronie]] = {}
    for uchronie in uchronies:
        for motif in uchronie.motifs:
            groupes.setdefault(motif, []).append(uchronie)
    for membres in groupes.values():
        membres.sort(key=lambda item: (item.annee_divergence, item.cle_numero))
    return dict(sorted(groupes.items(), key=lambda entree: (-len(entree[1]), libelle_motif(entree[0], motifs))))


def nettoie_pages(dossier: Path, attendues: set[str]) -> None:
    """Supprime les pages devenues orphelines après un renommage ou un retrait."""
    dossier.mkdir(exist_ok=True)
    for ancienne_page in dossier.glob("*.html"):
        if ancienne_page.stem not in attendues:
            ancienne_page.unlink()


def genere(
    sortie: Path,
    source: Path = SOURCE_DIR,
    cache_dir: Path | None = None,
    utiliser_cache: bool = True,
) -> None:
    """Génère le site statique complet."""
    source = source.resolve()
    racine = source.parent
    cache_images = CacheImages(cache_dir or racine / ".uchronies-cache" / "images") if utiliser_cache else None
    jaquettes_defaut_dir = racine / "assets" / "jaquettes-defaut"
    ressources_source_dir = racine / "assets" / "site"
    uchronies = charge_uchronies(source)
    classes = charge_classes(source)
    vocabulaire_motifs = charge_motifs(source)
    parcours = charge_parcours(source)
    redirections_scenarios = charge_redirections_scenarios(source)
    personnages = charge_personnages(source)
    entites = charge_entites(source)
    verifie_motifs(uchronies, vocabulaire_motifs)
    verifie_parcours(uchronies, parcours)
    verifie_personnages(uchronies, personnages)
    verifie_entites(uchronies, entites)
    if not classes:
        raise RuntimeError("Aucune classe n'a été trouvée.")
    sortie.mkdir(parents=True, exist_ok=True)
    apparitions = apparitions_par_personnage(uchronies)
    incarnations = incarnations_par_personnage(personnages)
    portee = portee_par_personnage(personnages, apparitions, incarnations)
    catalogue = personnages_du_catalogue(personnages, portee)
    apparitions_entites = apparitions_par_entite(uchronies)
    catalogue_entites = entites
    version_assets = ecrit_ressources(sortie, ressources_source_dir)
    jaquettes = copie_jaquettes(uchronies, sortie, jaquettes_defaut_dir, cache_images)
    intros_jaquette = copie_intros_jaquette(uchronies, sortie)
    vignettes = copie_vignettes(uchronies, sortie, cache_images)
    portraits = copie_portraits(catalogue, sortie, cache_images)
    couvertures_parcours = copie_couvertures_parcours(parcours, sortie, cache_images)
    visuels_motifs = copie_visuels_motifs(vocabulaire_motifs, racine, sortie, cache_images)
    jaquette_accueil = next(
        (uchronie for uchronie in uchronies if jaquette_partageable(uchronie, jaquettes_defaut_dir)), None
    )
    image_accueil = f"{url_site()}/{jaquettes[jaquette_accueil.slug].chemin}" if jaquette_accueil else None

    par_slug_editorial = {uchronie.slug_editorial: uchronie for uchronie in uchronies}
    motifs = scenarios_par_motif(uchronies, vocabulaire_motifs)
    identifiants_partages = set(parcours) & set(motifs)
    if identifiants_partages:
        raise ValueError(
            "Un motif structurant ne peut pas porter le même identifiant qu’un parcours : "
            + ", ".join(sorted(identifiants_partages))
            + "."
        )

    pages = sortie / "scenarios"
    nettoie_pages(pages, {uchronie.slug for uchronie in uchronies} | set(redirections_scenarios))
    pages_collections = sortie / "collections"
    redirections_collections = {
        redirection: ensemble.identifiant for ensemble in parcours.values() for redirection in ensemble.redirections
    }
    nettoie_pages(pages_collections, set(redirections_collections))
    pages_parcours = sortie / "parcours"
    nettoie_pages(pages_parcours, set(parcours) | set(motifs))
    pages_personnages = sortie / PERSONNAGES_DIRNAME
    nettoie_pages(pages_personnages, set(catalogue))
    pages_entites = sortie / ENTITES_DIRNAME
    nettoie_pages(pages_entites, set(catalogue_entites))

    rendu_fiche = Rendu(
        jaquettes,
        vocabulaire_motifs,
        parcours,
        couvertures_parcours,
        visuels_motifs,
        "../",
        personnages=personnages,
        entites=entites,
        intros_jaquette=intros_jaquette,
        portraits=portraits,
        personnages_publies=set(catalogue),
        entites_publiees=set(catalogue_entites),
        vignettes=vignettes,
    )
    for uchronie in uchronies:
        (pages / f"{uchronie.slug}.html").write_text(
            page_html(
                uchronie.titre,
                page_fiche(rendu_fiche, uchronie, par_slug_editorial, motifs),
                uchronie.resume,
                f"scenarios/{uchronie.slug}.html",
                f"{url_site()}/{jaquettes[uchronie.slug].chemin}"
                if jaquette_partageable(uchronie, jaquettes_defaut_dir)
                else None,
                "../",
                version_assets,
                "catalogue",
            ),
            encoding="utf-8",
        )

    par_numero = {uchronie.identifiant: uchronie for uchronie in uchronies}
    for ancienne, numero in redirections_scenarios.items():
        cible_uchronie = par_numero.get(numero)
        if cible_uchronie is None:
            raise ValueError(f"{REDIRECTIONS_SCENARIOS}: {ancienne} renvoie vers le numéro inconnu {numero!r}.")
        cible = f"{cible_uchronie.slug}.html"
        (pages / f"{ancienne}.html").write_text(
            page_html(
                cible_uchronie.titre,
                f'<article class="fiche"><p>Ce scénario a changé d’adresse : '
                f'<a href="{cible}">{html.escape(cible_uchronie.titre)}</a>.</p></article>',
                f"Redirection vers « {cible_uchronie.titre} ».",
                f"scenarios/{ancienne}.html",
                None,
                "../",
                version_assets,
                "catalogue",
                cible,
                '<meta name="robots" content="noindex">',
            ),
            encoding="utf-8",
        )

    for ancienne_collection, identifiant in redirections_collections.items():
        ensemble = parcours[identifiant]
        titre = ensemble.titre
        cible = f"../parcours/{identifiant}.html"
        (pages_collections / f"{ancienne_collection}.html").write_text(
            page_html(
                titre,
                f'<article class="parcours-page"><p>Cette adresse a rejoint le parcours <a href="{cible}">{html.escape(titre)}</a>.</p></article>',
                f"Redirection vers le parcours « {titre} ».",
                f"collections/{ancienne_collection}.html",
                None,
                "../",
                version_assets,
                "parcours",
                cible,
            ),
            encoding="utf-8",
        )

    for identifiant, ensemble in parcours.items():
        (pages_parcours / f"{identifiant}.html").write_text(
            page_html(
                ensemble.titre,
                page_parcours(ensemble, par_slug_editorial, rendu_fiche),
                f"{ensemble.libelle_type} : {len(ensemble.membres)} scénarios dans « {ensemble.titre} ».",
                f"parcours/{identifiant}.html",
                None,
                "../",
                version_assets,
                "parcours",
            ),
            encoding="utf-8",
        )

    for identifiant, membres in motifs.items():
        motif = vocabulaire_motifs[identifiant]
        (pages_parcours / f"{identifiant}.html").write_text(
            page_html(
                motif.titre,
                page_motif(motif, membres, rendu_fiche),
                f"Motif structurant : {len(membres)} scénarios reliés par « {motif.titre} ».",
                f"parcours/{identifiant}.html",
                None,
                "../",
                version_assets,
                "parcours",
            ),
            encoding="utf-8",
        )

    for slug, personnage in sorted(catalogue.items()):
        membres = apparitions.get(slug, [])
        (pages_personnages / f"{slug}.html").write_text(
            page_html(
                personnage.nom,
                page_personnage(rendu_fiche, personnage, apparitions, incarnations.get(slug, [])),
                f"{personnage.nom} dans l’atlas des uchronies : {len(membres)} scénario(s).",
                f"{PERSONNAGES_DIRNAME}/{slug}.html",
                None,
                "../",
                version_assets,
                "personnages",
            ),
            encoding="utf-8",
        )

    for slug, entite in sorted(catalogue_entites.items()):
        membres = apparitions_entites.get(slug, [])
        (pages_entites / f"{slug}.html").write_text(
            page_html(
                entite.nom,
                page_entite(rendu_fiche, entite, apparitions_entites),
                f"{entite.nom} dans l’atlas des uchronies : {len(membres)} scénario(s).",
                f"{ENTITES_DIRNAME}/{slug}.html",
                None,
                "../",
                version_assets,
                "entites",
            ),
            encoding="utf-8",
        )

    rendu_accueil = Rendu(
        jaquettes,
        vocabulaire_motifs,
        parcours,
        couvertures_parcours,
        visuels_motifs,
        personnages=personnages,
        entites=entites,
        portraits=portraits,
        personnages_publies=set(catalogue),
        entites_publiees=set(catalogue_entites),
    )
    (sortie / "index.html").write_text(
        page_html(
            "Atlas des uchronies",
            page_accueil(rendu_accueil, uchronies, classes, par_slug_editorial),
            "Atlas de divergences historiques imaginées, classées et développées en français.",
            "",
            image_accueil,
            version_assets=version_assets,
            nav_active="accueil",
            tete=ressources_carte_html(),
        ),
        encoding="utf-8",
    )

    (sortie / "personnages.html").write_text(
        page_html(
            "Personnages",
            page_index_personnages(rendu_accueil, catalogue, portee),
            "Les personnes réelles et les figures inventées auxquelles l’atlas des uchronies consacre une fiche.",
            "personnages.html",
            None,
            version_assets=version_assets,
            nav_active="personnages",
        ),
        encoding="utf-8",
    )

    (sortie / "entites.html").write_text(
        page_html(
            "Entités",
            page_index_entites(rendu_accueil, catalogue_entites, apparitions_entites),
            "Les organisations et institutions auxquelles l’atlas des uchronies consacre une fiche.",
            "entites.html",
            None,
            version_assets=version_assets,
            nav_active="entites",
        ),
        encoding="utf-8",
    )

    (sortie / "atelier.html").write_text(
        page_html(
            "L’Atelier",
            page_atelier(rendu_accueil, uchronies, classes),
            "Idées brutes, fiches en chantier et scénarios à reprendre de l’atlas des uchronies.",
            "atelier.html",
            None,
            version_assets=version_assets,
            nav_active="atelier",
        ),
        encoding="utf-8",
    )

    disponibles = sum(uchronie.developpe for uchronie in uchronies)
    bilan_images = (
        f"Images optimisées : {cache_images.reemplois} réemployée(s), {cache_images.optimisations} encodée(s)."
        if cache_images
        else "Images optimisées : cache désactivé."
    )
    print(
        f"Site généré : {sortie / 'index.html'} ({len(uchronies)} fiches, {disponibles} scénarios développés). "
        f"{bilan_images}"
    )


def main() -> None:
    """Point d'entrée de génération."""
    parser = argparse.ArgumentParser(description="Génère le site des uchronies.")
    parser.add_argument("--source", type=Path, default=SOURCE_DIR, help="dossier scenarios_par_classe à utiliser")
    parser.add_argument("--sortie", type=Path, help="dossier de sortie (défaut : site_uchronies)")
    parser.add_argument(
        "--cache-dir",
        type=Path,
        help="dossier des WebP optimisés (défaut : .uchronies-cache/images à la racine du corpus)",
    )
    parser.add_argument("--sans-cache", action="store_true", help="réencode toutes les images")
    args = parser.parse_args()
    if args.cache_dir and args.sans_cache:
        parser.error("--cache-dir et --sans-cache sont incompatibles.")
    source = args.source.resolve()
    sortie = args.sortie.resolve() if args.sortie else source.parent / "site_uchronies"
    cache_dir = args.cache_dir.resolve() if args.cache_dir else None
    genere(sortie, source, cache_dir, not args.sans_cache)


if __name__ == "__main__":
    main()
