# La cyberattaque contre TV5Monde déclenche la première cyberguerre française

## Prologue — La France sans écran

Le 8 avril 2025, à la salle des maréchaux du ministère des Armées, on célèbre le dixième anniversaire de la « crise de la réalité ». Personne n'utilise plus ce terme à l'oral — on dit « les trente-six heures », comme on disait « le 13-Novembre » pour ne pas répéter la date. Mais le document qui sera lu par la présidente de l'ANSSI, une femme de quarante ans sortie de l'ENSIIE qui avait trente-et-un ans le week-end du 8-11 avril 2015, commence par ces mots : « Pendant trente-six heures, la France a été coupée de la vérité. »

Marie-Hélène Dubreuil prononce son discours devant des officiers, des cadres de la fonction publique, des journalistes et des survivants — le mot n'est pas hyperbolique, plusieurs personnes dans la salle ont travaillé dans des conditions qui auraient pu les tuer si l'attaque avait été cinétique, c'est-à-dire explosive, et non informationnelle.

« Ce qui nous arrive aujourd'hui, nous dit-elle, c'est le résultat de dix ans de travail à ne pas répéter cela. La doctrine de continuité de la réalité, les fréquences de secours, les clés cryptographiques de la République, les régiments qui protègent les serveurs : tout cela n'est pas de la paranoïa. C'est l'héritage de quarante-deux heures de doute. »

Elle marque une pause. Le public n'a pas oublié. Aucun des quarante-cinq mille membres de l'audience n'a vingt-cinq ans. La génération de 2015 a vieilli avec la conviction que le numérique n'était pas un service, mais un terrain de guerre — une conviction que les jeunes qui ont connu la France des clés cryptographiques et des antennes analogiques de secours n'ont plus à se forger.

Derrière elle, sur l'écran du fond, une reproduction du message qui avait remplacé les programmes de TV5Monde le 8 avril 2015 à 22 h 17 : « Je suIS IS. » Le logo, grossier, le français approximatif. On se battait alors sur la qualité de l'arabe, pas sur la gravité de l'attaque.

## Repères historiques établis avant la divergence

Le 8 avril 2015, à 22 h 17, les onze chaînes de TV5Monde passent soudainement au noir. L'agence France-Presse rapporte que le réseau a également perdu le contrôle de ses comptes sur les réseaux sociaux et de son site internet. Le réseau, fondé en 1984 et financé conjointement par les gouvernements français, canadien, suisse et la fédération Wallonie-Bruxelles, atteint 260 millions de foyers dans plus de 200 pays.

Les pirates publient un message bilingue français-arabe-anglais sur les pages Facebook du réseau, accompagné d'un logo rappelant l'État islamique. Un groupe se réclamant du « Cybercaliphate » revendique l'opération. L'enquête, ouverte par le parquet de Paris, sera classée comme acte de terrorisme lié à une organisation terroriste. Des experts en cybersécurité identifieront plus tard comme suspects des opérateurs russes, probablement liés au GRU, mais la piste djihadiste restera celle sur laquelle la France se concentrera dans un premier temps.

François Hollande est président de la République. Manuel Valls est Premier ministre. Bernard Cazeneuve est ministre de l'Intérieur. Jean-Yves Le Drian est ministre de la Défense. Le directeur de l'ANSSI est Philippe Klithchenko. La France est en état d'urgence — les attentats de janvier contre Charlie Hebdo ont fait douze morts. Les services de renseignement sont en état d'alerte maximale.

Les attentats du 13 novembre 2015 n'ont pas encore eu lieu. Cette ignorance est un détail que la suite du récit rendra cruelle.

Historiquement, l'attaque contre TV5Monde reste isolée. Les systèmes de la chaîne sont compromis, ses programmes sont interrompus, ses réseaux sociaux sont détournés. Mais les autres médias français — France Télévisions, Radio France, l'Agence France-Presse — ne sont pas touchés. Chaque organisation dispose de ses propres systèmes. Le risque de contamination croisée est connu des ingénieurs, mais il est considéré comme théorique.

---

# I. Le point de divergence — 8 avril 2015, le week-end du doute

## La situation historique établie

L'attaque prend quatre à six semaines de préparation. Les assaillants compromettent un poste de travail d'un administrateur réseau de TV5Monde par un hameçonnage ciblé, puis exploitent une faille non corrigée du routeur périmétrique pour se déplacer latéralement dans le réseau. Ils accèdent aux serveurs de broadcast, aux systèmes de gestion des programmes et aux comptes administratifs.

TV5Monde éteint ses chaînes à 22 h 17 le 8 avril. Elle retrouve ses systèmes essentiels le soir même. Ses publications sur les réseaux sociaux sont de nouveau sous contrôle à 2 h du matin le 9. Le site internet revient en ligne à 13 h 30. Les programmes reprennent à 18 h. Les systèmes complets sont restaurés après plusieurs semaines de travail.

Cinquante-cinq millions de lignes de données de TV5Monde sont volées : adresses e-mail, numéros de téléphone, mots de passe en clair. Aucune donnée militaire n'est compromise. Aucun dégât cinétique n'est constaté.

L'attaque est qualifiée d'« attaque par déni de service d'une ampleur inégalée dans l'histoire de la diffusion télévisuelle » par le directeur général de TV5Monde, Yves Bigot. Elle fait figure d'événement : une alerte, pas une guerre.

## La divergence

Le 8 avril 2015, à 22 h 17, TV5Monde tombe. Mais le malware utilisé n'a pas été conçu uniquement pour cette chaîne. Il a été déployé à travers un prestataire de services informatique commun à TV5Monde, France Télévisions, Radio France et une partie du ministère des Affaires étrangères. Ce prestataire — une PME de 180 salariés installée dans le Var, dirigée par Jean-Philippe Lemaire, né en 1960 à Nantes et diplômé de l'ENSIIE — intervenait chez une cinquantaine d'organisations publiques et parapubliques.

Le malware contient un module « dormant » qui attend une date d'activation. Cette date est le 8 avril 2015, à 22 h 17. À cette heure, le module s'active simultanément sur tous les systèmes du prestataire, y compris les serveurs de broadcast de France 2, France 3 et France 4, les systèmes de production de Radio France, et les flux de l'Agence France-Presse.

À 22 h 23, sur France 2 et France 3, un message d'urgence remplace les programmes. Il présente une apparence officielle : il utilise le protocole EBS (Emergency Broadcast System) détourné, la charte graphique des autorités, et un message en français annonçant une « évacuation préventive de l'agglomération parisienne » en raison d'« un menacement terroriste imminent ». La mention d'une « autorisation du ministère de l'Intérieur » et la signature du « préfet de police de Paris » renforcent la crédibilité.

