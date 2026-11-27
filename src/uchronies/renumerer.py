#!/usr/bin/env python3
"""Attribue à chaque fiche le numéro « classe-rang » de sa classe."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from .site import MOTIF_NUMERO_FICHE, SOURCE_DIR, lit_fiche, verifie_dossiers_sans_fiche

MOTIF_NUMERO = MOTIF_NUMERO_FICHE


def numero_valide(numero: object, classe_id: int) -> bool:
    """Vrai si le numéro est déjà « classe-rang », sans zéro de tête, et dans sa classe."""
    correspondance = MOTIF_NUMERO.fullmatch(str(numero))
    return correspondance is not None and int(correspondance.group(1)) == classe_id


def valeur_ancienne(numero: object) -> int:
    """Valeur d'un numéro hors format, pour ordonner les fiches encore à numéroter."""
    try:
        return int(str(numero))
    except ValueError:
        return 999999


def cle_numero(numero: object) -> tuple[int, int, int]:
    """Ordre de lecture : les numéros « classe-rang » d'abord, les anciens à la fin."""
    correspondance = MOTIF_NUMERO.fullmatch(str(numero))
    if correspondance is not None:
        return 0, int(correspondance.group(1)), int(correspondance.group(2))
    return 1, 0, valeur_ancienne(numero)


def changements_classe(classe: Path) -> list[tuple[Path, str, dict[str, object], bool]]:
    """Les fiches à renommer : numéro attribué aux nouvelles, dossier réaligné au numéro.

    Une fiche déjà numérotée « classe-rang » garde son numéro : seules les fiches
    venues d'une branche à l'ancienne forme reçoivent le rang max + 1 de la classe.
    """
    classe_match = re.match(r"(\d+)", classe.name)
    if not classe_match:
        raise ValueError(f"La classe doit commencer par un numéro : {classe}")
    classe_id = int(classe_match.group(1))
    dossiers = sorted(
        (d for d in classe.iterdir() if d.is_dir() and (d / "fiche.yaml").is_file()),
        key=lambda d: (cle_numero(lit_fiche(d).get("numero", "")), d.name),
    )
    metadonnees: dict[Path, dict[str, object]] = {}
    gardes: list[Path] = []
    a_numeroter: list[Path] = []
    for dossier in dossiers:
        metadata = lit_fiche(dossier)
        champs_manquants = {"titre", "resume", "date_divergence"} - metadata.keys()
        if champs_manquants:
            raise ValueError(
                f"{dossier / 'fiche.yaml'}: champ(s) requis manquant(s) : {', '.join(sorted(champs_manquants))}"
            )
        metadonnees[dossier] = metadata
        (gardes if numero_valide(metadata.get("numero"), classe_id) else a_numeroter).append(dossier)

    rangs = [int(str(metadonnees[dossier]["numero"]).split("-", 1)[1]) for dossier in gardes]
    prochain = max(rangs, default=-1) + 1
    a_numeroter.sort(key=lambda d: (valeur_ancienne(metadonnees[d].get("numero")), d.name))

    changements: list[tuple[Path, str, dict[str, object], bool]] = []
    for dossier in a_numeroter:
        metadata = metadonnees[dossier]
        metadata["numero"] = f"{classe_id}-{prochain}"
        prochain += 1
        changements.append((dossier, nom_pour(dossier, str(metadata["numero"]), metadata), metadata, True))
    for dossier in gardes:
        numero = str(metadonnees[dossier]["numero"])
        if dossier.name.split(" - ", 1)[0] != numero:
            changements.append((dossier, nom_pour(dossier, numero, metadonnees[dossier]), metadonnees[dossier], False))
    return changements


def nom_pour(dossier: Path, numero: str, metadata: dict[str, object]) -> str:
    """Nom du dossier : nouveau numéro, segment de titre existant conservé."""
    titre_dossier = dossier.name.split(" - ", 1)[1] if " - " in dossier.name else str(metadata["titre"])
    # Le segment de titre existant est déjà débarrassé des caractères que Windows refuse.
    return f"{numero} - {titre_dossier}"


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
        for dossier, nouveau_nom, _, _ in changements:
            print(f"{dossier.name} -> {nouveau_nom}")
        return len(changements)

    # Deux étapes évitent les collisions entre les anciens et les nouveaux numéros.
    provisoires = []
    for rang, (dossier, nouveau_nom, metadata, reecrit) in enumerate(changements, start=1):
        provisoire = dossier.with_name(f".__renumerotation_{rang:04d}")
        dossier.rename(provisoire)
        provisoires.append((provisoire, nouveau_nom, metadata, reecrit))
    for provisoire, nouveau_nom, metadata, reecrit in provisoires:
        destination = classe / nouveau_nom
        provisoire.rename(destination)
        if reecrit:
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
