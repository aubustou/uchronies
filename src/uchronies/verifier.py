#!/usr/bin/env python3
"""Vérifie le format et les relations des fiches d'uchronies."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

from .site import (
    SOURCE_DIR,
    charge_entites,
    charge_motifs,
    charge_parcours,
    charge_personnages,
    charge_vignettes,
    erreurs_entites_libres,
    erreurs_personnages_libres,
    lit_fiche,
    trouve_scenarios,
    verifie_dossiers_sans_fiche,
    verifie_fiche,
    verifie_parcours_references,
)

CHIFFRES_DE_CLASSE = {
    0: "0",
    1: "I",
    2: "II",
    3: "III",
    4: "IV",
    5: "V",
    6: "VI",
    7: "VII",
    8: "VIII",
    9: "IX",
    10: "X",
    11: "XI",
    12: "XII",
    13: "XIII",
    14: "XIV",
    15: "XV",
    16: "XVI",
}


def verifie_classement_dossiers(fiches: list[tuple[Path, dict[str, object]]]) -> None:
    """Vérifie la cohérence entre dossier, numéro et classement de chaque fiche."""
    erreurs: list[str] = []
    for fiche, metadata in fiches:
        dossier_classe = fiche.parent.parent
        correspondance = re.fullmatch(r"(\d+)\s*-\s*(?:[IVXLCDM]+\.\s*)?(.+)", dossier_classe.name)
        if correspondance is None:
            erreurs.append(f"{fiche}: nom de classe invalide : {dossier_classe.name!r}.")
            continue
        identifiant_classe = int(correspondance.group(1))
        classe_attendue = CHIFFRES_DE_CLASSE.get(identifiant_classe)
        if classe_attendue is None:
            erreurs.append(f"{fiche}: classe non prise en charge : {identifiant_classe:02d}.")
            continue
        classement = metadata["classement"]
        if classement["classe"] != classe_attendue:
            erreurs.append(f"{fiche}: classement.classe doit valoir {classe_attendue!r} pour {dossier_classe.name!r}.")
        numero = str(metadata["numero"])
        correspondance_numero = re.fullmatch(r"(\d+)-(\d+)", numero)
        if correspondance_numero is not None:
            if int(correspondance_numero.group(1)) != identifiant_classe:
                erreurs.append(f"{fiche}: numero {numero!r} ne correspond pas à la classe {identifiant_classe:02d}.")
        else:
            valeur_numero = int(numero) if numero.isdigit() else -1
            numero_de_debordement = re.fullmatch(rf"100{identifiant_classe}\d{{2,}}", numero) is not None
            if not numero.isdigit() or (valeur_numero // 100 != identifiant_classe and not numero_de_debordement):
                erreurs.append(f"{fiche}: numero {numero!r} ne correspond pas à la classe {identifiant_classe:02d}.")
        periode = classement.get("periode")
        libelle = correspondance.group(2)
        if periode is not None and periode != libelle:
            erreurs.append(f"{fiche}: classement.periode doit valoir {libelle!r}.")
    if erreurs:
        raise ValueError("\n".join(erreurs))


def verifie_vocabulaire_motifs(fiches: list[tuple[Path, dict[str, object]]], motifs: dict[str, object]) -> None:
    """Refuse les étiquettes structurantes inconnues."""
    erreurs = [
        f"{fiche}: editorial.motifs cible un motif non déclaré : {motif}."
        for fiche, metadata in fiches
        for motif in (metadata.get("editorial") or {}).get("motifs", [])
        if motif not in motifs
    ]
    if erreurs:
        raise ValueError("\n".join(erreurs))


def verifie_vocabulaire_personnages(
    fiches: list[tuple[Path, dict[str, object]]],
    personnages: dict[str, object],
) -> None:
    """Refuse les slugs inconnus et les figurants qui reviennent de scénario en scénario."""
    erreurs: list[str] = []
    citations: dict[str, list[str]] = {}
    for fiche, metadata in fiches:
        entites = metadata.get("entites") or {}
        for slug in entites.get("personnages", []):
            if slug not in personnages:
                erreurs.append(f"{fiche}: entites.personnages cible un personnage inconnu : {slug}.")
        for libelle in entites.get("personnages_libres", []):
            citations.setdefault(str(libelle), []).append(str(metadata["slug"]))
    erreurs += erreurs_personnages_libres(citations, personnages)
    if erreurs:
        raise ValueError("\n".join(erreurs))


def verifie_vocabulaire_entites(
    fiches: list[tuple[Path, dict[str, object]]],
    entites_documentees: dict[str, object],
) -> None:
    """Refuse les entités inconnues et les entités libres récurrentes."""
    erreurs: list[str] = []
    citations_organisations: dict[str, list[str]] = {}
    citations_lieux: dict[str, list[str]] = {}
    for fiche, metadata in fiches:
        entites = metadata.get("entites") or {}
        for slug in entites.get("organisations", []):
            if slug not in entites_documentees:
                erreurs.append(f"{fiche}: entites.organisations cible une entité inconnue : {slug}.")
        for libelle in entites.get("organisations_libres", []):
            citations_organisations.setdefault(str(libelle), []).append(str(metadata["slug"]))
        for slug in entites.get("lieux", []):
            if slug not in entites_documentees:
                erreurs.append(f"{fiche}: entites.lieux cible une entité inconnue : {slug}.")
        for libelle in entites.get("lieux_libres", []):
            citations_lieux.setdefault(str(libelle), []).append(str(metadata["slug"]))
    erreurs += erreurs_entites_libres(citations_organisations, entites_documentees, "organisations_libres")
    erreurs += erreurs_entites_libres(citations_lieux, entites_documentees, "lieux_libres")
    if erreurs:
        raise ValueError("\n".join(erreurs))


def verifie_numeros_uniques(fiches: list[tuple[Path, dict[str, object]]]) -> None:
    """Refuse deux fiches qui porteraient le même numéro dans le corpus."""
    par_numero: dict[str, Path] = {}
    erreurs: list[str] = []
    for fiche, metadata in fiches:
        numero = str(metadata["numero"])
        if numero in par_numero:
            erreurs.append(f"Numéro dupliqué {numero!r} : {par_numero[numero]} et {fiche}.")
            continue
        par_numero[numero] = fiche
    if erreurs:
        raise ValueError("\n".join(erreurs))


def verifie_relations(
    fiches: list[tuple[Path, dict[str, object]]],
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
    if erreurs:
        raise ValueError("\n".join(erreurs))


def verifie_style_fiche(fiche: Path) -> None:
    """Refuse une fiche sérialisée en JSON ou en mapping en ligne : le corpus est en YAML bloc."""
    premiere_ligne = fiche.read_text(encoding="utf-8").split("\n", 1)[0].rstrip("\r")
    if not premiere_ligne.startswith("schema_version:"):
        raise ValueError(f"{fiche}: la fiche doit être écrite en YAML bloc et commencer par `schema_version:`.")


def titres_markdown(markdown: str) -> list[tuple[int, int, str]]:
    """Extrait les titres Markdown hors des blocs de code."""
    titres: list[tuple[int, int, str]] = []
    dans_code = False
    for numero, ligne in enumerate(markdown.splitlines(), start=1):
        if ligne.startswith("```"):
            dans_code = not dans_code
            continue
        if dans_code:
            continue
        correspondance = re.fullmatch(r"(#{1,3}) (.+)", ligne)
        if correspondance:
            titres.append((numero, len(correspondance.group(1)), correspondance.group(2)))
    return titres


STYLES_CHAPITRE = (
    ("romain", re.compile(r"^[IVXLCDM]+\.\s")),
    ("arabe", re.compile(r"^\d+\.\s")),
    ("date", re.compile(r"^-?\d{3,4}(?:\s*[-–]\s*-?\d{2,4})?\s*[:—–]")),
)


def style_chapitre(texte: str) -> str | None:
    """Nomme la numérotation d'un titre : romaine (`IV. `), arabe (`3. `) ou datée (`1429-1435 : `)."""
    return next((nom for nom, motif in STYLES_CHAPITRE if motif.match(texte)), None)


