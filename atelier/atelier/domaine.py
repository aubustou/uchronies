"""Règles d'un domaine d'extraction : catégories, types d'entités et consigne.

Le moteur ne connaît aucune catégorie en dur : tout vient du fichier TOML du
domaine. C'est la séparation entre moteur générique et règles d'un corpus.
"""

from __future__ import annotations

import hashlib
import tomllib
from dataclasses import dataclass
from pathlib import Path

DOSSIER_DOMAINES = Path(__file__).resolve().parent / "domaines"


@dataclass(frozen=True)
class Domaine:
    nom: str
    version: str
    categories: dict[str, str]
    types_entite: dict[str, str]
    consigne: str
    empreinte: str
    # Types d'entité dont un nom court se rattache au seul nom plus long qu'il
    # termine : « Varron » à « Marcus Terentius Varron ». À réserver aux
    # personnes, « Lubersac » n'étant pas la « gare de Lubersac ».
    par_nom_de_famille: tuple[str, ...] = ()

    @property
    def description_categories(self) -> str:
        return "\n".join(f"- {cle} : {texte}" for cle, texte in self.categories.items())

    @property
    def description_types(self) -> str:
        return "\n".join(f"- {cle} : {texte}" for cle, texte in self.types_entite.items())


def charge_domaine(nom_ou_chemin: str) -> Domaine:
    """Charge un domaine par son nom (fichier fourni) ou par un chemin TOML."""
    chemin = Path(nom_ou_chemin)
    if not chemin.suffix:
        chemin = DOSSIER_DOMAINES / f"{nom_ou_chemin}.toml"
    brut = chemin.read_bytes()
    donnees = tomllib.loads(brut.decode("utf-8"))
    for cle in ("nom", "version", "categories_evenement", "types_entite", "consigne"):
        if cle not in donnees:
            raise ValueError(f"Domaine {chemin} : clé obligatoire absente : {cle}.")
    inconnus = set(donnees.get("regroupement", {}).get("par_nom_de_famille", ())) - set(donnees["types_entite"])
    if inconnus:
        raise ValueError(f"Domaine {chemin} : regroupement sur des types inconnus : {', '.join(sorted(inconnus))}.")
    return Domaine(
        nom=donnees["nom"],
        version=donnees["version"],
        categories=dict(donnees["categories_evenement"]),
        types_entite=dict(donnees["types_entite"]),
        consigne=donnees["consigne"]["texte"].strip(),
        # L'empreinte couvre le fichier entier, commentaires compris : elle change
        # quand on note une mesure en tête du domaine, sans que les règles bougent.
        # Pour retrouver quelle consigne a produit un résultat, c'est son
        # `empreinte_consigne` qui sert.
        empreinte=hashlib.sha256(brut).hexdigest()[:16],
        par_nom_de_famille=tuple(donnees.get("regroupement", {}).get("par_nom_de_famille", ())),
    )
