"""Banc d'essai reproductible : extraction mesurée, comparée à des références.

Une référence est un fichier `<document>.reference.json`, corrigé à la main :

    {"evenements": [{"citation": "...", "categorie": "evenement_divergence",
                     "date_iso": "1940-06", "niveau": "noyau"}]}

Elle peut aussi vivre à l'écart du corpus, dans le dossier passé à
`--references`, et déclarer alors le document qu'elle corrige par un champ
`document` qui termine le chemin de celui-ci.

`niveau` est facultatif et vaut `noyau` pour les événements qu'aucune
extraction sérieuse ne peut manquer : un rappel d'ensemble dépend de la
granularité du correcteur, le rappel du noyau beaucoup moins.

`exhaustive: false` déclare une référence qui ne relève que son noyau. Le
rappel d'ensemble et la précision n'ont alors aucun sens — les événements
extraits que la référence ne réclame pas sont peut-être justes — et le banc
rend `null` pour ces deux-là plutôt qu'un chiffre qu'il ne peut pas porter.

Un événement extrait correspond à un événement de référence lorsque leurs
passages se chevauchent dans le document. On en tire rappel, précision,
exactitude des catégories et des dates.

L'appariement est un contre un : un événement extrait qui couvre deux attendus
— deux phrases citées d'un tenant, ou trois années d'une même phrase — n'est
crédité qu'une fois, et l'autre attendu compte en manque. C'est la règle du
protocole, fixée avant les résultats, et elle est voulue : le code ne sait pas
distinguer une vraie fusion de deux faits d'une citation qui déborde sur la
phrase voisine, et les dates des faits fondus sont perdues. Mais un manque de
cette sorte ne se relit pas comme une omission : le banc le nomme à part, parmi
les `evenements_fondus`, et en donne le compte. Les mesures système (mémoire, énergie)
ne sont rapportées que si elles sont réellement lisibles sur la machine ;
sinon elles valent `null`, jamais une estimation.
"""

from __future__ import annotations

import json
import platform
import shutil
import subprocess
import threading
import time
from pathlib import Path

from atelier.documents import charge_document
from atelier.verification import chevauche, localise


class SondeGPU:
    """Échantillonne `nvidia-smi` chaque seconde pendant un traitement."""

    CHAMPS = "power.draw,memory.used,utilization.gpu"

    def __init__(self) -> None:
        self.disponible = shutil.which("nvidia-smi") is not None
        self.mesures: list[tuple[float, list[str]]] = []
        self._arret = threading.Event()

    def _lit(self) -> list[str] | None:
        try:
            sortie = subprocess.run(
                ["nvidia-smi", f"--query-gpu={self.CHAMPS}", "--format=csv,noheader,nounits"],
                capture_output=True,
                text=True,
                timeout=5,
                check=True,
            ).stdout.strip()
        except (subprocess.SubprocessError, OSError):
            return None
        return [v.strip() for v in sortie.splitlines()[0].split(",")] if sortie else None

    def _boucle(self) -> None:
        while not self._arret.wait(1.0):
            valeurs = self._lit()
            if valeurs:
                self.mesures.append((time.monotonic(), valeurs))

    def __enter__(self) -> SondeGPU:
        if self.disponible:
            self._fil = threading.Thread(target=self._boucle, daemon=True)
            self._fil.start()
        return self

    def __exit__(self, *_: object) -> None:
        self._arret.set()
        if self.disponible:
            self._fil.join(timeout=5)

    def synthese(self) -> dict:
        def colonne(i: int) -> list[float]:
            valeurs = []
            for _, ligne in self.mesures:
                try:
                    valeurs.append(float(ligne[i]))
                except (ValueError, IndexError):  # « [N/A] », « Not Supported »…
                    pass
            return valeurs

        puissance, memoire, usage = colonne(0), colonne(1), colonne(2)
        energie = None
        if len(puissance) == len(self.mesures) and len(self.mesures) > 1:
            # Intégration en trapèzes de la puissance mesurée, en wattheures.
            energie = (
                sum(
                    (t2 - t1) * (p1 + p2) / 2
                    for (t1, _), (t2, _), p1, p2 in zip(
                        self.mesures, self.mesures[1:], puissance, puissance[1:], strict=False
                    )
                )
                / 3600
            )
        return {
            "echantillons": len(self.mesures),
            "puissance_gpu_moyenne_w": round(sum(puissance) / len(puissance), 1) if puissance else None,
            "energie_gpu_wh": round(energie, 3) if energie is not None else None,
            "memoire_gpu_max_mib": max(memoire) if memoire else None,
            "utilisation_gpu_moyenne_pct": round(sum(usage) / len(usage), 1) if usage else None,
            "note": None if self.disponible else "nvidia-smi absent : aucune mesure GPU",
        }


