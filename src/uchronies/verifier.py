#!/usr/bin/env python3
"""Vérifie le format de toutes les fiches d'uchronies.

Les règles sont celles de schemas/fiche.schema.json et ne nécessitent aucune
dépendance externe afin de pouvoir être exécutées dans la CI.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from .site import SOURCE_DIR, lit_fiche, trouve_scenarios, verifie_dossiers_sans_fiche, verifie_fiche


def charge_collections(racine: Path) -> dict[str, dict[str, object]]:
    """Charge et vérifie les collections éditoriales du corpus."""
    resultat: dict[str, dict[str, object]] = {}
    for chemin in sorted((racine / "collections").glob("*.yaml")):
        contenu = yaml.safe_load(chemin.read_text(encoding="utf-8"))
        if not isinstance(contenu, dict) or not isinstance(contenu.get("id"), str):
            raise ValueError(f"{chemin}: id de collection requis.")
        identifiant = contenu["id"]
        if identifiant in resultat:
            raise ValueError(f"Collection dupliquée : {identifiant}.")
        membres = contenu.get("membres")
        if not isinstance(membres, list) or len(membres) < 2:
            raise ValueError(f"{chemin}: une collection doit contenir au moins deux membres.")
        resultat[identifiant] = contenu
    return resultat


def verifie_relations(source: Path, fiches: list[Path]) -> None:
    """Refuse les slugs dupliqués et les liens éditoriaux qui ne ciblent rien."""
    par_slug: dict[str, Path] = {}
    metadonnees: list[tuple[Path, dict[str, object]]] = []
    for fiche in fiches:
        metadata = lit_fiche(fiche.parent)
        slug = str(metadata["slug"])
        if slug in par_slug:
            raise ValueError(f"Slug dupliqué {slug!r} : {par_slug[slug]} et {fiche}.")
        par_slug[slug] = fiche
        metadonnees.append((fiche, metadata))
        publication = metadata["publication"]
        if trouve_scenarios(fiche.parent) and publication["statut"] == "a_developper":
            raise ValueError(f"{fiche}: un scénario développé ne peut pas être marqué a_developper.")
    collections = charge_collections(source.parent)
    for fiche, metadata in metadonnees:
        relations = metadata["relations"]
        for champ in ("variantes", "scenarios_apparentes"):
            for cible in relations[champ]:
                if cible not in par_slug:
                    raise ValueError(f"{fiche}: relations.{champ} cible un slug inconnu : {cible}.")
        for collection in relations["collections"]:
            if collection not in collections:
                raise ValueError(f"{fiche}: collection inconnue : {collection}.")
    for collection_id, collection in collections.items():
        for membre in collection["membres"]:
            if not isinstance(membre, dict) or membre.get("scenario") not in par_slug:
                raise ValueError(f"Collection {collection_id}: membre de collection invalide.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Vérifie le format des fiches d'uchronies.")
    parser.add_argument("--source", type=Path, default=SOURCE_DIR, help="dossier scenarios_par_classe à vérifier")
    args = parser.parse_args()
    source = args.source.resolve()
    verifie_dossiers_sans_fiche(source)
    fiches = sorted(source.glob("*/*/fiche.yaml"))
    if not fiches:
        raise FileNotFoundError(f"Aucune fiche.yaml dans : {source}")
    for fiche in fiches:
        verifie_fiche(lit_fiche(fiche.parent), fiche)
    verifie_relations(source, fiches)
    print(f"Format valide : {len(fiches)} fiche(s) vérifiée(s).")


if __name__ == "__main__":
    main()
