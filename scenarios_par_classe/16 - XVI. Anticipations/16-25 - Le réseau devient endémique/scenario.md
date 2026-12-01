# Le réseau devient endémique

## Prologue — L’Internet après l’innocence

Le 18 février 2032, à 6 h 40, Maud Lhéritier regarde disparaître d’un tableau de supervision le dernier foyer d’une infection qui a paralysé pendant trois jours les
terminaux de livraison de la région lyonnaise. À 6 h 47, le même tableau signale neuf nouveaux foyers dans des copropriétés de Villeurbanne, un garage de Vénissieux et
les passerelles de deux sous-traitants. Le code n’est pas le même. Les machines touchées ne sont pas du même fabricant. Les équipes viennent pourtant de démontrer que les
neuf réseaux ont été réensemencés par les conséquences du nettoyage qu’elles croyaient achevé.

La découverte ne signifie pas qu’un programme a appris à penser. Elle ne révèle ni conscience cachée dans les centres de données, ni volonté unique distribuée entre les
caméras et les voitures. Elle établit quelque chose de moins spectaculaire et de plus difficile à combattre : plusieurs populations de logiciels malveillants, incapables
de se commander les unes les autres, assurent désormais ensemble leur survie.

Une famille ouvre un passage qu’une deuxième sait exploiter. Une troisième vole des identifiants qui seront revendus, échangés ou simplement abandonnés sur un serveur.
Une quatrième conserve dans des équipements rarement inventoriés l’adresse de machines nettoyées. Des opérateurs criminels, des automatismes rudimentaires et quelques
nœuds capables d’analyse locale utilisent les traces laissées par les autres. Personne n’a conçu l’ensemble. L’ensemble se maintient tout de même.

Les spécialistes français choisissent bientôt un vocabulaire emprunté aux épidémiologistes. Ils parlent d’hôtes, de réservoirs, de vecteurs, de populations naïves et
d’événements de superpropagation. L’image est imparfaite, car un certificat peut être révoqué en une seconde et une route Internet retirée en quelques minutes. Elle
permet toutefois de nommer la propriété qui change l’histoire : pour cent foyers persistants éliminés, plus de cent autres finissent par apparaître ailleurs.

Le réseau mondial ne s’éteint pas. Il apprend, par décisions humaines successives, à se fermer. Les opérateurs filtrent des préfixes, les entreprises n’acceptent plus que
des partenaires attestés, les usines retirent leurs passerelles et les États transforment les interconnexions en postes-frontières. En six ans, l’universalité d’Internet
cesse d’être une évidence technique pour devenir une permission politique, coûteuse et révocable.

## Repères historiques établis avant la divergence

L’Internet du début des années 2020 dépend déjà d’une accumulation d’équipements dont la durée de vie excède souvent celle de leur support logiciel. Les box domestiques,
caméras, enregistreurs, NAS, téléviseurs, automates, bornes de recharge et passerelles industrielles n’obéissent pas à un propriétaire unique. Certains reçoivent des
mises à jour automatiques pendant des années ; d’autres conservent un mot de passe d’usine ou un firmware que plus personne ne sait reconstruire. Le NAT et le CGNAT
rendent de nombreux appareils IPv4 difficiles à joindre directement depuis l’extérieur, sans pour autant assainir le réseau local qui les abrite. IPv6 offre une
connectivité plus directe, mais un pare-feu stateful correctement configuré continue de protéger les hôtes qui n’exposent aucun service inutile. La vulnérabilité vient
moins d’un protocole isolé que des configurations, des relations de confiance et de l’inégale capacité à administrer des parcs immenses.

Le 21 octobre 2026 fournit une répétition générale dont les gouvernements retiendront surtout la mise hors ligne. Deux vulnérabilités critiques de PHP permettent
l’exécution de code à distance sans authentification sur des versions très répandues. Des informations techniques et un code de démonstration circulent avant la
publication complète des correctifs. La faille menace des applications fondées sur WordPress, MediaWiki, Magento, Joomla, Laravel et de nombreux développements internes.
Les alertes américaines, britanniques, européennes et nationales recommandent de corriger immédiatement ou de suspendre les services exposés.

Aux Pays-Bas, le centre national de cybersécurité retire préventivement son propre site du réseau. Des pages parlementaires et administratives deviennent inaccessibles,
tandis que d’autres pays européens ferment une partie de leurs services. Au Japon, la Première ministre Sanae Takaichi invite publiquement les exploitants à préparer
l’application du correctif et à interrompre les fonctions qu’ils ne peuvent sécuriser à temps. Des plates-formes commerciales, des services publics et des communautés en
ligne entrent en maintenance d’urgence. Pendant quelques heures, la réussite se mesure au nombre de pages que l’on a eu le courage de rendre indisponibles.

La même journée montre que le problème ne se limite pas au Web en PHP. GitLab corrige une vulnérabilité d’exécution de code non authentifiée affectant les installations
autohébergées jusque dans des versions dont la lignée remonte à 2014. Node.js publie des versions de sécurité contre, entre autres défauts, une exécution de code liée au
décodage Brotli et des contournements de validation TLS. La version 1.107.0 de LiteLLM, distribuée sous forme de paquets Python et d’images de conteneurs, contient un
voleur d’identifiants et un chargeur de code malveillant après la compromission de sa chaîne de publication. L’installation suffit à exposer des secrets ; l’import
explicite du logiciel n’est pas nécessaire pour tous les effets observés.

Railway suspend alors les déploiements pendant qu’il enquête sur un accès anormal aux systèmes qui stockent les variables d’environnement de ses clients. D’autres
hébergeurs et fournisseurs de bases de données révèlent des intrusions prolongées, imposent des rotations de secrets ou interrompent leur activité. La simultanéité donne
au public l’impression d’un assaut coordonné alors que les incidents ont des causes, des auteurs et des calendriers différents. Cette confusion devient elle-même une
leçon : les mêmes identifiants, bibliothèques, images et consoles relient des sinistres indépendants.

L’affaire eMudhra frappe davantage les imaginations que des dizaines de bulletins techniques. Huit clés privées de certificats intermédiaires, censées être choisies dans
un espace de nombres presque inconcevable, se révèlent être de minuscules entiers, dont 4, 56, 66 et 237. Des chaînes de confiance utilisées pour prouver l’identité de
services doivent être révoquées et remplacées. Le nombre 4 devient une plaisanterie professionnelle, puis le symbole durable d’une vérité embarrassante : une architecture
cryptographique excellente ne compense pas une procédure de génération défectueuse.

Les incidents de 2026 sont contenus. Des correctifs sont appliqués, les services reviennent et les paquets compromis sont retirés. Ils accélèrent les inventaires, les
nomenclatures logicielles, la signature des artefacts et les obligations européennes de signalement. Ils répandent aussi une doctrine simple dans les états-majors de
crise : isoler d’abord, comprendre ensuite. Cette doctrine est efficace tant que chaque crise possède un début, un périmètre et une fin.

Entre 2027 et 2031, les objets capables de calcul local deviennent plus nombreux et plus hétérogènes. Les véhicules gardent des historiques de diagnostic, les robots de
manutention optimisent leurs trajets, les passerelles de bâtiment rapprochent données énergétiques et contrôle d’accès. Des boîtiers Android bon marché pilotent des
panneaux, des caisses, des capteurs agricoles et des chaînes de froid. Les accélérateurs destinés à l’inférence locale apparaissent dans des équipements qui resteront en
service dix ou quinze ans.

Cette puissance ne rend pas les objets conscients. Elle offre simplement, sur certains nœuds, assez de mémoire et de calcul pour classer un voisinage, tester plusieurs
chemins déjà connus ou redistribuer une tâche. Autour d’eux subsistent des millions de microcontrôleurs qui ne font que conserver un état, relayer un message ou attendre
leur prochaine connexion. La persistance devient une propriété du parc plutôt que de chaque machine. Un implant volatil peut disparaître à chaque redémarrage si un autre
appareil vulnérable le réinstalle avant la fin de la semaine.

Avant février 2032, les réponses restent pensées incident par incident. Un constructeur corrige sa gamme, un hébergeur renouvelle ses secrets, un opérateur réinitialise
ses box et un parquet saisit des domaines. Chaque opération peut être un succès complet dans son périmètre. Personne ne mesure encore la matrice de transmission entre les
parcs, parce que chaque ligne appartient à une entreprise, à une administration ou à une équipe différente.

Tous les événements et personnages postérieurs au point de divergence relèvent de cette branche contrefactuelle.

# I. Le point de divergence — Lyon et Paris, 18 février 2032

## La situation historique établie

Au début de 2032, les autorités européennes disposent de procédures éprouvées pour les vulnérabilités critiques et les attaques de grande ampleur. L’ANSSI coordonne les
administrations et les opérateurs les plus sensibles ; les CERT sectoriels échangent indicateurs et recommandations ; les FAI savent pousser des firmwares à des millions
de box. La directive NIS2, le règlement sur la cyberrésilience et les règles propres aux secteurs critiques ont amélioré la déclaration des incidents et la responsabilité
des fabricants. Les entreprises ont appris à segmenter, à conserver des sauvegardes hors ligne et à révoquer rapidement les certificats.

