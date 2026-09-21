"""Vérifie que les jaquettes produites entrent correctement dans la chaîne du dépôt.

Le post-traitement n'est pas réimplémenté ici : `uchronies-generer` convertit déjà
`jaquette.png` en `assets/jaquettes/<classe>-<numéro>.webp` de 720 px de large,
qualité 82, et calcule le paramètre de cache `?v=` comme les douze premiers
caractères du SHA-256 du WebP publié. Réencoder à la main contournerait ce cache
et risquerait de diverger du nommage.

Ce script se contente donc de *contrôler* le résultat : il génère le site dans un
dossier jetable et vérifie, pour les clés demandées, que le fichier existe, qu'il
fait bien 720 × 1080, qu'il porte une empreinte de cache et que son poids reste
dans la fourchette des jaquettes déjà en ligne.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

RACINE = Path(__file__).resolve().parents[2]
LARGEUR_ATTENDUE = 720
# Le générateur cale la largeur et laisse la hauteur suivre le rapport de la source :
# quatre jaquettes du corpus sortent en 720 × 1082 parce que leur PNG fait 1023 × 1537.
HAUTEURS_ACCEPTEES = range(1078, 1083)
# Fourchette relevée sur les 145 jaquettes déjà en ligne (24 à 225 Ko, médiane 106),
# élargie pour ne signaler que les vraies aberrations d'encodage.
POIDS_ATTENDU_KO = (20, 260)


def genere_site(sortie: Path) -> None:
    executable = RACINE / ".venv" / "bin" / "uchronies-generer"
    commande = [str(executable)] if executable.is_file() else ["uchronies-generer"]
    subprocess.run([*commande, "--sortie", str(sortie)], check=True, cwd=RACINE, capture_output=True)


def empreintes_cache(index: Path) -> dict[str, str]:
    """Relève le `?v=` que le site attache à chaque jaquette."""
    motif = re.compile(r"assets/jaquettes/([^\"?]+)\.webp\?v=([0-9a-f]+)")
    return {nom: version for nom, version in motif.findall(index.read_text(encoding="utf-8"))}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cles", nargs="*", help="Clés à contrôler ; par défaut, toutes les jaquettes publiées.")
    parser.add_argument("--journal", type=Path, default=Path(__file__).with_name("journal.jsonl"))
    parser.add_argument("--depuis-journal", action="store_true", help="Contrôle les clés produites par le lot.")
    arguments = parser.parse_args()

    cles = arguments.cles or []
    if arguments.depuis_journal and arguments.journal.is_file():
        cles += [
            json.loads(ligne)["cle"]
            for ligne in arguments.journal.read_text(encoding="utf-8").splitlines()
            if ligne.strip() and json.loads(ligne).get("statut") == "produite"
        ]

    with tempfile.TemporaryDirectory(prefix="uchronies-verif-") as jetable:
        sortie = Path(jetable) / "public"
        genere_site(sortie)
        versions = empreintes_cache(sortie / "index.html")
        dossier = sortie / "assets" / "jaquettes"
        a_controler = sorted(set(cles)) or sorted(
            p.stem for p in dossier.glob("*.webp") if not p.name.startswith("defaut-")
        )

        anomalies = 0
        poids = []
        for cle in a_controler:
            fichier = dossier / f"{cle}.webp"
            if not fichier.is_file():
                print(f"  MANQUE   {cle} : aucun {fichier.name} publié")
                anomalies += 1
                continue
            with Image.open(fichier) as image:
                dimensions = image.size
            ko = fichier.stat().st_size / 1024
            poids.append(ko)
            problemes = []
            if dimensions[0] != LARGEUR_ATTENDUE or dimensions[1] not in HAUTEURS_ACCEPTEES:
                problemes.append(f"{dimensions[0]} × {dimensions[1]} au lieu de 720 × 1080")
            if cle not in versions:
                problemes.append("aucune empreinte ?v= dans index.html")
            if not POIDS_ATTENDU_KO[0] <= ko <= POIDS_ATTENDU_KO[1]:
                problemes.append(f"{ko:.0f} Ko hors de la fourchette {POIDS_ATTENDU_KO[0]}–{POIDS_ATTENDU_KO[1]} Ko")
            if problemes:
                print(f"  ANOMALIE {cle} : " + " ; ".join(problemes))
                anomalies += 1

        print(f"\n{len(a_controler)} jaquettes contrôlées, {anomalies} anomalie(s).")
        if poids:
            poids.sort()
            print(f"Poids WebP : {poids[0]:.0f} Ko à {poids[-1]:.0f} Ko (médiane {poids[len(poids) // 2]:.0f} Ko)")
    raise SystemExit(1 if anomalies else 0)


if __name__ == "__main__":
    main()
