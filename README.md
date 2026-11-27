# Uchronies

Les uchronies sont classées dans `scenarios_par_classe`, un dossier par classe puis un dossier par scénario.

## Classes chronologiques

Les identifiants de classe sont stables : le numéro d'une fiche commence par
celui de sa classe. La classe `00 - Préhistoire` accueille les divergences
antérieures à l'Antiquité. La classe IV couvre les révolutions, l'Empire et les
monarchies de la première moitié du XIXe siècle ; la classe V réunit le Second
Empire, la Commune et la Troisième République.

Le numéro d'un scénario s'écrit `<classe>-<rang>`, par exemple `1-134` : deux
entiers sans zéro de tête, et le préfixe est celui de la classe. Une fiche déjà
numérotée garde son numéro : `uchronies-renumeroter` n'attribue un rang qu'aux
fiches venues d'une branche restée à l'ancienne forme, et leur donne le rang max
+ 1 de la classe. Le dossier doit commencer par le numéro, ce que refusent le
schéma et `uchronies-verifier`.

| Classe | Période |
| --- | --- |
| `00` | Préhistoire |
| `01` | Antiquité |
| `02` | Moyen Âge |
| `03` | Renaissance, Ancien Régime et débuts de la modernité |
| `04` | Révolutions, Empire et Monarchie |
| `05` | Second Empire, Commune et Troisième République |
| `06` | La route vers la Grande Guerre |
| `07` | Entre-deux-guerres et Seconde Guerre mondiale |
| `08` | Après-guerre, décolonisation et Ve République |
| `09` | France des années 1980 |
| `10` | France des années 1990 |
| `11` | France des années 2000 |
| `12` | France des années 2010 |
| `13` | France des années 2020 |
| `14` | Scénarios composites et croisements proposés |
| `15` | Métahistoire, paranormal et science impossible |
| `16` | Anticipations |

## Obtenir le dépôt

L’historique pèse environ 3,2 Gio, dont 2,8 Gio de versions successives de
jaquettes PNG, alors que l’arbre de travail n’en fait que 0,75 Gio. Préférez
donc un clone partiel, qui ne rapatrie que les fichiers de la révision
extraite :

```powershell
git clone --filter=blob:none git@gitlab.com:aubustou-group/uchronies.git
```

Le générateur fonctionne dans un tel clone : il lit les dates de publication
avec `git log`, ce qui ne demande que l’historique des commits et quelques
mégaoctets récupérés à la volée. Sous Windows, activez aussi
`git config core.longpaths true` : certains dossiers de scénarios dépassent la
limite historique de 260 caractères.

## Générer le site

Depuis ce dossier, lancez :

```powershell
python -m pip install -e .
uchronies-generer
```

Le site statique est créé dans `site_uchronies/index.html`. Ouvrez ce fichier dans un navigateur pour parcourir les résumés et rechercher une uchronie. La génération produit une seule sortie : tout le site, outils de production compris.

Les PNG et JPEG sont optimisés une seule fois en WebP : le générateur conserve
ces dérivés, ignorés par Git, dans `.uchronies-cache/images/` à la racine du
corpus. Une génération suivante réemploie les images dont le contenu et les
paramètres de conversion n'ont pas changé. Utilisez `--cache-dir <dossier>`
pour placer ce cache ailleurs, ou `--sans-cache` pour forcer un réencodage
complet.

Par défaut, les commandes lisent `scenarios_par_classe` dans le dossier courant. Depuis un autre emplacement, indiquez le corpus explicitement, par exemple `uchronies-generer --source C:\chemin\vers\scenarios_par_classe`.

Pour contribuer au générateur, installez aussi les outils de qualité et de test avec `python -m pip install -e ".[dev]"`. Cette même installation fournit l'atelier d'extraction (`atelier/`), dont les tests se lancent depuis son dossier ; ajoutez l'extra `atelier` pour la lecture des PDF.

Pour empêcher un commit local contenant une fiche invalide ou un numéro déjà
employé dans une autre classe, activez le hook versionné une fois :

```powershell
pre-commit install
```

Les hooks refusent d’abord les noms de fichier et composants de chemin
incompatibles avec Windows, puis lancent ruff (analyse et format) et
`uchronies-verifier` sur l’ensemble du corpus. Celui du corpus appelle la
commande fournie par l’installation de développement ci-dessus : sans elle, le hook échoue en le
rappelant. Lancez `pre-commit run --all-files` pour les exécuter
manuellement.

## Ce que produit le générateur

| Page | Chemin | Contenu |
| --- | --- | --- |
| Accueil | `index.html` | Canon, dernières publications, parcours, carte et frise, catalogue intégral filtrable |
| Fiche | `scenarios/<numero>.html` | Couche éditoriale, sommaire du scénario, texte, scénarios apparentés |
| Ancienne fiche | `scenarios/<classe>-<ancien numéro>.html` | Redirection vers la page actuelle, d'après `redirections-scenarios.yaml` |
| Parcours | `parcours/<id>.html` | Un cycle narratif numéroté ou un miroir de scénarios |
| Personnage | `personnages/<slug>.html` | Portrait, identité, dates, liens externes, notice, scénarios où le personnage apparaît et incarnations qu'il inspire |
| Index des personnages | `personnages.html` | Index filtrable des personnages documentés, classé par nom ou par nombre d'apparitions |
| Entité | `entites/<slug>.html` | Identité, liens externes, notice et scénarios où l'organisation ou l'institution apparaît |
| Index des entités | `entites.html` | Index filtrable des entités documentées, classé par nom ou par nombre d'apparitions |
| Atelier | `atelier.html` | Diagnostics, index filtrable des fiches en chantier et fabrique du site |

L'accueil hiérarchise les fiches selon `publication.niveau_editorial` :

* `canon` ouvre la page, avec une vedette choisie parmi les fiches
  `mise_en_avant` ;
* `bibliotheque` alimente la bande « à proximité du canon » lorsque la fiche
  est également `mise_en_avant` ;
* `atelier` reste accessible par le catalogue intégral et par la page Atelier.

