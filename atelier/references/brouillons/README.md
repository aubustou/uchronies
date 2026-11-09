# Brouillons de références, non relus

Ces fichiers préparent le chantier n° 4 du § 7 de `docs/DIAGNOSTIC.md` : les
références corrigées à la main qui manquent à l'échantillon de `PROTOCOLE.md`.
Ils ne sont **pas** des références. Ils ont été écrits le 9 novembre 2026 par
Claude, sur le texte seul, sans voir aucune extraction de l'atelier, selon les
règles de `../179-varron.reference.json` et au format de
`../335-henri-iv.reference.json` : noyau seul (`exhaustive: false`), au plus un
événement par phrase, date seulement là où le texte l'écrit.

`atelier banc --references references` ne les lit pas : il ne cherche que dans
le dossier qu'on lui donne, pas dans ses sous-dossiers. Le test
`test_les_references_du_banc_citent_le_texte_mot_pour_mot` vérifie quand même
que leurs citations se retrouvent dans les documents.

| Brouillon | Scénario | Attendus |
|---|---|---|
| `210-poitiers` | Les Valois disparaissent à Poitiers | 49 |
| `705-armistice` | Hitler respecte réellement l'armistice | 45 |
| `1109-onze-septembre` | La France subit son 11-Septembre | 40 |
| `1201-notre-dame` | Notre-Dame de Paris est entièrement détruite | 33 |
| `1412-republique-syndicale` | La République syndicale de 1995 | 40 |
| `1519-guillotine` | La guillotine sépare l'âme sans la détruire | 41 |
| `1604-route-maritime` | La dernière route maritime | 32 |

830 manque : son remplacement par 602 dans la liste des dix est en discussion
(!367), et la liste elle-même attend la validation du propriétaire (#17).

## Le biais que ces brouillons introduisent

`PROTOCOLE.md` demande que le relecteur écrive la référence **sur le texte
seul, sans voir d'extraction**, parce qu'une ébauche ancre le relecteur et rend
le rappel flatteur. Un brouillon écrit par un autre modèle que celui de
l'atelier ancre de la même façon. Il est donc à prendre pour ce qu'il est :
un gain de temps, payé d'un biais qu'on peut mesurer.

Pour le mesurer, la voie la moins chère : sur deux des sept documents, écrire
la référence à l'aveugle **avant** d'ouvrir le brouillon, puis comparer les
deux. L'écart entre la référence aveugle et le brouillon dit ce que l'ancrage
coûte sur les cinq autres, et la comparaison sert en même temps d'accord entre
deux relecteurs, que le point 5 du protocole demande sur deux scénarios.

## Ce qu'il faut relire, pour chaque brouillon

1. **Le noyau est-il complet ?** Lire le document et noter les jalons qui
   manquent ; c'est là qu'un brouillon trompe le plus, parce qu'on corrige ce
   qu'on a sous les yeux et pas ce qui n'y est pas.
2. **Chaque attendu est-il du noyau ?** Retirer ce qui relève du `complet`.
3. **La catégorie suit-elle ce que la phrase affirme ?** Surtout les faits
   réels repris par la branche.
4. **La date est-elle écrite par le texte ?** Le dernier point de `a_relire`
   relève, par programme et sans exception, chaque date dont l'année n'est
   pas écrite dans le paragraphe de sa citation : elle a été complétée par le
   paragraphe précédent ou par le titre. Règle suivie partout : un titre à une
   seule année date les événements de sa section, un titre à deux années n'en
   date aucun, et l'événement reste alors nul.
5. **Les points de `a_relire`**, un par un.

Une fois relu, le fichier passe dans `references/`, sans les champs `relu` et
`a_relire`, avec une `note` qui dit qui l'a relu, quand, et combien de temps
la relecture a pris (à reporter dans `humain.csv`).
