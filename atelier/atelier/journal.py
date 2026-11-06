"""Journal d'opérations en JSON Lines : une ligne par opération, horodatée.

Le journal est la mémoire de l'atelier : il permet de rejouer, d'auditer et de
mesurer. Il n'enregistre jamais le texte des documents ni la clé d'API, seulement
des empreintes, des positions et des mesures.
"""

from __future__ import annotations

import json
import time
from datetime import UTC, datetime
from pathlib import Path


class Journal:
    def __init__(self, chemin: Path) -> None:
        chemin.parent.mkdir(parents=True, exist_ok=True)
        self.chemin = chemin

    def ecrit(self, operation: str, **details: object) -> None:
        ligne = {"horodatage": datetime.now(UTC).isoformat(timespec="milliseconds"), "operation": operation, **details}
        with self.chemin.open("a", encoding="utf-8") as flux:
            flux.write(json.dumps(ligne, ensure_ascii=False, default=str) + "\n")


class Chrono:
    """Mesure une durée machine en secondes (horloge monotone)."""

    def __enter__(self) -> Chrono:
        self.debut = time.monotonic()
        self.duree = 0.0
        return self

    def __exit__(self, *_: object) -> None:
        self.duree = round(time.monotonic() - self.debut, 3)
