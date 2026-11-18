# Brouillons de références, non relus

Ces fichiers préparent le chantier n° 4 du § 7 de `docs/DIAGNOSTIC.md` : les
références corrigées à la main qui manquent à l'échantillon de `PROTOCOLE.md`.
Ils ne sont **pas** des références. Ils ont été écrits le 9 novembre 2026 par
Claude, sur le texte seul, sans voir aucune extraction de l'atelier, selon les
règles de `../179-varron.reference.json` et au format de
`../335-henri-iv.reference.json` : noyau seul (`exhaustive: false`), au plus un
événement par phrase, date seulement là où le texte l'écrit. La règle des
références est depuis le 18 novembre 2026 un événement par fait, citations
disjointes (point 3 de `PROTOCOLE.md`) : un brouillon qui ne garde qu'un fait
d'une phrase qui en énonce plusieurs peut donc manquer un attendu.

`atelier banc --references references` ne les lit pas : il ne cherche que dans
le dossier qu'on lui donne, pas dans ses sous-dossiers. Le test
`test_les_references_du_banc_citent_le_texte_mot_pour_mot` vérifie quand même
que leurs citations se retrouvent dans les documents.

| Brouillon | Scénario | Attendus |
|---|---|---|
| `210-poitiers` | Les Valois disparaissent à Poitiers | 49 |
| `602-humanite-unie` | Humanité unie | 65 |
| `705-armistice` | Hitler respecte réellement l'armistice | 45 |
| `1109-onze-septembre` | La France subit son 11-Septembre | 40 |
| `1201-notre-dame` | Notre-Dame de Paris est entièrement détruite | 33 |
| `1412-republique-syndicale` | La République syndicale de 1995 | 40 |
| `1519-guillotine` | La guillotine sépare l'âme sans la détruire | 41 |
| `1604-route-maritime` | La dernière route maritime | 32 |

