# La cyberattaque contre TV5Monde déclenche la première cyberguerre française

## Prologue — La France sans écran

Le 8 avril 2025, dans la cour d'honneur de l'Hôtel de Brienne, le ministère des
Armées célèbre le dixième anniversaire de ce que les textes officiels appellent
la « crise informationnelle d'avril 2015 » et que tout le monde, à l'oral,
appelle « les trente-six heures » — comme on disait « le 13-Novembre » pour ne
pas répéter une date. Trois cents conviés : officiers, hauts fonctionnaires,
journalistes, et, dans les derniers rangs, des techniciens de permanence cette
nuit-là, qui l'ont passée debout devant des écrans noirs.

La directrice générale de l'ANSSI, Marie-Hélène Dubreuil, quarante ans, sortie
de l'ENSIIE, en avait trente la nuit du 8 au 10 avril 2015. À l'époque, elle
était ingénieure dans une équipe dirigée par Guillaume Poupard ; elle ne lui
succédera qu'en 2023, après avoir fait de cette crise son domaine. Son discours
commence par une phrase qui sera reprise partout : « Pendant trente-six heures,
la France a été coupée de ses repères. »

« Ce qui existe aujourd'hui, poursuit-elle, est le résultat de dix ans de
travail pour ne pas revivre cela. La doctrine de continuité de la réalité, les
fréquences de secours, les clés cryptographiques de la République, les régiments
qui protègent les serveurs : rien de tout cela n'est de la paranoïa. C'est
l'héritage des trente-six heures. »

Derrière elle, l'écran de la cour met côte à côte deux archives souvent
confondues : l'écran noir des chaînes de TV5Monde et une capture de la
revendication publiée sur son site et ses réseaux sociaux. Le message du
« Cybercaliphate » n'avait pas été diffusé à l'antenne. En 2015, cette
distinction paraît mineure ; dix ans plus tard, elle résume la leçon du pays :
une revendication en ligne, une panne de diffusion et une alerte publique ne
sont pas le même fait, même lorsqu'ils surviennent ensemble.

## Repères historiques établis avant la divergence

Le 8 avril 2015, un mercredi, peu avant 21 heures, les onze chaînes de
TV5Monde ne peuvent plus diffuser leurs programmes. Le siège de la chaîne, 131
avenue de Wagram à Paris, perd ensuite le contrôle de son site internet et de
ses comptes sociaux, où les assaillants publient des papiers d'identité de
proches de militaires français engagés contre l'État islamique. Un groupe se
réclamant du « Cybercaliphate » revendique l'opération en ligne ; le parquet de
Paris ouvre une enquête antiterroriste. À ce moment, l'attribution demeure
incertaine. Bien plus tard, les autorités françaises attribueront publiquement
le sabotage à APT28, groupe lié au renseignement militaire russe. La chaîne,
née en 1984, atteint alors 260 millions de foyers dans plus de deux cents pays.

François Hollande est président de la République, Manuel Valls Premier
ministre, Bernard Cazeneuve ministre de l'Intérieur, Jean-Yves Le Drian
ministre de la Défense. Guillaume Poupard dirige l'ANSSI depuis un an ; Yves
Bigot dirige TV5Monde. La France vit sous le régime de l'opération Sentinelle,
déployée après les attentats de janvier 2015, qui ont fait dix-sept morts.
L'état d'urgence n'existe pas encore : il sera déclaré le 14 novembre 2015,
après le Bataclan et le Stade de France, événements qui, dans cette histoire
comme dans la nôtre à cette date, n'ont pas encore eu lieu.

Historiquement — c'est documenté par le SGDSN — l'attaque s'arrête à
TV5Monde. La chaîne reprend un signal de programmes enregistrés dans la nuit ;
la remise en état de ses systèmes prendra des mois. France Télévisions, Radio
France et l'AFP ne sont pas touchées. Elles peuvent partager des fournisseurs,
mais non un réseau unique : un prestataire commun n'est pas, par lui-même, un
pont entre les rédactions ni vers leurs systèmes de diffusion.

Dans notre histoire, la France tirera de cette nuit un signalement, une prise
de conscience, un renfort d'effectifs — et la création, en mai 2017, du
commandement de la cyberdéfense. Dans cette branche, la même nuit ne s'arrête
pas au 17e arrondissement.

---

# I. Le point de divergence — 8 avril 2015, l'arme ne s'arrête pas à la chaîne

## La situation historique établie

L'attaque contre TV5Monde a demandé des semaines de préparation et a frappé à
la fois ses moyens de diffusion, son système d'information et ses comptes
publics. Les sources ouvertes ne permettent pas de reconstituer chaque accès
des attaquants ; elles établissent en revanche une opération préparée, destinée
au sabotage. Les autres rédactions publiques françaises partagent avec
TV5Monde des prestataires d'infogérance, des intégrateurs et des outils de
supervision. Ce voisinage ne les confond pas, mais il crée des accès de
maintenance et des dépendances qu'un plan de continuité doit connaître.

## La divergence

Dans cette branche, la divergence ne tient pas à un ver qui sauterait d'une
rédaction à l'autre. Avant de frapper TV5Monde, les assaillants ont compromis
le bastion de télémaintenance d'une PME varoise fictive, dirigée par Bertrand
Delmas, qui intervient pour TV5Monde, France Télévisions, Radio France et
l'AFP. Par économie, l'entreprise y a regroupé la supervision et le dépôt de
mises à jour de ses clients ; chaque client reste séparé, mais les comptes de
maintenance donnent accès à ses propres segments de support. Les attaquants
préparent donc des actions distinctes, puis profitent de ce poste commun et de
cloisonnements imparfaits pour atteindre, chez chacun, une interface de secours
liée à la production. La compromission initiale, le déplacement entre segments
et l'activation ne sont ni le même geste ni la même faille. Le déclenchement
coordonné est fixé au 8 avril 2015 à 22 h 17, après la panne réelle de TV5Monde.