Ces progrès restent distribués selon les responsabilités juridiques. Un opérateur connaît ses équipements d’accès mais pas la caméra achetée par un syndic. Un
constructeur automobile connaît le logiciel homologué du véhicule mais pas le boîtier ajouté par un réparateur. Un hôpital inventorie ses postes et ses dispositifs
médicaux, sans toujours maîtriser les consoles de maintenance de ses prestataires. Les rapports mondiaux additionnent des machines compromises, pas les passages possibles
d’une population à l’autre.

En janvier, une campagne criminelle frappe des terminaux de logistique en Europe occidentale. Elle chiffre rarement les données et cherche surtout des identifiants de
maintenance, des jetons de VPN et des inventaires d’équipements. Plusieurs groupes opportunistes exploitent les accès revendus. Une famille ancienne de botnet réapparaît
sur des routeurs domestiques abandonnés par leur fabricant. Une autre infection se diffuse dans des boîtiers Android utilisés par des garages et des dépôts.

Rien de cela n’est inédit. Les équipes lyonnaises isolent les terminaux touchés, réinstallent les images approuvées et renouvellent les secrets. Les livraisons reprennent
avec des bordereaux papier et des appels téléphoniques. Le 16 février, l’incident semble clos.

## La divergence

Maud Lhéritier dirige à quarante-deux ans la réponse aux incidents d’un grand opérateur français. Elle a commencé par administrer des réseaux mobiles avant de rejoindre
l’équipe qui traite les compromissions de box et de passerelles professionnelles. Le 18 février, elle remarque que les neuf nouveaux foyers ne partagent aucun échantillon
de code avec l’infection nettoyée deux jours plus tôt. Ils partagent en revanche des relations administratives : même mainteneur, mêmes véhicules d’intervention, même
serveur de documentation hors ligne, mêmes fenêtres de synchronisation.

Elle appelle à l’ANSSI Sandrine Roget, épidémiologiste de formation devenue analyste de risques systémiques après la pandémie de Covid-19. Roget ne cherche pas un patient
zéro. Elle demande combien de foyers persistants chaque opération de remédiation semble indirectement engendrer dans les trente jours. La question paraît d’abord absurde
aux spécialistes des logiciels malveillants. Un correctif n’infecte pas une machine.

Le soir même, Nabil Ajroud, ingénieur de l’ARCEP chargé des données d’interconnexion, rapproche les journaux anonymisés de trois opérateurs. Les coupures ont déplacé les
flux de maintenance vers des accès de secours moins surveillés. Les réinitialisations ont obligé des techniciens à reconnecter des consoles nomades à des dizaines de
réseaux. Les révocations ont déclenché des procédures de récupération utilisant des adresses et des dépôts plus anciens. Chaque mesure a fermé une porte et accru
momentanément la pression sur deux autres.

Le 20 février, une cellule franco-belge reconstitue onze populations d’équipements et dix-sept mécanismes de passage. Les chercheurs n’emploient pas la fréquence des
paquets suspects, trop facile à gonfler, mais le nombre de nouveaux foyers capables de survivre au moins quatorze jours. Ils distinguent l’incidence, les nouveaux foyers,
de la prévalence, la part des parcs déjà compromis. Le premier calcul reste grossier. Sa valeur propre dominante dépasse légèrement un.

Personne ne proclame une pandémie informatique. Roget écrit seulement dans une note classifiée que « l’extinction globale n’est plus l’issue spontanée du système sous le
régime de remédiation actuel ». Autrement dit, les foyers détruits en produisent ou en réveillent davantage qu’ils n’en retirent. Le seuil ne vient pas d’une mutation
unique. Il résulte de la densité des parcs, de la réutilisation des accès, des chaînes de maintenance et de l’adaptation locale de quelques nœuds plus puissants.

Le 23 février, l’ANSSI fait recommencer les calculs sans les données françaises. Le seuil reste franchi. Le 24, les Belges retirent leurs données industrielles les plus
sensibles. Le seuil reste franchi. Le 25, un opérateur allemand révèle un parc de passerelles jusque-là absent du modèle. La valeur augmente.

La divergence tient à cette semaine et à cette propriété mesurée. Dans cette histoire, la matrice mondiale de transmission entre familles et populations d’équipements a
réellement franchi un nombre de reproduction effectif supérieur à un. Les méthodes habituelles continuent de fonctionner localement. Elles ne suffisent plus à ramener
l’ensemble vers l’extinction.

## Le nom que l’on refuse

Le 27 février, la cellule interministérielle de crise se réunit à l’hôtel de Beauvau. Le ministre de l’Intérieur refuse le mot « endémique », qui lui paraît annoncer une
capitulation. La représentante de la Santé rappelle qu’une maladie endémique n’est ni invincible ni uniformément présente. Elle est installée durablement dans une
population et exige un contrôle continu.

Maud Lhéritier préfère parler de « réensemencement croisé ». Les opérateurs comprennent ce terme et savent quoi chercher. Sandrine Roget insiste pour conserver l’analogie
épidémiologique dans les documents de travail, avec ses limites écrites en première page. Il n’y a ni organisme, ni contagion humaine, ni mutation aveugle. Il existe des
propriétaires, des contrats, des routes et des identités que l’on peut modifier beaucoup plus vite qu’une biologie.

La note finale porte le titre neutre d’« Incident multipopulation 32-1 ». Elle recommande un inventaire croisé de quatre-vingt-douze heures avant toute annonce publique.
Ce délai donne aux équipes le temps de comprendre. Il donne aussi aux infections le temps de circuler.

# II. Février-avril 2032 — Les victoires du nettoyage

## Trois millions de box

Le premier plan français cible les équipements que les grands opérateurs peuvent réellement administrer. Entre le 2 et le 6 mars, trois millions cent mille box reçoivent
un firmware renforcé, de nouvelles clés et une configuration qui ferme les interfaces inutiles. Deux cent vingt mille appareils trop anciens sont placés derrière des
filtres supplémentaires. Quarante-six mille doivent être remplacés.

L’opération réussit. Dans les parcs traités, la prévalence estimée chute de 7,4 % à moins de 0,3 %. Les flux de commande connus disparaissent et les tentatives de
reconnexion échouent. Les centres d’appels absorbent des centaines de milliers de demandes, mais la plupart des foyers ne perdent qu’une soirée de télévision ou de
téléphonie.

À Rennes, Loïc Hamon, responsable d’une équipe de supervision nocturne, fait afficher la courbe descendante sur l’écran principal. Les ingénieurs applaudissent
lorsqu’elle passe sous le seuil fixé. Hamon refuse de faire une photographie de groupe. Il sait déjà que les copropriétés équipées de routeurs achetés en commun et les
petites entreprises utilisant leur propre matériel ne figurent pas dans la victoire.

La distinction est d’abord jugée trop prudente. Une crise a besoin de résultats compréhensibles. Le gouvernement annonce que « le cœur des accès domestiques français a
été assaini ». La phrase est vraie dans son périmètre. Elle sera répétée plus tard comme une promesse sur tout le territoire.

## Les domaines saisis

Le parquet de Paris obtient la saisie de domaines utilisés par deux familles de malwares. Europol coordonne le retrait de serveurs en Allemagne, aux Pays-Bas et en
Tchéquie. Des hébergeurs transmettent des images de disques ; des chercheurs publient des outils de détection ; plusieurs opérateurs criminels perdent leurs accès.
Pendant neuf jours, les infections concernées ne reçoivent plus aucune consigne nouvelle.

Les analystes observent pourtant que la circulation ne cesse pas. Des routeurs conservent des listes anciennes. Des boîtiers de télévision relaient de courts messages
déjà mis en cache. Des NAS plus puissants comparent les réponses de plusieurs services publics et choisissent les adresses qui paraissent encore actives. Il ne s’agit pas
d’une stratégie globale, seulement d’automatismes redondants conçus à des époques différentes.

L’absence de centre protège l’écologie sans la rendre intelligente. Une population peut disparaître entièrement d’un pays et survivre dans des ports de plaisance, des
résidences secondaires ou des stocks jamais déballés. Lorsqu’elle revient, elle trouve d’autres familles qui ont entretenu les accès dont elle a besoin.

## L’usine de Cléon

Le 11 mars, l’usine de moteurs de Cléon isole son réseau de production après la détection d’un comportement anormal sur une passerelle de maintenance. La direction arrête
deux lignes, coupe les accès distants des fournisseurs et fait venir les équipes par rotations prolongées. Les automates de production ne sont pas infectés. La passerelle
qui traduit leurs données vers les outils de suivi l’est.

Élodie Bresson, automaticienne depuis dix-sept ans, refuse la réinstallation proposée par le prestataire tant que l’image n’a pas été reconstruite depuis une source
attestée. Le retard coûte plusieurs milliers de moteurs. Il évite de réintroduire un composant compromis depuis le serveur de déploiement du prestataire. Le 16 mars, la
production reprend à 62 % de sa cadence normale.

L’usine devient un exemple national de bonne réaction. Elle a segmenté, arrêté, vérifié et redémarré. On oublie que les ordinateurs portables des intervenants sont
repartis vers huit autres sites avant la découverte du serveur compromis. Deux de ces sites déclarent un incident en avril. Les six autres ne voient rien ou ne le
signalent pas.

