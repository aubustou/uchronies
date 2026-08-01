#!/usr/bin/env python3
"""Attribue à chaque classe sa centaine de numéros unique."""

from __future__ import annotations

import json
import re
from pathlib import Path

from generer_site import SOURCE_DIR, lit_fiche


def ecrit_fiche(
    dossier: Path,
    numero: str,
    titre: str,
    resume: str,
    date_divergence: str,
    premisse_complete: str | None,
) -> None:
    contenu = "\n".join(
        (
            f"numero: {json.dumps(numero, ensure_ascii=False)}",
            f"titre: {json.dumps(titre, ensure_ascii=False)}",
            f"resume: {json.dumps(resume, ensure_ascii=False)}",
            f"date_divergence: {json.dumps(date_divergence, ensure_ascii=False)}",
            *([f"premisse_complete: {json.dumps(premisse_complete, ensure_ascii=False)}"] if premisse_complete is not None else []),
            "",
        )
    )
    (dossier / "fiche.yaml").write_text(contenu, encoding="utf-8")


def renomme_classe(classe: Path) -> None:
    classe_match = re.match(r"(\d+)", classe.name)
    if not classe_match:
        raise ValueError(f"La classe doit commencer par un numéro : {classe}")
    debut_plage = int(classe_match.group(1)) * 100
    dossiers = sorted(
        (d for d in classe.iterdir() if d.is_dir() and (d / "fiche.yaml").is_file()),
        key=lambda d: (int(lit_fiche(d).get("numero", "999999")), d.name),
    )
    changements = []
    for position, dossier in enumerate(dossiers, start=1):
        metadata = lit_fiche(dossier)
        champs_manquants = {"titre", "resume", "date_divergence"} - metadata.keys()
        if champs_manquants:
            raise ValueError(f"{dossier / 'fiche.yaml'}: champ(s) requis manquant(s) : {', '.join(sorted(champs_manquants))}")
        titre = metadata["titre"]
        resume = metadata["resume"]
        numero = str(debut_plage + position - 1)
        nouveau_nom = f"{numero} - {titre}"
        temporaire = dossier.with_name(f".__renumerotation_{position:03d}")
        changements.append(
            (dossier, temporaire, nouveau_nom, numero, titre, resume, metadata["date_divergence"], metadata.get("premisse_complete"))
        )

    # Deux étapes évitent les collisions entre les anciens et les nouveaux numéros.
    for ancien, temporaire, *_ in changements:
        ancien.rename(temporaire)
    for _, temporaire, nouveau_nom, numero, titre, resume, date_divergence, premisse_complete in changements:
        destination = classe / nouveau_nom
        temporaire.rename(destination)
        ecrit_fiche(destination, numero, titre, resume, date_divergence, premisse_complete)


def main() -> None:
    classes = sorted(d for d in SOURCE_DIR.iterdir() if d.is_dir())
    for classe in classes:
        renomme_classe(classe)
    print(f"{sum(1 for _ in SOURCE_DIR.glob('*/*/fiche.yaml'))} fiches YAML renumérotées.")


if __name__ == "__main__":
    main()
