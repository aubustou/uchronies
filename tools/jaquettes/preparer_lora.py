"""Prépare le jeu d'entraînement du LoRA de style à partir des jaquettes réussies.

L'identité visuelle du site est déjà écrite dans les 145 jaquettes en ligne. Un LoRA
de style l'inscrit dans les poids, au lieu de la répéter dans 629 prompts.

Sélection. À défaut de note de qualité dans les fiches, le classement s'appuie sur ce
que le dépôt dit lui-même du soin apporté à chaque scénario :

1. `publication.niveau_editorial` — `canon`, puis `bibliotheque`, puis `atelier` ;
2. la présence d'un `jaquette-prompt.md`, qui signale une jaquette composée à la main ;
3. `publication.statut` — `publie` avant `a_revoir`.

Légendage. Pour un LoRA de **style**, la légende décrit le *contenu* et laisse le style
au seul mot-déclencheur : ce qui n'est pas nommé dans la légende est ce que le modèle
attribue au déclencheur. Les légendes sont produites par un modèle de vision local.

Sortie. La disposition reprend celle du playbook DGX Spark de NVIDIA pour FLUX, qui
s'appuie sur le format de jeu de données de musubi-tuner : un dossier d'images, une
légende `.txt` par image, et un `data.toml` qui déclare `image_dir` et `class_tokens`.
"""

from __future__ import annotations

import argparse
import base64
import json
import shutil
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[2]
CORPUS = RACINE / "scenarios_par_classe"
SORTIE = Path(__file__).with_name("lora")
DECLENCHEUR = "jaquette uchronique"
HOTE_VISION = "http://127.0.0.1:11434"
MODELE_VISION = "qwen3.6:latest"

RANGS_NIVEAU = {"canon": 0, "bibliotheque": 1, "atelier": 2}
RANGS_STATUT = {"publie": 0, "a_revoir": 1, "a_developper": 2, "brouillon": 3, "archive": 4}

CONSIGNE_LEGENDE = """Tu légendes une illustration pour entraîner un LoRA de style.

Décris uniquement ce que l'image REPRÉSENTE : le sujet, ce qu'il fait, le lieu, l'époque
apparente, les objets marquants, le cadrage, l'heure du jour. Une seule phrase continue,
en français, sans liste et sans retour à la ligne.

Ne décris NI le style, NI la technique, NI la palette, NI l'ambiance, NI la qualité :
peinture, huile, pinceau, désaturé, cinématographique, dramatique, magnifique n'ont rien
à faire dans ta réponse. Ce sont précisément les traits que le mot-déclencheur doit porter.

Commence directement par le sujet. Pas de préambule, pas de guillemets."""


@dataclass(frozen=True)
class Candidate:
    """Une jaquette existante retenue pour l'entraînement."""

    cle: str
    titre: str
    image: Path
    niveau: str
    statut: str
    compose_main: bool

    @property
    def rang(self) -> tuple[int, int, int, str]:
        return (
            RANGS_NIVEAU.get(self.niveau, 9),
            0 if self.compose_main else 1,
            RANGS_STATUT.get(self.statut, 9),
            self.cle,
        )


def candidates(corpus: Path = CORPUS) -> list[Candidate]:
    retenues = []
    for fiche_path in sorted(corpus.glob("*/*/fiche.yaml")):
        image = fiche_path.parent / "jaquette.png"
        if not image.is_file():
            continue
        fiche = yaml.safe_load(fiche_path.read_text(encoding="utf-8"))
        publication = fiche.get("publication", {})
        retenues.append(
            Candidate(
                cle=f"{fiche_path.parent.parent.name[:2]}-{fiche['numero']}",
                titre=fiche["titre"],
                image=image,
                niveau=publication.get("niveau_editorial", ""),
                statut=publication.get("statut", ""),
                compose_main=any(
                    (fiche_path.parent / nom).is_file() for nom in ("jaquette-prompt.md", "prompt-jaquette.md")
                ),
            )
        )
    return sorted(retenues, key=lambda c: c.rang)


