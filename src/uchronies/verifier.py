#!/usr/bin/env python3
"""Vérifie le format de toutes les fiches d'uchronies.

Les règles sont celles de schemas/fiche.schema.json et ne nécessitent aucune
dépendance externe afin de pouvoir être exécutées dans la CI.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from .site import SOURCE_DIR, lit_fiche, verifie_dossiers_sans_fiche, verifie_fiche


def main() -> None:
    parser = argparse.ArgumentParser(description="Vérifie le format des fiches d'uchronies.")
    parser.add_argument("--source", type=Path, default=SOURCE_DIR, help="dossier scenarios_par_classe à vérifier")
    args = parser.parse_args()
    source = args.source.resolve()
    verifie_dossiers_sans_fiche(source)
    fiches = sorted(source.glob("*/*/fiche.yaml"))
    if not fiches:
        raise FileNotFoundError(f"Aucune fiche.yaml dans : {source}")
    for fiche in fiches:
        verifie_fiche(lit_fiche(fiche.parent), fiche)
    print(f"Format valide : {len(fiches)} fiche(s) vérifiée(s).")


if __name__ == "__main__":
    main()
