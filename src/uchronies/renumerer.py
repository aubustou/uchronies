#!/usr/bin/env python3
"""Attribue à chaque fiche le numéro « classe-rang » de sa classe."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from .site import SOURCE_DIR, lit_fiche, verifie_dossiers_sans_fiche


def numero_pour_position(classe_id: int, position: int) -> str:
    """Renvoie le numéro « classe-rang » d'une fiche, le rang partant de zéro."""
    return f"{classe_id}-{position - 1}"


def cle_numero(numero: object) -> tuple[int, int]:
    """Donne la classe et le rang d'un numéro, quelle que soit sa forme."""
    correspondance = re.fullmatch(r"(\d+)-(\d+)", str(numero))
    if correspondance is not None:
        return int(correspondance.group(1)), int(correspondance.group(2))
    try:
        valeur = int(str(numero))
    except ValueError:
        return (999999, 999999)
    return valeur // 100, valeur % 100


def changements_classe(classe: Path) -> list[tuple[Path, Path, str, dict[str, object]]]:
    classe_match = re.match(r"(\d+)", classe.name)
    if not classe_match:
        raise ValueError(f"La classe doit commencer par un numéro : {classe}")
    classe_id = int(classe_match.group(1))
    dossiers = sorted(
        (d for d in classe.iterdir() if d.is_dir() and (d / "fiche.yaml").is_file()),
        key=lambda d: (cle_numero(lit_fiche(d).get("numero", "999999")), d.name),
    )
    changements: list[tuple[Path, Path, str, dict[str, object]]] = []
    for position, dossier in enumerate(dossiers, start=1):
        metadata = lit_fiche(dossier)
        champs_manquants = {"titre", "resume", "date_divergence"} - metadata.keys()
        if champs_manquants:
            raise ValueError(
                f"{dossier / 'fiche.yaml'}: champ(s) requis manquant(s) : {', '.join(sorted(champs_manquants))}"
            )
        titre_dossier = dossier.name.split(" - ", 1)[1] if " - " in dossier.name else str(metadata["titre"])
        numero = numero_pour_position(classe_id, position)
        # Le segment de titre existant est conservé : il est déjà débarrassé des
        # caractères que Windows refuse dans un nom de dossier.
        nouveau_nom = f"{numero} - {titre_dossier}"
        temporaire = dossier.with_name(f".__renumerotation_{position:03d}")
        metadata["numero"] = numero
        changements.append((dossier, temporaire, nouveau_nom, metadata))
    return changements


def reecrit_numero(dossier: Path, numero: str) -> None:
    """Remplace la seule ligne `numero:` : la fiche garde sa mise en forme."""
    chemin = dossier / "fiche.yaml"
    contenu, nombre = re.subn(
        rb"(?m)^numero:[^\r\n]*",
        f'numero: "{numero}"'.encode(),
        chemin.read_bytes(),
        count=1,
    )
    if nombre != 1:
        raise ValueError(f"{chemin}: ligne `numero:` introuvable.")
    chemin.write_bytes(contenu)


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
        reecrit_numero(destination, str(metadata["numero"]))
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
