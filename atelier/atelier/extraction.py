"""Pipeline : document → segments → extraction → vérification → résultat JSON.

C'est la première forme du « coordinateur » : un enchaînement déterministe
d'étapes, où le modèle n'intervient que pour l'extraction descriptive d'un
segment. Tout le reste — validation, provenance, dates, doublons, chronologie —
est du code vérifiable.

Reprise : chaque segment extrait est mis en cache sous une clé qui dépend du
texte du segment, de la consigne, du domaine et des paramètres du modèle. Une
exécution interrompue reprend là où elle s'est arrêtée ; un changement de
consigne ou de modèle invalide le cache de lui-même.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from atelier import __version__
from atelier.client import Client, ErreurServeur
from atelier.config import Config
from atelier.documents import Document, Segment, charge_document, segmente
from atelier.domaine import Domaine
from atelier.journal import Chrono, Journal
from atelier.lecture import Renvoi, alerte_page, pages_couvertes, renvoi_pages
from atelier.schemas import erreurs, schema_extraction, schema_resultat
from atelier.verification import (
    annee,
    annees_citees,
    chevauche,
    cle_tri,
    contient,
    coupures_de_phrase,
    date_attestee,
    localise,
    precision_attestee,
    precision_de,
    similarite,
    tronque,
)

SEUIL_DOUBLON = 0.5

# Les noms que porte un scénario du corpus (voir AGENTS.md) : ils ne disent rien
# du document, c'est le dossier qui le contient qui le nomme.
NOM_GENERIQUE = re.compile(r"(scenario(-complet|-\d+)?|developpement)", re.IGNORECASE)
LONGUEUR_NOM = 60


def _slug(texte: str) -> str:
    decompose = unicodedata.normalize("NFD", texte.casefold())
    ascii_ = "".join(c for c in decompose if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", ascii_).strip("-")[:LONGUEUR_NOM].rstrip("-")


def nom_dossier(chemin: Path, sha256: str) -> str:
    """Nom du dossier de résultats : parlant d'abord, empreinte ensuite.

    L'empreinte garantit la reprise sur cache ; le préfixe sert à s'y retrouver.
    Un document au nom générique (`scenario.md`) prend celui de son dossier
    parent, `1-79 - Varron démontre…` → `1-79-varron-demontre-…-scenario-<empreinte>`.
    """
    nom = _slug(chemin.stem) or "document"
    if NOM_GENERIQUE.fullmatch(chemin.stem) and _slug(chemin.resolve().parent.name):
        nom = f"{_slug(chemin.resolve().parent.name)}-{nom}"
    return f"{nom}-{sha256[:12]}"


@dataclass
class Mesures:
    segments: int = 0
    segments_en_cache: int = 0
    caches_illisibles: int = 0
    appels: int = 0
    tentatives_supplementaires: int = 0
    duree_machine_s: float = 0.0
    jetons_entree: int = 0
    jetons_sortie: int = 0
    segments_rejetes: int = 0
    evenements_proposes: int = 0
    evenements_rejetes: int = 0
    entites_proposees: int = 0
    entites_rejetees: int = 0
    dates_retirees: int = 0
    precisions_reduites: int = 0
    citations_a_cheval: int = 0
    dates_ecrasees: int = 0
    doublons_fusionnes: int = 0
    contradictions: int = 0
    erreurs: list[str] = field(default_factory=list)


def messages(domaine: Domaine, document: Document, segment: Segment, schema: dict) -> list[dict]:
    systeme = (
        f"{domaine.consigne}\n\nCatégories d'événement autorisées :\n{domaine.description_categories}\n\n"
        f"Types d'entité autorisés :\n{domaine.description_types}\n\n"
        "Réponds uniquement par un objet JSON conforme à ce schéma, sans texte autour :\n"
        + json.dumps(schema, ensure_ascii=False)
    )
    contexte = f"Document : {document.chemin.name}\n"
    if segment.titre:
        contexte += f"Chapitre en cours : {segment.titre}\n"
    utilisateur = f"{contexte}\n<<<EXTRAIT\n{segment.texte}\nEXTRAIT>>>"
    return [{"role": "system", "content": systeme}, {"role": "user", "content": utilisateur}]


def lit_json(texte: str) -> object:
    """Extrait l'objet JSON d'une réponse, même entourée d'une clôture de code."""
    texte = re.sub(r"^```(?:json)?\s*|\s*```$", "", texte.strip())
    debut, fin = texte.find("{"), texte.rfind("}")
    if debut < 0 or fin < debut:
        raise ValueError("aucun objet JSON dans la réponse")
    return json.loads(texte[debut : fin + 1])