## La flotte qui garde le foyer

Une entreprise de livraison alimentaire immobilise mille quatre cents utilitaires afin de renouveler les certificats de diagnostic. Les véhicules ne propagent aucun code
en roulant. Ils conservent dans leurs systèmes de maintenance des données et des jetons qui redeviennent actifs lorsqu’ils rejoignent un atelier. Cent dix-sept véhicules
affectés aux zones rurales ne passent pas par les dépôts centraux pendant l’opération.

Le 29 mars, l’un d’eux est réparé dans un garage indépendant près de Moulins. Le boîtier du garage se connecte ensuite au portail d’un équipementier, puis au réseau d’un
autocariste. Le saut entre catégories matérielles sera baptisé plus tard « zoonose de l’Allier ». Le terme fait sourire jusqu’à ce que les mêmes identifiants apparaissent
dans cinq départements.

Le véhicule n’est pas un cerveau ni même un relais actif permanent. Il est un vecteur : un objet mobile qui transporte une relation de confiance d’une population à une
autre. Son propriétaire a respecté le rappel dès qu’il en a eu connaissance. La lettre est arrivée six jours après son passage au garage.

## Le premier bilan

Le 3 avril, la France compte soixante-deux foyers persistants de moins qu’au début de mars dans les populations surveillées. Les ministres félicitent les opérateurs. Les
équipes ont réellement évité des arrêts d’hôpitaux, des pertes de production et des vols massifs d’identifiants. Leur travail n’est pas rendu inutile par ce qui suit.

Dans le même temps, cent quatorze foyers nouveaux apparaissent dans des populations jusque-là peu observées. Les statisticiens hésitent à comparer des nombres produits
par des méthodes différentes. Sandrine Roget refuse de convertir l’incertitude en optimisme. Elle écrit que l’incidence baisse là où l’on regarde le mieux et augmente aux
frontières de l’inventaire.

Le Conseil de défense commande un tableau national. Les préfets doivent recenser les parcs les plus homogènes, les mainteneurs partagés et les équipements dont le
fabricant n’existe plus. La demande produit quatre cents formats de réponse. La France découvre qu’elle sait compter les lignes téléphoniques, les véhicules et les
entreprises, mais pas les firmwares qui relient leurs vies ordinaires.

# III. Mai-août 2032 — Le retour par les bords

## Les syndics sans inventaire

Les premières réinfections massives apparaissent dans les immeubles collectifs. Les grands opérateurs ont nettoyé leurs box, mais les halls, parkings, chaufferies et
ascenseurs utilisent des équipements achetés par des syndics différents. Une caméra peut appartenir à la copropriété, l’interphone à un installateur, la chaudière à un
exploitant et la borne de recharge à une société tierce. Chacun possède un contrat ; personne ne possède le réseau comme un tout.

À Saint-Denis, la résidence des Moulins compte six cent vingt logements et onze armoires techniques. Sa gardienne, Christine Aveline, connaît mieux que le syndic les
entreprises qui détiennent les clés physiques. Elle accompagne pendant quatre jours les techniciens venus étiqueter les appareils. Ils trouvent trois modems cellulaires
oubliés, deux routeurs installés après un dégât des eaux et un enregistreur vidéo qui n’apparaît sur aucune facture récente.

L’enregistreur redémarre proprement lorsqu’on le débranche. Il est réinfecté dix-neuf minutes après sa remise en ligne par une caméra du parking restée sur un segment
séparé. La caméra est trop ancienne pour recevoir le correctif du fabricant. Son remplacement nécessite un vote de copropriété parce que le devis dépasse le mandat du
conseil syndical. Le prochain vote est prévu en septembre.

La préfecture peut ordonner une coupure, pas acheter légalement l’appareil à la place des copropriétaires sans procédure. Le bailleur social voisin accepte de remplacer
son parc en urgence. La résidence privée reste derrière un filtrage provisoire. La géographie sanitaire commence à suivre les statuts de propriété plutôt que les rues.

## Le réservoir derrière le NAT

Les ingénieurs constatent que le NAT44 et le CGNAT ont ralenti l’arrivée initiale de certaines familles. De nombreux équipements domestiques n’étaient pas directement
joignables depuis Internet. Une fois un foyer installé sur le réseau local, le même isolement gêne l’observation et l’assainissement à distance. Le FAI voit des flux
sortants agrégés, pas la caméra qui réinfecte le NAS après chaque redémarrage.

Les défenseurs proposent des sondes installées dans les box. Les associations de consommateurs exigent que leur code soit public et que les données restent locales. La
CNIL rappelle qu’observer la topologie d’un foyer peut révéler des horaires, des habitudes et des dispositifs médicaux. Le débat n’oppose pas simplement la vie privée à
la sécurité. Une sonde compromise deviendrait elle-même un moyen de cartographier des millions de logements.

Nabil Ajroud défend une solution minimale : la box attribue des classes de comportement sans conserver le nom ni le contenu des appareils. Les opérateurs estiment que les
faux positifs rendront le dispositif inutilisable pour le grand public. Un essai commence dans douze mille foyers volontaires. Il détecte beaucoup de téléviseurs bavards
et peu d’infections certaines.

Dans les communes où la fibre est récente et les box homogènes, les correctifs restent rapides. Dans les maisons équipées au fil des années par plusieurs occupants,
chaque réseau devient une petite fouille archéologique. La fracture ne sépare pas les villes modernes des campagnes arriérées. Elle oppose surtout les parcs connus aux
assemblages sans responsable durable.

## Le mauvais procès d’IPv6

En juin, une chaîne d’information affirme qu’IPv6 a « supprimé les murs d’Internet ». La formule se répand après l’infection visible de capteurs municipaux adressés en
IPv6. Plusieurs maires demandent le retour forcé à IPv4. Des prestataires vendent en urgence des boîtiers prétendant restaurer la sécurité par traduction d’adresses.

L’ANSSI publie une note ferme. IPv6 n’expose pas automatiquement un service ; un pare-feu stateful correctement configuré bloque les connexions entrantes non sollicitées.
Dans les cas étudiés, un agent déjà présent sur le LAN découvre ses voisins par les mécanismes locaux et les relations de service. Il n’a pas parcouru l’immense espace
d’adresses depuis l’extérieur.

La précision technique arrive trop tard pour les conseils municipaux qui ont voté des achats. Le marché des « pare-feu de retour » prospère pendant six mois. Certains
appareils améliorent réellement la segmentation. D’autres ajoutent une console d’administration vulnérable et deviennent une nouvelle population naïve.

Maud Lhéritier comprend que la crise sélectionne aussi les mauvaises solutions. Chaque peur ouvre un marché rapide. Chaque marché rapide déploie des équipements homogènes
avant que les équipes aient le temps d’en éprouver la maintenance. La réponse économique peut donc fabriquer le prochain réservoir.

## Juin à La Rochelle

Le port de La Rochelle impose le 14 juin une fenêtre de quarantaine aux systèmes embarqués qui demandent un accès de maintenance à quai. Les navires continuent d’entrer,
mais leurs réseaux ne se raccordent plus directement aux prestataires locaux. Des bornes intermédiaires copient les données nécessaires après vérification. La procédure
ajoute entre deux et six heures à certaines escales.

Un armateur refuse d’abord ce coût et détourne deux navires vers Bilbao. Une semaine plus tard, le terminal espagnol adopte une règle comparable. Les assureurs commencent
à demander la preuve d’une séparation entre navigation, cargaison, équipage et maintenance. Les capitaines transportent désormais autant de certificats numériques que de
documents douaniers.

Le 28 juin, un vraquier dont la passerelle de maintenance est propre apporte pourtant un foyer dans le réseau d’un frigoriste. Le vecteur est la tablette d’un contrôleur
indépendant, utilisée le mois précédent à Tanger. La tablette n’exécute aucun malware visible pendant le contrôle. Elle synchronise le soir une configuration qui réactive
un compte ancien.

Le port ferme le compte et remplace la tablette. L’incident est maîtrisé en trente-six heures. Le frigoriste perd trois jours d’activité et licencie neuf salariés
intérimaires. La victoire sanitaire possède déjà une comptabilité sociale.

## Le chiffre qui ne baisse plus

Le 31 juillet, le tableau européen agrège pour la première fois l’incidence de foyers persistants plutôt que les volumes d’alertes. Les méthodes demeurent imparfaites,
mais la tendance résiste à toutes les corrections raisonnables. Chaque semaine, les équipes éteignent entre 8 et 12 % des foyers connus. Chaque semaine, un nombre
comparable ou supérieur apparaît dans des populations voisines.

La prévalence globale n’explose pas. Elle forme un plateau irrégulier autour duquel les pays racontent des histoires différentes. Les ministres y voient la stabilisation.
Les épidémiologistes y voient l’endémie. Les opérateurs y voient une dette d’intervention qui ne se résorbe plus.

Le 8 août, Sandrine Roget présente au Conseil de l’Union une carte sans couleurs nationales. Elle montre des métapopulations : box gérées, caméras d’un installateur,
flottes de véhicules, terminaux logistiques, passerelles d’usine, consoles hospitalières. Les frontières les plus fortes suivent les contrats de maintenance. Les passages
les plus dangereux suivent les techniciens, les images de provisionnement et les comptes de secours.