def periode(texte: str) -> tuple[int, int] | None:
    """Lit la période d'un titre daté : `1429-1435 : …` → (1429, 1435), `1940 — …` → (1940, 1940)."""
    correspondance = re.match(r"^(-?\d{3,4})(?:\s*[-–]\s*(-?\d{2,4}))?", texte)
    if not correspondance or style_chapitre(texte) != "date":
        return None
    debut = int(correspondance.group(1))
    fin_ecrite = correspondance.group(2)
    if fin_ecrite is None:
        return debut, debut
    fin = int(fin_ecrite)
    if len(fin_ecrite.lstrip("-")) < len(correspondance.group(1).lstrip("-")) and debut >= 0:
        # `1914-18` : la fin abrégée reprend le siècle du début.
        fin = int(str(debut)[: -len(fin_ecrite)] + fin_ecrite)
    return debut, fin


def dans_periode(sous_periode: tuple[int, int] | None, parente: tuple[int, int] | None) -> bool:
    return (
        sous_periode is not None
        and parente is not None
        and parente[0] <= sous_periode[0] <= sous_periode[1] <= parente[1]
    )


def verifie_plan_scenarios(fiche: Path, metadata: dict[str, object]) -> None:
    """Refuse un récit dont le titre, le préambule ou les chapitres rompent le plan éditorial."""
    titre_attendu = str(metadata["titre"])
    erreurs: list[str] = []
    for scenario in trouve_scenarios(fiche.parent):
        chemin = fiche.parent / scenario.nom_fichier
        lignes = scenario.contenu.splitlines()
        premiere_ligne = next((ligne for ligne in lignes if ligne.strip()), "")
        if premiere_ligne != f"# {titre_attendu}":
            erreurs.append(f"{chemin}: doit commencer exactement par `# {titre_attendu}`.")

        titres = titres_markdown(scenario.contenu)
        if len(titres) < 2 or titres[1][1] != 2:
            erreurs.append(f"{chemin}: le titre initial doit être suivi d'un préambule en `##`.")
        chapitres = [
            texte
            for _, niveau, texte in titres[1:]
            if niveau == 1
            and not re.match(r"^(?:État|Conclusion|Ce que |Sources(?: indicatives)?$)", texte, re.IGNORECASE)
        ]
        if not chapitres:
            erreurs.append(f"{chemin}: le préambule doit être suivi de chapitres en `#`.")
        # Un `##` numéroté ou daté comme les chapitres du même récit est un
        # chapitre rétrogradé ; sous des chapitres romains, `## 1981 : …` reste
        # une sous-partie légitime (813, 814…), d'où la comparaison des styles.
        # Une date comprise dans la période du chapitre parent (`## 1940 — …`
        # sous `# 1939-1945 — …`, dans 303) reste une sous-partie.
        styles_chapitres = {style_chapitre(texte) for texte in chapitres} - {None}
        periode_parente: tuple[int, int] | None = None
        for numero, niveau, texte in titres:
            style = style_chapitre(texte)
            if niveau == 1:
                periode_parente = periode(texte)
            elif niveau == 2 and (style == "romain" or style in styles_chapitres):
                incluse = style == "date" and dans_periode(periode(texte), periode_parente)
                if not incluse:
                    erreurs.append(f"{chemin}:{numero}: le chapitre `{texte}` doit être un titre de niveau 1 (`#`).")
    if erreurs:
        raise ValueError("\n".join(erreurs))


