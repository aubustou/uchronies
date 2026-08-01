"""Tests de régression du générateur de site."""

from __future__ import annotations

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


if __name__ == "__main__":
    unittest.main()
