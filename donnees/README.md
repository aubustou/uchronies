# Données géographiques

`ne_110m_land.geojson`, `ne_50m_land.geojson` et `ne_10m_land.geojson`
contiennent les contours terrestres Natural Earth aux échelles 1:110m, 1:50m et
1:10m. Natural Earth place ces données dans le domaine public.

Le 1:110m est intégré directement dans les pages : il porte la mappemonde de
l'accueil et la vue d'ensemble de `carte.html`. Les deux autres sont publiés par
le générateur sous `assets/carte/monde-50m.svg` et `assets/carte/monde-10m.svg`,
simplifiés au seuil de visibilité du grossissement maximal ; la page Carte les
charge à la volée lorsque le grossissement les rend utiles.

Source : <https://github.com/nvkelso/natural-earth-vector/tree/master/geojson>.