Un diplomate lui demande quel pays est la source. Roget répond qu’une source unique n’existe plus. Plusieurs États abritent de grands réservoirs, plusieurs entreprises
entretiennent des vecteurs et plusieurs groupes criminels exploitent le tout. Attribuer un foyer ne suffit pas à interrompre sa transmission.

# IV. Septembre-décembre 2032 — La France met les réseaux en quarantaine

## Le décret des équipements orphelins

Le 2 septembre, le gouvernement adopte le décret sur les équipements connectés sans support actif. Les opérateurs doivent identifier les catégories qu’ils peuvent
reconnaître, avertir leurs clients et restreindre progressivement leurs communications. Les fabricants disparus n’ont évidemment personne pour recevoir l’injonction.
L’État crée donc un fonds de remplacement financé par une contribution sur les nouveaux équipements connectés.

Le dispositif est populaire tant qu’il paraît gratuit. Les devis révèlent rapidement que remplacer une caméra signifie parfois refaire un câblage, une alimentation et un
contrat de surveillance. Les petites communes doivent choisir entre la vidéoprotection, la chaudière de l’école et les capteurs du réseau d’eau. Les entreprises
contestent la contribution devant le Conseil d’État.

À Châteauroux, le directeur informatique municipal, Philippe Genty, coupe cent trente-quatre caméras dont le modèle n’est plus supporté. La police municipale proteste
après une série de vols de vélos. Les défenseurs des libertés publiques notent que les rues continuent de fonctionner sans enregistrement permanent. Le maire promet un
remplacement sous trois mois. Il n’en obtiendra le budget que neuf mois plus tard.

Le décret réduit les foyers visibles dans les collectivités les mieux organisées. Il pousse aussi des propriétaires à dissimuler des appareils afin d’éviter leur
restriction. Des forums expliquent comment leur faire imiter le trafic d’un équipement autorisé. La quarantaine crée sa première contrebande.

## Les listes de confiance

Les banques, les hôpitaux et les industriels cessent progressivement d’accepter les connexions de partenaires sur la seule base d’un identifiant valide. Ils demandent une
attestation de version, une preuve d’inventaire et un historique récent de remédiation. Les grands groupes peuvent produire ces documents. Un artisan équipé d’un logiciel
métier ancien ne le peut pas toujours.

La société Ateliers Bréhat fabrique à Paimpol de petites pièces pour trois chantiers navals. Son réseau est propre, mais sa machine de mesure utilise un système que le
fournisseur ne certifie plus. Deux donneurs d’ordre suspendent les échanges automatisés. Les plans arrivent alors sur un poste dédié, sont vérifiés, puis transférés
manuellement vers l’atelier.

La procédure réduit le risque et double le temps administratif de chaque série. La dirigeante, Marion Le Guellec, embauche un technicien qu’elle ne peut rentabiliser que
si les commandes continuent. Un concurrent plus grand obtient une attestation en trois semaines. La sécurité accélère une concentration industrielle que personne n’a
votée.

L’ARCEP propose un droit à la connexion dégradée. Un partenaire non attesté pourrait accéder à des passerelles limitées, sans être entièrement exclu. Les entreprises
sensibles répondent qu’une obligation d’ouverture transférerait vers elles la responsabilité du risque. Le débat préfigure la nouvelle politique des frontières
numériques.

## La nuit des certificats

Le 19 octobre, une autorité de certification européenne découvre qu’une partie de son infrastructure d’administration a été atteinte plusieurs semaines auparavant. Aucune
preuve ne montre que sa clé racine a été extraite. L’absence de preuve ne suffit plus. Les navigateurs et systèmes d’exploitation préparent une défiance accélérée.

Le souvenir d’eMudhra et de ses minuscules clés privées revient dans tous les articles. En 2026, la révocation avait réparé une faute spectaculaire. En 2032, le doute
porte sur les journaux qui devraient prouver qu’aucune signature frauduleuse n’a été émise. Or certains journaux dépendent d’outils de collecte présents dans la chaîne
compromise.

Pendant la nuit du 21 octobre, des entreprises françaises perdent la confiance automatique dans des certificats pourtant légitimes. Des applications internes refusent de
communiquer. Des administrateurs restaurent manuellement des exceptions pour maintenir la paie, les stocks et les soins. Chaque exception affaiblit la frontière que la
révocation voulait protéger.

À l’hôpital de Tours, Hélène Kervadec, responsable des systèmes biomédicaux, autorise pendant six heures une chaîne de certificats ancienne sur une passerelle isolée.
Sans cette décision, les résultats de laboratoire auraient dû être saisis à la main. Elle fait placer deux personnes devant les journaux et signe l’exception sur papier.
L’hôpital reste ouvert.

Le lendemain, un audit lui reproche d’avoir contourné la politique centrale. Kervadec répond que la politique centrale ne transfusait personne à trois heures du matin. La
phrase circule parmi les administrateurs de garde. Elle résume le conflit entre la preuve parfaite et la continuité réelle.

## La zone orange

En novembre, la France adopte trois niveaux de relation réseau. La zone verte regroupe les parcs attestés, inventoriés et surveillés. La zone orange admet des équipements
imparfaitement connus derrière des passerelles dédiées. La zone rouge refuse toute connexion directe et n’autorise que des transferts contrôlés.

Ces couleurs ne s’appliquent pas à des territoires entiers. Une usine peut être verte, son sous-traitant orange et le réseau invité de sa cafétéria rouge. Un foyer
domestique peut accéder au Web public tout en étant exclu d’un service professionnel sensible. Les frontières traversent les bâtiments, les entreprises et parfois un même
câble.

Les opérateurs apprécient la lisibilité du système. Les juristes demandent qui décide de la couleur, selon quelles preuves et avec quel recours. Les syndicats craignent
que des salariés à distance soient licenciés parce que leur domicile reste orange. Les associations rurales montrent que le remplacement prend plus de temps là où les
installateurs sont rares.

Le gouvernement promet que la zone rouge sera temporaire. Maud Lhéritier ne conteste pas cette promesse en public. Ses modèles montrent déjà que plusieurs populations ne
pourront pas être assainies avant la fin de leur durée de vie matérielle. Temporaire peut vouloir dire dix ans.

# V. Janvier-juin 2033 — L’Europe des cordons sanitaires

## Le traité qui ne dit pas frontière

Le 12 janvier 2033, les ministres européens des Télécommunications se réunissent à Bruxelles après trois réintroductions successives dans des réseaux administratifs.
Personne ne souhaite rétablir des frontières nationales sur l’Internet européen. Tous veulent pouvoir refuser rapidement les routes, les certificats ou les services d’un
opérateur qui ne fournit pas de garanties suffisantes. Le compromis prend le nom de mécanisme de continuité numérique coordonnée.

Il impose la publication d’un état sanitaire des grands systèmes autonomes et une procédure commune de quarantaine. Un AS ne devient pas propre parce qu’il affirme avoir
corrigé ses serveurs. Il doit décrire les populations retirées, les routes maintenues et la période d’observation. Les informations sensibles sont déposées auprès
d’autorités nationales, puis résumées pour les partenaires.

Les Pays-Bas défendent une transparence élevée, héritée des coupures assumées de 2026. L’Allemagne exige que les attestations ne donnent pas à un concurrent la carte d’un
réseau industriel. La France propose que la preuve porte sur les procédures plutôt que sur l’inventaire complet. Les États baltes réclament une exception pour les réseaux
indispensables à leur défense.

Le texte adopté ne résout pas ces contradictions. Il crée une grammaire commune pour les négocier. Le 4 février, le premier opérateur régional est placé en quarantaine
européenne pendant trente-six heures. Ses clients découvrent que l’accès national fonctionne encore tandis que plusieurs services étrangers deviennent injoignables.

La coupure ciblée évite une fermeture générale. Elle ruine néanmoins un vendeur de billets dont la base de paiement est hébergée de l’autre côté du cordon. L’entreprise
n’était ni infectée ni mal administrée. Elle se trouvait seulement derrière une frontière que son contrat n’avait jamais envisagée.

## La centralisation, poison et remède

Le printemps confirme que la centralisation n’a pas d’effet unique. Un grand FAI scandinave impose en quatre heures un firmware à tout son parc et réduit presque à zéro
une flambée de routeurs. Un opérateur d’Asie centrale, organisé autour de deux équipementiers et d’une console commune mal sécurisée, transforme la même homogénéité en
événement de superpropagation.

Dans le premier cas, une équipe compétente possède l’inventaire, les clés et la faculté contractuelle d’agir. Dans le second, une image de provisionnement compromise
atteint en une nuit des centaines de milliers d’abonnés. La richesse nationale explique moins l’écart que la qualité de l’exploitation, l’âge du parc et la capacité à
reconnaître une erreur.

En France, les quatre grands opérateurs nettoient leurs équipements gérés plus vite que la plupart des pays européens. Les régies locales, les réseaux de collectivités et
les installations privées demeurent plus inégaux. Une même commune peut disposer d’une fibre résidentielle presque saine et d’un réseau d’eau relié par des modems vieux
de quinze ans.

