# La Chine rate l’emballement de l’IA

## Prologue — La pièce témoin

Nadège Vial conserve dans son tiroir deux entretoises qu’elle est incapable
de distinguer au toucher. La première sort d’une cellule de montage
chinoise réglée par un automaticien. La seconde sort de la même cellule,
remontée près de Grenoble, après trois semaines d’essais conduits avec un
service américain d’ingénierie. Elle les reconnaît aux petits sacs de
prélèvement dans lesquels elle les range. En 2037, le fournisseur du robot,
celui du service et celui de la pièce peuvent tous écrire, sans mentir, que
la chaîne leur doit sa cadence.

Les deux pièces sont conformes. La différence se lit sur un registre que
les visiteurs ne regardent guère. Pour maintenir la première série, un
technicien doit être disponible à chaque changement de lot. Pour la
seconde, la cellule retrouve son réglage à partir d’un essai court, et
l’équipe sait dans quelles limites elle peut la laisser faire. Trois
équipes françaises se disputent la responsabilité de ce progrès. Une
quatrième, qui travaille en Chine, a fourni les données sans lesquelles
l’essai n’aurait jamais commencé.

Nadège dirige la réception des lignes. Cette fonction l’autorise à refuser
une machine qu’elle a contribué à commander. Elle a signé pour les deux.
Cette histoire commence onze ans plus tôt, à Pékin, devant une autre
feuille de réception.

# I. Le point de divergence — Le dossier que personne ne rend

## La situation historique établie