602 remplace 830 dans la liste des dix, figée le 16 novembre 2026 (#17) ;
830 n'a pas de brouillon.

## Le biais que ces brouillons introduisent

`PROTOCOLE.md` demande que le relecteur écrive la référence **sur le texte
seul, sans voir d'extraction**, parce qu'une ébauche ancre le relecteur et rend
le rappel flatteur. Un brouillon écrit par un autre modèle que celui de
l'atelier ancre de la même façon. Il est donc à prendre pour ce qu'il est :
un gain de temps, payé d'un biais qu'on peut mesurer.

Pour le mesurer, la voie la moins chère : sur deux des huit documents, écrire
la référence à l'aveugle **avant** d'ouvrir le brouillon, puis comparer les
deux. L'écart entre la référence aveugle et le brouillon dit ce que l'ancrage
coûte sur les six autres, et la comparaison sert en même temps d'accord entre
deux relecteurs, que le point 5 du protocole demande sur deux scénarios.

## Contre-lecture à l'aveugle du 17 novembre 2026

Pour que la relecture parte des endroits où un brouillon trompe le plus, chaque
brouillon a été contre-lu le 17 novembre 2026 par une autre instance de Claude,
une par scénario. Chacune a d'abord écrit son propre noyau sur le texte seul,
**sans ouvrir le brouillon**, puis l'a comparé au brouillon, phrase par phrase
(citations retrouvées par `localise` et phrases coupées par
`coupures_de_phrase`, comme le fait le banc), et n'a gardé que les écarts
qu'elle maintenait après avoir relu le passage. Ces écarts sont ajoutés aux
`a_relire` de chaque brouillon, avant le relevé automatique des dates, sous la
forme « Contre-lecture à l'aveugle du 17 novembre 2026, <type> — « citation »
: constat ». Chaque citation d'un constat se retrouve une seule fois dans le
document.

| Brouillon | Noyau aveugle | Brouillon | Communs | Règle | Manques | Catégorie | Date | Hors noyau |
|---|---|---|---|---|---|---|---|---|
| `210-poitiers` | 42 | 49 | 38 | 0 | 3 | 1 | 0 | 3 |
| `602-humanite-unie` | 128 | 65 | 58 | 0 | 12 | 4 | 4 | 3 |
| `705-armistice` | 50 | 45 | 37 | 0 | 9 | 7 | 0 | 3 |
| `1109-onze-septembre` | 39 | 40 | 35 | 2 | 4 | 3 | 0 | 2 |
| `1201-notre-dame` | 29 | 33 | 22 | 0 | 5 | 0 | 0 | 6 |
| `1412-republique-syndicale` | 52 | 40 | 39 | 0 | 6 | 2 | 3 | 0 |
| `1519-guillotine` | 47 | 41 | 36 | 1 | 7 | 2 | 0 | 1 |
| `1604-route-maritime` | 37 | 32 | 26 | 0 | 5 | 1 | 1 | 3 |

Ce que cette contre-lecture établit, et ce qu'elle n'établit pas :

- Elle ne vaut **pas** accord entre deux relecteurs au sens du point 5 du
  protocole : ce sont deux instances du même modèle, qui partagent leurs
  biais. Elle ne remplace pas non plus la référence aveugle que ce README
  propose d'écrire sur deux documents pour mesurer l'ancrage.
- Elle montre que la taille du noyau n'est pas fixée par la règle : sur 602,
  la contre-lecture en relève 128 là où le brouillon en garde 65, et le noyau
  commun ne couvre que 58 attendus. Le rappel du noyau dépendra de cette
  frontière autant que de l'extraction ; c'est à François de la tracer.
- Les écarts récurrents, à trancher une fois pour tous les brouillons :
  la catégorie des faits que le texte donne « comme dans notre histoire » mais
  dont la phrase affirme un effet de la branche (sept cas dans 705, la règle
  dit `evenement_uchronique`) ; les dates complétées par le paragraphe
  précédent, dont certaines ne trouvent même pas leur année dans ce
  paragraphe (1109) ; et la question de savoir si un titre de partie `#` à
  une seule année date les événements de ses sous-sections (1604).
- Des violations de règle : dans 1109, des années prises deux paragraphes
  plus haut ; dans 1519, une date relative (« le lendemain ») complétée en
  `1794-07-28`.
- Deux autres dates relatives complétées sont comptées en dates contestées :
  « Le soir même du verdict » dans 602, que le relevé automatique ne voit pas
  parce que l'année est écrite dans le paragraphe, et « le soir même » dans
  1412. Le défaut est le même que celui de 1519 : chaque contre-lecture a
  choisi son type, et le tableau suit ces choix sans les uniformiser. À la
  relecture, les trois cas se tranchent de la même façon.

Les listes aveugles et les comparaisons détaillées ne sont pas versées au
dépôt : elles ancreraient le relecteur une seconde fois.

**Correction du 18 novembre 2026.** La contre-lecture appliquait la règle
« au plus un événement par phrase » et comptait comme violation, dans 210,
deux attendus tirés d'une même phrase (« Le roi meurt… ; son fils ne survit
pas… »). Cette règle contredisait le domaine 0.6, la fiche de la séance
humaine et la pratique de 179 lui-même, dont la référence relève trois
événements dans la phrase sur Galien. Le point 3 du protocole dit désormais
un événement par fait, citations disjointes : le constat de 210 est réécrit,
celui sur Étienne Marcel aussi, et 210 ne compte plus de violation. Les
autres constats ne dépendaient pas de cette règle.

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
5. **Les points de `a_relire`**, un par un, y compris ceux de la
   contre-lecture à l'aveugle, qui ne tranchent rien : chacun nomme une
   décision à prendre.

Une fois relu, le fichier passe dans `references/`, sans les champs `relu` et
`a_relire`, avec une `note` qui dit qui l'a relu, quand, et combien de temps
la relecture a pris (à reporter dans `humain.csv`).
