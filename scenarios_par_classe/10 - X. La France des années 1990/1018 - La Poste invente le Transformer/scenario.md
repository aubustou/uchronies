# La Poste invente le Transformer

## Prologue — Lire ce qui manque

Le 30 juin 2026, dans une salle vitrée du siège de La Poste à Paris, une enveloppe brune tourne lentement sous la caméra d’un démonstrateur.

L’adresse est écrite à l’encre bleue, en travers, sans code postal lisible et avec une tache de café qui mange la moitié du nom de la rue.
En moins d’une seconde, l’écran propose « 12, rue des Écoles, 75005 Paris », affiche son niveau de confiance et signale les deux mots qui ont emporté sa décision.

Le public n’applaudit pas tout de suite, parce que l’objet a perdu depuis longtemps son apparence de miracle.
Les Français ont pris l’habitude que leurs téléphones résument une note vocale, que les administrations retrouvent un dossier dans des millions de pages et que les bibliothèques proposent une traduction de travail avant même d’ouvrir leur dictionnaire.

Ils appellent cela « l’attention », comme on appelait jadis « le moteur » des machines très différentes.
Le mot est né trois décennies plus tôt dans un atelier de La Poste, au moment où quelques ingénieurs avaient cessé de demander à une machine de reconnaître une lettre après l’autre.

Ils avaient posé une question plus modeste et plus dangereuse : qu’arrive-t-il si chaque morceau d’une adresse regarde tous les autres avant de décider ce qu’il est ?
L’idée ne fait pas apparaître, par enchantement, des ordinateurs capables d’écrire des romans ou de converser avec un médecin.

En 1993, les stations de calcul coûtent cher, les mémoires se remplissent vite et les données disponibles sont enfermées dans des silos administratifs ou imprimées sur du papier.
Les premiers modèles mettent des minutes à traiter ce qu’un appareil de 2026 résout en un battement.

Mais l’architecture mentale existe : une suite n’est plus une file indienne de signes, elle devient un ensemble de relations calculables.
Cette avance conceptuelle place l’administration française dans une situation qu’elle n’a pas l’habitude d’occuper.

Elle possède une invention qui peut devenir un outil industriel, un avantage de souveraineté et une nouvelle manière de surveiller les mots des citoyens.
La Poste, institution de service public habituée à faire circuler des lettres, doit apprendre à faire circuler des méthodes sans se laisser dépouiller de ce qui les rend précieuses.

À chaque étape, elle se heurte à des adversaires différents : les comptables qui refusent de financer du calcul abstrait, les industriels qui veulent breveter avant de comprendre, les chercheurs qui refusent de voir leur science enfermée derrière un guichet, et les citoyens qui découvrent que mieux lire leurs courriers peut aussi permettre de mieux les trier.
La France ne devient pas la Silicon Valley.

Elle ne prend pas seule le contrôle du monde numérique, et les entreprises américaines conservent leurs capitaux, leurs universités et leur capacité à transformer vite une bonne idée en produit mondial.
Elle gagne autre chose, de plus incertain : une filière où le langage humain n’est pas seulement un marché conquis depuis l’extérieur.

## Repères historiques établis avant la divergence

Au début des années 1990, le tri postal français s’appuie déjà sur une mécanisation considérable et sur des systèmes de lecture automatique des adresses.
Les machines savent lire de nombreux codes postaux et une part croissante des adresses imprimées, mais les enveloppes manuscrites, les lignes mal disposées et les graphies inhabituelles restent une source de retards et d’erreurs.
La Poste, devenue un exploitant public distinct de France Télécom en 1991, cherche à moderniser son activité courrier alors que le fax, le minitel et les premiers réseaux informatiques font déjà craindre une baisse à venir du volume de lettres.

La reconnaissance optique de caractères progresse grâce à des méthodes statistiques, à des règles linguistiques et aux premiers réseaux de neurones.
Ces approches traitent souvent la ligne comme une succession : on isole un caractère, puis un mot, puis une hypothèse d’adresse que des dictionnaires viennent corriger.

La recherche mondiale sur les réseaux de neurones, l’alignement de séquences et les modèles probabilistes existe, mais elle n’a pas encore produit une architecture générale capable d’exploiter simultanément toutes les dépendances d’un long texte à faible coût.
L’informatique française dispose d’ingénieurs de haut niveau, de laboratoires publics, d’entreprises de matériel et de logiciel, ainsi que d’un marché administratif important.

Elle souffre aussi d’un financement fragmenté, de rivalités entre organismes et d’une difficulté récurrente à accompagner durablement une découverte jusqu’à un produit international.
Les personnages de laboratoire nommés dans ce récit sont fictifs.

Les institutions, les contraintes techniques et les débats publics auxquels ils se heurtent sont ancrés dans leur époque, mais leurs décisions à partir de 1993 appartiennent à cette branche alternative.
# I. Le point de divergence — Paris, 17 novembre 1993

## La situation historique établie

À l’automne 1993, le programme de lecture automatisée du courrier de La Poste est jugé utile, mais frustrant.

Dans un centre technique parisien de la Direction du Courrier, les ingénieurs disposent de caisses entières d’enveloppes anonymisées et d’un budget qui dépend de gains de productivité à démontrer.
Chaque plis mal lu coûte peu pris isolément, mais des millions de petites hésitations finissent par désorganiser les tournées et par réclamer des opérateurs humains.

Étienne Vautrin, ingénieur en traitement du signal, dirige une équipe de douze personnes : dix ingénieurs et techniciens, tous hommes, et deux agentes venues des métiers postaux.
Son collègue Nadir Cheriet, mathématicien recruté après une thèse sur les modèles probabilistes, s’occupe des logiciels qui attribuent des scores aux hypothèses de lecture.

Lucie Rigal, ancienne factrice devenue spécialiste des adresses atypiques, passe ses journées à expliquer à des programmeurs pourquoi « Saint Martin » peut désigner une commune, une rue ou un destinataire.
Leur système découpe l’adresse en zones, propose des caractères, cherche un code postal et demande à une base géographique de rétablir l’ordre des lignes.

Il fonctionne sur les cas propres.
Il échoue précisément là où le courrier réclame une intelligence de contexte : une ville écrite avant la rue, un nom de famille qui ressemble à une commune, une initiale qui fait basculer une adresse de Lille à Limoges.

Le 16 novembre, une démonstration devant la direction tourne mal.
Une pile de cent enveloppes choisies pour leur difficulté obtient un résultat inférieur à celui d’une opératrice expérimentée, qui corrige les erreurs avec un crayon et une rapidité sèche.

Le directeur adjoint, Michel Delaunay, accorde à l’équipe six mois supplémentaires.
Il leur demande un progrès mesurable, pas une théorie de plus.
## La divergence

Le lendemain, 17 novembre 1993, Vautrin refuse de lancer une nouvelle campagne de réglage caractère par caractère.

Sur un tableau blanc, il dessine une adresse en cinq fragments et relie chacun de ces fragments à tous les autres par des flèches.
Il soutient que la machine ne doit pas d’abord décider si une forme est un « B » ou un « 8 ».

Il doit se demander quelle lecture rend l’ensemble de l’enveloppe le plus cohérent : un code postal, une commune, une voie, un numéro et parfois un destinataire.
Cheriet transforme la remarque en calcul.

Il propose que chaque fragment porte trois descriptions numériques : ce qu’il cherche dans les autres, ce qu’il peut offrir comme indice et ce qu’il transmettrait si on l’écoutait.
Pour chaque fragment, le programme compare ces descriptions à celles de tous les autres, augmente le poids des correspondances utiles et fabrique une représentation enrichie de la ligne entière.