Les motifs structurants et les parcours sont deux axes indépendants.
`editorial.motifs` contient seulement des tags sémantiques partagés ; ils
rapprochent les fiches sans leur imposer ni collection ni ordre de lecture. Le
site génère néanmoins une page de consultation par motif, qui rassemble
automatiquement tous les scénarios ainsi tagués.
Chaque parcours est déclaré séparément dans son dossier `parcours/<id>/`.
L'accueil distingue visuellement les cycles, qui se lisent dans un ordre
narratif, et les miroirs, qui mettent des scénarios en regard sans former une
suite.

La page `atelier.html` est accessible depuis la navigation et le pied de page
de toutes les pages. Elle montre les fiches à reprendre, puis l'index des
fiches en chantier — les prémisses d'atelier et les fiches `a_revoir` — avec
la même barre de filtres que le catalogue : recherche, facettes Statut et
Période, et compteur vivant. C'est le chemin d'accès aux deux prompts de
production, qui sont générés dans les coulisses de chaque fiche.

### Intro vidéo d'une jaquette

Un scénario peut ouvrir sa jaquette sur une courte vidéo : déposer un fichier
`video-intro.webm` — ou `video-intro.mp4` — dans son dossier suffit, rien n'est
à déclarer dans la fiche. Le générateur le publie tel quel dans
`assets/intros/<numero>.webm`, avec une empreinte de cache. Les
scénarios sans ce fichier affichent directement leur jaquette. Le corpus est en
WebM/VP9 : à qualité voisine il pèse un tiers de moins que le H.264, et un
navigateur qui ne sait pas le lire retombe sur la jaquette seule.

La vidéo est jouée une fois, en muet, sans commande visible, par-dessus la
jaquette ; à la fin, elle s'efface en fondu pour la découvrir. Elle est ignorée
lorsque le navigateur refuse la lecture automatique ou que le visiteur a demandé
de réduire les animations : la jaquette reste alors seule visible. Compose-la
donc au format portrait de la jaquette, brève et légère, et fais-la terminer sur
l'image de la jaquette pour que le raccord soit invisible.

Les « scénarios apparentés » d'une fiche sont eux aussi déduits des motifs
qu'elle partage, c'est-à-dire de listes déclarées une seule fois. Une fiche n'a
donc rien à recopier pour être reliée à ses voisines, et chaque carte affiche ce
qui les rapproche. `relations.scenarios_apparentes` reste disponible pour un
rapprochement qu'aucune liste n'exprime ; il est alors réciproque et prioritaire.

## Ajouter un scénario développé

La [méthode de fabrication des uchronies](METHODE.md) explicite la discipline
éditoriale qui guide le passage d'une prémisse au scénario développé : socle
historique, divergence, chaîne causale, résistances et état final.

Dans le dossier du scénario concerné, créez un fichier nommé `scenario.md` et placez-y le texte généré. Relancez ensuite la commande ci-dessus : sa fiche affichera automatiquement le scénario complet et sera marquée « Scénario disponible ».

Les noms `scenario-complet.md` et `developpement.md` sont également pris en charge.

Pour proposer plusieurs versions d'un même scénario, conservez le scénario
principal dans l'un de ces fichiers et ajoutez des fichiers nommés
`scenario-2.md`, `scenario-3.md`, etc. Le site les affiche dans des onglets,
dans l'ordre de leur numéro.

### Vignettes dans le récit

Déposez les images finales dans le sous-dossier `vignettes/` du scénario et
décrivez-les dans `vignettes/vignettes.yaml` :

```yaml
schema_version: 1
vignettes:
  - nom: depart-du-train.png
    legende: Le 14 juin 1940, un train quitte Toulouse avec des pièces aéronautiques.
    position: VII. 1940 — Paris tombe, la France continue
```

`nom` est le nom exact du fichier image, avec son extension `.png`, `.jpg`,
`.jpeg` ou `.webp`, sans chemin. `legende` est du texte simple, affiché sous
l'image dans un `figcaption`. L'image porte un attribut `alt=""` pour éviter
de faire lire cette description deux fois aux lecteurs d'écran.
`position` reprend exactement le titre d'un chapitre du sommaire, sans les
dièses Markdown ; l'image apparaît à la fin de ce chapitre, après ses
sous-parties. Les anciens chapitres en `##` retenus au sommaire restent
acceptés. Si plusieurs images partagent un chapitre, elles suivent l'ordre du
manifeste.

Le champ facultatif `scenario` sélectionne un fichier précis, par exemple
`scenario: scenario-2.md`. Sinon, la vignette illustre le premier récit reconnu :
le premier fichier présent parmi `scenario.md`, `scenario-complet.md` et
`developpement.md`, puis, en leur absence, la première variante numérotée.
Une image ciblant une variante n'apparaît que dans son onglet.

Le contrat est [`schemas/vignettes.schema.json`](schemas/vignettes.schema.json).
`uchronies-verifier` et le générateur contrôlent sa structure, l'existence des
images et l'existence d'un chapitre unique dans le récit choisi. Le manifeste
accepte une ou plusieurs illustrations ; il est facultatif et ne modifie pas
`fiche.yaml` ni le Markdown du récit. Un simple dossier d'images sans manifeste
ne publie aucune vignette.

Le générateur conserve les proportions des sources, publie des WebP d'au plus
1200 pixels de large dans `assets/vignettes/` et réemploie son cache d'images.
Les anciennes vignettes générées sont retirées quand leurs déclarations
disparaissent. Seules les sources finales et leur manifeste sont à versionner.

Le rendu Markdown prend en charge les titres (`#` à `###`), les paragraphes,
les listes commençant par `-` ou `*`, les citations, les séparateurs `---`,
le gras, l'italique, les liens HTTP(S) et les blocs de code délimités par
trois accents graves. Ni tableaux, ni `####`, ni HTML.

Les scénarios développés suivent tous le même plan :

1. `# <titre>` identique au titre de la fiche — le générateur le retire pour
   ne pas le répéter sous le titre de la page ;
2. un préambule en `##` (`## Prologue — …` ou `## Principe général`), et au
   besoin `## Repères historiques établis avant la divergence` ;
3. `# I. Le point de divergence — …`, avec `## La situation historique
   établie` puis `## La divergence`, datée et située ;