class Atelier:
    def __init__(self, config: Config, domaine: Domaine, client: Client, journal: Journal) -> None:
        self.config, self.domaine, self.client, self.journal = config, domaine, client, journal
        self.schema = schema_extraction(domaine)

    # --- Étape modèle -------------------------------------------------------

    def _cle_cache(self, segment: Segment, msgs: list[dict]) -> str:
        parametres = json.dumps(self.config.modele.publiable(), sort_keys=True)
        empreinte = hashlib.sha256((json.dumps(msgs, ensure_ascii=False) + parametres).encode("utf-8"))
        return f"{segment.index:04d}-{empreinte.hexdigest()[:16]}"

    def extrait_segment(self, document: Document, segment: Segment, dossier: Path, mesures: Mesures) -> dict | None:
        msgs = messages(self.domaine, document, segment, self.schema)
        cache = dossier / "segments" / f"{self._cle_cache(segment, msgs)}.json"
        if cache.is_file():
            try:
                donnees = json.loads(cache.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                # Une passe tuée en pleine écriture laisse un fichier tronqué.
                # Reprendre, c'est réextraire ce segment, pas mourir dessus.
                mesures.caches_illisibles += 1
            else:
                mesures.segments_en_cache += 1
                return donnees
        historique = list(msgs)
        for tentative in range(1, self.config.tentatives + 1):
            if tentative > 1:
                mesures.tentatives_supplementaires += 1
            try:
                reponse = self.client.complete(historique, self.schema)
            except ErreurServeur as erreur:
                mesures.erreurs.append(f"segment {segment.index} : {erreur}")
                self.journal.ecrit("appel_echoue", segment=segment.index, tentative=tentative, erreur=str(erreur))
                continue
            mesures.appels += 1
            mesures.duree_machine_s += reponse.duree_s
            mesures.jetons_entree += reponse.jetons_entree or 0
            mesures.jetons_sortie += reponse.jetons_sortie or 0
            probleme = None
            if reponse.fin == "length":
                probleme = "réponse tronquée (max_tokens atteint)"
            else:
                try:
                    donnees = lit_json(reponse.texte)
                    ecarts = erreurs(self.schema, donnees)
                    if ecarts:
                        probleme = "JSON non conforme au schéma : " + " ; ".join(ecarts[:10])
                except ValueError as erreur:
                    probleme = f"JSON illisible : {erreur}"
            self.journal.ecrit(
                "extraction_segment",
                document=document.sha256[:12],
                segment=segment.index,
                tentative=tentative,
                duree_s=round(reponse.duree_s, 3),
                jetons_entree=reponse.jetons_entree,
                jetons_sortie=reponse.jetons_sortie,
                fin=reponse.fin,
                valide=probleme is None,
                probleme=probleme,
            )
            if probleme is None:
                cache.parent.mkdir(parents=True, exist_ok=True)
                # Écriture atomique : le fichier de cache n'existe qu'entier.
                provisoire = cache.with_name(cache.name + ".part")
                provisoire.write_text(json.dumps(donnees, ensure_ascii=False, indent=2), encoding="utf-8")
                provisoire.replace(cache)
                return donnees
            # On montre l'erreur au modèle plutôt que de relancer à l'aveugle.
            historique = msgs + [
                {"role": "assistant", "content": reponse.texte[:20000]},
                {"role": "user", "content": f"Ta réponse est refusée : {probleme}. Rends uniquement le JSON corrigé."},
            ]
        return None

    # --- Vérification d'un segment ----------------------------------------

    def verifie_segment(self, segment: Segment, donnees: dict, mesures: Mesures, rejets: list[dict]) -> tuple:
        evenements, entites = [], []

        def rejette(nature: str, motif: str, element: dict) -> None:
            rejets.append({"segment": segment.index, "nature": nature, "motif": motif, "element": element})

        for entite in donnees["entites"]:
            mesures.entites_proposees += 1
            position = localise(entite["citation"], segment.texte)
            if position is None:
                mesures.entites_rejetees += 1
                rejette("entite", "citation introuvable dans le segment", entite)
            elif not contient(segment.texte, entite["nom"]):
                mesures.entites_rejetees += 1
                rejette("entite", "nom absent du segment", entite)
            else:
                entites.append({**entite, "provenances": [self._provenance(segment, position)]})

        for evenement in donnees["evenements"]:
            mesures.evenements_proposes += 1
            position = localise(evenement["citation"], segment.texte)
            if position is None:
                mesures.evenements_rejetes += 1
                rejette("evenement", "citation introuvable dans le segment", evenement)
                continue
            alertes: list[str] = []
            date = dict(evenement["date"])
            if date["iso"] and not date_attestee(date, segment.texte):
                mesures.dates_retirees += 1
                alertes.append(f"date retirée : {date['iso']} n'est pas attestée par le segment")
                date = {"texte": date["texte"], "iso": None, "precision": "inconnue"}
            if date["iso"]:
                # Une date plus fine que ce que le texte écrit : le mois ou le
                # jour en trop est retiré, comme une date non attestée l'est.
                ecrite = precision_attestee(date["iso"], [date["texte"], evenement["citation"]])
                if ecrite != precision_de(date["iso"]):
                    mesures.precisions_reduites += 1
                    reduite = tronque(date["iso"], ecrite)
                    alertes.append(
                        f"précision réduite : {date['iso']} → {reduite}, le texte ne l'écrit pas plus finement"
                    )
                    date["iso"] = reduite
                    date["precision"] = ecrite
                attendue = precision_de(date["iso"])
                if date["precision"] != attendue:
                    alertes.append(f"précision corrigée : {date['precision']} → {attendue}")
                    date["precision"] = attendue
            elif date["precision"] != "inconnue":
                date["precision"] = "inconnue"
            coupures = coupures_de_phrase(evenement["citation"])
            if coupures:
                mesures.citations_a_cheval += 1
                alertes.append(
                    f"citation à cheval sur {coupures + 1} phrases : la provenance couvre plus que l'événement"
                )
            # Plusieurs années citées et aucune date retenue : le modèle n'a pas
            # su choisir, et la consigne n'y change rien (diagnostic § 5). Le
            # défaut, lui, se voit à coup sûr, donc il revient au code de le dire.
            citees = annees_citees(evenement["citation"])
            if len(citees) > 1 and date["iso"] is None:
                mesures.dates_ecrasees += 1
                annonce = ", ".join(str(a) for a in sorted(citees))
                alertes.append(f"{len(citees)} années citées ({annonce}) pour un seul événement sans date")
            noms = []
            for nom in evenement["entites"]:
                if contient(segment.texte, nom):
                    noms.append(nom)
                else:
                    alertes.append(f"entité retirée, absente du segment : {nom}")
            evenements.append(
                {
                    "categorie": evenement["categorie"],
                    "description": evenement["description"],
                    "date": date,
                    "citation": evenement["citation"],
                    "provenances": [self._provenance(segment, position)],
                    "entites": noms,
                    "incertitude": evenement["incertitude"],
                    "alertes": alertes,
                }
            )
        manques = [{"segment": segment.index, "texte": m} for m in donnees["manques"]]
        return evenements, entites, manques

    @staticmethod
    def _provenance(segment: Segment, position: tuple[int, int, str]) -> dict:
        debut, fin, mode = position
        return {
            "segment": segment.index,
            "debut": segment.debut + debut,
            "fin": segment.debut + fin,
            "correspondance": mode,
        }

    @staticmethod
    def renvoie_aux_pages(renvoi: Renvoi, evenements: list[dict], entites: list[dict]) -> None:
        """Nomme la page de chaque provenance, et renvoie chaque événement à l'image."""
        for element in entites + evenements:
            for provenance in element["provenances"]:
                if renvoi.debuts:
                    provenance["pages"] = pages_couvertes(renvoi.debuts, provenance["debut"], provenance["fin"])
        for evenement in evenements:
            pages = sorted({n for p in evenement["provenances"] for n in p.get("pages", [])})
            evenement["alertes"].append(
                alerte_page(pages, renvoi.source)
                if pages
                else f"citation vérifiée contre la transcription, pas contre l'image ; {renvoi.alerte}"
            )

    # --- Assemblage du document ------------------------------------------

    @staticmethod
    def fusionne(evenements: list[dict], mesures: Mesures) -> list[dict]:
        """Fusionne les doublons ; signale sans trancher les dates contradictoires."""
        retenus: list[dict] = []
        for evenement in sorted(evenements, key=lambda e: e["provenances"][0]["debut"]):
            double = None
            for candidat in retenus:
                meme_passage = any(chevauche(p, q) for p in evenement["provenances"] for q in candidat["provenances"])
                proches = (
                    candidat["categorie"] == evenement["categorie"]
                    and similarite(candidat["description"], evenement["description"]) >= SEUIL_DOUBLON
                )
                dates = (candidat["date"]["iso"], evenement["date"]["iso"])
                if proches and all(dates) and annee(dates[0]) != annee(dates[1]):
                    mesures.contradictions += 1
                    for e, autre in ((candidat, evenement), (evenement, candidat)):
                        e["alertes"].append(
                            f"contradiction possible : événement proche daté {autre['date']['iso']} "
                            f"à la position {autre['provenances'][0]['debut']}"
                        )
                    continue
                if meme_passage or (proches and dates[0] == dates[1]):
                    double = candidat
                    break
            if double is None:
                retenus.append(evenement)
                continue
            mesures.doublons_fusionnes += 1
            double["provenances"].extend(evenement["provenances"])
            double["entites"] = sorted(set(double["entites"]) | set(evenement["entites"]))
            if not double["date"]["iso"] and evenement["date"]["iso"]:
                double["date"] = evenement["date"]
            double["alertes"].append(f"fusionné avec un doublon à la position {evenement['provenances'][0]['debut']}")
        for numero, evenement in enumerate(retenus, start=1):
            evenement["id"] = f"E{numero:03d}"
        return retenus

    @staticmethod
    def regroupe_entites(entites: list[dict], par_nom_de_famille: tuple[str, ...] = ()) -> list[dict]:
        """Regroupe les entités de même nom, puis les noms courts des types désignés.

        Un texte nomme « Marcus Terentius Varron » puis « Varron » : deux
        entrées d'index pour une personne. Pour les types que le domaine
        désigne, un nom qui termine un seul nom plus long du même type y est
        rattaché, et gardé parmi ses `alias`. S'il en termine plusieurs —
        « Mazaud » pour Léonard et Pierre Mazaud —, il reste à part : le code ne
        sait pas lequel le texte désigne. Un prénom seul n'est jamais rattaché,
        « Antoine » pouvant être un autre Antoine que celui que le texte nomme
        en entier.
        """
        par_cle: dict[tuple[str, str], dict] = {}
        for entite in entites:
            cle = (entite["type"], entite["nom"].casefold().strip())
            if cle in par_cle:
                par_cle[cle]["provenances"].extend(entite["provenances"])
            else:
                par_cle[cle] = {
                    "type": entite["type"],
                    "nom": entite["nom"],
                    "alias": [],
                    "provenances": list(entite["provenances"]),
                }
        # Du plus long au plus court, pour que « Terentius Varron » rejoigne
        # « Marcus Terentius Varron » avant que « Varron » ne les compare.
        retenues: list[dict] = []
        for entite in sorted(par_cle.values(), key=lambda e: -len(e["nom"].split())):
            mots = entite["nom"].casefold().split()
            porteurs = [
                r
                for r in retenues
                if entite["type"] in par_nom_de_famille
                and r["type"] == entite["type"]
                and len(r["nom"].split()) > len(mots)
                and r["nom"].casefold().split()[-len(mots) :] == mots
            ]
            if len(porteurs) == 1:
                porteurs[0]["alias"] = sorted({*porteurs[0]["alias"], entite["nom"], *entite["alias"]})
                porteurs[0]["provenances"].extend(entite["provenances"])
            else:
                retenues.append(entite)
        for entite in retenues:
            entite["provenances"].sort(key=lambda p: p["debut"])
        resultat = sorted(retenues, key=lambda e: e["provenances"][0]["debut"])
        for numero, entite in enumerate(resultat, start=1):
            entite["id"] = f"N{numero:03d}"
        return resultat

    @staticmethod
    def chronologie(evenements: list[dict]) -> dict:
        dates = [e for e in evenements if e["date"]["iso"]]
        historique = sorted(dates, key=lambda e: (cle_tri(e["date"]["iso"]), e["provenances"][0]["debut"]))
        return {
            "ordre_historique": [e["id"] for e in historique],
            "ordre_narratif": [e["id"] for e in sorted(evenements, key=lambda e: e["provenances"][0]["debut"])],
            "non_dates": [e["id"] for e in evenements if not e["date"]["iso"]],
        }

    def traite(self, chemin: Path) -> tuple[dict, Mesures, Path]:
        with Chrono() as total:
            document = charge_document(chemin)
            segments = segmente(document, self.config.taille_segment)
            dossier = self.config.dossier_travail / nom_dossier(chemin, document.sha256)
            ancien = self.config.dossier_travail / f"{chemin.stem}-{document.sha256[:12]}"
            if not dossier.exists() and ancien.is_dir():
                # Un dossier à l'ancien nom garde son cache : on le reprend tel
                # quel plutôt que de le déplacer sous une passe en cours.
                dossier = ancien
            mesures = Mesures(segments=len(segments))
            self.journal.ecrit("debut_document", chemin=str(chemin), sha256=document.sha256, segments=len(segments))
            evenements, entites, manques, rejets = [], [], [], []
            for segment in segments:
                donnees = self.extrait_segment(document, segment, dossier, mesures)
                if donnees is None:
                    mesures.segments_rejetes += 1
                    rejets.append(
                        {
                            "segment": segment.index,
                            "nature": "segment",
                            "motif": "aucune extraction valide",
                            "element": None,
                        }
                    )
                    continue
                ev, en, ma = self.verifie_segment(segment, donnees, mesures, rejets)
                evenements += ev
                entites += en
                manques += ma
            evenements = self.fusionne(evenements, mesures)
            renvoi = renvoi_pages(chemin, document.sha256)
            if renvoi is not None:
                self.renvoie_aux_pages(renvoi, evenements, entites)
            resultat = {
                "atelier": __version__,
                "document": {
                    "chemin": str(chemin),
                    "sha256": document.sha256,
                    "caracteres": len(document.texte),
                    "segments": len(segments),
                    **({"transcription": renvoi.publiable()} if renvoi is not None else {}),
                },
                "domaine": {
                    "nom": self.domaine.nom,
                    "version": self.domaine.version,
                    "empreinte": self.domaine.empreinte,
                },
                "modele": {
                    "nom": self.config.modele.nom,
                    "parametres": self.config.modele.publiable(),
                    "empreinte_consigne": hashlib.sha256(self.domaine.consigne.encode("utf-8")).hexdigest()[:16],
                },
                "evenements": evenements,
                "entites": self.regroupe_entites(entites, self.domaine.par_nom_de_famille),
                "chronologie": self.chronologie(evenements),
                "manques": manques,
                "rejets": rejets,
            }
            ecarts = erreurs(schema_resultat(self.domaine), resultat)
            if ecarts:  # défaut de l'atelier lui-même : on s'arrête net.
                raise AssertionError("Résultat non conforme au schéma : " + " ; ".join(ecarts[:10]))
        self.journal.ecrit("fin_document", sha256=document.sha256, duree_totale_s=total.duree, **_resume(mesures))
        return resultat, mesures, dossier


def _resume(mesures: Mesures) -> dict:
    donnees = dict(mesures.__dict__)
    donnees["erreurs"] = len(mesures.erreurs)
    donnees["duree_machine_s"] = round(mesures.duree_machine_s, 3)
    return donnees
