# Production des jaquettes

Chaîne reproductible qui génère localement, en poids ouverts, les jaquettes des
scénarios qui n'en ont pas. Elle tourne sur la machine DGX Spark du dépôt et
n'appelle aucun service distant.

## Ce que la chaîne produit, et ce qu'elle ne produit pas

Elle dépose **`jaquette.png` en 1024 × 1536** dans le dossier du scénario, plus un
`jaquette-prompt.md` qui consigne le triplet reproductible (prompt, graine, modèle).

Elle **n'écrit aucun WebP**. `uchronies-generer` le fait déjà et mieux : il réduit à
720 px de large (soit 720 × 1080 pour une source 2:3), encode en qualité 82, nomme
`assets/jaquettes/<classe>-<numéro>.webp` et calcule le paramètre de cache `?v=` comme
les douze premiers caractères du SHA-256 du WebP publié. Réencoder à la main
contournerait le cache de `.uchronies-cache/images/` et risquerait de diverger du
nommage. `verifier_sortie.py` contrôle le résultat plutôt que de le refaire.

## Enchaînement

```bash
# 1. File de travail : les scénarios encore servis par une jaquette par défaut.
python tools/jaquettes/file_travail.py

# 2. Extraction des scènes (a besoin d'un service compatible OpenAI ; vLLM local).
python tools/jaquettes/extraire_scene.py --parallele 8

# 3. Composition des prompts et gel des graines.
python tools/jaquettes/composer_prompt.py --modele "qwen-image-2.1 / 30 pas"

# 4. Production (a besoin de ComfyUI sur le port 8188).
python tools/jaquettes/produire_lot.py --modele qwen21 --pas 30

# 5. Contrôle de la sortie publiée.
python tools/jaquettes/verifier_sortie.py --depuis-journal
```

Chaque étape est reprenable : relancée, elle ne recalcule que ce qui manque.
`produire_lot.py --limite 10 --racine-sortie /tmp/pilote` produit un pilote sans
toucher aux fichiers versionnés.

## Le prompt

Deux blocs. Un **bloc de direction artistique** identique pour toutes les jaquettes,
qui fixe la facture picturale, le cadrage 2:3, la lumière motivée, la palette et la
lisibilité en vignette. Un **bloc variable** qui déroule quatre champs tirés de la
prémisse : époque datée, lieu nommé, action en cours, et l'objet matériel qui porte la
divergence — le champ décisif, celui qui distingue une illustration d'ambiance d'une
vraie jaquette d'uchronie.

Ces modèles n'ont pas de prompt négatif exploitable comme SD 1.5. Tout interdit est donc
formulé en contrainte positive : « ciel couvert » plutôt que « pas de coucher de soleil »,
« étoffes d'un seul ton » plutôt que « sans logo ». `extraire_scene.py` refuse et relance
les formulations négatives, ainsi que les éléments qui ramèneraient du texte dans l'image.

## Reproduire une jaquette

La graine dérive de la clé du scénario (`sha256("uchronies-jaquette\0<clé>")`), donc une
même jaquette se régénère à l'identique sans stocker d'état. Le triplet complet vit dans
`prompts.json`, et une copie lisible dans le `jaquette-prompt.md` de chaque scénario.

```bash
python tools/jaquettes/produire_lot.py --modele qwen21 --pas 30 --cles 01-100 --force
```

## Contraintes d'exploitation constatées

- **Un seul modèle par session ComfyUI.** Enchaîner deux familles de modèles dans le
  même processus le bloque dans `model_use_more_vram` → `.to()`, en mono-thread CPU,
  GPU à 0 %. Redémarrer le conteneur entre deux modèles.
- **vLLM et ComfyUI ne cohabitent pas confortablement.** vLLM réserve environ 76 Go de
  mémoire unifiée. Arrêter l'un avant de lancer l'autre.
- **Premier chargement à froid** : environ 160 s pour Qwen-Image 2.1 quand les
  safetensors ne sont pas dans le cache page, moins de 10 s ensuite.

## Mesures

Relevées sur cette machine, 1024 × 1536, 5 scénarios réels, `banc_essai.py` :

| Modèle | Pas | s/image | Pic mémoire | 629 jaquettes |
|---|---:|---:|---:|---:|
| Z-Image-Turbo | 8 | 11,8 s | 36 Go | ≈ 2 h 05 |
| Qwen-Image 2.1 | 20 | 33,1 s | — | ≈ 5 h 47 |
| Qwen-Image 2.1 | 30 | 47,6 s | 51,6 Go | ≈ 8 h 15 |
| Qwen-Image 2.1 | 40 | 62,5 s | — | ≈ 10 h 55 |

Les images et planches du banc d'essai sont déposées dans `banc-essai/`, ignoré
par Git : elles ont servi à choisir le modèle et n'ont pas à peser dans le dépôt
de contenu.

Qwen-Image 2.1 est linéaire en nombre de pas (1,55 s/pas). Aucun des deux modèles
n'approche les 128 Go de mémoire unifiée. Le modèle de production retenu est
**Qwen-Image 2.1 à 30 pas** : au-delà de 30 pas, le gain visuel n'est plus visible.

## Fichiers

| Fichier | Rôle |
|---|---|
| `file_travail.py` | Établit la liste des scénarios sans jaquette. |
| `extraire_scene.py` | Déduit les quatre champs visuels de chaque prémisse. |
| `composer_prompt.py` | Compose le prompt et fige la graine. |
| `comfy.py` | Client de l'API ComfyUI et graphes des deux modèles. |
| `banc_essai.py` | Chronomètre les modèles candidats. |
| `produire_lot.py` | Produit le lot, idempotent et reprenable. |
| `verifier_sortie.py` | Contrôle les WebP publiés par le générateur du site. |
| `preparer_lora.py` | Constitue le jeu d'entraînement du LoRA de style. |
| `LORA.md` | État des lieux et configuration d'entraînement. |
