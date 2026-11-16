# Le Minitel absorbe l’Internet français

## Prologue — Le pays qui parle à ses machines

En 1991, près d’un foyer sur quatre possède déjà un terminal relié au réseau téléphonique. L’annuaire électronique, les
messageries, les réservations de train et les services du kiosque ont fait du Minitel un meuble national : l’État a
distribué les terminaux gratuitement, la facture téléphonique encaisse les minutes, et vingt mille services vivent de
ce péage invisible. Aucun autre pays n’a su mettre un terminal informatique dans autant de foyers. La France de 1991
est, en heures de connexion par habitant, la première nation connectée du monde — elle l’ignore encore, parce que ce
réseau ne s’appelle pas Internet.

Le paradoxe veut que ce succès ait été construit contre l’ordinateur. Le Minitel est un terminal fermé : pas de disquette,
pas de programme installable, pas de sortie vers autre chose que les points d’accès vidéotex de France Télécom. Cette
fermeture était la condition de sa simplicité. Elle devient, au moment où l’Internet académique américain ouvre ses
protocoles au commerce, la matière première d’une décision que personne n’a encore imaginé prendre.

L’histoire qui suit ne raconte pas la victoire d’un réseau sur un autre. Elle suit une administration et un opérateur
public qui, ayant construit la plus grande base installée de terminaux du monde, choisissent de la retourner contre le
réseau concurrent plutôt que de la laisser périr — et qui découvrent, bascule après bascule, ce que coûte ce choix. Le
Minitel n’absorbe pas l’Internet parce qu’il est meilleur : il l’absorbe parce que ses factures sont déjà dans toutes
les familles, et qu’en 1991, personne, en France, ne veut payer deux fois pour être moderne.

## Repères historiques établis avant la divergence

La Direction générale des télécommunications devient France Télécom, exploitant public autonome, au 1er janvier 1991 ;
Marcel Roulet, ingénieur général des télécommunications, préside son conseil d’administration depuis décembre 1990.
Paul Quilès est ministre des Postes, des Télécommunications et de l’Espace jusqu’au printemps 1991 ; le premier
fournisseur d’accès français, Worldnet, n’ouvre qu’en février 1994, et Wanadoo, la filiale Internet de l’opérateur,
qu’en 1996.

Le kiosque Télétel, ouvert aux éditeurs privés en 1984, prélève une part d’environ un tiers pour l’opérateur et
reverse le reste ; il draine vers 1993 jusqu’à six millions et demi de terminaux installés et environ vingt-cinq mille
services actifs. La messagerie rose en constitue le revenu le plus visible, mais les banques, la SNCF, la presse et
l’annuaire en forment le socle d’usage quotidien. Le Minitel 2, terminal à clavier rabattable doté d’un répertoire
télématique, équipe les foyers depuis 1989 ; la norme CEPT prévoit des pages de quarante colonnes, le modem interne
communique à 1200 bauds en réception et 75 en émission.

L’Internet français de 1991 est un réseau de la recherche : le ministère et le CNET pilotent l’interconnexion, RENATER,
réseau national pour la technologie, l’enseignement et la recherche, assemble à l’automne 1991 son épine dorsale entre
les universités et les grands organismes. Les protocoles TCP/IP circulent dans les laboratoires ; aucune offre
commerciale grand public n’existe. Le World Wide Web, inventé au CERN en 1989-1990, n’a pas encore d’audience en
France.

Dans l’histoire réelle, France Télécom protégera les revenus du Minitel, tentera de freiner les fournisseurs d’accès,
puis lancera Wanadoo en 1996 — deux ans après les pionniers — et abandonnera le Télétel le 30 juin 2012. Rien de tout
cela n’est arrivé dans cette branche.

# I. Le point de divergence — Issy-les-Moulineaux, printemps 1991

## La situation historique établie

Au printemps 1991, France Télécom est un exploitant public de six mois. La loi du 2 juillet 1990 vient de détacher
l’opérateur de l’administration des PTT : il dispose d’un conseil d’administration présidé par Marcel Roulet, d’une
autonomie financière et d’un monopole de fait sur l’infrastructure. Le statut d’exploitant public doit préparer, à
l’horizon 1998, l’ouverture à la concurrence imposée par Bruxelles. La direction sait donc qu’elle dispose de sept ans
pour transformer un monopole administratif en entreprise capable de tenir un marché ouvert.

Le Minitel protège ce qui fait la richesse de l’opérateur : la facturation. Chaque minute de connexion à un service
kiosque traverse la facture téléphonique, dont l’opérateur prélève un tiers et reverse deux tiers à l’éditeur. Ce
mécanisme a créé, en sept ans, la seule industrie de contenu en ligne rentable du monde occidental. Les ingénieurs du
Centre national d’études des télécommunications de Lannion et d’Issy suivent en même temps, avec attention et
méfiance, la croissance des protocoles TCP/IP outre-Atlantique : le National Science Foundation Network ouvre ses
lignes au trafic commercial en 1991, et les industriels américains commencent à vendre des accès.

À l’automne 1990, le CNET a rendu un rapport interne sur les « réseaux de données à commutation de paquets de nouvelle
génération ». Les conclusions en sont prudentes : l’Internet est un réseau de chercheurs, mal sécurisé, sans modèle
économique ; mais ses protocoles sont gratuits, universels et séduisent déjà les industriels. Le rapport recommande
d’accompagner, sans engager de basculement. C’est ce conseil de prudence — celui que notre histoire a suivi — que cette branche fait dévier.

## La divergence

La divergence tient en une séquence de trois mois, à Issy-les-Moulineaux. En février 1991, la direction des programmes
commande une étude d’opportunité sur l’IP dénommée « passerelle Télétel-IP », officiellement pour interconnecter les
réseaux de la recherche à l’infrastructure du kiosque. L’étude est pilotée par un ingénieur du CNET, Gérard Mallaval,
quarante-six ans, polytechnicien issu de la promotion 1966, qui a passé les années 1980 à faire adopter le Videotex
dans les entreprises et qui connaît le kiosque mieux que quiconque. Son équipe comprend huit ingénieurs, dont une
jeune analyste du CNET de Lannion, Dolorès Le Bihan, trente ans, normalienne, spécialiste des protocoles de
transport, qui a passé deux ans en postdoc aux États-Unis et défend l’IP avec l’ardeur des convertis.

Le 14 mars 1991, Mallaval remet sa note de synthèse. Elle ne recommande ni le statu quo ni l’adoption de l’IP : elle
propose de **retourner le Minitel contre l’Internet**. L’argument, en une page, est le suivant : le réseau américain
n’a pas de modèle de facturation ; le nôtre en a un, installé dans cinq millions de foyers. Plutôt que d’attendre que
les protocoles ouverts érodent le kiosque, la note propose d’ouvrir des points d’accès IP derrière les numéros du
kiosque — de faire du 3615 la vitrine et du réseau téléphonique commuté le support d’un service « Internet à la
française » : identité de l’éditeur déclarée au registre du kiosque, facturation à la minute portée sur la facture
téléphonique, reversement aux éditeurs, annuaire central des services. La note conclut par une phrase qui deviendra
célèbre dans l’entreprise : « Nous ne pouvons pas empêcher la mer de monter. Nous pouvons construire le port. »

Le mot « port » est un argument de vente interne. La direction générale a deux peurs en 1991 : celle du statut (la
transformation en société anonyme promise par Bruxelles) et celle du déclassement (que l’Internet américain ne déclasse le Minitel comme la télévision avait déclassé la radio). Mallaval sait que la note doit être vendue à des dirigeants
qui n’ont pas de budget pour un pari technologique. Il refuse d’inscrire le projet dans la recherche : il l’inscrit
dans la défense du revenu. La passerelle n’est pas une conversion à l’Internet, argue-t-il, c’est une extension du
kiosque à un nouveau type de service — et chaque minute IP facturée remplace une minute Minitel que l’IP aura de toute
façon fini par prendre.

Le conseil d’administration du 16 avril 1991 examine la note. Marcel Roulet, formé à la défense du revenu par vingt ans
d’administration des télécommunications, y est favorable : le projet ne coûte qu’une dizaine de millions de francs
d’études et quelques points d’accès expérimentaux, et il protège le kiosque. Paul Quilès, ministre des Postes et des
Télécommunications jusqu’en mai 1991, est saisi pour avis ; son cabinet y voit un prolongement du service public et une
réponse française au rapport Nora-Minc. Le 6 juin 1991, la direction générale engage les travaux d’une **plate-forme
kiosque IP**, sous le nom de code « Projet Portique » : une rangée de serveurs-gateway installés dans les locaux du
CNET à Issy, capables de traduire les sessions Télétel en sessions TCP/IP et réciproquement, avec compteur de minutes
branché sur la facturation du kiosque. La décision n’est pas publique, elle n’est même pas encore industrielle : c’est
un pari de recherche-développement, l’un des cent chantiers de l’exploitant public.

