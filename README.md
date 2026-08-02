# Uchronies

Les uchronies sont classées dans `scenarios_par_classe`, un dossier par classe puis un dossier par scénario.

## Générer le site

Depuis ce dossier, lancez :

```powershell
python generer_site.py
```

Le site statique est créé dans `site_uchronies/index.html`. Ouvrez ce fichier dans un navigateur pour parcourir les résumés, rechercher une uchronie et générer puis copier un prompt à la demande.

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

Chaque scénario possède une `fiche.yaml` contenant les quatre champs requis
`numero`, `titre`, `resume` et `date_divergence`. Cette dernière accepte une
année ou une date ISO, par exemple `1789`, `1914-07-31` ou `-0052` pour 52 av.
J.-C. ; elle alimente la frise et les filtres du site. Deux champs facultatifs
sont également reconnus : `source_idee` (affichée dans la fiche, « moi » par
défaut) et `premisse_complete` (utilisée à la place du résumé pour le prompt
et la prémisse affichée). Chaque classe possède une centaine réservée et les
numéros sont donc uniques : la première utilise `100` à `199`, la deuxième
`200` à `299`, et ainsi de suite.

Pour remettre automatiquement la numérotation des fiches existantes en ordre :

```powershell
python renumerer_uchronies.py
```

Pour ajouter une nouvelle uchronie, créez son dossier avec un numéro disponible, puis une `fiche.yaml` sur ce modèle :

```yaml
numero: "150"
titre: "Titre de l’uchronie"
resume: "La divergence et ses principales conséquences."
date_divergence: "2026"
source_idee: "moi"
premisse_complete: "Une version détaillée, facultative, de la divergence."
```

Toutes les valeurs doivent être des chaînes JSON entre guillemets doubles. Les
deux derniers champs sont facultatifs.

Pour choisir un autre dossier de sortie :

```powershell
python generer_site.py --sortie mon_site
```

## Publication avec GitLab Pages

La pipeline GitLab est définie dans `.gitlab-ci.yml`. Elle vérifie le générateur à chaque push, puis publie le site sur GitLab Pages lors d'un push sur la branche par défaut.

Après le premier pipeline réussi, l'adresse de publication est disponible dans **Deploy > Pages** du projet GitLab.
