"""Client minimal de l'API HTTP locale de ComfyUI et graphes des deux modèles candidats.

Tout passe par `POST /prompt` puis par la lecture de `GET /history/<id>` : on ne
recharge donc jamais le modèle entre deux images, ComfyUI le gardant en mémoire
d'une requête à l'autre.

Les valeurs des graphes reprennent les gabarits officiels de Comfy-Org
(`image_z_image_turbo.json` et `image_qwen_image_2_1_t2i.json`) : 8 pas et
`res_multistep` pour Z-Image-Turbo, `euler` pour Qwen-Image 2.1, guidage 1
dans les deux cas — ces modèles sont distillés et ne se pilotent pas au CFG.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass, field
from pathlib import Path

HOTE_DEFAUT = "http://127.0.0.1:8188"


@dataclass
class ComfyUI:
    """Dialogue avec une instance locale de ComfyUI."""

    hote: str = HOTE_DEFAUT
    client_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def _appel(self, chemin: str, charge: dict | None = None, delai: int = 60) -> dict:
        donnees = json.dumps(charge).encode("utf-8") if charge is not None else None
        requete = urllib.request.Request(
            f"{self.hote}{chemin}",
            data=donnees,
            headers={"Content-Type": "application/json"} if donnees else {},
        )
        with urllib.request.urlopen(requete, timeout=delai) as reponse:
            return json.load(reponse)

    def disponible(self) -> bool:
        try:
            self._appel("/system_stats", delai=5)
        except (urllib.error.URLError, OSError):
            return False
        return True

    def objets(self) -> dict:
        """Retourne le schéma des nœuds, pour vérifier un graphe avant de l'envoyer."""
        return self._appel("/object_info", delai=120)

    def soumet(self, graphe: dict) -> str:
        return self._appel("/prompt", {"prompt": graphe, "client_id": self.client_id})["prompt_id"]

    def attend(self, prompt_id: str, delai_max: float = 1800.0, pas: float = 0.25) -> dict:
        """Bloque jusqu'à ce que l'exécution figure dans l'historique, puis la retourne."""
        limite = time.monotonic() + delai_max
        while time.monotonic() < limite:
            historique = self._appel(f"/history/{prompt_id}")
            if prompt_id in historique:
                execution = historique[prompt_id]
                statut = execution.get("status", {})
                if statut.get("completed") or statut.get("status_str") == "success":
                    return execution
                if statut.get("status_str") == "error":
                    raise RuntimeError(f"ComfyUI a échoué : {json.dumps(statut, ensure_ascii=False)[:800]}")
            time.sleep(pas)
        raise TimeoutError(f"Aucun résultat pour {prompt_id} après {delai_max} s")

    def images_produites(self, execution: dict) -> list[dict]:
        images = []
        for sortie in execution.get("outputs", {}).values():
            images.extend(sortie.get("images", []))
        return images

    def telecharge(self, image: dict, destination: Path) -> Path:
        """Récupère une image par `/view`, sans dépendre d'un montage de volume partagé."""
        parametres = urllib.parse.urlencode(
            {
                "filename": image["filename"],
                "subfolder": image.get("subfolder", ""),
                "type": image.get("type", "output"),
            }
        )
        with urllib.request.urlopen(f"{self.hote}/view?{parametres}", timeout=120) as reponse:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(reponse.read())
        return destination


def graphe_z_image(
    prompt: str,
    graine: int,
    largeur: int = 1024,
    hauteur: int = 1536,
    pas: int = 8,
    prefixe: str = "jaquette",
    decalage: float = 3.0,
) -> dict:
    """Graphe Z-Image-Turbo : 6 B, 8 pas nominaux, guidage 1, négatif remis à zéro."""
    return {
        "1": {
            "class_type": "UNETLoader",
            "inputs": {"unet_name": "z_image_turbo_bf16.safetensors", "weight_dtype": "default"},
        },
        "2": {
            "class_type": "CLIPLoader",
            "inputs": {"clip_name": "qwen_3_4b.safetensors", "type": "lumina2", "device": "default"},
        },
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "z_image_ae.safetensors"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
        "6": {"class_type": "EmptySD3LatentImage", "inputs": {"width": largeur, "height": hauteur, "batch_size": 1}},
        "7": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": decalage}},
        "8": {
            "class_type": "KSampler",
            "inputs": {
                "model": ["7", 0],
                "positive": ["4", 0],
                "negative": ["5", 0],
                "latent_image": ["6", 0],
                "seed": graine,
                "steps": pas,
                "cfg": 1.0,
                "sampler_name": "res_multistep",
                "scheduler": "simple",
                "denoise": 1.0,
            },
        },
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
        "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": prefixe}},
    }


def graphe_qwen_image_21(
    prompt: str,
    graine: int,
    largeur: int = 1024,
    hauteur: int = 1536,
    pas: int = 30,
    prefixe: str = "jaquette",
) -> dict:
    """Graphe Qwen-Image 2.1 : partie génération de 7 B, échantillonneur euler."""
    return {
        "1": {
            "class_type": "UNETLoader",
            "inputs": {"unet_name": "qwen_image_2.1_bf16.safetensors", "weight_dtype": "default"},
        },
        "2": {
            "class_type": "CLIPLoader",
            "inputs": {"clip_name": "qwen3vl_8b_bf16.safetensors", "type": "qwen_image", "device": "default"},
        },
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_2.1_vae_bf16.safetensors"}},
        "4": {
            "class_type": "TextEncodeQwenImage21",
            "inputs": {"clip": ["2", 0], "prompt": prompt, "negative_prompt": "", "resolution": 1024},
        },
        "6": {"class_type": "EmptyLatentImage", "inputs": {"width": largeur, "height": hauteur, "batch_size": 1}},
        "8": {
            "class_type": "KSampler",
            "inputs": {
                "model": ["1", 0],
                "positive": ["4", 0],
                "negative": ["4", 1],
                "latent_image": ["6", 0],
                "seed": graine,
                "steps": pas,
                "cfg": 1.0,
                "sampler_name": "euler",
                "scheduler": "simple",
                "denoise": 1.0,
            },
        },
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
        "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": prefixe}},
    }


GRAPHES = {"z-image": graphe_z_image, "qwen21": graphe_qwen_image_21}
PAS_NOMINAUX = {"z-image": 8, "qwen21": 30}