4. des chapitres chronologiques `# <chiffre romain>. <plage d'années> —
   <thème>`, découpés en `##` et en `###` ;
5. éventuellement un ou deux chapitres thématiques (factions, société,
   effets imprévus) ;
6. `# État final — <date précise>` ;
7. `# Conclusion — Ce que la France a gagné, perdu et déformé`.

Les chapitres doivent être des `#` : seuls les `#` situés après le titre
initial, et les `##` qui les précèdent, alimentent le sommaire de la page.

## Personnages fictifs et groupes humains

La génération part du contexte historique et sociologique — époque, territoire,
milieu social, profession et institution — avant d'inventer les individus. Un
collectif fictif est évalué dans son ensemble : une équipe, une administration,
une entreprise, une rédaction, une famille ou un village peut être
statistiquement invraisemblable alors même que chacun de ses membres pris
isolément serait possible.

La méthode ne vise ni une parité ou une diversité de principe, ni une
homogénéité artificielle. Elle respecte les biais réels d'une époque et d'un
lieu : secteurs professionnels masculins ou féminins, viviers administratifs,
concentrations urbaines ou migratoires, milieux sociaux et hiérarchies. Une
composition inhabituelle reste possible lorsqu'elle tient à une raison
diégétique explicite ou à une divergence suffisamment ancienne. Les femmes et
les personnages minoritaires plausibles sont conservés ; leur origine, leur
religion ou leur sexe ne constitue pas automatiquement leur intrigue.

Les noms fictifs doivent correspondre à l'année de naissance, la région,
l'origine familiale éventuelle, la génération migratoire, le milieu et le
contexte linguistique pertinent. Évitez les séries de prénoms ou patronymes
produits par automatisme — par exemple Claire, Anne, Marie, Isabelle ou
Catherine d'un côté, Karim, Samir, Bensaïd, Benali, Haddad ou Mansour de
l'autre — ainsi que les patronymes français génériques répétés sans raison.
Les personnages historiques ne sont jamais modifiés pour rééquilibrer une
distribution ; lorsqu'un groupe pose problème, on conserve autant que possible
le personnage atypique qui fonctionne et on corrige plutôt son entourage ou
son explication dans le récit.

## Les prompts de production et de reprise

Les prompts ne sont pas recopiés ici : le générateur les produit fiche par
fiche, déjà renseignés avec son numéro, son titre, sa classe, son dossier, sa
date de divergence, ses lieux, ses personnages et sa prémisse. Ouvrez une
fiche — depuis le catalogue, ou depuis l'index filtrable de l'Atelier —,
dépliez « Coulisses de production » au bas de la page et copiez le prompt
correspondant à l'étape en cours :

1. **Prompt de rédaction du scénario.** Il demande d'écrire `scenario.md` en
   suivant le plan canonique décrit ci-dessus et le sous-ensemble Markdown
   accepté, puis de passer `publication.format` à `scenario` et de sortir la
   fiche de `a_developper` — `uchronies-verifier` refuse un scénario développé
   qui y resterait.
2. **Prompt de fiche et d'habillage.** Une fois le texte écrit, il produit tout
   ce qui l'entoure : la fiche au schéma v2, le point de divergence daté, les
   `lieux_divergence` avec leurs coordonnées, les `entites`, la couche
   `editorial`, les `relations`, la jaquette `jaquette.png` et, s'il y a lieu,
   `sources.md`. Sa première phrase rappelle qu'il vient après le premier.
3. **Prompt de remise à niveau éditoriale.** Il n'apparaît que pour une fiche
   qui possède déjà un scénario. Il diagnostique puis réécrit `scenario.md`,
   vérifie sa plausibilité et ses sources, met sa fiche et son habillage en
   cohérence, exécute les contrôles du dépôt, puis passe le scénario à
   `publication.statut: publie` sans le promouvoir automatiquement vers un
   niveau éditorial supérieur.

Les prompts sont prévus pour un assistant ayant accès à ce dépôt : ils
complètent les fichiers du scénario et ne touchent jamais aux fichiers
générés. Leur texte est défini dans `src/uchronies/site.py`
(`prompt_scenario`, `prompt_fiche` et `prompt_revision`) : c'est la seule
source de vérité.

## Développer une prémisse automatiquement

`uchronies-developper` tire une prémisse encore à développer, lui applique les
deux premiers prompts avec un agent en ligne de commande, exécute les contrôles
de la CI, puis commet, pousse la branche et ouvre la merge request GitLab.

Chaque étape éditoriale est commise et poussée dès qu'elle est terminée. La
première dépose `Rédige le scénario …` sur la branche, la pousse avant même de
relancer `uchronies-verifier`, et ouvre déjà la merge request derrière le
préfixe `Draft:` de GitLab. La seconde ajoute `Habille le scénario …` après les
contrôles complets, et sa poussée remplace titre et description pour sortir la
MR du brouillon. La rédaction du texte, de loin l'étape la plus longue, n'est
donc jamais perdue : un quota d'agent épuisé pendant l'habillage, un contrôle en
échec ou une poussée finale impossible laissent la branche et sa merge request
de brouillon avec le scénario de l'étape 1.

```powershell
uchronies-developper --dry-run
uchronies-developper
```

Le tirage écarte les fiches qui ne sont pas des points d'entrée : les scénarios
déjà rédigés, les variantes, les composites de la classe XIV et les prémisses
prises dans une composition en miroir. Un parcours chronologique participe au
tirage, mais une seule de ses fiches principales peut être retenue : le premier
épisode principal, selon sa numérotation, qui ne possède pas encore de
scénario. Un parallèle ou un spin-off ne bloque pas cette suite ; il devient
éligible quand son épisode-parent est déjà rédigé.

Les deux dernières restrictions ne tiennent qu'au tirage : `--numero` développe
aussi bien un jalon ultérieur d'un cycle qu'un membre d'un miroir, puisque le
choix éditorial est alors explicite. Les scénarios déjà rédigés, les variantes
et les composites restent hors de portée, même désignés.

