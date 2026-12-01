# Jaquette — L’Atlantide est à Guéret (519)

## Image actuelle

Jaquette procédurale (script Python/Pillow, graine fixe `5191874`), générée faute d’outil de synthèse d’images disponible dans la session.

**Composition.** Vue nocturne d’un vallon du Massif central : un ciel de nuit pluvieux, des crêtes en silhouette, et au creux du vallon une couronne d’anneaux concentriques — les retenues d’eau de l’âge du Bronze, éclairées par une lueur de couchant ambré derrière la crête — qui évoquent les anneaux de terre et de mer de la capitale atlante chez Platon. Une pluie fine diagonale traverse l’image : celle qui détruit la société du vallon vers 850 avant notre ère. Au tiers inférieur, un médaillon éclairé montre les vestiges dans la vase : une conduite de bois chevillée et une hache à ailerons à demi ensevelie (« la terre est plus prudente que nous »).

**Palette.** Bleu-nuit (ciel), terres sombres (vallon), ambre (lueur du couchant, reflets sur l’eau, médaillon), bleu lagon (anneaux).

**Contrôles passés** (script scratch, recette du skill) : PNG 1024 × 1536 RGB ; zéro texte/logo/signature détecté (transitions par colonnes sur cinq bandes) ; hiérarchie de luminance haut < milieu > bas ; point focal du médaillon à 226/255 ; anneaux d’eau lisibles (arcs éclairés à 168-216).

## Historique

- **Version 1** (script `519_jaquette.py`) : même composition, mais anneaux d’eau et pluie rendus illisibles par le vignettage et des calques trop sombres — le piège documenté de la scène nocturne « éteinte ». Remplacée.
- **Version 2** (script `519_jaquette_v2.py`, actuelle) : calques d’eau opaques et plus clairs, double passage d’arcs (corps + reflet), étincelures sur l’eau, lueur renforcée, pluie plus dense, vignettage réduit.

## Prompt de remplacement pictural

Quand un générateur d’images sera disponible, remplacer par une illustration selon ce prompt :

> Vue aérienne nocturne et pittoresque d’un vallon humide du Massif central français au crépuscule d’automne, par une pluie fine oblique. Au creux du vallon, des anneaux d’eau concentriques — des retenues et des bassins artificiels préhistoriques — alternent avec des couronnes de terre herbeuse, éclairés latéralement par une lueur ambrée de couchant filtrant derrière des crêtes boisées en silhouette ; l’eau des anneaux reflète cette lueur. Palette : bleu-nuit profond, terres sombres, ambre chaud, bleu lagon. Au tiers inférieur de l’image, en médaillon circulaire éclairé comme sous une lampe de fouille : une conduite de bois chevillée de l’âge du Bronze et une hache à ailerons de bronze à demi ensevelies dans une vase sombre. Style gravure picturale, aplats, atmosphère mélancolique et précise ; aucun personnage, aucun texte, aucune inscription.

Conserver la signature picturale générale du corpus (portrait 2:3, pas de lettrage).
