"""Migre les fiches historiques vers le schéma éditorial v2."""

from __future__ import annotations

import argparse
import re
import unicodedata
from collections import Counter
from pathlib import Path

import yaml

from .site import SOURCE_DIR, lit_fiche, precision_date, trouve_scenarios

CHIFFRES_ROMAINS = {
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


def slugifie(texte: str) -> str:
    """Construit un identifiant stable lisible, distinct de l'URL historique."""
    normalise = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", normalise)).strip("-")


def migre_fiche(dossier: Path, slugs_dupliques: set[str]) -> dict[str, object]:
    """Ajoute le minimum v2 sans fabriquer de qualification éditoriale."""
    ancienne = lit_fiche(dossier)
    if ancienne.get("schema_version") == 2:
        nouvelle = dict(ancienne)
        publication = dict(nouvelle["publication"])
        if publication.get("statut") == "publie":
            publication["statut"] = "publie" if trouve_scenarios(dossier) else "a_developper"
        nouvelle["publication"] = publication
        classement = dict(nouvelle["classement"])
        if isinstance(classement.get("periode"), str):
            classement["periode"] = re.sub(r"^[IVXLCDM]+\.\s*", "", classement["periode"])
        nouvelle["classement"] = classement
        return nouvelle
    titre = str(ancienne["titre"])
    numero = str(ancienne["numero"])
    slug = slugifie(titre)
    if slug in slugs_dupliques:
        slug = f"{slug}-{numero}"
    classe_match = re.match(r"(\d+)\s*-\s*(.*)", dossier.parent.name)
    if not classe_match:
        raise ValueError(f"Classe invalide : {dossier.parent}")
    classe_numero = int(classe_match.group(1))
    source_idee = ancienne.get("source_idee", "moi")
    if isinstance(source_idee, str):
        source_idee = {"type": "originale", "auteur": source_idee}
    return {
        "schema_version": 2,
        "numero": numero,
        "slug": slug,
        "titre": titre,
        "resume": str(ancienne["resume"]),
        "date_divergence": str(ancienne["date_divergence"]),
        "precision_date": precision_date(str(ancienne["date_divergence"])),
        **({"lieux_divergence": ancienne["lieux_divergence"]} if "lieux_divergence" in ancienne else {}),
        "source_idee": source_idee,
        **({"premisse_complete": ancienne["premisse_complete"]} if "premisse_complete" in ancienne else {}),
        "publication": {
            "format": "scenario" if trouve_scenarios(dossier) else "premisse",
            "statut": "publie" if trouve_scenarios(dossier) else "a_developper",
            "niveau_editorial": "atelier",
            "mise_en_avant": False,
        },
        "classement": {
            "classe": CHIFFRES_ROMAINS[classe_numero],
            "periode": re.sub(r"^[IVXLCDM]+\.\s*", "", classe_match.group(2)),
        },
        "relations": {"variantes": [], "scenarios_apparentes": [], "collections": []},
    }


def ecrit_fiche(fiche: Path, metadata: dict[str, object]) -> None:
    """Écrit une fiche migrée avec des fins de ligne stables sur toute plateforme."""
    fiche.write_text(
        yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8", newline="\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Migre les fiches vers le schéma YAML v2.")
    parser.add_argument("--source", type=Path, default=SOURCE_DIR, help="dossier scenarios_par_classe à migrer")
    parser.add_argument("--appliquer", action="store_true", help="écrit les fiches migrées")
    args = parser.parse_args()
    fiches = sorted(args.source.resolve().glob("*/*/fiche.yaml"))
    occurrences = Counter(slugifie(str(lit_fiche(fiche.parent)["titre"])) for fiche in fiches)
    slugs_dupliques = {slug for slug, nombre in occurrences.items() if nombre > 1}
    for fiche in fiches:
        nouvelle = migre_fiche(fiche.parent, slugs_dupliques)
        if args.appliquer:
            ecrit_fiche(fiche, nouvelle)
        else:
            print(f"{fiche}: schéma v2 prêt")
    action = "migrée(s)" if args.appliquer else "à migrer"
    print(f"{len(fiches)} fiche(s) {action}.")


if __name__ == "__main__":
    main()