| Option | Effet |
| --- | --- |
| `--dry-run` | affiche la prémisse et la branche retenues sans rien modifier |
| `--numero` | impose une fiche précise, par son numéro ou son slug éditorial, même si elle est ultérieure dans un cycle ou prise dans un miroir |
| `--depot` | traite un autre clone que celui du dossier courant |
| `--agent` | agent à lancer ; `codex` par défaut, `claude` également reconnu |
| `--modele` | modèle transmis à l'agent |
| `--sandbox` | bac à sable de Codex ; `workspace-write` par défaut |
| `--sans-publication` | s'arrête aux commits locaux, sans aucun push ni merge request |

La merge request est ouverte par GitLab lui-même : les deux `git push`
portent les push options `merge_request.create`, `merge_request.target`,
`merge_request.title` et `merge_request.description`, et le serveur renvoie
l'URL de la MR dans ses messages `remote:`. Aucun outil supplémentaire n'est
donc nécessaire : une MR déjà ouverte pour la branche n'est pas dupliquée, et
les options repassées à la seconde poussée mettent à jour son titre et sa
description. C'est cette mise à jour du titre qui lève le `Draft:` ; si le
serveur la refusait, la MR resterait en brouillon avec l'habillage, et un clic
sur « Marquer comme prête » suffirait.

La commande exige `git`, l'agent choisi et un dépôt propre. Codex reçoit
`codex exec -c approval_policy="never" --sandbox <mode>` : le bac à sable doit
être ouvert en écriture, sans quoi l'agent termine sans avoir écrit
`scenario.md`, et aucune approbation ne doit pouvoir être demandée. `codex exec`
part certes sur `approval: never`, mais un `approvals_reviewer` déclaré dans
`~/.codex/config.toml` le rebascule en `on-request` : la requête d'outil attend
alors un avis que personne ne donne sous cron. `-c` l'emporte sur cette
configuration utilisateur.

`--approve-for-me` ne convient pas : il laisse `approval: on-request` en
confiant les demandes à une revue automatique, qui peut aussi les refuser, et il
est incompatible avec `--sandbox`. La combinaison retenue a été vérifiée avec
`codex-cli 0.162.1` : l'en-tête de session affiche `approval: never` et
`sandbox: workspace-write`.

Chaque étape est en outre bornée par `--delai-agent`, une heure par défaut :
au-delà, l'agent est tué et l'étape échoue, plutôt que d'attendre. La mise à
mort cherche à emporter toute sa descendance, car la CLI d'un agent enchaîne
plusieurs processus : sous POSIX l'étape a sa propre session et le signal vise
tout le groupe ; sous Windows, faute de groupe tuable, `taskkill /T` suit
l'arborescence connue du système. Une interruption au clavier passe par le même
chemin, puisque le `SIGINT` du terminal n'atteint plus une étape placée dans sa
propre session. C'est la seule façon qu'une tâche cron signale un agent qui
n'avance plus, car une attente ne lève aucune erreur. `--delai-agent 0` lève la
limite pour une exécution surveillée.

L'agent est lancé l'entrée standard fermée. `codex exec` lit celle qu'il hérite
pour l'ajouter à sa consigne : sous cron elle vaut `/dev/null`, mais depuis une
unité systemd, un job de CI ou un terminal redirigé, elle peut ne jamais se
fermer — l'agent resterait alors bloqué avant même d'afficher son en-tête.

Lorsqu'une étape échoue, la branche créée est supprimée si
l'agent n'a rien produit, et conservée sinon pour être inspectée ; le message
d'erreur signale alors si elle est déjà poussée sur origin.

Sur une distribution qui durcit les espaces de noms utilisateur — Ubuntu 24.04
et son `kernel.apparmor_restrict_unprivileged_userns=1` — le bac à sable de
Codex échoue sur `bwrap: loopback: Failed RTM_NEWADDR`. Codex résolvant `bwrap`
par le `PATH`, placez son binaire embarqué en tête de `PATH` avant de lancer la
commande : l'environnement du shell appelant est transmis à l'agent.

## Ajouter des sources

Pour afficher une bibliographie au bas d'une fiche, ajoutez un fichier
`sources.md` dans le dossier du scénario. Il accepte le même sous-ensemble de
Markdown que les scénarios ; une liste suffit généralement :

```md
- Angela Hatton, « [Camden Place, (Chislehurst, UK) the last home of Napoleon III](https://www.napoleon.org/en/history-of-the-two-empires/articles/camden-place-chislehurst-uk-the-last-home-of-napoleon-iii/) », Fondation Napoléon, consulté le 31 juillet 2026.
```

Les liens Markdown sont rendus cliquables dans les scénarios, les prémisses et
les bibliographies.

## Fiche de gestion et numérotation

Chaque scénario possède une `fiche.yaml` au schéma v2. Les champs obligatoires
sont `schema_version`, `numero`, `slug`, `titre`, `resume`, `date_divergence`,
`precision_date`, `source_idee`, `publication`, `classement` et `relations`.
La date de divergence accepte une
année ou une date ISO, par exemple `1789`, `1914-07-31`, `-0052` pour 52 av.
J.-C. ou `-12000` pour 12 000 av. J.-C. Les années géologiques sont également
acceptées, par exemple `-66000000` pour une divergence située il y a environ
66 millions d’années ; `ancrage_temporel.origine` permet d’en préciser le
caractère approximatif. La date alimente la frise et les filtres du site. La source d'idée est
structurée ; `premisse_complete`, `notes_conception` et `lieux_divergence` restent facultatifs.
Le numéro d'une fiche est unique et commence par l'identifiant de sa classe :
`1-134` désigne la 135e fiche de la classe I. Le champ facultatif `lieux_divergence`
associe un ou plusieurs points géographiques à un scénario ; le générateur
les affiche dans la fiche, avec un lien vers OpenStreetMap.

Les personnages décisifs peuvent également être indiqués et sont alors affichés
dans la fiche :

```yaml
entites:
  personnages:
    - vercingetorix
    - jules-cesar
  personnages_libres:
    - "Un légat anonyme"
  organisations:
    - senat-romain
  organisations_libres:
    - "Cohorte municipale"
  lieux:
    - alesia
```

