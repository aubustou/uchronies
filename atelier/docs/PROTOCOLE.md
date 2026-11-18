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
couvre les difficultés suivantes : longueur, époque (de l'Antiquité au XXIᵉ
siècle), densité de dates, longueur des paragraphes, retours en arrière
narratifs, paranormal (classe XV), anticipation (classe XVI) et scénario
composite (classe XIV). La première proposition, du 6 novembre 2026, était
179, 210, 335, 830, 705, 1109, 1201, 1412, 1519 et 1604.

**Contrôle du 9 novembre 2026.** `scripts/profil_echantillon.py` situe chaque
scénario parmi les 269 développés du corpus, par rang centile (p0 le plus
faible, p100 le plus fort). Les paragraphes sont ceux du banc, découpés comme
pour la couverture ; une année est un nombre de quatre chiffres de 1000 à 2099,
ou un nombre plus court introduit par « en », « l'an », « vers »… ou suivi de
« av. J.-C. », hors adresses Web et nombres suivis d'une unité — une
approximation, que le script décrit en entier :

| Scénario | Classe, divergence | Mots | Car. par paragraphe | Années pour mille mots | Reculs (indice) |
|---|---|---|---|---|---|
| 179 | I, -37 | 3 969 (p1) | 434 (p88) | 4,8 (p14) | — |
| 210 | II, 1356 | 10 465 (p80) | 276 (p46) | 6,7 (p34) | 0,59 (p68) |
| 335 | III, 1600 | 8 848 (p49) | 193 (p15) | 10,3 (p83) | 0,29 (p48) |
| 830 | VIII, 1954 | 11 355 (p89) | 290 (p53) | 5,4 (p19) | 0,10 (p20) |
| 705 | VII, 1942 | 11 324 (p89) | 753 (p99) | 12,9 (p93) | 0,03 (p8) |
| 1109 | XI, 2004 | 9 600 (p70) | 331 (p65) | 9,8 (p78) | 0,62 (p70) |
| 1201 | XII, 2019 | 8 952 (p54) | 127 (p4) | 4,7 (p13) | 0,33 (p51) |
| 1412 | XIV, 1995 | 5 970 (p8) | 113 (p1) | 8,9 (p65) | 0,62 (p71) |
| 1519 | XV, 1793 | 8 606 (p45) | 479 (p91) | 6,3 (p29) | 0,26 (p44) |
| 1604 | XVI, 2032 | 11 017 (p86) | 125 (p3) | 4,8 (p14) | 0,21 (p39) |
| *602* | *VI, 1914* | *17 904 (p100)* | *474 (p91)* | *16,5 (p97)* | *0,45 (p61)* |

Ce que le contrôle établit :

- **La longueur était mesurée en lignes, et la ligne ne la mesure pas.** 1604
  a 1 692 lignes et 179 en a 161, mais en mots 1604 n'est qu'au p86 : ses
  paragraphes sont parmi les plus courts du corpus. En mots, la liste va de 3 969
  à 11 355 et **aucun des dix n'entre dans le dixième le plus long** (au-delà
  de 11 441 mots, jusqu'à 17 904). La difficulté de longueur annoncée n'était
  pas couverte par le haut.
- La densité de dates (p13 à p93) et la longueur des paragraphes (p1 à p99),
  dont dépend la couverture, sont couvertes d'un bout à l'autre.
- Les époques vont de -37 à 2032, mais rien entre 1793 et 1942 : les classes V
  et VI (27 scénarios) n'ont aucun représentant.
- 830 n'apporte aucune difficulté que la liste n'ait déjà : sa faible densité
  de dates est plus marquée dans 179, 1201 et 1604, sa longueur égale celle de 705,
  son époque est voisine de celle de 705, et le reste est au milieu du corpus.
- Les retours en arrière ne sont pas mesurables par le code. L'indice des
  reculs — la part des années citées qui reviennent plus de dix ans avant la
  plus tardive déjà citée — confond un flash-back et un rappel historique : il
  situe, il ne qualifie pas, et ne fonde donc aucun amendement. La liste
  s'arrête au p71.
- Aucun des huit scénarios sans référence n'est jamais passé dans l'atelier :
  les seules passes conservées sur le Spark, dans `banc/` et `travail/`,
  portent sur 179 et 335. Amender la liste maintenant ne choisit rien d'après
  un résultat.

**Amendement retenu : 602 (« Humanité unie ») remplace 830.** La règle est
mécanique, pour ne pas choisir un scénario d'après ce qu'on en attend : le plus
long scénario développé du corpus. Il couvre la longueur par le haut, la
classe VI et la plus forte densité de dates de la liste. Son coût : une passe y
dure environ le double d'une passe sur 335, et sa référence devra se limiter au
noyau (`exhaustive: false`). 179 et 335 restent, puisque leurs références
existent et que 179 est la seule exhaustive.

