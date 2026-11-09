#!/usr/bin/env python3
"""Situe les scénarios d'un échantillon dans le corpus développé.

Pour chaque scénario nommé, rend sa classe, sa date de divergence et, pour
quatre grandeurs du texte, sa valeur et son rang centile dans le corpus :

- ``mots`` : la longueur du document ; le nombre de lignes, lui, dépend de la
  coupe des paragraphes et ne mesure pas la longueur ;
- ``car_par`` : la longueur moyenne d'un paragraphe hors titres, dont dépend
  la couverture (PROTOCOLE.md, références, point 4) ;
- ``annees_pour_mille`` : les années écrites en chiffres pour mille mots ;
- ``reculs`` : la part des années citées qui reviennent plus de dix ans avant
  la plus tardive déjà citée. C'est un indice des retours en arrière, pas leur
  mesure : il compte aussi bien un rappel historique qu'un flash-back, et ne
  lit que les années de 1000 à 2099, si bien qu'il est nul pour un document
  antique ou préhistorique sans vingt telles années.

Ne demande que la bibliothèque standard.

    python scripts/profil_echantillon.py <racine du dépôt> 179 210 335 ...
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ANNEE = re.compile(r"\b(1[0-9]{3}|20[0-9]{2})\b")
ANNEE_LARGE = re.compile(r"\b(1[0-9]{3}|20[0-9]{2}|[1-9][0-9]{2})\b")
NOMS = ("scenario.md", "scenario-complet.md", "developpement.md")


def document(dossier: Path) -> Path | None:
    for nom in NOMS:
        if (dossier / nom).exists():
            return dossier / nom
    variantes = sorted(dossier.glob("scenario-[0-9]*.md"))
    return variantes[0] if variantes else None


def reculs(texte: str) -> float | None:
    annees = [int(a) for a in ANNEE.findall(texte)]
    if len(annees) < 20:
        return None
    plus_tardive, compte = annees[0], 0
    for annee in annees[1:]:
        if annee < plus_tardive - 10:
            compte += 1
        plus_tardive = max(plus_tardive, annee)
    return round(compte / len(annees), 3)


def profil(dossier: Path, doc: Path) -> dict:
    texte = doc.read_text(encoding="utf-8")
    paragraphes = [p for p in re.split(r"\n\s*\n", texte) if p.strip() and not p.lstrip().startswith("#")]
    mots = len(texte.split())
    fiche = (dossier / "fiche.yaml").read_text(encoding="utf-8")
    divergence = re.search(r"^date_divergence:\s*[\"']?([^\"'\n]+)", fiche, re.M)
    return {
        "numero": dossier.name.split(" - ")[0],
        "classe": dossier.parent.name.split(" - ")[1].split(" ")[0].rstrip("."),
        "divergence": divergence.group(1) if divergence else "?",
        "mots": mots,
        "car_par": round(len(texte) / max(1, len(paragraphes))),
        "annees_pour_mille": round(1000 * len(ANNEE_LARGE.findall(texte)) / max(1, mots), 1),
        "reculs": reculs(texte),
    }


def centile(valeurs: list[float], valeur: float) -> int:
    return round(100 * sum(1 for v in valeurs if v < valeur) / len(valeurs))


def main(arguments: list[str]) -> int:
    if len(arguments) < 2:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    racine = Path(arguments[0]) / "scenarios_par_classe"
    corpus = []
    for fiche in sorted(racine.glob("*/*/fiche.yaml")):
        doc = document(fiche.parent)
        if doc is not None:
            corpus.append(profil(fiche.parent, doc))
    print(f"{len(corpus)} scénarios développés")
    grandeurs = ("mots", "car_par", "annees_pour_mille", "reculs")
    distributions = {g: [p[g] for p in corpus if p[g] is not None] for g in grandeurs}
    for g in grandeurs:
        v = sorted(distributions[g])
        print(f"  {g} : min {v[0]}, médiane {v[len(v) // 2]}, p90 {v[9 * len(v) // 10]}, max {v[-1]}")
    par_numero = {p["numero"]: p for p in corpus}
    for numero in arguments[1:]:
        p = par_numero.get(numero)
        if p is None:
            print(f"{numero} : absent du corpus développé")
            continue
        cellules = []
        for g in grandeurs:
            if p[g] is None:
                cellules.append(f"{g} —")
            else:
                cellules.append(f"{g} {p[g]} (p{centile(distributions[g], p[g])})")
        print(f"{numero} [{p['classe']}, {p['divergence']}] " + ", ".join(cellules))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