`entites.personnages` est une liste de **slugs** : chacun désigne un dossier
`personnages/<slug>/` et un slug inconnu fait échouer la vérification comme la
génération. `entites.personnages_libres` accueille les figurants d'un seul
récit, sous le nom qui doit s'afficher. Un figurant cité par **deux scénarios ou
plus** doit recevoir sa fiche : le vérificateur le refuse tant qu'il reste en
texte libre, tout comme un nom libre qui reprendrait le `nom` ou un `alias`
d'une fiche existante. Les organisations suivent le même principe :
`entites.organisations` est une liste de slugs qui désignent les dossiers
`entites/<slug>/`, et une cible inconnue fait échouer la vérification comme la
génération. La liste `organisations_libres` conserve les organisations
strictement locales à un récit ; un libellé cité dans deux scénarios ou
reprenant un nom ou un alias documenté est refusé.
Les lieux cités suivent la même règle avec la liste `lieux` et `lieux_libres`.

#### Fiches de personnage

Chaque personnage documenté vit dans son propre dossier — c'est ce qui évite
qu'un référentiel unique soit réécrit par toutes les branches à la fois :

```
personnages/
  vercingetorix/
    fiche.yaml
    notice.md          (facultatif)
    portrait.jpg       (facultatif)
```

```yaml
schema_version: 1
slug: vercingetorix
nom: "Vercingétorix"
alias: ["Vercingétorix l’Arverne"]
fictif: false
qualite: "Chef arverne"
naissance: "-0082"
mort: "-0046"
liens:
  wikipedia: "https://fr.wikipedia.org/wiki/Vercingétorix"
  wikidata: "Q133386"
```

`schema_version`, `slug`, `nom` et `fictif` sont requis ; le `slug` doit
reprendre le nom du dossier. `fictif` distingue une figure inventée pour le
corpus d'une personne réelle — ce que l'absence d'une entrée ne permettait pas
de dire. Les `alias` sont les autres libellés qui désignent le personnage : ils
alimentent la recherche et interdisent qu'un même nom serve à deux fiches.
`nom_de_tri` est le libellé sous lequel l'index range la fiche, sans changer le
nom affiché : `Hitler, Adolf` se cherche à la lettre H, pas parmi les Adolphe.
Il reste facultatif — un souverain, un mononyme, un pseudonyme ou un nom déjà
donné dans l'ordre patronymique se classe très bien sous son `nom`.
`naissance` et `mort` acceptent une année ou une date ISO, comme
`date_divergence`, et leur précision est déduite de leur forme. `qualite` est
une ligne libre affichée sous le nom, bornée à 100 caractères — au-delà, c'est
une notice. Un personnage inventé qui décalque une
figure réelle ou une autre fiche la déclare avec `inspire_de`, qui porte le slug
de cette figure. Le lien est directionnel — seul le décalque nomme sa source —
mais le site le rend dans les deux sens : la page du décalque affiche « D'après
… », et celle de la figure rassemble ses incarnations, avec les scénarios où
elles paraissent et leur décompte. L'index compte et classe alors la figure sur
sa portée — ses scénarios et ceux de ses décalques, sans compter deux fois un
scénario qui citerait les deux. `liens` accepte `wikipedia` — une URL de `fr.wikipedia.org` —
et `wikidata`, sous la forme `Q2042`. Le fichier facultatif `notice.md` porte la
notice rédigée, dans le même sous-ensemble Markdown que les scénarios.

L'index `personnages.html` retient toutes les personnes réelles, mais un
personnage fictif n'y paraît que s'il est une incarnation (`inspire_de`) ou s'il
est cité dans au moins deux scénarios. Ce filtre commande toute la publication,
et pas seulement l'index : une fiche écartée garde son dossier dans le dépôt —
le scénario en a besoin pour citer le personnage — mais le site ne lui donne ni
page, ni portrait publié, ni lien. Le scénario qui l'emploie affiche alors son
nom en clair, comme un figurant de `personnages_libres`.

Un portrait s'ajoute en déposant un fichier `portrait.png`, `portrait.jpg` ou
`portrait.webp` dans le dossier — rien à déclarer dans la fiche. Le générateur
le republie en WebP de 480 pixels de large sous
`assets/portraits/<slug>.webp`, avec une empreinte de cache, et retire l'image
publiée dès que la source disparaît. Cadrez-le en portrait : la page l'affiche
en colonne à droite de l'identité, et l'index en vignette 3/4. Le champ
facultatif `credit_portrait` porte la mention de provenance affichée sous
l'image — source et licence pour une photographie d'archive ; il est refusé
lorsque le dossier ne contient aucun portrait.

Le site consacre à chaque fiche une page `personnages/<slug>.html` : identité,
dates, liens externes, notice et liste des scénarios où le personnage apparaît.
La ligne de faits d'un scénario y renvoie ; `personnages.html` indexe les seules
fiches éligibles à la règle ci-dessus, classées au choix par nom ou par nombre
d'apparitions.

#### Fiches d'entité

Chaque organisation, institution, entreprise, mouvement, groupe, État ou média
documenté vit de la même façon dans son propre dossier :

```
entites/
  senat-romain/
    fiche.yaml
    notice.md          (facultatif)
```

```yaml
schema_version: 1
slug: senat-romain
nom: "Sénat romain"
type: institution
alias: ["Sénat de Rome"]
qualite: "Assemblée politique de la République romaine"
liens:
  wikipedia: "https://fr.wikipedia.org/wiki/S%C3%A9nat_romain"
  wikidata: "Q610738"
```

`schema_version`, `slug`, `nom` et `type` sont requis ; le slug doit reprendre
le nom du dossier. `type` vaut `organisation`, `institution`, `entreprise`,
`mouvement`, `groupe`, `etat`, `media` ou `lieu`. Les `alias` empêchent de créer une
seconde fiche pour une simple variation de casse, de graphie ou de nom. La
`qualite` est une ligne de contexte de 100 caractères au plus et `notice.md`
porte une notice longue dans le même sous-ensemble Markdown que les scénarios.
Le site publie une page par entité, l'index `entites.html` et les liens depuis
la ligne de faits de chaque scénario.

Pour rattraper les numéros d'une branche restée à l'ancienne forme, par classe
et sans toucher aux fiches déjà numérotées :

