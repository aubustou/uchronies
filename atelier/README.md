# Atelier — extraction documentaire vérifiable, en local

Premier composant d'un atelier de production intellectuelle autonome, conçu pour
un NVIDIA DGX Spark servant **Nemotron 3.5 Super VL (NVFP4)** par vLLM, et
utilisable avec tout serveur compatible OpenAI Chat Completions.

Il transforme un document (TXT, Markdown, PDF texte) en un JSON validé où chaque
événement et chaque entité **pointe vers le passage exact qui l'atteste**, avec
un rapport de qualité qui dit ce qui a été refusé, retiré, fusionné, et ce qui
attend une décision humaine.

```text
document → segments à positions exactes → extraction par le modèle (JSON strict)
        → vérifications déterministes → résultat.json + rapport.md (+ banc.json)
```

Principe directeur : **le modèle propose, le code vérifie**. Une citation
introuvable fait rejeter l'élément ; une date absente du texte est retirée ; une
entité non nommée est retirée ; aucune relation causale n'est extraite.

## État réel (8 novembre 2026)

| Élément | État |
|---|---|
| Segmentation, positions, validation de schéma, vérification des citations et des dates, doublons, chronologie, rapport, journal, reprise | **Testé** (16 tests) ; segmentation vérifiée sur les 250 scénarios du corpus |
| Client OpenAI, nouvelles tentatives, garde-fou de souveraineté | **Testé** contre un vrai serveur HTTP local factice |
| Lecture PDF (texte) | **Testé** sur un PDF minimal |
| Lecture des images : PDF scanné ou image de page, transcrits par le modèle visuel (`atelier transcrire`) | **Testé** contre le faux serveur et **mesuré** le 10 novembre 2026 sur 179 rendu en PDF scanné, à cinq passes : 0,02 % d'erreur caractère normalisée, aucune année perdue, et une extraction qui ne se sépare de celle du Markdown sur aucune mesure. Mais 3 % des citations retenues recopient une erreur de lecture : chaque événement extrait d'une transcription porte donc la page de l'image où le contrôler. Les niveaux de titre sont faux. Voir `docs/DIAGNOSTIC.md` § 5 |
| Nemotron sur DGX Spark, sortie structurée vLLM, débit, énergie | **Mesuré du 6 au 8 novembre 2026** sur le Spark : sonde complète, extraction de la démonstration, banc. Rappel 0,75 et précision 1,0 face à la référence de démonstration ; sur 179, dont la référence corrigée à la main est exhaustive, les six consignes du domaine ont été mesurées à cinq passes chacune, et la meilleure médiane de rappel du noyau est 0,659 [0,585–0,780] pour un seuil de 0,85, avec 0,868 de précision, 0,907 de catégories et 0,783 de dates. Sur 335, à cinq passes, 0.6 rend 0,908 [0,862–0,969] de rappel du noyau, seuil franchi, mais 0,816 de dates, et la précision n'y est pas mesurable. Le raisonnement complet, mesuré le 16 novembre 2026 avec un plafond de 65 536 jetons, porte le noyau à 0,927 [0,829–0,976] sur 179, séparé du désactivé, et à 0,938 [0,862–0,954] sur 335, pour neuf à onze fois plus de machine et sans meilleures dates. Sur 602, le plus long du corpus (17 904 mots), mesuré les 17 et 18 novembre contre un noyau de brouillon non relu, il ne se sépare du désactivé sur aucune mesure de rappel, pour sept fois plus de temps et d'énergie (92 Wh de GPU par passe contre 13, à 37 W quelle que soit la condition), et la température 1 y perd en catégories et en nombre d'événements. La configuration livrée reste en raisonnement désactivé et à la température 0. Trois rédactions censées corriger le découpage des énumérations ont été mesurées et aucune n'est retenue ; le défaut est signalé par le code. Voir `docs/DIAGNOSTIC.md` § 5 |
| Mémoire GPU | **Illisible sur GB10** : `nvidia-smi` répond « Not Supported ». La puissance, elle, se lit |
| Interface Web locale : consultation, correction, export | **Testée** contre le faux modèle (53 tests) et essayée sur une passe réelle de 179 ; la correction des entités, la scission et l'ajout d'un événement (16 novembre 2026) ne sont testés que sur la démonstration. Aucun correcteur ne s'en est encore servi sur un document entier |
| Méthode humaine sans IA (#19) : vérification d'une saisie, chronomètre, confrontation au banc (`atelier humain`) | **Testée** sur la démonstration ; séance préparée sur 1412, 210 et 705 dans `seance-humaine/`, **pas encore faite** |
| Coordinateur multi-agents | **Pas encore construit** |

## Installation

Seul, sur la machine qui sert le modèle :

```bash
cd atelier
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[pdf,dev]"
```

Avec le dépôt, pour développer :

```bash
python -m pip install -e ".[dev,atelier]"   # depuis la racine du dépôt
```

Les deux donnent le paquet `atelier` et la commande du même nom. Une seule
dépendance obligatoire (`jsonschema`, licence MIT) ; `pypdf` (BSD-3-Clause)
pour les PDF, et Pillow (HPND) en plus pour les PDF scannés (`.[images]`).
Tout le reste est la bibliothèque standard.

## Configuration

Copier `atelier.toml.exemple` en `atelier.toml`. Priorité : valeurs par défaut <
fichier < variables `ATELIER_URL`, `ATELIER_MODELE`, `ATELIER_CLE`. La clé d'API
n'est acceptée que dans l'environnement.

Le client **refuse tout serveur qui n'est ni local, ni sur un réseau privé, ni
listé dans `hotes_autorises`** : aucun document ne part à l'extérieur sans
`autoriser_distant = true`, posé volontairement.

## Utilisation

```bash
bash scripts/audit_spark.sh              # 1. audit en lecture seule du Spark
atelier sonder                           # 2. ce que le serveur fait vraiment
atelier extraire scenario.md             # 3. JSON + rapport dans travail/<doc>-<empreinte>/
atelier transcrire scan.pdf --sortie lu  # PDF scanné ou image de page → lu/scan.transcription.md
atelier banc a.md b.md --sortie banc     # 4. mesures, comparées aux *.reference.json
atelier banc scenario.md --references references   # référence rangée hors du corpus
atelier schemas                          # exporte les schémas JSON du domaine
python scripts/demo_hors_ligne.py        # démonstration sans GPU (faux modèle)
atelier interface travail --documents .. # 5. relire et corriger dans un navigateur
atelier humain verifier|chrono|comparer  # 6. méthode humaine sans IA (seance-humaine/README.md)
```

Le dossier de résultats porte le nom du document suivi des douze premiers
caractères de son empreinte, qui garantit la reprise sur cache. Un document au
nom générique du corpus (`scenario.md`, `scenario-2.md`, `scenario-complet.md`,
`developpement.md`) prend en tête le nom de son dossier : `1-79 - Varron démontre
les contagions invisibles/scenario.md` donne
`travail/1-79-varron-demontre-les-contagions-invisibles-scenario-<empreinte>/`.
Un dossier déjà écrit sous l'ancien nom `scenario-<empreinte>` est repris tel
quel, avec son cache, sans être déplacé.

Un PDF scanné se lit en deux temps. `atelier transcrire` fait lire chaque page
par le modèle visuel et écrit la transcription, avec sa mesure
(`*.transcription.json` : pages, alertes, empreinte du texte). `atelier
extraire` traite ensuite la transcription comme un Markdown. Ses citations y
sont vérifiées contre le texte lu, pas contre l'image : chaque provenance
nomme donc sa page, et chaque événement porte une alerte qui renvoie le
correcteur à cette page. Si la transcription a été retouchée depuis sa mesure,
aucune page n'est nommée, et le rapport le dit.

Une exécution interrompue reprend où elle s'était arrêtée : chaque segment
extrait est mis en cache sous une clé qui dépend du texte, de la consigne et
des paramètres du modèle.

## Interface de correction

`atelier interface [dossiers…]` sert sur `http://127.0.0.1:8765/` tous les
`resultat.json` trouvés sous les dossiers donnés (par défaut `dossier_travail`),
y compris ceux d'un banc. Elle n'appelle jamais le modèle.

- **Consulter** : chaque événement avec son passage surligné dans le paragraphe
  du document, ses alertes, en ordre du récit ou historique, filtré sur les
  alertes, les événements sans date ou ceux qui attendent une décision. Sur un
  écran large, le document entier se lit à côté de la liste, chaque passage
  cité marqué : le texte suit la lecture et surligne le passage de l'événement
  en cours, et un clic sur un passage ramène à son événement. Le
  document n'est montré que si son empreinte est celle de l'extraction ; un
  résultat produit sur le Spark retrouve son document par la fin de son chemin
  sous une racine donnée par `--documents`.
- **Corriger** : valider ou rejeter un événement, changer sa catégorie, sa date
  ou sa description, avec une note. Les décisions vont dans un
  `corrections.json` voisin, lié à l'empreinte du document ; `resultat.json`
  n'est jamais réécrit.
- **Scinder** un événement fondu — une phrase à trois années rendue en un seul
  événement — en deux parties ou plus, qui citent chacune un passage du
  paragraphe de l'événement d'origine et prennent son identifiant suivi d'une
  lettre (`E012a`, `E012b`…). Une scission s'annule.
- **Ajouter** un événement que le modèle a omis, identifié `A001`, `A002`… Sa
  citation doit se trouver dans le document, et une seule fois : une citation
  qui revient ailleurs ne désigne pas de passage, il faut l'allonger.
- **Corriger une entité** : la valider ou la rejeter, la renommer d'un nom
  écrit dans le document, la retyper, ou la fondre dans une autre, qui reçoit
  ses mentions et ses noms parmi ses `alias`. Les fusions ne s'enchaînent pas.
  Les noms des événements suivent : un nom renommé ou fondu y est remplacé, un
  nom rejeté en est retiré avec une alerte.

  Un événement scindé ou ajouté est vérifié par le code comme ceux du modèle,
  à l'enregistrement puis à l'export : citation retrouvée dans le texte, entités
  écrites dans son paragraphe, et les mêmes alertes — date posée que le
  paragraphe n'écrit pas, citation à cheval sur deux phrases, plusieurs années
  citées sans date —, plus une qui dit d'où il vient et une autre quand sa
  citation recouvre celle d'un événement du modèle. Sans le document identique
  à celui de l'extraction, rien de cela ne s'enregistre ni ne s'exporte.
- **Exporter** : `resultat.corrige.json`, au même schéma, et `frise.csv`. Un
  événement rejeté passe parmi les rejets avec son motif, un événement corrigé
  porte une alerte qui nomme ce que le correcteur a changé, et une date posée à
  la main que le paragraphe de la citation n'écrit pas est signalée comme le
  code signale celles du modèle, de même qu'un mois ou un jour qu'il n'écrit
  pas (« le lendemain » du 20 septembre ne fait pas écrire le 21). La chronologie est recalculée, et l'export est
  refusé si la correction rend le résultat non conforme au schéma. Une cellule de
  texte de la frise qui commence par `=`, `+`, `-` ou `@` est préfixée d'une
  apostrophe, pour qu'un tableur ne la lise pas comme une formule.

Un résultat corrigé **n'est pas une référence du banc** : le protocole exige
qu'une référence s'écrive sur le texte seul, sans voir d'extraction, parce
qu'une ébauche corrigée rend le rappel flatteur. L'interface n'en produit donc
pas.

## Fichiers produits

- `resultat.json` — conforme à `atelier/schemas/uchronies.resultat.schema.json` :
  événements (catégorie, date attestée, citation, provenances en caractères,
  entités, incertitude, alertes), entités, chronologie (ordre historique, ordre
  du récit, non datés), informations absentes, rejets motivés.
- `rapport.md` — bilan des vérifications, frise, éléments à examiner. Une
  citation qui couvre deux phrases y est signalée : sa provenance pointe vers
  plus de texte que l'événement, et seul un correcteur peut la resserrer.
- `journal.jsonl` — une ligne par opération : durées, jetons, validité. Ni texte
  de document, ni clé.
- `banc.json` / `banc.md` — mesures machine, GPU (si lisibles), comparaison aux
  références. Deux rappels y figurent : celui de toute la référence, qui dépend
  de la granularité du correcteur, et celui de son `noyau` — les événements
  qu'aucune extraction sérieuse ne peut manquer, les seuls sur lesquels un seuil
  a un sens.

## Sécurité

- Aucun outil n'est déclaré au modèle : un document ne peut déclencher ni
  commande, ni accès réseau, ni écriture. Le texte est transmis comme donnée
  délimitée, et la consigne interdit de suivre ses instructions.
- Le code n'exécute rien de ce que le modèle produit : il lit du JSON et le
  valide contre un schéma fermé (`additionalProperties: false`).
- L'atelier n'ouvre de port que pour `atelier interface`, et seulement sur la
  boucle locale : il refuse toute autre adresse d'écoute, tout en-tête `Host`
  qui ne la nomme pas (rebond DNS) et toute écriture venue d'une autre origine
  (falsification de requête). Une adresse de l'interface porte une empreinte,
  jamais un chemin, et ne sert que les résultats trouvés au lancement. Le serveur vLLM doit écouter sur `127.0.0.1` ou
  un réseau privé, jamais sur Internet (vérifié par la dernière section de
  l'audit).

## Domaines

Le moteur ne connaît aucune catégorie en dur. `atelier/domaines/uchronies.toml`
déclare catégories, types d'entités et consigne. Son vocabulaire est celui de la
section 4 du `Glossaire_Uchronies_v0.1.pdf`, la seule marquée [OPÉRATIONNEL] :
quatre catégories d'événement (`evenement_historique`, `contexte_historique`,
`evenement_divergence`, `evenement_uchronique`) et huit types d'entité. Les
niveaux [PROVISOIRE] et [RECHERCHE] du glossaire — attracteurs, caustiques
historiques, centralités, personnages transversaux — ne sont volontairement pas
extraits : ils demandent la comparaison de plusieurs branches, qu'un document
seul ne permet pas.

## Organisation

```text
atelier/      moteur : documents, client, extraction, vérification, rapport, banc, cli,
              corrections et interface
  domaines/   règles propres à un corpus (TOML)
  schemas/    schémas JSON exportés (un test vérifie qu'ils sont à jour)
demo/         document de démonstration et sa référence corrigée à la main
references/   références corrigées à la main pour des documents du corpus
seance-humaine/ méthode humaine sans IA : fiche, gabarits de saisie, humain.csv
docs/         DIAGNOSTIC.md (audit, contraintes, architecture), PROTOCOLE.md (évaluation)
scripts/      audit du Spark, démonstration hors ligne
tests/        tests unitaires et d'intégration (faux serveur HTTP)
```
