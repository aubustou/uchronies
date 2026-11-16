"""Corrections humaines d'un résultat, gardées à part et réappliquées à l'export.

Le résultat d'une extraction n'est jamais réécrit : c'est la trace de ce que le
modèle a proposé et de ce que le code a vérifié. Les décisions d'un correcteur
vivent dans un fichier voisin, `corrections.json`, et l'export produit un
`resultat.corrige.json` qui les applique.

Une correction humaine reste vérifiée comme le reste : une date posée par le
correcteur que le paragraphe de la citation n'écrit pas reçoit une alerte, et
le résultat corrigé doit encore satisfaire le schéma du domaine.

Un résultat corrigé n'est pas une référence du banc : le protocole exige
qu'une référence s'écrive sur le texte seul, sans voir d'extraction, parce
qu'une ébauche corrigée rend le rappel flatteur.
"""

from __future__ import annotations

import copy
import csv
import io
import json
import re
from datetime import UTC, datetime
from pathlib import Path

from atelier.documents import charge_document
from atelier.extraction import Atelier
from atelier.verification import date_attestee, precision_de

FICHIER = "corrections.json"
DECISIONS = ("a_examiner", "valide", "rejete")
MOTIF_REJET = "rejeté par le correcteur"
FORME_ISO = re.compile(r"^-?\d{4}(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?)?$")


def charge(dossier: Path, resultat: dict) -> dict:
    """Corrections du dossier, ou un jeu vide lié à ce document.

    Les corrections portent l'empreinte du document qu'elles corrigent : une
    réextraction d'un document modifié renumérote les événements, et des
    décisions prises sur l'ancien texte n'y désigneraient plus les mêmes faits.
    """
    chemin = dossier / FICHIER
    vide = {"document_sha256": resultat["document"]["sha256"], "evenements": {}}
    if not chemin.is_file():
        return vide
    donnees = json.loads(chemin.read_text(encoding="utf-8"))
    if donnees.get("document_sha256") != resultat["document"]["sha256"]:
        raise ValueError(f"{chemin} corrige un autre état du document : empreinte différente.")
    return donnees


