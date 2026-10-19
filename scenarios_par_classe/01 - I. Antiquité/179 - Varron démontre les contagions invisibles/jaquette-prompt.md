# Jaquette — Varron démontre les contagions invisibles

## Scène exécutée (spécification `01-179` de la chaîne du dépôt)

Époque : 37 av. J.-C. Lieu : la cour intérieure d’une villa rustica près de Cumes, en Campanie.
Action : Marcus Terentius Varron verse de l’eau bouillante dans une jarre en
terre cuite tandis qu’un esclave observe. Objet de divergence : un ensemble de
jarres en terre cuite, certaines couvertes de toiles fines et d’autres
ouvertes, disposées sur une table basse. Sujet principal : la silhouette de
Varron en toge blanche penchée sur les jarres. Lumière : le soleil direct
filtrant à travers une pergola de vignes. Accent chaud : la vapeur blanche
s’élevant de l’eau bouillante. Contraintes positives : murs de pierre enduite
ocre clair, tuiles romaines rouges sur le sol dallé, outils agricoles en bois
et bronze au fond, ciel bleu intense au-dessus de la cour.

## Prompt composé (graine 01-179, format du dépôt)

Illustration peinte à la main pour une couverture de roman historique français :
matière de peinture visible, touches de brosse, empâtements légers, grain de
toile. Peinture narrative, non photographique. Cadrage vertical 2:3. Lumière
naturelle motivée par une source identifiable dans la scène. Palette sourde à
dominante froide, un seul accent chaud. Focale 35 mm, profondeur de champ
modérée. Sujet principal lisible en silhouette à 180 px de large. 37 av. J.-C.,
la cour intérieure d’une villa rustica à Rome. Marcus Terentius Varron verse
de l’eau bouillante dans une jarre en terre cuite tandis qu’un esclave
observe. Au premier plan, bien visible et net : un ensemble de jarres en
terre cuite, certaines couvertes de toiles fines et d’autres ouvertes,
disposées sur une table basse — c’est cet objet qui montre que cette histoire
a divergé de la nôtre. Sujet principal : la silhouette de Varron en toge
blanche penchée sur les jarres, lisible d’un seul coup d’œil. La lumière vient
du soleil direct filtrant à travers une pergola de vignes. Unique accent
chaud : la vapeur blanche s’élevant de l’eau bouillante. Murs de pierre
enduite de couleur ocre clair ; tuiles romaines rouges sur le sol dallé ;
outils agricoles en bois et en bronze disposés au fond ; ciel bleu intense
visible au-dessus de la cour. Étoffes d’un seul ton, maillots et uniformes
vierges, papiers et façades nus, métal lisse et sans gravure. Aucun texte,
aucune inscription, aucun logo, aucune signature.

## Écarts et méthode

La spécification de scène date d’avant la rédaction : elle concorde avec le
texte développé (jarres couvertes/ouvertes, eau bouillie, registre) — aucun
écart à signaler. Le prompt ci-dessus applique le bloc de direction
artistique et la clôture du dépôt (`tools/jaquettes/composer_prompt.py`),
graine dérivée de la clé `01-179` (96210685791034).

Jaquette produite par composition procédurale Pillow (aucun générateur
d'images disponible) : script à graine fixée, 1024 × 1536, formes
géométriques uniquement — ciel, pergola de vignes, mur ocre crépi, sol dallé
en perspective, table basse, quatre jarres (deux couvertes de toiles claires,
deux ouvertes), silhouette de Varron en toge blanche versant une cruche,
esclave observant à droite, vapeur blanche comme unique accent lumineux,
ombres portées, grain de toile et coups de brosse. Vérification
programmatique (pas de vision disponible) : aucune lettre ni signature
(formes closes uniquement), palette par zones conforme (ciel bleu, mur ocre,
sol rouge tuile), point focal lisible (écart-type de luminance 39), accent
vapeur à luminance max 226, contraste vignette 180 px conservé.
