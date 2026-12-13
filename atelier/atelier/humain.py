"""Méthode humaine de comparaison : saisie sans IA, chronométrage, confrontation.

`PROTOCOLE.md` demande qu'un relecteur qualifié produise, sans IA, la même
extraction que l'atelier sur trois des dix scénarios, en se chronométrant
(`humain.csv`). Ce module ne fait rien de cette extraction : il la vérifie, la
chronomètre et la mesure, avec le code même qui mesure le modèle.

La saisie est au format d'une référence (`references/*.reference.json`) —
`document`, puis des événements à `citation`, `categorie`, `date_iso` et
`niveau` —, plus ce que l'atelier extrait aussi et qu'une référence ne porte
pas : une `description` et les `entites` de chaque événement, et la liste des
entités nommées. Le même fichier sert donc deux fois :

- comme **extraction** : convertie en événements à provenances, elle passe par
  `banc.compare` contre les références, comme une passe du modèle ;
- comme **référence** : relevée en entier (`exhaustive: true`) et sans voir
  d'extraction, elle mesure les passes du modèle sur ce document, et, face à
  un brouillon de `references/brouillons/`, l'accord entre deux annotateurs.

Une saisie humaine n'est vérifiée qu'après l'arrêt du chronomètre : la
vérification est une étape à part, chronométrée à part, et le code n'y corrige
rien. Il dit ce qui ne passerait pas pour le modèle.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import statistics
from datetime import datetime
from pathlib import Path

from atelier.banc import compare
from atelier.corrections import FORME_ISO, _paragraphe, alertes_date, place
from atelier.documents import charge_document
from atelier.verification import annees_citees, chevauche, contient, coupures_de_phrase

NIVEAUX = ("noyau", "complet")
COLONNES_TEMPS = (
    "scenario",
    "relecteur",
    "etape",
    "debut",
    "fin",
    "minutes",
    "elements_corriges",
    "elements_ajoutes",
    "elements_supprimes",
    "remarques",
)
# Les étapes qui font la méthode humaine seule. La vérification par le code et
# tout ce qui suit l'arrêt du chronomètre restent dans `humain.csv`, mais hors
# du temps comparé à celui de l'atelier.
ETAPES_METHODE = ("lecture", "saisie")
# Toute étape chronométrée est l'une de celles-ci : une faute de frappe
# (« lecure ») sortirait ses minutes du temps de la méthode sans rien dire.
ETAPES = (*ETAPES_METHODE, "verification")
BLOQUANT, ALERTE = "bloquant", "alerte"
MESURES = ("rappel", "rappel_noyau", "precision", "categories_exactes", "dates_exactes", "couverture", "extraits")


def charge_saisie(chemin: Path) -> dict:
    saisie = json.loads(chemin.read_text(encoding="utf-8"))
    if not isinstance(saisie.get("document"), str) or not isinstance(saisie.get("evenements"), list):
        raise ValueError(f"{chemin} : une saisie déclare `document` et une liste `evenements`.")
    return saisie


def document_de(saisie: dict, racine: Path) -> Path:
    """Le document que la saisie déclare, cherché sous la racine du dépôt."""
    chemin = racine / saisie["document"]
    if not chemin.is_file():
        raise FileNotFoundError(f"document introuvable : {chemin}")
    return chemin


def numero_scenario(saisie: dict) -> str:
    """« 14-11 » pour `…/14-11 - La République syndicale de 1995/scenario.md`."""
    return Path(saisie["document"]).parent.name.split(" ", 1)[0]


def verifie(saisie: dict, texte: str, categories: list[str], types_entite: list[str]) -> list[tuple[str, str]]:
    """Ce qui, dans la saisie, ne passerait pas les vérifications faites au modèle.

    Rend des couples (niveau, message). **Bloquant** : ce qui empêche de mesurer
    la saisie ou de la prendre pour référence — une citation introuvable ou
    ambiguë, deux événements sur le même passage (le banc apparie un contre
    un), une catégorie, un niveau, une date, une
    description ou des entités absents ou mal formés, une saisie qui ne se
    déclare pas exhaustive. **Alerte** : ce que le code signale aussi pour le
    modèle, et qu'une saisie recevable peut garder — une date que le paragraphe
    n'écrit pas (celle d'un titre à une seule année, que la règle admet), une
    citation à cheval sur deux phrases, plusieurs années citées pour un
    événement sans date, un nom d'entité que le document n'écrit pas.
    """
    problemes: list[tuple[str, str]] = []

    def bloque(message: str) -> None:
        problemes.append((BLOQUANT, message))

    def alerte(message: str) -> None:
        problemes.append((ALERTE, message))

    if saisie.get("exhaustive") is not True:
        bloque("la saisie relève tout le document : `exhaustive` doit valoir true")
    places: list[tuple[int, dict]] = []
    for rang, evenement in enumerate(saisie["evenements"], start=1):
        etiquette = f"événement {rang}"
        citation = evenement.get("citation") or ""
        if evenement.get("categorie") not in categories:
            bloque(f"{etiquette} : catégorie inconnue : {evenement.get('categorie')!r}")
        if evenement.get("niveau") not in NIVEAUX:
            bloque(f"{etiquette} : niveau à choisir entre noyau et complet : {evenement.get('niveau')!r}")
        if not isinstance(evenement.get("description"), str) or not evenement["description"].strip():
            bloque(f"{etiquette} : description absente")
        entites = evenement.get("entites")
        if not isinstance(entites, list) or not all(isinstance(nom, str) for nom in entites):
            bloque(f"{etiquette} : `entites` doit être une liste de noms, vide s'il n'y en a pas")
            entites = []
        if "date_iso" not in evenement:
            bloque(f"{etiquette} : `date_iso` absente (null si le texte n'écrit pas de date)")
        iso = evenement.get("date_iso")
        if iso is not None and not (isinstance(iso, str) and FORME_ISO.match(iso)):
            bloque(f"{etiquette} : date mal formée : {iso!r} (AAAA, AAAA-MM ou AAAA-MM-JJ, -AAAA avant notre ère)")
            iso = None
        try:
            debut, fin, _ = place(citation, texte)
        except ValueError as erreur:
            bloque(f"{etiquette} : {erreur}")
            continue
        passage = {"debut": debut, "fin": fin}
        for autre_rang, autre in places:
            if chevauche(passage, autre):
                bloque(f"{etiquette} : même passage que l'événement {autre_rang}")
        places.append((rang, passage))
        for message in alertes_date(iso, _paragraphe(texte, debut, fin)):
            alerte(f"{etiquette} : {message}")
        if coupures_de_phrase(citation):
            alerte(f"{etiquette} : citation à cheval sur deux phrases")
        if iso is None and len(annees_citees(citation)) > 1:
            annees = ", ".join(str(a) for a in sorted(annees_citees(citation)))
            alerte(f"{etiquette} : sans date, mais la citation écrit plusieurs années ({annees})")
        for nom in entites:
            if not contient(texte, nom):
                alerte(f"{etiquette} : entité non écrite dans le document : {nom!r}")
    for entite in saisie.get("entites") or []:
        if entite.get("type") not in types_entite:
            bloque(f"entité {entite.get('nom')!r} : type inconnu : {entite.get('type')!r}")
        if not contient(texte, entite.get("nom") or ""):
            alerte(f"entité {entite.get('nom')!r} : nom non écrit dans le document")
    return problemes


def en_resultat(saisie: dict, texte: str) -> dict:
    """La saisie mise à la forme que `banc.compare` lit d'une passe du modèle.

    Une citation introuvable est laissée de côté, comme le code rejette celle
    du modèle : elle ne compte ni dans les extraits ni dans les appariés.
    """
    evenements = []
    for rang, evenement in enumerate(saisie["evenements"], start=1):
        try:
            debut, fin, _ = place(evenement.get("citation") or "", texte)
        except ValueError:
            continue
        evenements.append(
            {
                "id": f"H{rang:03d}",
                "categorie": evenement.get("categorie"),
                "date": {"iso": evenement.get("date_iso")},
                "provenances": [{"debut": debut, "fin": fin}],
            }
        )
    return {"evenements": evenements}


def references_de(chemin_document: Path, dossiers: list[Path]) -> list[Path]:
    """Toutes les références qui déclarent ce document, dans les dossiers donnés."""
    cible = str(chemin_document.resolve())
    trouvees = []
    for dossier in dossiers:
        for candidate in sorted(dossier.glob("*.reference.json")):
            declare = json.loads(candidate.read_text(encoding="utf-8")).get("document")
            if declare and cible.endswith(str(Path(declare))):
                trouvees.append(candidate)
    return trouvees


def configuration(resultat: dict) -> dict:
    """Ce qui doit être identique d'une passe à l'autre pour qu'on les agrège.

    La consigne s'identifie par `modele.empreinte_consigne`, pas par
    `domaine.empreinte`, qui hache le fichier entier, commentaires compris.
    """
    modele, domaine = resultat.get("modele") or {}, resultat.get("domaine") or {}
    return {
        "modele": modele.get("nom"),
        "parametres": modele.get("parametres"),
        "empreinte_consigne": modele.get("empreinte_consigne"),
        "domaine": f"{domaine.get('nom')} {domaine.get('version')}",
    }


def passes_de(chemin_document: Path, dossiers: list[Path]) -> list[Path]:
    """Les `resultat.json` extraits de ce document exactement, par son empreinte.

    Un `resultat.corrige.json` n'en est pas un : il porte les décisions d'un
    correcteur, et ne mesure plus le modèle. Les passes trouvées doivent
    partager une seule configuration (`PROTOCOLE.md`) : sinon la médiane
    mêlerait des conditions, et la recherche s'arrête en les nommant, pour
    qu'on désigne les dossiers d'une seule série.
    """
    empreinte = hashlib.sha256(chemin_document.read_bytes()).hexdigest()
    trouves = []
    for dossier in dossiers:
        for candidat in sorted(dossier.rglob("resultat.json")):
            try:
                if json.loads(candidat.read_text(encoding="utf-8"))["document"]["sha256"] == empreinte:
                    trouves.append(candidat)
            except (KeyError, TypeError, ValueError):
                continue
    configurations: dict[str, list[Path]] = {}
    for chemin in trouves:
        cle = json.dumps(configuration(json.loads(chemin.read_text(encoding="utf-8"))), sort_keys=True)
        configurations.setdefault(cle, []).append(chemin)
    if len(configurations) > 1:
        detail = "\n".join(
            f"  - {len(chemins)} passe(s), {cle} : {', '.join(str(c.parent) for c in chemins[:3])}"
            for cle, chemins in configurations.items()
        )
        raise ValueError(
            f"{chemin_document.name} : les passes trouvées mêlent {len(configurations)} configurations ;"
            f" désigner par --passes les dossiers d'une seule série.\n{detail}"
        )
    return trouves


def synthese(mesures: list[dict]) -> dict:
    """Médiane et étendue de chaque mesure sur les passes, jamais un chiffre seul."""
    resume = {"passes": len(mesures)}
    for cle in MESURES:
        valeurs = [m[cle] for m in mesures if m.get(cle) is not None]
        resume[cle] = (
            {"mediane": round(statistics.median(valeurs), 3), "min": min(valeurs), "max": max(valeurs)}
            if valeurs
            else None
        )
    return resume


def minutes(ligne: dict) -> float | None:
    """La colonne `minutes`, sinon l'écart entre `debut` et `fin`."""
    if (ligne.get("minutes") or "").strip():
        return float(ligne["minutes"].replace(",", "."))
    if (ligne.get("debut") or "").strip() and (ligne.get("fin") or "").strip():
        ecart = datetime.fromisoformat(ligne["fin"].strip()) - datetime.fromisoformat(ligne["debut"].strip())
        return round(ecart.total_seconds() / 60, 1)
    return None