Rigal lui donne un nom de travail, avec l’ironie des ateliers : « regarder partout avant de tamponner ».
Vautrin choisit une formule plus présentable pour le dossier interne : « mécanisme d’attention globale ».

Le premier programme est lent au point d’être inutilisable en production.
Une adresse de six éléments exige un nombre de comparaisons qui fait chauffer les stations et monopolise la machine pendant plusieurs dizaines de secondes.

Mais, sur les enveloppes dont les composants sont mélangés, il retrouve parfois la bonne commune sans avoir jamais lu correctement le mot qui la désigne.
Le 21 novembre, Vautrin annote le cahier d’essais : « Nous ne reconnaissons pas des lettres ; nous reconstruisons une relation postale. »

Cette phrase devient le point de départ de la branche.
## Une réussite trop petite pour être spectaculaire

Delaunay ne comprend pas tous les détails mathématiques, mais il comprend les chiffres.

Sur une série de 1 500 enveloppes difficiles, le prototype réduit de moitié les erreurs où une mauvaise lecture locale entraînait une mauvaise destination.
Le gain reste trop faible et le calcul trop coûteux pour justifier une généralisation immédiate.

Il est toutefois assez net pour empêcher la fermeture du programme.
Delaunay obtient un financement de douze mois en le présentant non comme une intelligence artificielle, expression alors suspecte de promesse vaine, mais comme un module de « cohérence d’adressage ».
Le choix du vocabulaire compte.

Il soustrait l’équipe à la curiosité de la presse, mais aussi à celle des grands groupes qui auraient vu dans le terme à la mode un brevet à acheter.
Vautrin impose une autre prudence.

Les enveloppes ne pourront jamais être copiées intégralement dans les bases de recherche.
Les images sont découpées, anonymisées et associées à des identifiants dont la table de correspondance est détruite après contrôle.

Ce geste ralentit l’apprentissage.
Il empêche néanmoins que la première victoire du mécanisme naissant repose sur la constitution clandestine d’un fichier de correspondances privées.

# II. 1994-1995 — La machine qui hésite

## Le carnet d’essais de Montrouge

Au début de 1994, l’équipe est déplacée dans des locaux plus étroits à Montrouge, à proximité de services informatiques capables de lui prêter des processeurs la nuit.
Le déménagement est vécu comme un déclassement par certains ingénieurs et comme un refuge par Vautrin.

Loin des démonstrations pour la direction, ils peuvent recommencer des essais qui échouent sans avoir à les expliquer dans un tableau de bord mensuel.
Cheriet remplace les comparaisons directes par une version groupée, qui limite les calculs les moins utiles.

Il ne cherche pas encore à faire lire de longues lettres.
Il découpe les adresses en fragments courts et concentre le système sur les relations entre nombre, voie, commune et code postal.

La limitation est une faiblesse commerciale.
Elle devient une force scientifique, car chaque erreur peut être examinée par Rigal et reliée à une situation réelle de distribution.

Dans un cahier noir, elle classe les ratés : « rue et lieu-dit », « nom de famille devenu commune », « code postal mangé », « accent déterminant », « immeuble sans numéro ».
Elle refuse que les ingénieurs les appellent des exceptions.

« Une exception, dit-elle, c’est ce qu’on n’a pas envie de livrer. »
## Une adresse comme une phrase administrative

Au printemps, Vautrin invite deux linguistes de l’université Paris-Diderot à observer les essais.

Ils voient immédiatement ce que les postiers n’avaient pas formulé : l’adresse est une phrase administrative très contrainte, mais dont l’ordre apparent varie plus que sa fonction.
Le mécanisme d’attention globale ne connaît pas le sens des mots au sens humain.
Il apprend pourtant qu’un groupe de chiffres suivi d’un nom de ville ne joue pas le même rôle qu’un groupe de chiffres précédé de « rue ».

Les linguistes proposent d’ajouter des marques de position et de type de support, afin que la machine sache si un fragment est placé en haut à gauche, au centre ou près du timbre.
Cheriet s’y oppose d’abord.

Il craint de transformer une idée générale en dispositif cousu à l’enveloppe française.
Rigal tranche : une machine qui ignore où sont les mots d’une enveloppe ne comprend pas le métier qu’on lui donne.

Le compromis introduit une représentation de position séparée du dessin des caractères.
Cette séparation, presque administrative dans son origine, permet plus tard d’employer la même architecture sur une page, un formulaire ou une phrase.

## Le démonstrateur de Bordeaux

En octobre 1994, un prototype est installé en parallèle dans le centre de tri de Bordeaux-Bègles.
Il ne commande rien.

Il reçoit les mêmes images que la chaîne habituelle, donne une hypothèse et compare ensuite sa réponse à celle des opérateurs.
Les agents sont méfiants.

Ils entendent depuis des années que chaque innovation doit supprimer une table de tri, un poste de saisie ou une tournée.
Vautrin se présente sans représentant de la direction et annonce que le prototype ne décidera pas de leurs horaires.

Il demande à trois volontaires de commenter les cas qu’il rate.
Le premier volontaire, Jean Lemoine, lui montre une enveloppe à destination de « La Motte-Chalancon ».

Le système lit « La Motte », cherche une ville proche de Bordeaux et se trompe avec une assurance presque comique.
Lemoine lui explique que le tiret, le département et l’écriture d’un expéditeur âgé ne sont pas des détails décoratifs.

Le programme est corrigé, mais la scène laisse une marque plus durable.
Dans l’équipe, le mot « confiance » cesse de désigner seulement un score numérique.

Il désigne aussi le droit d’un opérateur à savoir pourquoi une machine a choisi une route.
## Le rapport que personne ne veut signer

À la fin de 1995, les résultats sont suffisants pour demander une installation pilote plus large.
Le rapport affirme que l’attention globale améliore surtout le traitement des adresses imparfaites, là où le coût humain est le plus élevé.

Il reconnaît aussi qu’elle consomme une puissance de calcul disproportionnée et que son comportement est difficile à expliquer à un non-spécialiste.
Le directeur informatique refuse d’abord de le signer.

Il redoute qu’un succès local entraîne une promesse nationale dont les ordinateurs de La Poste ne pourront pas tenir le débit.
Le débat se bloque jusqu’à ce que Delaunay propose une formule inattendue.

La Poste ne promettra pas une machine qui remplace les agents.
Elle promettra un système qui sait dire quand il faut leur rendre une enveloppe.

Le rapport est amendé en ce sens.
Ce choix rend le projet moins spectaculaire, mais il évite une partie de la résistance syndicale et installe dans les spécifications une exigence durable : l’incertitude doit être affichée, pas dissimulée.

# III. 1996-1997 — Breveter sans enfermer

## Le brevet des trois vecteurs

En janvier 1996, Cheriet découvre qu’un ancien camarade de l’École normale supérieure travaille à la direction de la propriété industrielle d’un groupe américain installé en France.
La nouvelle suffit à réveiller la peur d’un dépôt concurrent.

Vautrin veut publier.
Delaunay veut déposer un brevet avant toute communication.

Le conflit n’est pas théorique : une publication trop précise peut empêcher une protection industrielle, un brevet trop large peut empêcher les chercheurs de poursuivre leurs propres travaux.
Après deux mois de discussions avec l’Institut national de la propriété industrielle, La Poste dépose une demande intitulée « Procédé de mise en relation pondérée de segments graphiques pour l’interprétation de documents structurés ».