Simultanément, sur les ondes de France Inter et France Info, des annonces identiques sont diffusées. L'AFP voit ses flux de dépêches remplacés par des bulletins fantômes : « PARIS — Évacuation de l'agglomération parisienne sur ordre du ministre de l'Intérieur. Les autorités recommandent aux habitants de quitter la ville. » Un autre bulletin, diffusé à 23 h 05, annonce la mort de François Hollande « dans un attentat-suicide au cœur de Paris » et la constitution d'un « comité de salut national ».

Un troisième bulletin, adressé aux services de distribution d'eau, indique que « des traces de contamination chimique ont été détectées dans les réseaux d'eau potable d'Île-de-France » et recommande de « s'abstenir de consommer l'eau du robinet sans filtration ».

Rien de tout cela n'est vrai. Le malware contrôle les systèmes de diffusion, mais aucun ordre d'évacuation n'a été signé. Le président est en vie. L'eau est potable.

Mais pendant les trente-six heures suivantes, des millions de personnes ne le savent pas avec certitude.

---

# II. Les trente-six heures — 8-11 avril 2015, le week-end du doute

## Les premières heures — 8 avril, 22 h 30 à 9 avril, 6 h

L'effet immédiat est la désorientation. Les téléviseurs de France 2 et France 3, présents dans la grande majorité des foyers français, diffusent un message d'urgence qui, par son format, est indiscernable d'un vrai. La procédure EBS est conçue pour interrompre les programmes en cas de menace avérée — tremblement de terre, attaque nucléaire, catastrophe industrielle — et son détournement donne au message une autorité que les citoyens ont appris à respecter.

Les premières réactions sont divergentes. Dans certains villages d'Île-de-France, les maires reçoivent des appels de citoyens demandant s'il faut partir. Dans d'autres, on reste. À Paris, la préfecture de police vérifie ses propres systèmes et constate qu'ils ne sont pas compromis : il n'y a pas d'ordre d'évacuation. Mais la préfecture ne peut pas encore contacter les télévisions, dont les systèmes de production sont contrôlés par les assaillants.

Les réseaux sociaux, non compromis sur le moment, deviennent le premier lieu de vérification croisée. Des hashtags apparaissent : #Pasdordredevacuation, #TV5Mondehacked, #Eaubouteille. Les journalistes qui sont chez eux et ont accès à Internet commencent à publier des messages informels : « Je viens de voir le message sur France 2, mais je n'ai reçu aucun ordre officiel. Les systèmes de la préfecture sont ok. »

Mais tous les Français n'ont pas accès à Internet, ou n'y ont pas pensé à 22 h 30 un jeudi. Pour les personnes regardant la télévision dans le noir, sans téléphone, sans radio, le message de France 2 est la seule information disponible. Pour les personnes qui ont entendu l'annonce sur France Inter, la confirmation semble venir d'une source différente : deux radios indépendantes qui disent la même chose. La redondance des sources leur donne du poids, alors qu'elle vient du même malware.

À 23 h 45, le ministère de l'Intérieur publie un communiqué sur son site internet. Il est rédigé, signé et diffusé par des fonctionnaires qui n'ont pas conscience que leur réseau est, lui aussi, partiellement compromis. Le communiqué dit : « Le ministre de l'Intérieur tient à informer la population que les informations circulant en ce moment sur les chaînes de télévision et les radios sont fausses. Aucun ordre d'évacuation n'a été pris. La situation est sous contrôle. »

Ce communiqué arrive sur un site dont les serveurs DNS ont été modifiés par le malware : le site est accessible, mais la page charge lentement, et certains visiteurs voient à la place une version falsifiée du communiqué qui reprend le ton officiel tout en ajoutant une mention : « L'annonce officielle est sous contrôle, ne pas céder à la panique mais préparer un sac de survie. »

Le doute est semé.

## La nuit du 8 au 9 avril — 0 h à 6 h

Dans les heures qui suivent, le système de crise de l'État se met en mouvement, mais ses canaux de communication sont partiellement indisponibles. Le CGOC (Centre gouvernemental d'observation, de crise et de prévision) au ministère des Armées est activé. Les réunions d'urgence commencent par visioconférence, mais plusieurs ministères dont le réseau est compromis ne peuvent pas rejoindre la réunion. Le ministère de l'Intérieur est en sous-effectif numérique : les agents qui travaillent à Paris peuvent venir physiquement, mais les cellules de crise départementales, qui dépendent de systèmes régionaux, sont en partie isolées.

François Hollande est réveillé à 0 h 10. Il se rend au CGOC. Il fait diffuser, depuis un téléphone sécurisé qui n'est pas relié aux réseaux compromis, un message vocal enregistré : « Mes chers concitoyens, je suis en vie. Les annonces que vous avez pu entendre sont fausses. Je vous demande de rester calmes et de rester chez vous. Les autorités compétentes travaillent à la résolution de la situation. »

Ce message, authentique, est diffusé par le CGOC via les seuls canaux non compromis : la radio sur ondes courtes, quelques antennes FM non digitalisées de Radio France, et le réseau filaire d'urgence de la préfecture de police de Paris, qui n'utilise pas Internet. Mais sa portée est limitée. Les ondes courtes ne sont écoutées que par les radioamateurs et quelques personnes âgées. Le réseau filaire ne concerne que Paris et sa proche banlieue.

Le reste du pays entend surtout les annonces fausses, diffusées depuis les systèmes de France Télévisions et de Radio France qui ne sont toujours pas maîtrisés. Les assaillants ont verrouillé l'accès aux serveurs et ne répondent à aucune demande de reprise de contrôle.

À 4 h du matin, le Premier ministre Manuel Valls, joint par téléphone sécurisé, donne un ordre : l'Armée de Terre est appelée à intervenir pour reprendre physiquement les centres de production de France Télévisions et de Radio France. C'est la première fois dans l'histoire de la Ve République qu'une force militaire est déployée pour reprendre un centre de production audiovisuelle.

## La matinée du 9 avril — 6 h à 12 h

À 6 h 30, les premières équipes militaires arrivent au siège de France Télévisions à Paris-La Défense. Le colonel François Renard, qui commande la compagnie de protection des systèmes d'information de la 10e brigade logistique, prend les lieux. Les systèmes de diffusion sont physiquement déconnectés. Les écrans qui diffusaient encore les annonces fantômes s'éteignent.

Sur France 2 et France 3, à 7 h, à la place des annonces d'urgence, une image fixe avec le logo de la chaîne et la mention : « Programme interrompu. La situation est sous contrôle. Revenez dans une heure. » C'est la première image de vérité que des millions de Français voient.

