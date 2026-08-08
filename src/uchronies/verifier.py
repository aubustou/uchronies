#!/usr/bin/env python3
"""Vérifie le format de toutes les fiches d'uchronies.

Les règles sont celles de schemas/fiche.schema.json et ne nécessitent aucune
dépendance externe afin de pouvoir être exécutées dans la CI.
"""

from __future__ import annotations

from .site import SOURCE_DIR, lit_fiche, verifie_dossiers_sans_fiche, verifie_fiche


def main() -> None:
    verifie_dossiers_sans_fiche()
    fiches = sorted(SOURCE_DIR.glob("*/*/fiche.yaml"))
    if not fiches:
        raise FileNotFoundError(f"Aucune fiche.yaml dans : {SOURCE_DIR}")
    for fiche in fiches:
        verifie_fiche(lit_fiche(fiche.parent), fiche)
    print(f"Format valide : {len(fiches)} fiche(s) vérifiée(s).")


if __name__ == "__main__":
    main()