Ce n’est que plus tard que sa portée apparaîtra. En juin 1991, personne n’a encore dit que le Minitel « absorberait »
l’Internet. On a seulement décidé qu’un protocole étranger serait admis dans le giron du kiosque, par la petite porte
de la facturation. Tout le reste de cette histoire découle de cette petitesse initiale : un système de facturation
préexistant, étendu à un nouveau protocole par des hommes qui voulaient surtout ne pas perdre le tiers qu’ils
prélèvent.

## Les hommes du Portique

Le projet Portique n’emploie que douze personnes à sa création. Outre Mallaval et Le Bihan, l’équipe compte un
ingénieur commercial, Bertrand Sarrazac, trente-huit ans, ancien des directions régionales, chargé de convaincre les
éditeurs de services Minitel de migrer leurs serveurs vers la passerelle ; et une administratrice, Raymonde Fabron,
cinquante-quatre ans, fonctionnaire des PTT de la vieille école, qui tient le registre des services déclarés — le
fichier des éditeurs, de leurs dirigeants et de leurs numéros d’accès, hérité du kiosque vidéotex et étendu à l’IP.
Ce fichier, tenu à jour par une femme qui le considère comme un état civil, deviendra l’un des instruments les plus
politiques de la République.

La composition du groupe est celle d’un service technique de l’opérateur public en 1991 : majoritairement masculine,
issue des grandes écoles d’ingénieurs, vieillie par le haut — Mallaval et Raymonde Fabron ont l’âge d’être ses
parents pour Le Bihan, seule femme ingénieure de l’équipe, recrutée au CNET de Lannion où les femmes analystes
restent rares dans les équipes réseau. Elle n’est pas là pour sa couleur locale : elle est la seule à avoir déjà
administré un réseau IP de production, celui de son postdoc. Le Bihan obtient de Mallaval une clause écrite : les
protocoles de la passerelle seront documentés et publiés, pour que les éditeurs puissent développer librement. Cette
clause, arrachée à la défense d’une ouverture qu’elle croit nécessaire, servira plus tard d’argument à ceux qui
veulent fermer.

# II. 1992-1994 — Le kiosque apprend l’anglais

## Le protocole en quarante colonnes

La première difficulté est matérielle. Le Minitel affiche quarante colonnes de texte vidéotex ; le courrier
électronique Internet, les ftp et les gopher attendent des terminaux à quatre-vingts colonnes. L’équipe du Portique
résout le problème par la même méthode que le vidéotex : un serveur intermédiaire reformate les pages IP en écrans
Télétel, avec pagination, touches de fonction et compteur de minutes en bas d’écran. Le résultat est lent — une page
Web met sept à huit secondes à se composer, comme une page vidéotex — mais il est familier. Un abonné qui sait
consulter l’annuaire électronique sait consulter gopher. La marche à monter est un numéro de service à composer.

Les premiers services ouverts à l’essai en 1992 sont choisis pour leur innocuité : l’annuaire des serveurs de la
recherche, une passerelle courriel restreinte aux domaines académiques, une météo et deux services de presse
expérimentaux. Les sessions sont comptées comme du 3615 ordinaire. Dans les locaux d’Issy, les ingénieurs constatent
un fait qui décide de la suite : la durée moyenne de session augmente de mois en mois, sans publicité, portée par les
étudiants et les enseignants qui utilisent la passerelle courriel. Le kiosque facture déjà un réseau que ses usagers
les plus jeunes prennent pour un droit. La direction prend note : la demande existe avant l’offre.

Le 30 juin 1992, l’exploitant public ouvre le service commercial « 3615 INTERNET » : un code d’accès unique donne
droit à la passerelle courriel, aux archives gopher et, depuis quelques mois, à une embryonnaire vision des pages du
World Wide Web, reformées en mosaïque de caractères semi-graphiques. Le tarif est celui du kiosque : environ un franc
la minute au détail, dont l’opérateur prélève son tiers. Pour la première fois au monde, un réseau IP est facturé à la
minute comme une communication téléphonique. Pour la première fois aussi, chaque session est rattachée à une ligne
d’abonné, et donc à une adresse, un nom et une facture.

## Le Web entre au kiosque

L’année 1993 est celle du basculement d’usage. Le navigateur Mosaic paraît aux États-Unis ; ses pages, en retour,
pénètrent le kiosque par la passerelle, en version dégradée. Les éditeurs de services français, qui voient leurs
heures de connexion Minitel stagner, demandent l’accès à la nouvelle vitrine. Le registre des services IP s’ouvre aux
personnes morales françaises : société, association, administration. L’inscription coûte quelques centaines de francs
de dossier, oblige à déclarer un responsable légal établi en France et donne droit à un « numéro de service » — une
adresse numérique, précurseur du nom de domaine, du type 3615-EDITEUR. Les premières inscriptions sont celles des
acteurs du kiosque : la presse magazine, les banques, la SNCF, les messageries.

Les messageries roses y arrivent les premières, et pour une raison simple : elles ont l’habitude des minutes. Leurs
animatrices passent du vidéotex au dialogue en ligne IP sans changer de métier ; leurs clients, eux, ne changent pas de
geste. Le compteur de minutes, l’anonymat relatif du numéro de service et la facture téléphonique non détaillée
transportent intactes les règles implicites du 3615 : on peut consulter anonymement, mais l’opérateur sait qui a
consulté. Cette continuité fait la force du système — et son ambiguïté durable. La France entière se connecte au
réseau mondial ; la France entière reste abonnée à France Télécom, et le réseau mondial, vu de France, a un guichet.

Le succès commercial dépasse les prévisions internes de 1993. À la fin de l’année, le service compte quarante mille
sessions par jour. Les journaux y voient « l’Internet à la française ». L’étranger y voit surtout un phénomène de
curiosité : le Guardian et le New York Times envoient leurs correspondants photographier les terminaux beigeâtres et
leur écran gris où se reforme, en caractères semi-graphiques, une page Web américaine. La BBC titre : « The French
way of computing ». En France, la boutade devient sérieuse : si l’on peut lire le Web sur un Minitel, à quoi bon un
ordinateur ?

## Les résistances de la recherche

La passerelle ne fait pas l’unanimité, et la première opposition vient du milieu qui a fait naître l’Internet
français. Les équipes universitaires, raccordées à RENATER, disposent d’un accès direct, gratuit pour elles, aux
protocoles natifs. Pour elles, la passerelle est une double insulte : techniquement, elle dégrade le réseau en
quarante colonnes et en pages lentes ; politiquement, elle installe un compteur sur un bien commun. Dolorès Le Bihan,
qui a défendu le projet contre les partisans du statu quo, se retrouve en porte-à-faux : elle croyait ouvrir une
brèche, elle a armé un péage.

L’opposition s’organise autour des réseaux de la recherche. En 1993, des administrateurs de réseaux universitaires
publient un appel circulaire contre « la tarification d’un bien scientifique ». Le texte circule sur les listes de
diffusion — les premières d’une longue série — et gagne les journaux. La direction de la recherche au ministère
s’inquiète : RENATER doit-il passer sous le kiosque ? Le compromis trouvé en 1994 dessine la géographie définitive du
réseau français : RENATER et les réseaux de la recherche conservent leur accès direct, sans compteur, pour les usages
académiques ; toute utilisation commerciale ou grand public passe par la passerelle. La frontière est nette, vérifiable,
et deviendra l’une des lignes de fracture politiques des années suivantes : d’un côté un Internet libre pour ceux qui
travaillent dans les laboratoires, de l’autre un Internet facturé pour tous les autres.

Cette frontière a ses héros négatifs. Les premiers « passeurs » apparaissent : étudiants connaissant les deux mondes,
qui revendent l’accès académique à des particuliers, ou petites sociétés de service qui installent des relais
clandestins. La direction juridique de l’opérateur obtient en 1994 l’interdiction de la revente d’accès IP hors
kiosque — le décret distingue l’accès « réseau ouvert au public », réservé à l’opérateur public, de l’accès « réseau
indépendant » des entreprises et de la recherche. La règle paraît technique. Elle fait de la connexion à l’Internet
mondial, en France, un service public monopolistique, comme la téléphonie vocale.