Mais les annonces fausses ont déjà eu le temps de produire des effets. Pendant les huit heures de leur diffusion, certains habitants d'Île-de-France ont commencé à quitter la ville. Les autoroutes A1, A4 et A6 — celles qui mènent respectivement vers la Belgique, l'Alsace et la Suisse — enregistrent des embouteillages exceptionnels dès 3 h du matin.

Dans les supermarchés d'Île-de-France, les rayons d'eau en bouteille sont vidés dès 6 h. Les stations-service tombent à court d'essence dans plusieurs communes. La panique reste contenue, mais elle est visible.

À 9 h 30, l'AFP, dont les flux de dépêches ont été compromis, est récupérée. Ses systèmes sont isolés et redémarrés. Les premières dépêches authentiques repartent vers les agences internationales. Mais pendant six heures, l'AFP a diffusé des bulletins fantômes qui ont été repris par certains médias étrangers : le Wall Street Journal, le Financial Times et le New York Times publient, sur la base de dépêches AFP falsifiées, des articles annonçant une « crise institutionnelle en France » et une « évacuation partielle de Paris ».

L'effet international est immédiat. Le CAC 40 baisse de 3,2 % en matinée. L'euro perd 1,5 % contre le dollar. Les autorités européennes se mobilisent.

## L'après-midi et le soir du 9 avril — 12 h à 22 h

Dans l'après-midi, les assaillants, confrontés à la déconnexion physique des systèmes de France Télévisions et de Radio France, passent à l'étape suivante. Ils tentent de reprendre le contrôle par des backdoors latérales installées dans les systèmes de supervision industrielle, les routeurs de secours et les connexions de gestion à distance.

Ces backdoors permettent au malware de contrôler certains systèmes de monitoring, mais pas les systèmes de broadcast. Ce sont ces systèmes de monitoring que les assaillants utilisent pour continuer à diffuser du contenu : ils envoient vers les serveurs de supervision des boucles de vidéos préenregistrées, qui sont alors relayées vers les chaînes comme s'il s'agissait de programmes normaux.

Ces boucles, cette fois, ne contiennent plus d'annonces d'urgence. Elles contiennent des messages politiques : des textes longuement argumentés dénonçant la politique française au Moyen-Orient, la participation de la France à l'opération Sentinelle, et la « guerre contre l'Islam » menée par François Hollande. Le ton est idéologique. L'effet est différent : il ne cherche plus à provoquer la panique, mais à semer le doute sur l'authenticité de toutes les communications gouvernementales.

Si les premières annonces étaient de fausses alertes, celle-ci sont de vraies opinions déguisées en informations. Leur effet est plus durable. Même si elles sont identifiées comme fausses, elles laissent une trace : « On a dit que le président était mort. On a dit qu'il y avait une évacuation. On a dit qu'il fallait fuir l'eau. Qui peut garantir que ce qu'on dit maintenant est vrai ? »

## La récupération — 10 avril

Le 10 avril au matin, la grande majorité des systèmes est revenue sous contrôle. Les assaillants ont été expulsés des serveurs de broadcast, mais ils ont laissé des traces dans des systèmes secondaires. L'ANSSI estime que le malware est présent, de manière partielle, dans 17 organisations publiques et parapubliques ayant recours au prestataire compromis.

À 9 h, François Hollande adresse un second message national, cette fois par vidéo, diffusé depuis un studio de télévision sécurisé qui n'a jamais été compromis : celui de l'Assemblée nationale, dont les systèmes informatiques sont gérés en interne et n'utilisent pas le prestataire. Le président s'exprime en direct, sans texte, ce qui, dans la culture politique française, est interprété comme un signe de transparence.

« J'ai vécu ces trente-six heures comme vous. Je n'ai pas pu communiquer avec vous aussi vite que j'aurais voulu. C'est parce que quelqu'un a piraté nos systèmes. C'est un acte de guerre. Et je vous assure que la République y répondra. »

Le message a un effet calmant. Il est largement relayé, non seulement par les médias français mais aussi par les médias internationaux qui, après la confusion de la veille, cherchent une source fiable.

À 14 h, la France entière est de nouveau informée de la vérité. Les annonces fausses ont circulé pendant environ 12 heures de diffusion directe, mais leur effet s'est prolongé pendant toute la journée du 9 avril par les rumeurs, les réseaux sociaux et la presse étrangère.

Le plus grave n'est pas dans les chiffres. C'est dans le doute.

---

# III. L'après-coup — Été-automne 2015, les premières mesures

## La commission d'enquête

Dans les semaines qui suivent, une commission d'enquête commune de l'Assemblée nationale et du Sénat est mise en place. Elle est présidée par un député UMP de la Somme, Jean-Jacques Bourdu, et comprend sept membres de bords opposés. Ses travaux durent quatre mois.

Le rapport, publié le 15 janvier 2016, fait trois constats majeurs. D'abord, que le malware utilisé était d'une sophistication exceptionnelle : il contenait des mécanismes d'auto-purification, de dissimulation de ses traces et de propagation latérale qui, à l'époque, n'avaient été observés que dans le cadre d'opérations d'espionnage d'États-nations. Le rapport estime qu'il « relève d'une puissance étatique ».

Ensuite, que le point de défaillance était le prestataire informatique commun. Les services de l'État n'avaient pas exigé de séparation stricte des systèmes d'information entre les organisations qui partagent un prestataire. Le prestataire lui-même, une PME de 180 salariés, n'avait pas les moyens de sécuriser 17 organisations clientes avec le même niveau de protection.

« Nous avons fait confiance à la bonne foi d'un intermédiaire qui n'était pas équipé pour la remplir. » conclut le rapport.

Enfin, le rapport note que l'efficacité de la réponse d'urgence avait été compromise par l'absence de canaux de communication non numériques. Le CGOC avait dû fonctionner avec les seuls moyens disponibles, qui étaient tous, de manière plus ou moins indirecte, potentiellement compromis. « Il n'existait aucun canal de communication entre les centres de décision de l'État qui fût garanti d'être non numériquement interceptable. »

Ces trois constats — la sophistication de l'ennemi, la vulnérabilité de la chaîne d'approvisionnement numérique, l'absence de canaux non numériques — deviennent les trois piliers de la réponse institutionnelle.

## Les premières mesures d'urgence

Dès le 20 avril 2015, le gouvernement instaure un état de cyber-urgence, une mesure exceptionnelle qui confère au Premier ministre des pouvoirs étendus en matière de cybersécurité. Cet état dure six mois. Il permet de :