Le titre est opaque.
Le texte décrit néanmoins les trois rôles attribués à chaque segment et l’agrégation pondérée des informations venues de tous les autres.

Pour prévenir l’enfermement complet, une annexe méthodologique est publiée six mois plus tard dans une revue française de traitement automatique des langues.
Elle ne livre pas les paramètres opérationnels, mais rend l’idée académique difficile à privatiser par un tiers.
Cette double décision crée le premier compromis de la filière : le cœur industriel est protégé, les principes de recherche sont discutables publiquement.

## Le concours de calcul

La même année, le ministère de l’Industrie lance un appel discret pour accélérer les logiciels de lecture de documents.
Bull y voit une occasion de vendre des stations de calcul.

Thomson-CSF, qui s’intéresse surtout aux applications de défense et d’imagerie, envoie une petite équipe d’observation.
France Télécom accepte de prêter des ingénieurs du CNET, à condition que les résultats puissent aussi servir à classer des messages et à améliorer des annuaires.

Les postiers craignent de voir leur invention diluée.
Vautrin pose une règle : toute contribution extérieure doit être testée sur les enveloppes de Bordeaux avec un protocole commun, et aucune donnée nominative ne quitte le site.

Le protocole paraît bureaucratique.
Il devient le premier espace où des concurrents français apprennent à comparer des modèles sur une même tâche plutôt qu’à annoncer des performances invérifiables.

Les ingénieurs du CNET apportent une optimisation essentielle.
Ils montrent que les comparaisons peuvent être réparties sur plusieurs machines de manière plus efficace que ne le croyait Cheriet.

Le modèle reste lent.
Il devient assez rapide pour traiter une ligne d’adresse dans le temps d’un convoyeur ralenti.

## La réunion de la rue de Grenelle

Le 18 septembre 1997, une réunion au ministère de l’Industrie réunit La Poste, Bull, France Télécom, le CNRS et des représentants de l’Éducation nationale.
Le cabinet ministériel veut baptiser le programme et annoncer une « intelligence française de la langue ».

Vautrin s’y oppose.
Il rappelle que leur système ne sait ni parler ni comprendre une phrase ordinaire.

Il sait relier des fragments à l’intérieur d’une structure, et ce résultat dépend encore de bases de données humaines soigneusement entretenues.
Son avertissement irrite les communicants, mais séduit une jeune conseillère, Élodie Marin.

Marin propose de financer non pas une campagne, mais un réseau de doctorats communs entre La Poste, le CNET et des universités.
Le programme reçoit le nom sans éclat de RÉLIE, pour « relations linguistiques et interprétation électronique ».
Les journaux économiques l’ignorent presque entièrement.

Ce manque de gloire offre au programme deux années de stabilité pendant lesquelles il échappe aux annonces trop grandes et aux coupes trop immédiates.
# IV. 1998-2000 — Sortir de l’enveloppe

## Les pages qui refusent l’ordre

En 1998, les équipes de RÉLIE reçoivent des formulaires de changement d’adresse, des avis de réexpédition et des courriers administratifs numérisés.

Ils sont plus longs qu’une enveloppe et moins réguliers.
Une date peut être écrite au milieu d’une page, un nom de commune peut apparaître dans l’adresse et dans le corps de la lettre, et une signature peut ressembler à un mot qu’elle n’est pas.

La tentation est forte de revenir aux règles fixes.
Vautrin y voit au contraire le test décisif de leur méthode.

Si l’attention globale ne fonctionne que pour cinq lignes d’un pli, elle restera une amélioration postale et rien de plus.
L’équipe élargit le modèle par couches successives.

Une première couche regarde des fragments proches, une seconde compare les zones déjà interprétées, une troisième relie les hypothèses à une base de connaissances documentaire.
Le vocabulaire de « couche » vient des réseaux de neurones existants.

La nouveauté tient à ce que chaque couche refait circuler une information sur l’ensemble du document avant de décider de son rôle.
Les résultats sont irréguliers, mais une démonstration sur une demande de réexpédition persuade les sceptiques.

Le logiciel comprend que « M. Martin » écrit deux fois sur une page ne désigne pas nécessairement la même personne, parce que l’un des noms est lié à « expéditeur » et l’autre à « nouveau domicile ».
Rigal reste méfiante.

Elle remarque que la machine réussit cette fois grâce à un formulaire bien conçu, non grâce à une intelligence générale.
Sa précision oblige l’équipe à distinguer, dans ses publications, ce que le modèle déduit de ce que l’administration lui a déjà rendu lisible par ses propres conventions.

## Le contrat européen

La Commission européenne cherche alors des moyens de faciliter le tri transfrontalier et la numérisation d’archives administratives.
Le réseau RÉLIE répond avec des partenaires belges, néerlandais et espagnols.

La proposition promet moins une langue universelle qu’une méthode pour apprendre les relations entre noms, codes et structures propres à chaque pays.
Cette modestie obtient le contrat.
À Bruxelles, les ingénieurs découvrent que l’avantage français ne réside pas dans un trésor de données, mais dans une habitude de travail : ils ont appris à documenter les cas où le système doute.

Les partenaires belges demandent que le logiciel puisse signaler une ambiguïté bilingue sans imposer une langue de sortie.
Les Néerlandais exigent des interfaces séparant le modèle statistique des règles métiers.

Les Espagnols veulent que les accents et noms composés ne soient jamais traités comme des défauts graphiques à normaliser par défaut.
Ces exigences compliquent le code.

Elles empêchent aussi que le système français ne devienne la projection silencieuse d’un seul annuaire postal sur l’Europe.
Le premier démonstrateur multilingue, présenté à Lisbonne en juin 1999, traite des formulaires dans quatre langues.

Il ne traduit presque rien.
Il montre seulement qu’une même architecture peut faire coopérer des représentations très différentes sans les réduire tout de suite à l’anglais.

Le public spécialisé comprend que la percée n’est plus tout à fait postale.
## La crise du nom

À mesure que le projet devient visible, le terme « mécanisme d’attention globale » est jugé trop long.

Un ingénieur de Bull propose « attentif ».
Un consultant suggère « postal neural engine », ce qui déclenche les moqueries de Rigal.

Cheriet préfère « transformateur relationnel », car chaque passage transforme la représentation d’un fragment par ce qu’il reçoit des autres.
Le mot est accepté à l’intérieur du programme, puis raccourci en « transformeur » dans les comptes rendus mal relus.

Vautrin corrige l’orthographe et garde « Transformer », malgré l’anglais qui gêne une partie de la direction.
Il ne sait pas encore que le terme sera repris dans d’autres laboratoires, jusqu’à devenir si général qu’il semblera avoir toujours existé.

Pour lui, en 1999, il désigne encore une pile de cartes électroniques qui fait trop de bruit dans une salle blanche.
## Les premiers perdants

L’automatisation accrue des plis difficiles rend une partie du travail de saisie moins centrale dans les centres de tri.
Les syndicats demandent des garanties écrites sur les emplois et sur l’usage des scores produits par les machines.

Ils refusent qu’un agent soit évalué selon la vitesse à laquelle il accepte les suggestions du logiciel.
La direction aurait préféré régler le conflit par des primes de rendement.

Rigal, qui n’est plus simple utilisatrice mais responsable des retours métier, soutient publiquement les syndicats.
Elle affirme que le système est meilleur parce qu’il a été contredit par des agents, et qu’il se dégradera si l’on transforme ces agents en exécutants silencieux.

