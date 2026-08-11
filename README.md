# Uchronies

Les uchronies sont classées dans `scenarios_par_classe`, un dossier par classe puis un dossier par scénario.

## Générer le site

Depuis ce dossier, lancez :

```powershell
python -m pip install -e .
uchronies-generer
```

Le site statique est créé dans `site_uchronies/index.html`. Ouvrez ce fichier dans un navigateur pour parcourir les résumés et rechercher une uchronie. La génération produit une seule sortie : tout le site, outils de production compris.

Par défaut, les commandes lisent `scenarios_par_classe` dans le dossier courant. Depuis un autre emplacement, indiquez le corpus explicitement, par exemple `uchronies-generer --source C:\chemin\vers\scenarios_par_classe`.

Pour contribuer au générateur, installez aussi les outils de qualité et de test avec `python -m pip install -e ".[dev]"`.

## Ce que produit le générateur

| Page | Chemin | Contenu |
| --- | --- | --- |
| Accueil | `index.html` | Canon, dernières publications, parcours, carte et frise, catalogue intégral filtrable |
| Fiche | `scenarios/<classe>-<numero>.html` | Couche éditoriale, sommaire du scénario, texte, scénarios apparentés |
| Collection | `collections/<id>.html` | Une collection déclarée dans `collections/*.yaml` |
| Parcours | `parcours/<motif>.html` | Les scénarios que traverse un même motif structurant |
| Atelier | `atelier.html` | Diagnostics, fiches en chantier et fabrique du site |

L'accueil hiérarchise les fiches selon `publication.niveau_editorial` :

* `canon` ouvre la page, avec une vedette choisie parmi les fiches
  `mise_en_avant` ;
* `bibliotheque` alimente la bande « à proximité du canon » lorsque la fiche
  est également `mise_en_avant` ;
* `atelier` reste accessible par le catalogue intégral et par la page Atelier.

Les parcours sont dérivés des `editorial.motifs` ; l'accueil n'annonce que les
motifs partagés par au moins deux scénarios.

La page `atelier.html` est accessible depuis la navigation et le pied de page
de toutes les pages. Elle montre les fiches à reprendre, les fiches en
chantier et la fabrique du site. Les outils de production — le prompt de
préparation d'un scénario sur l'Atelier, le prompt de génération dans les
coulisses de chaque fiche, et leurs boutons de copie — font partie du site
généré.

Les « scénarios apparentés » d'une fiche sont eux aussi déduits : ils viennent
des collections auxquelles elle appartient et des motifs qu'elle partage,
c'est-à-dire de listes déclarées une seule fois. Une fiche n'a donc rien à
recopier pour être reliée à ses voisines, et chaque carte affiche ce qui les
rapproche. `relations.scenarios_apparentes` reste disponible pour un
rapprochement qu'aucune liste n'exprime ; il est alors réciproque et prioritaire.

## Ajouter un scénario développé

Dans le dossier du scénario concerné, créez un fichier nommé `scenario.md` et placez-y le texte généré. Relancez ensuite la commande ci-dessus : sa fiche affichera automatiquement le scénario complet et sera marquée « Scénario disponible ».

Les noms `scenario-complet.md` et `developpement.md` sont également pris en charge.

Pour proposer plusieurs versions d'un même scénario, conservez le scénario
principal dans l'un de ces fichiers et ajoutez des fichiers nommés
`scenario-2.md`, `scenario-3.md`, etc. Le site les affiche dans des onglets,
dans l'ordre de leur numéro.

Le rendu Markdown prend en charge les titres (`#` à `###`), les paragraphes,
les listes commençant par `-` ou `*`, les citations, les séparateurs `---`,
le gras, l'italique, les liens HTTP(S) et les blocs de code délimités par
trois accents graves.

## Préparer une fiche, une jaquette et les lieux à partir d'un scénario