def lit_temps(chemin: Path) -> list[dict]:
    if not chemin.is_file():
        return []
    with chemin.open(encoding="utf-8", newline="") as flux:
        return list(csv.DictReader(flux))


def temps_par_etape(lignes: list[dict], scenario: str) -> dict[str, float]:
    totaux: dict[str, float] = {}
    for ligne in lignes:
        if ligne.get("scenario", "").strip() != scenario:
            continue
        duree = minutes(ligne)
        if duree is not None:
            etape = ligne.get("etape", "").strip()
            totaux[etape] = round(totaux.get(etape, 0) + duree, 1)
    return totaux


def chrono(chemin: Path, scenario: str | None, etape: str | None, relecteur: str, maintenant: datetime) -> list[str]:
    """Ferme l'étape ouverte, puis ouvre `etape` sur `scenario` (sauf `stop`).

    Écrit dans `humain.csv`, au gabarit de `PROTOCOLE.md`. Une seule étape est
    ouverte à la fois : en ouvrir une ferme la précédente, et `stop` ferme sans
    rien ouvrir, pour une pause comme pour la fin.
    """
    if etape not in (*ETAPES, "stop", None):
        raise ValueError(f"étape inconnue : {etape!r} ; choisir parmi {', '.join(ETAPES)}, ou stop")
    lignes = lit_temps(chemin)
    messages = []
    horodatage = maintenant.isoformat(timespec="seconds")
    for ligne in lignes:
        if (ligne.get("debut") or "").strip() and not (ligne.get("fin") or "").strip():
            ligne["fin"] = horodatage
            ligne["minutes"] = str(minutes({**ligne, "minutes": ""}))
            messages.append(f"fermé : {ligne['scenario']} {ligne['etape']}, {ligne['minutes']} min")
    if etape and etape != "stop":
        if not scenario:
            raise ValueError("ouvrir une étape demande le numéro du scénario")
        lignes.append(
            {cle: "" for cle in COLONNES_TEMPS}
            | {"scenario": scenario, "relecteur": relecteur, "etape": etape, "debut": horodatage}
        )
        messages.append(f"ouvert : {scenario} {etape}, à {horodatage}")
    # Écrit à côté, puis remplace d'un coup : une interruption au milieu de
    # l'écriture ne peut pas tronquer les relevés déjà faits.
    provisoire = chemin.with_name(chemin.name + ".provisoire")
    with provisoire.open("w", encoding="utf-8", newline="") as flux:
        ecrivain = csv.DictWriter(flux, fieldnames=COLONNES_TEMPS, extrasaction="ignore")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)
        flux.flush()
        os.fsync(flux.fileno())
    os.replace(provisoire, chemin)
    return messages


