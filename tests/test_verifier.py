"""Tests des contrôles éditoriaux du vérificateur."""

from __future__ import annotations

import unittest
from pathlib import Path
from unittest.mock import patch

from uchronies.site import ScenarioDeveloppe
from uchronies.verifier import verifie_plan_scenarios


class TestPlanDesScenarios(unittest.TestCase):
    def setUp(self) -> None:
        self.fiche = Path("scenario") / "fiche.yaml"
        self.metadata: dict[str, object] = {"titre": "Une divergence plausible"}

    def verifie(self, markdown: str) -> None:
        scenario = ScenarioDeveloppe("Scénario 1", markdown)
        with patch("uchronies.verifier.trouve_scenarios", return_value=[scenario]):
            verifie_plan_scenarios(self.fiche, self.metadata)

    def test_accepte_le_plan_documente(self) -> None:
        self.verifie(
            "# Une divergence plausible\n\n"
            "## Prologue — Le monde avant la bifurcation\n\nAvant.\n\n"
            "# I. Le point de divergence — 2026\n\nAprès.\n\n"
            "## Une conséquence\n\nSuite.\n"
        )

    def test_accepte_des_sous_parties_datees_sous_des_chapitres_romains(self) -> None:
        # 813, 814… : sous des chapitres romains, un `##` daté est une sous-partie.
        self.verifie(
            "# Une divergence plausible\n\n## Prologue\n\n# I. Le point de divergence\n\n"
            "## 1981 : l'alternance teste l'impartialité\n\n# II. La suite\n\n## 2. Un détail numéroté\n"
        )
        # 303 : une date comprise dans la période du chapitre daté parent.
        self.verifie(
            "# Une divergence plausible\n\n## Principe général\n\nCadre.\n\n"
            "# 1939-1945 — La guerre\n\n## 1940 — La victoire empoisonnée\n\n## Les limites militaires\n"
        )

    def test_refuse_les_ecarts_qui_cassaient_l_extraction(self) -> None:
        cas = (
            (
                "titre initial",
                "Préface.\n\n# Une divergence plausible\n\n## Prologue\n\n# I. Divergence\n",
                "commencer",
            ),
            ("titre différent", "# Un autre titre\n\n## Prologue\n\n# I. Divergence\n", "commencer"),
            ("préambule", "# Une divergence plausible\n\n# I. Divergence\n", "préambule"),
            (
                "chapitre H1",
                "# Une divergence plausible\n\n## Prologue\n\n## La suite\n\n# Conclusion\n",
                "chapitres en `#`",
            ),
            (
                "chapitre H2",
                "# Une divergence plausible\n\n## Prologue\n\n## I. Divergence\n\n# Conclusion\n",
                "niveau 1",
            ),
            (
                "chapitre arabe rétrogradé",
                "# Une divergence plausible\n\n## Résumé\n\n# 1. Divergence\n\n## 1.1 Détail\n\n## 2. La suite\n",
                "`2. La suite` doit être un titre de niveau 1",
            ),
            (
                "chapitre daté rétrogradé",
                "# Une divergence plausible\n\n## Prologue\n\n# 1429-1435 : l'effondrement\n\n"
                "## 1435-1447 : la fin des Valois\n",
                "`1435-1447 : la fin des Valois` doit être un titre de niveau 1",
            ),
        )
        for diagnostic, markdown, message in cas:
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaises(ValueError) as capture:
                    self.verifie(markdown)
                self.assertIn("scenario.md", str(capture.exception))
                self.assertIn(message, str(capture.exception))

    def test_ignore_les_faux_titres_d_un_bloc_de_code(self) -> None:
        self.verifie(
            "# Une divergence plausible\n\n"
            "## Principe général\n\n"
            "```md\n## I. Ceci est un exemple\n```\n\n"
            "# I. Le véritable chapitre\n"
        )


if __name__ == "__main__":
    unittest.main()