- Exiger que tous les prestataires de services informatiques ayant au moins un client public déclarent leur architecture réseau à l'ANSSI.
- Ordonner des audits de sécurité pour les organisations dont les systèmes étaient susceptibles d'avoir été compromis.
- Mobiliser des crédits d'urgence pour la sécurisation des systèmes d'information essentiels.

Ces mesures sont contestées par les défenseurs de la vie privée et les observateurs de la société civile. Mais l'opinion publique est de l'autre côté : un sondage IFOP réalisé en juin 2015 montre que 72 % des Français estiment que la sécurité informationnelle doit primer sur les libertés numériques.

En juillet 2015, la France crée, au sein du ministère de la Défense, le Commandement de l'espace cyber (CDEcyber), qui absorbe les unités de cyberdéfense préexistantes et leur adjoint une nouvelle composante : la « Brigade de protection physique des systèmes essentiels », chargée de la défense physique des centres de données et des infrastructures de diffusion critiques.

---

# IV. La Loi — 2015-2016, un an pour construire

## La Loi de sécurité de la continuité informationnelle

Le 17 mars 2016, la Loi n° 2016-298 relative à la sécurité de la continuité informationnelle est promulguée. Elle est votée à une large majorité (534 pour, 87 contre, 28 abstentions) et constitue, avec la Loi de programmation militaire de 2019, le socle de la réponse française à la cyberguerre.

Elle crée :

1. **Une réserve hertzienne** : 32 fréquences AM, 16 fréquences FM et 8 fréquences d'ondes courtes sont réservées à l'usage exclusif de la continuité de la réalité. Ces fréquences ne peuvent être utilisées qu'en cas de crise informationnelle déclarée par décret du Conseil des ministres. Elles sont gérées par un nouvel établissement public, l'Établissement de diffusion de sécurité (EDS), créé par la même loi.

2. **Un système d'authentification cryptographique des communications officielles** : la loi mandate l'ANSSI pour concevoir et déployer un système de signature numérique des annonces et communications officielles. Ce système, baptisé « Fresque », utilise une infrastructure à clés publiques dont les clés privées sont stockées dans des modules matériels sécurisés (HSM) gardés par deux personnes simultanément, selon le principe du « deux clés ».

3. **La Brigade de protection physique des systèmes essentiels (BPSE)** : une unité militaire de 2 400 hommes et femmes, placée sous l'autorité du chef d'état-major de l'Armée de Terre, mais fonctionnellement subordonnée au SGDSN en cas de crise informationnelle. La BPSE est chargée de la protection physique des centres de diffusion et, en cas d'attaque, de leur reprise et de leur remise en service.

4. **L'obligation de redondance analogique** : tout organisme de diffusion publique doit maintenir un moyen de diffusion analogique opérationnel, même à bas débit.

5. **La Cellule de continuité informationnelle (CCI)** : une structure interministérielle placée sous l'autorité directe du SGDSN, chargée de la veille informationnelle, de la détection des anomalies et de la coordination de la réponse.

## Le débat parlementaire

Le débat à l'Assemblée nationale dure cinq jours. Les opposants à la loi — principalement le groupe socialiste de gauche et Les Écologistes — s'interrogent sur les risques de dérive autoritaire. « Nous créons un système de signature de la vérité d'État, dit la députée Mélanie Louvet. Qui vérifiera que les clés de Fresque ne sont pas utilisées à des fins politiques ? »

Le secrétaire d'État chargé du numérique, chargé de piloter le dossier, répond : « Le système de deux clés empêche qu'une seule personne ne signe un message officiel. Deux personnes, de bords politiques différents si le gouvernement le décide, doivent agir simultanément. C'est un garde-fou. »

« Mais qui décide de la composition du binôme ? » réplique Louvet.

La question reste sans réponse institutionnelle. Elle ne sera résolue, dans les faits, que par la culture de ses usagers : les premières signatures de Fresque, en 2016-2017, sont celles de crises informationnelles réelles (attentats, accidents industriels) et non de controverses politiques.

## Le coût

Le programme complet de la Loi de 2016 — EDS, Fresque, BPSE, redondance analogique — coûte 1,8 milliard d'euros sur cinq ans, soit 360 millions par an. C'est un montant important, mais modéré au regard du budget de la défense (31,5 milliards en 2016). Il est financé par un transfert de crédits du budget des systèmes d'information de l'État vers le budget de la défense, sans impôt nouveau.

Les critiques économiques du projet soulignent que l'argent dépensé pour maintenir des fréquences AM et des émetteurs ondes courtes pourrait être utilisé pour d'autres objectifs de cybersécurité. Le gouvernement choisit de faire les deux. La redondance analogique coûte 80 millions par an. Les 400 ingénieurs cybersécurité supplémentaires à l'ANSSI sont recrutés à partir de 2017.

---

# V. Les Gardiens — 2016-2018, bâtir la continuité

## L'Établissement de diffusion de sécurité

L'EDS est créé le 1er juin 2016. Il est implanté à Paris, avec cinq antennes régionales. Son directeur général est nommé par décret en Conseil des ministres, sur proposition du SGDSN. Le premier titulaire est un haut fonctionnaire de l'administration centrale, ancien préfet : Jacques Lefort, 58 ans, né à Rennes, ancien préfet de Maine-et-Loire.

L'EDS hérite du parc d'émetteurs analogiques de l'ancienne Radiodiffusion française et de quelques fréquences récupérées du plan de suppression des émetteurs analogiques de la TNT, achevé en 2013. C'est un paradoxe : la France, qui venait de fermer ses émetteurs TV analogiques, en rouvre pour la sécurité nationale.

L'EDS gère 32 fréquences AM, 16 FM et 8 ondes courtes. Chacune est équipée d'un émetteur de secours, d'un générateur électrique autonome et d'un accès routier indépendant. Les émetteurs sont supervisés en continu, mais ne diffusent rien en temps normal. En cas de crise, ils basculent automatiquement sur un flux de secours géré par l'ANSSI.

Le réseau n'est pas parfait. Les émetteurs AM ont une portée limitée et leur qualité a été dégradée par des années de sous-investissement. Les ondes courtes ne sont audibles qu'avec un récepteur dédié. Mais en cas de crise totale, c'est le seul réseau qui ne dépend pas d'Internet, de la fibre ou du numérique terrestre.

## Le système Fresque

En parallèle, l'ANSSI développe le système Fresque. Conçu par une équipe de 23 ingénieurs dirigée par Marie-Hélène Dubreuil, 31 ans en 2016, Fresque est une infrastructure de signature numérique destinée à authentifier les communications officielles en situation de crise.

Le système fonctionne par paires de clés. Chaque message officiel est signé électroniquement par deux personnes agissant simultanément. Les clés privées sont stockées dans des modules HSM physiques, chacun gardé par un titulaire différent. Les deux titulaires doivent insérer leur module et valider leur signature en même temps, dans un délai de cinq minutes.