```powershell
uchronies-renumeroter              # aperçu
uchronies-renumeroter --appliquer  # renomme les dossiers et réécrit les fiches
```

Une fiche au format `classe-rang` n'est jamais renumérotée : elle garde son
adresse, et les nouvelles reçoivent le rang max + 1 de leur classe.

`redirections-scenarios.yaml`, à la racine, retient les anciennes adresses de
scénarios (`07-709`) et le numéro actuel vers lequel elles mènent (`7-9`). Le
générateur écrit pour chacune une page de redirection : une adresse déjà publiée
ne tombe jamais en 404. Une entrée dont la cible a disparu fait échouer la
génération.

Pour ajouter une nouvelle uchronie, créez son dossier avec le rang max + 1 de
sa classe, puis une `fiche.yaml` sur ce modèle :

```yaml
schema_version: 2
numero: "1-34"
slug: "titre-de-luchronie"
titre: "Titre de l’uchronie"
resume: >-
  La divergence et ses principales conséquences.
date_divergence: "2026"
precision_date: annee
source_idee: {type: originale, auteur: moi}
publication: {format: premisse, statut: a_developper, niveau_editorial: atelier}
classement: {classe: I, plausibilite: historique, echelle: francaise, dominantes: [politique]}
relations: {variantes: [], scenarios_apparentes: []}
premisse_complete: |-
  Une version détaillée, facultative, de la divergence.
lieux_divergence:
  - nom: "Paris, France"
    latitude: 48.8566
    longitude: 2.3522
```

`lieux_divergence` est une liste YAML facultative : chaque entrée comporte un
`nom`, une `latitude` entre -90 et 90, et une `longitude` entre -180 et 180.
Une fiche peut donc comporter plusieurs lieux :

```yaml
lieux_divergence:
  - nom: "Paris, France"
    latitude: 48.8566
    longitude: 2.3522
  - nom: "Versailles, France"
    latitude: 48.8049
    longitude: 2.1204
```

Le générateur charge le YAML avec PyYAML et vérifie la forme et les bornes des
coordonnées à chaque construction du site.

## Référence du schéma v2

Le contrat qui fait foi est [`schemas/fiche.schema.json`](schemas/fiche.schema.json) ;
cette section le décrit en français. Le schéma est fermé : un champ absent de
ce tableau est refusé par `uchronies-verifier`.

### Champs de premier niveau

| Champ | Requis | Forme | Rôle |
| --- | --- | --- | --- |
| `schema_version` | oui | `2` | Version du contrat. |
| `numero` | oui | `<classe>-<rang>`, par exemple `12-34` | Numéro unique ; le préfixe est celui de la classe. |
| `slug` | oui | minuscules et tirets | Identifiant éditorial, cible des relations. Les URL sont `scenarios/<numero>.html`. |
| `titre` | oui | texte | Titre affiché. |
| `resume` | oui | texte, 400 caractères maximum | Divergence et conséquence principale, en une ou deux phrases. |
| `date_divergence` | oui | année signée (y compris géologique), `AAAA-MM`, `AAAA-MM-JJ` | Date repère pour la frise et les filtres ; date de divergence par défaut, ou de révélation selon `ancrage_temporel`. |
| `precision_date` | oui | `annee`, `mois`, `jour` | Doit correspondre à la précision réelle de `date_divergence`. |
| `ancrage_temporel` | non | bloc | Qualifie la date repère et distingue une révélation de l’origine de la réalité alternative. |
| `source_idee` | oui | bloc | Origine de l'idée. |
| `publication` | oui | bloc | Statut et niveau éditorial. |
| `classement` | oui | bloc | Classe et vocabulaires de filtre. |
| `relations` | oui | bloc | Liens explicites vers d'autres fiches. |
| `premisse_complete` | non | texte | Version développée de la prémisse ; à défaut, le site affiche `resume`. |
| `notes_conception` | non | texte | Directives de développement transmises au prompt de rédaction, sans affichage public. |
| `lieux_divergence` | non | liste de blocs | Points géographiques portés par la carte de l’accueil. |
| `editorial` | non | bloc | Couche éditoriale ; obligatoire en `bibliotheque` et en `canon`. |
| `revision` | non | bloc | Diagnostic d'une fiche à reprendre. |
| `apport_original` | non | texte | Ce que la fiche ajoute à son inspiration. |
| `entites` | non | objet | `personnages`, `organisations` et `lieux` sont des listes de slugs vers leurs référentiels ; les listes `*_libres` restent réservées aux entités d'un seul récit. |
| `jaquette` | non | objet libre | Réservé. Le site utilise le fichier `jaquette.png` ou `jaquette.webp` du dossier, pas ce champ. |

### Vocabulaires fermés

Toute valeur hors de ces listes fait échouer la validation.

| Champ | Valeurs admises |
| --- | --- |
| `precision_date` | `annee`, `mois`, `jour` |
| `ancrage_temporel.nature` | `divergence`, `revelation` |
| `publication.format` | `premisse`, `scenario` |
| `publication.statut` | `brouillon`, `a_developper`, `a_revoir`, `publie`, `archive` |
| `publication.niveau_editorial` | `atelier`, `bibliotheque`, `canon` |
| `classement.plausibilite` | `historique`, `speculative`, `science_impossible`, `fantastique`, `metahistorique` |
| `classement.echelle` | `locale`, `regionale`, `francaise`, `europeenne`, `mondiale`, `cosmique` |
| `classement.dominantes` | `politique`, `militaire`, `economique`, `sociale`, `scientifique`, `culturelle`, `religieuse`, `institutionnelle`, `infrastructurelle` |
| `classement.tonalites` | `optimiste`, `pessimiste`, `ambigue`, `satirique`, `tragique`, `epique` |
| `source_idee.type` | `originale`, `inspiration`, `adaptation`, `autre` |
| `source_idee.support` | `bande_dessinee`, `chaine_youtube`, `film`, `jeu_de_role`, `jeu_video`, `livre`, `magazine`, `serie_television` |
| `revision.categorie` | `format`, `developpement` |

`editorial.motifs` est le seul axe **ouvert** : ses valeurs sont déclarées dans
[`motifs.yaml`](motifs.yaml) plutôt que dans le schéma.

