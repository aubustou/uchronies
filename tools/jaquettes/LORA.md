# LoRA de style — état des lieux et configuration

Objectif : inscrire la direction artistique du site dans les poids, au lieu de la
répéter dans 629 prompts. Le jeu d'entraînement sort des jaquettes déjà en ligne,
qui définissent l'identité visuelle du site.

## Le point bloquant, vérifié et non supposé

**Qwen-Image 2.1 — le modèle de production — n'a pas encore d'entraînement LoRA fiable.**
Relevé le 21/09/2026 sur les trois entraîneurs de référence :

| Entraîneur | Qwen-Image 2.1 | Z-Image |
|---|---|---|
| `ostris/ai-toolkit` | support ajouté le **20/09/2026** (2 commits) — et une anomalie **ouverte** le 21/09/2026 : [#1054](https://github.com/ostris/ai-toolkit/issues/1054), « LoRA trains with finite loss but saved lora_B stays zeros » | mature (depuis 05/2026) |
| `kohya-ss/musubi-tuner` | **aucun** commit | mature (bf16 complet depuis 12/2025, LoRA diffusers 01/2026) |
| `tdrussell/diffusion-pipe` | **aucun** commit | — |

L'anomalie d'ai-toolkit est exactement celle qui ruine un entraînement sans le dire :
la perte descend normalement, et le fichier sauvegardé ne contient que des zéros. Elle
n'a encore aucun commentaire. Lancer un entraînement Qwen-Image 2.1 aujourd'hui, c'est
risquer plusieurs heures pour un LoRA vide.

**Conséquence.** Le jeu d'entraînement, lui, ne dépend d'aucun modèle : il est préparé et
prêt. Deux chemins s'ouvrent ensuite, à trancher.

### Chemin A — entraîner sur Z-Image, maintenant

Z-Image-Turbo est en Apache-2.0 et son entraînement est mûr dans les deux entraîneurs.
C'est aussi le modèle dont un LoRA de style corrigerait le défaut précis constaté au
pilote : une facture plate, presque vectorielle, là où Qwen rend de la peinture.

L'enjeu est réel : un LoRA sur Z-Image ne sert que si l'on bascule la production sur
Z-Image. Le pari se mesure — Z-Image plus LoRA de style contre Qwen-Image 2.1 nu — et
il a un intérêt propre : un lot complet en 2 h au lieu de 8 h, sous licence libre.

### Chemin B — attendre la correction d'ai-toolkit

Le jeu reste au chaud. Dès que [#1054](https://github.com/ostris/ai-toolkit/issues/1054)
est close, on entraîne sur le modèle de production lui-même. **Avant toute longue
session, vérifier la présence de poids non nuls** — c'est le contrôle que l'anomalie rend
obligatoire :

```bash
python - <<'PY'
from safetensors.torch import load_file
poids = load_file("sortie/uchronies-style-000250.safetensors")
nuls = [n for n, t in poids.items() if "lora_B" in n or "lora_down" in n and t.abs().max() == 0]
print(f"{len(nuls)} tenseurs nuls sur {len(poids)}")
PY
```

## Jeu d'entraînement

```bash
python tools/jaquettes/preparer_lora.py --nombre 50        # sélection, copie, légendage
python tools/jaquettes/preparer_lora.py --lister            # inspecter la sélection
```

**Sélection.** Les fiches ne portent pas de note de qualité. Le classement suit donc ce
que le dépôt dit du soin apporté à chaque scénario : `niveau_editorial` (`canon`, puis
`bibliotheque`, puis `atelier`), puis la présence d'un `jaquette-prompt.md` — signe d'une
jaquette composée à la main —, puis `statut`. Les 21 scénarios `canon` arrivent donc en
tête. **Relire la sélection avant d'entraîner** : c'est un classement éditorial, pas un
jugement visuel, et une jaquette ratée dans le lot se retrouve dans le style.

**Légendage.** Pour un LoRA de style, la légende décrit le *contenu* et rien d'autre :
ce qu'elle ne nomme pas est ce que le modèle attribue au déclencheur. Les légendes sont
produites par un modèle de vision local et commencent toutes par `jaquette uchronique`.

**Disposition.** Celle du playbook DGX Spark de NVIDIA pour FLUX, qui s'appuie sur le
format musubi-tuner : un dossier d'images, une légende `.txt` par image, un `data.toml`
déclarant `image_directory` et `class_tokens`.

```
tools/jaquettes/lora/
├── data.toml
└── images/
    ├── 01-109.png
    ├── 01-109.txt      → « jaquette uchronique, deux hommes vêtus de tuniques… »
    └── …
```

## Configuration proposée — musubi-tuner, Z-Image

Points de départ raisonnés, **non mesurés sur cette machine** : le playbook NVIDIA
annonce 90 minutes d'entraînement mais ne publie aucun hyperparamètre. À reprendre après
la première session.

```bash
accelerate launch --mixed_precision bf16 src/musubi_tuner/z_image_train_network.py \
  --dataset_config      tools/jaquettes/lora/data.toml \
  --dit                 models/diffusion_models/z_image_turbo_bf16.safetensors \
  --text_encoder        models/text_encoders/qwen_3_4b.safetensors \
  --vae                 models/vae/z_image_ae.safetensors \
  --network_module      networks.lora_z_image \
  --network_dim         32 \
  --network_alpha       16 \
  --learning_rate       1e-4 \
  --optimizer_type      adamw8bit \
  --lr_scheduler        constant_with_warmup \
  --lr_warmup_steps     100 \
  --max_train_steps     2000 \
  --gradient_accumulation_steps 4 \
  --gradient_checkpointing \
  --mixed_precision     bf16 \
  --save_every_n_steps  250 \
  --seed                42 \
  --output_dir          tools/jaquettes/lora/sortie \
  --output_name         uchronies-style
```

Le raisonnement derrière ces valeurs :

- **rang 32, alpha 16.** Un style — facture, palette, lumière — tient dans un rang
  modeste. Au-delà, le LoRA se met à mémoriser les sujets des 50 images.
- **2 000 pas, sauvegarde tous les 250.** 50 images, accumulation de 4 : environ 160
  époques. Les points intermédiaires servent à choisir *avant* le surapprentissage,
  qui sur un style se voit à la répétition des mêmes compositions.
- **`adamw8bit` et gradient checkpointing.** Inutiles pour tenir en mémoire — 128 Go
  unifiés suffisent largement — mais la bande passante mémoire à 273 Go/s est le
  goulot d'étranglement de cette machine, et tout ce qui réduit le trafic aide.
- **1024 × 1536 avec bucketing.** Résolution native des jaquettes, donc aucun
  recadrage : le cadrage 2:3 fait partie du style à apprendre.
- **graine 42** pour que la session soit rejouable.

## Évaluer le résultat

Ne pas juger sur des images nouvelles. Régénérer **les mêmes scénarios que le pilote**,
mêmes prompts, mêmes graines, avec et sans LoRA, et comparer côte à côte — c'est ce que
fait `banc_essai.py`, qui conserve prompt, graine et image.

Le LoRA a réussi quand le bloc de direction artistique peut être **raccourci** : si le
style tient dans les poids, répéter « matière de peinture visible, touches de brosse,
empâtements légers, grain de toile » dans 629 prompts devient inutile. C'est le test
décisif, et il se vérifie en retirant ces phrases du bloc fixe pour voir si l'image tient.