def confronte(
    saisie: dict,
    chemin_document: Path,
    references: list[Path],
    passes: list[Path],
    temps: list[dict],
) -> dict:
    """Toutes les mesures de la séance pour un document, au format du banc.

    - la saisie face à chaque référence trouvée (relue ou brouillon) ;
    - les passes du modèle face aux mêmes références, en médiane et étendue ;
    - les passes du modèle face à la saisie, prise pour référence ;
    - le temps humain par étape, et le temps de la méthode seule.
    """
    texte = charge_document(chemin_document).texte
    extraction = en_resultat(saisie, texte)
    resultats = [json.loads(p.read_text(encoding="utf-8")) for p in passes]
    face_aux_references = []
    for chemin in references:
        reference = json.loads(chemin.read_text(encoding="utf-8"))
        face_aux_references.append(
            {
                "reference": chemin.name,
                "relue": reference.get("relu", True),
                "humain": compare(extraction, chemin_document, reference),
                "modele": synthese([compare(r, chemin_document, reference) for r in resultats]),
            }
        )
    reference_humaine = {
        "evenements": saisie["evenements"],
        "exhaustive": saisie.get("exhaustive", True),
    }
    scenario = numero_scenario(saisie)
    etapes = temps_par_etape(temps, scenario)
    methode = round(sum(etapes.get(e, 0) for e in ETAPES_METHODE), 1)
    mots = len(texte.split())
    return {
        "scenario": scenario,
        "document": saisie["document"],
        "mots": mots,
        "evenements_saisis": len(saisie["evenements"]),
        "evenements_places": len(extraction["evenements"]),
        "entites_saisies": len(saisie.get("entites") or []),
        "passes_modele": [str(p) for p in passes],
        "configuration_modele": configuration(resultats[0]) if resultats else None,
        "face_aux_references": face_aux_references,
        "modele_face_a_la_saisie": synthese([compare(r, chemin_document, reference_humaine) for r in resultats]),
        "temps": {
            "par_etape": etapes,
            "methode_seule_min": methode or None,
            "mots_par_heure": round(mots / methode * 60) if methode else None,
            "evenements_par_heure": round(len(extraction["evenements"]) / methode * 60, 1) if methode else None,
        },
    }