def enregistre(dossier: Path, corrections: dict) -> None:
    chemin = dossier / FICHIER
    provisoire = chemin.with_name(chemin.name + ".part")
    provisoire.write_text(json.dumps(corrections, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    provisoire.replace(chemin)


def decide(corrections: dict, resultat: dict, categories: list[str], identifiant: str, saisie: dict) -> dict:
    """Enregistre la décision d'un correcteur sur un événement, après contrôle.

    Seuls les champs qui diffèrent de la proposition sont gardés : un champ
    renvoyé tel quel n'est pas une correction.
    """
    evenement = next((e for e in resultat["evenements"] if e["id"] == identifiant), None)
    if evenement is None:
        raise KeyError(identifiant)
    decision = saisie.get("decision", "a_examiner")
    if decision not in DECISIONS:
        raise ValueError(f"décision inconnue : {decision}")
    entree: dict = {"decision": decision}
    categorie = saisie.get("categorie", evenement["categorie"])
    # Une catégorie inchangée passe même si le domaine actuel ne la connaît
    # plus : seul un changement se contrôle contre le domaine.
    if categorie != evenement["categorie"] and categorie not in categories:
        raise ValueError(f"catégorie inconnue : {categorie}")
    if categorie != evenement["categorie"]:
        entree["categorie"] = categorie
    description = " ".join(saisie.get("description", evenement["description"]).split())
    if not description:
        raise ValueError("une description ne peut pas être vide")
    if description != evenement["description"]:
        entree["description"] = description
    iso = saisie.get("date_iso", evenement["date"]["iso"] or "").strip() or None
    if iso is not None and not FORME_ISO.match(iso):
        raise ValueError(f"date ISO mal formée : {iso} (attendu AAAA, AAAA-MM ou AAAA-MM-JJ, -AAAA avant notre ère)")
    if iso != evenement["date"]["iso"]:
        entree["date_iso"] = iso
    note = " ".join(saisie.get("note", "").split())
    if note:
        entree["note"] = note
    if entree == {"decision": "a_examiner"}:
        corrections["evenements"].pop(identifiant, None)
    else:
        entree["horodatage"] = datetime.now(UTC).isoformat(timespec="seconds")
        corrections["evenements"][identifiant] = entree
    return entree


def _paragraphe(texte: str, debut: int, fin: int) -> str:
    """Le paragraphe qui contient le passage : là où une date doit être écrite."""
    avant = texte.rfind("\n\n", 0, debut)
    apres = texte.find("\n\n", fin)
    return texte[avant + 2 if avant >= 0 else 0 : apres if apres >= 0 else len(texte)]


def applique(resultat: dict, corrections: dict, texte: str | None) -> dict:
    """Le résultat après corrections, conforme au même schéma.

    Un événement rejeté passe parmi les rejets, avec son motif ; un événement
    corrigé garde sa provenance et reçoit une alerte qui nomme ce que le
    correcteur a changé. La chronologie est recalculée. `texte` est le
    document, quand il est lisible et identique à celui de l'extraction : il
    sert à vérifier qu'une date posée à la main est écrite près de la citation.
    """
    corrige = copy.deepcopy(resultat)
    gardes = []
    for evenement in corrige["evenements"]:
        entree = corrections["evenements"].get(evenement["id"])
        if entree is None:
            gardes.append(evenement)
            continue
        if entree["decision"] == "rejete":
            corrige["rejets"].append(
                {
                    "segment": evenement["provenances"][0]["segment"],
                    "nature": "evenement",
                    "motif": MOTIF_REJET + (f" : {entree['note']}" if entree.get("note") else ""),
                    "element": evenement,
                }
            )
            continue
        changes = []
        if "categorie" in entree:
            changes.append(f"catégorie {evenement['categorie']} → {entree['categorie']}")
            evenement["categorie"] = entree["categorie"]
        if "description" in entree:
            changes.append("description")
            evenement["description"] = entree["description"]
        if "date_iso" in entree:
            iso = entree["date_iso"]
            changes.append(f"date {evenement['date']['iso'] or 'aucune'} → {iso or 'aucune'}")
            evenement["date"] = {
                "texte": evenement["date"]["texte"],
                "iso": iso,
                "precision": precision_de(iso) if iso else "inconnue",
            }
            if iso and texte is not None:
                p = evenement["provenances"][0]
                if not date_attestee({"iso": iso, "texte": None}, _paragraphe(texte, p["debut"], p["fin"])):
                    evenement["alertes"].append(
                        f"date posée par le correcteur, non écrite dans le paragraphe de la citation : {iso}"
                    )
        if changes:
            evenement["alertes"].append("corrigé à la main : " + ", ".join(changes))
        if entree["decision"] == "valide":
            evenement["alertes"].append("validé par le correcteur")
        if entree.get("note"):
            evenement["alertes"].append(f"note du correcteur : {entree['note']}")
        gardes.append(evenement)
    corrige["evenements"] = gardes
    corrige["chronologie"] = Atelier.chronologie(gardes)
    return corrige


def texte_verifie(resultat: dict, racines: list[Path]) -> tuple[str | None, str]:
    """Le texte du document s'il est retrouvé à l'identique, et pourquoi sinon.

    Les positions d'une provenance ne valent que pour le texte extrait : un
    document modifié depuis montrerait des passages décalés, donc il n'est pas
    montré du tout.
    """
    chemin = Path(resultat["document"]["chemin"])
    # Un résultat produit sur une autre machine porte un chemin absolu qui n'existe
    # pas ici : on en essaie les fins sous chaque racine. L'empreinte, vérifiée
    # ensuite, dit seule si le fichier trouvé est le bon.
    fins = [Path(*chemin.parts[i:]) for i in range(1 if chemin.is_absolute() else 0, len(chemin.parts))]
    candidats = ([chemin] if chemin.is_absolute() else []) + [r / fin for fin in fins for r in racines]
    differents = []
    for candidat in dict.fromkeys(candidats):
        if candidat.is_file():
            document = charge_document(candidat)
            if document.sha256 == resultat["document"]["sha256"]:
                return document.texte, str(candidat)
            differents.append(candidat)
    if differents:
        return None, f"{differents[0]} a changé depuis l'extraction : passages non affichés"
    return None, f"document introuvable : {chemin}"


def _cellule(texte: str) -> str:
    """Neutralise une cellule qu'un tableur lirait comme une formule.

    Seulement pour le texte libre : une date avant notre ère commence par
    « - » et doit rester telle quelle.
    """
    return "'" + texte if texte[:1] in ("=", "+", "-", "@", "\t", "\r") else texte


def frise_csv(resultat: dict) -> str:
    """La frise en CSV : ordre historique, puis les événements sans date."""
    evenements = {e["id"]: e for e in resultat["evenements"]}
    flux = io.StringIO()
    ecrivain = csv.writer(flux)
    ecrivain.writerow(
        ["id", "date_iso", "precision", "categorie", "description", "citation", "debut", "fin", "alertes"]
    )
    ordre = resultat["chronologie"]["ordre_historique"] + resultat["chronologie"]["non_dates"]
    for identifiant in ordre:
        e = evenements[identifiant]
        p = e["provenances"][0]
        ecrivain.writerow(
            [
                e["id"],
                e["date"]["iso"] or "",
                e["date"]["precision"],
                e["categorie"],
                _cellule(e["description"]),
                _cellule(e["citation"]),
                p["debut"],
                p["fin"],
                _cellule(" | ".join(e["alertes"])),
            ]
        )
    return flux.getvalue()