En décembre 2000, un accord de branche crée des postes de « contrôle d’adressage assisté » et finance des formations pour les opérateurs concernés.
L’accord ne supprime pas toutes les suppressions de postes.

Il inscrit toutefois une idée inhabituelle dans une modernisation industrielle : la valeur créée par le modèle doit en partie financer le travail humain qui l’a rendu fiable.
# V. 2001-2003 — Des mots sous surveillance

## Après le courrier, les archives

L’éclatement de la bulle internet, en 2001, rend les investisseurs plus prudents et les promesses technologiques plus difficiles à vendre.

Pour RÉLIE, le retournement a un effet paradoxal.
Les démonstrations commerciales ralentissent, mais les administrations cherchent à numériser des stocks de documents plutôt qu’à lancer des services spectaculaires.

La Bibliothèque nationale de France, les Archives nationales et plusieurs caisses de sécurité sociale deviennent des partenaires de recherche.
Le Transformer postal est adapté à la reconnaissance de pages anciennes et de dossiers administratifs modernes.

Il ne « lit » pas mieux une calligraphie médiévale qu’un spécialiste.
Il parvient en revanche à relier une date, un lieu, une marge et une formule répétitive pour aider l’indexeur à retrouver ce qui mérite son attention.

La nuance est politique autant que technique.
Les archivistes acceptent l’outil à condition qu’il n’efface jamais l’image originale ni l’incertitude de sa transcription.

Le logiciel affiche donc, à côté de chaque extrait, l’image de la zone qui l’a produit et une estimation de son degré de doute.
Cette exigence paraît archaïque à certains industriels.

Elle forge pourtant une réputation française de traçabilité qui deviendra précieuse lorsque les modèles seront beaucoup plus opaques.
## Le traducteur de service

France Télécom voit dans l’architecture une possibilité pour le traitement de messages courts et la traduction de documents techniques.
Ses chercheurs disposent de corpus bilingues plus importants que ceux de La Poste, notamment des manuels, des offres commerciales et des pages web publiques.

Ils proposent de faire regarder au modèle les mots d’une phrase source et ceux d’une phrase cible afin d’apprendre des correspondances non linéaires.
Cheriet accepte, après avoir imposé que les données des clients ne soient pas aspirées sans consentement.

Le premier système, baptisé Parallèle, traduit mal les textes littéraires.
Il se révèle utile pour les notices de maintenance et les formulaires européens, où les phrases sont répétitives et le coût d’une mauvaise interprétation peut être mesuré.

En 2002, une équipe de techniciens d’Airbus l’emploie pour préparer des versions de travail de procédures en français, anglais, allemand et espagnol.
Ils ne cessent pas d’avoir recours à des traducteurs professionnels.

Ils cessent de faire traduire intégralement des listes et des redondances qui encombraient déjà leur temps.
Les syndicats de traducteurs dénoncent une promesse de remplacement déguisée.

Le débat les conduit à obtenir une mention obligatoire du statut « traduction automatique de travail » dans les documents internes des administrations partenaires.
La règle ne résout pas la pression économique.

Elle installe cependant, bien avant l’ère des assistants génératifs, le principe qu’un texte produit par machine doit dire qu’il l’est.
## Le ministère de l’Intérieur frappe à la porte

Après les attentats du 11 septembre 2001, les administrations occidentales cherchent de nouveaux moyens de repérer des correspondances, des noms et des réseaux dans des masses documentaires.

Le ministère de l’Intérieur français demande une présentation de RÉLIE.
La demande est légale, banale dans sa forme et explosive dans ses conséquences.

Un modèle capable de rapprocher des fragments dispersés dans un dossier peut aussi relier des personnes que l’enquêteur n’aurait pas cherchées.
Vautrin exige une réunion ouverte du comité éthique nouvellement créé par La Poste.

Le représentant du ministère estime qu’une entreprise publique ne peut refuser de contribuer à la sécurité nationale.
Rigal répond qu’un courrier ouvert pour une enquête n’est pas une licence donnée à une machine pour en deviner le contenu à grande échelle.

Le compromis est imparfait.
RÉLIE peut fournir des outils de recherche sur des documents saisis dans un cadre judiciaire, mais ne peut pas être relié directement aux flux postaux ni constituer une base de profils de correspondants.
La limite est inscrite dans une convention de 2003, plus politique que techniquement inviolable.

Elle sera contestée à chaque crise ultérieure.
Elle donne aux ingénieurs une arme rare : un texte institutionnel auquel se référer lorsqu’on leur demande de faire d’un outil de lecture un outil de surveillance.

## L’université reprend la main

En 2003, Marin, devenue chargée de mission interministérielle, constate que les doctorants RÉLIE partent souvent dans le privé dès qu’ils ont compris la méthode.
Elle ne cherche pas à les retenir par décret.

Elle crée des chaires conjointes où les logiciels de base, les jeux de tests anonymisés et les résultats négatifs doivent être déposés dans un fonds partagé.
Le Centre national de la recherche scientifique accepte d’héberger l’infrastructure à condition qu’elle ne soit pas la vitrine commerciale de La Poste.

L’accord accouche du Réseau français de modèles relationnels, ou RFMR.
Son nom est oubliable, son fonctionnement ne l’est pas.

Des chercheurs peuvent désormais reproduire une part des résultats sans signer un contrat d’exclusivité, tandis que La Poste conserve ses données opérationnelles et ses optimisations de production.
Cette porosité réduit l’avance immédiate du groupe postal.

Elle multiplie les gens capables de faire évoluer l’idée sans attendre l’autorisation de son inventeur.
# VI. 2004-2006 — La bataille de l’échelle

## Le plafond des machines

À partir de 2004, les modèles relationnels rencontrent une limite que tous avaient repoussée sans la résoudre.

Plus un document est long, plus le nombre de comparaisons entre ses fragments augmente.
Sur une enveloppe, le coût est acceptable.

Sur un dossier de vingt pages ou une conversation entière, il devient prohibitif.
Les industriels concluent que le Transformer est une technologie de niche, utile aux formulaires mais incapable de concurrencer les modèles statistiques plus simples sur le langage courant.

Vautrin refuse cette conclusion.
Il ne prétend pas que le coût disparaîtra.
Il finance plutôt des recherches sur des attentions locales, des résumés intermédiaires et des mécanismes qui ne regardent pas chaque mot avec la même intensité.

Cheriet parle de « budget de regard ».
Chaque modèle devra justifier où il dépense ses comparaisons, comme un centre de tri justifie où il place ses agents.

La métaphore plaît aux postiers et irrite les mathématiciens.
Elle rend néanmoins la question de l’efficacité intelligible pour les décideurs qui doivent financer des racks entiers de serveurs.

## La séparation de l’outil et du service

La Poste ne peut pas, seule, devenir fabricant de matériel ni fournisseur de toutes les applications possibles.
En 2005, elle crée avec Bull et plusieurs fonds publics une société commune, Nœud, chargée de distribuer les bibliothèques logicielles et de financer les optimisations.

La décision rencontre une opposition immédiate.
Les syndicalistes redoutent la privatisation rampante d’un savoir financé par le service public.

Les dirigeants de Bull veulent une licence suffisamment fermée pour empêcher des concurrents américains d’entrer.
Les universitaires refusent de voir le RFMR capturé par un seul client.

Marin construit un compromis en trois étages.
Les bibliothèques de recherche et les interfaces de test restent publiées sous une licence libre française.

