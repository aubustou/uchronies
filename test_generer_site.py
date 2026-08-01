"""Tests de régression du générateur de site."""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from generer_site import genere


class TestFiltrageFrise(unittest.TestCase):
    def test_les_cartes_masquees_restent_invisibles(self) -> None:
        """Le style des cartes ne doit pas annuler leur attribut HTML hidden."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            genere(sortie)

            styles = (sortie / "assets" / "style.css").read_text(encoding="utf-8")
            accueil = (sortie / "index.html").read_text(encoding="utf-8")

        self.assertIn("[hidden] { display:none !important; }", styles)
        self.assertIn("data-annee-divergence=", accueil)
        self.assertIn('id="frise-debut"', accueil)
        self.assertRegex(accueil, r'assets/style\.css\?v=[0-9a-f]{12}')
        self.assertRegex(accueil, r'assets/app\.js\?v=[0-9a-f]{12}')


if __name__ == "__main__":
    unittest.main()