Pour confier à un assistant la préparation complète d'un scénario, joignez le
fichier Markdown du scénario en mode « blob » à la demande contenant le
prompt ci-dessous. Il est prévu pour un assistant ayant accès à ce dépôt : il
complète les fichiers du scénario, sans modifier les fichiers générés.

```text
Tu travailles dans le dépôt des Uchronies. Le scénario Markdown joint à cette
demande est la source à traiter. Utilise son dossier dans
`scenarios_par_classe/` et prépare sa fiche complète. Écris en français et
conserve le texte du scénario intact.

1. Lis `README.md`, `schemas/fiche.schema.json`, `motifs.yaml`, le
   `fiche.yaml` éventuel et le dossier du scénario. Crée ou mets à jour sa
   fiche au schéma YAML v2 sans ajouter de champ hors schéma : mappings
   imbriqués, listes et blocs de texte sont acceptés.
2. Renseigne tous les champs v2 obligatoires : `schema_version: 2`, `numero`,
   `slug`, `titre`, `resume`, `date_divergence`, `precision_date`,
   `source_idee`, `publication`, `classement` et `relations`. Les trois listes
   `relations.variantes`, `relations.scenarios_apparentes` et
   `relations.collections` sont toujours présentes, même vides.
   `premisse_complete` et `lieux_divergence` restent facultatifs. Reprends le
   numéro du dossier ou de la fiche existante ; n'en invente pas.
   Mets `{type: originale, auteur: moi}` dans `source_idee` si aucune autre origine n'est fournie. Le résumé doit être
   bref, précis et présenter la divergence ainsi que sa conséquence
   principale.
3. Détermine le véritable point de divergence, et non la date à laquelle se
   déroule la majeure partie du récit. Vérifie sa date à l'aide de sources
   historiques fiables lorsqu'il s'agit d'un fait réel. Utilise la date la
   plus précise qui soit certaine au format ISO (`AAAA`, `AAAA-MM` ou
   `AAAA-MM-JJ`) ; pour une année avant J.-C., utilise une année négative,
   par exemple `-0052`. N'invente jamais un jour ou un mois : si seule
   l'année est établie, conserve seulement l'année. Si le scénario choisit
   délibérément une divergence fictive, déduis la date la plus cohérente du
   texte et signale l'incertitude dans ton compte rendu.
4. Ajoute un ou plusieurs `lieux_divergence` correspondant aux lieux exacts
   ou les plus représentatifs de l'événement divergent. Vérifie leurs
   coordonnées et leur nom affiché. Chaque entrée contient `nom`, `latitude`
   et `longitude`, avec une latitude entre -90 et 90 et une longitude entre
   -180 et 180 ; `commune` et `pays` sont facultatifs. N'utilise pas un lieu vague (« France »,
   « Europe ») lorsqu'un lieu précis est identifiable.
5. Crée une jaquette originale au format portrait (environ 2:3), évocatrice
   de cette uchronie et historiquement cohérente. Elle ne doit contenir ni
   titre, ni texte, ni logo, ni signature. Enregistre l'image en PNG sous le
   nom `jaquette.png` dans le dossier du scénario. Le générateur conserve ce
   fichier source dans le dépôt et publie automatiquement une version WebP
   redimensionnée et compressée. Si tu ne peux pas générer
   l'image directement, fournis un prompt d'image détaillé prêt à l'emploi et
   indique clairement qu'il reste à créer `jaquette.png`.
6. Ne promeus pas une fiche sans décision éditoriale explicite. En
   `bibliotheque` ou `canon`, ajoute `editorial.question_centrale`,
   `editorial.singularite` et des `editorial.motifs` déclarés dans
   `motifs.yaml`. Si la fiche est `a_revoir`, renseigne son bloc `revision`.
7. Vérifie le résultat avec `uchronies-verifier`, puis génère le site
   avec `uchronies-generer --sortie public`. Ne modifie jamais à la main
   `public/` ni `site_uchronies/`.

Termine par un compte rendu concis : fichiers créés ou modifiés, date retenue
et raison de sa précision, lieux et coordonnées, et éventuelle incertitude.
```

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
année ou une date ISO, par exemple `1789`, `1914-07-31` ou `-0052` pour 52 av.
J.-C. ; elle alimente la frise et les filtres du site. La source d'idée est
structurée ; `premisse_complete` et `lieux_divergence` restent facultatifs.
Chaque classe possède une centaine réservée et les
numéros sont donc uniques : la première utilise `100` à `199`, la deuxième
`200` à `299`, et ainsi de suite. Le champ facultatif `lieux_divergence`
associe un ou plusieurs points géographiques à un scénario ; le générateur
les affiche dans la fiche, avec un lien vers OpenStreetMap.

