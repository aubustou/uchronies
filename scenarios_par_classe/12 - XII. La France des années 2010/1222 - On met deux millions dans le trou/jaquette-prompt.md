# Jaquette — On met deux millions dans le trou

## Image actuelle

`jaquette.png` est une **composition procédurale Pillow** (1024 × 1536, RGB),
générée le 14 octobre 2026 par le script conservé hors dépôt
(`1222_jaquette_v2.py`, répertoire scratch Hermes), graine fixée
`167763394672016` — la graine que la chaîne du dépôt avait gelée pour la clé
`12-1222` de `tools/jaquettes/prompts.json`.

Scène : la voie ferrée de la ligne de Nexon remise à niveau au point
kilométrique 478, entre le tunnel de Saint-Solve et la gare de Vignols -
Saint-Solve. Au premier plan, un ouvrier en gilet jaune de sécurité tient une
barre à mine ; au fond, un wagon plat chargé de rails et une machine de
chantier marquent la divergence — du matériel lourd sur une voie que notre
histoire a laissée morte. Lumière diffuse d'un ciel d'été couvert, palette
sourde à dominante froide, unique accent chaud : le jaune fluo du gilet.
Vérifiée par échantillonnage programmatique : aucune bande de texte ou de
signature détectée, gillet lisible (10 % de pixels jaunes dans sa zone),
hiérarchie de luminosité conforme (ciel clair, végétation sombre, ballast
moyen).

Historique : une première version (v1) souffrait d'un vignettage qui éteignait
l'accent chaud ; remplacée intégralement par la v2 le même jour. Aucune
jaquette générée par modèle n'a existé pour ce scénario (ComfyUI injoignable
au moment de l'habillage).

## Prompt de remplacement (production par modèle)

Quand la chaîne `tools/jaquettes` redevient disponible, régénérer par :

```
python tools/jaquettes/produire_lot.py --modele qwen21 --pas 30 --cles 12-1222 --force
```

Le triplet complet vit dans `tools/jaquettes/prompts.json` (clé `12-1222`).
Prompt :

> Illustration peinte à la main pour une couverture de roman historique
> français : matière de peinture visible, touches de brosse, empâtements
> légers, grain de toile. Peinture narrative, non photographique. Cadrage
> vertical 2:3. Lumière naturelle motivée par une source identifiable dans la
> scène. Palette sourde à dominante froide, un seul accent chaud. Focale
> 35 mm, profondeur de champ modérée. Sujet principal lisible en silhouette
> à 180 px de large. 2018, la voie ferrée entre Saint-Yrieix et Objat. Des
> ouvriers posent des rails neufs sur un ballast fraîchement remis à niveau.
> Au premier plan, bien visible et net : un convoi de matériel ferroviaire
> lourd et de rails-sur-route stationné sur la voie — c'est cet objet qui
> montre que cette histoire a divergé de la nôtre. Sujet principal : la
> silhouette d'un ouvrier en gilet jaune de sécurité tenant une barre de
> fer, lisible d'un seul coup d'œil. La lumière vient de la lumière diffuse
> d'un ciel d'été nuageux. Unique accent chaud : le jaune fluo du gilet de
> sécurité. Végétation dense et verdoyante des landes limousines bordant la
> voie ; rails d'acier brillant et ballast de pierres grises ; uniformes de
> travail modernes avec bandes réfléchissantes ; ciel couvert et lumineux.
> Étoffes d'un seul ton, maillots et uniformes vierges, papiers et façades
> nus, métal lisse et sans gravure. Aucun texte, aucune inscription, aucun
> logo, aucune signature.

Après remplacement : copier l'image produite vers `jaquette.png` sans
retouche, régénérer `--sortie public`, confirmer le changement d'empreinte
`?v=` dans la page du scénario, et mettre à jour ce fichier.