## Les Américains regardent

La réaction américaine est d’abord amusée, puis attentive. Les industriels du réseau — constructeurs de routeurs,
fournisseurs de backbone — saisissent le marché français comme un marché protégé. La passerelle n’interdit pas leurs
équipements : le réseau téléphonique commuté et les points d’accès de l’opérateur public utilisent leurs routeurs
comme tous les réseaux du monde. Ce qu’elle interdit, c’est le modèle commercial : pas d’accès illimité, pas de
forfait, pas de publicité en ligne, parce que la minute IP est tarifée comme la minute de parole. Les premières
analyses du département du Commerce américain qualifient le système de « péage national » ; le terme reviendra dans
toutes les négociations commerciales des années 1990, au point de devenir, dans la langue diplomatique, le nom du
dossier : le « French toll ».

En 1994, la pression commerciale devient diplomatique. Washington fait de l’ouverture du marché français des
télécommunications une pièce du cycle de négociations sur les services. Le gouvernement français répond par la
doctrine officielle : le kiosque IP n’est pas une barrière, c’est un aménagement du service public ; la France
facture l’usage de son réseau comme elle facture l’autoroute. L’argument est solide à l’intérieur — il flatte le sens de l’État — et faible à l’extérieur, où il passe pour du protectionnisme de télécoms déguisé. Ce décalage
entre l’éloge intérieur et l’irritation extérieure devient la marque du régime numérique français pour deux
décennies.

# III. 1995-1997 — L’empire du guichet unique

## La politique du terminal unique

L’élection de Jacques Chirac à la présidence de la République, en mai 1995, ouvre la séquence de la transformation : société anonyme, ouverture du capital, concurrence promises pour 1998. La marche est haute, mais l’entreprise tire déjà du kiosque une dizaine de milliards de francs par an, et le kiosque IP
commence à peser dans ces revenus. Michel Bon, nommé président en septembre 1995 après la courte démission de François Henrot, arrive avec un mandat de modernisation et une contrainte : ne pas tuer la poule aux œufs d’or de la minute
facturée. Le projet Portique, devenu « direction du kiosque IP », est intégré à la future filiale grand public, et la
doctrine est arrêtée en comité des marchés : **l’accès Internet du grand public français passe par le kiosque**.

La doctrine a une traduction matérielle : le terminal. En 1995, l’opérateur lance le Minitel 3, terminal à écran
graphique monochrome, le premier conçu pour l’IP : navigateur intégré, modem intégré, touche « envoi » et clavier
AZERTY inchangé. Il est proposé aux abonnés contre l’ancien terminal et une contribution modeste portée sur la facture téléphonique, dans le geste même qui avait équipé la France en 1982. Le Minitel 3 ne cherche pas à
concurrencer l’ordinateur familial : il cherche à le précéder. Pour la plupart des foyers français, l’argument est
imparable : pourquoi acheter un PC de quinze mille francs pour lire le Web quand le terminal du kiosque l’affiche
pour le prix d’une communication ?

L’argument est d’autant plus fort que l’offre de contenu suit. La direction du kiosque IP a signé avec les éditeurs
de presse, les banques et les enseignes de vente par correspondance des contrats de « services certifiés » : pages
reformées pour le terminal, identification de l’éditeur affichée en en-tête, paiement par la facture téléphonique.
En 1996, créer un service français rentable est souvent plus facile que dans le reste de l’Europe : le paiement est
réglé par la minute, la distribution par l’annuaire du kiosque, la facturation par l’opérateur. La vente par
correspondance française — La Redoute, les Trois Suisses — migre ses catalogues au kiosque IP avant ses homologues
européennes. La France compte à la fin de 1996 plusieurs dizaines de milliers de services IP déclarés, et le nombre
de sessions quotidiennes se comptent en millions. Le pays s’est connecté sans s’en rendre compte : il a seulement
changé de numéro de service.

## Wanadoo n’aura pas lieu

Dans l’histoire réelle, France Télécom lance Wanadoo en 1996. Dans celle-ci, le nom n’existe pas. La direction du
kiosque IP absorbe les fonctions d’un fournisseur d’accès : la connexion est un service du kiosque, le portail est
l’annuaire, la boîte aux lettres est une messagerie télématique. Le débat interne de 1995 — faut-il une filiale
Internet séparée ? — s’est conclu par la victoire de la ligne Mallaval : pas de marque séparée, pas d’offre
d’abonnement illimité, pas de rupture avec le modèle de la minute. Le portail unique s’appelle « Kiosque
Numérique », abrégé en « le Kiosque » ; son adresse de service, 3615 KIOSQUE, devient le point d’entrée par défaut de
tout terminal neuf.

Cette victoire a un coût caché, et les archives internes le consignent avec froideur. En refusant l’abonnement
illimité, l’opérateur refuse le moteur de la croissance américaine : l’usage intensif. Une minute IP française vaut
un franc ; une heure coûte soixante francs — soit le prix d’une heure de messagerie rose. Les usagers français se
connectent moins longtemps que les Américains, consultent moins de pages, expérimentent moins. Les ingénieurs du
CNET mesurent dès 1996 ce que les économistes appelleront « l’élasticité du français connecté » : au-delà de vingt
minutes par jour, l’usage devient un poste de dépense familiale, et les sessions raccourcissent. Le kiosque IP
rapporte ; il n’habitue pas. La France a l’Internet des nécessités — courriel, banque, annuaire, presse — et
renonce, par prix, à l’Internet des curiosités.

Dolorès Le Bihan, promue directrice technique adjointe du kiosque IP, fait consigner ce diagnostic dans une note
interne de 1996 : « Nous avons le réseau le plus facturé du monde et le moins exploré. » La note est classée. Elle
ressortira en 1999, quand la question de la tarification deviendra politique.

## L’ENA des flux

Le pouvoir du guichet unique fabrique ses propres élites. Entre 1995 et 1997, la direction du kiosque IP recrute la
floraison de jeunes normaliens, polytechniciens et énarques que la République envoie vers la nouvelle richesse : la
régulation des flux. Le « service des usages », dirigé par Raymonde Fabron jusqu’à son départ en retraite en 1996,
devient le bureau où se décide ce que le registre accepte : catégories de services, responsabilité des éditeurs,
conditions de radiation. Les agents de ce bureau apprennent un métier nouveau, sans nom dans la nomenclature des
postes : classer des services en ligne, c’est-à-dire des dizaines de milliers de décisions administratives par an,
chacune portant sur le droit d’un éditeur à exister dans le réseau national.

La profession s’organise. Les juristes du kiosque IP rédigent les premiers manuels de « droit du service en ligne ».
Les grandes écoles ouvrent des cycles sur la télématique avancée. Un concours interne de l’opérateur — le fameux
« concours du registre » — sélectionne les cadres qui tiendront le fichier Fabron, devenu entre-temps le « registre
national des services en ligne ». L’administration française, qui avait raté la révolution du logiciel, se découvre
une vocation : la régulation de l’intermédiation. Cette proto-plateformisation de l’État, opérée par une entreprise
publique et non par des sociétés privées, est la singularité française que les historiens du numérique compareront
plus tard au choix britannique du marché pur.

Elle fabrique aussi ses réprouvés. Les fondateurs des premières sociétés de service IP, qui auraient été des
start-uppers dans une autre histoire, deviennent des « déclarants » : leur existence commerciale dépend du registre,
de ses catégories et de ses délais. La presse spécialisée américaine, qui suit le dossier du « French toll »,
commence à publier les témoignages d’entrepreneurs français : trois mois d’attente pour un numéro de service, une
rétrocession imposée, l’impossibilité juridique de proposer un accès direct au réseau mondial. Ces récits nourrissent
la légende noire du « colbertisme numérique » — et le mythe symétrique, intérieur, du service public qui protège.

## 1997 : le statut et la dette

Le 1er janvier 1997, France Télécom devient société anonyme, et l’automne voit l’ouverture d’une première part de son
capital. La privatisation partielle s’accompagne d’un engagement : le kiosque IP, intégré à l’offre grand public,
reste soumis au cahier des charges du service public. La minute IP est inscrite dans le contrat de service public
comme une composante du service universel — décision considérable, dont la portée juridique ne sera comprise qu’en
2005, quand il s’avérera que la facturation du réseau mondial est devenue une obligation constitutionnalisée de
l’opérateur historique.