À 22 h 17, TV5Monde est déjà au noir — le fait réel. À 22 h 23, ce qui
n'existe pas dans notre histoire : les assaillants utilisent, chez France
Télévisions, un accès de maintenance indu à un système séparé d'incrustation
d'urgence. Ce contrôle de diffusion, et non un banal serveur administratif,
fait apparaître sur France 2, France 3 et France 4 un bandeau imitant les
codes de l'alerte publique : une « évacuation prudente de l'agglomération
parisienne » après la « détection d'une menace terroriste imminente ». Chez
Radio France, une autre intrusion atteint la chaîne de préparation de bulletins
de secours et fait reprendre une annonce enregistrée sur France Inter et France
Info. À 23 h 05, l'accès frauduleux à une passerelle éditoriale de l'AFP — et
non à sa seule bureautique — permet l'émission d'un faux Flash : « PARIS — Le
président de la République a été assassiné ; un comité de salut national s'est
constitué. » Un peu avant minuit, des comptes de production compromis font
circuler un troisième message sur l'eau potable.

Rien de tout cela n'est vrai. Aucun ordre d'évacuation n'a été signé ; le
président dort à l'Élysée ; l'eau est potable. Mais pendant les trente-six
heures qui suivent, une grande partie de l'audiovisuel français répète ces
annonces, et les plateformes les relaient plus vite que l'État ne peut les
démentir.

---

# II. 8-10 avril 2015 — Les trente-six heures

## La première nuit — du mercredi 22 h 17 au jeudi 6 h

L'effet immédiat n'est pas la panique, mais la sidération. Un bandeau qui
imite les codes de l'alerte publique, sur trois chaînes publiques en même
temps, paraît d'autant plus crédible que le code de la sécurité intérieure
organise les obligations des diffuseurs en matière d'alerte. Le téléspectateur
n'a aucun élément visible pour le distinguer d'un ordre réel. Dans les communes
de la petite couronne, les permanences des mairies sonnent ; certains maires
réveillent leurs adjoints. La préfecture de police, dont les réseaux propres
sont sains, constate qu'aucun ordre d'évacuation n'existe. Elle active les
liaisons de crise et demande aux préfets de démentir localement ; elle ne peut
cependant rétablir d'un coup les canaux éditoriaux compromis des rédactions.

Les plateformes, elles, ne meurent pas. Elles amplifient. Les captures
d'écran du bandeau de France 2 circulent des millions de fois en trois
heures ; le hashtag de l'évacuation devient le premier sujet tendanciel en
France, et les mécaniques de recommandation, qui récompensent l'urgence,
portent le faux plus loin que l'antenne ne l'aurait fait seule. Les équipes
de modération des plateformes, à Dublin et sur la côte ouest américaine,
découvrent la France par l'incident. Avant que l'État ne puisse prononcer un
démenti, les annonces ont fait le tour des écrans : la prémisse de cette
nuit — les plateformes plus rapides que la République — tient en une phrase
prononcée au petit matin par une agisseuse de crise de l'Élysée : « Nous
cherchions un haut-parleur ; il n'y en avait plus. »

À 23 h 45, le ministère de l'Intérieur publie un communiqué de démenti sur son
site, qui n'a pas été compromis. Mais des captures tronquées et des copies
frauduleuses du communiqué, relayées par des comptes créés à l'avance, y
ajoutent une phrase : « Ne cédez pas à la panique ; préparez un sac de survie. »
La confusion ne suppose pas que tout le réseau de l'État ait cédé : elle suffit
à rendre incertaine, pour un public déjà alarmé, la preuve qu'une page est bien
celle du ministère.

La cellule de crise s'assemble à l'Élysée et au Centre interministériel de
crise ; le Centre de planification et de conduite des opérations de Balard est
mis en alerte pour ses moyens propres. Les communications sécurisées de l'État
fonctionnent : l'ANSSI, rattachée au Premier ministre par le SGDSN, conduit
l'analyse technique avec les opérateurs ; le ministère de l'Intérieur coordonne
les préfets et la sécurité civile ; Jean-Yves Le Drian engage les moyens du
ministère de la Défense à l'appui, sans leur confier la direction civile de la
crise. François Hollande enregistre depuis une liaison protégée un message de
soixante-dix secondes : « Je suis en vie. Les annonces que vous entendez sont
fausses. Restez chez vous. » Il est acheminé vers les préfectures, des radios
locales intactes et quelques médias étrangers francophones, mais il n'existe
pas encore de voie nationale, connue de tous, pour le porter. À 3 heures, sa
voix est authentique sans être massivement audible : c'est précisément la
faille politique que la branche va révéler.

Dans la nuit, la circulation s'installe sur les autoroutes du Nord, de l'Est
et du Sud-Est. Ce ne sont pas des colonnes de fuite, mais un suintement : des
familles parties avant l'aube, des réservoirs remplis. Les préfets mobilisent
les dispositifs de sécurité civile pour fluidifier et démentir ; ils ne
déclenchent pas une évacuation imaginaire. Il n'y a pas de catastrophe à
secourir, seulement des images fausses qui ont produit les effets d'un ordre.

## La physique ne suffit pas — le jeudi 9 avril

À 4 h 30, le Premier ministre demande le concours des armées pour protéger les
sites et rétablir leurs accès, sous coordination civile. Le colonel François
Renard, du 8e régiment de transmissions, arrive à 6 h 30 au siège de France
Télévisions, 7 esplanade Henri de France, dans le 15e arrondissement. Ses
équipes sécurisent le périmètre, l'alimentation et les liaisons de crise ; les
techniciens de France Télévisions, de TDF et les spécialistes dépêchés par
l'ANSSI gardent la main sur les régies et la conservation des preuves. Ni
l'armée ni l'ANSSI ne deviennent une rédaction.

