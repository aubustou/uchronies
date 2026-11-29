# Séance de la méthode humaine, sans IA (#19)

`PROTOCOLE.md` demande qu'un relecteur qualifié produise **sans IA** la même
extraction que l'atelier sur trois des dix scénarios, en se chronométrant.
C'est la seule mesure qui permette d'appliquer le second critère de décision :
temps humain avec l'atelier ≤ 50 % du temps de la méthode humaine seule, à
qualité égale. Ce dossier prépare tout, sauf l'extraction elle-même.

| Fichier | Rôle |
|---|---|
| `README.md` | cette fiche : consignes, déroulé, commandes |
| `1412-republique-syndicale.saisie.json` | gabarit de saisie, vide |
| `210-poitiers.saisie.json` | gabarit de saisie, vide |
| `705-armistice.saisie.json` | gabarit de saisie, vide |
| `humain.csv` | chronométrage, au gabarit de `PROTOCOLE.md` |
| `mesure/` | sorties de `atelier humain comparer`, hors suivi git |

## Les trois scénarios, et la règle qui les choisit

Choisis le 17 novembre 2026, avant toute passe et toute saisie, par une règle
mécanique, comme l'exige le protocole : parmi les huit scénarios de la liste
figée qui n'ont **ni référence relue, ni aucune passe de l'atelier** (210, 602,
705, 1109, 1201, 1412, 1519, 1604), trier par longueur moyenne de paragraphe
(`scripts/profil_echantillon.py`, le découpage même dont dépend la couverture)
et prendre le premier, la médiane inférieure et le dernier.

| Ordre | Scénario | Mots | Car. par paragraphe | Années pour mille mots | Divergence |
|---|---|---|---|---|---|
| 1 | 1412 — La République syndicale de 1995 | 5 970 (p8) | 113 (p1) | 8,9 (p65) | XIV, 1995 |
| 2 | 210 — Les Valois disparaissent à Poitiers | 10 465 (p81) | 276 (p44) | 6,7 (p34) | II, 1356 |
| 3 | 705 — Hitler respecte réellement l'armistice | 11 324 (p89) | 753 (p99) | 12,9 (p93) | VII, 1942 |

Soit environ 27 800 mots. 179 et 335 sont exclus : leurs références ont été
écrites par le même relecteur le 7 novembre 2026, et la mémoire du texte
fausserait à la fois le temps et la qualité. L'ordre ci-dessus est fixé
d'avance : du plus court au plus long, pour que le rodage pèse sur le plus
petit document.

## Avant de commencer : ce qu'il ne faut pas avoir vu

La saisie ne vaut que si elle est écrite **sur le texte seul**. Pour chacun des
trois scénarios :

- ne pas ouvrir son brouillon dans `references/brouillons/` (`210-poitiers`,
  `705-armistice`, `1412-republique-syndicale`) avant d'avoir fini et vérifié
  sa saisie ;
- n'ouvrir aucune sortie de l'atelier sur ce document (il n'en existe aucune au
  17 novembre 2026 : ne pas en lancer avant la fin de la séance) ;
- aucune IA, sous aucune forme : ni assistant, ni complétion automatique dans
  l'éditeur, ni traduction ou résumé automatique. Un éditeur de texte, le
  document et un chronomètre.

Si l'un des brouillons a déjà été lu, le dire dans la `note` de la saisie : la
mesure reste publiable, mais sous cette réserve.

## Ce qu'il faut relever : les règles de l'atelier

Ce sont celles que le modèle reçoit (`atelier/domaines/uchronies.toml`, 0.6) et
celles des références (`references/179-varron.reference.json`), pour que la
saisie soit mesurée comme une passe du modèle et puisse servir de référence.

**Un événement** associe une transformation ou une situation historique à une
date ou à une période : une décision, une bataille, une loi, une mort, une
fondation, une élection, un règne. Un changement d'état collectif ou graduel en
est un aussi, même sans date (une pratique qui se répand, une pénurie, un
abandon), s'il est donné comme un fait et non comme le jugement de l'auteur.
Ne sont **pas** des événements : une simple mention, une réserve de l'auteur
sur ce que la branche ne permet pas de savoir, un raisonnement, une
appréciation générale.

**Tout relever** (`exhaustive: true`) : la saisie couvre le document entier,
pas seulement le noyau, comme une passe du modèle.