def memoire_systeme_mib() -> dict:
    """Mémoire totale et disponible lue dans /proc/meminfo (Linux)."""
    try:
        lignes = Path("/proc/meminfo").read_text().splitlines()
    except OSError:
        return {"totale": None, "disponible": None}
    valeurs = {ligne.split(":")[0]: int(ligne.split()[1]) // 1024 for ligne in lignes if ligne.split()[1:2]}
    return {"totale": valeurs.get("MemTotal"), "disponible": valeurs.get("MemAvailable")}


def paragraphes(texte: str) -> list[dict]:
    """Passages des paragraphes de prose : ni titre, ni ligne presque vide.

    Sert à mesurer la couverture, seule grandeur du banc qui ne dépende pas de
    la granularité du correcteur : elle dit quelle part du document l'extraction
    a touchée, sans rien savoir de ce qu'il fallait y trouver.
    """
    trouves, position = [], 0
    for bloc in texte.split("\n\n"):
        debut = texte.find(bloc, position)
        position = debut + len(bloc)
        if bloc.strip() and not bloc.lstrip().startswith("#") and len(bloc.strip()) > 80:
            trouves.append({"debut": debut, "fin": position})
    return trouves


def compare(resultat: dict, chemin_document: Path, reference: dict) -> dict:
    """Rappel, précision, exactitude et couverture, par chevauchement des passages."""
    texte = charge_document(chemin_document).texte
    attendus, introuvables = [], []
    for ref in reference["evenements"]:
        position = localise(ref["citation"], texte)
        if position is None:
            introuvables.append(ref["citation"])
        else:
            attendus.append({**ref, "passage": {"debut": position[0], "fin": position[1]}})
    trouves = resultat["evenements"]
    apparies, categories_justes, dates_justes, dates_comparables = 0, 0, 0, 0
    noyau = sum(1 for ref in attendus if ref.get("niveau") == "noyau")
    apparies_noyau = 0
    utilises: set[str] = set()
    manques: list[str] = []
    fondus: list[dict] = []
    for ref in attendus:
        candidat = next(
            (
                e
                for e in trouves
                if e["id"] not in utilises and any(chevauche(ref["passage"], p) for p in e["provenances"])
            ),
            None,
        )
        if candidat is None:
            # Sans la citation manquée, un rappel en baisse ne dit pas ce qu'il
            # faut relire : c'est la seule trace de l'écart à la référence.
            manques.append(ref["citation"])
            # Un événement extrait chevauche ce passage, mais il est déjà pris :
            # le modèle a fondu cet attendu dans un autre, il ne l'a pas omis.
            if any(chevauche(ref["passage"], p) for e in trouves for p in e["provenances"]):
                fondus.append(ref)
            continue
        utilises.add(candidat["id"])
        apparies += 1
        apparies_noyau += ref.get("niveau") == "noyau"
        categories_justes += candidat["categorie"] == ref["categorie"]
        if ref.get("date_iso") is not None or candidat["date"]["iso"] is not None:
            dates_comparables += 1
            dates_justes += candidat["date"]["iso"] == ref.get("date_iso")

    def taux(n: int, d: int) -> float | None:
        return round(n / d, 3) if d else None

    exhaustive = reference.get("exhaustive", True)
    paras = paragraphes(texte)
    couverts = sum(any(chevauche(para, p) for e in trouves for p in e["provenances"]) for para in paras)
    return {
        "attendus": len(attendus),
        "paragraphes": len(paras),
        "paragraphes_couverts": couverts,
        "couverture": taux(couverts, len(paras)),
        "extraits": len(trouves),
        "apparies": apparies,
        "exhaustive": exhaustive,
        "rappel": taux(apparies, len(attendus)) if exhaustive else None,
        "rappel_noyau": taux(apparies_noyau, noyau),
        "precision": taux(apparies, len(trouves)) if exhaustive else None,
        "categories_exactes": taux(categories_justes, apparies),
        "dates_exactes": taux(dates_justes, dates_comparables),
        "evenements_manques": manques,
        "fondus": len(fondus),
        "fondus_noyau": sum(1 for ref in fondus if ref.get("niveau") == "noyau"),
        "evenements_fondus": [ref["citation"] for ref in fondus],
        "references_introuvables": introuvables,
    }


def environnement() -> dict:
    return {
        "machine": platform.machine(),
        "systeme": platform.platform(),
        "python": platform.python_version(),
        "memoire_mib": memoire_systeme_mib(),
    }


def ecrit_banc(dossier: Path, lignes: list[dict], contexte: dict) -> tuple[Path, Path]:
    dossier.mkdir(parents=True, exist_ok=True)
    chemin_json = dossier / "banc.json"
    chemin_json.write_text(
        json.dumps({"contexte": contexte, "documents": lignes}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    entete = (
        "| document | segments | durée machine (s) | jetons sortie | retenus | rejetés "
        "| rappel | rappel noyau | précision | catégories | dates | couverture |"
    )
    tableau = [entete, "|" + "---|" * 12]
    for ligne in lignes:
        c = ligne.get("comparaison") or {}
        tableau.append(
            f"| {Path(ligne['document']).name} | {ligne['mesures']['segments']} | {ligne['mesures']['duree_machine_s']} "
            f"| {ligne['mesures']['jetons_sortie']} | {ligne['evenements_retenus']} | {ligne['mesures']['evenements_rejetes']} "
            f"| {c.get('rappel')} | {c.get('rappel_noyau')} | {c.get('precision')} "
            f"| {c.get('categories_exactes')} | {c.get('dates_exactes')} | {c.get('couverture')} |"
        )
    manques = []
    for ligne in lignes:
        c = ligne.get("comparaison") or {}
        fondus = set(c.get("evenements_fondus") or [])
        for citation in c.get("evenements_manques") or []:
            nature = " *(fondu dans un autre événement extrait)*" if citation in fondus else ""
            manques.append(f"- `{Path(ligne['document']).name}` : {citation}{nature}")
    chemin_md = dossier / "banc.md"
    chemin_md.write_text(
        "# Banc d'essai\n\n```json\n"
        + json.dumps(contexte, ensure_ascii=False, indent=2)
        + "\n```\n\n"
        + "\n".join(tableau)
        + "\n"
        + ("\n## Événements de la référence non appariés\n\n" + "\n".join(manques) + "\n" if manques else ""),
        encoding="utf-8",
    )
    return chemin_json, chemin_md