Loïc Hamon résume la situation devant une commission sénatoriale : « Nous savons soigner ce qui nous appartient. » La phrase n’est pas une esquive. Elle désigne la limite
centrale de l’action publique : la sécurité suit les droits d’administration, pas l’importance sociale de l’équipement.

## L’image de mars

Le 7 mars, un grand intégrateur européen publie une image de mise à jour destinée à des passerelles de bâtiment. La signature est valide, la chaîne de diffusion conforme
et les contrôles automatisés satisfaits. Un composant de construction récupéré dans un dépôt interne a pourtant été altéré après le vol d’un compte de service. L’image
devient le plus grand événement de superpropagation depuis la divergence.

Des écoles, des bureaux et des centres commerciaux reçoivent le logiciel pendant la nuit. La plupart des passerelles n’offrent qu’un accès limité à leurs réseaux locaux.
Quelques-unes partagent des comptes avec les prestataires de chauffage, de sécurité ou d’énergie. Ces exceptions suffisent à relier des populations qui étaient restées
séparées.

L’intégrateur révoque la signature le 8 mars à 11 h 20. À 12 h 05, ses équipes publient une image saine. À 16 h 30, près de 70 % des appareils joignables ont été
restaurés. Le geste technique est rapide et précis.

Les 30 % restants comprennent les sites fermés, les passerelles hors support et celles que des clients ont isolées par peur de la mise à jour. Elles entretiennent le
foyer pendant cinq mois. Certaines réinfectent plus tard des appareils parfaitement corrigés lorsque les bâtiments rouvrent après l’été.

L’intégrateur indemnise les grands clients et conteste les demandes des petites copropriétés qui n’avaient pas de contrat de maintenance actif. La justice doit décider si
une signature valide constituait une promesse de sûreté. Pour la première fois, une cour d’appel compare explicitement la chaîne logicielle à une chaîne alimentaire dont
chaque fournisseur doit tracer les lots.

# VI. Juillet-décembre 2033 — Les choses qui reviennent

## Les vacances des réservoirs

L’été déplace la crise vers des équipements intermittents. Les résidences secondaires rallument des box et des caméras restées hors ligne depuis des mois. Les ports de
plaisance accueillent des systèmes de navigation rarement mis à jour. Les festivals assemblent pour quelques jours des terminaux de paiement, des réseaux Wi-Fi, des
caméras et des groupes électrogènes connectés.

À Arles, l’équipe informatique d’un festival détecte une flambée sur des boîtiers de billetterie loués dans trois pays. Elle coupe le réseau public, maintient les
contrôles d’accès sur une infrastructure locale et revient aux listes téléchargées le matin. Le public entre plus lentement ; aucune représentation n’est annulée.

Le loueur reprend ses boîtiers sans attendre l’analyse complète afin de les envoyer sur un autre événement. La préfecture tente de les immobiliser, mais une partie a déjà
franchi la frontière italienne. Le vecteur n’est pas un paquet traversant Internet. C’est un camion chargé de matériel légitime.

Les autorités européennes créent un passeport sanitaire pour les équipements de location. Il indique la version, la dernière remise à plat et les réseaux visités. Les
professionnels dénoncent une formalité de plus dans un secteur aux marges faibles. Les grandes sociétés de location l’intègrent ; les petites revendent leurs anciens
parcs sur des marchés moins exigeants.

La mesure protège les festivals européens. Elle exporte des populations naïves vers des régions qui disposent de moins de pièces et de techniciens. Le cordon sanitaire
déplace une part du réservoir au lieu de le supprimer.

## Roissy, sas du monde

À Roissy, les compagnies aériennes acceptent de séparer strictement les données nécessaires à l’escale des accès de maintenance profonde. Les avions ne sont pas déclarés
infectés comme des organismes. Leurs multiples systèmes, tablettes d’équipage et équipements de service sont traités comme des populations reliées par des procédures.

Sophie N’Diaye, ingénieure d’exploitation née à Meaux et formée dans la maintenance aéronautique, dirige le déploiement de sas de transfert. Elle refuse une architecture
entièrement automatique. Chaque exception doit être liée à un vol, une durée et un responsable humain.

Le 18 septembre, une compagnie demande l’ouverture urgente d’un accès pour diagnostiquer un défaut avant le départ de trois cents passagers. N’Diaye autorise le transfert
de journaux, mais pas la prise en main distante complète. La réparation prend quatre-vingt-dix minutes de plus. Les passagers publient des vidéos furieuses sans voir la
frontière invisible qui vient de tenir.

Deux semaines plus tard, une autre équipe contourne la procédure pour éviter un retard. Le compte utilisé réapparaît dans un foyer de maintenance à Dubaï. L’employé est
sanctionné, mais l’enquête montre que son objectif de ponctualité pesait sur sa prime. La compagnie modifie enfin l’indicateur qui récompensait le contournement.

La sécurité endémique transforme ainsi des détails de gestion en décisions de réseau. Un bonus, un marché de sous-traitance ou un délai de vote peut ouvrir autant de
passages qu’un défaut logiciel.

## L’hiver des assureurs

En novembre, les assureurs cessent de couvrir sans condition les pertes liées à une réinfection connue. Ils distinguent l’incident fortuit du maintien volontaire d’un
équipement déclaré réservoir. Les contrats exigent une segmentation, un inventaire et une capacité de fonctionnement dégradé.

Les grandes entreprises négocient des audits sur mesure. Les PME reçoivent des questionnaires de cent cinquante lignes qu’elles remplissent avec leur prestataire
habituel. Une réponse erronée peut annuler la garantie au moment du sinistre. Le marché vend alors des attestations simplifiées dont la qualité varie.

À Limoges, une imprimerie refuse de remplacer une presse encore fiable dont la console est obsolète. Elle la retire entièrement du réseau et transporte les fichiers sur
des supports scellés à usage unique. La solution paraît archaïque, mais elle est vérifiable et peu coûteuse. L’assureur l’accepte après trois mois de discussion.

D’autres entreprises branchent en secret leurs machines isolées pour gagner du temps. Un commerce se développe autour de routeurs clandestins, de cartes cellulaires
étrangères et de certificats falsifiés. La quarantaine produit ses fraudeurs comme la fiscalité produit les siens.

# VII. 2034 — La politique de la connexion

## La loi de continuité sélective

Le 6 février 2034, le Parlement français adopte la loi de continuité sélective des réseaux. Elle donne une base juridique aux zones verte, orange et rouge, impose un
recours rapide et interdit qu’un service public essentiel exige une connexion verte sans solution de remplacement. Chaque administration doit maintenir un canal dégradé :
guichet, téléphone, courrier ou dépôt local.

La loi protège les personnes exclues par leur équipement. Elle oblige aussi les services publics à entretenir des procédures que la numérisation devait supprimer. Les
mairies rouvrent des permanences, les caisses impriment des formulaires et les préfectures recrutent des agents d’accueil.

Le coût dépasse les prévisions. Les agents doivent saisir deux fois certaines informations, rapprocher des dossiers et vérifier des pièces remises sur papier. Les délais
augmentent. La fraude ne disparaît pas ; elle change de support.

Dans le Cantal, un bus administratif relie chaque semaine dix-sept communes dont une partie des accès reste orange. Sa responsable, Amandine Rigal, devient la médiatrice
involontaire entre les habitants et les algorithmes de classement. Elle sait quel justificatif manque, quel scanner refuse une encre pâle et quel dossier doit être
signalé avant la fermeture du sas.

La continuité humaine réduit l’exclusion. Elle crée une nouvelle dépendance envers des agents dont les administrations avaient sous-estimé le travail. Leur grève de mai
obtient une prime de quarantaine et la reconnaissance d’un métier de médiation réseau.

## Les enfants de la zone orange

Les établissements scolaires ont presque tous des réseaux attestés. Les élèves ne vivent pas tous dans des logements qui le sont. Les plates-formes pédagogiques limitent
certaines fonctions lorsqu’une connexion provient d’un segment rouge ou d’une passerelle étrangère non reconnue.

Des devoirs restent accessibles en lecture, mais l’envoi de fichiers exécutables, de modèles ou de projets complexes exige un sas. Les lycées ouvrent leurs salles plus
tard le soir. Les bibliothèques municipales redeviennent des lieux de travail technique, avec des postes verts surveillés.

À Aubervilliers, le professeur de sciences industrielles Bastien Levasseur organise un atelier où les élèves réparent des routeurs autorisés et apprennent à documenter un
réseau. Il refuse de présenter les familles vivant en zone orange comme négligentes. Leur logement peut dépendre d’un bailleur, d’un syndic ou d’un propriétaire qui ne
répond pas.

Les adolescents inventent leurs propres passages. Ils échangent des contenus par des caches locaux, transportent des projets sur des supports signés par le lycée et
utilisent des messageries qui tolèrent les interruptions. La culture numérique devient moins immédiate et plus géographique.

Les plus aisés achètent des accès verts dédiés. Les autres maîtrisent mieux les détours, sans que cette ingéniosité compense le temps perdu. Une génération apprend que se
connecter n’est plus un geste neutre mais le résultat d’une réputation technique et sociale.

## Les partis de l’ouverture et de la clôture