### Détail des blocs

| Bloc | Champs | Notes |
| --- | --- | --- |
| `source_idee` | `type` (requis), `auteur`, `oeuvre`, `support`, `element` | `auteur` est requis pour `type: originale` et désigne une personne, jamais le titre d'une œuvre ; `oeuvre` et `support` décrivent une inspiration. |
| `ancrage_temporel` | `nature`, `origine` (tous deux requis si le bloc existe) | `nature` qualifie `date_divergence` ; `origine` décrit quand ou depuis quand la réalité alternative existe, sans inventer une date cosmologique. Sans ce bloc, la date reste une divergence. |
| `publication` | `format`, `statut`, `niveau_editorial` (requis), `mise_en_avant`, `date_creation`, `date_revision` | `mise_en_avant` choisit la vedette du canon et la bande voisine. « Dernières publications » suit automatiquement la dernière modification Git de `scenario.md` ; les deux dates servent de repli hors dépôt Git. |
| `classement` | `classe` (requis), `periode`, `plausibilite`, `echelle`, `dominantes`, `tonalites` | `classe` est le chiffre romain de la classe — sauf `0` pour la Préhistoire ; `periode` est son libellé. |
| `editorial` | `question_centrale`, `singularite`, `conflit_structurant`, `motifs` | `question_centrale`, `singularite` et `motifs` deviennent requis en `bibliotheque` et en `canon` ; `conflit_structurant` reste facultatif partout. |
| `relations` | `variantes`, `scenarios_apparentes` (les deux requis, éventuellement vides) | `variantes` est orienté ; `scenarios_apparentes` est réciproque. |
| `revision` | `categorie`, `priorites`, `problemes` | Diagnostic affiché par la page Atelier. |
| `lieux_divergence[]` | `nom`, `latitude`, `longitude` (requis), `commune`, `pays` | Latitude entre -90 et 90, longitude entre -180 et 180. |
| `entites.personnages` | liste de slugs | Personnages documentés, liés à leur page depuis la ligne de faits de la fiche. |
| `entites.personnages_libres` | liste de textes non vides | Figurants sans fiche, affichés tels quels ; interdits au-delà d'un scénario. |
| `entites.organisations` | liste de slugs | Organisations documentées, liées à leur page depuis la ligne de faits de la fiche. |
| `entites.organisations_libres` | liste de textes non vides | Organisations locales sans fiche, interdites au-delà d'un scénario. |
| `entites.lieux` | liste de slugs | Lieux cités documentés, liés à leur page depuis la ligne de faits de la fiche. |
| `entites.lieux_libres` | liste de textes non vides | Lieux cités sans fiche, interdits au-delà d'un scénario. |

### Règle conditionnelle

Une publication peut révéler un monde qui était déjà différent depuis des
millénaires ou depuis son origine. Dans ce cas, `date_divergence` reste la date
repère de la publication, `ancrage_temporel.nature` vaut `revelation`, et
`ancrage_temporel.origine` décrit l'antériorité de cette réalité. Le site affiche
« Révélation » et les prompts conservent cette distinction. La frise classe
alors cette fiche à la date de révélation, sans prétendre dater la naissance
du monde alternatif. Par exemple :

```yaml
date_divergence: "1945-03"
precision_date: mois
ancrage_temporel:
  nature: revelation
  origine: >-
    Une civilisation souterraine intervient depuis des millénaires ;
    la publication de 1945 ne la crée pas.
```

Une fiche en `bibliotheque` ou en `canon` doit porter un bloc `editorial`
comportant au moins `question_centrale`, `singularite` et `motifs`. L'atelier
reste au format minimal : c'est ce qui rend l'enrichissement soutenable sur
258 fiches.

## Couche éditoriale et fiches à reprendre

Le bloc `editorial` est facultatif pour l'atelier et obligatoire dès qu'une
fiche passe en `bibliotheque` ou en `canon` : elle doit alors déclarer
`question_centrale`, `singularite` et `motifs`. `conflit_structurant` reste
facultatif. La fiche affiche ces champs au-dessus du scénario. Les motifs sont
des puces sémantiques ; une appartenance à un cycle ou à un miroir est affichée
dans son propre bloc, avec son rôle et son numéro lorsqu'il y en a un.

```yaml
publication: {format: scenario, statut: publie, niveau_editorial: canon, mise_en_avant: true}
classement: {classe: IV, plausibilite: historique, echelle: francaise, dominantes: [scientifique], tonalites: [ambigue]}
editorial:
  question_centrale: >-
    La mesure peut-elle gouverner sans finir par surveiller ?
  singularite: >-
    L’État gagne des tableaux comparables, et découvre que c’est plus puissant.
  conflit_structurant: >-
    Chaque gain d’efficacité accroît la capacité de classer les habitants.
  motifs: [idee-devenue-institution, reussite-devenue-catastrophe]
```

`editorial.motifs` est l'axe d'étiquetage libre du corpus : les autres
catégories (`plausibilite`, `echelle`, `dominantes`, `tonalites`) sont des
vocabulaires fermés définis par le schéma, alors que les motifs se déclarent
dans [`motifs.yaml`](motifs.yaml) et peuvent être enrichis sans toucher au
code. Chaque motif y porte son titre affiché et sa question directrice. Un
motif employé par une fiche mais absent de ce fichier fait échouer
`uchronies-verifier` et la génération. Les couvertures et les membres de
parcours ne se déclarent jamais dans ce fichier.

```yaml
- id: victoire-empoisonnee
  titre: Victoire empoisonnée
  question: Que coûte une victoire à ceux qui l’ont remportée ?
```

Une fiche faible n'est pas supprimée : passez son `statut` à `a_revoir` et
renseignez `revision`, dont la `categorie` (`format` ou `developpement`)
choisit la colonne de diagnostic affichée dans l'Atelier.

```yaml
publication: {format: scenario, statut: a_revoir, niveau_editorial: atelier}
revision:
  categorie: developpement
  problemes: ["Fin générique."]
  priorites: ["Donner un état final daté et des tensions encore ouvertes."]
```

## Skills d'illustration