### La régie morte

Sur les écrans de France 2, à 7 heures, le bandeau d'évacuation continue de
défiler. La régie est redevenue accessible, mais plusieurs chaînes de
contribution et de secours conservent la dernière instruction reçue. Les faux
messages n'ont pas donné aux assaillants un pouvoir magique sur toute la TNT :
ils ont abusé de quelques maillons de supervision et de bascule, assez pour
prolonger le signal sur les réseaux qui les suivent. Couper un bâtiment ne
suffit donc pas. Renard comprend, devant l'écran, la leçon qui figurera en tête
de son rapport : « On ne reprend pas une diffusion en prenant un bâtiment ; on
la reprend en reprenant une chaîne. » Les heures suivantes seront une reprise
coordonnée, opérateur par opérateur, et non une occupation des rédactions.

Le jeudi s'installe alors dans un partage du réel : l'État tient les lieux,
les assaillants tiennent encore certains flux. L'AFP, place de la Bourse,
diffuse des dépêches falsifiées, que quelques rédactions étrangères reprennent
avant correction. Le CAC 40 cède ; les autorités européennes demandent des
explications que Paris ne peut d'abord transmettre que par ses voies sécurisées
et diplomatiques. À Bruxelles comme à Washington, personne ne sait
immédiatement quelle source publique française faire primer.

À midi, la direction de l'Intérieur obtient des plateformes le référencement
d'un communiqué unique ; le démenti officiel, enfin visible, arrive quatorze
heures après le début de la crise. Dans les supermarchés d'Île-de-France, les
rayons d'eau en bouteille sont vides depuis 8 h. La panique reste contenue —
un mort dans un accident sur l'A6, des dizaines de blessés de circonstance —
mais elle est physique, mesurable, et la télévision n'a tiré aucun coup de
feu.

## Le jour des journaux — le jeudi soir et la nuit du 9 au 10

Privé de canaux audiovisuels sûrs, l'État redescend les technologies. Dans
l'après-midi du jeudi, les grands quotidiens nationaux remanient leurs unes et
tiennent des éditions spéciales en kiosque dès le vendredi à l'aube : une page,
recto verso, avec le message présidentiel, le démenti de la préfecture et la
liste des numéros utiles. L'imprimé n'est pas infalsifiable — une fausse édition
reste possible — mais la fabrication et la distribution d'un tirage de masse
laissent des traces physiques. Cette friction redevient une ressource.

À la tombée de la nuit, un deuxième fil est trouvé. L'émetteur d'Allouis,
dans le Cher, diffuse encore, en 2015, France Inter en grandes ondes sur
162 kilohertz : dans notre histoire, il sera éteint le 31 décembre 2016.
Dans celle-ci, il devient en une nuit la colonne vertébrale de la
République.

### La voix d'Allouis

Le jeudi à 21 h 40, une équipe conjointe de TDF et de la préfecture du Cher
accède au site d'Allouis. L'émetteur n'est pas une station de télévision de
secours : il ne peut diffuser qu'un programme audio, vers des postes capables
de recevoir les grandes ondes. Il faut vérifier son alimentation, disposer
d'un studio, d'une liaison de contribution distincte de Paris et d'un personnel
habilité à le commander. Après plusieurs heures, TDF bascule l'entrée sur un
studio de Radio France à Bourges, relié par une voie indépendante. Une attachée
de préfecture et une journaliste locale lisent le communiqué du gouvernement,
l'heure exacte et les numéros utiles. La portée des grandes ondes la nuit
dépasse largement le Cher ; dans les cuisines et les voitures équipées, une
voix française lisible remplace le silence. Elle ne touche qu'une fraction du
public, sans images ni retour d'information. Le paradoxe est noté dès le
lendemain : une infrastructure que l'on croyait vieillissante a fourni un
ultime canal, non une solution complète.

Dans la même nuit, la purge progresse. Les équipes de Renard, épaulées par
les ingénieurs de TDF et les analystes de l'ANSSI, remontent la chaîne de
distribution tête de réseau par tête de réseau : isolation, nettoyage,
redémarrage sur configurations sauvegardées, tests. C'est un travail
d'horloger sous contrainte, ralenti par la crainte de destructions
additionnelles — les assaillants ont piégé les configurations, et un
redémarrage maladroit efface des jours de travail.

## La purge — le vendredi 10 avril

Le vendredi à 10 h 17, trente-six heures après le premier faux bandeau, les
opérateurs concernés diffusent une image fixe : « Programmes interrompus —
message des autorités en cours de préparation. » À 14 heures, une édition
commune, préparée dans un studio de repli de l'Assemblée nationale, diffuse le
discours du président de la République : « J'ai vécu ces trente-six heures
comme vous. Je n'ai pas pu vous parler aussi vite que je le devais, parce que
quelqu'un a attaqué nos systèmes. C'est, pour notre souveraineté, un acte de
guerre. La République y répondra. »

L'expression — « acte de guerre » — est politique, non juridique. En avril
2015, aucun État n'est nommé, aucune opération de représailles n'est annoncée,
et les éléments techniques ne suffisent pas encore à une attribution publique.
La France consulte ses partenaires européens et alliés, transmet les indices à
la justice et renforce ses défenses ; elle n'entre pas pour autant dans une
guerre internationale. Les journaux conserveront pourtant le raccourci de
« première cyberguerre française ». Le samedi 11 avril au matin, la France
rediffuse ses programmes. Le bilan tient en quelques chiffres : aucun mort
directement imputable à un assaillant ; une cinquantaine de blessés dans les
mouvements de panique ; des dizaines de milliers de nuitées passées dans des
voitures ou des gymnases ; une économie qui découvre ce que coûte une journée
de rumeur. Et, partout, la même question, qui ne quittera plus le débat public :
comment distinguer, demain, une annonce vraie d'une annonce parfaitement
contrefaite ?