def _cellule(valeur) -> str:
    if valeur is None:
        return "—"
    if isinstance(valeur, dict):
        return f"{valeur['mediane']} [{valeur['min']}–{valeur['max']}]"
    return str(valeur)


def rapport_markdown(confrontations: list[dict]) -> str:
    lignes = ["# Méthode humaine sans IA, confrontée au banc", ""]
    for c in confrontations:
        t = c["temps"]
        lignes += [
            f"## {Path(c['document']).parent.name}",
            "",
            f"{c['mots']} mots ; {c['evenements_saisis']} événements saisis, dont {c['evenements_places']} placés "
            f"dans le texte ; {c['entites_saisies']} entités ; {len(c['passes_modele'])} passes du modèle.",
            "",
            "Configuration des passes : "
            + (
                json.dumps(c["configuration_modele"], ensure_ascii=False)
                if c["configuration_modele"]
                else "aucune passe"
            )
            + ".",
            "",
            "Temps humain par étape (minutes) : "
            + (", ".join(f"{e} {m}" for e, m in t["par_etape"].items()) or "aucun relevé dans humain.csv")
            + ".",
            f"Méthode seule ({' + '.join(ETAPES_METHODE)}) : {_cellule(t['methode_seule_min'])} min, "
            f"{_cellule(t['mots_par_heure'])} mots et {_cellule(t['evenements_par_heure'])} événements par heure.",
            "",
            "| face à | qui | " + " | ".join(MESURES) + " |",
            "|---|---|" + "---|" * len(MESURES),
        ]
        for f in c["face_aux_references"]:
            nom = f["reference"] + ("" if f["relue"] else " (brouillon non relu)")
            lignes.append(f"| {nom} | humain | " + " | ".join(_cellule(f["humain"].get(m)) for m in MESURES) + " |")
            modele = f["modele"]
            lignes.append(
                f"| {nom} | modèle ({modele['passes']} passes) | "
                + " | ".join(_cellule(modele.get(m)) for m in MESURES)
                + " |"
            )
        modele = c["modele_face_a_la_saisie"]
        lignes.append(
            f"| saisie humaine | modèle ({modele['passes']} passes) | "
            + " | ".join(_cellule(modele.get(m)) for m in MESURES)
            + " |"
        )
        lignes += [
            "",
            "Le modèle se lit en médiane [étendue] de ses passes. La saisie est une passe unique : "
            "elle situe, elle ne se sépare de rien, et face à une référence écrite par la même personne "
            "elle mesure une cohérence avec soi-même, pas un accord.",
            "",
        ]
    return "\n".join(lignes)
