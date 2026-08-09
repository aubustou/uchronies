#!/usr/bin/env python3
"""Vérifie le format et les relations des fiches d'uchronies."""

from __future__ import annotations

import argparse
from pathlib import Path

import jsonschema
import yaml

from .site import (
    SOURCE_DIR,
    charge_schema,
    lit_fiche,
    message_erreur_schema,
    trouve_scenarios,
    verifie_dossiers_sans_fiche,
    verifie_fiche,
)


def charge_collections(dossier: Path) -> dict[str, dict[str, object]]:
    """Charge et vérifie les collections éditoriales du corpus."""
    if not dossier.is_dir():
        raise FileNotFoundError(f"Dossier de collections introuvable : {dossier}")
    resultat: dict[str, dict[str, object]] = {}
    erreurs: list[str] = []
    validateur = jsonschema.Draft202012Validator(charge_schema(dossier, "collection.schema.json"))
    for chemin in sorted(dossier.glob("*.yaml")):
        contenu = yaml.safe_load(chemin.read_text(encoding="utf-8"))
        erreurs_schema = list(validateur.iter_errors(contenu))
        if erreurs_schema:
            erreurs.extend(f"{chemin}: {message_erreur_schema(erreur)}" for erreur in erreurs_schema)
            continue
        if not isinstance(contenu, dict):
            erreurs.append(f"{chemin}: racine: mapping YAML requis.")
            continue
        identifiant = contenu["id"]
        if identifiant in resultat:
            erreurs.append(f"Collection dupliquée : {identifiant}.")
            continue
        positions = [membre["position"] for membre in contenu["membres"]]
        scenarios = [membre["scenario"] for membre in contenu["membres"]]
        if len(positions) != len(set(positions)) or len(scenarios) != len(set(scenarios)):
            erreurs.append(f"{chemin}: positions et scénarios membres doivent être uniques.")
        resultat[identifiant] = contenu
    if erreurs:
        raise ValueError("\n".join(erreurs))
    return resultat


def verifie_relations(fiches: list[tuple[Path, dict[str, object]]], collections: dict[str, dict[str, object]]) -> None:
    """Refuse les slugs dupliqués et les liens éditoriaux qui ne ciblent rien."""
    par_slug: dict[str, tuple[Path, dict[str, object]]] = {}
    erreurs: list[str] = []
    for fiche, metadata in fiches:
        slug = str(metadata["slug"])
        if slug in par_slug:
            erreurs.append(f"Slug dupliqué {slug!r} : {par_slug[slug][0]} et {fiche}.")
            continue
        par_slug[slug] = (fiche, metadata)
        publication = metadata["publication"]
        if trouve_scenarios(fiche.parent) and publication["statut"] == "a_developper":
            erreurs.append(f"{fiche}: un scénario développé ne peut pas être marqué a_developper.")
    for fiche, metadata in fiches:
        relations = metadata["relations"]
        for champ in ("variantes", "scenarios_apparentes"):
            for cible in relations[champ]:
                if cible not in par_slug:
                    erreurs.append(f"{fiche}: relations.{champ} cible un slug inconnu : {cible}.")
                    continue
                if cible == metadata["slug"]:
                    erreurs.append(f"{fiche}: relations.{champ} ne peut pas s'auto-référencer.")
                if champ == "scenarios_apparentes" and metadata["slug"] not in par_slug[cible][1]["relations"][champ]:
                    erreurs.append(f"{fiche}: relations.scenarios_apparentes doit être réciproque.")
        for collection in relations["collections"]:
            if collection not in collections:
                erreurs.append(f"{fiche}: collection inconnue : {collection}.")
    for collection_id, collection in collections.items():
        for membre in collection["membres"]:
            if not isinstance(membre, dict) or membre.get("scenario") not in par_slug:
                erreurs.append(f"Collection {collection_id}: membre de collection invalide.")
                continue
            relations = par_slug[membre["scenario"]][1]["relations"]
            if collection_id not in relations["collections"]:
                erreurs.append(f"Collection {collection_id}: rattachement manquant dans la fiche {membre['scenario']}.")
    if erreurs:
        raise ValueError("\n".join(erreurs))


def main() -> None:
    parser = argparse.ArgumentParser(description="Vérifie le format des fiches d'uchronies.")
    parser.add_argument("--source", type=Path, default=SOURCE_DIR, help="dossier scenarios_par_classe à vérifier")
    parser.add_argument("--collections", type=Path, help="dossier des collections (défaut : ../collections)")
    args = parser.parse_args()
    source = args.source.resolve()
    verifie_dossiers_sans_fiche(source)
    fiches = sorted(source.glob("*/*/fiche.yaml"))
    if not fiches:
        raise FileNotFoundError(f"Aucune fiche.yaml dans : {source}")
    metadonnees = [(fiche, lit_fiche(fiche.parent)) for fiche in fiches]
    erreurs: list[str] = []
    fiches_valides: list[tuple[Path, dict[str, object]]] = []
    for fiche, metadata in metadonnees:
        try:
            verifie_fiche(metadata, fiche)
        except ValueError as erreur:
            erreurs.append(str(erreur))
        else:
            fiches_valides.append((fiche, metadata))
    collections = (args.collections or source.parent / "collections").resolve()
    collections_chargees: dict[str, dict[str, object]] | None
    try:
        collections_chargees = charge_collections(collections)
    except (FileNotFoundError, ValueError) as erreur:
        erreurs.append(str(erreur))
        collections_chargees = None
    if collections_chargees is not None:
        try:
            verifie_relations(fiches_valides, collections_chargees)
        except ValueError as erreur:
            erreurs.append(str(erreur))
    if erreurs:
        raise ValueError("Validation des fiches impossible :\n" + "\n".join(erreurs))
    print(f"Format valide : {len(fiches)} fiche(s) vérifiée(s).")


if __name__ == "__main__":
    main()