def fiches_sans_lieux(fiches: list[tuple[Path, dict[str, object]]]) -> list[Path]:
    """Renvoie les fiches qui n'ont pas encore de `lieux_divergence`."""
    return [fiche for fiche, metadata in fiches if not metadata.get("lieux_divergence")]


def rapporte_lieux_manquants(fiches: list[tuple[Path, dict[str, object]]]) -> None:
    """Imprime, classe par classe, les fiches à géolocaliser."""
    manquantes = fiches_sans_lieux(fiches)
    par_classe = Counter(fiche.parent.parent.name for fiche in manquantes)
    for classe, nombre in sorted(par_classe.items()):
        print(f"{classe} : {nombre}")
        for fiche in manquantes:
            if fiche.parent.parent.name == classe:
                print(f"  {fiche.parent.name}")
    print(f"{len(manquantes)} fiche(s) sur {len(fiches)} sans lieux_divergence.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Vérifie le format des fiches d'uchronies.")
    parser.add_argument("--source", type=Path, default=SOURCE_DIR, help="dossier scenarios_par_classe à vérifier")
    parser.add_argument(
        "--lieux-manquants",
        action="store_true",
        help="liste, par classe, les fiches sans lieux_divergence au lieu de valider le corpus",
    )
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    source = args.source.resolve()
    verifie_dossiers_sans_fiche(source)
    fiches = sorted(source.glob("*/*/fiche.yaml"))
    if not fiches:
        raise FileNotFoundError(f"Aucune fiche.yaml dans : {source}")
    metadonnees = [(fiche, lit_fiche(fiche.parent)) for fiche in fiches]
    if args.lieux_manquants:
        rapporte_lieux_manquants(metadonnees)
        return
    erreurs: list[str] = []
    fiches_valides: list[tuple[Path, dict[str, object]]] = []
    slugs_invalides: set[str] = set()
    for fiche, metadata in metadonnees:
        try:
            verifie_style_fiche(fiche)
            verifie_fiche(metadata, fiche)
            verifie_plan_scenarios(fiche, metadata)
        except ValueError as erreur:
            erreurs.append(str(erreur))
            slug = metadata.get("slug")
            if isinstance(slug, str):
                slugs_invalides.add(slug)
        else:
            fiches_valides.append((fiche, metadata))
        try:
            charge_vignettes(fiche.parent)
        except ValueError as erreur:
            erreurs.append(str(erreur))
    motifs: dict[str, object] | None = None
    try:
        motifs = charge_motifs(source)
    except ValueError as erreur:
        erreurs.append(str(erreur))
    parcours = None
    try:
        parcours = charge_parcours(source)
    except ValueError as erreur:
        erreurs.append(str(erreur))
    personnages: dict[str, object] | None = None
    try:
        personnages = charge_personnages(source)
    except ValueError as erreur:
        erreurs.append(str(erreur))
    entites_documentees: dict[str, object] | None = None
    try:
        entites_documentees = charge_entites(source)
    except ValueError as erreur:
        erreurs.append(str(erreur))
    try:
        verifie_relations(fiches_valides, slugs_invalides)
    except ValueError as erreur:
        erreurs.append(str(erreur))
    try:
        verifie_numeros_uniques(fiches_valides)
    except ValueError as erreur:
        erreurs.append(str(erreur))
    try:
        verifie_classement_dossiers(fiches_valides)
    except ValueError as erreur:
        erreurs.append(str(erreur))
    if personnages is not None:
        try:
            verifie_vocabulaire_personnages(fiches_valides, personnages)
        except ValueError as erreur:
            erreurs.append(str(erreur))
    if entites_documentees is not None:
        try:
            verifie_vocabulaire_entites(fiches_valides, entites_documentees)
        except ValueError as erreur:
            erreurs.append(str(erreur))
    if motifs is not None:
        try:
            verifie_vocabulaire_motifs(fiches_valides, motifs)
        except ValueError as erreur:
            erreurs.append(str(erreur))
    if parcours is not None:
        try:
            verifie_parcours_references({str(metadata["slug"]) for _, metadata in fiches_valides}, parcours)
        except ValueError as erreur:
            erreurs.append(str(erreur))
    if erreurs:
        raise ValueError("Validation des fiches impossible :\n" + "\n".join(erreurs))
    print(f"Format valide : {len(fiches)} fiche(s) vérifiée(s).")


if __name__ == "__main__":
    main()