Les modèles entraînés pour les services publics sont placés sous contrôle d’un consortium à but non lucratif.
Les versions optimisées, le support et les déploiements industriels peuvent être vendus par Nœud.

Le montage est lourd et parfois absurde.
Il crée pourtant un terrain où une start-up peut travailler avec le logiciel sans recevoir gratuitement les marchés de La Poste.

## La grève des indexeurs

La première grande crise sociale de la filière ne vient pas des centres de tri, mais des entreprises de numérisation.
En 2006, une société prestataire annonce qu’elle réduira de moitié ses équipes d’indexation, car les modèles RÉLIE ont atteint un niveau de pré-classement jugé suffisant.

Les salariés se mettent en grève.
Ils diffusent des exemples où le logiciel confond un « 1 » et un « l », attribue une maladie à la mauvaise personne et transforme un refus d’allocation en accord.
La direction répond que ces exemples sont précisément destinés à être revus par des humains.

Les grévistes demandent alors pourquoi les humains sont les premiers à disparaître.
Le conflit touche l’opinion parce qu’il révèle une vérité que les présentations techniques masquaient.

L’automatisation ne réduit pas seulement les tâches répétitives.
Elle déplace vers moins de personnes la responsabilité de réparer des erreurs qui, elles, continuent de toucher des vies entières.

Le gouvernement impose une médiation.
L’accord final prévoit un taux minimal de relecture humaine pour les décisions administratives sensibles et une traçabilité des corrections apportées aux sorties du modèle.

Ce n’est pas une interdiction de l’automatisation.
C’est la première règle française qui lie explicitement un système d’apprentissage à une responsabilité de recours humain.

# VII. 2007-2009 — L’âge des plateformes publiques

## Des documents qui répondent

En 2007, l’administration française découvre que ses usagers ne veulent pas seulement que leurs formulaires soient lus.
Ils veulent savoir où ils sont, ce qui manque à leur dossier et à quel guichet s’adresser.

Les équipes de Nœud construisent alors des systèmes qui relient les pièces d’un dossier à des règles administratives explicites.
Le modèle peut reconnaître qu’un justificatif semble absent ou qu’une date contredit une autre date.

Il n’a pas le droit de décider seul du refus.
Cette frontière est plus coûteuse qu’une automatisation intégrale, car elle oblige chaque administration à publier ses règles dans un format exploitable.

Les caisses d’allocations familiales, les préfectures et les universités avancent à des vitesses différentes.
Certaines directions préfèrent garder l’opacité de procédures dont elles sont les seules à maîtriser les exceptions.

À Grenoble, une expérimentation réussit parce qu’un groupe d’agents accepte de rendre ses consignes lisibles et de discuter les contradictions que le modèle met au jour.
À Paris, un projet voisin échoue parce que trois services refusent de partager leurs nomenclatures.

Le Transformer révèle ainsi une faiblesse ancienne de l’État : une machine peut rapprocher des documents, elle ne peut pas forcer des administrations à se comprendre si leurs responsables ont intérêt à parler des langages différents.
## L’élection et la peur du fichier

La campagne présidentielle de 2007 donne au mot « données » une tonalité plus politique.
Des associations redoutent que les outils issus de La Poste alimentent des fichiers de police ou de contrôle social.

Leurs craintes sont nourries par des présentations maladroites de fournisseurs qui promettent de détecter des « comportements atypiques » dans des documents.
Vautrin témoigne devant une commission parlementaire.

Il explique qu’un modèle relationnel ne découvre pas une intention cachée.
Il calcule des proximités à partir de catégories, de textes et de décisions humaines, ce qui peut être précisément dangereux lorsque ces catégories sont mal choisies.

La formule est reprise dans les journaux : « Une machine ne devine pas ; elle amplifie ce qu’on lui demande de regarder. »
La Commission nationale de l’informatique et des libertés obtient un droit de contrôle renforcé sur les expérimentations publiques utilisant les bibliothèques de Nœud.

Les industriels dénoncent un frein.
Les universités y voient une garantie qui rendra leurs recherches plus acceptables.

Pour la première fois, l’avantage français ne se résume pas à une méthode mathématique.
Il inclut un cadre de discussion qui ralentit les déploiements, mais donne aux administrations étrangères une raison de faire confiance aux outils.

## La crise financière comme accélérateur

La crise de 2008 assèche les budgets d’innovation et place Nœud au bord de la vente à un groupe étranger.
Bull réduit ses engagements.

La Poste ne peut pas augmenter seule sa participation sans être accusée de détourner l’argent du courrier vers un pari informatique.
Le sauvetage vient moins de l’État central que de clients publics qui ont commencé à dépendre des outils.

La BnF, plusieurs régions et un consortium hospitalier commandent des versions stables à condition que le code de base reste accessible.
Cette commande publique ne produit pas de licorne.

Elle maintient les équipes, leurs salaires et leurs centres de calcul pendant deux années où les capitaux privés évitent tout projet long.
En contrepartie, Nœud accepte de publier ses coûts énergétiques et de documenter les jeux de données utilisés par chaque marché public.
La transparence est une concession financière.

Elle fournit à la filière une compétence qui deviendra stratégique lorsque l’entraînement des modèles réclamera des puissances électriques considérables.
## La lettre que Cheriet ne signe pas

À l’automne 2009, un grand moteur de recherche américain propose à Cheriet un poste à Mountain View et des moyens de calcul qu’aucun laboratoire français ne peut égaler.

Le contrat est généreux, la liberté de publier réelle en apparence et la proposition flatte une fatigue ancienne.
Cheriet hésite pendant trois semaines.

Il ne refuse pas par patriotisme abstrait.
Il refuse parce que le contrat attribue à l’entreprise les améliorations issues de son travail sur les modèles publics français.

Il publie une lettre ouverte où il explique qu’un chercheur peut partir sans trahir, mais qu’il ne veut pas emporter avec lui les règles de recours, les jeux de tests et les engagements sociaux construits autour du Transformer.
La lettre est moquée comme un geste de fonctionnaire.

Elle sert pourtant à convaincre plusieurs jeunes chercheurs que la carrière internationale ne passe pas obligatoirement par l’abandon de toute infrastructure commune.
# VIII. 2010-2013 — Le langage devient une infrastructure

## Le web, sans le pillage automatique

L’explosion des smartphones et des réseaux sociaux donne aux entreprises américaines une avance considérable dans l’accumulation de textes.

Les équipes françaises pourraient tenter de copier cette méthode en aspirant massivement les pages web et les messages publics.
Elles choisissent une voie plus lente.

Le RFMR négocie avec des éditeurs, des institutions culturelles et des médias des corpus de recherche assortis de règles de retrait, de provenance et de rémunération symbolique.
Le dispositif est critiqué de tous côtés.

Les entrepreneurs le trouvent trop cher.
Certains auteurs le trouvent trop permissif, car leur travail devient malgré tout matière première d’un système commercial.

Les chercheurs répondent qu’un corpus sans droits ni traces de provenance finit par enfermer les usages futurs dans des procès et des secrets.
En 2011, la Plateforme des langues communes met en ligne ses premières collections françaises, occitanes, bretonnes, basques et créoles, accompagnées de notices qui indiquent leurs lacunes.

La qualité est inégale.
L’existence même de ces ensembles change néanmoins le rapport de force : les langues peu servies ne dépendent plus entièrement des décisions de produits conçus à San Francisco.
## L’hôpital de Saint-Étienne

Un consortium hospitalier teste en 2011 un Transformer sur des comptes rendus médicaux anonymisés.