Les messages signés Fresque sont diffusés via les canaux habituels (TNT, FM, Internet, réseaux sociaux) mais contiennent une signature numérique que n'importe quel récepteur équipé d'un lecteur Fresque — une application sur smartphone ou un petit boitier distribué gratuitement — peut vérifier. La signature indique : (a) qui a signé le message, (b) quand il a été signé, et (c) qu'il n'a pas été modifié depuis sa signature.

Le déploiement de Fresque est progressif. En 2016, il est déployé sur les messages du Premier ministre et du ministre de l'Intérieur. En 2017, il s'étend au président de la République, aux ministères et aux collectivités territoriales. En 2018, 4 millions de lecteurs Fresque ont été distribués.

## Les premiers exercices

En mars 2017, l'EDS et l'ANSSI conduisent un premier exercice à blanc : l'« opération Écho ». L'hypothèse est une attaque par ransomware visant simultanément les systèmes de diffusion de France Télévisions, de Radio France et de l'AFP. L'exercice se déroule pendant 72 heures et mobilise 800 personnes.

Résultat : le système fonctionne, mais avec des frictions. Les émetteurs de secours de l'EDS mettent 18 minutes à basculer au lieu des 5 minutes prévues. La signature Fresque est validée en 4 minutes au lieu de 2. Et la communication entre l'EDS, l'ANSSI et la BPSE n'est pas fluide : chaque organisation a son propre système de communication et aucun n'est compatible avec les autres.

« On a prouvé qu'on pouvait le faire, dit Marie-Hélène Dubreuil dans le rapport d'exercice. Mais on a aussi prouvé qu'en situation réelle, avec le stress, le manque de sommeil et la pression, on aurait pris une heure au lieu de 5 minutes. Il faut répéter. »

Les exercices se répètent. Tous les six mois, l'opération Écho est reconduite avec une hypothèse légèrement différente. En 2018, c'est une attaque combinée cyber-électronique. En 2019, c'est une attaque physique contre les émetteurs de l'EDS. En 2020, c'est une attaque hybride incluant des drones de reconnaissance.

Chaque exercice révèle de nouvelles failles. Chaque faille est corrigée. La machine devient plus fluide.

---

# VI. Les soldats de l'ombre — 2017-2018

## La Brigade de protection physique des systèmes essentiels

La BPSE est créée en 2016, mais ne devient opérationnelle qu'en janvier 2018. Elle est placée sous le commandement du colonel François Renard, 52 ans, ancien de l'École militaire, diplômé de l'École de guerre et spécialiste des systèmes d'information.

Renard est un officier atypique. Il n'est ni un combattant ni un technicien pur : il est un « technico-opérateur », un officier qui comprend à la fois les questions militaires et les questions techniques. Sa formation lui permet de parler aussi bien avec un général qu'avec un ingénieur de l'ANSSI.

La BPSE est structurée en cinq compagnies de 480 hommes et femmes. Chaque compagnie est affectée à une zone géographique et à un type d'infrastructure :

