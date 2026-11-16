"""Le hook prépare un environnement local et conserve les arguments du vérificateur."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
BASH = shutil.which("bash")
DIRNAME = shutil.which("dirname")

# Les interpréteurs et pip sont simulés pour exercer le hook sans téléchargement.
# La disposition Windows est reproduite sur disque ; ces tests tournent sous POSIX.
SIMULATEUR_PYTHON = r"""
import json
import os
import shlex
import shutil
import sys
from pathlib import Path

with Path(os.environ["JOURNAL"]).open("a") as journal:
    journal.write(json.dumps([Path(sys.argv[0]).name, *sys.argv[1:]]) + "\n")

disposition = os.environ.get("DISPOSITION_VENV", "bin")
suffixe = ".exe" if disposition == "Scripts" else ""
if sys.argv[1:3] == ["-m", "venv"]:
    venv = Path(sys.argv[3])
    executables = venv / disposition
    executables.mkdir(parents=True, exist_ok=True)
    (executables / "activate").write_text(
        "export VIRTUAL_ENV=" + shlex.quote(str(venv)) + "\n"
        + "export PATH=" + shlex.quote(str(executables)) + ':"$PATH"\n'
    )
    python = executables / ("python" + suffixe)
    shutil.copyfile(__file__, python)
    python.chmod(0o755)
elif sys.argv[1:4] == ["-m", "pip", "install"]:
    verificateur = Path(os.environ["VIRTUAL_ENV"]) / disposition / ("uchronies-verifier" + suffixe)
    verificateur.write_text(
        "#!" + sys.executable + "\n"
        + "import json, os, sys\n"
        + "print(json.dumps([os.environ['VIRTUAL_ENV'], sys.argv[1:]]))\n"
        + "sys.exit(int(os.environ.get('CODE_VERIFICATEUR', '0')))\n"
    )
    verificateur.chmod(0o755)
else:
    sys.exit("Commande Python inattendue : " + repr(sys.argv))
"""


@unittest.skipUnless(os.name == "posix" and BASH and DIRNAME, "Nécessite Bash et dirname sous POSIX")
class TestVerificationDuCorpus(unittest.TestCase):
    def setUp(self) -> None:
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.base = Path(temporaire.name)
        self.depot = self.base / "depot avec espaces"
        (self.depot / "scripts").mkdir(parents=True)
        self.script = self.depot / "scripts" / "verifie-corpus.sh"
        shutil.copyfile(RACINE / "scripts" / "verifie-corpus.sh", self.script)
        self.venv = self.depot / ".venv"
        self.commandes = self.base / "commandes"
        self.commandes.mkdir()
        (self.commandes / "dirname").symlink_to(DIRNAME)
        self.simulateur = self.base / "simulateur.py"
        self.simulateur.write_text(f"#!{sys.executable}\n{SIMULATEUR_PYTHON}", encoding="utf-8")
        self.simulateur.chmod(0o755)
        self.journal = self.base / "appels.jsonl"
        self.environ = os.environ | {"PATH": str(self.commandes), "JOURNAL": str(self.journal)}
        self.environ.pop("VIRTUAL_ENV", None)

    def prepare_venv(self, disposition: str = "bin", *, avec_verificateur: bool = True) -> None:
        if self.venv.exists():
            shutil.rmtree(self.venv)
        self.environ["DISPOSITION_VENV"] = disposition
        environnement = self.environ | {"VIRTUAL_ENV": str(self.venv)}
        commandes = [["-m", "venv", str(self.venv)]]
        if avec_verificateur:
            commandes.append(["-m", "pip", "install", "-e", f"{self.depot}[dev]"])
        for arguments in commandes:
            subprocess.run([sys.executable, str(self.simulateur), *arguments], env=environnement, check=True)
        self.journal.unlink()

    def lance(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [BASH, str(self.script), *arguments],
            cwd=self.base,
            env=self.environ,
            text=True,
            capture_output=True,
        )

    def appels(self) -> list[list[str]]:
        return [json.loads(ligne) for ligne in self.journal.read_text().splitlines()] if self.journal.exists() else []

    def test_reutilise_les_deux_dispositions_et_transmet_arguments_et_code_de_sortie(self) -> None:
        for disposition in ("bin", "Scripts"):
            with self.subTest(disposition=disposition):
                self.prepare_venv(disposition)
                self.environ["CODE_VERIFICATEUR"] = "23"
                resultat = self.lance("--source", "corpus avec espaces")
                self.assertEqual(resultat.returncode, 23, resultat.stderr)
                self.assertEqual(json.loads(resultat.stdout), [str(self.venv), ["--source", "corpus avec espaces"]])
                self.assertEqual(self.appels(), [])

    def test_installe_la_commande_manquante_avec_le_python_local(self) -> None:
        for disposition, python in (("bin", "python"), ("Scripts", "python.exe")):
            with self.subTest(disposition=disposition):
                self.prepare_venv(disposition, avec_verificateur=False)
                resultat = self.lance()
                self.assertEqual(resultat.returncode, 0, resultat.stderr)
                self.assertEqual(json.loads(resultat.stdout), [str(self.venv), []])
                self.assertEqual(self.appels(), [[python, "-m", "pip", "install", "-e", f"{self.depot}[dev]"]])

    def verifie_creation(self, python: str) -> None:
        shutil.copyfile(self.simulateur, self.commandes / python)
        (self.commandes / python).chmod(0o755)
        resultat = self.lance()
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
        self.assertEqual(json.loads(resultat.stdout), [str(self.venv), []])
        self.assertEqual(
            self.appels(),
            [[python, "-m", "venv", str(self.venv)], ["python", "-m", "pip", "install", "-e", f"{self.depot}[dev]"]],
        )

    def test_cree_le_venv_avec_python3(self) -> None:
        self.verifie_creation("python3")

    def test_cree_le_venv_avec_python_si_python3_est_absent(self) -> None:
        self.verifie_creation("python")

    def test_signale_un_venv_sans_activation(self) -> None:
        self.venv.mkdir()
        resultat = self.lance()
        self.assertEqual(resultat.returncode, 1)
        self.assertIn("incomplet", resultat.stderr)
        self.assertIn("Scripts/activate", resultat.stderr)
        self.assertNotIn("No such file", resultat.stderr)

    def test_signale_un_venv_sans_interpreteur(self) -> None:
        self.prepare_venv()
        (self.venv / "bin" / "python").unlink()
        resultat = self.lance()
        self.assertEqual(resultat.returncode, 1)
        self.assertIn("interpréteur Python", resultat.stderr)

    def test_signale_l_absence_de_python_pour_creer_le_venv(self) -> None:
        resultat = self.lance()
        self.assertEqual(resultat.returncode, 1)
        self.assertIn("Python 3 est introuvable", resultat.stderr)