L’introduction en bourse est un succès, portée par les revenus du kiosque. Mais elle installe une contradiction dans l’architecture du système : un opérateur coté, soumis à ses actionnaires, dont la mission de service public inclut
la collecte, pour l’État, d’une taxe invisible sur l’information. Les gouvernements successifs s’en serviront ; aucun
ne s’en plaindra. La minute IP finance les écoles, les retraites des télécommunicants et, plus tard, la couverture
rurale de la fibre. En échange, l’État laisse l’opérateur régner sur le guichet. Ce pacte — la rente contre la
tutelle — est le vrai régime du réseau français, et sa solidité tient à ce que chacun des deux partenaires y trouve
son compte, sauf l’usager, qui paie la minute et ne le sait pas encore.

# IV. 1997-1998 — Le règne de la minute

## Une nation branchée au compteur

À la fin de 1997, le kiosque IP compte quatre millions d’utilisateurs réguliers.
L’usage s’est installé dans les gestes quotidiens : le courriel du soir, la consultation bancaire, les horaires de
train, la réservation de spectacles, les devoirs scolaires. Les écoles reçoivent des accès subventionnés par le plan
gouvernemental ; les mairies ouvrent des « points kiosque » publics ; les entreprises généralisent la messagerie
interne sur la passerelle. La France affiche des taux d’équipement et d’usage des services en ligne supérieurs à
ceux de l’Allemagne ou du Royaume-Uni. Les discours officiels célèbrent la « société de l’information à la
française », qui aura coûté à l’État moins de subventions que partout ailleurs, puisque le financement en est assuré
par l’usage.

Mais la statistique officielle masque une singularité de comportement. Les Français consultent, ils n’habitent pas.
La durée moyenne de session plafonne à dix-neuf minutes ; les pages les plus visitées sont celles qui répondent à
une question précise — un solde bancaire, un horaire, une astuce de jardinage. Le surf sans but, la dérive
d’hypertexte, la culture du lien qui fabrique les internautes américains demeurent des pratiques de privilégiés :
étudiants de campus raccordés à RENATER, cadres d’entreprises sur réseau indépendant, possesseurs de modems
étrangers. La France s’est donné l’outil de la société de l’information et s’est interdit, par le prix, sa culture.

Cette différence produit ses effets dans la création. Les pages personnelles, les fanzines en ligne, les premières
communautés d’amateurs se développent sur le Web mondial, hors kiosque, en anglais et en dehors de la vue du registre
— accessibles depuis la France par la passerelle, mais à un coût prohibitif et sans possibilité d’y publier sans
numéro de service. La génération qui, aux États-Unis, apprend à écrire sur le Web apprend, en France, à consulter.
Les conséquences sur la langue et la création logicielle française seront mesurées plus tard, et amèrement : en
2005, la France comptera proportionnellement quatre fois moins de sites personnels actifs que le Royaume-Uni, et
son industrie du logiciel aura perdu toute présence dans le grand public.

## La fuite des cerveaux du réseau

Les années 1997-1999 sont celles de la première hémorragie. Les meilleurs éléments des équipes IP françaises —
celles-là mêmes qui avaient fait la passerelle — reçoivent des offres des constructeurs et des portails américains.
Dolorès Le Bihan démissionne en 1998 pour rejoindre un consortium de recherche européen à Amsterdam ; son départ,
commenté dans la presse technique, marque la fin de l’âge héroïque du kiosque IP. Dans son courriel d’adieu à
l’équipe, une phrase circule longtemps : « Nous avons bâti le port, et le port a fini par nous interdire la mer. »

L’émigration n’est pas seulement technique. Les entrepreneurs du Web français, constatant l’impossibilité de lever
des fonds pour des services gratuits financés par la publicité — le modèle publicitaire en ligne est étranglé par
l’absence d’audience mesurable, puisque la durée de session est courte et les pages vues rares — partent installer
leurs sociétés à Londres ou à New York. Une génération entière de fondateurs français apprend à créer à l’étranger.
Le « French toll » devient, dans les présentations des capital-risqueurs de la côte Ouest, l’exemple du protectionnisme numérique : un marché riche, connecté, et commercialement mort.

Les jeunes diplômés font le calcul en silence. Les salaires du kiosque IP sont bons, la sécurité de l’emploi
excellente, mais la hiérarchie administrative du registre n’offre aux ingénieurs créatifs que des carrières de
gestionnaires de catégories. La direction du kiosque IP devient, selon le mot d’un analyste du CNET, « une
administration de l’attention » : elle décide quels services existent, mais elle n’invente plus rien. Le
développement logiciel se concentre sur les outils de gestion du registre, de la facturation et de la modération —
des technologies de contrôle, pas d’exploration.

# V. 1998-1999 — L’anonymat jugé

## L’affaire Altern B

Le premier grand scandale du régime arrive par la petite porte de la vie privée. En 1998, une réplique de service de
messagerie en ligne, hébergée sur le kiosque sous un numéro générique, publie des photographies volées d’une
personnalité. La victime assigne l’éditeur ; l’enquête révèle que le numéro générique était sous-loué par un
fournisseur d’hébergement anonyme, qui avait collecté des milliers de pages personnelles sans identification de
leurs auteurs. Le tribunal, saisi du caractère « anonyme » de la publication, condamne le sous-loueur comme éditeur
responsable, au motif qu’il avait la capacité technique d’identifier les auteurs et ne l’avait pas fait.

Dans notre histoire, l’affaire du serveur Altern de Valentin Lacambre, condamné en février 1999 pour des
photographies publiées sur l’un des sites hébergés gratuitement, a déclenché une mobilisation internationale pour
la liberté d’expression en ligne. Dans cette branche, le même différend — anonymat, hébergement gratuit,
responsabilité — se règle à l’intérieur du kiosque, et le résultat est inverse. La condamnation du sous-loueur
valide la doctrine du registre : l’anonymat en ligne n’est pas une liberté, c’est une faute de gestion. La cour
d’appel confirme en 1999 : tout service ouvert au public doit conserver l’identification de ses contributeurs. La CNIL formule une réserve de principe, mais le sens public est celui d’une victoire de la décence contre les
pages anonymes.

L’affaire, connue sous le nom d’« affaire Altern B », fixe la jurisprudence fondatrice du réseau français : la
responsabilité de l’intermédiaire est engagée par l’anonymat qu’il tolère. Les hébergeurs du kiosque instaurent
l’identification obligatoire des auteurs de pages ; les messageries adoptent le pseudonyme supervisé — le
pseudonyme existe, mais l’opérateur peut toujours le rattacher à une facture. La France invente, quinze ans avant
l’Allemagne et vingt ans avant les plateformes américaines, le régime de responsabilité qui deviendra la norme
mondiale — et elle l’invente du côté du fichier, pas du côté de la liberté. Le mot « plateforme » n’existe pas
encore ; le dispositif, lui, est déjà complet : intermédiaire responsable, usager identifié, contestation possible.

## Le sommet de l’empire

En 1999, le kiosque IP atteint son apogée statistique. Six millions de terminaux Minitel 3 ont été installés ; les
heures de connexion IP dépassent les heures vidéotex pour la première fois ; la presse, les banques, la
grande distribution et l’administration sont entièrement migrées. L’annuaire du Kiosque recense cent dix mille
services déclarés. La recette de la minute IP, inscrite au budget de l’opérateur, alimente le Trésor par la taxe sur
les services télématiques. Le modèle est enviable : la France est le seul pays d’Europe dont l’État tire un revenu
direct et croissant de l’usage du réseau mondial.

L’apogée a ses bâtiments. La direction du kiosque IP emménage en 1999 dans un campus neuf à Issy-les-Moulineaux, le
« K-Campus », dont les open spaces — les premiers de France à être conçus pour la modération à grande échelle —
abritent trois mille salariés du registre, de la facturation et du contrôle des contenus. Le bâtiment est inauguré
par le Premier ministre, qui y prononce un discours resté célèbre : « La France n’a pas eu besoin d’attendre les
Américains pour inventer son Internet. Elle l’a facturé. » La formule, admirablement adaptée à la défense du régime,
sera tour à tour revendiquée par la gauche et par la droite, et citée dans tous les procès en protectionnisme
instruits contre la France.

# VI. 1999-2002 — L’ADSL et le mur de la minute

## Le câble qui changea la donne