Deux skills sont versionnés dans le dépôt et référencés dans `AGENTS.md` :

- [`couvertures-uchronies`](skills/couvertures-uchronies/SKILL.md) crée une seule
  couverture 16:9 pour un motif structurant, un cycle ou un miroir ;
- [`illustrations-uchronies`](skills/illustrations-uchronies/SKILL.md) crée trois
  images 16:9 indépendantes, tirées de trois événements répartis dans le récit
  complet d'un scénario.

Par exemple : « Utilise le skill couvertures-uchronies pour le motif Victoire
empoisonnée » ou « Utilise le skill illustrations-uchronies pour le scénario
10-13 ». Le nom, le slug ou le numéro de scénario suffit : les skills lisent
directement les fiches et les textes locaux, sans réclamer d'URL. Un numéro
fourni pour une couverture permet de retrouver les parcours et motifs du
scénario ; si plusieurs conviennent, le skill demande lequel couvrir.

Les skills conservent la direction picturale, l'absence de texte et les règles
de révision ciblée. Les couvertures s'intègrent aux emplacements décrits
ci-dessous ; les illustrations de scénario se déclarent dans
`vignettes/vignettes.yaml` et s'affichent en fin de chapitre.

## Motifs structurants

Les motifs sont déclarés dans `motifs.yaml` et sont des tags structurants : ils
expriment une tension ou un mécanisme partagé, pas une série de textes. Ils
restent dans `editorial.motifs` des fiches et servent à proposer des scénarios
apparentés. Une fiche peut y choisir les motifs qui correspondent réellement à
sa prémisse et à ses conséquences, sans recopier son appartenance éventuelle à
un parcours. Chaque motif employé reçoit une page générée qui rassemble les
fiches taguées, sans leur attribuer de rôle ni d’ordre de lecture.

Un motif peut recevoir un visuel dédié sans modifier `motifs.yaml` : déposer un
PNG nommé `motifs/<id>.png` suffit. Le générateur le publie sous
`assets/motifs/<id>.webp` et l’emploie pour sa vignette ; en son absence, il
reprend la jaquette du scénario associé le plus ancien. Seuls les visuels dont
l’identifiant correspond à un motif déclaré sont publiés.

```yaml
- id: victoire-empoisonnee
  titre: Victoire empoisonnée
  question: Que coûte une victoire à ceux qui l’ont remportée ?
```

## Parcours éditoriaux

Chaque parcours vit dans `parcours/<id>/fiche.yaml` et ne se répète dans aucune
fiche de scénario. Il existe deux types :

- un `cycle`, continuité scénaristique numérotée ;
- un `miroir`, comparaison de deux scénarios ou davantage. Les anciens
  diptyques et constellations sont donc une seule forme de parcours.

Les membres principaux d’un cycle reçoivent des numéros hiérarchiques (`1`,
`2`, `3`…) ; le numéro `0` est réservé à un prologue éventuel. Un récit
`parallele` ou `spin_off` reçoit par exemple `3.1` et se rattache explicitement
à son épisode-parent. Il ne bloque pas la rédaction de la suite principale ; il
devient développable quand son parent l’est déjà.

Un même scénario peut appartenir à plusieurs cycles ou miroirs. Son numéro, son
rôle et ses rattachements sont propres à chaque parcours ; sa fiche unique
affiche toutes ses appartenances. L’interdiction des doublons porte seulement sur
les membres d’un même parcours. Pour le tirage automatique, un épisode partagé
doit satisfaire les prérequis de chacun de ses cycles et n’est proposé qu’une fois.
Quand un prologue ouvre des branches différentes, leurs dates et leurs issues
propres doivent être explicitées dans les rôles, les troncs communs et les notes
de conception, sans fusionner leurs chronologies.

```yaml
# parcours/fin-de-la-mer-libre/fiche.yaml
id: fin-de-la-mer-libre
type: cycle
titre: La fin de la mer libre
question: Que devient le monde lorsque la mer cesse d’être une infrastructure fiable ?
membres:
  - scenario: une-joint-venture-sino-chinoise-developpe-une-usine-automatisee-flottante
    numero: "1"
    relation: principal
    role: L’accident qui ferme la mer.
  - scenario: l-empire-des-rails
    numero: "3"
    relation: principal
    role: Le basculement vers les réseaux terrestres.
  - scenario: le-dernier-conteneur-de-shenzhen
    numero: "3.1"
    relation: spin_off
    rattache_a: l-empire-des-rails
    role: Shenzhen paie le coût social du basculement.
```

Un parcours peut ajouter `resume`, `niveau_editorial` et `redirections`, pour
préserver les anciennes URL `collections/<id>.html`. Sa vignette est découverte
automatiquement en déposant `couverture.png` dans son dossier : aucune
déclaration n’est nécessaire dans `fiche.yaml`. Le champ facultatif
`couverture` reste accepté pour les anciens parcours qui utilisent un autre nom
de fichier. Un fichier facultatif `tronc-commun.md` ajoute à la page du parcours
une chronologie ou un cadre partagé, avant les cartes de ses membres, sans le
transformer en scénario autonome. Il emploie le même sous-ensemble Markdown que
les scénarios.

`relations.variantes` est orienté : une variante désigne son scénario canonique,
sans lien de retour. `relations.scenarios_apparentes` est au contraire réciproque
et doit être déclaré dans les deux fiches.

La carte de l’accueil est une intégration OpenStreetMap (Leaflet) : elle place les
fiches qui déclarent `lieux_divergence`, et la frise la filtre comme le catalogue.
Pour connaître celles qui restent à géolocaliser, classe par classe, lancez
`uchronies-verifier --lieux-manquants` : la liste se calcule depuis le corpus
plutôt que d’être tenue à la main.

Pour choisir un autre dossier de sortie :

```powershell
uchronies-generer --sortie mon_site
```

## Publication avec GitLab Pages

La pipeline GitLab est définie dans `.gitlab-ci.yml`. Elle vérifie le générateur à chaque push, puis publie le site sur GitLab Pages lors d'un push sur la branche par défaut.

Après le premier pipeline réussi, l'adresse de publication est disponible dans **Deploy > Pages** du projet GitLab.