Pour chaque événement :

| Champ | Contenu |
|---|---|
| `citation` | passage **copié mot pour mot** du document, de 4 à 40 mots, qui atteste l'événement ; une proposition suffit. Il doit n'apparaître qu'une fois dans le document : sinon, l'allonger |
| `categorie` | `evenement_historique`, `contexte_historique`, `evenement_divergence` ou `evenement_uchronique` (définitions ci-dessous) |
| `date_iso` | `AAAA`, `AAAA-MM` ou `AAAA-MM-JJ` (`-0052` avant notre ère), **seulement si** le paragraphe de la citation l'écrit, ou le titre qui le gouverne s'il ne porte qu'une année ; sinon `null`. Une date relative (« trois ans plus tard ») reste `null` |
| `niveau` | `noyau` si aucune extraction sérieuse ne peut le manquer (événement réel daté, point de divergence, jalon nommé de la branche), sinon `complet` |
| `description` | une phrase à soi, courte |
| `entites` | les noms propres de l'événement, **tels qu'écrits** dans le document |

**Un événement par fait**, comme la consigne du modèle le demande : une
phrase qui énonce plusieurs faits donne plusieurs événements, chacun avec sa
citation (la proposition) et sa date. « Il prend la ville en 1203, la perd en
1205 » en donne deux. C'est la règle unique de l'annotateur, du modèle et des
références (`PROTOCOLE.md`, point 3). Deux citations ne doivent jamais se
chevaucher : le banc apparie un contre un, et `atelier humain verifier` bloque
deux événements sur le même passage.

Les catégories :

- `evenement_historique` : fait de l'histoire réelle qui prend place dans la
  chronologie du scénario, avant **ou après** la divergence ;
- `contexte_historique` : fait réel rappelé de côté, pour expliquer la
  divergence ou une conséquence, sans s'inscrire dans la chronologie ;
- `evenement_divergence` : le moment où la branche se sépare de l'histoire
  réelle, jamais sa première conséquence ;
- `evenement_uchronique` : ce que seule la branche connaît. Quand le sujet de
  la phrase est réel mais que ce qu'elle affirme porte sur la branche, c'est
  uchronique.

En fin de fichier, `entites` liste chaque entité nommée une fois :
`{"nom": "…", "type": "…"}`, le type parmi `personnage`, `organisation`,
`institution`, `lieu`, `etat`, `peuple`, `oeuvre`, `technologie` (définitions
dans le domaine).

Exemple, tiré de la démonstration (`demo/valmy-1792.md`), pour ne rien
montrer des trois documents :

```json
{
  "citation": "Kellermann ordonne la retraite vers Sainte-Menehould",
  "categorie": "evenement_divergence",
  "date_iso": "1792-09-20",
  "niveau": "noyau",
  "description": "Kellermann fait retraiter l'armée au lieu de tenir à Valmy.",
  "entites": ["Kellermann", "Sainte-Menehould"]
}
```

## Déroulé, par scénario

Depuis `atelier/`, avec le venv du dépôt. Le chronomètre écrit dans
`humain.csv` ; ouvrir une étape ferme la précédente, `stop` ferme sans rien
ouvrir (pause ou fin). Une pause se chronomètre en `stop` puis en rouvrant
l'étape : seules les minutes travaillées comptent.

```bash
atelier humain chrono 1412 lecture --relecteur François   # 1. lire le document en entier
atelier humain chrono 1412 saisie --relecteur François    # 2. remplir 1412-republique-syndicale.saisie.json
atelier humain chrono stop                                # pause, ou fin de la saisie
atelier humain chrono 1412 verification --relecteur François
atelier humain verifier seance-humaine/1412-republique-syndicale.saisie.json
atelier humain chrono stop
```