def legende(image: Path, hote: str, modele: str, delai: int = 300) -> str:
    """Interroge un modèle de vision local par l'API native d'ollama.

    L'endpoint compatible OpenAI d'ollama ignore la désactivation du raisonnement :
    un modèle « thinking » y consomme tout son budget de jetons en réflexion et
    renvoie un contenu vide. `/api/chat` accepte `think: false` et répond droit.
    """
    encodee = base64.b64encode(image.read_bytes()).decode()
    corps = json.dumps(
        {
            "model": modele,
            "think": False,
            "stream": False,
            "options": {"temperature": 0.3, "num_predict": 250},
            "messages": [
                {"role": "system", "content": CONSIGNE_LEGENDE},
                {"role": "user", "content": "Légende cette illustration.", "images": [encodee]},
            ],
        }
    ).encode()
    requete = urllib.request.Request(f"{hote}/api/chat", data=corps, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(requete, timeout=delai) as reponse:
        charge = json.load(reponse)
    return " ".join((charge["message"]["content"] or "").strip().split())


def data_toml(dossier_images: Path, resolution: tuple[int, int]) -> str:
    """Config de jeu de données au format musubi-tuner, comme le playbook Spark."""
    return "\n".join(
        [
            "# Jeu d'entraînement du LoRA de style des jaquettes Uchronies.",
            "# Format musubi-tuner, repris du playbook DGX Spark de NVIDIA pour FLUX.",
            "",
            "[general]",
            f"resolution = [{resolution[0]}, {resolution[1]}]",
            "caption_extension = '.txt'",
            "batch_size = 1",
            "enable_bucket = true",
            "bucket_no_upscale = false",
            "",
            "[[datasets]]",
            f"image_directory = '{dossier_images}'",
            f"class_tokens = '{DECLENCHEUR}'",
            "num_repeats = 1",
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sortie", type=Path, default=SORTIE)
    parser.add_argument("--nombre", type=int, default=50, help="Nombre de jaquettes retenues (40 à 60 conseillé).")
    parser.add_argument("--hote", default=HOTE_VISION)
    parser.add_argument("--modele", default=MODELE_VISION)
    parser.add_argument("--resolution", type=int, nargs=2, default=(1024, 1536))
    parser.add_argument("--sans-legende", action="store_true", help="Copie les images sans appeler le modèle.")
    parser.add_argument("--lister", action="store_true", help="Affiche la sélection et s'arrête.")
    arguments = parser.parse_args()

    retenues = candidates()[: arguments.nombre]
    if arguments.lister:
        for candidate in retenues:
            main_ = "composée à la main" if candidate.compose_main else "—"
            print(f"  {candidate.cle:10s} {candidate.niveau:13s} {main_:18s} {candidate.titre[:52]}")
        print(f"\n{len(retenues)} jaquettes retenues sur {len(candidates())} disponibles.")
        return

    dossier_images = arguments.sortie / "images"
    dossier_images.mkdir(parents=True, exist_ok=True)
    legendees = 0
    for rang, candidate in enumerate(retenues, start=1):
        destination = dossier_images / f"{candidate.cle}.png"
        shutil.copyfile(candidate.image, destination)
        sidecar = destination.with_suffix(".txt")
        if arguments.sans_legende or sidecar.is_file():
            continue
        try:
            texte = legende(candidate.image, arguments.hote, arguments.modele)
        except (urllib.error.URLError, OSError, KeyError, ValueError) as erreur:
            print(f"  ÉCHEC {candidate.cle} : {type(erreur).__name__} {erreur}", file=sys.stderr)
            continue
        sidecar.write_text(f"{DECLENCHEUR}, {texte}\n", encoding="utf-8")
        legendees += 1
        print(f"[{rang}/{len(retenues)}] {candidate.cle} — {texte[:96]}", flush=True)

    (arguments.sortie / "data.toml").write_text(
        data_toml(dossier_images.resolve(), tuple(arguments.resolution)), encoding="utf-8"
    )
    print(f"\n{len(retenues)} images copiées, {legendees} légendées → {arguments.sortie}")
    print(f"Déclencheur : « {DECLENCHEUR} »")


if __name__ == "__main__":
    main()
