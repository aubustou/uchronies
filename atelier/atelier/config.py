"""Configuration de l'atelier : un fichier TOML, surchargé par l'environnement.

Ordre de priorité : valeurs par défaut < fichier `atelier.toml` < variables
`ATELIER_*`. La clé d'API éventuelle ne se lit que dans l'environnement, pour
ne jamais finir dans un fichier versionné ni dans un journal.
"""

from __future__ import annotations

import os
import tomllib
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class ConfigModele:
    url: str = "http://127.0.0.1:8000/v1"
    nom: str = "nemotron-3.5-super-vl"
    cle: str | None = field(default=None, repr=False)
    temperature: float = 0.0
    top_p: float = 1.0
    seed: int | None = 0
    # Partagé entre raisonnement et réponse : le raisonnement complet tronquait à 16 384.
    max_jetons: int = 65536
    delai_s: float = 3600.0
    # Envoie le schéma en `response_format` (décodage guidé). À activer
    # seulement après que `atelier sonder` l'a vérifié sur le serveur réel.
    sortie_structuree: bool = False
    chat_template_kwargs: dict = field(default_factory=lambda: {"enable_thinking": False})
    hotes_autorises: list[str] = field(default_factory=list)
    autoriser_distant: bool = False

    def publiable(self) -> dict:
        """Paramètres enregistrés dans les résultats et le journal, sans la clé."""
        donnees = asdict(self)
        donnees.pop("cle")
        return donnees


@dataclass
class Config:
    modele: ConfigModele = field(default_factory=ConfigModele)
    domaine: str = "uchronies"
    taille_segment: int = 6000
    tentatives: int = 3
    dossier_travail: Path = Path("travail")


def charge_config(chemin: Path | None = None) -> Config:
    config = Config()
    if chemin is None and Path("atelier.toml").is_file():
        chemin = Path("atelier.toml")
    if chemin is not None:
        donnees = tomllib.loads(chemin.read_text(encoding="utf-8"))
        for cle, valeur in donnees.get("modele", {}).items():
            if cle == "cle":
                raise ValueError("La clé d'API ne se met pas dans le fichier : utilisez ATELIER_CLE.")
            if not hasattr(config.modele, cle):
                raise ValueError(f"Option de modèle inconnue : {cle}.")
            setattr(config.modele, cle, valeur)
        for cle in ("domaine", "taille_segment", "tentatives"):
            if cle in donnees:
                setattr(config, cle, donnees[cle])
        if "dossier_travail" in donnees:
            config.dossier_travail = Path(donnees["dossier_travail"])
    env = os.environ
    config.modele.url = env.get("ATELIER_URL", config.modele.url)
    config.modele.nom = env.get("ATELIER_MODELE", config.modele.nom)
    config.modele.cle = env.get("ATELIER_CLE") or None
    return config