---

# III. L'après-coup — Printemps-automne 2015, comprendre

## La commission d'enquête

Dès la reprise, une commission d'enquête parlementaire commune est
constituée. Elle est présidée par un député UMP de la Somme, Jean-Jacques
Bourdu, et siège quatre mois, auditions publiques comprises. Son rapport,
publié le 15 janvier 2016, tient en trois constats.

Premier constat : la sophistication. La préparation longue, les accès de
maintenance détournés et l'activation coordonnée sont compatibles avec une
opération d'un niveau étatique, sans suffire à en apporter la preuve publique.
Deuxième constat : la défaillance n'était pas une contagion automatique entre
diffuseurs, mais une chaîne de sous-traitance trop peu cartographiée. « Nous
avons fait confiance à la bonne foi d'intermédiaires qui n'étaient pas équipés
pour la porter », écrit la commission. Troisième constat : l'État a gardé des
communications sécurisées, mais n'a disposé d'aucun canal public authentifiable
et assez résilient. Le message présidentiel du 9 avril, notent les rapporteurs,
« a dû voyager par des voies qu'une partie du pays ne connaissait pas ».

Ces trois constats — une attribution incertaine mais grave, une chaîne
d'approvisionnement poreuse et l'absence de canaux publics de survie —
deviendront les trois piliers de la réponse française.

## Les mesures immédiates

Le gouvernement ne peut pas donner à l'ANSSI un pouvoir général de commande
sur les médias privés. Il présente donc un régime temporaire de sécurité de
crise : une décision motivée du Premier ministre, limitée dans son objet et sa
durée, peut imposer audit, isolement technique ou réquisition de moyens aux
seuls opérateurs désignés. Les préfets gardent leurs pouvoirs de coordination
et de réquisition de crise ; toute atteinte supplémentaire aux locaux ou aux
données doit relever d'un fondement légal distinct. Le dispositif est contesté
par la Défenseure des droits et par plusieurs associations de libertés
numériques. La CNIL obtient un suivi des traitements de données, tandis que le
juge administratif peut en contrôler l'urgence et la proportionnalité : la
première pierre d'un équilibre durable entre l'urgence et le contrôle.

En juillet 2015, la France crée, sous l'autorité du chef d'état-major des
armées, un commandement unifié de la cyberdéfense. Dans notre histoire,
COMCYBER naîtra en 2017 ; dans celle-ci, la nuit du 8 avril accélère cette
réforme. Sa compétence demeure celle du ministère de la Défense et des
opérations militaires : l'assistance aux infrastructures civiles exige une
demande des autorités civiles et ne vaut ni prise de contrôle éditoriale ni
pouvoir de police. Une composante sans équivalent réel lui est adjointe : la
brigade de protection des systèmes essentiels, chargée d'assurer accès,
énergie, liaisons et sécurité physique lorsque les opérateurs civils doivent
rétablir leurs installations.

---

# IV. 2015-2016 — La loi

## La loi relative à la sécurité de la continuité informationnelle

Promulguée au printemps 2016, après examen par les deux chambres et contrôle
du Conseil constitutionnel, la loi crée cinq choses.

- Une réserve hertzienne : trente-deux fréquences en grandes ondes et ondes
  moyennes, seize en modulation de fréquence, huit en ondes courtes,
  réservées à la diffusion d'urgence de la parole publique. Elles sont
  gérées par un établissement public nouveau, l'Établissement de diffusion
  de sécurité (EDS), né en juin 2016.
- Un registre d'authentification des communications officielles : Fresque.
  L'ANSSI en fixe les exigences de sécurité, qualifie les composants et audite
  le service ; la CCI tient le registre public des clés et révocations. Chaque
  autorité émettrice conserve sa propre clé. Une alerte nationale requiert deux
  agents habilités de cette autorité, sur modules distincts ; le registre
  atteste l'origine, l'heure et l'intégrité du message, jamais sa véracité.
- Une brigade de protection des systèmes essentiels (BPSE), unité
  interarmées de deux mille quatre cents militaires, chargée de la protection
  physique, de l'accès et de la continuité technique des infrastructures de
  diffusion et de données. Son intervention hors emprise militaire suppose la
  demande de l'opérateur ou une réquisition civile formelle ; elle ne peut ni
  diriger une rédaction ni exploiter ses données journalistiques.
- Une obligation de redondance analogique pour tout organisme public de
  diffusion : un moyen de bas débit, mais un moyen.
- Une cellule de continuité informationnelle (CCI), placée auprès du SGDSN,
  chargée de la préparation, de la coordination et de l'entraînement. Elle
  n'attribue pas les attaques et ne se substitue ni aux autorités judiciaires,
  ni aux directeurs de publication.

Le vote, à l'Assemblée, est de 399 voix pour, 87 contre, 51 abstentions.
Des députés de plusieurs groupes contestent moins la nécessité d'une réserve
que la tentation d'une « vérité d'État ». « Qui signe, qui contrôle les
habilitations, et qu'arrivera-t-il le jour où un pouvoir utilisera Fresque pour
faire passer sa politique pour un fait ? », avertit la députée Mélanie Louvet.
La loi répond en séparant le registre technique, l'autorité qui parle et le
contrôle juridictionnel ; elle n'empêche pas l'usage contestable d'une parole
authentique. La réponse viendra, comme souvent, de la pratique plus que du
texte.

## Le coût

