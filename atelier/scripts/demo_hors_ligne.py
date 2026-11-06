#!/usr/bin/env python3
"""Démonstration sans GPU : le pipeline complet face au faux serveur des tests.

Les extractions viennent d'un « modèle » factice et déterministe : la
démonstration montre la mécanique (vérifications, rejets, rapport, banc), pas
la qualité d'un vrai modèle.

    python scripts/demo_hors_ligne.py [dossier_sortie]
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "tests"))

from faux_serveur import FauxServeur, faux_modele  # noqa: E402

from atelier.cli import main  # noqa: E402


def demo(sortie: Path) -> int:
    sortie.mkdir(parents=True, exist_ok=True)
    os.chdir(sortie)
    Path("atelier.toml").write_text("taille_segment = 400\n", encoding="utf-8")
    with FauxServeur(faux_modele(echecs_initiaux=1)) as serveur:
        os.environ["ATELIER_URL"] = serveur.url
        return main(["banc", str(RACINE / "demo" / "valmy-1792.md"), "--sortie", "banc"])


if __name__ == "__main__":
    raise SystemExit(demo(Path(sys.argv[1] if len(sys.argv) > 1 else "demo-hors-ligne").resolve()))
