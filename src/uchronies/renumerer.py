#!/usr/bin/env python3
"""Attribue à chaque classe sa centaine de numéros unique."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import yaml

from .site import SOURCE_DIR, lit_fiche, verifie_dossiers_sans_fiche


def ecrit_fiche(dossier: Path, metadata: dict[str, object]) -> None:
    """Réécrit une fiche plate en conservant toutes ses métadonnées."""
    (dossier / "fiche.yaml").write_text(
        yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8", newline="\n"
    )


def numero_pour_position(debut_plage: int, position: int) -> str:
    """Renvoie le numéro régulier ou celui de débordement d'une classe."""
    if position <= 100:
        return str(debut_plage + position - 1)
    return str(int(f"100{debut_plage}") + position - 101)


def changements_classe(classe: Path) -> list[tuple[Path, Path, str, dict[str, object]]]:
    classe_match = re.match(r"(\d+)", classe.name)
    if not classe_match:
        raise ValueError(f"La classe doit commencer par un numéro : {classe}")
    debut_plage = int(classe_match.group(1)) * 100
    dossiers = sorted(
        (d for d in classe.iterdir() if d.is_dir() and (d / "fiche.yaml").is_file()),
        key=lambda d: (int(lit_fiche(d).get("numero", "999999")), d.name),
    )
    changements: list[tuple[Path, Path, str, dict[str, object]]] = []
    for position, dossier in enumerate(dossiers, start=1):
        metadata = lit_fiche(dossier)
        champs_manquants = {"titre", "resume", "date_divergence"} - metadata.keys()
        if champs_manquants:
            raise ValueError(
                f"{dossier / 'fiche.yaml'}: champ(s) requis manquant(s) : {', '.join(sorted(champs_manquants))}"
            )
        titre = metadata["titre"]
        numero = numero_pour_position(debut_plage, position)
        nouveau_nom = f"{numero} - {titre}"
        temporaire = dossier.with_name(f".__renumerotation_{position:03d}")
        metadata["numero"] = numero
        changements.append((dossier, temporaire, nouveau_nom, metadata))
    return changements


def renomme_classe(classe: Path, appliquer: bool) -> int:
    changements = changements_classe(classe)
    if not appliquer:
        for ancien, _, nouveau_nom, _ in changements:
            print(f"{ancien.name} -> {nouveau_nom}")
        return len(changements)

    # Deux étapes évitent les collisions entre les anciens et les nouveaux numéros.
    for ancien, temporaire, *_ in changements:
        ancien.rename(temporaire)
    for _, temporaire, nouveau_nom, metadata in changements:
        destination = classe / nouveau_nom
        temporaire.rename(destination)
        ecrit_fiche(destination, metadata)
    return len(changements)


def main() -> None:
    parser = argparse.ArgumentParser(description="Renumérote les fiches par classe.")
    parser.add_argument("--appliquer", action="store_true", help="écrit les renommages au lieu de les afficher")
    parser.add_argument("--source", type=Path, default=SOURCE_DIR, help="dossier scenarios_par_classe à renuméroter")
    args = parser.parse_args()
    source = args.source.resolve()
    verifie_dossiers_sans_fiche(source)
    classes = sorted(d for d in source.iterdir() if d.is_dir())
    total = 0
    for classe in classes:
        total += renomme_classe(classe, args.appliquer)
    action = "renumérotées" if args.appliquer else "à renuméroter"
    print(f"{total} fiche(s) YAML {action}.")


if __name__ == "__main__":
    main()
