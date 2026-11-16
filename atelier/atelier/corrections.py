"""Corrections humaines d'un résultat, gardées à part et réappliquées à l'export.

Le résultat d'une extraction n'est jamais réécrit : c'est la trace de ce que le
modèle a proposé et de ce que le code a vérifié. Les décisions d'un correcteur
vivent dans un fichier voisin, `corrections.json`, et l'export produit un
`resultat.corrige.json` qui les applique.

Une correction humaine reste vérifiée comme le reste : une date posée par le
correcteur que le paragraphe de la citation n'écrit pas reçoit une alerte, et
le résultat corrigé doit encore satisfaire le schéma du domaine.

Au-delà des décisions sur un événement, le correcteur peut corriger une entité
(la renommer, la retyper, la fondre dans une autre ou la rejeter), scinder un
événement fondu en plusieurs, et ajouter un événement que le modèle a omis.
Un événement ajouté ou scindé doit citer le document : sa citation est
retrouvée dans le texte à la saisie, puis de nouveau à l'export, exactement
comme une citation du modèle l'est ; un nom d'entité posé à la main doit être
écrit dans le document.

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
from atelier.verification import (
    annees_citees,
    chevauche,
    contient,
    coupures_de_phrase,
    date_attestee,
    localise,
    precision_attestee,
    precision_de,
)

FICHIER = "corrections.json"
DECISIONS = ("a_examiner", "valide", "rejete")
MOTIF_REJET = "rejeté par le correcteur"
FORME_ISO = re.compile(r"^-?\d{4}(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?)?$")
MOTIF_REJET_ENTITE = "entité rejetée par le correcteur"
PARTIES_MAX = 6
SANS_TEXTE = (
    "le document n'est pas retrouvé à l'identique : une citation ou un nom posé à la main ne peut pas être vérifié"
)


def charge(dossier: Path, resultat: dict) -> dict:
    """Corrections du dossier, ou un jeu vide lié à ce document.

    Les corrections portent l'empreinte du document qu'elles corrigent : une
    réextraction d'un document modifié renumérote les événements, et des
    décisions prises sur l'ancien texte n'y désigneraient plus les mêmes faits.
    """
    chemin = dossier / FICHIER
    vide = {
        "document_sha256": resultat["document"]["sha256"],
        "evenements": {},
        "entites": {},
        "scissions": {},
        "ajouts": {},
    }
    if not chemin.is_file():
        return vide
    donnees = json.loads(chemin.read_text(encoding="utf-8"))
    if donnees.get("document_sha256") != resultat["document"]["sha256"]:
        raise ValueError(f"{chemin} corrige un autre état du document : empreinte différente.")
    # Un fichier d'avant le 16 novembre 2026 ne connaît que les décisions sur un événement.
    for cle in ("entites", "scissions", "ajouts"):
        donnees.setdefault(cle, {})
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
    if identifiant in corrections.get("scissions", {}):
        raise ValueError("événement scindé : ce sont ses parties qui comptent, annulez la scission pour le corriger")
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
    iso = _iso(saisie.get("date_iso", evenement["date"]["iso"] or ""))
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


def _iso(saisie: str) -> str | None:
    iso = saisie.strip() or None
    if iso is not None and not FORME_ISO.match(iso):
        raise ValueError(f"date ISO mal formée : {iso} (attendu AAAA, AAAA-MM ou AAAA-MM-JJ, -AAAA avant notre ère)")
    return iso


def alertes_date(iso: str | None, paragraphe: str) -> list[str]:
    """Ce que le paragraphe de la citation n'écrit pas d'une date posée à la main.

    L'année d'abord ; puis, l'année écrite, le mois ou le jour en trop, que
    `precision_attestee` repère pour le modèle. Le code ne retouche pas la date
    du correcteur comme il retouche celle du modèle : il le signale. « Le
    lendemain » du 20 septembre 1792 fait bien un 21 septembre, mais c'est le
    correcteur qui le calcule, pas le texte qui l'écrit.
    """
    if not iso:
        return []
    if not date_attestee({"iso": iso, "texte": None}, paragraphe):
        return [f"date posée par le correcteur, non écrite dans le paragraphe de la citation : {iso}"]
    ecrite = precision_attestee(iso, [paragraphe])
    if ecrite != precision_de(iso):
        libelle = {"annee": "l'année", "mois": "le mois"}[ecrite]
        return [
            f"date posée par le correcteur plus fine que le paragraphe de la citation, qui n'en écrit que {libelle} : {iso}"
        ]
    return []


def _bornes_paragraphe(texte: str, debut: int, fin: int) -> tuple[int, int]:
    avant = texte.rfind("\n\n", 0, debut)
    apres = texte.find("\n\n", fin)
    return (avant + 2 if avant >= 0 else 0), (apres if apres >= 0 else len(texte))


def _paragraphe(texte: str, debut: int, fin: int) -> str:
    """Le paragraphe qui contient le passage : là où une date doit être écrite."""
    a, b = _bornes_paragraphe(texte, debut, fin)
    return texte[a:b]


def place(citation: str, texte: str, debut: int = 0, fin: int | None = None) -> tuple[int, int, str]:
    """Position absolue d'une citation posée à la main, entre `debut` et `fin`.

    La même recherche que pour une citation du modèle (`localise`), avec une
    exigence de plus : la citation ne doit se trouver qu'une fois dans la zone.
    Une citation qui revient ailleurs ne désigne pas un passage, et la position
    retenue serait celle de la première occurrence, pas forcément la bonne.
    """
    zone = texte[debut:fin]
    trouve = localise(citation, zone)
    if trouve is None:
        raise ValueError(f"citation introuvable dans le texte : « {citation.strip()[:80]} »")
    d, f, mode = trouve
    if localise(citation, zone[d + 1 :]) is not None:
        raise ValueError(f"citation ambiguë, présente plusieurs fois : « {citation.strip()[:80]} » ; allongez-la")
    return debut + d, debut + f, mode


def _segment_de(resultat: dict, zone: tuple[int, int]) -> int:
    """Le segment d'un passage, déduit des provenances que le résultat connaît.

    Le résultat ne garde pas les bornes des segments, mais un segment ne coupe
    pas un paragraphe : une provenance du même paragraphe donne le segment. À
    défaut, la dernière provenance qui précède en donne un, à un près si le
    paragraphe ouvre un segment où le modèle n'a rien trouvé. Le numéro de
    segment n'est qu'une indication : seules les positions comptent.
    """
    provenances = [p for e in resultat["evenements"] + resultat["entites"] for p in e["provenances"]]
    dedans = [p["segment"] for p in provenances if zone[0] <= p["debut"] < zone[1]]
    if dedans:
        return min(dedans)
    avant = [p["segment"] for p in provenances if p["debut"] <= zone[0]]
    return max(avant, default=0)


def _noms(saisie: str | list[str]) -> list[str]:
    morceaux = saisie.split(",") if isinstance(saisie, str) else saisie
    return list(dict.fromkeys(n for n in (" ".join(m.split()) for m in morceaux) if n))


def _element_ajoute(saisie: dict, categories: list[str], categorie_defaut: str | None) -> dict:
    """Les champs d'un événement saisi à la main, contrôlés et normalisés."""
    citation = " ".join(saisie.get("citation", "").split())
    if len(citation) < 3:
        raise ValueError("une citation du texte est obligatoire (trois caractères au moins)")
    description = " ".join(saisie.get("description", "").split())
    if not description:
        raise ValueError("une description ne peut pas être vide")
    categorie = saisie.get("categorie") or categorie_defaut
    if categorie != categorie_defaut and categorie not in categories:
        raise ValueError(f"catégorie inconnue : {categorie}")
    element = {
        "citation": citation,
        "description": description,
        "categorie": categorie,
        "date_iso": _iso(saisie.get("date_iso", "")),
        "entites": _noms(saisie.get("entites", "")),
    }
    note = " ".join(saisie.get("note", "").split())
    if note:
        element["note"] = note
    return element