La fin des années 1990 apporte la technologie qui va fissurer le système : l’ADSL. Le réseau téléphonique commuté
peut, sur les lignes cuivre, transporter des données à des débits mille fois supérieurs au modem du Minitel. Dans l’histoire réelle, France Télécom déploie l’ADSL à partir de 1999 et les fournisseurs d’accès concurrents — Free en
tête — s’y raccordent en 2000-2001, ouvrant l’ère de l’accès illimité. Dans cette branche, la boucle locale reste
l’infrastructure monopolistique de l’opérateur public, et l’ADSL y arrive comme une question d’ingénierie du
kiosque : comment facturer la minute sur une ligne permanente ?

La première réponse est technique. La direction du kiosque IP conçoit le « compteur débit » : l’ADSL est offert en
formules de durées mensuelles, graduellement libérées de la facturation à la minute pour les services nationaux,
mais maintenues au kiosque pour tout trafic vers l’étranger. Le 26 juillet 1996, la loi de réglementation des
télécommunications a créé l’Autorité de régulation des télécommunications, qui veille depuis au respect des règles
de concurrence. Mais la concurrence, en ce début de siècle, ne propose pas d’alternative intégrale : les réseaux
indépendants des entreprises et des campus disposent de l’accès direct, et le grand public reste au guichet.

Pourtant la demande d’illimité monte. Les usagers découvrent, par les réseaux de la recherche et les voyages, un
autre rapport au réseau : rester en ligne sans surveiller l’horloge. La presse commence à publier des comparaisons
de coûts : une heure de kiosque IP coûte environ soixante francs ; une heure d’accès libre américain coûte le prix
d’un abonnement partagé entre tous les membres du foyer. En 2000, l’expression « injustice numérique » apparaît
dans le débat public. Elle ne désigne pas, comme ailleurs, l’exclusion des non-connectés, mais le surcoût imposé
aux connectés français. La nuance fera fortune : elle permet aux défenseurs du système de répondre que la France,
elle, n’a pas d’exclus — les terminaux sont gratuits, les points publics subventionnés. Le débat s’installe donc
sur un terrain où le régime est solide : l’égalité d’accès contre la liberté d’usage.

## 2000 : l’année du soupçon

L’année 2000 est celle des trois chocs. Le premier est boursier : la bulle Internet éclate, et la valorisation des
sociétés du kiosque IP — qui avaient suivi la houle américaine — s’effondre. Le régime s’en sort paradoxalement
renforcé : ses revenus ne dépendent pas de la publicité mais de la minute, et la crise épargne l’opérateur. Les
commentateurs y voient la revanche du modèle français : pendant que les portails américains brûlent leurs capitaux,
le kiosque encaisse ses minutes. L’argument est arithmétiquement vrai et politiquement décisif : il ferme pour
quelques années le débat sur la tarification.

Le deuxième choc est juridique. En 2000, un jeune ingénieur, Aurélien Vasseur, publie un mémorandum technique
démontrant que le compteur de la passerelle peut être contourné par une technique de reroutage des sessions —
l’équivalent IP du passage clandestin. Le document, diffusé sur les listes universitaires, permet à tout usager
sophistiqué d’accéder au réseau mondial sans passer par le kiosque. La direction juridique de l’opérateur obtient
du tribunal de grande instance de Paris une ordonnance de retrait du mémorandum ; l’affaire devient l’affaire
Vasseur. L’opinion découvre que la technique peut désobéir. Des recueils d’instructions circulent sous le manteau,
imprimés et photocopiés — la samizdat du modem. La répression qui suit, mesurée mais publique — quelques
condamnations pour fraude au service téléphonique — fabrique les premiers martyrs du réseau libre : la « génération
Vasseur », dont certains membres referont surface, une décennie plus tard, dans les mouvements pour la neutralité du réseau.

Le troisième choc est politique. Aux municipales de 2001, dans plusieurs grandes villes, des listes « Internet
libre » — regroupant des enseignants, des libéraux et des libertaires du réseau — obtiennent des scores d’appel,
sans emporter de mairie. Leur programme tient en une formule : « L’illimité, un droit. » La classe politique
establishment découvre avec étonnement qu’un sujet technique peut devenir un sujet de société. Un rapport
parlementaire de 2001 sur « le coût du numérique français » chiffre le prélèvement global de la minute IP à
plusieurs dizaines de milliards de francs par an, et le compare à une fiscalité déguisée. Le chiffre est contesté ;
la comparaison, elle, s’installe dans la langue publique : la « taxe invisible ».

## La défense du régime

La réponse du pouvoir est classique : une commission. La commission Duflot, du nom de son président Bertrand
Duflot, conseiller d’État, est chargée en 2001 de « proposer les conditions d’une évolution maîtrisée de la
tarification des services en ligne ». Son rapport, remis en 2002, est un modèle d’équilibre : il recommande
l’illimité sur les services nationaux, le maintien du kiosque pour l’accès international, la création d’une
« autorité du numérique » indépendante et la transparence de la rétrocession. Il recommande aussi, dans une note
annexée, de ne pas toucher avant l’élection présidentielle de 2002 à « l’équilibre financier du service public ».

Le rapport Duflot enterre l’illimité international pour cinq ans. Ses clauses seront appliquées avec lenteur :
l’illimité national arrive en 2003, après un décret d’application discuté pendant dix-huit mois. Entre-temps, la
présidentielle de 2002 s’est jouée sur d’autres peurs, et le réseau français a continué de compter ses minutes.
Mais le rapport contient la graine de la fin : en reconnaissant que la tarification est un choix politique, et non
une nécessité technique, il offre à l’opposition le levier juridique qu’elle attendait. À partir de 2002, chaque
campagne électorale française comportera un volet numérique ; chaque majorité sera soupçonnée de défendre la rente
de la minute ; et la question — faut-il libérer l’accès au réseau mondial ? — deviendra ce que la question du
service militaire avait été pour la génération précédente : l’horloge des alternances.

# VII. 2002-2006 — Les contre-mondes

## Les pirates du détroit

L’ère de l’ADSL national illimité, ouverte en 2003, ne pacifie pas le réseau français : elle déplace la frontière.
Les services nationaux sont désormais en illimité ; l’accès au réseau mondial reste au kiosque. Les usagers
français vivent donc dans un archipel connecté : les services nationaux, rapides et gratuits en usage, et au-delà,
au prix de la minute, le grand réseau. La frontière est devenue plus nette encore, et son franchissement clandestin
plus attractif. La « génération Vasseur » industrialise la contrebande : des relais installés à l’étranger, des
tunnels qui habillent le trafic international en trafic national, des abonnements gris achetés à des filiales
d’entreprises disposant du réseau indépendant. La DGCCRF et la direction juridique de l’opérateur multiplient les
poursuites ; les tribunaux hésitent entre la fraude commerciale et le délit plus flou d’« atteinte au fonctionnement
du réseau public ».

Le contentieux le plus célèbre oppose l’opérateur à la société Mondial-Relay, une entreprise de l’Est qui avait
construit un réseau de tunnels IP à destination des expatriés et des entreprises. Le procès, instruit de 2004 à
2006, est le premier grand procès du numérique français. Il se conclut par une condamnation pour concurrence
déloyale — non pour atteinte au réseau — et par une amende modeste au regard des enjeux. La solution juridique
révèle la vraie nature du régime : le kiosque n’est pas une forteresse juridique, c’est une rente de congestion. Le
juge n’a pas besoin d’interdire la mer ; la mer, tarifée, s’auto-limite.

Cette ère des contre-mondes fabrique une culture spécifiquement française du réseau : la contrebande comme pratique
ordinaire, le tunnel comme geste d’émancipation, l’ingénieur-pirate en figure romantique. Les romans noirs du
numérique français — un genre entier, inventé autour de 2005 — mettent en scène des passeurs de flux, des douaniers
du paquet et des identités de passage. Le cinéma s’en empare. Le pays s’est doté d’un imaginaire frontalier
pour un réseau qu’il a lui-même fermé.

## Ce que le monde en dit

La position internationale de la France devient un cas d’école. La Commission européenne, saisie par des
fournisseurs d’accès britanniques et néerlandais, ouvre en 2003 une procédure d’infraction contre la France pour
entrave à la libre prestation de services : le kiosque IP, estime Bruxelles, constitue une barrière déguisée au
marché intérieur des communications électroniques. La procédure s’enlise — la France plaide le service public et
l’exception culturelle numérique, et trouve des alliés inattendus parmi les États souverainistes. La Commission
n’obtient qu’un accord de 2005 : la France s’engage à ouvrir « progressivement » l’accès international aux
opérateurs agréés, moyennant le maintien du kiosque pour le grand public. L’accord est signé, jamais pleinement
appliqué ; la Commission rouvrira le dossier en 2008, puis le laissera dormir, l’attention de Bruxelles étant
captée ailleurs par l’élargissement et la crise.

