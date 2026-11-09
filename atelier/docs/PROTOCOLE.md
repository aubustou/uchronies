# Protocole d'évaluation — l'atelier rend-il une personne autonome ?

## Hypothèse à mettre à l'épreuve

> Une IA locale, performante et contrôlable permet-elle à une personne qualifiée
> de réaliser seule un travail intellectuel qui demandait auparavant une
> organisation ?

Le protocole doit pouvoir **réfuter** cette hypothèse. Il mesure séparément
quatre grandeurs qu'il ne faut pas confondre :

| Grandeur | Question | Mesure |
|---|---|---|
| Vitesse | Combien de temps pour obtenir un résultat ? | Temps machine et temps humain |
| Qualité | Le résultat est-il juste et complet ? | Rappel, précision, exactitude par rapport à une référence |
| Productivité | Combien de résultats acceptables par heure humaine ? | Éléments acceptés / heures humaines totales |
| Rentabilité | Le coût complet est-il inférieur à celui de l'alternative ? | Coût par résultat accepté, matériel amorti compris |

Un atelier rapide et faux échoue. Un atelier juste mais qui exige autant de
relecture que de faire le travail à la main échoue aussi.

## Tâche évaluée

Extraction descriptive d'un scénario : événements (réels, de divergence,
uchroniques) avec leur date attestée, entités, chronologie, informations
absentes. C'est la tâche du pipeline actuel.

## Échantillon : dix scénarios fixés à l'avance