def _verifie_element(element: dict, texte: str, zone: tuple[int, int]) -> tuple[int, int, str]:
    """Contrôle qu'un événement saisi à la main est attesté par le texte."""
    debut, fin, mode = place(element["citation"], texte, *zone)
    paragraphe = _paragraphe(texte, debut, fin)
    absents = [n for n in element["entites"] if not contient(paragraphe, n)]
    if absents:
        raise ValueError("entité absente du paragraphe de la citation : " + ", ".join(absents))
    return debut, fin, mode


def scinde(
    corrections: dict, resultat: dict, categories: list[str], identifiant: str, saisie: dict, texte: str | None
) -> dict:
    """Remplace un événement fondu par ses parties, chacune citant son paragraphe.

    Une partie cite le paragraphe de l'événement d'origine, et seulement lui :
    scinder découpe ce que le modèle a lu au même endroit, ce n'est pas ajouter
    un événement ailleurs. Une partie sans catégorie reprend celle d'origine.
    """
    evenement = next((e for e in resultat["evenements"] if e["id"] == identifiant), None)
    if evenement is None:
        raise KeyError(identifiant)
    if texte is None:
        raise ValueError(SANS_TEXTE)
    p = evenement["provenances"][0]
    zone = _bornes_paragraphe(texte, p["debut"], p["fin"])
    parties = []
    for rang in range(1, PARTIES_MAX + 1):
        champs = {c: saisie.get(f"{c}_{rang}", "") for c in ("citation", "description", "categorie", "date_iso")}
        if not any(v.strip() for c, v in champs.items() if c != "categorie"):
            continue
        champs["entites"] = saisie.get(f"entites_{rang}", ", ".join(evenement["entites"]))
        try:
            partie = _element_ajoute(champs, categories, evenement["categorie"])
            _verifie_element(partie, texte, zone)
        except ValueError as erreur:
            raise ValueError(f"partie {rang} : {erreur}") from erreur
        parties.append(partie)
    if len(parties) < 2:
        raise ValueError("une scission demande au moins deux parties")
    entree: dict = {"parties": parties}
    note = " ".join(saisie.get("note", "").split())
    if note:
        entree["note"] = note
    entree["horodatage"] = datetime.now(UTC).isoformat(timespec="seconds")
    # La décision prise sur l'événement entier ne vaut plus pour ses parties.
    corrections["evenements"].pop(identifiant, None)
    corrections["scissions"][identifiant] = entree
    return entree