Les Américains, eux, ont classé l’affaire. Après l’échec de la diplomatie commerciale, Washington a choisi
d’ignorer le « French toll » : le marché français est riche mais fermé, et les plateformes américaines y vendent
des licences plutôt que des services. Google, fondé en 1998, ne s’installe pas en France ; il y dépose une marque
et un bureau de liaison juridique. La version française de son moteur, lorsqu’elle existe, passe par des éditeurs
sous licence du registre — les « moteurs certifiés ». Amazon y vend par correspondance, sous le manteau des services
de la grande distribution française, dont la branche en ligne, « distributeur agréé », reverse ses minutes. La
France consomme du Web américain comme elle consomme du cinéma américain : par fenêtres aménagées, sous conditions
françaises.

Cette mise à distance réciproque a une conséquence culturelle majeure : l’anglais du réseau. Le kiosque impose le
français dans les services nationaux — le registre n’accepte que des services dont l’interface est en langue
française, disposition héritée de la loi Toubon de 1994 appliquée au réseau. Le Web mondial, lui, s’anglicise à
distance. La fracture linguistique française n’est pas celle de la consultation — on peut lire l’anglais au kiosque,
au prix fort — mais celle de la production : les jeunes Français publient en français dans le réseau national, et
ne publient pas ailleurs. Les statistiques de la fin des années 2000 montreront une blogosphère française dense,
vibrante, enfermée — une production culturelle de masse, en langue nationale, dont la visibilité internationale
sera close. Des auteurs français du réseau, découverts à l’étranger des décennies plus tard, y seront présentés
comme des « classiques confidentiels ».

# VIII. 2004-2007 — La République intermédiaire

## L’État plate-forme

Pendant que la frontière se ferme, l’intérieur s’équipe. Les années 2002-2007 voient l’administration française
achever sa conversion au service en ligne — avec une avance mondiale. Le fichier Fabron, registre national des
services en ligne, est devenu l’ossature de l’identité numérique administrative : chaque service déclaré y est
rattaché à un responsable légal, et chaque usager du réseau national dispose, par sa ligne d’abonné, d’une identité
vérifiée. Sur cette base, l’État construit : déclaration d’impôts en ligne dès 2001-2002 sur le terminal, carte
vitale liée au kiosque, actes d’état civil, inscription scolaire, votes consultatifs locaux. La France de 2007 est
le pays du monde où l’on fait ses démarches publiques en ligne le plus facilement — à condition d’accepter que
chaque démarche soit signée de sa ligne téléphonique.

Les comparatistes nomment ce dispositif « l’État plate-forme » : l’administration ne se contente pas de dématérialiser,
elle s’interpose comme intermédiaire technique entre l’usager et le service. Le modèle séduit les administrations
étrangères — des délégations chinoises, estoniennes et espagnoles visitent le K-Campus — mais aucune ne le réplique,
faute d’avoir un opérateur national et un registre d’éditeurs. La singularité française, c’est d’avoir construit
l’identité numérique comme un sous-produit de la facture téléphonique. Elle en garde la trace : l’identité
numérique française est une identité de redevable, pas de citoyen — elle atteste d’une ligne, d’un paiement, d’une
adresse de facturation. Les philosophes du droit s’en émouvront ; les usagers, eux, utilisent le service, qui
fonctionne.

Mais l’État plate-forme a ses angles morts, et le plus grave est la faille générationnelle. La génération montante
— celle qui, ailleurs, invente les réseaux sociaux — se trouve devant un réseau national où publier suppose un
numéro de service, un responsable légal, une déclaration. La page personnelle du kiosque, « la fiche », est un
document administratif : nominative, déclarée, modérée a posteriori. Elle n’est ni un blog ni un profil : c’est une
vitrine de foyer. Les Français de moins de trente ans se détournent du réseau national, qu’ils surnomment « le
Réseau des anciens », et économisent pour l’accès international, dont les jeunes cadres font l’acquisition comme
on achetait autrefois une grosse cylindrée : marqueur social et porte ouverte sur le monde. L’inégalité numérique
française n’est plus l’exclusion des non-connectés : c’est l’âge et l’argent de la frontière.

# IX. 2007-2008 — La brèche juridique

## Le recours du consortium

La sortie du kiosque ne vient ni de la rue ni de la technique : elle vient du droit. Le 12 juillet 2007, le
Conseil d’État, saisi par un consortium d’éditeurs, d’universités et de petites entreprises, rend une décision
d’assemblée sur le recours formé contre le refus de l’opérateur d’agréer des services français accessibles hors
kiosque. Le litige initial est modeste : une société éditrice d’un service de cours en ligne, soutenue par des
universités et des éditeurs de logiciels libres, avait demandé l’autorisation de proposer son service aux abonnés
du réseau national sans numéro de service, sans prélèvement à la minute et sans inscription au registre. Refusée
par l’opérateur au nom du cahier des charges du service public, la demande avait été portée devant le juge
administratif.

Le Conseil d’État, par une décision inspirée du droit de la concurrence et du droit des réseaux, censure le refus :
l’existence d’un service public de la facturation ne justifie pas une interdiction générale de proposer des
services en ligne gratuits ; la liberté du commerce et de l’industrie, combinée aux engagements européens de la
France, impose d’agréer les services qui ne revendiquent ni le paiement ni l’identification. La décision est
saluée comme le « droit de sortir du kiosque ». Elle ouvre la zone libre — un Internet à deux vitesses : une zone ouverte, plus innovante mais moins
protectrice, et une zone de confiance où l’État, les banques et les grandes plates-formes échangent identité et
responsabilité contre des garanties.

L’opérateur obéit, comme les administrations publiques obéissent aux grandes décisions du Conseil d’État : avec
lenteur et exhaustivité. La direction du registre rédige un statut de « service libre agréé » ; la facturation à la
minute, inscrite au contrat de service public depuis 1997, n’est pas abrogée mais aménagée : les démarches
administratives et les services de confiance conservent l’identité vérifiée et le paiement intégré, et la zone
libre s’étend d’année en année, service par service. La brèche de 2007 ne détruit pas le régime : elle l’ampute de
sa prétention à l’exclusivité. Le kiosque cesse d’être une enveloppe ; il devient une zone — la plus sûre, la plus
facile, et désormais la plus optionnelle.

# X. 2008-2010 — Le scandale et la commission

## Le choc de la comparaison

La brèche juridique ouvre la porte à ce que la frontière avait empêché : la comparaison. Dès 2008, les services
libres agréés prolifèrent — d’abord les plus simples : pages d’information, forums, magazines en ligne. Les jeunes
Français y accèdent par les abonnements internationaux de leurs employeurs ou des points d’accès publics. La
comparaison est brutale. Le Web mondial de 2008 offre la vidéo en flux continu, les réseaux sociaux généralistes,
les cartes, les moteurs qui répondent en une requête. Le réseau national offre des services certifiés, une
navigation en pages reformées et des fiches déclarées. La différence n’est pas seulement de richesse : c’est une
différence de nature. L’un est un lieu que l’on habite ; l’autre un guichet que l’on fréquente.

L’opinion publique bascule en deux hivers. L’hiver 2008-2009, les mobilisations étudiantes pour « l’illimité
total » — le slogan est de la génération montante, qui n’a pas connu les messageries roses et ne comprend pas
pourquoi la mer coûte — occupent les universités raccordées à RENATER et descendent dans la rue par dizaines de milliers. Le mouvement, sans leader, organise ses cortèges par messageries interposées et publie ses textes sur les
services libres naissants. Il obtient satisfaction partielle : l’abonnement international illimité pour les
18-25 ans, inscrit dans la loi de finances de l’hiver 2009, est mal financé et diversement appliqué.

Puis vient l’hiver 2009-2010, celui du scandale. Une enquête journalistique, « Les dossiers du K », révèle que
la direction du registre a conservé, au-delà des exigences légales, des journaux de connexion nominatifs couvrant
plusieurs années — les traces de qui a consulté quoi, quand et combien de temps. L’enquête établit que ces fichiers
ont servi à des vérifications fiscales et à des recherches administratives ; elle ne prouve pas d’usage politique
direct, mais elle inventorie les demandes d’accès émanant de différentes administrations. La CNIL, saisie, rend un
rapport public critique ; le gouvernement nomme une commission d’enquête parlementaire. Le mot « fichage » fait
le reste : dans un pays qui avait mis trente ans à solder le vieux souvenir des fichiers de police, la révélation
qu’un opérateur public a tenu le journal de bord de la nation connectée provoque une secousse politique comparable
à l’affaire des écoutes.

