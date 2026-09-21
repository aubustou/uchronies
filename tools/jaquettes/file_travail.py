"""Établit la file de travail des jaquettes manquantes.

Une fiche « manque » de jaquette quand son dossier ne porte ni `jaquette.png`
ni `jaquette.webp` : le site lui sert alors le modèle partagé de sa période
(`defaut-historique.webp` et ses variantes), exactement comme le fait
`prochaine_jaquette()` dans `src/uchronies/site.py`.

Sortie : un JSON versionnable, trié, que consomment le générateur de prompts
et l'exécution par lot.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[2]
CORPUS = RACINE / "scenarios_par_classe"
NOMS_JAQUETTE = ("jaquette.png", "jaquette.webp")


def modele_defaut(classe_id: int) -> str:
    """Reproduit le choix de modèle partagé de `site.prochaine_jaquette`."""
    if classe_id <= 6:
        return "historique"
    if classe_id <= 8:
        return "guerre"
    if classe_id <= 12 or classe_id == 15:
        return "contemporain"
    return "metahistoire"


@dataclass(frozen=True)
class Entree:
    """Un scénario à illustrer, désigné comme le site le nomme."""

    cle: str
    classe: str
    numero: str
    slug: str
    titre: str
    dossier: str
    modele_defaut: str
    format: str
    statut: str
    niveau_editorial: str


def charge_fiches(corpus: Path = CORPUS) -> list[tuple[Path, dict]]:
    return [(f, yaml.safe_load(f.read_text(encoding="utf-8"))) for f in sorted(corpus.glob("*/*/fiche.yaml"))]


def a_une_jaquette(dossier: Path) -> bool:
    return any((dossier / nom).is_file() for nom in NOMS_JAQUETTE)


def construit_file(corpus: Path = CORPUS) -> dict:
    entrees: list[Entree] = []
    total = 0
    pourvues = 0
    for fiche_path, fiche in charge_fiches(corpus):
        total += 1
        dossier = fiche_path.parent
        if a_une_jaquette(dossier):
            pourvues += 1
            continue
        classe = dossier.parent.name[:2]
        numero = str(fiche["numero"])
        publication = fiche.get("publication", {})
        entrees.append(
            Entree(
                cle=f"{classe}-{numero}",
                classe=classe,
                numero=numero,
                slug=fiche["slug"],
                titre=fiche["titre"],
                dossier=str(dossier.relative_to(RACINE)),
                modele_defaut=modele_defaut(int(classe)),
                format=publication.get("format", ""),
                statut=publication.get("statut", ""),
                niveau_editorial=publication.get("niveau_editorial", ""),
            )
        )
    return {
        "genere_le": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fiches_totales": total,
        "jaquettes_existantes": pourvues,
        "a_produire": len(entrees),
        "entrees": [asdict(e) for e in entrees],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sortie",
        type=Path,
        default=Path(__file__).with_name("file_travail.json"),
        help="Chemin du JSON produit.",
    )
    parser.add_argument("--resume", action="store_true", help="N'affiche que le décompte, sans écrire.")
    arguments = parser.parse_args()

    file_travail = construit_file()
    if not arguments.resume:
        arguments.sortie.write_text(json.dumps(file_travail, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"File écrite : {arguments.sortie}")
    print(
        f"{file_travail['fiches_totales']} fiches, "
        f"{file_travail['jaquettes_existantes']} jaquettes existantes, "
        f"{file_travail['a_produire']} à produire."
    )


if __name__ == "__main__":
    main()