def annule_scission(corrections: dict, identifiant: str) -> None:
    if corrections["scissions"].pop(identifiant, None) is None:
        raise KeyError(identifiant)


def ajoute(corrections: dict, categories: list[str], saisie: dict, texte: str | None) -> str:
    """Ajoute un événement omis, attesté par une citation unique du document."""
    if texte is None:
        raise ValueError(SANS_TEXTE)
    categorie = saisie.get("categorie", "")
    if categorie not in categories:
        raise ValueError(f"catégorie inconnue : {categorie or '(aucune)'}")
    element = _element_ajoute(saisie, categories, categorie)
    _verifie_element(element, texte, (0, len(texte)))
    numeros = [int(i[1:]) for i in corrections["ajouts"] if i[1:].isdigit()]
    identifiant = f"A{max(numeros, default=0) + 1:03d}"
    element["horodatage"] = datetime.now(UTC).isoformat(timespec="seconds")
    corrections["ajouts"][identifiant] = element
    return identifiant


def retire_ajout(corrections: dict, identifiant: str) -> None:
    if corrections["ajouts"].pop(identifiant, None) is None:
        raise KeyError(identifiant)


def decide_entite(
    corrections: dict, resultat: dict, types: list[str], identifiant: str, saisie: dict, texte: str | None
) -> dict:
    """Corrige une entité : la valider, la rejeter, la renommer, la retyper ou la fondre.

    Fondre une entité dans une autre, c'est dire que les deux désignent la même
    chose : ses mentions et ses noms passent à l'autre. Les fusions ne
    s'enchaînent pas — on ne fond pas dans une entité elle-même fondue ou
    rejetée, ni ne fond ou rejette une entité qui en reçoit une autre —, pour
    qu'une correction se lise sans remonter une chaîne. Un nouveau nom doit être
    écrit dans le document.
    """
    entites = {n["id"]: n for n in resultat["entites"]}
    entite = entites.get(identifiant)
    if entite is None:
        raise KeyError(identifiant)
    decision = saisie.get("decision", "a_examiner")
    if decision not in DECISIONS:
        raise ValueError(f"décision inconnue : {decision}")
    entree: dict = {"decision": decision}
    autres = {i: c for i, c in corrections["entites"].items() if i != identifiant}
    recoit = sorted(i for i, c in autres.items() if c.get("fusion_vers") == identifiant)
    cible = saisie.get("fusion_vers", "").strip()
    if recoit and (cible or decision == "rejete"):
        raise ValueError(f"{', '.join(recoit)} y sont fondues : annulez d'abord ces fusions")
    if cible:
        if cible == identifiant or cible not in entites:
            raise ValueError(f"entité de destination inconnue : {cible}")
        if decision == "rejete":
            raise ValueError("une entité rejetée ne se fond pas dans une autre")
        if autres.get(cible, {}).get("fusion_vers") or autres.get(cible, {}).get("decision") == "rejete":
            raise ValueError(f"{cible} est elle-même fondue ou rejetée : fondez dans l'entité qui reste")
        entree["fusion_vers"] = cible
    type_ = saisie.get("type", entite["type"])
    if type_ != entite["type"]:
        if type_ not in types:
            raise ValueError(f"type d'entité inconnu : {type_}")
        entree["type"] = type_
    nom = " ".join(saisie.get("nom", entite["nom"]).split())
    if not nom:
        raise ValueError("un nom ne peut pas être vide")
    if nom != entite["nom"]:
        if texte is None:
            raise ValueError(SANS_TEXTE)
        if not contient(texte, nom):
            raise ValueError(f"nom absent du document : {nom}")
        entree["nom"] = nom
    note = " ".join(saisie.get("note", "").split())
    if note:
        entree["note"] = note
    if entree == {"decision": "a_examiner"}:
        corrections["entites"].pop(identifiant, None)
    else:
        entree["horodatage"] = datetime.now(UTC).isoformat(timespec="seconds")
        corrections["entites"][identifiant] = entree
    return entree