## La commission Pernelle

La réponse institutionnelle est, une fois encore, une commission — mais celle-ci diffère de toutes les précédentes :
elle est présidée par une femme, Geneviève Pernelle, conseillère d’État, ancienne directrice de la CNIL, et son
mandat n’est pas de sauver le kiosque mais d’en dresser l’inventaire. Pendant dix-huit mois, la commission Pernelle
auditionne, publie ses notes sur les services libres, chiffre le coût de la minute, reconstitue l’histoire des
fichiers de connexion et évalue les alternatives. Son rapport, remis en 2011, est un monument d’ingénierie
constitutionnelle appliquée : il propose un « statut des données de connexion » — conservation limitée, usage
judiciaire strict, interdiction de la revente —, la séparation comptable du kiosque et du réseau, et un calendrier
de sortie de la facturation à la minute sur dix ans.

Le rapport Pernelle ne sera appliqué que partiellement — la séparation comptable et le statut des données, oui ;
le calendrier de sortie, jamais. Mais il change la nature du débat : après 2011, défendre la minute IP n’est plus
possible dans les termes de la vertu publique. Le rapport établit une distinction qui s’impose à tous : le réseau
national a donné à la France des services publics en ligne d’une qualité mondiale, une identité numérique
administrative précoce et une protection réelle contre les dérives du Web marchand ; il lui a coûté sa place dans
la création du réseau mondial, deux fois le prix de l’accès pour trois fois moins d’usage, et une culture de la
surveillance administrative du réseau. Le bilan est tenu pour exact par ses partisans comme par ses adversaires —
c’est précisément ce qui rend la suite indécidable, et la question politiquement inépuisable.

## Ce que la France a exporté

Paradoxe final de cette décennie : pendant que la France s’enfermait, son modèle s’exportait. Le registre des
services, la responsabilité de l’intermédiaire, l’identification des éditeurs, la facturation à l’usage — le
dispositif complet du kiosque IP — deviennent, au tournant des années 2010, la matrice des régulations qui
s’écrivent partout ailleurs. L’Allemagne adopte un registre des éditeurs (Impressum) pour les services en ligne ;
la Commission européenne, dans sa directive commerce électronique, reprend la gradation française de la
responsabilité des intermédiaires ; les plateformes américaines, sous pression parlementaire, instaurent des
vérifications d’identité des éditeurs commerciaux. Le monde s’est converti à la doctrine du fichier — mais par la
voie des plateformes privées, non par celle de l’opérateur public. La France, pionnière du régime, n’en tire ni
bénéfice industriel ni autorité normative : ses instruments ont été réécrits en droit allemand, en droit européen
et en conditions d’usage américaines. Elle a fourni la jurisprudence ; d’autres ont vendu la plateforme.

C’est la leçon que les manuels retiendront : le Minitel n’a pas perdu contre l’Internet parce qu’il était fermé —
l’Internet mondial, à la même époque, apprenait lui-même à fermer. Il a perdu parce que la fermeture, pour être
durable, doit être propriétaire. Un guichet public peut absorber un réseau ; il ne peut pas l’être à lui seul. La
République avait construit le port ; le port a protégé la France pendant quinze ans ; mais les navires, à la fin,
appartenaient à d’autres.

# XI. 2010-2012 — La double vitesse assumée

## Le pays au complet

À l’aube des années 2010, le réseau français est un système achevé et un système divisé. Le réseau national — le
kiosque et sa zone de confiance — compte huit millions de fiches déclarées, la totalité des démarches
administratives en ligne, la banque, la presse, la grande distribution et la santé. La zone libre, ouverte par la
décision du Conseil d’État de 2007 et étendue depuis, accueille les services gratuits : blogs, forums, magazines,
encyclopédies collaboratives. L’accès international reste, lui, un péage — aménagé, plafonné, socialisé pour les
jeunes et les bas revenus par les lois de 2009, mais péage. Le Minitel 3, retiré de la distribution en 2009,
survit dans les foyers comme le terminal des démarches ; le « boîtier libre », adaptateur branché sur le
téléviseur, donne aux services libres l’accès au salon. La France vit avec deux Internets : un espace public
administré et un espace ouvert subventionné, séparés par une frontière tarifaire que plus personne ne sait
justifier entièrement, mais que personne non plus ne sait abroger sans coûts.

Les élections de 2012 font de cette frontière l’un des thèmes de la campagne. Le candidat sortant la défend comme
un acquis social — la zone de confiance protège les faibles, la facturation finance le service public — ; le
challenger de gauche promet « l’illimité pour tous en dix-huit mois » ; les petits partis libertariens du réseau font de l’abrogation du kiosque leur unique programme. Le débat télévisé de l’entre-deux tours comporte, pour la
première fois, une séquence entière sur la tarification du réseau. La campagne contraint le sortant : la loi de « convergence numérique », votée en mars 2012 dans les derniers jours de la législature, conserve la zone de confiance pour les services
publics et financiers, la zone libre devient la règle pour tout le reste, et l’accès international bascule dans un
abonnement universel au prix d’une redevance audiovisuelle augmentée. Le péage à la minute meurt en 2014, trente ans après l’ouverture du kiosque aux éditeurs privés — non aboli, mais fondu dans la redevance, c’est-à-dire
dans l’impôt.

Le paradoxe final s’accomplit alors : la France sort du kiosque par le haut. La redevance numérique, adossée à
l’audiovisuel public, fait de l’accès au réseau mondial un service public financé par tous et gratuit à l’usage.
Le réseau libre, débarrassé de la minute, explose ; les jeunes générations, qui avaient fui le réseau des
anciens, y migrent en masse. Mais la zone de confiance, elle, ne se vide pas : les démarches, la banque, la santé
y restent, parce qu’elle fonctionne mieux que tout ce que le monde libre propose. L’identité numérique
française — la ligne d’abonné devenue citoyenneté numérique — est copiée par l’Estonie, critiquée par les
libertaires, enviée par les administrations du monde entier. La France de 2014 possède ce qu’aucun autre pays
n’a réussi à construire : un Internet public complet, et une frontière intérieure que chacun franchit selon
ses moyens et ses convictions.

## Ce que vingt ans de minute ont fait à la France

Le bilan de l’expérience se mesure d’abord en retards. L’industrie du logiciel français, réduite à la gestion du
registre et de la facturation, a manqué la révolution du Web : pas de moteur français, pas de réseau social
français, pas de plateforme de commerce mondiale. Les créateurs du réseau national sont restés des éditeurs de
services ; les créateurs du monde, eux, sont allés ailleurs. La langue française du réseau, dense et fermée, a
manqué l’anglicisation générale — les francophones du Web mondial, en 2014, sont proportionnellement moins
nombreux qu’en 1999. Le coût cumulé du péage pour les ménages, chiffré par la commission Pernelle à plusieurs
dizaines de milliards d’euros sur la décennie, pèse dans les comparaisons de pouvoir d’achat ; le contenu national, lui, a prospéré à l’abri.

Mais le bilan comporte des acquis, et ils sont réels. La France de 2014 est le pays du monde où l’on fait ses
démarches en ligne le plus vite, le mieux et pour tous : l’identité de la ligne d’abonné, détestée des
libertaires, a rendu possible une administration électronique que les pays au marché pur n’ont pas su construire.
La presse française a traversé la crise du Web sans faire faillite — protégée par la minute, elle a appris à
vendre l’abonnement en ligne avant que la publicité ne s’effondre. Les services bancaires en ligne français sont
les plus sûrs du monde, par héritage de la zone de confiance. Et la conception française de la responsabilité des
intermédiaires — l’éditeur identifié, le sous-loueur responsable, la plateforme tenue de connaître ses auteurs —
s’est imposée au monde, quoique par des voies que la France ne maîtrisait plus.