La montée en charge coûte 1,8 milliard d'euros sur cinq ans — 360 millions
par an entre 2016 et 2020, investissement compris : émetteurs remis en
état, gestion des clés, formation de la brigade, exercices. C'est, à titre
de comparaison, le prix de deux kilomètres de ligne à grande vitesse. Le
régime de croisière, atteint en 2021, sera de 210 millions par an. Les
critiques budgétaires pointeront longtemps le paradoxe d'un pays qui a
payé, en 2011, l'extinction de la télévision analogique et qui, cinq ans
plus tard, paie la résurrection d'un parc d'ondes. La réponse des
promoteurs du système tient en une phrase : on n'achète pas de la
modernité, on achète de l'indestructible.

---

# V. 2016-2018 — Les gardiens

## L'Établissement de diffusion de sécurité

L'EDS est installé à Paris, avec cinq antennes régionales. Son premier
directeur, Yves Fermont, cinquante-huit ans, ancien préfet de Maine-et-Loire,
est un homme de continuité d'État, pas un homme d'antennes ; il passera son
mandat à apprendre la propagation des ondes longues. L'établissement n'hérite
pas du parc privé de TDF : il passe avec TDF et les autres opérateurs des
contrats de disponibilité, d'entretien et de bascule. Le maintien d'Allouis,
dont l'extinction programmée est annulée — dans notre histoire, France Inter y
cesse d'émettre le 31 décembre 2016 —, en devient le symbole. Des émetteurs
d'ondes moyennes et des sites d'ondes courtes sont maintenus en veille. Chaque
site contractuellement retenu reçoit groupe électrogène, liaison indépendante
et accès routier propre.

Dans ses premières années, le réseau ne diffuse rien en temps normal. Les
économistes y voient un musée ; Fermont répond qu'un pare-feu n'a pas
d'audience non plus.

## Fresque

Le système Fresque est conçu par une équipe de vingt-trois ingénieurs de
l'ANSSI, dirigée par Marie-Hélène Dubreuil, trente et un ans en 2016, dont la
fiche de poste tient en une ligne : « rendre l'authenticité vérifiable par un
citoyen sans smartphone ». Ce n'est pas une machine qui décrète le vrai. Une
autorité publie son propre message avec sa clé ; pour une alerte de sécurité
civile, deux agents habilités de cette autorité doivent l'approuver sur deux
modules distincts. La signature circule avec le texte, le son ou l'image et se
vérifie par le registre, une application, un site indépendant ou des terminaux
mis à disposition dans les services publics. Elle ne dit que trois choses :
quelle autorité a émis le message, quand, et que le contenu n'a pas changé.

Le déploiement commence par le Premier ministre et le ministre de l'Intérieur
en 2016, s'étend à l'Élysée et aux préfets en 2017, aux collectivités en 2018.
Des récepteurs simples équipent les mairies, bibliothèques et centres de
secours ; personne n'est tenu d'en posséder un. Le principe est simple ; son
usage est une discipline. La première année, des messages signés arrivent avec
des coquilles, des retards, un affolement des secrétariats généraux. Dubreuil
impose une règle qui deviendra la marque du système : mieux vaut un message
signé tard qu'un message parfait non vérifiable.

## Les exercices

En mars 2017, l'EDS, l'ANSSI et la BPSE conduisent le premier exercice
d'ensemble, l'opération Écho : soixante-douze heures d'un scénario calqué
sur avril 2015, huit cents participants. Les conclusions sont sans
complaisance : dix-huit minutes pour basculer les émetteurs de secours
au lieu de cinq prévues ; quatre minutes pour signer au lieu de deux ;
des liaisons radio incompatibles entre les trois opérateurs du système.
« Nous avons prouvé que nous savions le faire, écrit Dubreuil dans le
rapport d'exercice ; nous avons aussi prouvé qu'en conditions réelles,
fatigués et observés, nous mettrions une heure. Il faut répéter. »

L'exercice devient semestriel, avec une hypothèse changeante : attaque
combinée cyber-électronique en 2018, attaque physique contre les émetteurs
en 2019, attaque hybride avec drones en 2020. Chaque édition révèle des
failles ; chaque faille est corrigée dans l'édition suivante. C'est la
définition même, plate et coûteuse, de la résilience.

---

# VI. 2017-2018 — Les soldats de l'ombre

## La brigade de protection des systèmes essentiels

La BPSE devient opérationnelle en janvier 2018, sous le commandement du
colonel François Renard — l'homme de l'esplanade Henri de France. La structure
tient en cinq compagnies de quatre cent quatre-vingts personnes : diffusion
audiovisuelle ; centres de données et opérateurs ; liaisons d'urgence et sites
d'émission ; logistique et maintenance analogique ; instruction et relève. Sa
doctrine d'emploi ne transforme pas les infrastructures civiles en emprises
militaires : l'opérateur demande l'aide, ou le Premier ministre et l'Intérieur
la réquisitionnent pour une mission, un lieu et une durée définis. Le préfet
coordonne localement ; le directeur technique civil décide des remises en
service ; l'officier protège les personnes, l'accès, l'énergie et les liaisons.

Renard impose un recrutement atypique : moitié transmetteurs et
cyberdéfenseurs, moitié sapeurs et spécialistes du génie électrique. « Je ne
forme pas des hackers, dit-il aux promotions ; je forme des militaires qui
comprennent qu'un centre de données est une infrastructure civile. Notre travail
est de permettre aux civils de la réparer, pas de parler à leur place. »

La formation dure un an : six mois d'instruction technique à l'école
supérieure et d'application des transmissions, six mois d'entraînement
opérationnel, sur des répliques de régies et de sites d'émetteurs
construites pour l'occasion. Les meilleurs éléments sont ceux qui ont vécu
avril 2015 comme techniciens civils : l'armée les a cherchés, et beaucoup
ont signé.

## La première mission réelle