Le tirage se fait avant toute exécution, par numéro, et il est consigné ici. Il
couvre les difficultés suivantes : longueur (de 160 à 1 700 lignes dans le
corpus actuel), époque (de l'Antiquité au XXIᵉ siècle), densité de dates,
retours en arrière narratifs, paranormal (classe XV), anticipation (classe XVI)
et scénario composite (classe XIV). Proposition, longueurs mesurées le
6 novembre 2026 : 179 (161 lignes), 210 (611), 335 (703), 830 (653), 705
(1 032), 1109 (840), 1201 (1 201), 1412 (composite), 1519 (759, paranormal),
1604 (1 692, anticipation). **La liste est à valider par le propriétaire avant
la constitution des références.** Celles de 179 et de 335 existent déjà.

## Références corrigées à la main

Pour chaque scénario, un fichier `<scénario>.reference.json`, au format de
`demo/valmy-1792.reference.json` et de `references/179-varron.reference.json`.
Les documents du corpus s'appelant tous `scenario.md`, une référence rangée
dans `references/` déclare le document qu'elle corrige dans un champ
`document` ; `atelier banc --references` la retrouve par là.

1. Le relecteur écrit la référence **sur le texte seul, sans voir
   d'extraction**. C'est la méthode suivie pour 179. Elle coûte plus cher que
   la correction d'une ébauche, mais une ébauche introduit un biais d'ancrage
   qui rend le rappel flatteur. Il chronomètre son temps.
2. Chaque événement porte un `niveau` : `noyau` pour ceux qu'aucune extraction
   sérieuse ne peut manquer — événements réels datés, point de divergence,
   jalons nommés de la branche — et `complet` pour le reste. Le rappel
   d'ensemble dépend de la granularité du relecteur et ne sert qu'à comparer
   deux conditions entre elles ; seul le rappel du noyau se lit seul, et seul
   il porte un seuil.
3. Au plus un événement par phrase, pour qu'un événement extrait ne puisse pas
   être réclamé par deux attendus. Une date n'est portée que là où le texte
   l'écrit ; une date relative reste nulle.
   Le banc apparie un contre un : un événement extrait qui couvre deux
   attendus n'est crédité qu'une fois, et l'autre compte en manque. Il le
   nomme à part, parmi les `evenements_fondus`, pour qu'une fusion ne se
   relise pas comme une omission, mais il ne la crédite pas : le code ne
   distingue pas deux faits fondus d'une citation qui déborde sur la phrase
   voisine, et une fusion perd les dates des faits qu'elle absorbe.
4. Une référence qui ne relève que son noyau porte `exhaustive: false`. Le banc
   rend alors `null` pour le rappel d'ensemble et la précision, qui demandent
   d'avoir relevé tout ce que le texte contient. La couverture, elle, reste
   lisible : elle ne dépend d'aucune référence. Mais son niveau dépend de la
   longueur des paragraphes du document — 476 caractères en moyenne dans 179,
   210 dans 335 — et elle ne compare donc que des conditions sur un même
   document, jamais deux documents entre eux.
5. Sur deux scénarios, un second relecteur refait le travail sans voir le
   premier, pour mesurer l'accord entre humains. C'est le plafond de qualité
   atteignable : on ne peut pas exiger de la machine mieux que l'accord entre
   deux humains.

## Méthode humaine de comparaison, définie à l'avance

Un relecteur qualifié, sans IA, produit la même extraction pour trois des dix
scénarios, avec le même format et les mêmes règles. On mesure son temps et on
juge sa qualité par rapport aux références.

## Mesures par tâche

| Mesure | Source | Statut |
|---|---|---|
| Temps machine | `banc.json` : `duree_totale_s`, `duree_machine_s` | Automatique |
| Jetons en entrée et en sortie | `banc.json` | Automatique |
| Mémoire GPU, puissance GPU | `banc.json` → `gpu` (nvidia-smi, chaque seconde) | Automatique **si** lisible sur le GB10 ; sinon `null` |
| Énergie de la machine entière | Wattmètre à la prise, relevé avant et après | Manuel ; sans wattmètre, non mesurée (jamais estimée) |
| Temps d'intervention humaine | Chronomètre du relecteur, par scénario et par étape (relecture, corrections) | Manuel, à saisir dans `humain.csv` |
| Erreurs détectées | Rejets et alertes du rapport, plus les erreurs trouvées par le relecteur | Mixte |
| Corrections nécessaires | Écart entre `resultat.json` et la référence | Automatique (comparaison) |
| Pourcentage accepté | Éléments conservés tels quels par le relecteur / éléments proposés | Mixte |
| Coûts | Prix du Spark amorti sur trois ans, électricité au tarif réel, temps humain au taux horaire choisi | Calcul explicite, hypothèses écrites |
| Compétences restées indispensables | Notes du relecteur : ce que la machine n'a pas su faire | Qualitatif |

Gabarit `humain.csv` :

```text
scenario,relecteur,etape,debut,fin,minutes,elements_corriges,elements_ajoutes,elements_supprimes,remarques
```

## Variantes comparées

1. Nemotron local, raisonnement désactivé, température 0.
2. Nemotron local, raisonnement moyen, puis complet.
3. Méthode humaine seule (trois scénarios).
4. Facultatif, et **seulement si le propriétaire l'autorise explicitement** pour
   des documents donnés : un service d'IA distant, avec la même consigne.

Le serveur n'est pas déterministe, et ce n'est pas un réglage d'échantillonnage :
température 0, graine fixée, lot de 1, arrondi aléatoire désactivé et décodage
spéculatif retiré n'y changent rien — deux passes identiques ont rendu 44 puis
53 événements sur le même document, et jusqu'à 85 contre 115 sur un autre, soit
35 % (diagnostic § 5). C'est plus que les effets à détecter.

Chaque variante est donc lancée **cinq fois au moins**, et ses résultats se
publient en médiane avec l'étendue des passes, jamais en chiffre unique. Deux
passes ne servent qu'à dégrossir et ne portent aucune conclusion : la série des
consignes 0.1 à 0.6, refaite à cinq passes le 7 novembre 2026, a renversé
quatre énoncés que deux passes avaient donnés pour acquis (diagnostic § 5). Le
nombre de cinq est un choix à revoir une fois connue la dispersion propre à
chaque condition.

Deux exigences s'y ajoutent, l'une et l'autre apprises d'un défaut de cette
série :

- **Une seule configuration pour toutes les conditions comparées**, et elle se
  relit dans le `resultat.json` de chaque passe plutôt que dans l'intention. La
  première série comparait six consignes dont une seule tournait en décodage
  guidé, ce qui mêlait la consigne au mode de décodage.
- **Passes entrelacées par tour**, une de chaque condition à chaque tour, pour
  qu'une dérive du serveur ne se confonde pas avec l'effet d'une condition.

Un écart entre deux conditions ne se déclare qu'à **séparation complète** des
deux séries de cinq passes — les cinq de l'une au-dessus des cinq de l'autre,
ce qui vaut 2/252 sous l'hypothèse qu'elles se valent. Un écart de médianes dont
les étendues se recouvrent se publie comme tel, sans conclusion.

## Critères de décision, fixés avant les résultats

- **Qualité suffisante** : sur le **noyau** de la référence, médiane de rappel
  ≥ 0,85 et de précision ≥ 0,90, et dates exactes ≥ 0,95 ; ou bien un écart à
  l'accord humain de moins de 5 points. Le seuil porte sur la médiane des cinq
  passes, et l'étendue se publie à côté : une condition dont les passes
  encadrent le seuil n'est pas déclarée suffisante.
- **Où l'on en est au 9 novembre 2026.** Sur 179, le seul scénario qui
  ait une référence exhaustive, la série des six consignes a été refaite à cinq
  passes chacune (diagnostic § 5). La meilleure médiane de rappel du noyau de
  cette série est **0,659** [0,585–0,780], au domaine 0.6, pour un seuil de
  0,85 : il n'est atteint par aucune des six consignes, et le chiffre de 0,707
  publié dans la journée
  était celui de deux passes, au-dessus de la médiane des cinq. La précision
  médiane y est 0,868 et les dates 0,783, donc les trois seuils restent
  inatteints sur ce document. Sur 335, dont la référence ne relève que le
  noyau, la même série à cinq passes donne au domaine 0.6 un rappel du noyau
  de **0,908** [0,862–0,969] : le seuil est franchi par la médiane et par
  toute l'étendue, mais les dates y sont à 0,816 et la précision n'y est pas
  mesurable. Les seuils ne sont
  pas abaissés pour autant, et l'hypothèse n'est confirmée nulle part : les
  trois doivent être atteints ensemble sur un même document. Le raisonnement
  complet, mesuré sur 179 à cinq passes le 9 novembre 2026, y porte la médiane
  du noyau à **0,902**, au-dessus du seuil : c'est la meilleure médiane mesurée
  sur ce document. Mais son étendue, [0,659–0,927], encadre le seuil et
  recouvre celle du raisonnement désactivé, si bien qu'il n'est pas déclaré
  suffisant ; sa précision, 0,738, et ses dates, 0,696, restent sous leurs
  seuils (diagnostic § 5).
  La température 1, mesurée de même le 9 novembre 2026, ne s'y sépare de la
  température 0 sur aucune mesure, avec un noyau de 0,634 [0,537–0,683].
- **Gain de productivité** : temps humain total avec l'atelier (relecture et
  correction comprises) ≤ 50 % du temps de la méthode humaine seule, à qualité
  égale.
- Si l'un des deux critères échoue, l'hypothèse n'est **pas** confirmée pour
  cette tâche. On publie le résultat tel qu'il est.

## Ce que ce protocole ne mesure pas

La valeur des tâches créatives (écrire un scénario), la courbe d'apprentissage
du propriétaire, le coût de maintenance logicielle sur la durée. Ces points
demanderont leurs propres protocoles.
