"""Le dépôt déclare l'atelier, qui reste installable seul sur la machine d'inférence."""

from __future__ import annotations

import tomllib
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
# Les deux paquets du dépôt et le dossier où vit chacun.
DOSSIERS = {"uchronies": "src/uchronies", "atelier": "atelier/atelier"}


def charge(chemin: Path) -> dict:
    return tomllib.loads(chemin.read_text(encoding="utf-8"))


class TestPackagingDeLAtelier(unittest.TestCase):
    def setUp(self) -> None:
        self.depot = charge(RACINE / "pyproject.toml")
        self.atelier = charge(RACINE / "atelier" / "pyproject.toml")

    def test_l_installation_du_depot_fournit_le_paquet_et_la_commande(self):
        trouve = self.depot["tool"]["setuptools"]["packages"]["find"]
        self.assertEqual(trouve["where"], ["src", "atelier"])
        self.assertIn("atelier*", trouve["include"])
        self.assertEqual(self.depot["project"]["scripts"]["atelier"], "atelier.cli:main")
        self.assertTrue((RACINE / DOSSIERS["atelier"] / "cli.py").is_file())

    def test_les_donnees_de_paquet_declarees_existent(self):
        for paquet, motifs in self.depot["tool"]["setuptools"]["package-data"].items():
            dossier = RACINE / DOSSIERS[paquet]
            for motif in motifs:
                self.assertTrue(list(dossier.glob(motif)), f"{paquet} : aucun fichier pour {motif}")

    def test_l_atelier_reste_installable_seul(self):
        self.assertEqual(self.atelier["project"]["name"], "atelier")
        obligatoires = self.atelier["project"]["dependencies"]
        self.assertEqual(obligatoires, ["jsonschema>=4.23,<5"])
        # Sa dépendance obligatoire est aussi celle du dépôt : sans cela,
        # l'installation de développement ne suffirait pas à le faire tourner.
        for exigence in obligatoires:
            self.assertIn(exigence, self.depot["project"]["dependencies"])

    def test_la_lecture_des_pdf_est_la_meme_des_deux_cotes(self):
        self.assertEqual(
            self.depot["project"]["optional-dependencies"]["atelier"],
            self.atelier["project"]["optional-dependencies"]["pdf"],
        )


if __name__ == "__main__":
    unittest.main()