Le 20 avril 2017, soir de l'attentat des Champs-Élysées, une chaîne
d'information continue diffuse pendant quarante minutes un entrefilet erroné
sur la mort d'un second policier. La BPSE n'entre pas dans la rédaction : à la
demande de l'opérateur, elle sécurise son site de repli et maintient ses
liaisons, tandis que la CCI publie un démenti Fresque sur les canaux disponibles.
L'EDS ne prend l'antenne que sur ses propres fréquences de réserve. Le public,
cette fois, sait où vérifier. L'incident, mineur, devient le cas d'école des
écoles d'état-major européennes.

---

# VII. 2017-2019 — La doctrine

## Le document-cadre

En juillet 2017, le SGDSN publie le document-cadre de la continuité de
la réalité, rédigé par un groupe de travail de dix-sept personnes dirigé
par Nadine Faury, sous-directrice au SGDSN. Cinq principes :

1. **Présomption de compromission** : en crise informationnelle, tout message,
   numérique ou non, peut être imité ou déformé. Une signature Fresque permet
   d'en contrôler la provenance et l'intégrité ; elle ne dispense pas de juger
   son contenu.
2. **Redondance** : toute information essentielle existe sur au moins trois
   canaux disjoints, dont un analogique.
3. **Résilience matérielle** : l'onde peut fournir un canal autonome lorsque
   le numérique est indisponible ; elle n'est ni plus vraie ni invulnérable,
   seulement différente et plus coûteuse à détourner à grande échelle.
4. **Authenticité, non vérité** : la signature établit l'auteur et l'intégrité
   d'une annonce publique, jamais la vérité de l'affirmation qu'elle contient.
5. **Continuité** : la capacité de l'État à informer ne s'interrompt pas,
   quoi qu'il arrive aux réseaux.

Le cinquième principe est le plus politique. Il signifie que la République
s'interdit de se taire, même privée de ses moyens ordinaires — et qu'elle
s'en donne les moyens extraordinaires. Le document-cadre, d'abord destiné
aux administrations, sera enseigné à Sciences Po et à l'École de guerre,
traduit en six langues, et contesté partout où l'on y lira une
nationalisation de la vérité. Le débat est ancien et légitime ; il
prospérera sur une ambiguïté réelle du système, que le chapitre suivant
examine.

## La société civile

Dès 2018, les opérateurs d'importance vitale peuvent inscrire dans Fresque
leurs avis de continuité de service — le cadre créé par la loi de programmation
militaire de 2014 reçoit ainsi une importance politique inédite. Ils signent en
leur nom : énergie, transport, hôpitaux ou télécoms ne peuvent jamais revêtir
leur message du sceau de l'État. Les syndicats négocient le statut des journaux
de vérification et obtiennent que leur consultation ne devienne pas un
instrument de surveillance des horaires. L'accès citoyen reste volontaire :
application, site, relais radio et terminaux publics, sans préinstallation
obligatoire sur les téléphones. Bruxelles accepte l'interopérabilité technique
et la résilience des entités critiques, mais laisse l'organisation des alertes
et de la diffusion à chaque État membre.

---

# VIII. 2016-2019 — Résistances et paradoxes

## Les critiques

Le système a ses ennemis, et les meilleurs ne sont pas les plus
idéologiques. L'essayiste Antoine Baconnier publie en 2017 le pamphlet qui
fixera la critique : « Fresque garantit qu'un message vient du pouvoir ;
il ne garantit pas qu'il soit vrai. Vous signez la provenance, vous
fabriquez l'autorité. » L'argument est exact, et le système l'assume :
Fresque n'est pas un oracle, c'est un notaire. Mais Baconnier pointe une
dérive possible : la signature d'une annonce officielle sur une mesure
politiquement contestée donne à celle-ci l'apparence d'un fait vérifié.
En 2021, un message Fresque sur la réforme des retraites déclenchera
exactement cette polémique, et le SGDSN devra rappeler sa doctrine :
signer l'identité, jamais la sagesse.

D'autres critiques sont techniques. Le chercheur Xavier Lagane, du CNRS,
démontre en 2018 que la chaîne d'approvisionnement des modules scellés
repose sur un fournisseur unique, et que la compromission de ce maillon
réduirait le système à un folklore. L'ANSSI, piquée au vif, diversifie les
sources — deux fabricants, dont un processus français, contrôle par une
équipe académique indépendante. Lagane entrera au conseil scientifique de
l'agence en 2020 : la critique intégrée vaut mieux que la critique
subie.

## Le paradoxe de l'analogique

La redondance analogique est le poste le plus moqué du budget : entretenir,
pour zéro audience quotidienne, des mâts que la téléphonie mobile a
remplacés partout. Le député Alain Roussin, rapporteur du budget des
transmissions, en fait son cheval de bataille parlementaire : « Nous
payons chaque année la dessiccation d'un monde disparu. » La réponse de
Fermont à l'Assemblée est devenue classique : « Le monde n'a pas disparu ;
il s'est rendu facultatif. Ce qui est facultatif se coupe ; ce qui est
archaïque survit. » L'usage donnera raison aux deux : les activations
réelles seront rares — trois entre 2017 et 2024, toujours brèves — mais
chacune justifiera, à elle seule, une décennie de budget.

## Le paradoxe militaire

La BPSE, enfin, pose une question de régime : une brigade pour protéger la
circulation de l'information, n'est-ce pas l'armée aux portes des rédactions ?
Le Conseil d'État, saisi en 2017, encadre strictement le décret d'application :
ordre écrit, motif, périmètre et durée ; responsabilité du préfet pour la
coordination ; aucune compétence de contenu, aucun accès aux données
journalistiques ni aux sources, sauf procédure judiciaire ordinaire. Chaque
intervention fait l'objet d'un compte rendu public différé lorsque la sécurité
le permet. Les rédactions obtiennent un droit d'alerte direct auprès du préfet.
La loi de 2019 consacre cette indépendance : une protection physique peut être
organisée autour d'un média, jamais une tutelle militaire sur son travail.