La crise recompose le débat politique sans abolir les anciennes divisions. Un courant réclame un « réseau national sûr », où tous les services essentiels seraient
hébergés et interconnectés sous contrôle français. Un autre défend l’ouverture comme condition de la recherche, des diasporas et du commerce. Les entreprises
exportatrices refusent de choisir entre sécurité nationale et accès mondial.

Le Rassemblement des communes déconnectées réunit des maires de tendances opposées. Ils demandent que l’État finance les remplacements plutôt que d’ordonner des coupures.
Les associations de libertés numériques dénoncent les listes de confiance opaques. Les syndicats de policiers réclament davantage de traçabilité pour poursuivre le marché
noir des attestations.

Sandrine Roget est attaquée par les partisans des deux camps. Les uns lui reprochent d’avoir inventé l’endémie pour justifier le contrôle. Les autres de minimiser une
guerre menée par des puissances étrangères. Elle répond que des États exploitent la crise, mais qu’aucun ne commande l’écologie entière.

Cette réponse satisfait peu de monde. Une cause unique promettrait une victoire ou une négociation. Une métapopulation impose des travaux continus, des responsabilités
dispersées et des résultats toujours partiels. La vérité technique est politiquement ingrate.

# VIII. 2034-2035 — Une planète de métapopulations

## Les pays qui nettoient vite

La carte mondiale dément les classements simples. Des pays très connectés maintiennent une faible prévalence grâce à des opérateurs concentrés, compétents et capables de
remplacer le matériel. D’autres, tout aussi centralisés, subissent des flambées massives parce qu’une seule console compromise atteint un parc homogène.

La Corée du Sud impose des fenêtres nationales de mise à jour et offre un échange subventionné des appareils orphelins. L’opération réduit rapidement les réservoirs
domestiques. Les petits fabricants protestent contre des exigences qu’ils ne peuvent financer. Le marché se concentre autour de quelques groupes capables de prouver leurs
chaînes.

Le Brésil obtient de bons résultats dans plusieurs grandes villes où les opérateurs coordonnent leurs inventaires. Des réseaux ruraux et communautaires conservent
toutefois des matériels réparés localement dont la documentation a disparu. Des universités développent des firmwares libres pour prolonger certains appareils. Les
fabricants contestent leur droit à modifier des composants homologués.

En Inde, l’ampleur du marché interdit toute politique uniforme. Certains États organisent des campagnes de remplacement efficaces ; d’autres maintiennent des services
essentiels derrière des sas régionaux. Les petites entreprises de réparation deviennent indispensables et suspectes à la fois. Elles sont les seules à connaître les
parcs, mais leurs outils passent d’un client à l’autre.

La Chine ferme rapidement des routes, impose ses images et traite des millions d’équipements par campagne. Elle réduit plusieurs flambées visibles. Les partenaires
étrangers ne peuvent vérifier ce qui subsiste dans les réseaux fermés ni distinguer l’assainissement du silence statistique. La capacité d’action centralisée produit de
l’efficacité et une crise de confiance simultanées.

## Les archipels africains

Dans plusieurs pays africains, les réseaux mobiles récents sont mieux administrés que des parcs européens anciens. Les opérateurs y contrôlent étroitement les terminaux
d’accès et savent modifier leurs politiques en quelques heures. Les difficultés se concentrent plutôt dans les équipements importés d’occasion, les systèmes solaires, les
terminaux de paiement et les installations financées projet par projet.

À Dakar, un consortium universitaire met en place un registre volontaire des firmwares maintenus localement. Il permet de déclarer propre un équipement que son fabricant
européen a abandonné, à condition que le code et la procédure de construction soient vérifiables. L’initiative attire des ingénieurs et des contrats.

L’Union européenne hésite à reconnaître ces attestations. Ses règles ont été conçues autour de la responsabilité du fabricant d’origine. Reconnaître une maintenance
tierce ouvrirait ses marchés et affaiblirait certains monopoles. La sécurité révèle ici un conflit industriel plus qu’une opposition Nord-Sud.

Des villes côtières africaines obtiennent des corridors verts vers leurs partenaires commerciaux. À quelques kilomètres, des réseaux locaux restent isolés parce qu’aucun
organisme ne finance leur audit. La frontière numérique ne suit ni l’État ni la richesse moyenne. Elle dessine des archipels autour des ports, banques, universités et
opérateurs capables de produire des preuves.

## Le réseau des diasporas

Les quarantaines touchent durement les familles dispersées. Une messagerie peut fonctionner tandis que les appels vidéo échouent, puis la situation s’inverse après une
modification de route. Les services les plus populaires ouvrent des relais attestés dans les zones orange. Ils facturent le coût de la vérification et de la conservation
locale.

À Marseille, des associations comoriennes, arméniennes et algériennes organisent des permanences de communication dans des locaux équipés de sas. Elles aident à
transmettre des documents administratifs, des nouvelles et de l’argent sans exiger un réseau domestique vert. Les lieux ressemblent à la fois aux anciens taxiphones et à
des consulats techniques.

Les gouvernements craignent que ces relais deviennent des points d’écoute ou de fraude. Ils imposent des journaux et des responsables déclarés. Les associations répondent
que l’identification systématique menace les opposants et les familles sans statut stable.

La solution française limite la conservation des métadonnées mais exige un audit des logiciels. Elle réduit certains abus sans supprimer le soupçon. Les diasporas paient
plus cher pour une universalité que les autres considéraient autrefois comme gratuite.

# IX. 2035 — La crise de la preuve

## Un réseau peut-il être déclaré sain ?

Au début de 2035, les techniques de nettoyage se sont améliorées. Les équipes savent réinstaller les passerelles, renouveler les identités, isoler les segments et
surveiller les rechutes. Le problème devient la preuve qu’elles ont traité tout ce qui compte.

Un opérateur peut afficher une prévalence nulle parce qu’il a retiré de ses routes les clients difficiles à observer. Une entreprise peut présenter un inventaire parfait
qui ignore les modems installés par ses sous-traitants. Une usine peut être propre le jour de l’audit et recevoir le lendemain un véhicule ou une console restée hors
ligne six mois.

L’Agence européenne de certification propose une période d’observation de quatre-vingt-dix jours. Les ports répondent qu’ils ne peuvent immobiliser un partenaire trois
mois. Les hôpitaux rappellent qu’un dispositif médical ne se remplace pas au rythme d’un navigateur. Les assureurs préfèrent un score imparfait à aucune mesure.

Le score devient donc un objet de pouvoir. Une décimale décide du prix d’un contrat, de l’accès à un marché et de la route qu’un opérateur accepte. Les entreprises
investissent dans l’amélioration du score autant que dans la réduction du risque. Des cabinets promettent de « verdir » un réseau en reclassant les équipements les plus
embarrassants.

## L’affaire du faux vert

Le 17 avril, un prestataire français d’attestation reconnaît qu’un administrateur a vendu des certificats verts à vingt-trois entreprises. Les réseaux concernés ne sont
pas tous infectés. Ils ont acheté un raccourci pour éviter des audits coûteux.

La découverte entraîne la révocation de milliers d’attestations légitimes émises par la même infrastructure. Des chaînes logistiques s’arrêtent pendant quarante-huit
heures. Les entreprises honnêtes paient le prix de la défiance créée par les fraudeurs.

Le parquet traite d’abord l’affaire comme une corruption classique. Les enquêteurs découvrent ensuite que deux certificats ont été revendus à un groupe criminel qui
cherchait des corridors vers des réseaux industriels. La fraude administrative devient un vecteur technique.

Maud Lhéritier témoigne devant l’Assemblée. Elle refuse la création d’une attestation souveraine unique qui concentrerait tous les risques. Elle propose plusieurs
autorités, des preuves courtes et vérifiables, et la possibilité de dégrader un accès sans le couper entièrement.

Les députés lui demandent qui garantira les garants. Elle répond qu’aucune architecture ne supprimera cette question. Le but est d’empêcher qu’une seule mauvaise réponse
ouvre tout le pays.

## Les journaux suspects

En août, une infection est découverte dans un outil de collecte utilisé par plusieurs centres de supervision. Le logiciel n’a pas falsifié tous les journaux. Il a parfois
retardé ou supprimé des événements correspondant à ses propres mécanismes de persistance.

Les équipes doivent réexaminer un an d’attestations produites avec cet outil. Elles disposent de copies réseau, de sauvegardes et de relevés indépendants, mais aucune
source n’est complète. L’absence d’alerte perd sa valeur.

Sandrine Roget compare la situation à une épidémie surveillée par des tests dont la sensibilité vient d’être remise en cause. Il ne faut pas conclure que tous les
résultats sont faux. Il faut élargir l’incertitude et reprendre les décisions les plus risquées.

Cette prudence provoque des quarantaines préventives. Des élus l’accusent de gouverner par le doute. Les industriels répondent qu’ils ne peuvent prouver un négatif
absolu. La crise atteint son cœur politique : continuer exige de faire confiance à des instruments que l’on sait faillibles.

# X. 2036 — L’économie des passages

## Les nouveaux transitaires

