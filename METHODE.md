# Méthode de fabrication des uchronies

Ce document explicite la méthode éditoriale appliquée aux uchronies du
corpus. Il décrit une discipline de composition vérifiable, non la restitution
d'un raisonnement interne : une uchronie doit pouvoir être discutée, corrigée
et sourcée par n'importe quel lecteur ou contributeur.

L'objectif n'est pas de deviner une histoire « vraie » qui aurait eu lieu. Il
est de construire une branche possible, lisible et conséquente à partir d'un
écart clairement circonscrit avec l'histoire établie.

## Le contrat : une divergence, puis ses conséquences

Chaque fiche commence par une promesse simple : un fait réel aurait pu se
dérouler autrement, et ce changement modifie une question historique ou
contemporaine précise. La prémisse est le contrat éditorial du scénario ; le
texte la déploie, il ne lui substitue pas une idée plus commode en cours de
route.

La divergence doit être :

- située dans le temps et, lorsque cela a un sens, dans l'espace ;
- attribuable à des acteurs, à une décision, à un accident ou à une contrainte
  matérielle identifiable ;
- suffisamment limitée pour que les conséquences puissent être suivies ;
- assez féconde pour faire apparaître un conflit, pas seulement un résultat.

Une invention extraordinaire est possible dans les classes qui l'assument,
mais ses règles doivent être posées dès le point de divergence. Elle ne doit
pas devenir un pouvoir sans limite servant à résoudre chaque difficulté.

## La chaîne causale

Le travail procède du proche au lointain. Avant d'écrire une conséquence, on
demande quel mécanisme concret la rend possible : qui agit, avec quels moyens,
contre quels intérêts, dans quel délai, et avec quelle information.

1. **Établir le socle réel.** Reconstituer la situation immédiatement avant la
   divergence : calendrier, forces politiques, rapports sociaux, moyens de
   production, infrastructures, doctrine militaire, savoirs disponibles et
   contraintes internationales. Les faits décisifs sont vérifiés et les
   incertitudes sont conservées comme telles.
2. **Faire bifurquer un maillon.** Décrire le changement initial en une scène
   ou une décision datée. Il ne suffit pas d'affirmer qu'un acteur « réussit »
   ou « échoue » : il faut préciser ce qui change dans ses ressources, ses
   alliances, son information ou son comportement.
3. **Suivre les effets immédiats.** Les premiers bénéficiaires, perdants,
   adversaires et témoins transforment l'événement en choix politiques. C'est
   le moment de montrer les inerties : administrations, armées, marchés,
   familles, croyances et distances résistent souvent davantage que le récit
   ne le souhaiterait.
4. **Changer d'échelle avec prudence.** Les effets à moyen et long terme ne
   sont jamais automatiques. Une victoire militaire ne produit pas par elle
   seule une institution durable ; il faut des finances, des cadres, une
   légitimité et des compromis. À chaque saut temporel, le scénario rappelle
   les relais qui ont maintenu, infléchi ou trahi la première conséquence.
5. **Arrêter le monde décrit.** L'état final est fixé à une date précise. Il
   décrit les institutions, la société, l'économie, la force armée, la place
   internationale de la France et les tensions qui restent ouvertes. Il ne
   clôt pas l'histoire : il donne un présent alternatif observable.

Cette chaîne causale peut se résumer ainsi :

```text
socle historique → divergence datée → acteurs et intérêts → résistances
→ institutions et pratiques → effets imprévus → état final situé
```

Si une flèche ne peut pas être expliquée, il faut soit ajouter le maillon qui
manque, soit réduire l'ambition de la conséquence.

## Les questions qui guident l'écriture

Pour éviter une chronologie qui ne serait qu'une suite d'affirmations, chaque
chapitre doit répondre au moins à une de ces questions :

- Qui gagne du pouvoir, de l'argent, de la sécurité ou du prestige ? Qui le
  perd ?
- Quelle institution transforme un événement ponctuel en réalité durable ?
- Quelle contrainte matérielle — énergie, logistique, démographie, monnaie,
  technique, territoire — limite cette transformation ?
- Quels groupes résistent, s'adaptent ou détournent le nouvel ordre ?
- Quel coût accompagne le gain apparent ?
- Quelle conséquence imprévue devient à son tour un problème politique ?

Les personnages, lois, lieux, chiffres et objets concrets servent à répondre à
ces questions. Ils ne sont pas du décor documentaire. À l'inverse, une
abstraction peut être juste si elle est ensuite incarnée par une décision, une
institution ou un conflit.

## Garde-fous narratifs

Une uchronie du corpus évite notamment :

- la seconde divergence gratuite, introduite uniquement pour sauver une
  intrigue devenue impossible ;
- l'anachronisme technique, juridique ou idéologique sans médiation ;
- la France comme centre automatique de tous les événements du monde ;
- les acteurs collectifs réduits à une volonté unique et sans dissension ;
- les réussites sans coût, ni bénéficiaire, ni adversaire ;
- la conclusion morale plaquée qui résoudrait les contradictions du récit.

Une conséquence spectaculaire reste recevable si le texte montre les relais
qui la rendent crédible et les contre-forces qui auraient pu l'empêcher. La
plausibilité n'est donc pas une promesse de certitude ; c'est l'obligation de
rendre les étapes discutables.

## Distinguer le réel de la branche

Le lecteur doit toujours savoir où finit l'histoire attestée et où commence la
fiction. Le chapitre du point de divergence présente d'abord la situation
historique établie, puis l'écart retenu. Pour les faits qui portent la branche
(date, décision, capacité, traité, personne, institution), on vérifie les
sources avant d'écrire et on les signale dans `sources.md` lorsque le scénario
s'appuie sur elles.

Ni citation, ni chiffre, ni loi, ni source ne doit être inventé pour donner
l'apparence de la précision. Lorsqu'une donnée est incertaine, le texte la
formule prudemment ou explique que plusieurs trajectoires restent possibles.

## Passage de la prémisse au dossier publiable

Le scénario et sa fiche se renforcent mutuellement, mais dans cet ordre :

1. écrire ou revoir `scenario.md` à partir de la prémisse et de la chaîne
   causale ;
2. relire le texte pour renseigner `fiche.yaml` d'après ce qui est réellement
   raconté — date de divergence, lieux, personnages, classement et relations ;
3. ajouter la couche éditoriale seulement lorsqu'une décision de promotion le
   justifie ;
4. compléter `sources.md` et la jaquette ;
5. valider, générer le site et inspecter la page produite.

La fiche ne doit pas promettre une divergence différente de celle développée
par le scénario. De même, les motifs décrivent des rapprochements effectivement
présents dans le texte : ils ne servent pas à classer une intention vague.

Les [prompts de production](README.md#les-prompts-de-production-et-de-reprise)
mettent cette méthode en œuvre pour chaque dossier. Les règles de structure,
de métadonnées et de validation restent décrites dans le
[README](README.md).

## Liste de contrôle avant publication

- La divergence est-elle unique, précise et réellement possible dans le socle
  choisi ?
- Chaque conséquence importante a-t-elle un mécanisme, des acteurs et une
  opposition identifiables ?
- Le récit montre-t-il des inerties, des coûts et des effets imprévus ?
- Le texte distingue-t-il les faits vérifiés de l'invention, sans fausse
  précision ?
- L'état final est-il daté et suffisamment concret pour que le lecteur puisse
  habiter ce présent alternatif ?
- La fiche, les sources et les relations décrivent-elles bien le scénario
  effectivement rédigé ?

Répondre négativement à l'une de ces questions n'interdit pas la publication ;
cela indique le maillon à renforcer lors de la reprise éditoriale.