Le temps de la **méthode seule** est la somme de `lecture` et `saisie` : c'est
lui qu'on compare à l'atelier. La `verification` est chronométrée à part.
`atelier humain verifier` passe la saisie aux vérifications que subit le
modèle et ne corrige rien. Il distingue deux niveaux. **Bloquant**, et la
commande sort en erreur : ce qui empêche de mesurer la saisie ou de la prendre
pour référence — citation introuvable ou présente plusieurs fois, deux
événements sur le même passage, catégorie, niveau,
date, `description` ou `entites` absents ou mal formés, saisie qui ne se
déclare pas `exhaustive`. **Alerte**, et la saisie reste recevable : ce que le
code signale aussi pour le modèle — date que le paragraphe n'écrit pas,
citation à cheval sur deux phrases, plusieurs années citées sans date, nom
absent du document. Une date prise au titre d'une section à une seule année,
que la règle admet, reçoit ainsi une alerte : c'est attendu, elle se garde.
Le chronomètre n'accepte que les étapes `lecture`, `saisie` et
`verification` : une faute de frappe sortirait ses minutes du temps de la
méthode sans rien dire.
Ne corriger que ce qui bloque, et reporter le nombre de corrections dans la
colonne `elements_corriges` de la ligne `verification` ; une alerte qu'on
choisit de garder se laisse telle quelle.

Puis 210, puis 705, de la même façon. Une séance peut s'étaler sur plusieurs
jours : le chronomètre ne compte que les étapes ouvertes.

## La mesure, une fois les trois saisies faites

**Sur le Spark**, cinq passes de l'atelier sur chacun des trois documents, à
configuration unique (domaine 0.6, raisonnement désactivé, température 0, la
configuration livrée) et entrelacées par tour, comme le protocole l'exige :

```bash
C="../scenarios_par_classe"
D1="$C/14 - XIV. Scénarios composites et croisements proposés/14-11 - La République syndicale de 1995/scenario.md"
D2="$C/02 - II. Moyen Âge/2-10 - Les Valois disparaissent à Poitiers/scenario.md"
D3="$C/07 - VII. Entre-deux-guerres et Seconde Guerre mondiale/7-5 - Hitler respecte réellement l’armistice/scenario.md"
for tour in 1 2 3 4 5; do
  atelier banc "$D1" "$D2" "$D3" --sans-cache --sortie "banc/humain-tour-$tour"
done
```

`atelier humain comparer` relit lui-même dans chaque `resultat.json` le
modèle, ses paramètres, `modele.empreinte_consigne` et la version du domaine :
si les passes trouvées pour un document en mêlent plusieurs, il s'arrête en
les nommant au lieu d'agréger des conditions différentes. D'où les dossiers
désignés un à un ci-dessous, plutôt que tout `banc/`. Ces passes ne se lancent
qu'**après** les trois saisies : avant, elles existeraient, et une saisie
pourrait les avoir vues.

**Puis la confrontation**, n'importe où le dépôt et les passes sont lisibles :

```bash
atelier humain comparer seance-humaine/*.saisie.json \
  --references references --references references/brouillons \
  --passes banc/humain-tour-1 --passes banc/humain-tour-2 --passes banc/humain-tour-3 \
  --passes banc/humain-tour-4 --passes banc/humain-tour-5
```

Elle écrit `seance-humaine/mesure/humain.json` et `humain.md`. Pour chaque
document :

- la saisie face à chaque référence trouvée, relue ou brouillon — face au
  brouillon, c'est l'**accord entre deux annotateurs** que demande le point 5
  du protocole, et la référence aveugle que le README des brouillons demande
  pour mesurer leur biais d'ancrage ;
- les passes du modèle face aux mêmes références, en **médiane et étendue** ;
- les passes du modèle face à la saisie prise pour référence : exhaustive,
  elle rend un rappel d'ensemble et une précision que les références de noyau
  ne donnent pas ;
- le temps humain par étape, celui de la méthode seule, et les mots et
  événements par heure.

## Ce que cette mesure ne dira pas

- **La saisie est une passe unique.** Elle situe, elle ne se sépare de rien :
  aucune conclusion sur un écart humain contre modèle ne se tire d'un chiffre
  humain face à une étendue qui le contient.
- **Une référence relue par le même relecteur après sa saisie** ne mesure pas
  la qualité de la méthode humaine, mais sa cohérence avec soi-même. Le
  brouillon, écrit sans voir la saisie, reste le seul annotateur indépendant.
- **Le temps avec l'atelier ne peut pas se mesurer sur ces trois documents** :
  après la saisie, le relecteur connaît le texte, et sa correction irait plus
  vite pour cette raison. Il se mesurera sur d'autres scénarios de la liste,
  et la comparaison passera par la productivité du protocole (éléments
  acceptés par heure humaine) plutôt que par des minutes document contre
  document. Ce choix reste à consigner dans `PROTOCOLE.md` avant cette
  mesure-là.