Des entreprises spécialisées apparaissent pour transporter des données entre zones de confiance. Elles ne vendent pas seulement de la bande passante. Elles vérifient les
formats, exécutent les contenus dans des environnements isolés, conservent des preuves et assument une partie du risque.

Les banques, les laboratoires et les groupes industriels achètent des corridors permanents. Les PME utilisent des passages à l’acte, facturés selon le volume et la
dangerosité du format. Un plan de pièce complexe coûte plus cher à faire franchir qu’une facture en texte simple.

La société Passerelle Atlantique ouvre un centre près de Nantes. Son fondateur, Rémi Coste, vient de la logistique portuaire et non de la cybersécurité. Il traite un
fichier comme un conteneur : origine, sceau, contenu déclaré, inspection et responsabilité.

Le modèle fonctionne parce qu’il accepte la lenteur. Une mise à jour urgente peut attendre deux heures dans un sas pendant que la production s’arrête. Les clients paient
pour que ces deux heures soient prévisibles et documentées.

Les grands acteurs du cloud rachètent plusieurs transitaires. La Commission européenne craint qu’ils contrôlent à la fois l’hébergement, l’identité et le passage entre
zones. Elle impose une séparation comptable et un droit à la portabilité des preuves. La concurrence porte désormais sur la capacité à inspirer confiance, non sur la
seule vitesse.

## L’industrie à deux rythmes

Les usines neuves sont conçues avec des segments remplaçables, des interfaces minimales et des modes de fonctionnement local. Elles coûtent plus cher au départ et
redémarrent mieux après une quarantaine. Les sites anciens accumulent des sas autour de machines qui ne peuvent être modifiées sans nouvelle homologation.

À Sochaux, une ligne rénovée fonctionne trois jours en autonomie lorsque son réseau fournisseur passe en orange. Les stocks locaux et les modèles déjà validés permettent
de poursuivre une production réduite. Le quatrième jour, une pièce manque et les véhicules incomplets s’accumulent.

Le retour du stock protège contre le réseau mais immobilise du capital et des bâtiments. Les méthodes de flux tendu ne disparaissent pas ; elles sont réservées aux
corridors les plus fiables. L’économie apprend à payer de nouveau pour des marges matérielles.

Les salariés qualifiés capables de maintenir des systèmes anciens deviennent précieux. Des automaticiens proches de la retraite négocient des temps partiels très
rémunérés. Les écoles techniques rouvrent des formations sur des protocoles que l’on croyait obsolètes.

La modernité n’avance plus par remplacement uniforme. Elle empile des réseaux très automatisés, des îlots anciens protégés et des procédures manuelles. Cette diversité
ralentit parfois la propagation. Elle rend aussi la production plus chère et plus difficile à comprendre.

## Les perdants invisibles

Le produit intérieur brut mesure mal les heures passées à attendre une attestation, ressaisir un dossier ou déplacer un fichier. Les grandes entreprises transforment ces
coûts en contrats et en investissements. Les particuliers les absorbent sous forme de démarches, de déplacements et de services qui ne répondent plus.

Les travailleurs indépendants perdent des clients lorsqu’ils ne peuvent garantir un accès vert. Les petites associations renoncent à des outils devenus trop complexes à
administrer. Des médias locaux ferment leur site public et reviennent à des lettres d’information hébergées par des plates-formes attestées.

En contrepartie, les réparateurs, médiateurs et administrateurs locaux retrouvent une place économique. Les communes mutualisent des équipes au lieu d’acheter chacune une
prestation lointaine. Des coopératives maintiennent des firmwares libres pour des parcs que les fabricants ont abandonnés.

Le gain de résilience ne restaure pas l’égalité. Il récompense les territoires capables de conserver des compétences et d’organiser la coopération. Là où les services
publics sont déjà faibles, la quarantaine ajoute une distance supplémentaire.

# XI. 2037 — Résister sans rouvrir toutes les portes

## Les réseaux communs

Des collectifs refusent le choix entre connexion commerciale verte et isolement. Ils construisent des réseaux locaux où les services essentiels fonctionnent même lorsque
les routes extérieures sont coupées. On y trouve des messageries, des cartes, des dépôts de logiciels, des bibliothèques et des places de marché limitées.

Dans le Vercors, vingt-sept communes mutualisent un réseau de ce type. Les antennes utilisent plusieurs opérateurs pour l’extérieur, mais les services communaux restent
accessibles en interne. Les mises à jour traversent un sas géré par une équipe intercommunale.

Le projet réduit la dépendance et donne aux techniciens une connaissance précise du parc. Il suscite aussi des conflits sur ce qui mérite d’être hébergé, qui modère les
contenus et qui paie les communes les plus isolées. Un réseau local n’abolit pas la politique ; il la rend visible.

Les grands opérateurs dénoncent parfois une fragmentation supplémentaire. L’ARCEP répond que la capacité à fonctionner localement évite des connexions de secours
improvisées pendant les crises. La résilience peut donc nécessiter moins d’universalité immédiate.

## Les chasseurs de réservoirs

Une génération de techniciens se spécialise dans la recherche des appareils oubliés. Ils travaillent avec des plans de bâtiments, des factures, des relevés radio et la
mémoire des gardiens. Leur métier ressemble davantage à l’enquête de terrain qu’à l’analyse d’un code malveillant.

Christine Aveline, l’ancienne gardienne de Saint-Denis, participe à la formation de plusieurs équipes de bailleurs. Elle explique qu’un inventaire exact commence par
demander qui possède les clés et qui vient réellement réparer la nuit. Les bases patrimoniales ne suffisent pas.

Les campagnes de recherche découvrent des modems dans des ascenseurs, des capteurs dans des sous-sols inondables et des routeurs derrière des enseignes fermées. La
plupart ne sont pas infectés. Tous représentent une ignorance que la crise oblige à réduire.

Les propriétaires protestent lorsque les équipes demandent l’accès à des locaux privés. Une loi autorise l’inspection sur décision préfectorale dans les bâtiments
critiques, avec contrôle du juge. Les associations de locataires obtiennent la présence d’un représentant et la destruction rapide des données sans rapport avec la
sécurité.

La mesure ferme de nombreux réservoirs. Elle étend aussi le pouvoir de l’administration dans des espaces jusque-là peu contrôlés. La France gagne un inventaire et perd
une part de son ancienne insouciance domestique.

## L’automatisation défensive

Les systèmes de défense locaux deviennent capables de comparer un comportement, de déplacer un appareil vers un segment restreint et de proposer une restauration. Ils
agissent en quelques secondes là où une équipe humaine attendrait une réunion. Leur efficacité réduit la durée de nombreuses flambées.

Maud Lhéritier refuse qu’ils partagent automatiquement leurs décisions à l’échelle mondiale. Une erreur commune pourrait isoler la même catégorie d’équipements dans des
dizaines de pays. Les modèles sont donc fédérés avec des limites, des jeux d’essai séparés et une validation humaine pour les coupures majeures.

Un incident à Toulouse confirme cette prudence. Un système classe comme malveillant le comportement rare de pompes utilisées pendant une crue. La quarantaine automatique
est levée en neuf minutes grâce à un opérateur local. Une propagation mondiale de la règle aurait pu désactiver des équipements au moment exact où ils devenaient
nécessaires.

La défense automatisée ressemble de plus en plus à un système immunitaire. Elle n’en forme pas un au sens universel. Chaque réseau possède ses modèles, ses tolérances et
ses organes de décision. Le remède commun reste aussi dangereux que l’erreur commune.

# XII. 2038 — L’endémie devient une institution

## Le sixième hiver

En janvier 2038, aucune grande crise spectaculaire ne domine les journaux. Les indicateurs mondiaux montrent toujours des milliers de foyers persistants et des flambées
régulières. Les équipes les traitent comme les ports traitent la météo : avec des seuils, des fermetures et des routes alternatives.

La France maintient une faible prévalence dans ses grands réseaux gérés. Elle ne parvient pas à éliminer les réservoirs des équipements orphelins, des flottes
intermittentes et de certains partenaires étrangers. Les périodes d’observation ont réduit les réintroductions sans les supprimer.

Le public parle moins de malware et davantage de statut de connexion. Une entreprise annonce qu’elle est passée orange comme elle aurait annoncé autrefois un retard de
livraison. Les contrats prévoient des jours de quarantaine. Les couples séparés savent quelles messageries conservent les messages jusqu’au retour d’une route.

La normalité n’est pas le retour à 2031. Elle est l’organisation durable de l’incertitude.

## Le sommet de Marseille

En mai, quarante-sept pays et les principaux opérateurs se réunissent à Marseille pour tenter de restaurer davantage d’interconnexion. Les délégations conviennent d’un
format commun de preuve minimale et d’un mécanisme d’assistance aux zones endémiques. Elles échouent à s’entendre sur une autorité mondiale capable d’imposer une
quarantaine.

Les États autoritaires veulent contrôler l’attestation de leurs opérateurs. Les démocraties craignent d’importer des preuves invérifiables. Les pays dont les réseaux sont
souvent exclus demandent que les restrictions soient proportionnées et contestables. Les entreprises refusent de publier des informations qui révéleraient leurs
architectures.

Le compromis finance des équipes internationales de remise en état à la demande des pays concernés. Il crée aussi un fonds pour éviter que les équipements retirés des
zones vertes soient revendus sans avertissement ailleurs. Le financement reste très inférieur au coût du remplacement mondial.