Le décompte final des hommes est plus amer. Gérard Mallaval, mort en 2006, n’a pas vu la brèche : ses mémoires, publiés à titre posthume en 2008, s’achèvent sur la phrase de son rapport de 1991 : « Nous ne pouvons
pas empêcher la mer de monter. Nous pouvons construire le port. » Dolorès Le Bihan, revenue de son exil
d’Amsterdam pour présider le conseil scientifique de la zone libre, a dirigé la rédaction des protocoles
d’interopérabilité qui ont permis la bascule de 2013-2014. Bertrand Sarrazac, resté dans l’opérateur jusqu’au
bout, a fini administrateur de la redevance numérique. Raymonde Fabron est morte en 2003 ; son fichier, réformé
par la loi de 2011 sur les données de connexion, porte toujours son nom dans la nomenclature administrative —
le « fichier Fabron » que les manuels d’histoire du droit enseignent comme l’acte de naissance involontaire de
l’État plate-forme.

Aurélien Vasseur, l’auteur du mémorandum de 2000, est devenu professeur de réseaux au Conservatoire national des
arts et métiers. Il refuse les commémorations. À la journaliste qui lui demande, en 2014, ce qu’il a pensé de la
fin du kiosque, il répond : « Vous voulez dire la fin du péage ? Le kiosque, lui, est encore ouvert. Il attend
son prochain fournisseur. » La formule fait le tour des rédactions. Elle est exacte : la loi de 2012 n’a pas
démantelé la zone de confiance, elle l’a adossée à l’impôt. Le port de Mallaval n’a pas été détruit ; il a été
nationalisé une seconde fois.

# État final — 30 juin 2012

## Les institutions

Au 30 juin 2012, la République vit sous le régime numérique issu de la loi de convergence du printemps 2012, dont l’application s’étale jusqu’en 2014 : la zone de confiance regroupe les services publics, financiers et de santé
sous identité vérifiée ; la zone libre est la règle pour l’édition en ligne ; l’accès international est un
abonnement universel financé par la redevance. Le Conseil supérieur du numérique, issu de la fusion de l’Autorité
de régulation des télécommunications et de la commission du registre, arbitre les litiges de frontière. Le fichier
Fabron existe toujours, réformé par le statut des données de connexion de 2011 : conservation limitée à douze
mois, accès judiciaire encadré, interdiction des usages administratifs généraux. La CNIL, renforcée par la même
loi, dispose d’un pouvoir de sanction propre.

La date n’est pas neutre : le 30 juin 2012, dans cette branche, l’opérateur éteint les derniers points
d’accès vidéotex du kiosque historique — les numéros 3614 et 3615 d’origine, ceux des messageries et de
l’annuaire papier disparu. La cérémonie est discrète : quelques ingénieurs retraités à Issy-les-Moulineaux, un
communiqué de presse, et dans les foyers, la découverte que le vieux terminal beige du grenier ne répondra plus.
La boucle est bouclée : le réseau qui avait absorbé l’Internet meurt de la mort naturelle de sa couche la plus
ancienne, vingt ans après la divergence, et la France, connectée au monde par redevance, ne s’en aperçoit qu’à
peine.

## La société et l’économie

La société française de 2012 est une société administrativement numérisée et culturellement en retard. Huit
millions de foyers utilisent quotidiennement les services de confiance ; la génération des trentenaires est la
première à avoir grandi entière dans le réseau national, et sa culture — littéraire, fermée, nourrie de fiches et
de forums déclarés — est l’objet d’une littérature sociologique abondante. Les industries du réseau national
(presse, banque, services) emploient encore des dizaines de milliers de personnes et exportent peu. Le secteur
libre, jeune, emploie moins mais croît plus vite. La redevance numérique, outil de la sortie du péage, pèse sur
les foyers comme l’audiovisuel public y pesait — discrètement, uniformément, contestée mais inéligible au
démantèlement.

L’économie du logiciel français, elle, ne s’est pas reconstituée. Les tentatives de « réindustrialisation
numérique » des années 2010 échouent à reconstituer les équipes parties à l’étranger ; les capitaux manquent, la
culture de la plateforme n’existe pas, et le marché intérieur, ouvert depuis si peu d’années, offre aux nouveaux
entrants un terrain dominé par les services certifiés de l’opérateur et les licences américaines. La France
importe ses plates-formes, exporte ses ingénieurs, et conserve une avance mondiale dans exactement deux
domaines : l’administration électronique et la régulation des intermédiaires — l’un et l’autre hérités du
kiosque.

## Le monde

La place internationale de la France est celle d’une puissance réglementaire. Son modèle — identité vérifiée,
responsabilité des intermédiaires, paiement intégré — s’est diffusé par capillarité dans les législations
européennes et, par elles, dans les conditions d’usage des plateformes mondiales. Mais la France ne dispose
d’aucun des instruments industriels de ce modèle : les registres du monde sont tenus par des sociétés américaines
et chinoises. La diplomatie française du numérique, active dans toutes les enceintes multilatérales, défend une
cause originale — la « souveraineté des usagers » contre la « souveraineté des plateformes » — qui lui vaut
l’écoute des uns et l’agacement des autres. Le « French toll » n’est plus un contentieux commercial : c’est un
cas d’école dans les facultés, et un argument dans les débats américains et chinois sur la régulation — invoqué
tantôt comme preuve qu’un réseau peut être civilisé, tantôt comme avertissement de ce que coûte l’enfermement.

Trois questions ouvertes dominent l’état final. La première est celle de la zone de confiance : prolongée à tous
les services de santé puis d’éducation, elle soulève la question du profilage administratif — l’État qui connaît,
par sa ligne, les usages scolaires et médicaux de chacun. La deuxième est la frontière linguistique : la
production culturelle française du réseau, dense et enfermée, attend sa découverte par le monde — ou sa
disparition silencieuse. La troisième est la plus profonde : la France a prouvé qu’un État peut administrer
l’intermédiation ; elle n’a pas prouvé qu’il peut l’inventer. Le réseau national a civilisé l’accès ; la création,
elle, a eu lieu ailleurs. Cette asymétrie — la régulation sans l’innovation — est l’héritage indécidable que la
République portera dans la décennie suivante.

# Conclusion — Ce que la France a gagné, perdu et déformé

La France gagne une avance administrative mondiale. L’identité numérique par la ligne d’abonné, la déclaration des
éditeurs, la responsabilité graduée des intermédiaires, le paiement intégré à la facture publique : ce dispositif,
né du prolongement du kiosque, a donné au pays les services en ligne les plus sûrs et les plus complets du monde
occidental, une presse qui survit à la crise du Web, des banques en ligne inégalées et une doctrine de régulation
que le monde entier finira par reprendre — à ses dépens, puisqu’il la paiera aux plateformes privées ce que la
France l’a payé à son opérateur public.

Elle perd sa place dans la création du réseau. Aucun moteur, aucune plateforme, aucun réseau social, aucune
langue d’usage mondial ne sort de vingt ans de kiosque IP ; une génération d’ingénieurs et de fondateurs a appris
son métier à l’étranger ; la culture française du réseau, dense et fermée, a manqué la conversation mondiale. Le
coût cumulé du péage — les dizaines de milliards de minutes facturées — a pesé sur les ménages comme une fiscalité
invisible, et la sortie par la redevance de 2012 n’effacera pas vingt ans de surcoût.

Elle déforme, enfin, l’idée même de service public. Le kiosque IP a démontré qu’un État peut être une
plateforme — tenir le registre, la facture et la confiance — et cette démonstration, en s’exportant, a changé la
nature des États eux-mêmes. Mais il l’a démontré par la voie du fichier : l’identité de redevable plutôt que de
citoyen, la responsabilité par l’identification plutôt que par la publication, la confiance par la frontière
plutôt que par la transparence. Le port de Mallaval a protégé la France ; il l’a aussi tenue à quai. Le jour où
les derniers points d’accès du Télétel s’éteignent, le 30 juin 2012, la machine qui avait absorbé l’Internet
repose entière : le registre, la zone de confiance, la redevance. La mer, elle, n’a jamais appartenu à personne —
et c’est bien ce que la République, depuis 1991, n’a pas voulu comprendre.

## Limites de construction

Le socle historique, les sources vérifiables et la liste des éléments propres à cette uchronie sont détaillés
dans le fichier `sources.md` du dossier du scénario. Les faits établis avant 1991 — le kiosque Télétel, la
création de France Télécom, la montée en puissance de RENATER — sont réels ; la note Mallaval du 14 mars 1991, le
projet Portique, l’affaire Altern B, l’affaire Vasseur, la commission Duflot, la commission Pernelle, la loi de
convergence de 2012 et tous les personnages fictifs cités appartiennent à la branche alternative.