Les personnages décisifs peuvent également être indiqués et sont alors affichés
dans la fiche :

```yaml
entites:
  personnages:
    - "Vercingétorix"
    - "Jules César"
```

Pour remettre automatiquement la numérotation des fiches existantes en ordre :

```powershell
uchronies-renumeroter
```

Pour ajouter une nouvelle uchronie, créez son dossier avec un numéro disponible, puis une `fiche.yaml` sur ce modèle :

```yaml
schema_version: 2
numero: "150"
slug: "titre-de-luchronie"
titre: "Titre de l’uchronie"
resume: >-
  La divergence et ses principales conséquences.
date_divergence: "2026"
precision_date: annee
source_idee: {type: originale, auteur: moi}
publication: {format: premisse, statut: a_developper, niveau_editorial: atelier}
classement: {classe: I, plausibilite: historique, echelle: francaise, dominantes: [politique]}
relations: {variantes: [], scenarios_apparentes: [], collections: []}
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
| `numero` | oui | chiffres | Numéro unique ; la centaine correspond à la classe. |
| `slug` | oui | minuscules et tirets | Identifiant éditorial, cible des relations et des collections. Les URL restent `<classe>-<numero>`. |
| `titre` | oui | texte | Titre affiché. |
| `resume` | oui | texte | Divergence et conséquence principale, en une ou deux phrases. |
| `date_divergence` | oui | `AAAA`, `AAAA-MM`, `AAAA-MM-JJ`, année négative | Alimente la frise, les filtres de période et la date affichée. |
| `precision_date` | oui | `annee`, `mois`, `jour` | Doit correspondre à la précision réelle de `date_divergence`. |
| `source_idee` | oui | bloc | Origine de l'idée. |
| `publication` | oui | bloc | Statut et niveau éditorial. |
| `classement` | oui | bloc | Classe et vocabulaires de filtre. |
| `relations` | oui | bloc | Liens vers d'autres fiches et collections. |
| `premisse_complete` | non | texte | Version développée de la prémisse ; à défaut, le site affiche `resume`. |
| `lieux_divergence` | non | liste de blocs | Points géographiques portés par la mappemonde. |
| `editorial` | non | bloc | Couche éditoriale ; obligatoire en `bibliotheque` et en `canon`. |
| `revision` | non | bloc | Diagnostic d'une fiche à reprendre. |
| `apport_original` | non | texte | Ce que la fiche ajoute à son inspiration. |
| `entites` | non | objet | Les `personnages` listés sont affichés dans la fiche ; les autres entités restent libres. |
| `jaquette` | non | objet libre | Réservé. Le site utilise le fichier `jaquette.png` ou `jaquette.webp` du dossier, pas ce champ. |

### Vocabulaires fermés

Toute valeur hors de ces listes fait échouer la validation.

| Champ | Valeurs admises |
| --- | --- |
| `precision_date` | `annee`, `mois`, `jour` |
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
| `publication` | `format`, `statut`, `niveau_editorial` (requis), `mise_en_avant`, `date_creation`, `date_revision` | `mise_en_avant` choisit la vedette du canon et la bande voisine. Les deux dates ordonnent « Dernières publications ». |
| `classement` | `classe` (requis), `periode`, `plausibilite`, `echelle`, `dominantes`, `tonalites` | `classe` est le chiffre romain de la classe ; `periode` est son libellé. |
| `editorial` | `question_centrale`, `singularite`, `conflit_structurant`, `motifs` | `question_centrale`, `singularite` et `motifs` deviennent requis en `bibliotheque` et en `canon` ; `conflit_structurant` reste facultatif partout. |
| `relations` | `variantes`, `scenarios_apparentes`, `collections` (les trois requis, éventuellement vides) | `variantes` est orienté ; `scenarios_apparentes` est réciproque ; `collections` doit refléter les collections qui citent la fiche. |
| `revision` | `categorie`, `priorites`, `problemes` | Diagnostic affiché par la page Atelier. |
| `lieux_divergence[]` | `nom`, `latitude`, `longitude` (requis), `commune`, `pays` | Latitude entre -90 et 90, longitude entre -180 et 180. |
| `entites.personnages` | liste de textes non vides | Personnages décisifs, affichés dans la ligne de faits de la fiche. |

### Règle conditionnelle

Une fiche en `bibliotheque` ou en `canon` doit porter un bloc `editorial`
comportant au moins `question_centrale`, `singularite` et `motifs`. L'atelier
reste au format minimal : c'est ce qui rend l'enrichissement soutenable sur
258 fiches.

## Couche éditoriale et fiches à reprendre

Le bloc `editorial` est facultatif pour l'atelier et obligatoire dès qu'une
fiche passe en `bibliotheque` ou en `canon` : elle doit alors déclarer
`question_centrale`, `singularite` et `motifs`. `conflit_structurant` reste
facultatif. La fiche affiche ces champs au-dessus du scénario, et chaque motif
renvoie vers son parcours.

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
code. Chaque motif y porte son titre affiché et la question qui ouvre sa page
de parcours ; un motif employé par une fiche mais absent de ce fichier fait
échouer `uchronies-verifier` et la génération.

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

## Collections éditoriales

Les collections sont déclarées dans `collections/*.yaml` et référencent les
slugs éditoriaux des fiches, sans modifier leurs URL historiques
`scenarios/<classe>-<numero>.html`. Une collection doit contenir au moins deux
membres, avec un ordre et un rôle :

```yaml
id: "exemple-de-cycle"
type: "diptyque"
titre: "Un cycle éditorial"
resume: "Deux scénarios qui se répondent."
question_centrale: "Quelle contradiction les relie ?"
presentation: "miroir"
niveau_editorial: "canon"
membres:
  - scenario: "premier-scenario"
    position: 1
    role: "Première réponse"
  - scenario: "second-scenario"
    position: 2
    role: "Réponse opposée"
```

Chaque membre doit aussi déclarer l'identifiant de la collection dans
`relations.collections`. Le contrat est disponible dans
[le schéma des collections](schemas/collection.schema.json), un brouillon JSON
Schema 2020-12 utilisable par les éditeurs et outils de validation.

`relations.variantes` est orienté : une variante désigne son scénario canonique,
sans lien de retour. `relations.scenarios_apparentes` est au contraire réciproque
et doit être déclaré dans les deux fiches.

La [première liste géolocalisée](lieux_divergence.md) recense les 55 scénarios
dont le lieu est explicite ou suffisamment déterminable ; elle sert de point
de départ à la future mappemonde.

Pour choisir un autre dossier de sortie :

```powershell
uchronies-generer --sortie mon_site
```

## Publication avec GitLab Pages

La pipeline GitLab est définie dans `.gitlab-ci.yml`. Elle vérifie le générateur à chaque push, puis publie le site sur GitLab Pages lors d'un push sur la branche par défaut.

Après le premier pipeline réussi, l'adresse de publication est disponible dans **Deploy > Pages** du projet GitLab.