Sandrine Roget présente la dernière version de la matrice de transmission. Sa valeur dominante est redescendue près de un dans les métapopulations les mieux observées.
Elle demeure supérieure à un dès que l’on réintègre les parcs intermittents et les régions sans données fiables.

Un journaliste lui demande si l’humanité a gagné. Elle répond que la question suppose encore une bataille unique. Les foyers reculent là où des institutions durables
paient le nettoyage, la maintenance et la preuve. Ils reviennent là où cette continuité se brise.

## La dernière route universelle

À l’automne, un consortium d’opérateurs propose une route mondiale à très faible privilège. Elle ne transporterait que des formats simples, des messages différés et des
requêtes strictement limitées. Même les zones rouges pourraient y accéder sans exposer les services complexes.

Le projet rappelle l’ancien idéal d’un réseau commun. Il en inverse les priorités : la compatibilité universelle s’obtient par la pauvreté des fonctions, non par
l’ouverture générale. Des associations y voient une infrastructure de secours indispensable. Des entreprises redoutent qu’elle devienne l’Internet au rabais réservé aux
pays et aux personnes mal classés.

La France ouvre un essai entre Marseille, Dakar, Montréal et plusieurs territoires ultramarins. Les premiers messages arrivent lentement mais sûrement. Des documents
administratifs simples franchissent des zones qui ne s’échangeaient plus de fichiers depuis des mois.

Puis un prestataire tente d’ajouter des contenus actifs pour rendre le service plus attractif. Les responsables du projet refusent. La limitation qui rend la route sûre
la rend aussi commercialement médiocre. L’universalité survit dans un canal étroit que chacun voudrait enrichir au risque de le perdre.

## Le choix français

Le 17 novembre, le gouvernement confirme que les quarantaines ne seront plus renouvelées comme des mesures d’exception. Elles entrent dans le droit ordinaire des
télécommunications, avec contrôle parlementaire annuel et recours juridictionnel. La décision reconnaît officiellement l’endémie.

Maud Lhéritier assiste à l’annonce depuis le centre de supervision de Rennes. Six ans plus tôt, elle pensait que le plateau de prévalence durerait quelques mois. Elle
sait maintenant que les appareils qui forment les réservoirs seront remplacés par générations successives, tandis que de nouvelles populations apparaîtront.

La France choisit de maintenir des liens nombreux mais gradués. Elle refuse le réseau national entièrement fermé, qui protégerait certaines institutions au prix d’une
dépendance absolue envers quelques passerelles. Elle refuse aussi le retour à l’acceptation indifférenciée des routes et des identités.

Ce milieu coûte cher et mécontente tout le monde. Il permet encore aux chercheurs, aux familles et aux entreprises de franchir les cordons. Il donne à l’État un pouvoir
de classement qu’il faut sans cesse contester. Il transforme les opérateurs privés en gardiens de frontières qu’ils n’avaient jamais demandé à administrer.

# État final — 17 novembre 2038

L’Internet existe toujours. Les câbles sous-marins transportent davantage de données qu’en 2032, les centres de calcul continuent de croître et les services mondiaux
n’ont pas disparu. Ce qui a disparu est la présomption qu’un réseau joignable doit être accepté par tous les autres.

La planète est organisée en métapopulations reliées par des corridors. Les zones vertes échangent presque comme autrefois, au prix d’inventaires, d’attestations et de
contrôles permanents. Les zones orange passent par des sas qui limitent les formats, les identités et les débits. Les zones rouges conservent des réseaux locaux, des
échanges différés et quelques routes universelles appauvries.

Les systèmes autonomes sont devenus des unités sanitaires autant que techniques. Le retrait d’une route sert de cordon, non parce que BGP transporterait lui-même un
malware, mais parce qu’il décide quelles populations peuvent encore se joindre. Les opérateurs publient des bulletins de quarantaine avec leurs incidents de service. Les
États négocient les réouvertures comme des accords de frontière.

La France se situe parmi les pays capables de nettoyer vite leurs grands parcs. Ses FAI gèrent efficacement les CPE qu’ils possèdent, ses administrations conservent des
canaux dégradés et ses industriels ont appris à isoler leurs systèmes anciens. Elle garde pourtant des poches endémiques dans les copropriétés, les petites entreprises,
les flottes intermittentes et les équipements dont personne ne finance le remplacement.

L’économie a retrouvé une croissance lente. Elle paie des stocks, des sas, des transitaires de données, des audits et des équipes locales. Les chaînes les plus
performantes sont celles qui savent fonctionner quelques jours sans leurs partenaires. La vitesse pure vaut moins que la capacité à reprendre après une coupure.

Les services publics sont plus résilients et plus lourds. Un citoyen peut encore accomplir une démarche depuis une zone orange, mais il attend davantage ou se rend à un
guichet. Les médiateurs, techniciens de terrain et agents d’accueil sont redevenus essentiels. Leur présence corrige une partie des exclusions sans effacer l’inégalité
entre territoires.

L’armée et les opérateurs critiques utilisent des réseaux fermés pour leurs fonctions les plus sensibles. Ils maintiennent des passerelles contrôlées vers l’extérieur,
car l’autarcie les priverait de recherche, de fournisseurs et de renseignement. La doctrine française ne promet plus une enceinte inviolable. Elle organise la perte d’un
segment sans perte de l’ensemble.

Les libertés publiques sont sous tension. Les statuts de connexion, les attestations d’appareils et les journaux de passage peuvent révéler des activités humaines même
lorsqu’ils ne contiennent aucun message. La CNIL, les juges et les associations ont obtenu des limites, des recours et des destructions de données. L’administration et
les opérateurs disposent néanmoins d’une connaissance des réseaux domestiques inimaginable avant 2032.

Aucun adversaire unique ne négocie la fin de la crise. Des groupes criminels exploitent toujours les réservoirs, des États conduisent leurs opérations et des entreprises
négligent leurs parcs. Le phénomène global dépasse pourtant chacun de ces acteurs. Il persiste par les relations entre leurs activités, les appareils anciens et les
mécanismes légitimes de maintenance.

Les défenses automatisées contiennent de nombreuses flambées en quelques secondes. Elles restent locales, diverses et placées sous des autorités différentes. Il n’existe
pas de système immunitaire artificiel mondial capable de distinguer définitivement le sain du contaminé. La tentative d’en créer un concentrerait le pouvoir et le risque
à une échelle que personne n’accepte encore.

Le 17 novembre au soir, la route expérimentale entre Marseille et Dakar transmet un dossier médical, un catalogue de pièces et plusieurs centaines de messages familiaux.
Dans le même temps, un parc de caméras réactivé après travaux réensemence trois immeubles près de Lyon. Les équipes isolent le foyer avant minuit. Elles savent qu’il y en
aura un autre.

# Conclusion — Ce que la France a gagné, perdu et déformé

La France a gagné une connaissance matérielle d’elle-même. Elle sait mieux quels équipements chauffent ses écoles, ouvrent ses immeubles, règlent ses usines et relient
ses hôpitaux. Elle a redonné une valeur aux techniciens de terrain, aux stocks, aux procédures dégradées et aux services publics capables de fonctionner sans connexion
parfaite.

Elle a gagné des réseaux qui tombent moins facilement tout entiers. La segmentation, les modes locaux et les sas transforment de nombreuses attaques en incidents limités.
Les grandes victoires ne ressemblent plus à un ennemi vaincu, mais à une usine qui continue à 60 %, un hôpital qui saisit provisoirement ses résultats ou une famille dont
le message finit par passer.

Elle a perdu l’universalité ordinaire. Se connecter ne signifie plus appartenir au même espace que les autres. Chaque échange important demande une réputation, une
preuve, un corridor ou la tolérance d’un gardien. La distance numérique, que l’on croyait abolie, se mesure de nouveau en délais, en formalités et en frontières.

Elle a perdu une part d’égalité. Les organisations riches achètent des audits, des passages et des équipements neufs. Les autres attendent, bricolent ou acceptent des
fonctions réduites. Les canaux dégradés empêchent l’exclusion totale, mais ils institutionnalisent parfois un service plus lent pour ceux dont le réseau inspire moins
confiance.

Elle a déformé la souveraineté en hygiène permanente. L’État ne contrôle pas tous les réseaux ; il classe, certifie, restreint et organise les recours. Les opérateurs
privés appliquent une partie de ces frontières, tandis que les juges essaient d’empêcher que la quarantaine technique devienne une relégation politique.

Elle a déformé la confiance elle-même. Autrefois, un certificat, une mise à jour signée ou un accès valide suffisaient souvent à ouvrir une porte. Après 2032, la
confiance devient courte, limitée et révocable. Elle ne dit plus qu’un partenaire est sain, seulement qu’un échange précis paraît acceptable pendant un temps donné.

L’endémie n’a donc pas détruit le réseau. Elle lui a retiré son innocence géographique. Internet reste mondial par les câbles et les besoins humains, mais il ne l’est
plus par défaut. La France continue d’y vivre en choisissant, à chaque frontière, ce qu’elle accepte de risquer pour ne pas devenir une île.
