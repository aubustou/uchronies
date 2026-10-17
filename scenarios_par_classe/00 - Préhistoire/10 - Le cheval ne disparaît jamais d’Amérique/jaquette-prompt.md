# Jaquette — n°10 : Le cheval ne disparaît jamais d’Amérique

## Scène exécutée (spécification `00-10` du dépôt)

Steppe herbeuse des Grandes Plaines d’Amérique du Nord, 9000 avant notre ère.
Au premier plan, un chasseur courbé sur la nuque de son cheval indigène
domestiqué — harnaché de cuir tanné et de fibres végétales, selle décorée de
motifs géométriques — guide son animal vers un troupeau de bisons au loin.
Vêtements en peaux de bison tannées, arme en pierre taillée (lance). Lumière
du soleil bas filtrant une brume matinale ; accents chauds sur la robe
rousse du cheval et les teintes ocre de la steppe ; ciel vaste et dégagé aux
nuages bas et diffus. Aucun texte, logo ni signature.

## Production

- Composition procédurale Pillow 1024 × 1536 (portrait 2:3), graine fixée à
  10 : dégradés d’aube, brume de fond de vallée, herbes hautes, silhouettes
  (chasseur, cheval, troupeau de bisons), poussière de sabots, grain et
  vignettage.
- Vérifications programmatiques (le modèle actif n’est pas multimodal) :
  dimensions et ratio, dominante ocre R>G>B de la steppe, chaleur de
  l’horizon (+81 R-B vs haut du ciel), point focal nettement plus sombre que
  son entourage (p10 de luminance 33 vs 73 en zone témoin, contraste local
  81), troupeau lisible (p10 66 vs témoin 154), aucune bande de ciel
  hétérogène (absence de texte), grille de luminance 4×4 sans cellule
  extrême.

## Écarts à la spécification

- `tools/jaquettes/scenes.jsonl` spécifie la scène ci-dessus ; l’ancien
  `jaquette-prompt.md` décrivait un cheval sauvage seul au coucher du soleil,
  sans cavalier — incompatible avec le texte développé (domestication au
  premier chapitre). Le texte est le contrat : la scène du dépôt a été
  exécutée telle quelle.
- La version précédente de ce fichier signalait « jaquette à créer » ; la
  jaquette procédurale existe désormais (`jaquette.png`, source PNG que le
  générateur republie en WebP).
