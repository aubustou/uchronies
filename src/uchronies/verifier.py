#!/usr/bin/env python3
"""Vérifie le format et les relations des fiches d'uchronies."""

from __future__ import annotations

import argparse
import json
from functools import cache
from pathlib import Path

import jsonschema
import yaml

from .site import SOURCE_DIR, lit_fiche, trouve_scenarios, verifie_dossiers_sans_fiche, verifie_fiche


@cache
def charge_schema_collection(chemin: Path) -> dict[str, object]:
    return json.loads(chemin.read_text(encoding="utf-8"))


def charge_collections(dossier: Path, schema: Path) -> dict[str, dict[str, object]]:
    """Charge et vérifie les collections éditoriales du corpus."""
    if not dossier.is_dir():
        raise FileNotFoundError(f"Dossier de collections introuvable : {dossier}")
    resultat: dict[str, dict[str, object]] = {}
    validateur = jsonschema.Draft202012Validator(charge_schema_collection(schema))
    for chemin in sorted(dossier.glob("*.yaml")):
        contenu = yaml.safe_load(chemin.read_text(encoding="utf-8"))
        try:
            validateur.validate(contenu)
        except jsonschema.ValidationError as erreur:
            emplacement = ".".join(str(partie) for partie in erreur.absolute_path)
            raise ValueError(f"{chemin}: {emplacement}: {erreur.message}") from erreur
        assert isinstance(contenu, dict)
        identifiant = contenu["id"]
        if identifiant in resultat:
            raise ValueError(f"Collection dupliquée : {identifiant}.")
        positions = [membre["position"] for membre in contenu["membres"]]
        scenarios = [membre["scenario"] for membre in contenu["membres"]]
        if len(positions) != len(set(positions)) or len(scenarios) != len(set(scenarios)):
            raise ValueError(f"{chemin}: positions et scénarios membres doivent être uniques.")
        resultat[identifiant] = contenu
    return resultat


def verifie_relations(fiches: list[tuple[Path, dict[str, object]]], collections: dict[str, dict[str, object]]) -> None:
    """Refuse les slugs dupliqués et les liens éditoriaux qui ne ciblent rien."""
    par_slug: dict[str, tuple[Path, dict[str, object]]] = {}
    for fiche, metadata in fiches:
        slug = str(metadata["slug"])
        if slug in par_slug:
            raise ValueError(f"Slug dupliqué {slug!r} : {par_slug[slug][0]} et {fiche}.")
        par_slug[slug] = (fiche, metadata)
        publication = metadata["publication"]
        if trouve_scenarios(fiche.parent) and publication["statut"] == "a_developper":
            raise ValueError(f"{fiche}: un scénario développé ne peut pas être marqué a_developper.")
    for fiche, metadata in fiches:
        relations = metadata["relations"]
        for champ in ("variantes", "scenarios_apparentes"):
            for cible in relations[champ]:
                if cible not in par_slug:
                    raise ValueError(f"{fiche}: relations.{champ} cible un slug inconnu : {cible}.")
                if cible == metadata["slug"]:
                    raise ValueError(f"{fiche}: relations.{champ} ne peut pas s'auto-référencer.")
                if champ == "scenarios_apparentes" and metadata["slug"] not in par_slug[cible][1]["relations"][champ]:
                    raise ValueError(f"{fiche}: relations.scenarios_apparentes doit être réciproque.")
        for collection in relations["collections"]:
            if collection not in collections:
                raise ValueError(f"{fiche}: collection inconnue : {collection}.")
    for collection_id, collection in collections.items():
        for membre in collection["membres"]:
            if not isinstance(membre, dict) or membre.get("scenario") not in par_slug:
                raise ValueError(f"Collection {collection_id}: membre de collection invalide.")
            relations = par_slug[membre["scenario"]][1]["relations"]
            if collection_id not in relations["collections"]:
                raise ValueError(
                    f"Collection {collection_id}: rattachement manquant dans la fiche {membre['scenario']}."
                )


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
    for fiche, metadata in metadonnees:
        verifie_fiche(metadata, fiche)
    collections = (args.collections or source.parent / "collections").resolve()
    schema_collection = source.parent / "schemas" / "collection.schema.json"
    collections_chargees = charge_collections(collections, schema_collection)
    verifie_relations(metadonnees, collections_chargees)
    print(f"Format valide : {len(fiches)} fiche(s) vérifiée(s).")


if __name__ == "__main__":
    main()