**Liste figée, validée par le propriétaire le 16 novembre 2026** : 179, 210,
335, 602, 705, 1109, 1201, 1412, 1519 et 1604. Elle ne change plus d'après un
résultat ; un amendement ultérieur devrait suivre une règle mécanique, être
consigné ici et précéder toute passe sur le scénario qu'il introduit.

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
3. Un événement par fait, avec sa propre citation et sa propre date : une
   phrase qui énonce plusieurs faits en donne plusieurs, comme le demande la
   consigne du domaine (0.6). Deux citations ne se chevauchent jamais, pour
   qu'un événement extrait ne puisse pas être réclamé par deux attendus. Une
   date n'est portée que là où le texte l'écrit ; une date relative reste
   nulle. Jusqu'au 18 novembre 2026, ce point disait « au plus un événement
   par phrase », ce qui contredisait la consigne ; 179 suivait déjà la règle
   actuelle (trois attendus dans la phrase sur Galien), 335 n'a aucune phrase
   à deux attendus, et la note de 179 garde l'ancienne formulation.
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
   longueur des paragraphes du document — 434 caractères en moyenne dans 179,
   193 dans 335 — et elle ne compare donc que des conditions sur un même
   document, jamais deux documents entre eux.
5. Sur deux scénarios, un second relecteur refait le travail sans voir le
   premier, pour mesurer l'accord entre humains. C'est le plafond de qualité
   atteignable : on ne peut pas exiger de la machine mieux que l'accord entre
   deux humains.

## Méthode humaine de comparaison, définie à l'avance

Un relecteur qualifié, sans IA, produit la même extraction pour trois des dix
scénarios, avec le même format et les mêmes règles. On mesure son temps et on
juge sa qualité par rapport aux références.

**Scénarios fixés le 17 novembre 2026**, avant toute passe et toute saisie :
1412, 210 et 705. Règle mécanique : parmi les huit scénarios de la liste qui
n'ont ni référence relue ni aucune passe de l'atelier, trier par longueur
moyenne de paragraphe et prendre le premier (1412, 113 caractères), la médiane
inférieure (210, 276) et le dernier (705, 753). 179 et 335 sont exclus : leurs
références ont été écrites par le même relecteur, qui en garde la mémoire. La
fiche de la séance, les gabarits de saisie, le chronomètre (`atelier humain
chrono`, qui tient `humain.csv`) et la confrontation au banc (`atelier humain
comparer`) sont dans `seance-humaine/`. La saisie, relevée en entier sans voir
ni extraction ni brouillon, sert aussi de référence aveugle face aux
brouillons de ces trois documents, et d'accord entre deux annotateurs (point 5
ci-dessus). Le temps avec l'atelier ne se mesurera pas sur ces trois
documents, que le relecteur connaîtra : la règle qui le remplacera reste à
écrire ici avant cette mesure.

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
  complet, mesuré à cinq passes le 16 novembre 2026 avec un plafond de 65 536
  jetons qui ne le tronque plus, porte sur 179 la médiane du noyau à
  **0,927** : c'est la meilleure médiane mesurée sur ce document, et la seule
  condition dont le noyau se sépare du raisonnement désactivé. Mais son
  étendue, [0,829–0,976], encadre le seuil, si bien qu'il n'est pas déclaré
  suffisant ; sa précision, 0,816, et ses dates, 0,741, restent sous leurs
  seuils. Sur 335, il rend **0,938** [0,862–0,954], seuil franchi par toute
  l'étendue, avec 0,844 de dates (diagnostic § 5).
  La température 1, mesurée de même sur 179 le 9 novembre 2026, sur 335 le
  16 novembre et sur 602 le 17, ne gagne sur aucun des trois documents, et sur
  602 elle perd de façon séparée en catégories et en nombre d'événements. Sur
  602, le plus long du corpus, le raisonnement complet ne se sépare du
  désactivé sur aucune mesure de rappel, contre un noyau de brouillon non relu,
  pour sept fois plus de machine.
- **Gain de productivité** : temps humain total avec l'atelier (relecture et
  correction comprises) ≤ 50 % du temps de la méthode humaine seule, à qualité
  égale.
- Si l'un des deux critères échoue, l'hypothèse n'est **pas** confirmée pour
  cette tâche. On publie le résultat tel qu'il est.

## Ce que ce protocole ne mesure pas

La valeur des tâches créatives (écrire un scénario), la courbe d'apprentissage
du propriétaire, le coût de maintenance logicielle sur la durée. Ces points
demanderont leurs propres protocoles.