def _evenement_saisi(element: dict, identifiant: str, resultat: dict, texte: str, zone, origine: str) -> dict:
    """L'événement que le code tire d'une saisie, revérifié contre le texte.

    Les alertes sont celles qu'un événement du modèle recevrait pour les mêmes
    défauts, plus celle qui dit d'où il vient.
    """
    debut, fin, mode = _verifie_element(element, texte, zone)
    iso = element["date_iso"]
    alertes = [origine]
    paragraphe = _paragraphe(texte, debut, fin)
    alertes += alertes_date(iso, paragraphe)
    coupures = coupures_de_phrase(element["citation"])
    if coupures:
        alertes.append(f"citation à cheval sur {coupures + 1} phrases : la provenance couvre plus que l'événement")
    citees = annees_citees(element["citation"])
    if len(citees) > 1 and iso is None:
        annonce = ", ".join(str(a) for a in sorted(citees))
        alertes.append(f"{len(citees)} années citées ({annonce}) pour un seul événement sans date")
    if element.get("note"):
        alertes.append(f"note du correcteur : {element['note']}")
    return {
        "id": identifiant,
        "categorie": element["categorie"],
        "description": element["description"],
        "date": {"texte": None, "iso": iso, "precision": precision_de(iso) if iso else "inconnue"},
        "citation": element["citation"],
        "provenances": [
            {
                "segment": _segment_de(resultat, _bornes_paragraphe(texte, debut, fin)),
                "debut": debut,
                "fin": fin,
                "correspondance": mode,
            }
        ],
        "entites": element["entites"],
        "incertitude": None,
        "alertes": alertes,
    }


def _signale_recouvrement(saisi: dict, resultat: dict, origine: str | None = None) -> None:
    """Un événement saisi dont la citation recouvre celle d'un événement du modèle : doublon possible."""
    recouverts = [
        e["id"]
        for e in resultat["evenements"]
        if e["id"] != origine and any(chevauche(saisi["provenances"][0], q) for q in e["provenances"])
    ]
    if recouverts:
        saisi["alertes"].append("citation qui recouvre celle de " + ", ".join(recouverts) + " : doublon possible")


