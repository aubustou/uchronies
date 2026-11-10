"""Contrats JSON de l'atelier.

Deux schémas :

- `extraction` : ce que le modèle doit rendre pour UN segment. Il sert à la
  fois de `response_format` (sortie structurée côté serveur, si elle est prise
  en charge) et de validation stricte côté atelier, qui ne fait jamais
  confiance au serveur.
- `resultat` : le fichier produit pour un document, après vérification
  déterministe, avec la provenance de chaque information.

Les énumérations viennent du domaine : aucun vocabulaire n'est codé en dur.
"""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

from atelier.domaine import Domaine

PRECISIONS = ["annee", "mois", "jour", "inconnue"]
MOTIF_DATE_ISO = r"^-?\d{4}(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?)?$"
DOSSIER_SCHEMAS = Path(__file__).resolve().parent / "schemas"


def _date() -> dict:
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["texte", "iso", "precision"],
        "properties": {
            "texte": {"type": ["string", "null"]},
            "iso": {"type": ["string", "null"], "pattern": MOTIF_DATE_ISO},
            "precision": {"enum": PRECISIONS},
        },
    }


def schema_extraction(domaine: Domaine) -> dict:
    entite = {
        "type": "object",
        "additionalProperties": False,
        "required": ["type", "nom", "citation"],
        "properties": {
            "type": {"enum": list(domaine.types_entite)},
            "nom": {"type": "string", "minLength": 1},
            "citation": {"type": "string", "minLength": 3},
        },
    }
    evenement = {
        "type": "object",
        "additionalProperties": False,
        "required": ["categorie", "description", "date", "citation", "entites", "incertitude"],
        "properties": {
            "categorie": {"enum": list(domaine.categories)},
            "description": {"type": "string", "minLength": 3},
            "date": _date(),
            "citation": {"type": "string", "minLength": 3},
            "entites": {"type": "array", "items": {"type": "string"}},
            "incertitude": {"type": ["string", "null"]},
        },
    }
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": f"Extraction d'un segment — domaine {domaine.nom} {domaine.version}",
        "type": "object",
        "additionalProperties": False,
        "required": ["evenements", "entites", "manques"],
        "properties": {
            "evenements": {"type": "array", "items": evenement},
            "entites": {"type": "array", "items": entite},
            "manques": {"type": "array", "items": {"type": "string"}},
        },
    }


def schema_resultat(domaine: Domaine) -> dict:
    provenance = {
        "type": "object",
        "additionalProperties": False,
        "required": ["segment", "debut", "fin", "correspondance"],
        "properties": {
            "segment": {"type": "integer", "minimum": 0},
            "debut": {"type": "integer", "minimum": 0},
            "fin": {"type": "integer", "minimum": 0},
            "correspondance": {"enum": ["exacte", "normalisee"]},
            # Pages de l'image, pour un document transcrit par `atelier transcrire`.
            "pages": {"type": "array", "minItems": 1, "items": {"type": "integer", "minimum": 1}},
        },
    }
    evenement = {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "id",
            "categorie",
            "description",
            "date",
            "citation",
            "provenances",
            "entites",
            "incertitude",
            "alertes",
        ],
        "properties": {
            "id": {"type": "string"},
            "categorie": {"enum": list(domaine.categories)},
            "description": {"type": "string"},
            "date": _date(),
            "citation": {"type": "string"},
            "provenances": {"type": "array", "minItems": 1, "items": provenance},
            "entites": {"type": "array", "items": {"type": "string"}},
            "incertitude": {"type": ["string", "null"]},
            "alertes": {"type": "array", "items": {"type": "string"}},
        },
    }
    entite = {
        "type": "object",
        "additionalProperties": False,
        "required": ["id", "type", "nom", "alias", "provenances"],
        "properties": {
            "id": {"type": "string"},
            "type": {"enum": list(domaine.types_entite)},
            "nom": {"type": "string"},
            "alias": {"type": "array", "items": {"type": "string"}},
            "provenances": {"type": "array", "minItems": 1, "items": provenance},
        },
    }
    rejet = {
        "type": "object",
        "required": ["segment", "nature", "motif", "element"],
        "properties": {
            "segment": {"type": "integer"},
            "nature": {"enum": ["evenement", "entite", "segment"]},
            "motif": {"type": "string"},
            "element": {},
        },
    }
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": f"Résultat d'extraction d'un document — domaine {domaine.nom} {domaine.version}",
        "type": "object",
        "additionalProperties": False,
        "required": [
            "atelier",
            "document",
            "domaine",
            "modele",
            "evenements",
            "entites",
            "chronologie",
            "manques",
            "rejets",
        ],
        "properties": {
            "atelier": {"type": "string"},
            "document": {
                "type": "object",
                "required": ["chemin", "sha256", "caracteres", "segments"],
                "properties": {
                    "chemin": {"type": "string"},
                    "sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
                    "caracteres": {"type": "integer"},
                    "segments": {"type": "integer"},
                    "transcription": {
                        "type": "object",
                        "required": ["source", "pages", "alerte"],
                        "properties": {
                            "source": {"type": ["string", "null"]},
                            "pages": {"type": "integer"},
                            "alerte": {"type": ["string", "null"]},
                        },
                    },
                },
            },
            "domaine": {"type": "object", "required": ["nom", "version", "empreinte"]},
            "modele": {"type": "object", "required": ["nom", "parametres", "empreinte_consigne"]},
            "evenements": {"type": "array", "items": evenement},
            "entites": {"type": "array", "items": entite},
            "chronologie": {
                "type": "object",
                "additionalProperties": False,
                "required": ["ordre_historique", "ordre_narratif", "non_dates"],
                "properties": {
                    "ordre_historique": {"type": "array", "items": {"type": "string"}},
                    "ordre_narratif": {"type": "array", "items": {"type": "string"}},
                    "non_dates": {"type": "array", "items": {"type": "string"}},
                },
            },
            "manques": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["segment", "texte"],
                    "properties": {"segment": {"type": "integer"}, "texte": {"type": "string"}},
                },
            },
            "rejets": {"type": "array", "items": rejet},
        },
    }


def erreurs(schema: dict, donnees: object) -> list[str]:
    """Liste lisible des écarts au schéma ; vide si les données sont valides."""
    validateur = Draft202012Validator(schema)
    return [
        f"{'/'.join(str(p) for p in e.absolute_path) or '(racine)'} : {e.message}"
        for e in sorted(validateur.iter_errors(donnees), key=lambda e: list(map(str, e.absolute_path)))
    ]


def exporte(domaine: Domaine, dossier: Path = DOSSIER_SCHEMAS) -> list[Path]:
    """Écrit les schémas du domaine, pour qu'ils restent lisibles hors du code."""
    dossier.mkdir(parents=True, exist_ok=True)
    chemins = []
    for nom, schema in (("extraction", schema_extraction(domaine)), ("resultat", schema_resultat(domaine))):
        chemin = dossier / f"{domaine.nom}.{nom}.schema.json"
        chemin.write_text(json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        chemins.append(chemin)
    return chemins