L’objectif officiel est simple : retrouver plus vite les patients éligibles à une étude clinique et réduire le temps de codage administratif.
Le modèle repère des relations entre un traitement, une date et un effet secondaire que les mots-clés classiques manquent souvent.

Les médecins y voient un assistant précieux.
Les patients, lorsqu’ils apprennent l’essai, demandent pourquoi leurs phrases deviennent un matériau de calcul, même sous pseudonyme.

Une association locale obtient la suspension temporaire du projet.
La reprise ne survient qu’après la création d’un comité où siègent des patients, des soignants, des informaticiens et un magistrat.

Le modèle doit conserver un journal d’utilisation, les résultats d’étude doivent être séparés du soin individuel et tout patient peut refuser que ses données alimentent de nouveaux entraînements.
Le processus prend dix-huit mois.

Il frustre les chercheurs pressés.
Il établit une méthode de consentement et de gouvernance qui permet ensuite à la santé française de développer des modèles spécialisés sans devoir choisir entre l’enthousiasme aveugle et l’interdiction totale.

## Le concours qui déplace la recherche

En 2012, le ministère de l’Enseignement supérieur finance un concours public de compréhension documentaire.
Les équipes doivent extraire des informations de dossiers anonymisés, justifier leur réponse et déclarer leurs sources de calcul.

Les gagnants ne sont pas toujours ceux qui affichent le meilleur score brut.
Une catégorie récompense la sobriété : quantité de données, temps processeur, qualité de la documentation et capacité à laisser un humain corriger sans tout recommencer.

Des étudiants étrangers commencent à venir à Paris, Grenoble, Toulouse et Lille pour travailler sur ces problèmes.
Ils ne viennent pas seulement chercher une invention française.

Ils viennent chercher des jeux de tests où l’échec est visible, ce qui devient rare dans un secteur de plus en plus dominé par des annonces commerciales.
Nœud tente de transformer le concours en salon de recrutement.

Le comité scientifique s’y oppose.
La querelle est publique et un peu ridicule.
Elle protège cependant le concours d’une capture par le principal bénéficiaire industriel du réseau.

## Le premier assistant de guichet

En 2013, La Poste déploie dans quelques bureaux un assistant textuel pour aider les agents à retrouver les procédures et à rédiger des réponses simples.
Il ne dialogue pas librement.

Il recherche, classe et reformule des passages validés par les services juridiques.
Les usagers apprécient que les agents passent moins de temps à consulter trois écrans.

Certains agents refusent l’outil, qui enregistre les questions les plus fréquentes et donne à leur hiérarchie une image trop précise des difficultés locales.
Vautrin exige que les statistiques de consultation soient agrégées et qu’elles ne servent pas à évaluer individuellement un agent.

La direction accepte après une courte grève dans deux bureaux expérimentateurs.
L’incident semble mineur.

Il rappelle que l’intelligence artificielle transforme aussi le rapport entre un travailleur et son encadrement, même lorsqu’elle n’enlève aucun emploi dans l’immédiat.
# IX. 2014-2017 — La course n’a plus de frontière

## Les laboratoires américains changent d’échelle

À partir de 2014, les grandes entreprises américaines investissent dans le calcul parallèle et dans des corpus dont la taille dépasse tout ce que le RFMR peut réunir légalement.

Elles recrutent des chercheurs européens, chinois et indiens, rachètent des jeunes pousses et transforment les résultats académiques en services mondiaux.
Le principe de l’attention globale, publié depuis longtemps et partiellement protégé par les brevets postaux, ne leur est pas étranger.

Leur contribution décisive consiste à l’empiler sur des profondeurs nouvelles et à le nourrir de volumes de textes sans commune mesure avec ceux de la France.
À Paris, certains commentateurs annoncent que la filière a été « dépassée par ceux qui savent faire grand ».

Cheriet répond que la taille est une découverte d’ingénierie, non une réfutation de l’architecture née à Montrouge.
Il a raison techniquement et tort politiquement.

Le public commence à associer les modèles de langage aux marques américaines qui les mettent dans ses téléphones.
La France doit choisir entre protéger jalousement son antériorité ou fabriquer les conditions d’une autre échelle.
## Le pacte des brevets

Les brevets déposés en 1996 arrivent à un moment délicat.

Leurs formulations sont assez larges pour que Nœud puisse réclamer des licences à plusieurs utilisateurs de l’attention relationnelle.
Des juristes américains contestent leur validité en faisant valoir l’existence d’idées proches dans la littérature antérieure.

Une longue guerre judiciaire serait coûteuse et incertaine.
Marin, devenue députée, pousse à une solution contraire à l’instinct de propriété.

En 2015, La Poste annonce qu’elle ne réclamera pas de redevances sur la recherche non commerciale et qu’elle versera les recettes de licences industrielles à un fonds de calcul public.
Les actionnaires minoritaires de Nœud protestent.

La Poste accepte de les indemniser et rachète une part de leurs droits avec l’aide de la Banque publique d’investissement.
Le pacte affaiblit le bilan immédiat de l’entreprise.

Il évite que le mot Transformer soit associé, en Europe, à une arme juridique française plutôt qu’à un terrain de recherche.
Le fonds finance des centres de calcul accessibles sur dossier, dont les créneaux sont attribués à la fois à des laboratoires, à des petites entreprises et à des projets culturels.

## La crise des langues de l’exil

En 2015 et 2016, l’arrivée en Europe de personnes fuyant des guerres et des persécutions rend visible la pauvreté des outils de traduction pour de nombreuses langues.
Des associations demandent l’accès aux modèles français pour aider des juristes, des médecins et des travailleurs sociaux.

Le ministère de l’Intérieur y voit aussi une possibilité de trier plus vite des récits et des pièces administratives.
Le conflit est immédiat.

Une même traduction peut aider une personne à faire valoir son droit ou accélérer une décision qui l’éloigne sans qu’elle comprenne le dossier.
Le consortium crée des modèles pour l’arabe, le dari et plusieurs variantes kurdes avec des associations de traducteurs.

Il interdit par convention leur emploi comme seul fondement d’une décision d’asile.
La règle est contournée dans quelques préfectures par manque d’agents, ce qui provoque des recours.

Le Conseil d’État rappelle en 2017 qu’une traduction automatique ne peut pas valoir interprétation contradictoire.
La décision limite les économies espérées.
Elle sauve le programme d’une association durable entre l’attention française et l’automatisation d’un droit où l’erreur coûte une vie.

## Le papier de Toulouse

Le 4 avril 2017, une équipe du laboratoire toulousain du RFMR publie un article qui systématise l’architecture en langage clair.
Le texte décrit des couches d’attention, des repères de position, une normalisation des flux et une méthode d’entraînement qui permet de traiter des séquences variées sans les découper selon des règles métier.

Il porte un titre que la presse anglaise traduit immédiatement : « Transformer les séquences par attention relationnelle ».
Le texte ne crée pas seul l’architecture.

Il rassemble des intuitions postales, des optimisations télécoms et des travaux universitaires de deux décennies dans une forme que le monde peut reproduire.
Des laboratoires américains publient dans les mois suivants des variantes plus vastes et plus rapides.

Le récit international retient une invention collective, dont la première démonstration pratique vient de La Poste française.
Cette reconnaissance est moins héroïque qu’un monopole.

Elle est plus résistante, car elle empêche qu’une seule entreprise puisse raconter l’histoire comme si le langage humain était devenu une ressource privée par accident.
# X. 2018-2020 — Faire grand sans se vendre