def _corrige_entites(corrige: dict, corrections: dict, texte: str | None) -> None:
    """Applique les corrections d'entités, et suit les noms dans les événements."""
    # Un résultat d'avant le 8 novembre 2026 n'a pas d'`alias` : il reste corrigeable.
    entites = {n["id"]: n for n in corrige["entites"]}
    renomme: dict[str, str | None] = {}  # ancien nom → nouveau, None pour un nom retiré
    for identifiant, entree in corrections["entites"].items():
        entite = entites.get(identifiant)
        if entite is None:
            raise ValueError(f"corrections.json corrige une entité absente du résultat : {identifiant}")
        if "nom" in entree:
            if texte is None:
                raise ValueError(SANS_TEXTE)
            if not contient(texte, entree["nom"]):
                raise ValueError(f"{identifiant} : nom absent du document : {entree['nom']}")
            renomme[entite["nom"]] = entree["nom"]
            if entite["nom"].casefold() != entree["nom"].casefold():
                entite["alias"] = sorted({*entite.get("alias", []), entite["nom"]} - {entree["nom"]})
            entite["nom"] = entree["nom"]
        if "type" in entree:
            entite["type"] = entree["type"]
    retenues = []
    for entite in corrige["entites"]:
        entree = corrections["entites"].get(entite["id"], {})
        if entree.get("decision") == "rejete":
            corrige["rejets"].append(
                {
                    "segment": entite["provenances"][0]["segment"],
                    "nature": "entite",
                    "motif": MOTIF_REJET_ENTITE + (f" : {entree['note']}" if entree.get("note") else ""),
                    "element": entite,
                }
            )
            renomme[entite["nom"]] = None
            continue
        if entree.get("fusion_vers"):
            cible = entites[entree["fusion_vers"]]
            cible["alias"] = sorted({*cible.get("alias", []), entite["nom"], *entite.get("alias", [])} - {cible["nom"]})
            cible["provenances"] = sorted(cible["provenances"] + entite["provenances"], key=lambda p: p["debut"])
            renomme[entite["nom"]] = cible["nom"]
            continue
        retenues.append(entite)
    corrige["entites"] = retenues
    if not renomme:
        return

    def suit(nom: str) -> str | None:
        # Un nom renommé puis fondu passe par deux étapes ; chaque nom n'est suivi qu'une fois.
        vus: set[str] = set()
        courant: str | None = nom
        while courant is not None and courant in renomme and courant not in vus:
            vus.add(courant)
            courant = renomme[courant]
        return courant

    for evenement in corrige["evenements"]:
        avant = evenement["entites"]
        apres = list(dict.fromkeys(n for n in (suit(m) for m in avant) if n is not None))
        retires = [m for m in avant if suit(m) is None]
        if retires:
            evenement["alertes"].append("entité rejetée par le correcteur, retirée : " + ", ".join(retires))
        evenement["entites"] = apres


def applique(resultat: dict, corrections: dict, texte: str | None) -> dict:
    """Le résultat après corrections, conforme au même schéma.

    Un événement rejeté passe parmi les rejets, avec son motif ; un événement
    corrigé garde sa provenance et reçoit une alerte qui nomme ce que le
    correcteur a changé. La chronologie est recalculée. `texte` est le
    document, quand il est lisible et identique à celui de l'extraction : il
    sert à vérifier qu'une date posée à la main est écrite près de la citation.

    Un événement scindé laisse la place à ses parties, les événements ajoutés
    viennent après ceux du modèle, et les corrections d'entités s'appliquent en
    dernier, pour que les noms des événements les suivent. Tout ce qui a été
    saisi à la main est revérifié ici contre `texte` : sans lui, une scission,
    un ajout ou un renommage refuse l'export plutôt que de partir non vérifié.
    """
    corrige = copy.deepcopy(resultat)
    if texte is None and (corrections["scissions"] or corrections["ajouts"]):
        raise ValueError(SANS_TEXTE)
    gardes = []
    for evenement in corrige["evenements"]:
        scission = corrections["scissions"].get(evenement["id"])
        if scission is not None:
            p = evenement["provenances"][0]
            zone = _bornes_paragraphe(texte, p["debut"], p["fin"])
            for rang, partie in enumerate(scission["parties"]):
                origine = f"scindé à la main depuis {evenement['id']} ({rang + 1}/{len(scission['parties'])})"
                partie_ = _evenement_saisi(
                    partie, f"{evenement['id']}{'abcdefghij'[rang]}", resultat, texte, zone, origine
                )
                _signale_recouvrement(partie_, resultat, evenement["id"])
                gardes.append(partie_)
            continue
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
            if texte is not None:
                p = evenement["provenances"][0]
                evenement["alertes"] += alertes_date(iso, _paragraphe(texte, p["debut"], p["fin"]))
        if changes:
            evenement["alertes"].append("corrigé à la main : " + ", ".join(changes))
        if entree["decision"] == "valide":
            evenement["alertes"].append("validé par le correcteur")
        if entree.get("note"):
            evenement["alertes"].append(f"note du correcteur : {entree['note']}")
        gardes.append(evenement)
    for identifiant, element in corrections["ajouts"].items():
        ajoute_ = _evenement_saisi(element, identifiant, resultat, texte, (0, len(texte)), "ajouté à la main")
        _signale_recouvrement(ajoute_, resultat)
        gardes.append(ajoute_)
    corrige["evenements"] = gardes
    _corrige_entites(corrige, corrections, texte)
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