---

# IX. 2018-2021 — L'épreuve du réel

## Les Gilets jaunes

Le mouvement qui commence en novembre 2018 est la première crise sociale de
l'ère de la vérification. La contestation ne s'attaque pas seulement au
système : elle s'en sert et le conteste. Les faux qui circulent — déclarations
inventées, vidéos recadrées, préfectures contrefaites — peuvent être plus vite
rapportés à une source ou à l'absence de source. Les manifestants consultent
Fresque, y compris pour vérifier les fausses nouvelles qui les arrangent le
moins, sans en conclure que la parole officielle est vraie. Le système n'apaise
rien — ce n'est pas son métier — et n'empêche ni les rumeurs ni la violence ; il
offre seulement un point de départ commun pour les contester.

## La pandémie

L'épidémie de 2020 est l'épreuve pour laquelle tout avait été construit,
et elle arrive par le mauvais bout : pas d'attaque, mais une infinité de
rumeurs, un public confiné, et un besoin quotidien de parole publique
vérifiable. Le gouvernement signe ses annonces ; l'EDS, qui n'émettait
jamais en temps normal, ouvre un bulletin quotidien, le « point de 18
heures », lu sur les fréquences de réserve et rediffusé partout :
chiffres, mesures, réponses aux cinq rumeurs du jour. Trois millions
d'auditeurs par soir, la première année. Le format est austère, presque
guerrier ; il devient, par la force des choses, le rendez-vous le plus
écouté de la parole publique française depuis les allocutions du général
de Gaulle.

La signature ne convertit personne à la science — les opposants à la
vaccination s'organisent, comme partout — et les rumeurs se renouvellent. Elle
permet seulement d'identifier plus vite les annonces qui proviennent réellement
des autorités et celles qui les imitent. Le coût démocratique reste immense ;
Fresque n'efface ni le désaccord politique ni l'incertitude scientifique.

## Les attaques

Entre 2020 et 2021, la France subit trois offensives majeures — un
rançongiciel contre un opérateur de transport francilien, une tentative contre
l'assurance maladie, un déni de service massif contre l'Éducation nationale.
Chacune est contenue dans des délais plus courts qu'en 2015 grâce aux plans de
substitution et aux exercices. Aucune ne reproduit l'enchaînement précis des
trente-six heures ; aucune doctrine ne garantit qu'un autre enchaînement ne se
produira pas. Son succès partiel devient son propre problème politique : le
danger paraît abstrait, donc plus personne ne comprend pourquoi on paie les
pompiers.

---

# X. 2019-2024 — Les effets imprévus

## La fracture de vérification

L'effet le plus durable est sociologique, et personne ne l'avait prédit. La
vérification, pensée comme un réflexe citoyen universel, devient un marqueur
social : les classes moyennes équipées vérifient tout, tout le temps, avec une
anxiété propre ; les jeunes des plateformes délèguent la vérification aux
créateurs qu'ils suivent, qui la théâtralisent ; les personnes âgées reviennent
à une confiance de proximité — le facteur, le médecin, l'émetteur d'Allouis.
Le sociologue qui cartographiera cette fracture en 2023 la résumera ainsi : « La
République a rendu l'origine vérifiable ; elle n'a pas rendu la confiance égale. »

## Le modèle français

À l'étranger, le système fascine et inquiète. L'Allemagne l'étudie et refuse
d'en faire un dispositif fédéral unique ; le Royaume-Uni reprend certains
standards cryptographiques, pas les ondes. Les États-Unis s'enlisent dans un
débat constitutionnel. L'Union européenne n'adopte pas une « directive de
vérité » : la diffusion d'alerte reste largement nationale. En 2021, elle
adopte une recommandation et un profil d'interopérabilité pour la résilience
des entités critiques, auquel plusieurs États se raccordent volontairement.
La France demeure seule à entretenir une réserve de grandes ondes. Les
diplomates appellent cela le modèle français, avec ce mélange d'admiration et
d'agacement que l'expression charrie toujours.

## L'arme retournée

La signature, enfin, devient un enjeu de pouvoir intérieur. L'épisode des
retraites de 2021 — une réforme annoncée dans un message Fresque comme une
alerte de sécurité civile — ouvre la brèche : l'origine d'une politique peut
être authentifiée sans que sa contestation soit moins légitime. En 2024, le
registre est étendu aux avis institutionnels des présidences parlementaires et
aux décisions publiques des juridictions, chacun sous son propre sceau. Les
partis et les plateformes peuvent utiliser des signatures ordinaires, mais pas
se présenter comme une autorité publique. Nadine Faury, devenue conseillère
d'État, résume l'esprit de la réforme : « La signature n'appartient pas au
pouvoir ; elle appartient à la fonction. Les fonctions changent de mains. »

---

# XI. 2024 — L'architecture et la culture

## Trois piliers

En 2024, l'architecture française repose sur l'EDS — cinquante-six fréquences,
cinq antennes régionales, trois cent vingt agents, quatre-vingt-cinq millions
d'euros par an —, sur Fresque — douze millions d'utilisations logicielles,
vingt mille terminaux publics, huit mille trois cents agents habilités,
quarante-cinq millions par an —, et sur la BPSE — deux mille quatre cents
militaires, cent vingt sites couverts par un plan de protection, quarante
exercices par an, quatre-vingts millions par an. Le régime de croisière coûte
deux cent dix millions d'euros annuels, moins de un centième de pour cent du
produit intérieur brut, et emploie directement, entre l'établissement,
l'agence et la brigade, un peu moins de quatre mille agents.

C'est, rapporté au budget de l'État, une ligne. C'est, rapporté à la
nuit du 8 avril 2015, la différence entre une République qui s'exprime et
une République qu'on imite.