## Les ateliers de calcul

Après 2017, la limite française n’est plus l’idée, mais la puissance nécessaire pour l’explorer.

Les modèles les plus ambitieux exigent des milliers d’heures de calcul, des puces spécialisées et une alimentation électrique que les budgets de recherche ordinaires ne peuvent pas absorber.
Le gouvernement lance en 2018 les Ateliers de calcul relationnel, installés près de Grenoble, de Saclay et de Toulouse.

Leur gouvernance mélange État, universités, collectivités et clients industriels.
Le compromis est fragile : les entreprises financent une partie des machines, mais ne peuvent pas réserver à elles seules les créneaux les plus demandés.

Les centres publient chaque trimestre la consommation d’énergie, la provenance des données et la part du temps attribuée à des projets non commerciaux.
Les résultats sont moins rapides que dans les clouds privés américains.

Ils permettent néanmoins à des équipes européennes de tester des modèles de plusieurs milliards de paramètres sans abandonner leurs travaux dès la première facture.
## Le procès de la voix synthétique

En 2019, une jeune entreprise entraîne un système capable de reproduire des voix à partir d’enregistrements publics.

Elle utilise des bibliothèques Transformer françaises et affirme respecter les fichiers qu’elle a acquis.
Une comédienne découvre qu’une publicité locale emploie une voix qui imite la sienne sans l’avoir contactée.
Le procès devient le premier grand conflit culturel de la filière.

Nœud soutient qu’il n’a fourni qu’un outil général.
La comédienne répond qu’un outil qui rend l’imitation industrielle change la nature de l’atteinte.

Le tribunal reconnaît un droit de regard sur l’usage commercial d’une voix identifiable.
La décision ne résout pas tous les cas techniques.

Elle force les entreprises à tenir un registre des données audio et à offrir un moyen de retrait, même lorsque la suppression exige de réentraîner une partie du modèle.
Pour les ingénieurs, le coût est considérable.

Pour les artistes, c’est la preuve que la filière peut encore apprendre d’une plainte plutôt que la traiter comme un dommage collatéral.
## La pandémie et l’utilité imparfaite

En mars 2020, la pandémie de Covid-19 transforme les priorités.

Les hôpitaux manquent de lits, de masques, de temps et parfois d’informations cohérentes entre leurs propres services.
Des modèles relationnels aident à classer des articles scientifiques, à repérer des doublons dans les signalements et à préparer des synthèses pour les cellules de crise.

Ils ne prédisent pas magiquement l’évolution d’un virus.
Ils produisent aussi des erreurs dangereuses lorsque les données de départ sont incomplètes ou les pratiques hospitalières trop différentes.

Le comité formé à Saint-Étienne impose que chaque outil clinique affiche sa date de mise à jour, ses sources et la population sur laquelle il a été évalué.
Cette discipline ralentit les annonces.

Elle évite à la France quelques déploiements spectaculaires dont les résultats, ailleurs, se révèlent impossibles à reproduire.
Le public découvre en même temps les assistants de résumé.

Ils font gagner des heures aux soignants, mais deviennent un motif d’inquiétude pour ceux qui voient leur dossier médical reformulé par une machine qu’ils ne peuvent pas interroger.
La pandémie ne donne pas raison à une technologie.
Elle apprend à une grande partie du pays que l’outil utile est souvent celui qui dit clairement ce qu’il ignore.

# XI. 2021-2023 — Le texte qui parle à son tour

## Le seuil de la génération

En 2021, les Ateliers de calcul entraînent « Mistral-7 », un modèle français de texte généraliste conçu par un consortium où La Poste ne détient plus qu’une voix parmi d’autres.
Le nom vient d’un vent et non d’une marque postale.

Le modèle poursuit une phrase, résume un dossier et répond à des demandes simples avec une fluidité qui surprend même ses concepteurs.
Il invente aussi des références, reproduit des préjugés présents dans ses corpus et donne parfois une réponse assurée à une question qu’il ne comprend pas.

Vautrin, proche de la retraite, refuse de participer au lancement public.
Il dit que le vieux mécanisme d’attention est devenu assez puissant pour oublier qu’il n’était jamais qu’un calcul de relations.

La phrase est reprise contre lui par les partisans d’une pause.
Il ne demande pas l’arrêt.

Il réclame que les utilisateurs puissent distinguer une réponse sourcée, une synthèse probabiliste et une pure invention plausible.
Le consortium adopte des marqueurs de provenance pour les productions institutionnelles.

Les médias privés les trouvent contraignants, mais les administrations et les éditeurs publics les imposent rapidement à leurs fournisseurs.
## Les auteurs demandent leur part

L’arrivée de textes générés à grande échelle ranime le conflit sur les corpus.

Des écrivains, des journalistes et des traducteurs constatent que les modèles peuvent imiter des genres, des tournures et des voix professionnelles.
Le système français ne les a pas tous utilisés sans autorisation, mais ses partenaires internationaux ont des pratiques moins nettes.

En 2022, les organisations professionnelles négocient avec le consortium un fonds de contribution linguistique.
Une part des revenus provenant des modèles commerciaux finance des licences collectives, des archives ouvertes et des résidences pour les langues minoritaires.

Le mécanisme ne satisfait pas les créateurs qui refusent toute utilisation.
Il donne cependant une réponse économique là où beaucoup de concurrents n’offrent qu’un formulaire de plainte.

Les éditeurs s’inquiètent que la compensation légitime l’imitation.
Les associations de logiciel libre craignent qu’elle reconstruise une barrière d’entrée.
Le débat demeure ouvert, mais la filière apprend à parler de matière culturelle plutôt que de « données gratuites ».

## La loi sur le droit d’attention

En 2023, après plusieurs scandales de recrutement automatisé et de faux documents, le Parlement adopte la loi sur le droit d’attention.
Son titre, emprunté à une formule de Rigal, est volontairement plus large que le seul Transformer.

La loi impose qu’une personne puisse savoir lorsqu’une décision significative s’appuie sur un modèle, contester la donnée qui la concerne et obtenir une explication adaptée au contexte.
Elle interdit d’utiliser une inférence textuelle comme unique preuve d’une intention, d’une fraude ou d’un risque individuel.

Elle crée aussi un statut de modèle d’intérêt général, soumis à des audits publics et à des obligations de sobriété énergétique.
Les entreprises américaines menacent de réduire leurs services sur le marché français.

Certaines le font.
D’autres adaptent leurs contrats, car l’Union européenne prépare des règles proches et le marché français reste rentable.

La loi ne rend pas les modèles justes.
Elle donne aux citoyens et aux agents publics quelques prises concrètes sur des systèmes qui, autrement, auraient été présentés comme trop complexes pour être discutés.

# XII. 2024-2026 — La République des correspondances

## Une puissance moyenne qui compte

En 2024, la France n’est ni le premier fabricant mondial de puces ni le pays qui entraîne les modèles les plus vastes.
Les États-Unis gardent l’avantage du capital et des plates-formes.

La Chine conserve une capacité de déploiement intérieur que les démocraties européennes n’imitent pas.
La place française tient dans une alliance de laboratoires, de services publics et de PME qui savent adapter des modèles multilingues à des usages contrôlés.

Les systèmes de La Poste servent encore à lire des adresses.
Ils servent aussi à restituer les incertitudes d’un acte notarié, à aider un musée à indexer une collection et à proposer à un agent communal les textes pertinents sans lui masquer la règle qu’il applique.

