#!/usr/bin/env python3
"""Vérifie le format et les relations des fiches d'uchronies."""

from __future__ import annotations

import argparse
from pathlib import Path

from .site import (
    SOURCE_DIR,
    charge_collections,
    charge_motifs,
    dossier_couvertures_parcours,
    lit_fiche,
    trouve_scenarios,
    verifie_couvertures_parcours,
    verifie_dossiers_sans_fiche,
    verifie_fiche,
    verifie_motifs_collections,
)


def verifie_vocabulaire_motifs(fiches: list[tuple[Path, dict[str, object]]], motifs: dict[str, object]) -> None:
    """Refuse une étiquette de motif absente de motifs.yaml."""
    erreurs = [
        f"{fiche}: editorial.motifs cible un motif non déclaré : {motif}."
        for fiche, metadata in fiches
        for motif in (metadata.get("editorial") or {}).get("motifs", [])
        if motif not in motifs
    ]
    if erreurs:
        raise ValueError("\n".join(erreurs))


def verifie_numeros_uniques(fiches: list[tuple[Path, dict[str, object]]]) -> None:
    """Refuse deux fiches d'une même classe qui porteraient le même numéro."""
    par_numero: dict[tuple[Path, str], Path] = {}
    erreurs: list[str] = []
    for fiche, metadata in fiches:
        numero = str(metadata["numero"])
        classe = fiche.parent.parent
        cle = (classe, numero)
        if cle in par_numero:
            erreurs.append(f"Numéro dupliqué {numero!r} dans {classe} : {par_numero[cle]} et {fiche}.")
            continue
        par_numero[cle] = fiche
    if erreurs:
        raise ValueError("\n".join(erreurs))


def verifie_relations(
    fiches: list[tuple[Path, dict[str, object]]],
    collections: dict[str, dict[str, object]],
    slugs_invalides: set[str] | None = None,
) -> None:
    """Refuse les slugs dupliqués et les liens éditoriaux qui ne ciblent rien."""
    par_slug: dict[str, tuple[Path, dict[str, object]]] = {}
    erreurs: list[str] = []
    slugs_invalides = slugs_invalides or set()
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
                    if cible not in slugs_invalides:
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
                if not isinstance(membre, dict) or membre.get("scenario") not in slugs_invalides:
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
    slugs_invalides: set[str] = set()
    for fiche, metadata in metadonnees:
        try:
            verifie_fiche(metadata, fiche)
        except ValueError as erreur:
            erreurs.append(str(erreur))
            slug = metadata.get("slug")
            if isinstance(slug, str):
                slugs_invalides.add(slug)
        else:
            fiches_valides.append((fiche, metadata))
    collections = (args.collections or source.parent / "collections").resolve()
    collections_chargees: dict[str, dict[str, object]] | None
    try:
        collections_chargees = charge_collections(collections)
    except (FileNotFoundError, ValueError) as erreur:
        erreurs.append(str(erreur))
        collections_chargees = None
    motifs: dict[str, object] | None = None
    try:
        motifs = charge_motifs(source)
    except ValueError as erreur:
        erreurs.append(str(erreur))
    if collections_chargees is not None:
        try:
            verifie_relations(fiches_valides, collections_chargees, slugs_invalides)
        except ValueError as erreur:
            erreurs.append(str(erreur))
        if motifs is not None:
            try:
                verifie_motifs_collections(list(collections_chargees.values()), motifs)
            except ValueError as erreur:
                erreurs.append(str(erreur))
    try:
        verifie_numeros_uniques(fiches_valides)
    except ValueError as erreur:
        erreurs.append(str(erreur))
    if motifs is not None:
        try:
            verifie_vocabulaire_motifs(fiches_valides, motifs)
            verifie_couvertures_parcours(
                motifs,
                list(collections_chargees.values()) if collections_chargees is not None else [],
                dossier_couvertures_parcours(source),
            )
        except ValueError as erreur:
            erreurs.append(str(erreur))
    if erreurs:
        raise ValueError("Validation des fiches impossible :\n" + "\n".join(erreurs))
    print(f"Format valide : {len(fiches)} fiche(s) vérifiée(s).")


if __name__ == "__main__":
    main()