## La culture de la vérification

L'effet le plus profond est pédagogique. Les programmes d'histoire et
d'éducation civique incluent, depuis la révision de 2023, un apprentissage de
la provenance des documents, des sources signées et de leurs limites. Les
élèves vérifient une annonce sur les outils publics de l'établissement ; ils
apprennent surtout qu'un voyant vert établit une origine, pas un fait. Les
enseignants en font le socle du raisonnement critique ; les adolescents en font
aussi un jeu, un réflexe et parfois une provocation. Une institutrice de Lyon
le dit mieux que les circulaires : « On ne leur demande pas de croire le
système. On leur apprend à vérifier, puis à questionner. »

---

# État final — 8 avril 2025

## Institutions

La France de ce jour est une République de soixante-huit millions d'habitants,
membre de l'Union européenne et de l'OTAN. Les institutions sont celles de la
Ve République ; la loi de 2016 et ses successeurs n'ont pas changé la
Constitution, seulement ses habitudes. La présidence et le Gouvernement
authentifient leurs communications institutionnelles ; les autres autorités
publiques disposent de sceaux distincts. Le point de 18 heures, maintenu après
la pandémie, rassemble encore un million et demi d'auditeurs réguliers.

Le système a été activé dix-sept fois depuis sa création, dont trois fois la
réserve hertzienne en entier. Aucune crise informationnelle n'a reproduit les
trente-six heures. La dernière tentative sérieuse, en 2023, un montage audio du
chef de l'État, a tenu onze minutes entre sa publication et la première
contre-information publique ; les copies et commentaires, eux, ont circulé des
jours durant.

## Société et économie

L'industrie française de la cybersécurité emploie quarante-cinq mille
personnes et pèse douze milliards d'euros de chiffre d'affaires annuel ;
la réputation du dispositif national y est devenue un argument
d'exportation. La société, elle, vit avec son système comme on vit avec
une ceinture de sécurité : sans y penser, sauf au moment de boucler. La
défiance documentée — chaque Français vérifie en moyenne, selon les
instituts de sondage, trois annonces publiques par semaine — est devenue
un trait national, décrit tour à tour comme une maturité civique et
comme une névrose collective.

## Tensions ouvertes

Trois lignes de fracture restent vives à la date de l'état final. La première
est l'usage de la signature : les plateformes privées peuvent signer leurs
contenus, mais réclament une place dans l'annuaire de Fresque, que l'ANSSI et la
CCI refusent de transformer en label général de véracité. Le contentieux circule
entre Bruxelles et Paris. La deuxième est l'héritage : les ondes coûtent,
l'opinion oublie, et chaque budget de l'EDS est désormais voté dans
l'indifférence, ce qui est la manière tranquille de préparer les économies. La
troisième est la portée : rien dans le système ne protège des mensonges non
signés, et l'essentiel de la désinformation de 2025 ne prétend plus être
officielle — elle a appris à prospérer hors du registre. Fresque a réduit une
forme d'usurpation ; il n'a gagné aucune guerre contre le mensonge.

## La place de la France

L'arrangement européen de coopération sur la continuité informationnelle,
adopté en 2023, reprend des standards d'interopérabilité inspirés de Fresque
sans imposer le modèle français ni ses ondes. La France n'a pas converti le
monde ; elle lui a fourni un vocabulaire et un précédent, ce qui, pour une
puissance moyenne, est la forme la plus durable de la puissance.

---

# Conclusion — Ce que la France a gagné, perdu et déformé

La France de cette branche a gagné une capacité : celle de parler à ses
citoyens même quand ses réseaux sont pris. Elle a gagné une culture : la
vérification, devenue geste scolaire, réflexe citoyen, discipline
publique. Elle a gagné, enfin, une distinction plus nette entre
l'authenticité et la viralité : dans cette branche, un faux peut courir plus
vite qu'un vrai, et même imiter une autorité, mais il peut plus souvent être
confronté à une preuve publique de son origine ou de son absence d'origine.

Elle a perdu une forme d'innocence numérique. Le public de 2025 ne croit
plus spontanément une antenne, un site, une voix ; il vérifie, et la
vérification, devenue permanente, a un coût psychique que personne n'a
budgété. Elle a perdu aussi une tranquillité d'esprit démocratique : le
débat sur la propriété de la signature n'est pas clos, et chaque
extension du système — aux assemblées, aux collectivités, demain aux
juges — déplace un peu la frontière entre authentifier et autoriser.

Elle a déformé, surtout, le rapport entre l'archaïque et le moderne. En
2015, la modernité numérique était une évidence et les grandes ondes une
survivance ; en 2025, dans cette branche, le mât d'Allouis est un monument
national, la rotative du 9 avril est exposée au musée des Arts et
Métiers, et la doctrine qui organise la survie de la République repose
sur des technologies que la modernité avait déclarées mortes. La nuit du
8 au 10 avril 2015 a enseigné une leçon d'ingénieur devenue leçon
politique : ce qui est indispensable ne se reconnaît pas à sa modernité, mais à
la diversité des moyens qui permettent de le vérifier et de le réparer.

Le 8 avril 2025, à 22 h 17, dix ans exactement après le déclenchement de la
propagation contrefactuelle, l'EDS diffuse sur ses fréquences un message de
trois minutes. Il porte le sceau électronique de la présidence de la République
et est inscrit dans le registre Fresque ; l'ANSSI n'en certifie pas le contenu,
elle en a audité le dispositif. Il dit l'essentiel : ce qui a été pris une fois
peut être repris ; ce qui est signé peut être vérifié ; la République doit aussi
accepter d'être contredite sur ce qu'elle affirme.

Il est entendu par trois millions de personnes. Personne, cette fois, n'a
besoin de le croire sur parole.