Cette continuité est devenue un argument commercial.
Des pays européens et africains ne choisissent pas les solutions françaises parce qu’elles sont toujours les meilleures.

Ils les choisissent parfois parce qu’elles acceptent le déploiement local, les langues nationales et une négociation sur les données.
La souveraineté n’est donc pas l’autarcie.
Elle est la possibilité de refuser une condition technique sans devoir renoncer à l’outil entier.

## Le retour de l’enveloppe

En 2025, La Poste lance une exposition itinérante avec les premières enveloppes anonymisées de Bordeaux-Bègles.
Les visiteurs voient les erreurs du prototype de 1994, les notes de Rigal et le tableau blanc reconstitué de Vautrin.

Des enfants demandent pourquoi une machine aussi lente avait besoin de regarder une adresse entière.
Des anciens agents demandent pourquoi l’exposition parle davantage des ingénieurs que des trieuses qui ont corrigé les modèles.

La critique est entendue.
Une seconde salle est consacrée aux opérateurs, aux archivistes, aux traducteurs et aux patients qui ont imposé des limites à la technologie.

Le choix muséographique provoque une polémique chez certains dirigeants, qui y voient une histoire trop peu triomphale.
Il rencontre un succès populaire parce qu’il raconte une invention comme une chaîne de désaccords plutôt que comme le geste isolé d’un génie.

## La tentation de l’exception

Au début de 2026, une série d’attaques informatiques contre des collectivités ravive la demande d’outils de détection automatisée.
Le ministère de l’Intérieur souhaite analyser en temps réel des courriels, des demandes d’aide et des traces administratives pour identifier des campagnes coordonnées.

La proposition promet de ne viser que des signaux techniques.
Les associations rappellent que les mêmes modèles peuvent déduire des réseaux sociaux, des opinions ou des fragilités à partir de mots ordinaires.

Le gouvernement active une procédure d’urgence limitée à trois mois.
La CNIL obtient un contrôle hebdomadaire, la publication d’indicateurs anonymisés et l’interdiction de conserver les contenus au-delà de la réponse à l’incident.

L’accord satisfait peu de monde.
Il montre que la filière française n’a pas supprimé le conflit originel entre service et surveillance.

Elle a simplement construit des institutions assez solides pour que ce conflit laisse des traces publiques.
# État final — 30 juin 2026

Le modèle qui lit l’enveloppe brune au siège de La Poste porte le nom de Relais-4.
Il est entraîné sur des documents autorisés, adapté aux annuaires actualisés et soumis à un contrôle humain lorsque son score tombe sous un seuil fixé par métier.

La Poste traite plus vite les plis difficiles qu’en 1993 tout en employant encore des agents spécialisés pour les cas qui exigent un regard, une connaissance locale ou une décision de recours.
Étienne Vautrin, soixante-huit ans, a quitté la direction opérationnelle.

Il préside bénévolement le comité historique de l’exposition et refuse les invitations aux cérémonies qui décrivent le Transformer comme une victoire individuelle.
Nadir Cheriet dirige à Toulouse un laboratoire européen consacré aux modèles sobres.

Lucie Rigal est devenue la voix la plus écoutée d’une association de travailleurs des services automatisés ; elle juge la loi de 2023 insuffisante, mais reconnaît qu’elle offre davantage que les promesses de 2000.
Nœud existe toujours, transformée en coopérative industrielle où La Poste, des collectivités, des salariés et des partenaires privés se partagent un capital que personne ne contrôle seul.

Ses concurrents américains sont plus riches, ses concurrents chinois souvent plus rapides.
Elle survit grâce à ses contrats de déploiement local, à son expertise documentaire et à la confiance, parfois exagérée, placée dans ses garanties de traçabilité.

La France occupe une place moyenne mais visible dans la géopolitique de l’intelligence artificielle.
Elle dépend toujours de fournisseurs étrangers pour une partie de ses puces et de ses équipements.

Elle peut toutefois entraîner, auditer et adapter des modèles sur son territoire, en français et dans plusieurs langues partenaires, sans attendre l’accord d’une plate-forme extérieure.
Les hôpitaux, écoles, bibliothèques et administrations ont gagné des assistants utiles.

Ils ont aussi acquis des procédures de recours coûteuses, des formulaires de consentement imparfaits et une bureaucratie technique que beaucoup d’usagers trouvent illisible.
Le droit d’attention ne protège pas également tout le monde.

Les personnes qui ont du temps, un avocat ou une association savent mieux contester une décision que celles qui reçoivent une réponse automatisée dans l’urgence.
Les tensions restent vives autour de la sécurité, de la rémunération des créateurs, de l’énergie consommée par les grands modèles et de la dépendance matérielle envers l’étranger.

Le pays n’a pas résolu ces contradictions.
Il dispose au moins des mots, des institutions et de quelques archives pour ne pas les confondre avec des fatalités techniques.

# Conclusion — Ce que la France a gagné, perdu et déformé

La Poste n’a pas inventé en 1993 une intelligence qui aurait attendu sagement les ordinateurs de 2026.
Elle a inventé une manière de poser le problème : au lieu d’isoler les signes, demander ce qu’ils deviennent lorsqu’ils se regardent tous.
Ce déplacement a donné à la France une avance réelle, mais non miraculeuse.

Les machines américaines ont fini par dépasser ses capacités de calcul et les entreprises mondiales ont tiré de l’architecture des fortunes que l’administration postale n’aurait jamais su, ni peut-être voulu, concentrer.
La France a gagné une filière où le savoir ne s’est pas entièrement évaporé avec les brevets, les départs de chercheurs ou les modes.

Elle a gagné des outils capables d’aider les services publics sans exiger qu’ils remettent chaque texte de leurs citoyens à une société étrangère.
Elle a surtout gagné l’habitude de discuter les données, les erreurs et les droits avant que la technique ne soit trop installée pour être contredite.

Elle a perdu une part de l’insouciance administrative.
Chaque modernisation a imposé des comités, des audits, des formations et des compromis qui ont fait manquer des marchés et découragé des investisseurs.

Ces lenteurs ont parfois protégé les citoyens.
Elles ont parfois servi d’alibi à des hiérarchies qui préféraient ne rien changer.

Elle a déformé le service public en le rendant dépendant de modèles dont peu de fonctionnaires comprennent les mécanismes internes.
Elle a déformé le travail de milliers d’agents, auxquels elle a demandé moins de saisir et davantage de surveiller les erreurs de systèmes qu’ils n’avaient pas choisis.

Elle a déformé le langage lui-même en faisant de phrases, de voix et de styles des ressources mesurables, négociables et imitables.
Mais l’histoire commencée avec les enveloppes de Bordeaux ne se réduit pas à une leçon sur les dangers de l’automatisation.

Elle montre qu’une technique générale peut naître d’un problème de métier et rester liée, longtemps, aux personnes qui en supportent les conséquences.
Le Transformer français n’est pas pur parce qu’il vient de La Poste.

Il n’est pas démocratique par nature parce qu’il affiche un score de confiance.
Il demeure contestable, et donc perfectible, parce que Vautrin, Cheriet, Rigal et ceux qui leur ont succédé ont refusé qu’un calcul de relations se transforme en ordre sans recours.

Le 30 juin 2026, l’enveloppe brune finit son trajet.
Elle ne prouve pas que la France a gagné la guerre mondiale de l’intelligence artificielle.
Elle rappelle seulement qu’elle a appris, avant beaucoup d’autres, que lire correctement un signe exige parfois de regarder tout ce qui l’entoure.