- 1re compagnie : centres de diffusion audiovisuelle (France Télévisions, Radio France, EDS)
- 2e compagnie : centres de données essentiels (opérateurs télécoms, fournisseurs d'accès)
- 3e compagnie : systèmes de communication d'urgence (réseaux filaires, ondes courtes, satellites)
- 4e compagnie : réserves logistiques et maintenance des équipements analogiques
- 5e compagnie : réserve d'instruction et de remplacement

La BPSE est la seule unité militaire au monde spécifiquement conçue pour la protection physique des infrastructures informationnelles. Ses membres ne portent pas d'armes lourdes : leur équipement est composé de laptops, de scanners de fréquences, de générateurs portatifs et d'outils de reprise de systèmes. Ils sont formés à la fois au combat informationnel et à la restauration d'infrastructures.

## La formation

La formation des soldats de la BPSE est atypique. Les recrues, issues du recrutement militaire classique, passent six mois d'« instruction technique » à l'ESIISI de Toulouse, puis six mois de « formation opérationnelle » à Fontainebleau, où elles apprennent à opérer dans un environnement informationnel dégradé.

Le programme comprend : la restauration de serveurs sous contrainte, la mise en place d'émetteurs radio de secours, la gestion d'une crise informationnelle simulée, la négociation avec des autorités civiles, et la prise de décision en l'absence d'information fiable.

« On ne forme pas des hackers, dit le commandant en chef de la formation à Fontainebleau. On forme des militaires qui comprennent le numérique, pas des ingénieurs qui comprennent la militaire. »

Les résultats sont mixtes. Certains soldats excellent dans l'un des deux domaines et médiocrement dans l'autre. La BPSE compense par l'interposition de binômes mixtes : chaque équipe est composée d'un technicien et d'un opérateur, chacun couvrant les faiblesses de l'autre.

---

# VII. La Doctrine de la continuité — 2017-2019

## Le document fondateur

Le 14 juillet 2017, le SGDSN publie le « Document-cadre de la doctrine de continuité de la réalité ». Ce document, rédigé par un groupe de travail de 17 personnes dirigé par Isabelle Fournier, 45 ans, sous-directrice à la SGDSN, est le texte fondateur de la nouvelle approche française de la cybersécurité.

Le document contient cinq principes :

1. **Le principe de présomption de compromission** : en situation de crise informationnelle, tout message numérique doit être considéré comme potentiellement falsifié jusqu'à preuve du contraire apportée par une signature Fresque ou un canal analogique confirmé.

2. **Le principe de redondance** : toute information essentielle doit être disponible sur au moins trois canaux distincts (au moins un numérique, au moins un analogique, et un de secours).

3. **Le principe de priorité de l'analogique** : en cas de doute, c'est l'information analogique (radio, ondes courtes, affichage physique) qui fait foi, car elle est la plus difficile à falsifier à grande échelle.

4. **Le principe de la vérité signée** : l'authenticité d'une information officielle est établie par sa signature cryptographique, qui garantit l'identité de l'auteur, l'intégrité du contenu et la date de publication.

5. **Le principe de continuité** : la capacité de l'État à informer ses citoyens ne doit jamais être interrompue, même si les canaux habituels sont compromis.

Ces principes sont simples, mais leur mise en œuvre est complexe. Ils impliquent que l'État accepte de ne pas être le seul détenteur de la vérité : si l'analogique fait foi, cela signifie que la parole diffusée par un émetteur radio AM — accessible à n'importe quel récepteur bon marché — a la même autorité que le message publié sur le site du gouvernement. Dans un monde numérique, c'est un paradoxe assumé.

## L'adaptation de la société civile

La doctrine s'applique d'abord à l'État, puis à la société civile. En 2018, l'EDS étend le système Fresque aux grandes entreprises et aux organismes d'intérêt général : EDF, SNCF, RATP, hôpitaux, et aux collectivités territoriales de plus de 100 000 habitants.

Les entreprises sont contraintes d'acquérir des lecteurs Fresque et de former leur personnel à la vérification des messages officiels. Les syndicats s'opposent à cette obligation, perçue comme une ingérence de l'État dans les relations du travail. En 2019, la Cour de cassation juge que l'obligation de déployer Fresque dans les entreprises relevant des « secteurs critiques » est légale, mais que l'extension à tous les employeurs est disproportionnée.

L'usage de Fresque se généralise dans le monde professionnel. En 2020, 8 millions de lecteurs Fresque sont en circulation. Les Français les reconnaissent à leur forme : un petit boitier blanc de la taille d'une clé USB, avec un écran OLED et un bouton de validation. L'application smartphone équivalente est préinstallée sur tous les smartphones vendus en France depuis 2017, dans le cadre d'une réglementation imposant aux constructeurs de fournir un module de vérification d'authenticité.

---

# VIII. Résistances et paradoxes — 2016-2019

## Les critiques

Tous les Français n'ont pas accepté le système. Les plus véhéments sont les défenseurs des libertés numériques, qui voient dans Fresque un outil de contrôle de l'information par l'État.

« On nous dit que Fresque protège la vérité, écrit le journaliste et essayiste Antoine Baconnier en 2017. Mais qui signe ? Qui est dans le binôme ? Qui choisit les signataires ? Si un président de la République minoritaire utilise Fresque pour imposer sa version des événements, la population ne pourra pas contester, car le système dira que le message est authentique. »

Ces critiques ne sont pas dénuées de fondement. Le système de « deux clés », conçu pour éviter qu'une seule personne ne signe un message officiel, est en réalité un compromis politique : les deux signataires sont nommés par le pouvoir exécutif. En temps normal, les binômes sont composés de fonctionnaires de bords différents, mais le président du gouvernement peut changer les binômes sans contrôle parlementaire.

« Le garde-fou, écrit Baconnier, c'est la culture. Tant que les signataires auront la culture de ne pas signer de messages politiques, le système fonctionnera. Mais la culture, ça ne s'écrit pas dans la loi. »

D'autres critiques sont plus techniques. L'expert en cybersécurité Alexandre Lefèvre, du CNRS, publie en 2018 un rapport qui pointe les faiblesses de l'implémentation de Fresque. Les modules HSM, bien que physiques, ont été achetés à un fournisseur unique (un constructeur israélien). Il n'y a pas de redondance en amont de la production. « Si ce fournisseur cesse de produire les HSM, écrit-il, nous sommes tributaires d'un délai de six mois pour trouver un substitut. »

## Le paradoxe de la redondance analogique

La redondance analogique, prévue par la Loi de 2016, est le dispositif le plus controversé. Elle coûte 80 millions par an pour un réseau qui, statistiquement, n'aura probablement jamais à être utilisé.

« Nous entretenons un réseau radio qui n'écoute plus personne, dit en 2018 le député LR Philippe Vardon, rapporteur du budget des transmissions à l'Assemblée. En 2013, nous avons dépensé 300 millions pour fermer les émetteurs analogiques de la TNT. En 2016, nous avons dépensé 80 millions par an pour les rouvrir. Nous sommes dans une logique de contradiction. »

La réponse des partisans du système est que la contradiction est le prix de la résilience. « Le numérique est efficace, dit Marie-Hélène Dubreuil en 2019. Mais il est fragile. L'analogique est inefficace, mais il est robuste. Avoir les deux, c'est accepter que l'efficacité et la robustesse ne vont pas ensemble. »

En pratique, la redondance analogique est peu utilisée. Elle intervient à trois reprises entre 2016 et 2024 : lors de l'attentat de la cathédrale de Nice en mai 2017 (basculement de 45 minutes sur les fréquences EDS), lors de la tempête de janvier 2020 (basculement de 3 heures pendant les coupures de fibre), et lors de la grève des télécoms de novembre 2022 (basculement de 6 heures). Dans chaque cas, l'EDS remplit sa fonction, mais son impact sur la population est limité : la crise est courte, et les canaux numériques reviennent en quelques heures.

## Le paradoxe militaire

La BPSE, née pour protéger les centres de diffusion, pose une question démocratique : pourquoi une unité militaire est-elle chargée de protéger les canaux d'information de la République ?

Le débat est ouvert en 2017. Le Conseil d'État est consulté. Il estime que la BPSE n'est pas une force militaire au sens classique — elle n'est pas armée, elle ne fait pas de renseignement, et elle n'intervient qu'« à la demande du SGDSN, avec l'accord du ministre de l'Intérieur, pour la protection de moyens de diffusion publique ». Sa mission est civile, même si son commandement est militaire.

« L'armée ne contrôle pas l'information, dit le ministre de la Défense, Jean-Yves Le Drian. Elle protège les moyens qui permettent à l'information de circuler. Il y a une différence. »

Cette distinction, claire sur le papier, est moins nette dans les faits. En 2019, lors du mouvement des Gilets jaunes, la BPSE est déployée à l'extérieur de la gare de Paris-Montparnasse pour protéger les locaux de l'AFP menacés par les manifestants. Certains journalistes estiment que la présence militaire à côté d'une agence de presse pose la question de son indépendance. L'AFP dément : la BPSE n'a pas accès aux locaux, elle protège le bâtiment et ses accès, sans interférer avec le travail journalistique.

---

# IX. L'épreuve du réel — 2019-2021

## Les Gilets jaunes — novembre 2018-mars 2019

Le mouvement des Gilets jaunes est, avant d'être un mouvement social, une épreuve pour le système de continuité de la réalité. Les manifestants contestent non seulement les politiques économiques, mais aussi la légitimité des sources d'information. Les rumeurs circulent : fausses déclarations du président, faux comptes-rendus de violences policières, faux documents.

Le système Fresque est mobilisé. Le président et le Premier ministre signent des messages hebdomadaires qui sont vérifiés par les lecteurs Fresque. L'EDS diffuse, toutes les heures, des bulletins de situation sur les fréquences de secours. La BPSE renforce les gardes des centres de diffusion.

Le résultat est mitigé. Les lecteurs Fresque sont peu utilisés par les manifestants — qui les perçoivent comme des outils du pouvoir. Mais ils sont largement adoptés par le reste de la population, qui les consulte pour vérifier les informations circulant sur les réseaux sociaux. En cela, le système remplit sa fonction : il n'empêche pas la contestation, mais il permet de distinguer les informations vérifiées des rumeurs.

Cela ne suffit pas à calmer le mouvement. Les Gilets jaunes ne sont pas un problème d'information, mais un problème politique. Le système de continuité de la réalité est un outil technique : il ne règle pas les contradictions sociales.

## La pandémie — mars 2020-octobre 2021

La pandémie de COVID-19 est, pour le système de continuité de la réalité, l'épreuve la plus sérieuse de son histoire. Pendant les huit premiers mois de la crise, la France diffuse chaque jour des messages gouvernementaux sur la situation sanitaire, les mesures en vigueur et les recommandations. Ces messages sont tous signés Fresque.

L'efficacité du système est démontrée. Les rumeurs sur la COVID (eau de Javel bue, 5G, fausses statistiques) sont identifiées et démenties, mais le système Fresque lui-même n'empêche pas les gens de croire les rumeurs. « Vous pouvez signer la vérité avec trois clés, écrit un éditorialiste du Monde en avril 2020, ça n'empêchera pas quelqu'un sur Facebook de croire que le vaccin contient des puces. »

Cependant, le système permet au gouvernement de maintenir une présence continue et vérifiable dans l'espace informationnel. Contrairement à 2015, où les annonces officielles se perdaient dans le bruit des annonces fausses, en 2020 chaque message gouvernemental porte une signature que chacun peut vérifier.

L'EDS diffuse, chaque jour à 18 h, un bulletin de situation sanitaire sur ses fréquences. Les annonces sont courtes, chiffrées, et signées. Elles sont lues à la radio par des présentateurs dont la voix rassurante est familière. Ce bulletin, baptisé « Le point de 18 h », est écouté quotidiennement par 3 millions de personnes. Il est, statistiquement, le moyen de communication gouvernemental le plus fiable de la crise.

## Les attaques de 2020-2021

Pendant la pandémie, la France subit plusieurs attaques cyber majeures. En avril 2020, une attaque par ransomware vise les systèmes de la région Île-de-France, provoquant la paralysie des transports pendant 48 heures. En juillet 2020, des hackers russes tentent de compromettre les systèmes de l'Assurance maladie. En septembre 2020, une attaque par déni de service massif vise les serveurs de l'Éducation nationale.

Dans les trois cas, le système de continuité de la réalité est mobilisé. L'EDS assure la diffusion d'informations de substitution. La BPSE protège les centres de données attaqués. Fresque authentifie les messages gouvernementaux. Aucun des trois cas n'aboutit à une crise informationnelle de type 2015 : les attaques sont contenues, les services sont restaurés, et la population est informée de manière continue et vérifiable.

C'est la preuve que le système, trois ans après sa création, est opérationnel. Il n'est pas parfait, mais il fonctionne.

---

# X. Les effets imprévus — 2019-2024

## La fracture analogique-numérique

L'effet le plus durable du système de continuité de la réalité n'est pas technique, mais sociologique. Il crée une fracture, fine mais réelle, entre ceux qui utilisent les canaux analogiques et ceux qui n'utilisent que le numérique.

Les émetteurs AM de l'EDS sont écoutés par une population âgée, rurale et moins connectée. Les lecteurs Fresque sont utilisés par les classes moyennes urbaines, qui les perçoivent comme un outil de vérification. Les jeunes de moins de 25 ans, massivement présents sur les réseaux sociaux, utilisent Fresque dans une proportion moitié moindre.

Cette fracture n'est pas un désavantage — c'est un avantage. Le système analogique, écouté par les personnes les moins connectées, garantit que l'information officielle atteint aussi les couches de population qui n'ont pas accès à Internet. C'est précisément ce qui a manqué en 2015 : les annonces vraies n'avaient pas atteint les mêmes public que les annonces fausses, car les canaux de vérification étaient numériques.

En 2024, l'EDS estime que 25 % de la population française écoute régulièrement ses fréquences de secours. C'est moins que la part de la population qui écoutait la radio en 2000 (45 %), mais c'est suffisant pour remplir la fonction de continuité.

## Le modèle français

Le système français de continuité de la réalité attire l'attention internationale. L'Allemagne le teste en 2019, sans l'adopter. Le Royaume-Uni le copie partiellement en 2020, créant un système d'urgence similaire mais sans l'infrastructure analogique. Les États-Unis, divisés sur la question d'un système fédéral d'authentification, ne font rien.

L'Union européenne adopte, en 2021, une directive « sur la continuité informationnelle en situation de crise », qui inspire les États membres à mettre en place des systèmes similaires. Treize pays de l'UE ont un système d'authentification cryptographique des communications officielles en 2024. La France est le seul pays à avoir conservé un réseau analogique complet.

Ce « modèle français » est critiqué par ses adversaires, qui y voient une forme de « technocratie sécuritaire ». Mais il est aussi imité : la Corée du Sud, le Japon et le Canada déploient chacun une version adaptée du système français à la suite de leurs propres crises informationnelles.

## L'arme à double tranchant

Le système Fresque, conçu pour protéger la vérité, est aussi utilisé dans des contextes controversés. En 2021, le gouvernement signe un message Fresque annonçant la réforme des retraites. Le message est techniquement authentique — il a été signé par deux personnes autorisées. Mais il est contesté politiquement : les manifestants estiment que le gouvernement abuse du système en l'utilisant pour des mesures politiquement controversées.

« En signant la réforme avec Fresque, on donne à un texte politique l'apparence d'un texte technique, écrit un sociologue de Sciences Po en 2022. On confond l'authenticité de la source avec la légitimité de la décision. »

La crise est gérée sans rupture. Le système Fresque continue de fonctionner, car les signataires restent deux personnes de bords différents. Mais la polémique révèle la limite du système : la signature cryptographique garantit l'identité du signataire, pas la justesse du contenu.

---

# XI. Le monde d'après — 2019-2024

## La nouvelle architecture informationnelle

En 2024, la France dispose d'une architecture informationnelle unique au monde. Elle repose sur trois piliers :

Premier pilier : l'EDS, avec ses 56 fréquences réservées, ses cinq antennes régionales et 320 employés. L'EDS gère un budget de 85 millions d'euros par an et est le plus grand opérateur radio analogique d'Europe.

Deuxième pilier : le système Fresque, avec ses 8 millions de lecteurs physiques et 12 millions d'installations logicielles. Fresque est utilisé par 47 ministères, 18 régions, 85 départements et 312 communes de plus de 50 000 habitants. Les 8 300 signataires Fresque — les personnes autorisées à signer des messages officiels — sont répartis dans l'ensemble de l'administration.

Troisième pilier : la BPSE, avec ses 2 400 militaires et ses cinq compagnies. La BPSE est déployée en permanence autour de 120 infrastructures critiques et mobilisée en cas de crise. Elle réalise 40 exercices par an.

L'ensemble du programme coûte 210 millions d'euros par an — 80 pour l'EDS, 45 pour Fresque, 85 pour la BPSE. C'est un budget constant depuis 2019, indexé sur l'inflation. Il représente 0,07 % du PIB.

## La culture de la vérification

L'effet culturel le plus durable de la crise de 2015 est la généralisation de la « culture de la vérification ». Les enfants qui ont grandi après 2015 apprennent, à l'école, à vérifier les informations. Les lecteurs Fresque sont distribués dans toutes les écoles primaires et secondaires. Les manuels d'éducation civique incluent un chapitre sur la vérification de l'authenticité des sources.

À l'âge de 11 ans, chaque enfant français reçoit son premier lecteur Fresque. Il est utilisé pendant les voyages scolaires et les activités périscolaires pour vérifier les annonces officielles. L'objectif n'est pas de créer des citoyens dociles, mais des citoyens capables de distinguer l'information authentique de la falsification.

« On ne demande pas aux enfants de croire le système, dit une institutrice de Lyon en 2024. On leur apprend à vérifier. La vérification, c'est la première forme de démocratie. »

---

# État final — 8 avril 2025

## Institutions et société

La France du 8 avril 2025 est une République de 68 millions d'habitants, membre fondateur de l'Union européenne, membre de l'OTAN, et dotée d'une doctrine de continuité de la réalité qui en fait, statistiquement, le pays le mieux préparé au monde aux crises informationnelles.

Le président de la République, issu de la gauche après la victoire de 2022, gouverne avec une Assemblée divisée. Les lois de 2015-2016 n'ont pas été remises en cause, malgré les débats. Le système Fresque est utilisé chaque jour par 4 millions de Français. L'EDS diffuse, chaque jour à 18 h, un bulletin de situation qui est écouté par 3 millions de personnes. La BPSE, 2 400 militaires, protège 120 infrastructures.

La société française est divisée sur plusieurs questions : les retraites, l'immigration, l'Europe, l'écologie. Mais elle est unie sur une question : personne, à gauche comme à droite, ne remet en cause la nécessité de la continuité de la réalité. La crise de 2015 a laissé une marque durable.

## L'économie et les technologies

L'industrie de la cybersécurité française, née du programme de 2015, emploie 45 000 personnes en 2025. Les entreprises françaises spécialisées dans la cryptographie, la sécurité des systèmes d'information et la protection des infrastructures essentielles réalisent un chiffre d'affaires cumulé de 12 milliards d'euros par an. La France est, avec les États-Unis et la Chine, l'un des trois leaders mondiaux dans ce domaine.

EDS et ANSSI emploient ensemble 1 200 personnes. La BPSE en emploie 2 400. Le programme complet, avec les dépenses de R&D, les équipements et les exercices, coûte 210 millions par an.

## Les tensions ouvertes

Les tensions ouvertes en 2025 sont celles de toute société démocratique : la question du contrôle de l'information, la peur de la dérive autoritaire, l'équilibre entre sécurité et libertés. Mais la France de 2025 les débat avec un avantage que n'avaient pas la France de 2015 : la conviction, issue de l'expérience, que la vérité est fragile et qu'il faut la protéger.

Le système de continuité de la réalité n'est pas parfait. Il est coûteux, complexe, et porteur de risques. Mais il a fonctionné : depuis sa création, il a été mobilisé 17 fois, et aucune crise informationnelle n'a réussi à compromettre la capacité de l'État à informer ses citoyens.

C'est peu, comparé à ce que d'autres pays ont dépensé pour leurs armées. C'est beaucoup, comparé à ce qu'il aurait coûté de laisser la France de 2015 se répéter.

## La place de la France dans le monde

En 2025, la France est un acteur majeur de la cybersécurité internationale. Elle a participé, avec l'Allemagne et le Royaume-Uni, à la création d'un traité international sur la continuité informationnelle, adopté en 2023 et entré en vigueur en 2024. Le traité établit des standards communs pour l'authentification des communications officielles, la protection des infrastructures informationnelles et la coopération en cas de cyberattaque transfrontalière.

La France ne possède pas d'arme cyber. Mais elle possède une doctrine. Et cette doctrine, née d'une attaque, est devenue une contribution à la sécurité de tous.

---

# Conclusion — Ce que la France a gagné, perdu et déformé

La France de cette branche a gagné une capacité. La capacité de continuer à informer ses citoyens, même quand quelqu'un essaie de l'en empêcher. Cette capacité n'est pas gratuite : elle coûte 210 millions par an, mobilise 6 100 personnes, et occupe un espace dans le débat public qui pourrait être utilisé à d'autres fins. Mais elle est réelle, opérationnelle, et éprouvée.

Elle a gagné aussi, et surtout, une culture. La culture de la vérification, qui a remplacé la culture de la confiance automatique. Les Français de 2025 ne croient pas ce qu'ils voient sur Internet sans vérifier. Ils ne font pas confiance à une annonce avant de l'avoir lue sur plusieurs canaux. Cette culture, née de la peur de 2015, est la chose la plus durable de tout le programme.

Elle a perdu, en contrepartie, une certaine innocence numérique. Les Français de 2025 vivent dans un monde où l'information n'est pas un acquis, mais une vigilance. Ils portent des lecteurs Fresque comme d'autres portent un parapluie : ils espèrent ne jamais en avoir besoin, mais ils savent que le jour où ils en auront besoin, ne pas en avoir un serait une erreur.

Elle a déformé, enfin, le rapport à l'État. Le système de continuité de la réalité place l'État au centre de la vérité : c'est lui qui signe, c'est lui qui diffuse, c'est lui qui est garanti. Les citoyens ne sont plus des destinataires passifs, mais des vérificateurs actifs. Mais la vérification, en soi, est une forme de défiance. Les Français de 2025 font confiance à leur gouvernement, mais ils vérifient. Et cette vérification constante, même quand elle n'est pas nécessaire, laisse une trace : la défiance n'est plus une opinion, c'est un réflexe.

Le 8 avril 2025, à 22 h 17, exactement dix ans après le début de l'attaque, l'EDS diffuse, sur toutes ses fréquences, un message de trois minutes : « Il y a dix ans, quelqu'un a essayé de nous empêcher d'écouter la vérité. Cette tentative a échoué. Nous y veillerons. »

Le message est signé Fresque. Il est entendu par trois millions de personnes.

Personne ne le conteste.
