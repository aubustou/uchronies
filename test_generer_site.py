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

    def test_les_jaquettes_sont_copiees_et_affichees(self) -> None:
        """Une jaquette est disponible dans la vignette et la fiche associées."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            genere(sortie)

            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            fiche = (sortie / "scenarios" / "02-201.html").read_text(encoding="utf-8")

            jaquette = sortie / "assets" / "jaquettes" / "02-201.png"
            self.assertTrue(jaquette.is_file())
            self.assertIn('class="jaquette-carte"', accueil)
            self.assertIn('assets/jaquettes/02-201.png?v=', accueil)
            self.assertIn('class="jaquette-fiche"', fiche)
            self.assertIn('../assets/jaquettes/02-201.png?v=', fiche)


if __name__ == "__main__":
    unittest.main()