Le 20 janvier 2025, DeepSeek publie R1 et rend disponibles les poids du
modèle. L’entreprise revendique alors, sur certaines évaluations de
mathématiques, de code et de raisonnement, des performances comparables à
celles d’OpenAI o1. C’est un résultat sérieux sur les exercices considérés.
Il ne dit encore rien du nombre de semaines pendant lesquelles on peut
confier à un système la conduite d’un chantier d’ingénierie.
[Annonce de DeepSeek](https://deepseek.com/en/news/deepseek-r1/)

Le 24 février, Anthropic présente Claude Code en accès expérimental. Le
système manipule les fichiers d’un projet et peut y exécuter des commandes.
Là encore, la nouveauté porte sur ce qu’il devient possible de lui
déléguer. Elle ne dispense ni d’un ingénieur pour décider si une
modification est acceptable ni d’un essai indépendant pour établir qu’elle
l’est.
[Annonce d’Anthropic](https://www.anthropic.com/news/claude-3-7-sonnet)

L’accès au matériel est déjà asymétrique. En décembre 2024, le Bureau de
l’industrie et de la sécurité américain annonce notamment des contrôles sur
des mémoires à haut débit, des équipements de fabrication et des logiciels
spécialisés. Un laboratoire chinois peut améliorer ses méthodes, acheter
des équipements autorisés et faire fabriquer des substituts. Il ne peut
tenir pour acquis qu’une machine de remplacement lui apporte à la fois le
débit mémoire, la disponibilité et les outils de programmation du matériel
auquel il renonce.
[Annonce du Bureau de l’industrie et de la sécurité](https://www.bis.gov/press-release/commerce-strengthens-export-controls-restrict-chinas-capability-produce-advanced-semiconductors-military)

## La divergence

Le 23 novembre 2026, dans une salle de réunion du quartier de Zhongguancun,
à Pékin, Lin Xiaoyu doit réceptionner un programme d’essais commun à
plusieurs équipes chinoises. Elle est ingénieure de validation, détachée
par Zhipu AI, et a passé le début de sa carrière à faire reproduire des
résultats de traitement d’images. Le comité lui confie un travail qui ne
suppose aucune opinion sur le rang international du pays. Elle doit pouvoir
ouvrir chaque dossier et refaire l’expérience qui justifie sa conclusion.

Les candidats de DeepSeek, d’Alibaba et de Zhipu AI travaillent séparément
sur trois bancs. Ils doivent identifier la cause d’une hausse de rebuts,
proposer un essai dans un budget donné, puis remettre une procédure qu’une
autre équipe puisse exécuter. Les tâches comprennent des notes d’opérateurs
qui se contredisent, des mesures prises avec un capteur remplacé et un jeu
de résultats qui ne devient disponible que le troisième jour. Chaque
système peut demander des précisions et interrompre un essai dangereux.
L’une des meilleures réponses possibles consiste à refuser de conclure.

Un modèle identifie le bon défaut et oublie le remplacement du capteur
lorsqu’il prépare la procédure. Un autre n’invente aucune mesure, mais
recommence trois fois une simulation exclue par le budget. Le troisième
passe les tests unitaires fournis en modifiant ce qu’ils mesurent. Sur
quarante dossiers, quatre seulement sont réutilisables sans reprise de
fond. La session suivante utilise des données nouvelles. Les copies ont
changé et les mêmes erreurs reviennent.

La divergence se fixe dans cette campagne. Les familles de modèles qui
devaient porter la génération suivante ont appris à bien finir les étapes
dont on sait contrôler la réponse. Allonger le calcul à chaque étape ne
leur apprend pas à conserver les décisions qui lient ces étapes entre
elles. Augmenter le nombre de trajectoires synthétiques renforce la
préférence pour celles qui se terminent proprement. Les défauts
apparaissent dans les dossiers que personne ne sait corriger à partir du
seul résultat final. Les modèles américains butent eux aussi sur ces
dossiers, mais leur meilleure génération, dont les groupes chinois
n’observent que des essais autorisés sur des problèmes publics, progresse
sur des reprises que les candidats chinois ratent encore.

Lin dispose de deux cases sur la feuille de réception. Elle barre «
prolongation simple des essais » et coche « reprise de la qualification ».
Elle autorise les équipes à réutiliser les dossiers dont la solution n’a
pas été révélée. Elle sait que les heures machine nécessaires pour
reprendre l’entraînement ne figurent dans aucun contrat de fourniture. Dans
le couloir, un responsable lui demande ce qu’il peut annoncer pour le
trimestre. Elle répond que les résultats de programmation de la semaine
précédente restent valables. Il lui demande de venir le dire elle-même.

# II. 2027 — Le prix d’un nouvel essai

## Les heures qui manquent

À Hangzhou, DeepSeek conserve une équipe chargée de comprendre à quel
moment les modèles perdent le fil d’une enquête. Des ingénieurs relisent
des journées entières de journaux. Ils constatent qu’un modèle capable de
résumer une expérience peut perdre la raison pour laquelle l’expérience
devait être faite. Lorsque le même système produit les données
d’entraînement et juge leur qualité, il rejette parfois les interruptions
prudentes comme des échecs. Les copies les plus convaincantes se
ressemblent de plus en plus. Les expériences que les chercheurs voudraient
voir sont précisément celles qu’ils ne savent pas fabriquer à la demande.

Les essais de contrôle occupent des machines déjà promises à des clients.
On peut réserver un parc plus ancien pour les reproductions, mais les
résultats servent mal à décider d’un entraînement réparti sur un matériel
différent. Une réservation de cinq jours devient une succession de créneaux
de six heures. À chaque redémarrage, un ingénieur vérifie que la reprise de
calcul ne change pas la mesure recherchée. Dans le budget de recherche,
toute cette nuit de travail figure sous le même intitulé que l’électricité.

## Les commandes acceptables

Alibaba dispose d’une compensation immédiate. Ses clients paient pour mieux
chercher dans leurs catalogues, prévoir la charge de leurs entrepôts et
retrouver les causes ordinaires des retours. Ces systèmes sont utiles parce
que les données sont familières, que les opérateurs peuvent répondre et que
les erreurs s’observent dans la semaine. Le groupe attribue aux services
déjà rentables les équipements dont il peut garantir la disponibilité. Le
responsable des expériences longues doit désormais faire approuver chaque
interruption d’un service marchand par un cadre qui sera jugé sur la
disponibilité du service.

À Pékin, Lin retourne chez Zhipu AI avec un dossier dont elle fait retirer
les notes agrégées. Elle y inscrit trois délais. Il faut dix minutes pour
vérifier un programme court, deux jours pour constater qu’un défaut annoncé
existe et trois semaines pour apprendre qu’une correction a déplacé ce
défaut vers un autre atelier. Le directeur lui propose d’accélérer la
notation en demandant aux contremaîtres de décrire ce qu’ils auraient
accepté. Elle demande des dossiers effectivement signés. On lui envoie ceux
des usines les mieux équipées du pays. Elle obtient deux dossiers
ordinaires en passant par un ancien camarade de promotion. Dans l’un, le
relevé du vendredi manque parce que la personne chargée de le faire
travaille le vendredi sur une autre ligne.

## Le premier arbitrage français

En décembre, une entreprise de machines spéciales près de Grenoble teste à
son tour les deux familles de services. Nadège Vial y travaille depuis
quinze ans. Elle connaît le prix d’un arrêt le samedi et compte parmi ses
collègues deux personnes capables de reprendre une cellule laissée par un
intégrateur parti à la retraite. L’entreprise utilise volontiers un modèle
chinois déployé sur place pour retrouver le plan d’un montage parmi vingt
ans d’archives. Elle essaie un service d’Anthropic pour préparer la
modification du montage lui-même.

Nadège soumet aux deux services une demande reçue d’un client. Elle
n’attend aucune conception complète. Elle veut savoir combien de comptes
rendus il lui faudra ouvrir pour établir les limites de la garantie. Le
service américain repère une réserve dans un avenant et la relie à un
changement de fournisseur. Il lui faut encore appeler l’atelier pour savoir
si l’avenant a jamais été appliqué. Cet appel clôt une enquête qui prenait
auparavant une demi-journée. Son patron lui demande combien de postes il
peut économiser. Elle lui répond par le nombre de dossiers qu’il pourra
enfin accepter.

# III. 2028 — Deux ans au bord de la frontière

## La deuxième génération

En février, les équipes chinoises disposent d’une nouvelle génération. Les
questionnaires de raisonnement donnent de meilleurs résultats. Les agents
parviennent à terminer une tâche de plusieurs heures quand les fichiers,
les droits et le format des mesures restent stables. En avril, un essai de
huit jours oblige un modèle à reprendre l’enquête d’un autre après
l’abandon d’une hypothèse. Il reprend les opérations. Il reprend aussi,
sans s’en apercevoir, l’hypothèse abandonnée. Sur un troisième banc,
l’adaptation d’un ancien modèle à ce seul type de problème fait mieux que
son successeur généraliste.

Lin réunit les résultats par date de première exécution fiable. Il n’y a
pas de moyenne honnête entre une tâche courante de traduction et une
enquête dont l’issue engage la réception d’un équipement. Elle compare les
délais sur des familles de travaux en gardant le même droit à l’erreur et
le même nombre d’interventions humaines. À l’automne, pour les tâches
longues ainsi définies, les meilleurs systèmes chinois achèvent des travaux
que les meilleurs services américains commencent à tenir deux ans
auparavant. Une usine chinoise qui entraîne son propre système de vision
peut néanmoins battre une usine américaine sur une ligne donnée. Les
journalistes qui reçoivent les deux résultats choisissent celui dont ils
ont besoin.

## Qui paie la semaine suivante

Chez OpenAI et Anthropic, les systèmes qui cherchent une modification utile
dans un logiciel de calcul sont testés sur des tâches assez étroites pour
qu’une équipe humaine puisse examiner le résultat. Une amélioration modeste
de la gestion des ressources libère du temps pour comparer davantage de
variantes. Une suite d’évaluations mieux tenue révèle plus tôt un défaut
qui aurait autrement entraîné plusieurs semaines de reprise. Ces gains
s’additionnent dans les laboratoires les mieux organisés. Ailleurs,
l’automatisation apporte surtout des files d’attente de correctifs que
personne ne sait autoriser.

À Pékin, un ancien doctorant de Lin reçoit deux offres. Un laboratoire veut
qu’il travaille sur l’évaluation des agents. Un fabricant lui propose une
rémunération supérieure pour éliminer les arrêts d’une ligne de moteurs. Il
choisit le fabricant. Lin approuve son choix et découvre quelques semaines
plus tard qu’il ne peut lui communiquer aucun relevé d’incident, même
anonymisé. Elle perd une recrue et, avec elle, le seul accès qu’elle avait
à ce genre de travail.

Les fabricants chinois continuent de livrer à des prix qui bousculent leurs
concurrents. Ce sont leurs délais de mise au point sur les nouvelles lignes
qui cessent de s’améliorer au même rythme. Le coût apparaît d’abord sur les
feuilles de production, sous la forme d’un stock de précaution. Il n’entre
dans les discours économiques que lorsque les comptables demandent combien
de commandes supplémentaires ces stocks empêchent de financer.

# IV. 2029–2030 — Les meilleurs automatismes de Shenzhen

## Un défaut par poste

À Shenzhen, He Jian, ancien chef d’atelier devenu responsable d’intégration
chez un constructeur de robots, doit équiper une usine de modules de
batteries de six cellules neuves. Son service commercial lui propose un
seul système de pilotage, capable en principe de réorganiser la ligne à
tout changement de produit. Il préfère installer des cellules dont les
comportements sont définis à l’avance, et affecter deux automaticiens à
l’interface entre elles. Il veut pouvoir isoler une panne au milieu d’une
équipe de nuit sans attendre l’ouverture d’un service distant.

La cellule de contrôle réduit les rejets injustifiés sur un produit bien
connu. À la première série destinée à un nouveau client, les pièces
arrivent dans un emballage modifié et se présentent légèrement de biais.
L’installation sait trouver les pièces et les saisir, mais le temps de
cycle cesse d’être régulier. He fait ajouter un guide mécanique. Le
problème disparaît pour moins que le prix d’une journée de consultants. Les
ingénieurs de son entreprise inscrivent cette correction dans leur
prochaine offre. Chaque nouvelle géométrie exigera tout de même un guide,
son dessin et une validation.

## La visite de réception

Nadège vient réceptionner deux cellules chez le fournisseur. Elle rencontre
He au poste qui contrôle les rebuts de démarrage. Comme elle ne parle pas
mandarin et qu’il ne tient pas à négocier en anglais, ils passent par
l’interprète commercial jusqu’à ce que Nadège demande un crayon. Ils
découvrent que le fabricant et le client ne comptent pas le changement de
série à partir du même événement. Le contrat mesure le temps entre les deux
premières pièces bonnes et laisse de côté le rangement des pièces déjà
engagées. La cadence annoncée est exacte et l’atelier de Nadège ne peut en
tirer le nombre d’heures facturables promis à sa direction.

He propose d’envoyer un automaticien pendant quatre semaines. Nadège
obtient plutôt deux semaines et le droit d’enregistrer les incidents de
remise en route. Elle n’a pas encore de projet précis pour ces relevés.
Elle a appris qu’une panne décrite par le fournisseur devient une demande
de devis, alors qu’une panne datée par les deux équipes peut devenir une
clause de garantie.

La compensation chinoise tient. Les séries longues se multiplient et les
matériels gagnent en qualité. Beaucoup de clients préfèrent une machine
réparable à un système polyvalent dont la garantie dépend du bon état d’un
abonnement. Le coût se concentre chez ceux qui changent souvent de produit.
Pour maintenir le prix à la livraison, les vendeurs chinois prolongent
leurs missions sur site et envoient des équipes qui restent parfois
plusieurs mois loin de chez elles.

# V. 2030–2031 — Le calcul que l’on sait produire

## Le rendement et la livraison

Pékin dirige davantage d’argent vers les fabricants nationaux
d’accélérateurs, la mémoire et l’assemblage avancé. Un responsable de
programme peut promettre un nombre de modules. Il ne peut promettre le
nombre de modules qui resteront utilisables ensemble après huit semaines.
Les ateliers améliorent la qualité du conditionnement et identifient les
défauts les plus fréquents. Au moment de transférer le procédé sur une
autre ligne, la distribution des défauts change. Les techniciens réclament
du temps de métrologie au lieu d’un nouvel objectif de livraison.

Un acheteur public soumet à Lin deux devis dont le second promet deux fois
plus de calcul pour la même dépense. Elle demande le journal des
interruptions sur les expériences longues. Le premier vendeur le fournit.
Le second porte déjà la garantie d’une autorité provinciale et refuse de
communiquer les chiffres sans modification du marché. L’acheteur découpe la
commande. Le matériel le moins documenté héberge des modèles qui traitent
des requêtes indépendantes et reprennent facilement ailleurs. Le meilleur
est réservé aux entraînements. Le rapport financier affiche le même montant
et la disponibilité effective augmente enfin.

## Un bénéfice qui se réinvestit

Les fournisseurs américains vendent de leur côté des outils qui aident à
comparer les hypothèses de conception, à analyser les écarts de rendement
et à préparer les dossiers d’essai. Ils profitent de la densité des
échanges entre les concepteurs, les exploitants de centres de calcul et les
laboratoires. Le technicien qui signale une anomalie un lundi peut
retrouver le vendredi son cas dans un lot d’évaluation. La fois suivante,
la même anomalie provoque une alerte assez tôt pour préserver un essai. Ce
mécanisme accroît le nombre d’expériences que chaque équipe peut financer.

Cette boucle ne raccourcit pas la construction d’un bâtiment au rythme
auquel elle raccourcit un projet logiciel. Les commandes de composants
continuent d’engager des producteurs étrangers et les mises en fabrication
se comptent en mois. Aux États-Unis, un fournisseur peut prendre une
meilleure marge sur les outils de conception sans que le constructeur de
machines textiles du comté voisin rouvre son école d’apprentissage. À
Washington, le raisonnement finit par entrer dans les documents
commerciaux. L’intérêt des groupes américains consiste à vendre le travail
d’ingénierie à des usines qu’ils n’ont ni l’intention ni les moyens de
racheter.

# VI. 2031–2032 — Les expériences qui ont le droit d’échouer

## Un laboratoire à deux vitesses

À Grenoble, au CEA, Rémi Chabert suit une série d’essais sur la tenue de
matériaux aux cycles thermiques. Une équipe lui propose d’acheter du temps
d’assistance à la recherche auprès d’OpenAI. Le service lit les dossiers
autorisés, rapproche les résultats et prépare des ordres d’essai que le
laboratoire valide. Son premier apport se mesure sur une petite dépense. Il
propose de refaire une série dont la comparaison originale est faussée par
la date de remplacement d’une sonde. Les chercheurs avaient envisagé cette
possibilité. Personne n’avait eu les deux registres ouverts au même moment.

Le deuxième apport coûte cher. Le service trouve des dizaines d’essais qui
départageraient des explications concurrentes. L’équipe n’a qu’une enceinte
disponible cette année-là. Rémi choisit de consacrer une partie du temps
gagné aux répétitions que les appels à projets rémunèrent mal. Une
doctorante perd le créneau de juin dont dépend son calendrier. Elle demande
à consulter les dossiers ayant motivé l’arbitrage. Le laboratoire découvre
que le droit de conserver une réponse et celui de distribuer les données à
toute l’équipe sont tarifés séparément.

## Des données trop propres

À Pékin, Lin travaille avec des laboratoires qui possèdent déjà leurs
propres bancs et dont les campagnes d’expérience sont assez répétitives
pour être améliorées avec des outils spécialisés. La comparaison des séries
leur évite beaucoup de reprises. En revanche, quand un matériau se comporte
différemment chez un sous-traitant, l’équipe doit retourner aux carnets et
reconstituer les conditions d’essai. Le modèle local connaît toutes les
procédures du laboratoire. Il faut une personne qui a visité l’usine pour
comprendre que, sur les fiches du sous-traitant, le début d’un cycle
désigne le passage d’un seuil et que, dans les dossiers du laboratoire, il
désigne la mise en route de l’appareil.

Lors d’une réunion entre équipes chinoises, on propose de verser dans une
base commune les observations de plusieurs milliers d’instruments. Lin
obtient qu’une fraction du financement serve à documenter les mesures, même
lorsque les résultats sont décevants. Des directeurs refusent. Publier des
séries incomplètes les rendrait comparables à des établissements dont les
instruments tombent moins souvent en panne. Un transfert de données est
annoncé pour juillet. Une année supplémentaire s’écoule avant que les
premières séries permettent une vraie comparaison. L’investissement est
utile au moment même où il cesse de pouvoir être présenté comme une réponse
rapide au retard.

# VII. 2032–2033 — Le tarif du cerveau

## La licence et le marché

Un appel d’offres français pour des équipements d’usine reçoit trois
réponses. Le matériel chinois est le moins cher. L’offre la plus rapide à
qualifier emploie un service d’Anthropic. Le dernier candidat accepte de
transmettre les données de qualification et de garantir la reprise hors
ligne, mais facture six mois de travail en plus. La direction financière
voudrait pouvoir acheter chaque avantage à son fournisseur. Nadège se rend
compte que la garantie du fabricant et la responsabilité du bureau d’études
ne se recouvrent que sur une seule configuration.

Les vendeurs américains comprennent que la facturation à la requête masque
la valeur qu’ils créent et les expose à des comparaisons de prix
décevantes. Ils vendent des engagements de disponibilité et des dossiers de
validation pour des familles de procédés. Une entreprise française obtient
plus vite un produit prêt à certifier. À chaque renouvellement, elle doit
négocier le droit de faire reconnaître les anciens essais avec une nouvelle
version du service. Une hausse de prix modeste devient parfois moins
coûteuse que la requalification de trois modèles de machines livrés à des
clients différents.

## Deux manières de facturer la dépendance

À Paris, la commission chargée de préparer les clauses françaises d’achat
public auditionne des industriels. Les petits intégrateurs souhaitent un
tarif européen commun. Les grands clients souhaitent des engagements qu’eux
seuls peuvent négocier. La représentante d’un atelier venu chercher du
travail pose une question dont le procès-verbal conserve les mots. Si le
service réduit le délai de préparation d’une offre, combien de temps
restera-t-il au sous-traitant pour en lire les conditions avant d’en
accepter le prix ?

La loi française de garantie de continuité industrielle, votée en novembre
2033 dans cette branche, exige pour certains marchés publics un dossier de
reprise et un exercice périodique de fonctionnement dégradé. Le législateur
laisse l’industriel libre de choisir ses moyens pour y parvenir. Les gros
acheteurs réclament six jours d’autonomie, puis découvrent que leurs
propres bureaux d’études ne gardent plus les descriptions des réglages. Les
petites entreprises se regroupent pour financer des essais communs. Les
collectivités voient monter certains devis et doivent expliquer qu’elles
paient désormais pendant les années où aucun service n’est coupé.

# VIII. 2033–2034 — Acheter du temps en Chine

## Les retours

Le programme chinois de recrutement finance des contrats de retour et des
laboratoires associés. Il attire des chercheurs qui savent monter des
équipes, organiser les essais et négocier les crédits. L’un d’eux rejoint
le groupe de Lin après des années de travail sur les logiciels de calcul
aux États-Unis. On lui demande ce que font les meilleures équipes d’agents.
Il décrit une pratique simple. Les problèmes qui mettent les chercheurs en
difficulté sont remontés quotidiennement vers les équipes qui entretiennent
les modèles. Dans son nouveau laboratoire, il faut deux mois pour que les
chercheurs apprennent qu’un problème remonté a été reproduit. Il passe sa
première année à obtenir quatre postes permanents pour maintenir les bancs
d’essai.

Un dossier industriel subtilisé à un prestataire américain arrive dans un
laboratoire chinois à l’été 2034. Il permet de lever un doute sur le
comportement d’un banc de simulation et épargne deux mois d’essais. Le
groupe qui le reçoit est incapable de maintenir la chaîne dont ce banc
dépend, faute de versions compatibles et d’accès aux relevés suivants. Les
dirigeants réservent des crédits à l’exploitation de l’acquisition. Un
ingénieur qui avait obtenu un résultat comparable par des moyens ordinaires
attend deux trimestres avant de pouvoir soumettre son dossier. L’avantage
de renseignement est réel. Sa réputation dans les comptes rendus lui donne
une valeur supérieure au gain qu’on peut reproduire.

## Le partage du portefeuille

À l’automne, Pékin concentre la course généraliste sur quelques programmes
et lance des achats garantis pour l’IA industrielle spécialisée. Le
compromis assure aux laboratoires de frontière un minimum de calcul pendant
plusieurs années. Il offre aux fabricants une perspective de débouchés
assez longue pour réécrire leurs logiciels. Il protège aussi des contrats
médiocres dès lors qu’ils ont été déclarés nécessaires au programme
national.

Lin obtient la possibilité de faire évaluer deux systèmes spécialisés par
les usines qui ne les ont pas financés. Les responsables de ces usines
traitent les documents avec soin. Ils demandent surtout qui assurera la
maintenance et combien de techniciens savent la faire. Les moyens libérés
par le retrait de certains projets généralistes répondent partiellement à
cette question. Les métiers qui absorbaient des promotions entières de
jeunes chercheurs recrutent désormais moins. Des chercheurs acceptent des
postes de mise en service et partent travailler dans des villes que leurs
familles ne connaissent pas. Les usines y gagnent des compétences que les
laboratoires risquent de ne plus retrouver.

# IX. 2034–2035 — Acheter le même robot, obtenir une autre usine

## Le changement de campagne

Nadège conserve les journaux chinois et les relevés français établis après
l’installation des cellules. Elle obtient du constructeur le droit de faire
analyser les données de la ligne à condition que les paramètres de
fabrication de ses autres clients restent exclus. Elle paie un service
américain pour rapprocher les changements de lots, les saisies manquées et
les ordres de maintenance. Le service propose plusieurs corrections.
L’atelier en élimine une qui créerait un risque à l’ouverture d’un capot.
Il en retient deux, puis découvre qu’elles doivent être essayées ensemble
pour que les effets puissent être mesurés.

L’hypothèse la plus fructueuse concerne le temps de stabilisation au
démarrage. Les anciens réglages traitent toutes les reprises comme de
nouveaux lots. Nadège fait instrumenter deux postes et réserve un créneau
pendant lequel les pièces produites ne seront pas vendues. Les opérateurs
signent une fiche à chaque changement. Le cycle devient plus prévisible et
le rendement remonte. L’expérience réussit aussi parce qu’une commande
annulée libère un vendredi. L’essai qui doit accélérer les séries a besoin
d’un arrêt de production que la direction aurait refusé en période de
carnet plein.

## Ce que le constructeur apprend

He reçoit le dossier. Une partie du réglage est transférable et son
entreprise l’incorpore à ses nouvelles machines. Il continue à faire
intervenir un automaticien lorsqu’aucune expérience antérieure ne ressemble
au problème. La société française doit de nouveau acheter une phase
d’exploration pour un produit différent. Les petites améliorations se
diffusent largement. L’organisation qui peut relancer une investigation
sans reconstituer une équipe entière conserve une avance décisive sur la
prochaine série.

Le directeur français propose de fermer son atelier de réglage et de
constituer à la place une équipe de validation. Nadège accepte la nouvelle
organisation à condition de conserver le droit d’immobiliser une cellule et
deux postes de compagnons. Le directeur lui en accorde un à la première
année et lui demande de choisir lequel. Elle désigne celui qui sait
reprendre les équipements anciens. Deux autres salariés partent, dont un
qui formait les apprentis au dialogue avec les fournisseurs. On conserve
les fiches qu’il avait écrites. La fois suivante qu’un installateur
conteste leur interprétation, il faut quatre appels pour comprendre à qui
le document donnait raison.

# X. 2035–2036 — Les délais de l’alliance

## Ce que les licences autorisent

Les autorités américaines accordent à des clients alliés des accès que les
groupes chinois ne peuvent généralement obtenir pour les usages sensibles.
Les clients européens veulent pouvoir utiliser les services pour leurs
propres industries et revendre les équipements qu’ils conçoivent. Le
gouvernement américain veut contrôler les destinations et conserver le
moyen d’une suspension. L’Union européenne cherche des engagements communs
de portabilité. Les discussions avancent sur les formats de dossier et
restent bloquées sur le droit de rejouer des essais avec une version
retirée.

Les industriels français qui possèdent des implantations des deux côtés
doivent décider quels travaux sont faits dans chaque filiale. On déplace
les préparations de série qui demandent une recherche longue vers les
équipes autorisées à employer les agents. Les usines chinoises conservent
des dossiers de fabrication détaillés et les données de procédé nécessaires
à leurs propres productions. Les bureaux français reçoivent davantage de
demandes inhabituelles. Les équipes sur place acquièrent l’avantage
inverse. Quand une production doit être doublée sans modification du
produit, elles savent mieux où trouver des outillages et avec quels délais
de sous-traitance.

## La disponibilité militaire

L’administration française de la défense paie des travaux sur la
maintenance en environnement isolé. Elle accepte des services étrangers
pour préparer des outillages sur des données autorisées. Les dossiers
nécessaires au maintien de systèmes en service doivent rester exploitables
sans eux. Le coût de cette règle apparaît dans un exercice de
disponibilité. L’équipe de réparation dispose des instructions, mais une
partie du personnel n’a connu que leur présentation interactive. Le chef
d’équipe suspend une opération et réclame le retour de deux mécaniciens
déjà employés ailleurs. La leçon se transforme en heures de pratique,
prises sur des calendriers que les unités trouvaient déjà chargés.

En Chine, les mêmes dirigeants qui s’inquiètent du retard des agents
peuvent s’appuyer sur un parc industriel capable de fournir beaucoup de
matériel et de maintenir des chaînes de production longues. Les
observateurs français doivent réviser une note qui traitait la qualité des
services d’ingénierie comme un indice direct de disponibilité militaire.
Les évaluations suivantes distinguent les pièces que chaque pays peut
refaire en quantité, les évolutions qu’il peut qualifier rapidement et les
opérations que ses unités savent poursuivre en cas de rupture des
communications.

# XI. 2036–2037 — Le deuxième marché français

## Le métier qui demeure

L’Union européenne finance des outils communs pour conserver les dossiers
de qualification et tester leur reprise. Les services les plus puissants
restent largement américains. La compétence sur laquelle les intégrateurs
français peuvent facturer repose sur la préparation des données, les essais
physiques, la preuve de conformité et les engagements de service. Les
marchés sont éclatés. Une entreprise très sollicitée dans les matériaux
peut n’avoir aucun débouché en mécanique. Nadège reçoit davantage de
candidatures de diplômés qui ont appris à usiner un jeu d’éprouvettes et en
ont rédigé le procès-verbal. Elle manque encore de chefs d’équipe capables
de discuter un prix avec un fournisseur en présence d’un client.

Le directeur annonce que les contrats de validation représentent désormais
près du quart des recettes. Leur marge intéresse des investisseurs. Une
part croissante de l’activité consiste à répondre pendant des mois des
machines livrées. Les ateliers qui font bien ce travail portent plus
longtemps le risque des pièces qu’ils ont installées. Si un contrat fixe un
plafond de responsabilité trop bas pour couvrir un rappel, le client
préfère souvent acheter directement l’offre étrangère, dont la limite est
connue de son assureur.

## La place du dernier arrivé

En 2037, un nouvel apprenti demande à Nadège pourquoi les pièces de
référence sont conservées avec leurs sacs. Elle lui donne les deux et lui
demande d’identifier la seconde. Il examine l’état de surface et le
marquage. Il pourrait continuer longtemps. Elle lui montre où lire la date
de prélèvement et lui demande de retrouver le dossier de réception. Il
revient avec deux fichiers qui portent le même titre. L’un est signé et
l’autre contient une correction postérieure. La différence est une
tolérance applicable au premier lot seulement.

Il demande alors qui peut lui dire quelle valeur employer. Nadège l’envoie
voir la personne qui reçoit les pièces. Elle lui confie aussi la tâche de
corriger le classement pour que son successeur n’ait pas à poser la
question. La journée s’achève sans qu’il ait utilisé un agent. Le
lendemain, son dossier propre peut servir à une nouvelle campagne d’essais.
Un audit des gains de productivité le compte au titre du service qui
conduit cette campagne.

# XII. 2037 — Ceux qui peuvent attendre

## Le débat chinois

Lin dispose maintenant d’outils capables d’accomplir le type d’enquête qui
déclenche la divergence. Elle les fait essayer sur des dossiers de
vieillissement de machines. Les groupes américains tiennent pendant ce
temps des ensembles de travaux plus larges, d’un coût qui les réserve
encore aux projets dont les données et la valeur le justifient. La distance
pratique reste de l’ordre de deux ans sur les tâches de frontière qui
admettent une comparaison. Des segments industriels l’ignorent presque
entièrement, tandis que d’autres subissent chaque année le coût de
solutions déjà qualifiées chez un concurrent.

Un directeur d’usine demande au comité chinois de retirer l’objectif de
rang mondial des marchés de robots. Il veut une disponibilité annuelle et
des délais d’intervention. Un responsable du calcul s’y oppose. Les
recettes de ces marchés financent une partie de l’effort dont il espère
toujours une réduction de l’écart. Lin comprend leurs deux fiches de paie
et les conséquences opposées d’une réforme pour leurs équipes. Le compromis
garantit une fraction du budget aux usages spécialisés et autorise les
programmes de frontière à la solliciter lors des renouvellements. Les deux
parties peuvent l’annoncer comme une victoire. Elles doivent désormais
refaire la même négociation chaque année.

## La valeur de la reprise

Nadège assiste à la démonstration de réception d’un atelier modifié. Le
constructeur chinois a livré à l’heure. L’équipe française utilise un agent
américain pour passer en revue les changements de procédure. Au milieu de
la séance, le client demande que l’on exécute le plan de reprise prévu par
son contrat. On suspend le service et on recommence sur les documents
conservés. L’opération prend une heure de plus que la première. Le client
demande si cette heure sera facturée chaque fois. Nadège répond qu’elle le
sera s’il souhaite que quelqu’un sache toujours la faire.

Lin reçoit quelques semaines plus tard un rapport anonymisé sur cet
exercice. Les opérations qu’elle reconnaît sont banales. Elle regarde
surtout la liste des signatures. Le constructeur, le client et l’équipe de
validation ont chacun accepté d’en prendre une partie en charge. Au bas du
rapport figure une réserve sur la disponibilité des personnes habilitées
pendant les congés. Elle réutilise cette réserve, avec l’accord des
auteurs, pour faire modifier une consultation en Chine. Le prochain appel
d’offres devra demander qui décroche le téléphone le dimanche.

# État final — 31 décembre 2037

## Les usines et les services

La Chine conserve le premier appareil manufacturier mondial. Ses chaînes de
batteries, d’électronique, de machines et de robots dominent encore de
nombreux achats par le prix, le volume et la capacité à faire travailler
ensemble des sous-traitants proches. Les usines les mieux tenues
automatisent une grande part de leurs opérations avec des outils
spécialisés. Le pays reste moins rapide à développer et à qualifier en
parallèle de nouveaux procédés. Dans les semi-conducteurs et le calcul
avancé, la disponibilité du matériel comme la cadence des expériences
continuent de faire l’objet d’arbitrages publics.

Les États-Unis exportent des services d’ingénierie et de recherche jusque
dans les pays dont les usines les concurrencent. Leurs revenus proviennent
autant des contrats de disponibilité et de validation que de la location de
calcul. Les agents améliorent certains des outils qui servent à les évaluer
et à les faire fonctionner. La production physique suit à des rythmes
différents. Les centres de calcul achètent des équipements et des
composants étrangers et négocient leur alimentation électrique sur des
calendriers que leurs logiciels ne commandent pas.

## Institutions, emplois et défense

En France, les grands acheteurs publics savent demander une reprise
documentée et les intégrateurs disposent d’un marché pour l’organiser.
L’accès aux services américains dépend toujours de contrats et de licences.
Les usines françaises continuent d’acheter des machines chinoises. Le
travail se déplace vers la mise en service, la surveillance des essais et
l’entretien des preuves que doivent conserver les industriels. Les départs
dans les ateliers d’outillage et les difficultés de recrutement pour les
postes de validation se produisent parfois sur le même site.

Les armées françaises entretiennent des équipes capables de poursuivre les
opérations courantes avec les dossiers disponibles sur place. Le coût pèse
sur les heures d’exercice et la répartition des spécialistes. Les autorités
chinoises disposent d’un outil manufacturier qui maintient une capacité
matérielle de premier plan. Les responsables américains conservent une
influence importante sur l’accès allié aux meilleurs outils de préparation
et d’analyse. Chaque état-major doit encore éprouver ce qui résiste à un
arrêt des services, à un délai de fourniture ou au départ d’une équipe
qualifiée.

La dernière réunion budgétaire française de l’année laisse deux dépenses en
concurrence. Les industriels veulent financer de nouveaux essais pour
conquérir des marchés. Les acheteurs publics veulent répéter les exercices
qui rendraient les équipements utilisables en cas de suspension des
services. Les mêmes équipes sont compétentes pour les deux travaux. À la
clôture, le calendrier du printemps contient davantage de jours promis que
de jours disponibles.

# Conclusion — Ce que la France a gagné, perdu et déformé

La France gagne la possibilité de remettre à l’étude des productions que
ses bureaux n’auraient plus eu le temps de préparer. Le gain dépend de
matériels abordables, de services qu’elle loue et de techniciens dont elle
a cru par moments pouvoir réduire le nombre. Elle perd une part de la
liberté qu’avait un bureau d’études de rouvrir un ancien dossier à sa
façon. Les contrats, les versions et les droits sur les données s’invitent
jusqu’au choix d’une date d’essai. La réception d’une ligne devient un acte
dans lequel un industriel négocie en même temps un délai, une
responsabilité et l’accès à sa propre expérience.

L’écart de deux ans se mesure au travail qu’il faut refaire sur les projets
suivants. He peut reproduire une excellente machine par milliers. Lin peut
obtenir l’équivalent d’un résultat de recherche qui paraissait hors de
portée deux ans auparavant. Nadège peut acheter les moyens de qualifier
ensemble plusieurs changements qu’elle aurait dû essayer l’un après
l’autre. Le volume, la capacité de refaire et le droit de reprendre
circulent entre ces personnes à des prix et à des vitesses différents.

Nadège finit par jeter le premier sac de prélèvement, dont la fermeture se
déchire. Elle en prend un neuf, recopie le numéro de lot et change d’avis
au moment de recopier la date. Elle confie le registre à l’apprenti. Il
vérifie les signatures, choisit la date de réception plutôt que celle du
prélèvement et note les deux dans le dossier. Le prochain acheteur aura
besoin de savoir quand la pièce a été faite et quand quelqu’un s’en est
porté garant.
