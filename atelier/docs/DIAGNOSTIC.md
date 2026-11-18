# Diagnostic technique — phase 1

Date : 6 novembre 2026. Ce document sépare strictement **ce qui a été vérifié**,
**ce qui est documenté par une source** et **ce qui reste à mesurer**.

## 1. Ce qui n'a pas pu être audité

| Élément | Situation | Étape bloquante |
|---|---|---|
| `atelier_uchronies_spark_v0.1.zip` | Déposé le 9 novembre 2026. | Confronté au code d'ici le 10 novembre 2026 (§ 5) : il ne tourne pas tel que livré. Sa lecture des images est reprise et mesurée le même jour, sans PyMuPDF (§ 5). |
| `Glossaire_Uchronies_v0.1.pdf` | Déposé le 6 novembre 2026. | `domaines/uchronies.toml` suit sa section 4 depuis la version 0.2 du domaine. |
| Licence OpenMDW-1.1 | Lue le 16 novembre 2026 (fin du § 2). | Aucune obligation pour l'usage du projet : servir le modèle, extraire, publier résultats et bancs. Restent une obligation en cas de redistribution du modèle, une clause de résiliation, les droits des tiers à notre charge et des « conditions de service » NVIDIA citées sans texte. |

Le Spark, lui, a été audité depuis : l'audit et les mesures réelles sont au
§ 5. Les sections 2 à 4 restent telles qu'elles ont été écrites avant, pour
qu'on puisse voir où la prévision s'est trompée.

## 2. Ce que documente la fiche du modèle

Source : fiche Hugging Face `nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4`,
lue intégralement le 6 novembre 2026 (version v1.0 NVFP4 GA).

- 120 milliards de paramètres, dont 12 milliards actifs ; hybride Mamba-2,
  Transformer et MoE (512 experts routés), encodeur visuel C-RADIO.
- Contexte jusqu'à 1 M de jetons, partagé entre l'entrée et la sortie ; chaque
  recette de déploiement peut le réduire pour tenir en mémoire.
- Entrées : texte, images (RGB, JPEG ou PNG) et vidéo. **Sur DGX Spark avec vLLM,
  le tableau de déploiement indique texte et image, sans vidéo.**
- Raisonnement réglable par le gabarit de conversation : `enable_thinking`, et
  `medium_effort` pour l'effort moyen. Le raisonnement et la réponse partagent
  `max_tokens`.
- Échantillonnage recommandé : température 1.0 et top_p 0.95 pour le texte ;
  0.6 et 0.95 pour la vision.
- Recette vLLM « DGX Spark (GB10) only » : image `vllm/vllm-openai:v0.32.0` (ou une
  nightly précise), `--max-num-seqs 1`, `--gpu-memory-utilization 0.75`, un
  brouillon spéculatif LiLiCorr (modèle séparé), parseur d'outils
  `qwen3_coder`, parseur de raisonnement `nemotron_v3`, nom servi
  `nemotron-3.5-super-vl`, port 8000. La fiche présente aussi des recettes
  SGLang et TensorRT-LLM pour le Spark ; celle de TensorRT-LLM limite
  `max_seq_len` à 131 072 jetons.
- Licence : OpenMDW-1.1. Ce sont des poids ouverts ; la fiche indique un usage
  commercial ou non commercial possible, ~~mais la licence elle-même reste à lire
  (voir § 1)~~ — lue le 16 novembre 2026, voir la fin de cette section.

**Incohérences relevées dans la fiche** : le tableau de déploiement annonce
pour le Spark un MTP à 5 jetons de brouillon, alors que la recette vLLM du
Spark utilise LiLiCorr avec 7 jetons spéculatifs. De plus, le titre
« 1× DGX Spark » de la section vLLM précède une commande `sglang serve`. Il
faudra donc tester la recette plutôt que la recopier.

### La licence OpenMDW-1.1, lue le 16 novembre 2026

Source : le texte publié sur `https://openmdw.ai/license/1-1/`, comparé mot pour
mot à la copie du dépôt `github.com/OpenMDW/OpenMDW`, fichier
`1.1/LICENSE.OpenMDW-1.1` (ajouté le 19 mai 2026, SHA-256
`2ab44b68365473c112f5092211a38f231cb23e50de68b75a13369adbd76a74df`) ;
les deux ne diffèrent que par les guillemets typographiques du site. La FAQ du même dépôt (`1.1/FAQ-1.1.md`) a servi à
vérifier la lecture. Les deux dépôts Hugging Face servis sur le Spark — le
modèle NVFP4 et son brouillon spéculatif LiLiCorr — déclarent tous deux
`openmdw-1.1` comme « conditions de téléchargement qui font foi », sans accès
conditionnel ni conditions supplémentaires, et aucun des deux ne contient de
fichier de licence. Depuis le poste Windows, l'échec ne venait pas du site :
`curl` bute sur la vérification de révocation du certificat
(`CRYPT_E_REVOCATION_OFFLINE`), et `--ssl-no-revoke` suffit à le lire.

Le texte tient en sept paragraphes, sur le modèle de la licence MIT. Il porte
sur les « Model Materials » : le modèle (architecture et paramètres) et tout ce
qui est fourni avec lui, données, documentation et logiciel compris — donc
aussi le gabarit de conversation et le code de modélisation du dépôt.

Ce qu'il permet :

- utiliser, copier, modifier, publier, distribuer, vendre les Model Materials
  « sans restriction », gratuitement, au titre du droit d'auteur, des brevets,
  du droit des bases de données et du secret des affaires. Il n'y a ni
  politique d'usage acceptable, ni domaine d'usage interdit, ni distinction
  commerciale, ni seuil d'utilisateurs ;
- **tout faire des sorties** : le texte déclare n'imposer aucune restriction ni
  obligation sur l'usage, la modification ou le partage de ce que le modèle
  produit. La FAQ le confirme (question 7), sous la seule réserve de la loi
  applicable.

Ce qu'il exige ou retire :

- **en cas de distribution** de tout ou partie des Model Materials : joindre une
  copie de la licence et conserver les avis de droit d'auteur et d'origine qui
  s'y appliquent. Comme les dépôts Hugging Face ne fournissent pas le fichier,
  ce serait à nous de le joindre ;
- **clause de résiliation** : quiconque engage ou rejoint volontairement une
  action en justice soutenant que les Model Materials contrefont un brevet ou un
  droit d'auteur perd tous les droits accordés, sauf riposte à une action
  intentée d'abord contre lui. La version 1.1 n'ajoute à la 1.0 que le droit
  d'auteur dans cette clause ;
- **aucune garantie**, exactitude comprise, et aucune responsabilité des
  fournisseurs ;
- **les droits des tiers restent à notre charge** : c'est à l'utilisateur seul
  de purger les droits d'autrui qui pourraient porter sur les Model Materials
  ou sur leur usage. Le texte ne promet donc pas que le modèle est libre de
  droits ; il dit que ce n'est pas l'affaire de ses fournisseurs.

Le texte ne dit rien des marques : il n'accorde aucun droit sur les noms
NVIDIA ou Nemotron, que le diagnostic cite seulement pour désigner le modèle.

Ce que cela donne pour le projet :

- **L'usage actuel ne fait naître aucune obligation.** Servir le modèle sur le
  Spark et l'appeler pour extraire des documents est un usage, que la licence
  ne restreint pas. Il reste soumis à deux conditions qui ne sont pas des
  obligations d'usage : le projet perdrait tous ses droits s'il engageait une
  action en contrefaçon contre les Model Materials, et les droits des tiers
  sur le modèle ou son usage restent à sa charge (voir aussi la réserve sur
  les « conditions de service » ci-dessous).
- **Le dépôt ne redistribue rien du modèle.** Vérifié dans `atelier/` : le code
  ne connaît que le nom servi et la clé de requête `chat_template_kwargs`, sans
  poids, gabarit de conversation ni code de modélisation copiés. Aucune
  obligation de distribution ne s'applique donc aujourd'hui.
- **Publier un banc, des résultats, une frise ou des chiffres est libre** au
  regard de la licence : ce sont des sorties du modèle ou des mesures faites sur
  elles. Ce que l'issue #23 craignait — qu'un banc publié soit une publication
  soumise à conditions — ne se vérifie pas. Les droits sur les documents
  extraits restent ceux de leurs auteurs, et la licence n'y change rien.
  Pour un document texte, l'atelier vérifie que chaque citation se trouve dans
  la source, de sorte que le texte cité vient de l'entrée et non de la mémoire
  du modèle. Pour un document lu en images, la vérification porte sur la
  transcription, pas sur la source : 3,3 % [2,4–6,6] des événements retenus
  y citent un texte qui n'est pas celui du document (§ 5, lecture des images).
- **Si un jour le projet distribue une part du modèle** — une image Docker avec
  les poids, une copie du gabarit de conversation, un modèle affiné — il devra
  y joindre `LICENSE.OpenMDW-1.1` et les avis d'origine.

Ce que cette lecture ne règle pas : ce n'est pas un avis juridique, et elle ne
dit rien des données d'entraînement, que la fiche décrit et dont la clause sur
les droits des tiers laisse le risque à l'utilisateur. La fiche mentionne aussi,
dans sa section sur l'IA de confiance, des « conditions de service » de NVIDIA
sans lien ni texte ; aucune autre condition que la licence n'est désignée comme
faisant foi.

## 3. Contraintes qui en découlent (à confirmer par mesure)

1. **Une seule séquence à la fois.** La recette vLLM du Spark fixe
   `--max-num-seqs 1`. Plusieurs « agents » ne travaillent donc pas en parallèle :
   ils se succèdent. Le gain d'une architecture multi-agents ne pourra venir que
   de la qualité (division du travail, vérification), jamais du débit. Le
   coordinateur doit être une file séquentielle, pas un essaim.
2. **Mémoire partagée.** Avec `gpu-memory-utilization 0.75` sur 128 Go unifiés,
   vLLM réserve environ 96 Go. Il reste de l'ordre de 32 Go pour le système,
   l'atelier, l'index et tout autre modèle. Un second modèle résident (de
   plongements vectoriels, par exemple) entre en concurrence directe avec le
   cache du premier. D'où le choix suivant : pour la recherche dans le corpus
   local, commencer par un index plein texte (SQLite FTS5, inclus dans Python),
   et ne passer aux vecteurs que si le banc le justifie.
3. **Contexte utile.** Les segments font environ 6 000 caractères (médiane
   mesurée sur le corpus : 5 850), soit autour de 2 000 jetons. C'est loin de
   toute limite : la longueur de contexte n'est pas un problème pour
   l'extraction par segment. Elle le deviendra pour la synthèse d'un document
   entier (scénarios jusqu'à 1 700 lignes). Il faudra relever le `max-model-len`
   réellement accepté par la recette.
4. **Sortie structurée.** vLLM sait contraindre la sortie par schéma JSON.
   Que cela fonctionne avec ce modèle, ce parseur de raisonnement et cette image
   ARM64 n'est pas garanti : `atelier sonder` le teste. En attendant,
   `sortie_structuree = false`, et l'atelier valide lui-même chaque réponse,
   avec nouvelle tentative en cas d'échec.
5. **Énergie.** `power.draw` de `nvidia-smi` sur le GB10 n'est pas vérifié. Même
   lisible, il ne couvrirait que le GPU. Une mesure honnête de la consommation
   demande un wattmètre à la prise. En son absence, le banc écrit `null`.
6. **PDF.** Un PDF texte se lit avec pypdf. Un PDF scanné n'a pas de texte :
   il faudra passer les pages en image au modèle (pris en charge sur le
   Spark selon la fiche, non testé), ce qui fait perdre les positions exactes en
   caractères.

## 4. Mesures faites ici, sans GPU

| Mesure | Résultat |
|---|---|
| Segmentation des 250 `scenario*.md` du corpus | 2 625 segments, 0 erreur de position, 100 % du texte non blanc couvert, 6,6 s |
| Segments par scénario | médiane 10, maximum 20 |
| Tests unitaires et d'intégration | 16 réussis |
| Pipeline complet contre un serveur HTTP factice (démo Valmy) | 9 événements proposés, 1 citation inventée rejetée, 1 date inventée retirée, 1 entité non nommée retirée, 1 doublon fusionné, 1 réponse illisible rattrapée ; rappel 0,875 et précision 1,0 face à la référence |

Ces chiffres valident la **mécanique**. Ils ne disent rien de la qualité de
Nemotron, puisque le « modèle » était une fonction déterministe.

## 5. Mesures faites sur le Spark (6 novembre 2026)

Machine : `NVIDIA_DGX_Spark`, GB10, aarch64, 20 cœurs, 121 Gio de mémoire
unifiée, pilote 580.178.04, CUDA 13.0. Audit par `scripts/audit_spark.sh`.

Le serveur tournait déjà depuis douze jours, et **sa recette n'est pas celle de
la fiche du modèle** : `--max-num-seqs 2` au lieu de 1, décodage spéculatif
`dflash` à 7 jetons avec le brouillon LiLiCorr, `--mamba-backend flashinfer`,
`--block-size 64`, vLLM `0.32.0rc1.dev190`. Nom servi `nemotron-3.5-super-vl`,
sur `127.0.0.1:8000`.

| Question ouverte | Réponse mesurée |
|---|---|
| `max-model-len` réellement accepté (§ 3.3) | **1 048 576 jetons**, soit le contexte entier de la fiche. Il n'est pas réduit par la recette. |
| Sortie structurée (§ 3.4) | **Fonctionne.** `atelier sonder` obtient un JSON conforme au schéma demandé en 0,8 s. `sortie_structuree = true` est désormais le défaut de l'exemple. |
| `power.draw` sur GB10 (§ 3.5) | **Lisible** : 35,8 W en moyenne sur l'extraction, 0,227 Wh, utilisation GPU 96 %. Cela ne couvre toujours que le GPU : pour la machine entière, il faut un wattmètre. |
| Mémoire GPU | **Illisible** : `nvidia-smi` répond « Not Supported » pour la mémoire sur ce GPU. Le banc écrit `null`, sans estimation. |
| Mémoire restante (§ 3.2) | 9 Gio disponibles sur 121 Gio, le serveur occupant le reste. L'estimation de 32 Gio libres était optimiste : un second modèle résident est hors de question tel quel. |
| Débit | 22,5 jetons/s en texte libre (sonde, 544 jetons) ; **69 jetons/s** sur l'extraction sous schéma JSON (1 717 jetons en 24,8 s). L'écart est probablement dû au décodage spéculatif, dont les propositions passent mieux sur une sortie contrainte — à confirmer en désactivant `dflash`. |

Extraction réelle du document de démonstration (17 lignes, 1 segment, 1 323
jetons en entrée, raisonnement désactivé, température 0, graine 0) :

| Mesure | Résultat |
|---|---|
| Durée | 24,8 s pour un appel |
| Événements | 7 proposés, 0 rejeté, 1 doublon fusionné, **6 retenus** |
| Entités | 14 proposées, 1 rejetée faute de citation retrouvée |
| Dates retirées faute d'attestation | 0 ; les trois dates relatives (« le lendemain », « au printemps suivant », « dans la nuit ») ont bien été laissées sans date, avec l'incertitude déclarée |
| Face à la référence corrigée à la main | rappel **0,75**, précision **1,0**, catégories **1,0**, dates **1,0** |

Les deux événements de la référence non appariés, que le banc nomme désormais :

1. « est jugé puis acquitté » — **omission réelle** : le procès de Kellermann,
   dernière phrase du document, n'a pas été extrait du tout.
2. « Brunswick, prudent, ne poursuit pas avant le surlendemain » — **artefact de
   mesure** : le modèle l'a fondu dans l'événement de divergence, et
   l'appariement étant un contre un, la seconde référence ne trouve plus de
   candidat libre. En créditant la fusion, le rappel serait de 0,875, soit celui
   du faux modèle.

C'est à retenir pour le protocole : sous le seuil de 0,85 fixé à l'avance, une
part de l'écart vient de la granularité de la référence, pas du modèle. Les
références des dix scénarios devront fixer une règle explicite — un événement
par proposition, ou par phrase.

**Deux scénarios du corpus.** Premier contact avec du vrai texte. Ils n'ont pas
de référence corrigée à la main, donc ni rappel ni précision : ce qui est mesuré
ici, c'est la tenue du pipeline.

| | 179 Varron | 335 Henri IV |
|---|---|---|
| Texte | 3 969 mots, 5 segments | 8 848 mots, 10 segments |
| Durée | 3 min 44 | 5 min 13 |
| Jetons | 11 355 en entrée, 15 516 en sortie | 23 709 et 21 829 |
| Débit en sortie | 69,5 jetons/s | 69,9 jetons/s |
| Nouvelles tentatives, segments perdus | 0 et 0 | 0 et 0 |
| Événements | 63 proposés, 2 rejetés, 1 doublon fusionné, 60 retenus | 100 proposés, 1 rejeté, 0 doublon, 99 retenus |
| Entités | 57 proposées, 3 rejetées, 47 distinctes | 85 proposées, 3 rejetées, 59 distinctes |
| Dates retirées, contradictions | 0 et 0 | 0 et 0 |
| Événements datés | 11 sur 60 | 63 sur 99 |

Le débit en sortie est stable à 69 jetons/s sur les trois documents, la
démonstration comprise : c'est la mesure la plus solide de cette série.

Les rejets sont instructifs. Le modèle s'est fait prendre trois fois à
paraphraser au lieu de citer — « Varron transforme son intuition en série
comparative… », absent du texte — et six fois à nommer une entité que le segment
ne nomme pas : « institutions municipales », « Empire d'Occident ». Sur 163
événements proposés, 3 rejets, soit 1,8 %, et aucun segment perdu.

Aucune citation ne chevauche celle d'un autre événement, sur les 159 retenus. La
répétition apparente — 179 atteste deux fois la composition du *De re rustica* —
vient du texte, qui le dit à deux endroits ; la fusion par chevauchement ne les
confond pas, à raison.

Deux défauts apparaissent, chiffrés. 179 ne rend **aucun** événement de catégorie
`divergence` alors que son chapitre I l'annonce par un titre : la segmentation au
caractère ignore les titres, et le modèle ne sait pas dans quel chapitre il lit
(issue #26). Et `indetermine` recueille des raisonnements qui ne sont pas des
faits datables — 6 sur 60, 3 sur 99 (issue #27).

**Le chapitre donné au modèle, et ce que cela change.** La segmentation ne
retenait que le dernier titre rencontré, quel que soit son niveau : sur les
2 719 segments du corpus, 2 260 annonçaient un sous-titre à la place du chapitre
qui les contient, et 199 seulement nommaient un chapitre. Depuis la pile de
titres par niveau, 2 708 en nomment un.

Trois passes sur les deux mêmes scénarios — une avant la correction, deux après —
donnent ceci :

| 179 Varron | avant | après 1 | après 2 |
|---|---|---|---|
| Événements | 60 | 54 | 50 |
| dont `divergence` | **0** | **1** | **2** |
| dont `indetermine` | 6 | 0 | 4 |
| Événements datés | 11 | 12 | 14 |

| 335 Henri IV | avant | après 1 | après 2 |
|---|---|---|---|
| Événements | 99 | 85 | 115 |
| dont `divergence` | 2 | 2 | 3 |
| dont `indetermine` | 3 | 10 | 15 |
| Événements datés | 63 | 54 | 45 |

La leçon n'est pas celle qu'on attendait. **L'écart entre deux passes identiques
dépasse l'effet de la correction** : sur 335, deux exécutions de la même version
rendent 85 et 115 événements, un écart de 35 %, quand l'avant et l'après n'en
séparent que 14. Sur 179, l'écart entre les deux passes vaut 4 événements, le
delta 6. Une passe par condition ne mesure donc rien.

Un seul signal survit : 179 ne rendait **aucun** événement de divergence et en
rend 1 puis 2 après la correction, dans les deux passes. C'est faible, mais c'est
cohérent avec le mécanisme — son chapitre I nomme le point de divergence, et le
segment concerné l'annonce désormais.

**La cause soupçonnée a été écartée par la mesure.** La ligne de commande vLLM
comportait `--enable-mamba-cache-stochastic-rounding` et
`--mamba-cache-philox-rounds 5` — un arrondi aléatoire du cache Mamba —, un lot
variable (`--max-num-seqs 2`) et le décodage spéculatif `dflash`. Le serveur a
donc été relancé sans aucune de ces cinq options, `--max-num-seqs` à 1, tout le
reste identique : douze minutes d'interruption de service, chargement compris,
le changement de configuration invalidant le cache de compilation.

| | 179, passe 1 | 179, passe 2 | 335, passe 1 |
|---|---|---|---|
| Événements | 44 | 53 | 146 |
| dont `divergence` | 2 | 2 | 1 |
| dont `indetermine` | 3 | 3 | 29 |
| Événements datés | 13 | 13 | 63 |
| Entités | 47 | 52 | 60 |
| Temps réel | 624 s | 745 s | 1 605 s |

**La variabilité persiste intacte.** Deux passes strictement identiques —
température 0, `top_p` 1, graine 0, lot de 1, sans arrondi aléatoire ni
spéculatif — séparent 44 et 53 événements sur 179, soit 20 % : davantage que les
8 % que donnait la recette d'origine sur le même scénario. Et le prix est lourd :
3,2 fois plus lent sur 179, 5,3 fois sur 335 (303 s puis 1 605 s). La quatrième
passe a été interrompue pour cette raison, le verdict étant acquis dès la
deuxième ; le conteneur d'origine a été remis en service.

Les suspects qui restent sont structurels et non optionnels :
`--enable-mamba-shared-prefix-checkpoint`, le cache SSM en `float16`, et surtout
le cache de préfixes (`--block-size 64`, `--prefix-match-unit 64`), qui fait
dépendre les sommes partielles d'une requête de ce que le cache contient déjà.
Aucun ne se retire sans perdre ce qui rend ce modèle utilisable sur cette
machine.

**Conséquence : le protocole ne peut pas supposer le déterminisme.** Ses seuils
(rappel ≥ 0,85) se compareraient à une mesure dont la dispersion propre est du
même ordre que les écarts à démontrer. Il faut donc n passes par condition et un
intervalle publié au lieu d'un chiffre, avec le nombre de passes fixé d'après la
dispersion observée ici — ce qui multiplie d'autant le coût de toute comparaison
de réglages, raisonnement activé ou taille de segment comprise.

**Reproductibilité.** Deux passes identiques (température 0, graine 0) donnent
les **mêmes six événements**, aux mêmes dates et catégories, mais **8 entités
dans l'une et 13 dans l'autre**, et 1 616 contre 1 717 jetons en sortie. Le
serveur n'est donc pas déterministe — et les mesures ci-dessus écartent le lot
variable comme le décodage spéculatif — mais cette variabilité ne touchait pas, sur ce document d'un seul segment, la partie
du résultat qui compte le plus. Les deux scénarios du corpus ci-dessus montrent
qu'elle atteint les événements dès qu'un document fait dix segments.

**Vocabulaire du glossaire.** Le domaine 0.2, aligné sur la section 4 du
glossaire, a été passé au banc sur le document de démonstration : mêmes mesures
qu'avec le vocabulaire provisoire — rappel 0,75, précision 1,0, catégories 1,0,
dates 1,0 — et les six événements retenus portent les noms du glossaire, les deux
repères d'avant la divergence étant classés `evenement_historique` comme dans la
référence. Les deux types d'entité nouveaux ont servi : `etat` pour la Prusse, à
juste titre, et `oeuvre` pour « la paix de Tours », à tort — un traité est une
institution. La définition a été resserrée en conséquence et la confusion n'est
pas revenue à la passe suivante, ce qu'une passe par condition ne suffit pas à
attribuer. `contexte_historique` n'a aucune occurrence : ce document n'en
contient pas, et la frontière avec `evenement_historique` — la seule que ce
domaine ait dû trancher au-delà du glossaire — reste donc non mesurée.

**Ce que la consigne resserrée change sur le corpus.** Deux passes de plus sur
179 et 335, domaine 0.2, serveur d'origine — donc comparables aux deux passes du
vocabulaire provisoire faites sur le même serveur :

| | provisoire 1 | provisoire 2 | glossaire 1 | glossaire 2 |
|---|---|---|---|---|
| 179 Varron | 54 | 50 | 30 | 24 |
| 335 Henri IV | 85 | 115 | 63 | 62 |

Trois résultats, dont un inattendu.

D'abord, **les non-événements ont disparu**. Les trois énoncés que `indetermine`
recueillait sur 179 — « certaines dysenteries sont vraisemblablement mieux
limitées », « les grandes épidémies continuent de frapper », « un cellier propre
peut réduire des pertes » — étaient identiques dans les deux passes du
vocabulaire provisoire et ne reparaissent dans aucune des deux nouvelles. Ils ne
sont pas allés dans `manques` : ils ne sont plus relevés du tout, ce que la
consigne autorise. Sur les 24 événements de la seconde passe, un seul reste
discutable, et d'une autre nature : une manière d'écrire prêtée à Varron, classée
`evenement_historique`.

Ensuite, **`contexte_historique` sert**, 2 fois sur 179 et 2 puis 4 fois sur 335,
et pour l'usage visé : sur 179 il attrape « la République est prise entre les
arrangements d'Octave, de Marc Antoine et de Lépide », un rappel fait de côté
pour situer la divergence. La frontière avec `evenement_historique` tient donc
sur ces deux documents, sans qu'une référence corrigée permette encore de dire
qu'elle tient juste.

Enfin l'inattendu : **la dispersion entre deux passes s'est effondrée sur 335**,
de 85 contre 115 — 35 % — à 63 contre 62, soit 1,6 %. Le serveur n'a pas changé ;
seule la consigne a changé. L'hypothèse la plus simple est qu'une bonne part de
la variabilité portait sur les énoncés limites, ceux qu'une définition lâche de
l'événement laissait entrer ou non selon le tirage. Sur 179, en revanche, l'écart
reste de 20 % (30 contre 24). Deux passes par scénario ne permettent pas d'en
faire une loi.

Restait à savoir si **les comptes tombés de moitié** étaient de la redondance
supprimée ou des faits perdus. La comparaison des provenances disait que 85 des
146 passages cités par une ancienne passe de 335 ne l'étaient plus, mais les
sondages montraient le fait souvent porté par un autre événement, ailleurs dans
le texte : l'acte de franchise de douze ans, cœur de la divergence, est bien là
dans les deux nouvelles passes, en `evenement_divergence`, là où l'ancienne passe
l'énonçait deux fois sous deux formes. La section suivante tranche, pour 179.

**Une référence corrigée à la main.** `references/179-varron.reference.json` est
écrite sur le texte seul de « 179 - Varron démontre les contagions invisibles »,
sans regarder aucune extraction : 94 événements attendus, dont 41 marqués
`noyau` — ceux qu'aucune extraction sérieuse ne peut manquer, c'est-à-dire les
événements réels datés, le point de divergence et les jalons nommés de la
branche. Ses règles sont dans son champ `note` : au plus un événement par phrase,
pour qu'un événement extrait ne puisse pas être réclamé par deux attendus ; une
date seulement là où le texte l'écrit. Un test refuse une citation qui ne se
retrouve plus mot pour mot dans le scénario. Le rappel d'ensemble dépend de la
granularité du correcteur et ne sert qu'à comparer deux conditions ; celui du
noyau se lit seul.

Les quatre passes du tableau précédent ayant tourné sur deux configurations de
serveur, deux passes de la consigne provisoire ont été refaites sur le serveur
d'aujourd'hui, pour que la comparaison ne porte plus que sur la consigne :

Ce tableau est celui de la journée, à deux passes par condition et sur deux
modes de décodage ; la série refaite à cinq passes, plus bas, le remplace et
corrige plusieurs de ses conclusions.

| condition | extraits | rappel | rappel noyau | précision | catégories | dates | couverture |
|---|---|---|---|---|---|---|---|
| 0.1 provisoire, passe 1 | 52 | 0,383 | 0,537 | 0,692 | 0,889 | 0,727 | 61 % |
| 0.1 provisoire, passe 2 | 61 | 0,489 | 0,659 | 0,754 | 0,848 | 0,643 | 68 % |
| 0.2 glossaire, passe 1 | 30 | 0,287 | 0,488 | 0,900 | 0,778 | 0,643 | 50 % |
| 0.2 glossaire, passe 2 | 24 | 0,234 | 0,439 | 0,917 | 0,727 | 0,750 | 41 % |
| 0.3 fait réel après, passe 1 | 38 | 0,287 | 0,512 | 0,711 | 0,815 | 0,833 | 59 % |
| 0.3 fait réel après, passe 2 | 33 | 0,330 | 0,585 | 0,939 | 0,839 | 0,667 | 52 % |
| 0.4 énumération, passe 1 | 43 | 0,404 | 0,634 | 0,884 | 0,868 | 0,706 | 52 % |
| 0.4 énumération, passe 2 | 42 | 0,394 | 0,610 | 0,881 | 0,892 | 0,750 | 55 % |
| 0.4, segments de 1 500 | 56 | 0,447 | 0,634 | 0,750 | 0,833 | 0,611 | 57 % |
| 0.5 changement d'état, passe 1 | 51 | 0,468 | 0,634 | 0,863 | 0,864 | 0,533 | 61 % |
| 0.5 changement d'état, passe 2 | 63 | 0,564 | 0,683 | 0,841 | 0,887 | 0,684 | 71 % |
| 0.6 garde-fou de date, passe 1 | 59 | 0,532 | 0,707 | 0,847 | 0,900 | 0,810 | 66 % |
| 0.6 garde-fou de date, passe 2 | 65 | 0,543 | 0,707 | 0,785 | 0,902 | 0,773 | 64 % |

La **couverture** est la part des 56 paragraphes de prose du document dont au
moins un passage est cité par un événement retenu. C'est la seule grandeur du
banc qui ne dépende pas de la granularité du correcteur : elle dit ce que
l'extraction a touché, sans rien savoir de ce qu'il fallait y trouver. Neuf
paragraphes ne sont touchés par aucune des treize passes, et la lecture les
donne raison : ce sont des pages de méthode, des appréciations et la note sur
les personnages inventés, que la référence n'attend pas non plus.

**Le resserrement a nettoyé la sortie, et le gain est réel.** La précision passe
de 0,72 à 0,91 en moyenne. Sur les quinze ou seize événements qu'une passe 0.1
extrait sans que la référence les réclame, onze ou douze sont exactement les
non-événements : « La branche ne permet pas de chiffrer une mortalité infantile
romaine alternative », « Certaines dysenteries sont vraisemblablement mieux
limitées », « Il n'existe pas de ministère romain de la santé », « En 476, la
France n'existe pas », « La prévention crée de nouveaux intermédiaires ». Les
deux ou trois autres sont une affaire de granularité : le modèle cite l'autre
moitié d'une phrase dont la référence retient la première. Sous la consigne 0.2
il ne reste que deux ou trois extraits non réclamés, dont un défaut stable dans
les deux passes : la négation « Le *De re rustica* … ne reçoit pas … une
impossible seconde édition » relevée comme événement.

**Il a aussi coûté du rappel, et on peut dire exactement lequel.** Le rappel du
noyau tombe de 0,60 à 0,46 en moyenne. Mais sur les 19 événements du noyau que
les deux passes 0.2 manquent, 14 étaient déjà manqués par une passe 0.1 : la
perte imputable à la consigne est de **cinq** événements sur 41, et ils sont
d'une seule espèce, le processus collectif sans date :

- « Elles sont abrégées, commentées et parfois attribuées à tort à Vitruve »
- « Le sel, le vinaigre, l'air et le feu sont bientôt présentés comme des remèdes interchangeables »
- « Les guerres civiles, les ruptures de ravitaillement et les épidémies du IIIe siècle frappent les infrastructures »
- « Des marchés sont déplacés, des voyageurs retenus, des habitations fermées et des linges brûlés »
- « un praticien fictif, Cnésus, tient pour ses élèves une liste de précautions »

En excluant « une appréciation générale », la consigne a emporté avec elle la
transformation collective et graduelle, qui est pourtant un événement du corpus.
C'est corrigible sans rendre les non-événements : l'exclusion visait les réserves
de l'auteur et les raisonnements, pas les processus.

**Ce que ni l'une ni l'autre ne trouve, et qui pèse davantage.** Neuf événements
du noyau manquent dans les quatre passes. Le plus instructif est la phrase
« Galien arrive à Rome en 161, quitte la ville en 166, puis est rappelé auprès de
Marc Aurèle en 168. » Les quatre passes en tirent **un** événement, qui cite la
phrase entière et dont la date est `null` : ne pouvant choisir entre trois
années, le modèle n'en retient aucune. Trois nœuds datés de la frise en donnent
zéro. Le cache des segments montre que le modèle rend bien un seul événement :
ni la fusion ni la vérification n'y sont pour rien. C'est donc une affaire de
consigne, et le levier le plus rentable qui reste, sur le rappel comme sur les
dates — la suite le mesure.

**Les catégories, et un défaut de ma propre rédaction.** Les six désaccords de
catégorie des passes 0.2 sont identiques dans les deux passes et tous de la même
espèce : le livre VIII de Vitruve, Frontin *curator aquarum*, l'arrivée de Galien
à Rome, la Basileias de Basile de Césarée sont rangés en `evenement_uchronique`
alors qu'ils sont réels. Le modèle obéissait : la définition de
`evenement_historique` disait « un point daté de la frise, avant la divergence »,
et ces faits viennent après. D'où le domaine 0.3, qui dit qu'un fait réel reste
réel après la divergence.

**Ce que la correction 0.3 obtient, et ce qu'elle n'obtient pas.** Deux passes de
plus, même serveur. Elle gagne sur trois mesures et dans les deux passes : rappel
du noyau de 0,46 à 0,55 en moyenne, catégories de 0,75 à 0,83, dates de 0,70 à
0,75. Elle n'atteint pourtant pas sa cible : Vitruve, Frontin et la Basileias
restent classés `evenement_uchronique`. Ces faits réels sont cités dans des
chapitres qui racontent la branche, et le cadre du chapitre pèse apparemment plus
que la définition de la catégorie — ce n'est donc pas un défaut de rédaction, et
cela demande autre chose qu'une phrase de consigne. Son coût est ailleurs et il
est instable : la première passe a réadmis les cinq non-événements que 0.2 avait
chassés (précision 0,711), la seconde non (0,939, deux extraits non réclamés).
Une passe sur deux, c'est exactement ce qu'un protocole à deux passes ne permet
pas de trancher.

Le domaine n'est donc pas resté en 0.3 par une preuve : un non-événement dans la
liste est visible et le correcteur l'ôte, un fait manquant est invisible. La
série entière des consignes restait à refaire avec assez de passes par
condition ; elle l'a été à cinq passes, plus bas, et 0.3 n'y sépare toujours
aucune mesure de 0.2, sa devancière. Elle se sépare bien de 0.4, 0.5 et 0.6,
mais par le bas : ce sont elles qui la dépassent.

**Découper sous la phrase.** Le cache des segments tranche l'attribution : pour la
phrase de Galien, le modèle rend lui-même un seul événement, ni la fusion ni la
vérification n'y sont pour rien. La consigne 0.4 lui dit donc qu'une phrase qui
énonce plusieurs faits donne plusieurs événements, chacun avec sa citation et sa
date, qu'une citation peut être une proposition, et qu'il ne faut jamais écraser
plusieurs dates en `null` faute de pouvoir choisir.

**C'est, à ce stade de la série, la meilleure condition mesurée, et elle ne doit
rien qu'à la consigne.** Moyennes sur deux passes, contre 0.2 : rappel du noyau 0,46 → 0,62, catégories
0,75 → 0,88, dates 0,70 → 0,73, pour une précision quasi intacte, 0,91 → 0,88.
Les cinq non-événements que 0.2 avait chassés ne reviennent dans aucune des deux
passes ; les cinq extraits non réclamés sont la négation déjà connue et des
appréciations de la conclusion. Contre la consigne provisoire d'avant le
glossaire, 0.4 fait mieux sur tout : rappel du noyau 0,60 → 0,62, précision
0,72 → 0,88, catégories 0,87 → 0,88. L'alignement sur le glossaire ne se paie
donc plus en rappel.

**La cible elle-même n'est atteinte qu'une passe sur deux.** La première tire de
la phrase de Galien trois événements datés 161, 166 et 168, tous en
`evenement_historique` : exactement la frise attendue. La seconde la réduit de
nouveau à un seul événement sans date. La règle agit sans être fiable, et deux
autres énumérations datées du document — « Varron (116-27 av. J.-C.) compose… »,
« Galien naît vers 129… » — restent à un événement dans les deux passes.

**Le changement d'état collectif.** Des cinq événements du noyau que le
resserrement avait coûtés, 0.4 en avait récupéré la totalité, mais dix autres
manquaient encore dans ses deux passes. Un seul relevait d'une collision avec la
granularité de la référence ; les neuf autres étaient de vrais oublis, aucun
événement extrait ne touchant leur passage. Cinq des neuf sont des changements
d'état collectifs et sans date — des feuillets recopiés, abrégés ou perdus, des
pratiques reprises, des textes relus à travers Galien. En excluant
« une appréciation générale », la consigne du glossaire les avait emportés avec
les non-événements.

La consigne 0.5 dit donc qu'un changement d'état collectif ou graduel est un
événement autant qu'un fait ponctuel, et même sans date, et nomme le critère qui
le sépare d'une appréciation : il est donné par le texte comme un fait, non comme
le jugement de l'auteur sur ce qui change. Rappel d'ensemble 0,40 → 0,52,
couverture 52-55 % → 61-71 %, soit le niveau d'avant le glossaire. Mais les dates
tombent, de 0,73 à 0,61.

**Le garde-fou de date, et pourquoi il fallait le poser.** Les écarts de date de
0.5 sont presque tous de la forme « attendu une année, obtenu aucune » :
« Après 380, le christianisme impérial transforme les hiérarchies » perd son
année, l'arrivée de Galien à Rome aussi. Le « même sans date » de la règle avait
légitimé le `null`. La consigne 0.6 ajoute une phrase : ce « même sans date » ne
dispense jamais de relever la date que le texte écrit.

**C'est la meilleure condition mesurée, et de loin.** Rappel du noyau 0,707 dans
les deux passes, catégories 0,901, dates 0,792, couverture 64-66 %, précision
0,816. Contre la consigne provisoire d'avant le glossaire : noyau 0,60 → 0,71,
catégories 0,87 → 0,90, dates 0,69 → 0,79, couverture inchangée, précision
0,72 → 0,82. Contre 0.2, le resserrement seul : noyau 0,46 → 0,71 pour neuf
points de précision rendus. Et les cinq non-événements que 0.2 avait chassés ne
reparaissent dans aucune des deux passes : le gain de l'alignement est intact.

Le bruit restant a changé de nature. Sur les neuf à quatorze extraits que la
référence ne réclame pas, la moitié est affaire de granularité — le modèle cite
l'autre moitié d'une phrase dont la référence retient la première. Le reste est
d'une seule espèce, l'absence énoncée : « Il n'existe pas de ministère romain de
la santé », « aucune constitution connue ne crée une inspection générale des
aqueducs », « en 321, il ne devient pas la religion officielle ». Le modèle relève
une absence comme un événement. C'est le prochain défaut nommable.

**Ce que cette série ne prouve pas.** Les règles de 0.5 nomment des espèces
d'événements que ce corpus contient — diffusion, perte, abandon, relecture d'une
doctrine. C'est de la connaissance de domaine, pas un ajustement aux phrases
mesurées, mais la mesure sur 179 en devient partiellement in-sample. Il fallait donc une
seconde référence, sur un autre document, pour savoir si ces gains tenaient. Et
deux passes par condition restent deux passes : le découpage des énumérations,
qui opérait une fois sur deux en 0.4, n'opère qu'une fois sur deux en 0.6.

**Le second document : « 335 - Henri IV accorde le vendredi ».** Deux fois plus
long que 179 — 60 237 caractères, 287 paragraphes de prose, treize chapitres —
et beaucoup plus dense en dates. `references/335-henri-iv.reference.json` relève
ses 65 événements de noyau. Elle se déclare `exhaustive: false` : relever tout ce
que ce texte contient serait un travail d'une journée, et le banc rend donc
`null` pour le rappel d'ensemble et la précision plutôt qu'un chiffre qu'une
référence partielle ne peut pas porter. Restent le rappel du noyau, les
catégories, les dates et la couverture.

| condition | extraits | rappel noyau | catégories | dates | couverture |
|---|---|---|---|---|---|
| 0.2 glossaire, passe 1 | 63 | 0,754 | 0,776 | 0,902 | 22 % |
| 0.2 glossaire, passe 2 | 62 | 0,708 | 0,891 | 0,868 | 21 % |
| 0.6 actuel, passe 1 | 131 | 0,938 | 0,852 | 0,851 | 40 % |
| 0.6 actuel, passe 2 | 101 | 0,892 | 0,879 | 0,860 | 33 % |

**Les gains tiennent, et plus fort qu'ils ne tenaient sur 179.** Le rappel du
noyau passe de 0,73 à 0,92 en moyenne, contre 0,46 à 0,71 sur 179. Les
événements du noyau que les deux passes manquent tombent de douze sur 65 à
**trois**, et l'un des trois est une entrée que je sais discutable, l'installation
du vétérinaire, dont la phrase ne porte aucune date mais contient l'année de sa
naissance. Les deux autres sont un énoncé réel très vague, « le gouvernement de
Louis XIV renforce les exigences de l'État », et la demande sanitaire de 1891,
dont la phrase porte aussi un lien Markdown vers la loi de 1881. La couverture
passe de 21 % à 36 %, les catégories de 0,83 à 0,87, et les dates reculent de
trois points, de 0,89 à 0,86.

La précision n'est pas mesurable ici, mais on peut lire ce que la référence ne
réclame pas. Sur les 131 événements de la première passe, sept citations portent
une marque de modalité ou de jugement, et la lecture en retient trois qui sont
franchement des non-événements : « aucune lettre de 1600 ne peut empêcher un
marchand du XXe siècle de choisir un autre itinéraire », « l'avantage initial
peut disparaître parce que des investissements… », « une mauvaise récolte peut
transformer en vente contrainte… ». Trois sur 131 : les non-événements ne sont
pas revenus en nombre avec le rappel.

**Une correction que je me dois sur la couverture.** J'avais écrit, dans une note
du suivi, qu'étant indépendante de la granularité du correcteur elle était « la
seule grandeur comparable d'un document à l'autre ». C'est faux, et ce document
le montre : ses paragraphes font 193 caractères en moyenne contre 434 dans 179,
si bien qu'un événement par paragraphe y est un seuil beaucoup plus exigeant.
La couverture compare des conditions sur un même document ; elle ne compare pas
deux documents entre eux. (Chiffres corrigés le 9 novembre 2026 : les 210 et
476 publiés d'abord divisaient la taille du fichier en octets, titres et
lignes vides compris, par le nombre de paragraphes ; le découpage du banc,
`atelier.banc.paragraphes`, donne 193 et 434, et le rapport entre les deux
documents ne change pas.)

**L'absence énoncée : essayée, mesurée, non retenue — et ce qu'elle révèle.** Le
défaut était net et stable : trois citations sur 59, les mêmes dans les deux
passes de 0.6, relevaient ce que la branche ne contient pas — « il n'existe pas
de ministère romain de la santé », « aucune constitution connue ne crée une
inspection générale des aqueducs », « en 321, il ne devient pas la religion
officielle ». Une règle les écarte en nommant la distinction qui compte : une
absence qui dure n'est pas un événement, une disparition en est un, puisque ce
qui cesse a eu lieu.

Écrite en paragraphe à part, elle donne 53 et 61 événements : précision 0,870 en
moyenne contre 0,816, catégories 0,931 contre 0,901 — dont 0,957, le meilleur
relevé —, rappel du noyau en léger retrait, 0,695 contre 0,707, et des dates qui
tombent de 0,792 à 0,711. Les chiffres bruts disent où : le modèle attache
moins de dates, 19 appariements datés contre 21 et 22, et n'en réussit plus que
13 ou 14 contre 17.

La même règle, repliée en incise dans la phrase qui énumérait déjà ce qui n'est
pas un événement, donne **83 et 81 événements** : rappel du noyau 0,805 en
moyenne — dont une passe à 0,854, le meilleur jamais mesuré —, catégories 0,926,
mais précision 0,751 et dates 0,625, avec une passe à 0,500.

| variante de la même règle | extraits | rappel noyau | précision | catégories | dates |
|---|---|---|---|---|---|
| 0.6, sans la règle | 59 / 65 | 0,707 / 0,707 | 0,847 / 0,785 | 0,900 / 0,902 | 0,810 / 0,773 |
| 0.7, règle en paragraphe | 53 / 61 | 0,683 / 0,707 | 0,887 / 0,852 | 0,957 / 0,904 | 0,737 / 0,684 |
| 0.7, règle en incise | 83 / 81 | 0,756 / 0,854 | 0,699 / 0,802 | 0,914 / 0,938 | 0,500 / 0,750 |

**C'est la mesure la plus instructive de la série, et elle porte contre les
précédentes.** Une règle identique, déplacée d'un paragraphe vers une incise,
change le nombre d'événements de moitié et le rappel du noyau de onze points.
C'est davantage que l'écart entre la plupart des règles que les sections
précédentes attribuent à leur contenu. Avec deux passes par condition, on ne peut
donc pas distinguer « cette règle a appris quelque chose au modèle » de « cette
rédaction a déplacé sa prolixité ». Le domaine reste en 0.6 : aucune des deux
variantes n'est assez claire pour être retenue, l'une payant son gain de
précision en dates et l'autre son gain de rappel en précision. Et toute la série
était à refaire à cinq passes par condition avant qu'aucun de ses effets soit
appelé un résultat : ce qui a été fait le soir même pour les six versions 0.1 à
0.6, plus bas, et qui en corrige plusieurs conclusions.

**La citation à cheval : mesurée, et confiée au code.** Le défaut est qu'une
citation couvrant deux phrases pointe vers plus de texte que l'événement qu'elle
atteste — « Les assignats compliquent les paiements. Une somme convenue à terme
peut changer de valeur entre le départ d'un troupeau et le règlement de sa
vente. » L'événement est dans la première phrase, la seconde est une modalité, et
la provenance devient grossière. La consigne demande une citation de 4 à 40 mots
sans dire qu'elle doit tenir dans une phrase.

Il est plus ancien que je ne l'avais d'abord écrit, et il va en s'améliorant :

| passe | événements | à cheval | part |
|---|---|---|---|
| 179, 0.1 provisoire | 52 | 7 | 13 % |
| 179, 0.2 glossaire | 30 / 24 | 9 / 5 | 30 % / 21 % |
| 179, 0.6 actuel | 59 / 65 | 12 / 6 | 20 % / 9 % |
| 335, 0.2 glossaire | 63 / 62 | 22 / 22 | 35 % / 35 % |
| 335, 0.6 actuel | 131 / 101 | 22 / 17 | 17 % / 17 % |

Sur 335, la part a donc été divisée par deux entre 0.2 et 0.6 ; sur 179 elle
oscille sans tendance claire. Ce n'est pas un travers de 0.6, contrairement à ce
que la première rédaction de ce paragraphe laissait croire.

**Pourquoi le code et non une règle de plus.** La leçon de l'absence énoncée vaut
ici : une règle de consigne supplémentaire ne serait pas interprétable à deux
passes par condition. Le défaut, lui, est parfaitement déterministe — une
citation contient une frontière de phrase ou n'en contient pas — donc il revient
au code, ce qui est le principe de l'atelier. `coupures_de_phrase` les compte en
laissant de côté les points d'abréviation (« av. J.-C. », « etc. », « M. ») ;
chaque événement concerné reçoit une alerte, qui le porte dans la liste à
examiner ; le rapport et le journal donnent le total. Le code ne tranche pas
laquelle des deux phrases porte l'événement : il ne peut pas le savoir, et il le
dit au correcteur plutôt que de le deviner.

Son coût doit être dit : cette alerte ajoute 9 à 20 % des événements à la liste
« à examiner par un humain », qui ne contenait jusqu'ici que les dates retirées,
les entités absentes du segment et les contradictions.

**Des segments plus courts ne sont pas la réponse.** Cinq segments de 6 000
caractères rendent 33 à 43 événements, soit un pour 600 à 1 000 caractères à peu
près indépendamment de la densité du texte : le dernier segment, qui porte l'État
final et la conclusion, n'en rendait qu'un. L'hypothèse d'une saturation par appel
a donc été testée — même consigne 0.4, segments de 1 500 caractères, 19 appels au
lieu de 5. Le rappel d'ensemble monte, de 0,40 à 0,45, mais celui du noyau ne
bouge pas, la précision tombe de 0,88 à 0,75 et le temps machine passe de 163 à
297 secondes. Les quatorze extraits non réclamés disent ce que le modèle fait de
moins de contexte : il remplit la liste de raisonnements (« Varron en déduit
que… »), de modalités (« Une cité peut conserver une fontaine »), et cite même un
titre de chapitre comme événement. Les segments restent à 6 000.

**La série refaite à cinq passes par condition (7 novembre 2026, soir).** Tout
ce qui précède compare des conditions sur deux passes là où le protocole en
demande cinq. Les six consignes 0.1 à 0.6 ont donc été relancées cinq fois
chacune sur 179 — trente passes, soixante-dix-neuf minutes de machine. Deux
choses ont changé dans la méthode, et la première est une correction :

- **Configuration identique pour les six.** La série de deux passes ne l'était
  pas. Les paramètres que chaque `resultat.json` enregistre montrent que la
  condition 0.2 est la seule de toute la série à avoir tourné avec
  `sortie_structuree = true` : ses dossiers de passe portaient un `atelier.toml`
  complet, les autres une seule ligne, donc les valeurs par défaut du code, où
  le décodage guidé est désactivé. L'écart attribué au glossaire mêlait le
  changement de consigne à un changement de mode de décodage. La série refaite
  tourne entièrement en décodage guidé, qui est ce que le dépôt livre.
- **Passes entrelacées par tour** — tour 1 : 0.1 … 0.6, puis tour 2, etc. — pour
  qu'une dérive du serveur sur quatre-vingts minutes ne se confonde pas avec
  l'effet d'une condition. La série de deux passes mesurait chaque condition
  d'affilée.

Les six consignes ont été retrouvées par l'empreinte de leur texte, celle que
chaque résultat enregistre sous `empreinte_consigne` : les cinq versions tirées
de l'historique Git correspondent au mot près à ce qui avait été mesuré. La 0.5
n'avait jamais été committée — elle n'a existé que dans l'arbre de travail entre
deux commits — et a été reconstituée en retirant de la 0.6 la seule phrase du
garde-fou de date ; son empreinte tombe sur celle qu'avait enregistrée la passe
de 0.5, la reconstitution est donc exacte et non approchée.

Médiane des cinq passes, étendue entre crochets quand les passes diffèrent :

| consigne | extraits | rappel | noyau | précision | catégories | dates | couverture | Galien | manques constants |
|---|---|---|---|---|---|---|---|---|---|
| 0.1 provisoire | 53 [44–57] | 0,415 [0,362–0,500] | 0,610 [0,512–0,683] | 0,772 [0,736–0,839] | 0,857 [0,818–0,912] | 0,500 [0,417–0,667] | 0,607 [0,571–0,661] | 1 | 11 |
| 0.2 glossaire | 30 [25–30] | 0,287 [0,234–0,298] | 0,488 [0,415–0,561] | 0,926 [0,880–0,933] | 0,720 [0,636–0,821] | 0,571 [0,357–0,769] | 0,482 [0,429–0,518] | 1 | 15 |
| 0.3 fait réel après | 27 [26–32] | 0,255 [0,255–0,309] | 0,488 [0,463–0,512] | 0,923 [0,828–0,926] | 0,800 [0,792–0,833] | 0,692 [0,462–0,818] | 0,446 [0,411–0,518] | 1 | 14 |
| 0.4 énumération | 44 [40–54] | 0,394 [0,362–0,426] | 0,585 [0,561–0,659] | 0,816 [0,722–0,925] | 0,892 [0,824–0,900] | 0,833 [0,773–0,933] | 0,536 [0,500–0,607] | 3 | 10 |
| 0.5 changement d'état | 49 [45–86] | 0,457 [0,457–0,745] | 0,634 [0,585–0,902] | 0,878 [0,750–0,956] | 0,907 [0,884–0,929] | 0,800 [0,588–0,812] | 0,625 [0,554–0,732] | 1 [1–3] | 2 |
| 0.6 garde-fou de date | 53 [51–60] | 0,489 [0,457–0,564] | 0,659 [0,585–0,780] | 0,868 [0,843–0,883] | 0,907 [0,870–0,961] | 0,783 [0,700–0,833] | 0,625 [0,589–0,679] | 1 | 5 |

« Galien » est le nombre d'événements tirés de la phrase à trois dates, détaillé
plus bas ; « manques constants » le nombre de faits du noyau, sur 41, qu'aucune
des cinq passes ne trouve.

**Ce qui se démontre, et ce qui ne se démontre pas.** À cinq passes contre cinq,
le seul énoncé solide est la séparation complète des deux séries — les cinq
passes de l'une au-dessus des cinq de l'autre, ce qui vaut 2/252, soit 0,008, si
les deux conditions se valaient. Sur les quinze paires possibles, et pour chaque
mesure du banc, le critère retient :

| mesure | paires séparées | lesquelles |
|---|---|---|
| rappel d'ensemble | 10 | 0.1 > 0.2 et 0.3 ; 0.4 > 0.2 et 0.3 ; 0.5 > 0.2, 0.3 et **0.4** ; 0.6 > 0.2, 0.3 et **0.4** |
| événements extraits | 8 | 0.1, 0.4, 0.5 et 0.6 > 0.2 et 0.3 |
| couverture | 6 | 0.1, 0.5 et 0.6 > 0.2 et 0.3 |
| rappel du noyau | 5 | 0.4 > 0.3 ; 0.5 et 0.6 > 0.2 et 0.3 |
| catégories | 5 | 0.4 > 0.2 ; 0.5 et 0.6 > 0.2 et 0.3 |
| dates | 3 | 0.4 > 0.1 et 0.2 ; 0.6 > 0.1 |
| précision | 2 | 0.2 > 0.1 ; 0.6 > 0.1 |

Rapporté aux cinq pas de la série, **trois produisent un effet qui survive face à
la version qui les précède immédiatement** : le glossaire (0.1 → 0.2), la règle
d'énumération (0.3 → 0.4) et le changement d'état collectif (0.4 → 0.5). Les
deux autres — le fait réel après la divergence et le garde-fou de date — ne
séparent aucune paire sur aucune mesure face à leur devancière.

Et ces trois pas ne vont pas tous dans le même sens. Le glossaire **gagne** la
précision, 0,772 [0,736–0,839] → 0,926 [0,880–0,933], et **perd** trois mesures
avec la même netteté : le rappel d'ensemble, 0,415 [0,362–0,500] → 0,287
[0,234–0,298], la couverture, 0,607 → 0,482, et le nombre d'événements, 53 → 30.
C'est un arbitrage, pas une amélioration : il achète de la précision en touchant
moins de texte. La règle d'énumération et le changement d'état collectif, eux,
ne séparent aucune paire en perte.

**Quatre énoncés publiés plus haut tombent.**

1. « Le resserrement a coûté cinq des 41 faits du noyau. » Non démontré : le
   rappel du noyau vaut 0,610 [0,512–0,683] en 0.1 et 0,488 [0,415–0,561] en
   0.2, et ces étendues se recouvrent. C'est l'énoncé qui est en cause, pas
   l'idée d'un coût : le glossaire perd le rappel d'ensemble, la couverture et
   le nombre d'événements avec une séparation complète. Mais la perte qui lui
   était imputée, cinq faits nommés du noyau, ne se démontre pas.
2. « 0.6 est la meilleure condition mesurée, et de loin. » Sa médiane de rappel
   du noyau est bien la plus haute, mais elle n'est séparée ni de 0.5 ni de 0.4.
   « De loin » ne vaut que face à 0.2 et 0.3.
3. « Rappel du noyau 0,707 dans ses deux passes. » À cinq passes la médiane est
   0,659, l'étendue 0,585–0,780 : le chiffre publié était au-dessus de la
   médiane. Le seuil de 0,85 est plus loin qu'annoncé.
4. « Le découpage des énumérations n'opère qu'une passe sur deux. » Faux dans les
   deux sens, et c'est le résultat le plus net de la série.

**La règle d'énumération marche, et la règle suivante la casse.** La phrase
« Galien arrive à Rome en 161, quitte la ville en 166, puis est rappelé auprès de
Marc Aurèle en 168 » donne, passe par passe :

| consigne | événements tirés de la phrase |
|---|---|
| 0.1, 0.2, 0.3 | 1, 1, 1, 1, 1 |
| 0.4 énumération | 3, 3, 3, 3, 3 |
| 0.5 changement d'état | 3, 1, 1, 1, 1 |
| 0.6 garde-fou de date | 1, 1, 1, 1, 1 |

Il n'y a donc aucune intermittence : la règle découpe la phrase dans les cinq
passes de 0.4, le paragraphe du changement d'état collectif ajouté en 0.5 la
défait presque entièrement, et le garde-fou de date l'achève. Les deux
propositions « quitte la ville en 166 » et « est rappelé auprès de Marc Aurèle en
168 » sont manquées par les cinq passes de 0.6 et par aucune des cinq de 0.4.
C'est cohérent avec les dates, où 0.4 est la seule condition dont l'étendue
entière passe au-dessus de 0,77. **La consigne livrée porte cette régression**,
et c'est le premier point à reprendre.

**Une passe sur cinq aurait suffi à conclure n'importe quoi.** La condition 0.5 a
rendu 86 événements à l'une de ses passes contre 45 à 49 aux quatre autres, avec
un rappel du noyau de 0,902 — au-dessus du seuil de 0,85 fixé d'avance. Deux
passes tirées de cette condition auraient pu déclarer le seuil franchi sur 179.
C'est la démonstration la plus directe de ce à quoi servent cinq passes.

**Un chiffre à lire avec précaution.** Le nombre de manques constants favorise
mécaniquement les conditions instables, qui ont plus d'occasions d'attraper un
fait par hasard : 0.5, la plus dispersée de la série, est aussi celle qui en
manque le moins — 2 sur 41, contre 5 pour 0.6 et 10 pour 0.4. Les deux lectures
concordent pour mettre 0.5 et 0.6 devant 0.2 et 0.3, et c'est tout ce qu'on peut
en tirer.

Ce que cette série ne dit pas : elle porte sur 179 seul. Les trente passes
équivalentes sur 335 restent à faire, et c'est le seul moyen de savoir si la
régression d'énumération et l'ordre des conditions se retrouvent sur un document
dense.

**Trois tentatives de corriger la régression d'énumération, et leur échec.** Le
découpage de 0.4 est ce qu'il fallait retrouver sans perdre le changement d'état
collectif, qui porte le seul gain séparé de 0.5 sur sa devancière. Trois
candidates ont été mesurées à cinq passes chacune, dans la même configuration et
entrelacées :

- **0.7a**, la règle d'énumération déplacée de la liste impérative vers un
  paragraphe placé juste après le changement d'état collectif. Aucun mot changé :
  le seul jeton qui disparaît est le tiret de puce.
- **0.7b**, la 0.6 intacte plus une phrase qui borne le paragraphe là où il
  déborde — « Une phrase qui donne plusieurs dates n'est pas un changement
  graduel : elle énonce plusieurs faits, et chacun garde la sienne. »
- **0.7c**, le paragraphe fautif déplacé après les règles impératives, pour que
  le haut de la consigne retrouve la forme de 0.4. Aucun mot changé non plus.

| condition | noyau | précision | catégories | dates | couverture | Galien, passe par passe |
|---|---|---|---|---|---|---|
| 0.4 énumération | 0,585 | 0,816 | 0,892 | **0,833** | 0,536 | **3, 3, 3, 3, 3** |
| 0.6 livrée | 0,659 | 0,868 | 0,907 | 0,783 | 0,625 | 1, 1, 1, 1, 1 |
| 0.7a règle déplacée | **0,780** | 0,883 | **0,925** | 0,737 | 0,643 | 1, 1, 1, 3, 1 |
| 0.7b phrase de frontière | 0,634 | 0,843 | 0,878 | 0,588 | 0,607 | 1, 1, 1, 1, 1 |
| 0.7c paragraphe déplacé | 0,683 | 0,847 | 0,904 | 0,684 | 0,607 | 1, 1, 1, 3, 3 |

**Aucune ne retrouve le découpage de 0.4** : cinq passes sur cinq pour 0.4, deux
pour 0.7c, une pour 0.7a, zéro pour 0.7b comme pour 0.6. La seule condition qui
découpe la phrase de façon fiable est celle où le paragraphe du changement d'état
collectif est **absent**. Trois positions et une phrase de frontière explicite
plus tard, le conflit n'est donc pas de place : il est de fond. Un paragraphe qui
apprend au modèle qu'un événement peut être un processus graduel sans date lui
fait lire une phrase à trois années comme un processus, où qu'on le mette.

Il coûte aussi des dates, et là le critère tranche : 0.4 est séparée au-dessus de
0.7b et de 0.7c sur les dates. Pas au-dessus de 0.6, dont les cinq passes
recouvrent les siennes.

**0.7b est le résultat le plus instructif, et le plus désagréable.** Une phrase
écrite pour nommer exactement le conflit n'a eu *aucun* effet sur le comportement
qu'elle visait — zéro découpage sur cinq passes, comme sans elle — et a fait
tomber les dates de 0,783 à 0,588. Pendant ce temps, 0.7a, qui ne change pas un
mot et déplace seulement la règle, donne la meilleure médiane de rappel du noyau
de toute la série, 0,780 contre 0,659. C'est la troisième fois que la place d'une
règle pèse plus que son contenu, et cette fois les deux leviers ont été mesurés
côte à côte.

**Rien n'est retenu, et le domaine reste en 0.6.** Le rappel du noyau de 0.7a
n'est séparé ni de 0.6 ni de 0.4 : son étendue les recouvre. Une médiane plus
haute ne suffit pas, c'est la règle que `PROTOCOLE.md` s'est donnée.

**Le défaut revient donc au code.** Le principe de l'atelier vaut ici comme pour
la citation à cheval : ce qu'une consigne ne sait pas corriger, mais qu'un
programme sait voir à coup sûr, n'a pas à être redemandé au modèle.
`annees_citees` relève les années qu'une citation écrit en chiffres — trois ou
quatre chiffres, deux seulement devant « av. J.-C. », et jamais le groupe de
trois précédé d'un chiffre et d'une espace, qui est un séparateur de milliers
français. Quand une citation en donne plusieurs et que l'événement ne retient
aucune date, l'événement reçoit une alerte qui nomme les années perdues, et le
rapport en donne le total.

Son coût et sa justesse, mesurés sur les 2 172 événements des 45 passes de 179 :

| consigne | événements | alertés | part |
|---|---|---|---|
| 0.1 | 255 | 8 | 3,1 % |
| 0.2 | 142 | 4 | 2,8 % |
| 0.3 | 140 | 5 | 3,6 % |
| 0.4 | 227 | **0** | **0 %** |
| 0.5 | 293 | 4 | 1,4 % |
| 0.6 | 275 | 5 | 1,8 % |
| 0.7a | 306 | 4 | 1,3 % |
| 0.7b | 259 | 5 | 1,9 % |
| 0.7c | 275 | 3 | 1,1 % |

L'alerte tombe à zéro sur la seule consigne qui découpe, et nulle part ailleurs :
elle mesure donc bien ce défaut-là, par un chemin indépendant de la sonde Galien,
et les deux concordent. Elle ajoute 1 à 4 % des événements à la liste à examiner,
contre 9 à 20 % pour la citation à cheval. Sur 179, les 38 alertes des 45 passes
ne recouvrent que **deux** citations distinctes : la phrase sur Galien et une
seconde, « Galien naît vers 129 à Pergame. Il étudie d'abord dans sa cité… », qui
franchit en outre une frontière de phrase. Le code ne récupère pas les trois
événements perdus — il ne peut pas les inventer — mais ils ne disparaissent plus
en silence.

**L'arbitrage est tranché, et le domaine reste en 0.6** (8 novembre 2026). Les
deux mesures qui fondaient le choix ne séparent pas 0.4 de 0.6 : le rappel du
noyau, 0,585 [0,561–0,659] contre 0,659 [0,585–0,780], et les dates, 0,833
[0,773–0,933] contre 0,783 [0,700–0,833], se recouvrent dans les deux sens. Une
troisième mesure, elle, les sépare, et au bénéfice de 0.6 : le rappel d'ensemble,
0,394 [0,362–0,426] contre 0,489 [0,457–0,564] — la seule des sept mesures du
banc qui sépare cette paire. C'est l'effet du changement d'état collectif, qui
tient donc aussi face à 0.4. Ce que 0.4 a pour elle est le découpage de la phrase
à trois années, cinq passes sur cinq contre zéro, et aucune autre séparation. Le
critère de `PROTOCOLE.md` ne commande pas d'abandonner le seul écart démontré
entre les deux pour un défaut que le code sait désormais signaler. La perte, elle,
ne se fait plus en silence. Si les cinq passes sur 335 les séparent autrement, la
question se rouvre là.

**La même série sur 335 (8 novembre 2026).** Les six consignes 0.1 à 0.6, cinq
passes chacune sur « 335 - Henri IV accorde le vendredi », entrelacées par tour :
trente passes, deux heures trente-trois de machine. Le code est celui de
`0ece1df6`, les six fichiers de domaine ceux de la série de 179, et la
configuration a été relue dans les trente `resultat.json` : une seule,
identique à celle de 179 — décodage guidé, température 0, graine 0, raisonnement
désactivé —, et une seule empreinte de consigne par condition, la même que sur
179. La référence de 335 ne relevant que son noyau, le rappel d'ensemble et la
précision valent `null` : quatre mesures restent, plus le nombre d'événements.

| consigne | extraits | noyau | catégories | dates | couverture | manques constants |
|---|---|---|---|---|---|---|
| 0.1 provisoire | 113 [103–125] | 0,892 [0,846–0,923] | 0,707 [0,667–0,727] | 0,864 [0,833–0,886] | 0,394 [0,355–0,446] | 1 |
| 0.2 glossaire | 64 [59–69] | 0,738 [0,708–0,831] | 0,833 [0,826–0,870] | 0,881 [0,846–0,925] | 0,220 [0,199–0,237] | 8 |
| 0.3 fait réel après | 64 [61–73] | 0,769 [0,723–0,800] | 0,808 [0,784–0,840] | 0,872 [0,829–0,925] | 0,233 [0,209–0,251] | 7 |
| 0.4 énumération | 77 [70–98] | 0,815 [0,785–0,892] | 0,830 [0,784–0,897] | 0,833 [0,818–0,902] | 0,261 [0,230–0,321] | 7 |
| 0.5 changement d'état | 109 [96–114] | 0,877 [0,846–0,923] | 0,855 [0,818–0,879] | 0,841 [0,809–0,907] | 0,345 [0,317–0,362] | 3 |
| 0.6 garde-fou de date | 114 [99–132] | 0,908 [0,862–0,969] | 0,875 [0,873–0,900] | 0,816 [0,795–0,870] | 0,362 [0,341–0,401] | 1 |

« Manques constants » compte les 65 faits du noyau qu'aucune des cinq passes ne
trouve, avec la réserve déjà dite : il favorise les conditions dispersées.

Le critère de séparation complète, sur les quinze paires :

| mesure | paires séparées | lesquelles |
|---|---|---|
| événements extraits | 9 | 0.1 > 0.2, 0.3 et 0.4 ; 0.4 > 0.2 ; 0.5 > 0.2 et 0.3 ; 0.6 > 0.2, 0.3 et **0.4** |
| couverture | 8 | 0.1 > 0.2, 0.3 et 0.4 ; 0.5 > 0.2 et 0.3 ; 0.6 > 0.2, 0.3 et **0.4** |
| catégories | 7 | 0.2, 0.3, 0.4, 0.5 et 0.6 > 0.1 ; 0.6 > 0.2 et 0.3 |
| rappel du noyau | 6 | 0.1, 0.5 et 0.6 > 0.2 et 0.3 |
| dates | 0 | — |
| rappel d'ensemble, précision | — | non mesurables, la référence n'est pas exhaustive |

**Ce qui se retrouve sur 335.** Le glossaire est encore un arbitrage, et plus net
que sur 179 : il perd le nombre d'événements, la couverture et, cette fois, le
rappel du noyau — 0,892 [0,846–0,923] → 0,738 [0,708–0,831], séparés —, et il
gagne les catégories, 0,707 → 0,833, séparées aussi. Sur 179, la perte de noyau
qu'on lui imputait ne se démontrait pas ; sur 335 elle se démontre. Le fait réel
après la divergence (0.2 → 0.3) et le garde-fou de date (0.5 → 0.6) ne séparent
toujours rien face à leur devancière. 0.5 et 0.6 restent devant 0.2 et 0.3 sur le
noyau, la couverture et le nombre d'événements.

**Ce qui ne se retrouve pas.** Des trois pas qui séparaient sur 179, un seul
sépare sur 335, le glossaire. La règle d'énumération (0.3 → 0.4) ne sépare
aucune mesure : son noyau, 0,815 [0,785–0,892] contre 0,769 [0,723–0,800], et ses
événements, 70 à 98 contre 61 à 73, recouvrent ceux de 0.3. Le changement d'état
collectif (0.4 → 0.5) non plus : il séparait sur 179 par le rappel d'ensemble,
qui n'est pas mesurable ici, et ses autres mesures recouvrent 0.4 d'une passe —
couverture 0,317 contre 0,321, événements 96 contre 98. Les dates ne séparent
aucune paire, quand 0.4 et 0.6 dépassaient 0.1 sur 179.

**L'arbitrage 0.4 contre 0.6 n'est pas rouvert, il est renforcé.** Aucune mesure
ne sépare 0.4 au-dessus de 0.6. 0.6 la dépasse en couverture, 0,362
[0,341–0,401] contre 0,261 [0,230–0,321], et en nombre d'événements, 99 à 132
contre 70 à 98. Le rappel du noyau, 0,908 contre 0,815, et les dates, 0,816
contre 0,833, se recouvrent dans les deux sens, comme sur 179. Le domaine reste
en 0.6.

**La régression d'énumération n'a pas de témoin sur 335.** 335 n'a pas de phrase
qui énumère plusieurs faits datés comme celle de Galien. Les quatre phrases à
plusieurs années que l'alerte « années citées » relève sont des périodes ou des
paires : « Turgot exerce réellement l'intendance de Limoges de 1761 à 1774 »,
« Les crises de subsistance de 1693-1694 et de 1709 frappent aussi cette
branche », la guerre de 1870 et les secousses de 1871, les années 1770 et 1780.
Aucune des trente passes n'en découpe une seule, 0.4 comprise : chacune donne
au plus un événement par phrase, et celui des crises porte 1693, 1709 ou aucune
date, jamais les deux. L'alerte, à zéro dans les cinq passes de 0.4 sur 179, en
compte six sur 335, autant que 0.2 et 0.3, contre cinq pour 0.5 et 0.6 et neuf
pour 0.1. Sur ce document, 0.4 ne découpe pas mieux que 0.6 ; on ne peut pas
dire pour autant que la régression ait disparu, faute de phrase où elle se
verrait.

**Le seuil du noyau est franchi, et l'hypothèse ne l'est pas.** 0.6 rend sur 335
un rappel du noyau de 0,908 [0,862–0,969] : la médiane et l'étendue entière
passent le seuil de 0,85, c'est la première condition mesurée dont aucune passe
ne reste en dessous. Les deux passes de la veille, 0,938 et 0,892, situaient
juste. Mais les dates restent à 0,816 [0,795–0,870] pour un seuil de 0,95, la
précision ne se mesure pas sans référence exhaustive, et 179 reste à 0,659 : les
trois seuils ne sont atteints ensemble sur aucun document. 0.1 le franchit aussi
en médiane, 0,892 [0,846–0,923], avec une passe en dessous, sans être séparée de
0.6 : sur ce document dense, la consigne provisoire trouve le noyau aussi bien
que la livrée, et ce que 0.6 lui prend sûrement, ce sont les catégories.

**Un défaut nouveau, que le code peut voir.** Sur 335, 42 des 2 725 événements
des trente passes portent une date au mois ou au jour que le texte n'écrit pas :
« 1761 à 1774 » devient `1761-10-01` ou `1761-12-31`, « 1693-1694 » devient
`1693-10` ou `1693-12`. `date_attestee` ne vérifie que l'année, et
`precision_de` lit la précision dans l'ISO que le modèle a écrit, si bien qu'un
mois inventé passe sans alerte. Sur les 1 332 événements de la série de 179, il
n'y a aucune date au mois ou au jour, et donc aucun cas. C'est le même genre de
défaut que la citation à cheval : déterministe, visible à coup sûr — une date
plus fine que sa formulation —, et donc à confier au code plutôt qu'à une règle
de consigne.

Il l'est désormais. `precision_attestee` lit, dans la formulation de la date et
dans la citation, la précision la plus fine qu'elles écrivent : un mois par son
nom ou par `aaaa-mm`, `mm/aaaa` et `jj/mm/aaaa`, un jour par son nombre devant le nom du mois
— « 1er » compris — ou par une écriture numérique. Une date plus fine est
ramenée à ce qui est écrit, avec une alerte qui donne l'ancienne valeur, et le
rapport en donne le total. Rejouée sans serveur sur les résultats des deux
séries, la vérification réduit 45 des 454 dates au mois ou au jour de 335, et
aucune des 1 332 de 179, qui n'en porte pas. Ce sont les 42 cas comptés plus
haut, plus trois « Au soir » datés `1600-11-17` : le jour vient de la phrase
précédente, et une date relative reste nulle selon les règles des références,
si bien que l'année laissée est encore plus que ce que le texte de la phrase
écrit. Aucune date dont le texte écrit le mois ou le jour n'est touchée.

**Les entités en double, et celles qui ne reviennent pas (8 novembre 2026,
issue #15).** Mesuré sur les soixante passes de 179 et de 335, sans passe neuve.
L'index regroupait les entités par nom identique, à la casse près : un texte qui
nomme « Marcus Terentius Varron » puis « Varron » en faisait deux personnages,
et cela dans chacune des soixante passes — Varron et Nerva sur 179, Veyssière
et Vanteaux sur 335. Le code rattache désormais un nom court au seul nom plus
long qu'il termine, pour les types que le domaine désigne, et le garde parmi ses
`alias` ; le rapport liste ces rattachements, puisque c'est une inférence et non
une vérification. Rejoué sur les soixante passes — le type « personne » de
0.1 compté comme personnage —, il fait exactement ces quatre rattachements, tous justes, et aucun autre. Il laisse à part ce qu'il ne peut
pas trancher : « Mazaud », qui termine Léonard et Pierre Mazaud, et
« Chassagnac », Auguste et Paul — le texte emploie le nom seul pour l'un puis
pour l'autre. Il ne rattache jamais un prénom seul, et c'est voulu : dans 335,
« Antoine » est le fils de Froidefond, pas Antoine Veyssière, et un
rattachement par inclusion de mots les aurait confondus. Restent donc en double,
par prudence, « Lucceius » à côté de « Lucceius Nerva » et « Étienne » à côté
d'« Étienne Gorse ». Le rattachement est réservé aux personnages : ailleurs, le
nom court désigne souvent autre chose, « Lubersac » n'étant pas la « gare de
Lubersac », ni « Cumes » les *Notes de Cumes*.

La question de départ de #15 — le serveur ne rend pas deux fois les mêmes
entités — se précise à cinq passes. Le recouvrement des index entre deux passes
d'une même condition (indice de Jaccard sur les couples type et nom, médiane des
dix paires) est de 0,64 à 0,81 selon la consigne. Mais il dépend du type, et
c'est là que se tient la réponse. En 0.6, les personnages reviennent presque
tous : 21 sur 22 noms dans les cinq passes de 179, 28 sur 29 dans celles de
335, Jaccard 0,95 et 0,97. Les lieux tiennent à moitié, 0,73 et 0,82. Les
institutions, les États, les œuvres et les techniques ne tiennent pas : Jaccard
de 0,29 à 0,57, et 0 à 3 noms communs aux cinq passes par type. Sept noms sur
58 et huit sur 78 changent en outre de type d'une passe à l'autre — « Varron »
compté comme œuvre dans 17 passes de 179. L'instabilité n'est donc pas celle du
serveur en général, mais celle de la frontière de ce qui compte comme entité
nommée hors des personnes. Recenser les entités à partir des seuls événements
retenus, comme l'issue le proposait, n'y changerait rien : les noms cités par
les événements se recouvrent d'une passe à l'autre moins bien encore : sur les
noms seuls, Jaccard 0,68 à 0,73 contre 0,78 à 0,79 pour l'index, en 0.4 et 0.6
sur les deux documents.

Les trente passes, les six fichiers de domaine et les scripts — `serie.sh`,
`agreger.py`, `separer.py`, `sonder.py` pour les phrases à plusieurs années —
sont sur le Spark dans `atelier/banc/cinq-passes-335-2026-11-08/`, hors suivi
git, avec `mesures-cinq.json`.

**Une fusion compte en manque, et le banc la nomme désormais (8 novembre
2026).** L'appariement du banc est un contre un : un événement extrait qui
couvre deux attendus n'est crédité qu'une fois, et l'autre compte en manque,
comme « Brunswick ne poursuit pas » sur la démonstration. Rejoué sur les
soixante passes de 179 et de 335, sans passe neuve, le banc rend désormais à
part les attendus *fondus* — sans partenaire, mais dont le passage est couvert
par un événement extrait déjà apparié. Deux vérifications d'abord : l'appariement
glouton du banc trouve dans les soixante passes autant de paires qu'un
appariement maximal, il ne perd donc rien par son ordre ; et aucun attendu n'est
chevauché par deux événements extraits, puisque la vérification fond déjà les
extraits qui se chevauchent. Le seul écart entre ce que le modèle a vu et ce que
le banc crédite est donc la fusion.

| attendus du noyau fondus, sur cinq passes | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 |
|---|---|---|---|---|---|---|
| 179 (41 attendus au noyau) | 7 [5–8] | 4 [3–6] | 3 [3–7] | 2 [1–4] | 5 [2–7] | 5 [5–6] |
| 335 (65 attendus au noyau) | 1 [0–1] | 1 [0–1] | 1 [0–1] | 0 [0–1] | 0 [0–0] | 0 [0–1] |

Sur 179, la fusion pèse : en 0.6, 5 à 6 des 9 à 17 attendus du noyau manqués
sont fondus, pas omis. Sur 335, elle ne pèse presque rien, ce qui suit la
longueur des paragraphes : là où ils sont longs, le modèle cite deux phrases
d'un tenant. Sur les 49 attendus fondus des cinq passes de 0.6 sur 179, 36 le
sont par une citation à cheval sur deux phrases — l'alerte du code les signale
déjà — et 13 par une même phrase, dont les dix de Galien. Un écart se sépare :
0.6 fond plus d'attendus du noyau que 0.4 dans ses cinq passes, 5 à 6 contre 1
à 4, et c'est d'abord la régression d'énumération qui se retrouve là.

Faut-il créditer la fusion ? Non, et la règle reste celle du protocole, fixée
avant les résultats. D'abord parce que le code ne distingue pas une vraie fusion
de deux faits d'une citation qui déborde sur la phrase voisine : en 0.6,
« Quelques constructeurs ajoutent des décantations… » emporte « Les copies
varroniennes circulent… » dans sa citation sans en rien dire dans sa
description. Ensuite parce que la fusion perd ce que la frise demande : les trois
dates de Galien deviennent un événement sans date. Enfin parce que changer
l'appariement après avoir vu ce qu'il rend, c'est choisir la mesure qui
arrange. À titre d'ordre de grandeur seulement, sans seuil : créditer les fondus
porterait le rappel du noyau de 0.6 sur 179 de 0,659 [0,585–0,780] à 0,780
[0,732–0,902], toujours sous 0,85, et sur 335 de 0,908 à 0,923. Ce que le banc
change, c'est la lecture des manques : `evenements_fondus`, `fondus` et
`fondus_noyau` dans `banc.json`, et la mention « fondu dans un autre événement
extrait » dans `banc.md`, séparent l'omission, qui demande une consigne ou une
relecture, de la fusion, que l'alerte de la citation à cheval désigne déjà au
correcteur.

**Le raisonnement désactivé, moyen et complet (8 et 9 novembre 2026).** Trois
conditions, cinq passes chacune sur 179, entrelacées par tour — désactivé,
moyen, complet, puis le tour suivant — : quinze passes, quatre heures cinquante
de machine. Domaine 0.6, code de `0ece1df6`, configuration copiée
d'`atelier.toml.exemple` et relue dans les quinze `resultat.json` : une seule
hors du raisonnement — décodage guidé, température 0, graine 0, segments de
6 000, `max_jetons` 16 384 — et une seule empreinte de consigne,
`59e485596248c570`. Seule la ligne `chat_template_kwargs` change :
`enable_thinking = false`, puis `true` avec `medium_effort = true`, puis `true`
seul. Le gabarit du modèle traduit l'effort moyen en ajoutant
« {reasoning effort: efficient} » au dernier message de l'utilisateur ; le
serveur sépare la réflexion de la réponse par le parseur `nemotron_v3`, si bien
que le décodage guidé ne contraint que la réponse.

| raisonnement | extraits | rappel | noyau | précision | catégories | dates | couverture | Galien |
|---|---|---|---|---|---|---|---|---|
| désactivé | 56 [51–71] | 0,532 [0,468–0,660] | 0,707 [0,610–0,829] | 0,886 [0,831–0,893] | 0,915 [0,900–0,919] | 0,769 [0,650–0,857] | 0,607 [0,554–0,732] | 1, 3, 3, 1, 1 |
| moyen | 47 [42–50] | 0,426 [0,394–0,457] | 0,683 [0,634–0,829] | 0,860 [0,851–0,881] | 0,838 [0,800–0,953] | 0,588 [0,533–0,706] | 0,625 [0,500–0,679] | 3, 3, 3, 3, 3 |
| complet | 80 [65–90] | 0,702 [0,489–0,745] | 0,902 [0,659–0,927] | 0,738 [0,708–0,825] | 0,913 [0,879–0,932] | 0,696 [0,632–0,800] | 0,732 [0,500–0,804] | 3, 3, 3, 3, 3 |

| raisonnement | minutes par passe | jetons en sortie | réponses tronquées | segments perdus |
|---|---|---|---|---|
| désactivé | 3,1 [3,0–3,8] | 12 707 [12 282–15 919] | 0 | 0 |
| moyen | 10,6 [9,2–11,2] | 34 005 [30 075–36 120] | 0 | 0 |
| complet | 43,2 [41,4–49,4] | 150 467 [143 131–168 804] | 6 [5–7] | 0 [0–1] |

Le critère de séparation complète, sur les trois paires :

| mesure | paires séparées |
|---|---|
| temps machine, jetons en sortie | les trois : complet > moyen > désactivé |
| rappel d'ensemble | complet > moyen ; désactivé > moyen |
| événements extraits | complet > moyen ; désactivé > moyen |
| précision | désactivé > complet ; moyen > complet |
| rappel du noyau, catégories, dates, couverture | aucune |

**Le raisonnement complet ne tient pas dans le plafond de jetons livré.** Le
raisonnement et la réponse partagent `max_tokens` (§ 2). À 16 384, le
raisonnement complet tronque cinq à sept réponses par passe sur cinq segments :
la première tentative de trois ou quatre segments sur cinq atteint le plafond, et la
nouvelle tentative, qui montre au modèle sa réponse refusée, passe en général.
Une passe sur cinq a perdu un segment entier après trois troncatures, et c'est
elle qui rend 0,659 de noyau et 0,500 de couverture quand les quatre autres
rendent 0,829 à 0,927 et 0,696 à 0,804. Le plafond n'a pas été relevé pour
cette condition seule : c'eût été comparer deux configurations. Ce qui est
mesuré ici est donc le raisonnement complet *tel que l'atelier le livre*, nouvelles
tentatives comprises, et non ce qu'il rendrait sans plafond.

**Ce qui se démontre.** Le coût, sans ambiguïté : le raisonnement moyen
multiplie le temps machine par 3,4 et le complet par 14, avec des séries
complètement séparées. Le complet échange de la précision contre du volume :
il extrait plus d'événements que le moyen, avec un rappel d'ensemble plus haut,
et sa précision passe sous celle des deux autres conditions, 0,738 contre 0,886
et 0,860. Le moyen, lui, perd face au désactivé sur le rappel d'ensemble et le
nombre d'événements, et ne gagne sur aucune mesure : trois fois plus cher pour
moins de texte relevé. (Avec le plafond relevé, le 16 novembre 2026, la
précision du complet n'est plus séparée de celle des deux autres conditions, et
son coût tombe à neuf fois le désactivé : voir plus bas.)

**Ce qui ne se démontre pas.** Le raisonnement complet rend la meilleure
médiane de rappel du noyau jamais mesurée sur 179, **0,902** — au-dessus du
seuil de 0,85 —, mais son étendue descend à 0,659, et elle recouvre celle du
désactivé, 0,610 à 0,829. Le seuil est franchi par la médiane et par trois
passes sur cinq ; une condition dont les passes encadrent le seuil n'est pas
déclarée suffisante (`PROTOCOLE.md`), et l'écart au désactivé ne se déclare pas.
Il est aussi le seul des trois à ne manquer aucun fait du noyau dans ses cinq
passes, contre trois pour le désactivé et cinq pour le moyen — avec la réserve
déjà dite : ce compte favorise les conditions dispersées. Les dates ne séparent
rien, et aucune condition ne s'approche de 0,95 : 0,769, 0,588 et 0,696.
Avec le plafond relevé, le 16 novembre 2026, l'écart au désactivé se déclare :
0,927 [0,829–0,976] contre 0,707 [0,683–0,780] (voir plus bas).

**La phrase de Galien se découpe sous raisonnement, et le désactivé la découpe
aussi.** Moyen et complet tirent trois événements de « Galien arrive à Rome en
161, quitte la ville en 166, puis est rappelé auprès de Marc Aurèle en 168 »
dans leurs dix passes ; l'alerte « années citées » n'y sonne jamais. C'est le
découpage de 0.4 retrouvé sans retirer le paragraphe du changement d'état
collectif, donc sans la perte de rappel d'ensemble que cet arbitrage écartait.
Mais la condition désactivée — c'est-à-dire exactement la condition 0.6 de la
série du 7 novembre, même consigne et même configuration — découpe la phrase dans
deux passes sur cinq, quand 0.6 ne la découpait dans aucune. Il faut donc
reprendre l'énoncé publié plus haut : « zéro sur cinq » valait pour la série du
7 novembre, pas pour la consigne. Sur dix passes, 0.6 découpe la phrase deux
fois ; 0.4 la découpait cinq fois sur cinq. La régression reste là, elle est
moins entière qu'écrit.

**La même condition, deux soirs de suite.** Le désactivé de cette série, lancé
le 8 novembre au soir, et le 0.6 du 7 novembre au soir sont la même condition, à
un jour d'écart, et c'est la
première mesure directe de la dérive du serveur entre deux séries. Aucune des
sept mesures du banc ne les sépare : noyau 0,707 [0,610–0,829] contre 0,659
[0,585–0,780], rappel d'ensemble 0,532 contre 0,489, précision 0,886 contre
0,868, dates 0,769 contre 0,783. Les étendues d'aujourd'hui sont un peu plus
larges — 51 à 71 événements contre 51 à 60. Une série à cinq passes se compare
donc à une autre faite un autre jour, sans plus de garantie que celle-là : le
critère de séparation ne voit pas de dérive, il ne prouve pas qu'il n'y en a pas.

**Ce qu'on en retient pour l'atelier.** Rien n'est changé dans la configuration
livrée, qui reste en raisonnement désactivé : c'est la seule des trois
conditions qui ne soit dépassée sur aucune mesure séparée, et elle coûte
quatorze fois moins de machine que le complet. Le raisonnement complet est la
piste qui reste ouverte, pour le noyau et pour l'énumération, mais il ne se
juge pas avec un plafond qui le tronque une réponse sur deux : la mesure suivante
est la même série avec `max_jetons` relevé pour **les trois** conditions. Le
désactivé reste loin du plafond actuel, 5 682 jetons au plus par appel, et un
plafond plus haut ne devrait rien lui changer. Le moyen, lui, s'en approche
sans l'atteindre, 13 464 jetons au plus, soit 82 % du plafond : rien ne dit
qu'il resterait identique avec plus de place, et c'est la série qui le dira.
Viendra ensuite 335, dont la passe complète
prendrait plus d'une heure, soit environ huit heures de machine pour quinze
passes. Les deux sont faites le 16 novembre 2026, plus bas : le moyen et le
désactivé n'ont pas bougé, et le complet ne tronque plus.

Les quinze passes, `serie.sh`, `agreger.py` et `separer.py` sont sur le Spark
dans `atelier/banc/raisonnement-179-2026-11-08/`, hors suivi git, avec
`mesures-cinq.json`.

**La température 0 contre 1 (9 novembre 2026).** Deux conditions, cinq passes
chacune sur 179, entrelacées par tour — température 0, température 1, puis le
tour suivant — : dix passes, trente minutes de machine. Domaine 0.6, code de
`89f579c7`, configuration copiée d'`atelier.toml.exemple` et relue dans les dix
`resultat.json` : une seule hors de la température — décodage guidé,
raisonnement désactivé, `top_p` 1, graine 0, segments de 6 000, `max_jetons`
16 384 — et une seule empreinte de consigne, `59e485596248c570`. Seule la ligne
`temperature` change. `top_p` reste à 1 alors que la fiche du modèle recommande
0,95 avec la température 1 (§ 2) : changer les deux aurait confondu deux effets.
La graine reste fixée à 0 dans les deux conditions ; à la température 1 elle
fixe le tirage de chaque requête, sans rendre le serveur déterministe pour
autant, pas plus qu'à la température 0.

| température | extraits | rappel | noyau | précision | catégories | dates | couverture | Galien |
|---|---|---|---|---|---|---|---|---|
| 0 | 51 [49–74] | 0,479 [0,436–0,681] | 0,659 [0,610–0,805] | 0,857 [0,803–0,882] | 0,911 [0,878–0,938] | 0,700 [0,652–0,833] | 0,607 [0,536–0,714] | 1, 3, 1, 1, 1 |
| 1 | 51 [49–65] | 0,457 [0,404–0,553] | 0,634 [0,537–0,683] | 0,811 [0,760–0,843] | 0,837 [0,805–0,942] | 0,667 [0,500–0,778] | 0,589 [0,571–0,679] | 1, 1, 1, 3, 1 |

| température | minutes par passe | jetons en sortie | jetons par appel, au plus | réponses tronquées | segments perdus |
|---|---|---|---|---|---|
| 0 | 2,9 [2,7–3,6] | 12 162 [11 003–14 974] | 3 814 [3 609–4 390] | 0 | 0 |
| 1 | 2,9 [2,4–3,5] | 10 864 [9 345–13 471] | 3 378 [2 920–5 961] | 0 | 0 |

**Rien ne sépare les deux températures.** Le critère de séparation complète
ne trouve d'écart sur aucune des sept mesures du banc, ni sur le temps machine
ni sur les jetons en sortie. Les médianes de la température 1 sont toutes au
niveau ou en dessous de celles de la température 0 — noyau 0,634 contre 0,659,
précision 0,811 contre 0,857, catégories 0,837 contre 0,911, dates 0,667 contre
0,700 —, mais chaque étendue recouvre l'autre : la précision, la plus proche
d'une séparation, va de 0,760 à 0,843 à la température 1 et de 0,803 à 0,882 à
la température 0. Ces écarts de médianes se publient tels quels, sans
conclusion. Aucune condition n'approche les seuils : 0,85 pour le noyau, 0,95
pour les dates. La température 1 ne coûte rien de plus — ni tronquée, ni
nouvelle tentative, ni segment perdu — et ne rapporte rien de mesurable non
plus. Les manques constants du noyau sont presque les mêmes : quatre faits
manqués par les cinq passes à la température 0, cinq à la température 1, dont
les trois mêmes.

**La phrase de Galien ne dépend pas de la température.** Elle est découpée en
trois événements dans une passe sur cinq de chaque condition, et l'alerte
« années citées » sonne sur zéro ou un événement par passe dans les deux. La
température n'est donc pas une voie vers l'énumération que 0.4 obtenait.

**La condition livrée, trois jours de suite.** La température 0 de cette série
est la condition 0.6 du 7 novembre et la condition désactivée du 8 novembre :
même consigne, même configuration, seul le code diffère. Il a avancé de
`0ece1df6` à `89f579c7` : la précision ramenée à ce que le texte écrit et le
rattachement des noms courts de personnages. Le premier ne retouche aucune date
dans ces dix passes — aucune alerte « précision réduite » — et le second ne
concerne que les entités, que le banc ne note pas : les trois séries se
comparent. Aucune des sept mesures ne sépare deux des trois : noyau 0,659,
0,707 et 0,659, rappel d'ensemble 0,489, 0,532 et 0,479, précision 0,868, 0,886
et 0,857, dates 0,783, 0,769 et 0,700. La phrase de Galien y est découpée dans
zéro, deux et une passe sur cinq : trois fois sur quinze pour 0.6, contre cinq
sur cinq pour 0.4.

**Ce qu'on en retient pour l'atelier.** La configuration livrée reste à la
température 0 : la température 1 ne gagne sur aucune mesure, et ses médianes
sont plutôt en dessous. Le commentaire d'`atelier.toml.exemple` qui renvoyait
la question au banc est mis à jour. Ce qui n'a pas été mesuré ici : la
température 1 avec le `top_p` 0,95 que recommande la fiche, la température 1
avec le raisonnement activé — la combinaison pour laquelle cette recommandation
est écrite —, et 335.

Les dix passes, `serie.sh`, `agreger.py` et `separer.py` sont sur le Spark dans
`atelier/banc/temperature-179-2026-11-09/`, hors suivi git, avec
`mesures-cinq.json`.

**Le raisonnement avec le plafond relevé, sur 179 (16 novembre 2026).** La
série du 8 novembre, refaite avec `max_jetons` à 65 536 pour **les trois**
conditions, et `delai_s` à 3 600 s pour qu'un appel long ne tombe pas sur le
délai. Cinq passes chacune, entrelacées par tour, quinze passes, trois heures
quarante de machine. Domaine 0.6, code de `0ec16e02`, configuration copiée
d'`atelier.toml.exemple` et relue dans les quinze `resultat.json` : une seule
hors du raisonnement — décodage guidé, température 0, `top_p` 1, graine 0,
segments de 6 000, `max_jetons` 65 536, `delai_s` 3 600 — et une seule empreinte
de consigne, `59e485596248c570`. Document identique (sha256 `957c20cf…`).

| raisonnement | extraits | rappel | noyau | précision | catégories | dates | couverture | Galien |
|---|---|---|---|---|---|---|---|---|
| désactivé | 60 [56–62] | 0,543 [0,511–0,606] | 0,707 [0,683–0,780] | 0,902 [0,800–0,919] | 0,917 [0,891–0,930] | 0,700 [0,500–0,810] | 0,643 [0,607–0,750] | 1, 1, 1, 1, 1 |
| moyen | 48 [46–54] | 0,436 [0,426–0,468] | 0,683 [0,634–0,780] | 0,870 [0,815–0,917] | 0,864 [0,780–0,925] | 0,609 [0,500–0,818] | 0,625 [0,554–0,643] | 3, 3, 3, 3, 3 |
| complet | 87 [74–91] | 0,766 [0,628–0,809] | **0,927** [0,829–0,976] | 0,816 [0,791–0,859] | 0,917 [0,898–0,945] | 0,741 [0,615–0,808] | 0,786 [0,696–0,786] | 3, 3, 3, 3, 3 |

| raisonnement | minutes par passe | jetons en sortie | jetons par appel, au plus | réponses tronquées | segments perdus |
|---|---|---|---|---|---|
| désactivé | 3,2 [3,1–3,7] | 13 410 [12 861–15 068] | 3 882 [3 680–4 320] | 0 | 0 |
| moyen | 11,5 [9,5–12,5] | 35 400 [30 626–41 198] | 11 386 [10 645–13 018] | 0 | 0 |
| complet | 29,4 [28,9–30,8] | 100 127 [97 710–103 228] | 26 987 [26 029–29 455] | 0 | 0 |

Le critère de séparation complète, sur les trois paires :

| mesure | paires séparées |
|---|---|
| temps machine, jetons en sortie | les trois : complet > moyen > désactivé |
| rappel d'ensemble, événements extraits | les trois : complet > désactivé > moyen |
| **rappel du noyau** | **complet > désactivé ; complet > moyen** |
| couverture | complet > moyen |
| précision, catégories, dates | aucune |

**Le plafond était bien la cause des troncatures.** Plus aucune réponse
tronquée, aucune nouvelle tentative, aucun segment perdu dans les quinze passes.
Le raisonnement complet demande 26 000 à 29 500 jetons par appel : 1,6 à 1,8 fois
l'ancien plafond, moins de la moitié du nouveau. Il coûte d'ailleurs moins qu'au
8 novembre, 29 minutes par passe contre 43, parce que les nouvelles tentatives
qui suivaient chaque troncature ont disparu : neuf fois le désactivé, au lieu de
quatorze.

**Le raisonnement complet relève plus du noyau que les deux autres, et c'est
séparé.** Ses cinq passes rendent 0,829 à 0,976, au-dessus des cinq du
désactivé (0,683 à 0,780) et des cinq du moyen (0,634 à 0,780). C'est le premier
écart de rappel du noyau qui se déclare sur 179 depuis que la série se fait à
cinq passes. Il ne manque aucun fait du noyau dans ses cinq passes, quand le
désactivé en manque six à chaque fois et le moyen quatre. Il relève aussi plus
d'ensemble (0,766 contre 0,543) et plus d'événements (87 contre 60).

**Ce qui tombe.** Deux énoncés du 9 novembre ne tiennent plus une fois le
plafond relevé :

- « Son rappel du noyau n'est pas séparé du désactivé » : il l'est maintenant.
  Ce qui faisait le chevauchement était la passe qui avait perdu un segment
  après trois troncatures.
- « Le complet échange de la précision contre du volume », avec une précision
  séparée sous celle des deux autres conditions : ce n'est plus séparé. Elle
  monte de 0,738 à 0,816 [0,791–0,859], et son étendue recouvre celle du
  désactivé (0,800 à 0,919) comme celle du moyen. Sa médiane reste la plus basse
  des trois, et cet écart se publie sans conclusion.

**Ce qui tient.** Le moyen ne gagne sur aucune mesure et perd face au désactivé
en rappel d'ensemble et en nombre d'événements. Il ne doit rien au plafond : sa
plus longue réponse fait 13 018 jetons, il n'avait jamais été tronqué, et ses
médianes sont celles du 8 novembre à deux centièmes près. Il en va de même pour le
désactivé (4 320 jetons au plus) : sa série et celle du 8 novembre sont la même
condition à huit jours d'écart, et aucune des sept mesures ne les sépare
(noyau 0,707 contre 0,707, précision 0,902 contre 0,886, dates 0,700 contre
0,769).

**Le seuil, encore une fois encadré.** La médiane du noyau, 0,927, et quatre
passes sur cinq dépassent 0,85. La cinquième rend 0,829 : l'étendue encadre le
seuil, et la condition n'est pas déclarée suffisante (`PROTOCOLE.md`). La
précision (0,816) et les dates (0,741) restent loin de 0,90 et de 0,95, et les
dates ne séparent aucune paire. L'hypothèse n'est donc toujours pas confirmée
sur 179. Le raisonnement complet améliore ce que le modèle relève, pas
l'exactitude des dates qu'il pose.

**La phrase de Galien.** Elle donne trois événements dans les dix passes avec
raisonnement, moyen et complet, et un seul dans les cinq passes du désactivé.
Sous raisonnement complet, l'énumération que 0.4 obtenait est retrouvée sans
toucher à la consigne 0.6. L'alerte « années citées » ne sonne sur aucune des
dix passes avec raisonnement, et sur un événement dans quatre des cinq passes
du désactivé.

Les quinze passes, `agreger.py` et `separer.py` sont sur le Spark dans
`atelier/banc/plafond-179-2026-11-16/`, hors suivi git, avec
`mesures-cinq.json`. Le script commun aux deux séries de ce jour est
`atelier/banc/serie-14-2026-11-16.sh`.

**Le raisonnement et la température sur 335 (16 novembre 2026).** Quatre
conditions, cinq passes chacune, entrelacées par tour : désactivé, moyen,
complet, puis la température 1 en raisonnement désactivé. Vingt passes, six
heures quarante-cinq de machine, lancées juste après la série précédente, avec
le même code et la même configuration : `max_jetons` 65 536, `delai_s` 3 600,
`top_p` 1, graine 0, décodage guidé, segments de 6 000, empreinte de consigne
`59e485596248c570`. Relu dans les vingt `resultat.json` : hors du raisonnement
et de la température, une seule configuration. Chaque paire comparée ne diffère
que d'un réglage. Le désactivé sert de témoin aux deux questions, raisonnement
et température. La référence de 335 ne relève que son noyau
(`exhaustive: false`) : rappel d'ensemble et précision n'y sont pas mesurables.

| condition | extraits | noyau | catégories | dates | couverture |
|---|---|---|---|---|---|
| désactivé, température 0 | 101 [96–106] | 0,892 [0,800–0,923] | 0,879 [0,865–0,893] | 0,881 [0,809–0,909] | 0,321 [0,310–0,331] |
| moyen | 71 [66–85] | 0,785 [0,708–0,846] | 0,945 [0,935–0,961] | 0,886 [0,881–0,923] | 0,233 [0,220–0,275] |
| complet | 140 [114–151] | **0,938** [0,862–0,954] | 0,952 [0,948–1,000] | 0,844 [0,809–0,891] | 0,418 [0,362–0,443] |
| désactivé, température 1 | 94 [77–105] | 0,769 [0,692–0,892] | 0,880 [0,839–0,948] | 0,875 [0,787–0,972] | 0,317 [0,247–0,328] |

| condition | minutes par passe | jetons en sortie | jetons par appel, au plus | réponses tronquées |
|---|---|---|---|---|
| désactivé, température 0 | 5,1 [4,8–5,2] | 20 998 [19 872–21 281] | 3 665 [3 252–4 087] | 0 |
| moyen | 17,6 [14,3–19,0] | 56 446 [48 193–60 835] | 9 045 [7 874–10 109] | 0 |
| complet | 54,3 [50,9–55,9] | 178 710 [171 188–184 463] | 23 654 [21 922–25 708] | 0 |
| désactivé, température 1 | 5,2 [4,6–5,6] | 20 041 [17 379–22 094] | 3 411 [3 166–5 357] | 0 |

Le critère de séparation complète, sur les six paires :

| mesure | paires séparées |
|---|---|
| temps machine, jetons en sortie | complet > moyen > les deux désactivés ; rien entre les deux températures |
| événements extraits, couverture | complet > les trois autres ; désactivé (température 0) > moyen |
| rappel du noyau | complet > moyen |
| catégories | complet > désactivé ; moyen > désactivé |
| dates | aucune |

**Le raisonnement complet franchit le seuil du noyau par toute son étendue.**
0,938 [0,862–0,954] : les cinq passes sont au-dessus de 0,85, ce qui n'arrivait
jusqu'ici qu'au 0.6 du 8 novembre sur ce document (0,908 [0,862–0,969]). Il
n'est séparé que du moyen. Face au désactivé du même jour, 0,892 [0,800–0,923],
les étendues se recouvrent, et l'écart de médianes se publie sans conclusion.
Le désactivé, lui, encadre le seuil ce jour-là. Le complet ne manque à chaque
passe qu'un seul fait du noyau, contre deux pour le désactivé et six pour le
moyen. Ses catégories sont les meilleures, 0,952, séparées du désactivé. Ses
dates ne le sont pas : 0,844, plutôt en dessous du désactivé (0,881), et loin de
0,95. Comme sur 179, le raisonnement complet relève davantage sans dater plus
juste. Avec une précision non mesurable sur ce document, aucun des trois seuils
n'est atteint ensemble.

**L'ordre des conditions se retrouve d'un document à l'autre.** Le moyen est la
pire des trois sur les deux documents. Il relève moins d'événements que le
désactivé, et une couverture plus basse ici, pour trois fois plus de machine. Sur
335, il gagne pourtant en catégories face au désactivé, ce qu'il ne faisait pas
sur 179. Le complet est en tête du noyau sur les deux, mais ne se sépare du
désactivé que sur 179. Il coûte onze fois le désactivé sur 335, neuf fois sur 179.

**La température 1 ne se sépare de la température 0 sur aucune mesure, sur 335
non plus.** Noyau 0,769 [0,692–0,892] contre 0,892 [0,800–0,923], dates 0,875
contre 0,881, couverture 0,317 contre 0,321, même coût. C'est le résultat de 179
le 9 novembre : des médianes de la température 1 au niveau ou en dessous, sans
séparation. Ce qui n'est toujours pas mesuré : la température 1 avec le `top_p`
0,95 de la fiche, et la température 1 sous raisonnement.

**La même condition, huit jours plus tard.** Le désactivé de cette série et le
0.6 du 8 novembre sont la même consigne. Seuls le code (de quelques commits) et
le plafond diffèrent, et ce plafond est un réglage que le désactivé n'approche
jamais (4 087 jetons au plus). Le noyau ne les sépare pas (0,892 contre 0,908),
les dates non plus (0,881 contre 0,816), ni les catégories. La couverture, si :
0,321 [0,310–0,331] contre 0,362 [0,341–0,401], avec 101 événements contre 114
sans séparation. C'est le premier écart complet entre deux séries de la même
condition. Le code a changé entre-temps et le serveur a pu dériver : la mesure
ne dit pas lequel des deux. Une comparaison entre séries de jours
différents ne vaut donc pas une comparaison entrelacée, ce que le protocole
supposait déjà.

**Ce qu'on en retient pour l'atelier.** La configuration livrée reste en
raisonnement désactivé et à la température 0. Le raisonnement complet est la
seule condition qui ait jamais séparé le rappel du noyau sur 179, et il franchit
le seuil du noyau par toute son étendue sur 335. Mais il coûte neuf à onze fois
plus de machine, il ne date pas mieux, et son effet sur la précision ne se
démontre ni dans un sens ni dans l'autre. Le passer par défaut ne ferait
atteindre aucun seuil ensemble, et c'est au propriétaire de juger si ce gain
de noyau vaut le coût. Le plafond d'`atelier.toml.exemple` passe en revanche à
65 536 jetons et le délai à 3 600 s : le désactivé n'en approche jamais, et qui
active le raisonnement complet avec l'ancien plafond retrouve les troncatures du
8 novembre.

Les vingt passes, `agreger.py` et `separer.py` sont sur le Spark dans
`atelier/banc/raisonnement-temperature-335-2026-11-16/`, hors suivi git, avec
`mesures-cinq.json`.

**Le raisonnement et la température sur 602, le plus long du corpus (17 et
18 novembre 2026).** #14 demandait trois scénarios de longueurs franchement
différentes. Le troisième est 602, « Humanité unie », 17 904 mots, entré dans la
liste des dix le 16 novembre comme le plus long scénario développé du corpus,
face à 3 969 mots pour 179 et 8 848 pour 335. Ce sont les quatre conditions de
335, avec cinq passes chacune entrelacées par tour : vingt passes, vingt heures
de machine. Domaine 0.6, code de `b626da17`, configuration d'`atelier.toml.exemple`
telle que la livre !400, relue dans les vingt `resultat.json` : hors du
raisonnement et de la température, une seule configuration (`max_jetons` 65 536,
`delai_s` 3 600, `top_p` 1, graine 0, décodage guidé, segments de 6 000), et une
seule empreinte de consigne, `59e485596248c570`. Pour la première fois, la
puissance du GPU est relevée chaque seconde pendant chaque passe
(`nvidia-smi`, `puissance.csv`).

**602 n'a pas de référence relue.** Son noyau, 65 événements, est celui du
brouillon de `references/brouillons/602-humanite-unie.reference.json`, écrit
sans voir d'extraction mais jamais relu (`exhaustive: false`). Le rappel du noyau
ci-dessous est donc **indicatif** : il ne porte aucun seuil, et ne se compare
qu'entre les conditions de cette série. Rappel d'ensemble et précision ne sont
pas mesurables. La couverture, le nombre d'événements et le coût ne dépendent
d'aucune référence.

| condition | extraits | noyau (brouillon) | catégories | dates | couverture |
|---|---|---|---|---|---|
| désactivé, température 0 | 387 [378–399] | 0,923 [0,908–0,954] | 0,831 [0,814–0,839] | 0,839 [0,817–0,881] | 0,788 [0,770–0,802] |
| moyen | 307 [281–325] | 0,877 [0,815–0,938] | 0,820 [0,792–0,825] | 0,830 [0,800–0,877] | 0,725 [0,689–0,730] |
| complet | 458 [433–488] | 0,938 [0,923–0,969] | 0,833 [0,820–0,852] | 0,754 [0,746–0,820] | 0,802 [0,797–0,820] |
| désactivé, température 1 | 349 [330–376] | 0,892 [0,862–0,938] | 0,776 [0,705–0,807] | 0,810 [0,789–0,857] | 0,752 [0,707–0,770] |

| condition | minutes par passe | jetons en sortie | jetons par appel, au plus | puissance GPU | énergie GPU par passe |
|---|---|---|---|---|---|
| désactivé, température 0 | 21,6 [21,2–23,4] | 91 128 [89 934–97 648] | 7 484 [6 656–7 728] | 36,9 W [36,7–37,7] | 13,3 Wh [13,0–14,7] |
| moyen | 52,1 [50,9–54,4] | 172 546 [161 253–181 077] | 14 461 [13 560–16 635] | 37,8 W [36,8–38,7] | 33,4 Wh [31,8–34,3] |
| complet | 146,6 [139,8–148,8] | 510 357 [488 581–517 436] | 35 143 [32 127–35 998] | 37,0 W [36,9–38,1] | 91,7 Wh [86,1–93,0] |
| désactivé, température 1 | 21,9 [21,0–22,7] | 87 002 [80 960–90 258] | 7 514 [6 867–7 816] | 37,1 W [36,8–37,3] | 13,5 Wh [13,1–14,0] |

Aucune réponse tronquée, aucun segment perdu. Une seule nouvelle tentative, sur
une passe de la température 1. Le plus long appel du complet, 35 998 jetons,
reste à 55 % du plafond.

Le critère de séparation complète, sur les six paires :

| mesure | paires séparées |
|---|---|
| temps machine, jetons en sortie, énergie | complet > moyen > les deux désactivés ; rien entre les deux températures |
| événements extraits | les six : complet > désactivé (température 0) > température 1 > moyen |
| couverture | complet > moyen ; complet > température 1 ; désactivé > moyen |
| catégories | désactivé (température 0) > température 1 ; complet > température 1 |
| noyau (brouillon), dates | aucune |

**Sur le document le plus long, le raisonnement ne paie pas.** Le complet extrait
plus d'événements que tous les autres, 458 contre 387, mais il ne se sépare du
désactivé ni sur le noyau (0,938 contre 0,923), ni sur la couverture, ni sur
les catégories, et ses dates ont la plus basse médiane, 0,754 contre 0,839, sans
séparation. Le désactivé est la seule condition qui ne manque aucun fait du
noyau dans ses cinq passes, quand le complet en manque un et le moyen deux. Le
complet coûte sept fois plus de temps et d'énergie : 2 h 27 et 92 Wh de GPU par
passe, contre 22 minutes et 13 Wh. Le moyen perd face au désactivé en couverture
et en nombre d'événements, pour 2,5 fois son énergie.

**La température 1 perd, pour la première fois de façon séparée.** Sur 602, la
température 1 extrait moins d'événements que la température 0 (349 contre 387)
et a de moins bonnes catégories (0,776 contre 0,831), et ces deux écarts sont
séparés. Sur 179 et sur 335, ses médianes étaient déjà au niveau ou en dessous,
mais sans séparation. L'écart ne se déclare que sur le document le plus
long, dix-neuf segments contre cinq et dix. Une hypothèse, non mesurée : le tirage
plus dispersé de chaque segment s'y additionne sur un plus grand nombre de
segments.

**La puissance ne dépend pas de la condition.** 37 W en moyenne, à un watt près,
dans les quatre conditions et les vingt passes, comme les 35,8 W relevés sur la
démonstration le 6 novembre. Le GPU tourne à plein quelle que soit la
condition, et l'énergie suit donc exactement le temps machine. Cela ne couvre
que le GPU : la machine entière demande un wattmètre (`PROTOCOLE.md`).

**Les trois documents ensemble, pour la question de #14.** Le raisonnement
paie-t-il son coût en temps sur une extraction descriptive ?

- Le **moyen**, jamais : sur les trois documents, il coûte deux fois et demie à trois
  fois et demie le désactivé, ne gagne sur aucune mesure de rappel, et perd
  partout en nombre d'événements. Son seul gain séparé, les catégories de 335,
  ne se retrouve pas ailleurs.
- Le **complet** sépare le rappel du noyau du désactivé sur un seul des trois
  documents, 179, le plus court, aux paragraphes les plus longs, et celui où le
  désactivé relève le moins (0,707). Sur 335 et sur 602, où le désactivé relève
  déjà 0,89 à 0,92 du noyau, l'écart ne se déclare pas. Il extrait toujours
  davantage, ne date jamais mieux, et coûte sept à onze fois le désactivé.
- La **température 1** ne gagne nulle part, et perd de façon séparée sur le
  document le plus long.

La configuration livrée, raisonnement désactivé et température 0, est donc la
bonne sur les trois documents. Le raisonnement complet reste à réserver à un
document que le désactivé relève mal, comme 179, en acceptant son coût, et il
n'y suffit toujours pas : sur aucun des trois, les seuils ne sont atteints
ensemble.

Les vingt passes, `agreger.py`, `separer.py` et le script de série
`atelier/banc/serie-602-2026-11-17.sh` sont sur le Spark dans
`atelier/banc/raisonnement-temperature-602-2026-11-17/`, hors suivi git, avec
`mesures-cinq.json`.

**La confrontation au prototype v0.1 (10 novembre 2026).** L'archive
`atelier_uchronies_spark_v0.1.zip` a été déposée le 9 novembre au soir. Elle
contient un seul script de 303 lignes (`atelier_uchronies.py`), quatre tests
`unittest`, un exemple synthétique et un README qui avertit qu'aucune exécution
sur le Spark n'a eu lieu. Les quatre tests passent (Python 3.12) ; ils
vérifient la lecture du JSON, le découpage et la normalisation, jamais un appel
au modèle. Le script a donc été lu ligne à ligne contre le code d'ici, puis
lancé sur le vrai serveur : une passe tel que livré, puis cinq passes avec une
seule modification — `chat_template_kwargs = {"enable_thinking": false}` ajouté
à sa requête, soit le raisonnement désactivé —, entrelacées avec cinq passes de l'atelier sur 179. Ce sont
deux chaînes entières que la série compare, pas une variable : le prototype
tourne à température 0,1, sans graine ni décodage guidé, avec des unités de
12 000 caractères et `max_tokens` 6 000 ; l'atelier tourne au code de
`89f579c7`, domaine 0.6 (empreinte `59e485596248c570`, relue dans les cinq
`resultat.json`), `atelier.toml.exemple` tel quel. Le prototype est noté par le
banc après localisation de chacun de ses extraits dans le document par
`verification.localise` ; un extrait introuvable ne reçoit aucune provenance et
compte parmi les trouvés, jamais parmi les appariés.

Ce qui tombe :

- **Tel que livré, le prototype ne tourne pas.** Il ne règle pas
  `enable_thinking`, et le gabarit du modèle raisonne par défaut. Sur la
  deuxième unité de 179, les 6 000 jetons de sortie partent tous en
  raisonnement (`reasoning_tokens` 6 000, `finish_reason` `length`), la réponse
  est vide, et le script s'arrête sans rien écrire, première unité comprise.
  Observé dans la passe, puis rejoué une fois sur cette unité avec le même
  résultat.
- **Raisonnement désactivé, deux passes sur cinq sont perdues entières.** Sans
  raisonnement, c'est la réponse elle-même qui ne tient plus : la deuxième unité
  (paragraphes 38 à 75, 11 973 caractères) demande plus que le budget de
  6 000 jetons : rejouée deux fois seule, elle est tronquée les deux fois, quand
  les deux autres unités finissent normalement. Le prototype ne lit pas
  `finish_reason`, ne réessaie pas et ne garde rien en cache : une unité
  tronquée fait perdre tout le document. L'atelier, sur ses cinq passes, n'en
  perd aucune ; ses segments font moitié moins, son plafond est de 16 384
  jetons, et un segment qui échoue est réessayé puis compté, sans emporter les
  autres.
- **Aucune date exploitable.** Sur les 113 événements des trois passes
  abouties, le prototype ne remplit jamais `date_debut` ni `date_fin` : sa
  consigne n'autorise une date ISO que « explicitement justifiée », et le modèle
  s'en tient à `date_originale`, du texte (« 37 av. J.-C. »). Sans date normée,
  ni frise ni chronologie ; son exactitude des dates vaut 0 dans le banc. Sa
  précision prend aussi une valeur hors de son propre vocabulaire (`saison`),
  que rien ne contrôle.
- **Une provenance invérifiable.** L'unité de provenance du prototype couvre
  jusqu'à 38 paragraphes de 179 (les paragraphes 38 à 75, 11 973 caractères), et son extrait n'est pas
  vérifié — le README le dit. Dans les trois passes abouties, 5 extraits sur
  113 ne se retrouvent pas dans le document ; l'atelier les aurait rejetés.
- **Sa lecture du JSON, plus tolérante, ne corrige rien de mesuré.** Elle
  décode le premier objet et ignore la prose qui suit, là où `lit_json` échoue
  si cette prose contient une accolade (essai sur six réponses fabriquées).
  Mais les journaux des cent passes du banc, toutes séries confondues, comptent
  678 appels de segment : 649 valides et 29 tronqués, aucune réponse rejetée
  pour sa forme. Il n'y a rien à reprendre là sans un défaut observé.

Les mesures, médiane [étendue], cinq passes pour l'atelier et trois pour le
prototype, puisque deux n'ont rien rendu :

| condition | passes rendues | extraits | rappel | noyau | précision | dates | couverture | Galien | temps réel (s) |
|---|---|---|---|---|---|---|---|---|---|
| atelier 0.6 | 5 / 5 | 58 [42–80] | 0,532 [0,372–0,670] | 0,732 [0,537–0,805] | 0,833 [0,741–0,893] | 0,739 [0,632–0,800] | 0,679 [0,554–0,786] | 1, 1, 1, 1, 1 | 204 [153–231] |
| prototype, raisonnement désactivé | 3 / 5 | 39 [31–43] | 0,330 [0,287–0,404] | 0,488 [0,463–0,585] | 0,871 [0,795–0,884] | 0 | 0,518 [0,500–0,589] | 3, 1, 3 | 124 [103–134] |

Le critère de séparation ne s'applique pas : il demande cinq passes de chaque
côté, et le prototype n'en a rendu que trois. Rien n'est donc déclaré entre les
deux. Les étendues se recouvrent d'ailleurs sur chaque mesure de qualité sauf
les dates, où le prototype vaut 0 faute de date normée.
Les catégories ne sont pas dans le tableau : le prototype n'en a que trois et
ignore `contexte_historique`, si bien que son exactitude des catégories ne se
compare pas.

Un seul fait y situe une piste, sans la conclure. La phrase de Galien (§ 5,
règle d'énumération) se découpe en trois événements dans deux des trois passes
du prototype, et dans aucune des cinq passes de l'atelier en 0.6 de cette
série — deux sur cinq le 8 novembre, dans la série du raisonnement. La consigne du
prototype n'a pas de paragraphe sur le changement d'état collectif ; c'est ce
paragraphe que le diagnostic accuse de défaire le découpage. Trois passes ne
démontrent rien, et le code signale déjà le défaut.

Ce qui tient, et ce qu'il reste à reprendre :

- **Les images.** C'est la seule capacité du prototype que l'atelier n'a pas :
  avec `--vision`, chaque page PDF est rendue en PNG (1 280 pixels de large au
  plus) et jointe au message comme `image_url` en `data:`, et une image seule
  est acceptée. L'atelier, lui, refuse un PDF sans texte. Le chemin est court
  et la forme de requête est la bonne pour l'API Chat Completions, mais il n'a
  jamais été essayé sur le serveur, et il repose sur PyMuPDF, sous AGPL-3.0,
  quand l'atelier s'en tient à des dépendances permissives (`jsonschema` MIT,
  `pypdf` BSD-3-Clause). À reprendre : l'idée et la requête, avec un rendu de
  page sous licence permissive, et une mesure sur un PDF scanné avant de rien
  affirmer.
- **La découverte du modèle** par `/v1/models` quand le serveur n'en sert
  qu'un : commode, mais l'atelier a un nom fixe, celui de la recette vLLM, et
  `atelier sonder` lit déjà la liste. Rien à reprendre sans besoin.
- **Déjà couverts par l'atelier, et mieux :** la séparation entre une mention
  et une participation (une entité citée seule, non rattachée à un événement),
  l'interdiction d'inventer une date ou un lien de cause, les incertitudes
  (`incertitude` et `manques`), le refus d'un serveur distant — plus strict
  dans le prototype, qui refuse même un réseau privé, mais l'atelier doit
  joindre le Spark depuis le poste et ne l'accepte que sur réseau privé ou par
  nom listé. La consigne du prototype ne dit pas au modèle de ne pas suivre les
  instructions du document ; celle de l'atelier le dit.

Les passes, `serie.sh`, `passe.sh`, `noter_prototype.py`, `agreger.py`,
`separer.py`, les deux sondes et `mesures-cinq.json` sont sur le Spark dans
`atelier/banc/prototype-v01-2026-11-10/`, hors suivi git, avec le prototype et
sa copie modifiée.

Ce qui reste non mesuré : les images, le PDF scanné, le raisonnement complet
sans plafond qui le tronque, l'énergie de la machine complète, et la précision
sur un document du corpus, qui demande une référence exhaustive.

**La lecture des images (10 novembre 2026).** C'était la seule capacité du
prototype v0.1 qui manquait à l'atelier. Elle est reprise sans PyMuPDF :
`atelier transcrire` prend une image de page (PNG, JPEG), envoyée telle quelle,
ou un PDF scanné, dont pypdf extrait l'image de chaque page (Pillow en décode
les images, sous licence HPND). Chaque page part au modèle en `image_url`
`data:`, une requête par page, avec une consigne de transcription (empreinte
`b5af1d20045961e3`). Le code recolle ensuite les pages en un Markdown, et
`atelier extraire` traite ce Markdown comme n'importe quel document. Le modèle
lit et le code vérifie, mais la vérification se fait contre la transcription :
une citation n'est plus contrôlée contre la page elle-même.

Ce que le serveur accepte, relevé le 10 novembre 2026 (vLLM
`0.32.0rc1.dev190`, modèle `nemotron-3.5-super-vl`, `max_model_len`
1 048 576, aucune option `--limit-mm-per-prompt`). Une image PNG en `data:`
passe sans réglage. Quarante images dans une même requête passent aussi. Une
page coûte au plus 3 288 jetons d'entrée, plafond atteint dès 1 654 × 2 339
pixels (A4 à 200 points par pouce) : au-delà, c'est le serveur qui réduit
l'image. Un essai, raisonnement désactivé, avec une consigne réduite à
« Transcris exactement le texte de cette image », a rendu un préambule en
anglais avant le texte. Le code pose donc une alerte sur une réponse qui
commence par un commentaire, comme sur une réponse tronquée, une page vide ou
un passage déclaré `[illisible]`.

*Le document mesuré.* Le corpus ne contient aucun PDF scanné. 179 a donc été
rendu en un : son texte imprimé (`scenario.md` moins l'emphase et la cible
des liens, titres en gras de trois tailles), sur 9 pages A4 à 200 points par
pouce, dégradées par une graine fixe (rotation d'au plus 0,6°, flou,
contraste réduit, bruit uniforme) et enregistrées en JPEG de qualité 55, sans
couche texte. Les images sont identiques d'un rendu à l'autre ; seule la date
du PDF change. La dégradation reste légère : ce n'est pas un vrai scan, mais
c'est un document dont on connaît le texte au caractère près. Une écriture
manuscrite, une mise en page en colonnes, des tableaux ou des notes ne sont
pas mesurés.

*Étape A : la fidélité de la lecture*, mesurée par le code contre le texte
imprimé, sur cinq transcriptions (une par tour de la série B, même
configuration que l'extraction) :

| Mesure (9 pages, 25 354 caractères, 3 901 mots) | Médiane [étendue] |
|---|---|
| Erreur caractère, brute | 0,16 % [0,10–0,23] |
| Erreur caractère, normalisée (apostrophes, guillemets, marques Markdown, espaces) | 0,02 % [0,01–0,02] |
| Erreur mot, normalisée | 0,10 % [0,05–0,10] |
| Nombres perdus ou ajoutés, années comprises (45 dans le texte) | 0 dans les cinq lectures |
| Mots à majuscule perdus (373) | 1 [0–2] : Cnésus lu Cnèsus 3 fois sur 5, Lucceius lu Luceius 1 fois |
| Titres lus comme un paragraphe (25 titres) | 2 [0–3] : « V. 40-117 » et « VI. 117-161 » dans 4 lectures sur 5 |
| Niveaux de titre faux | 16 [15–18] |
| Temps machine, 9 pages | 95,6 s [94,9–104,5] |
| Alertes du code | aucune |

La lecture du texte courant est presque exacte, et rien ne s'y perd des
années. La structure, elle, ne se lit pas : le modèle ne voit qu'une page à la
fois et choisit les niveaux de titre d'après cette seule page, si bien que la
hiérarchie que `segmente` transmet au modèle (« Chapitre en cours ») est fausse
pour près de deux titres sur trois.

*Étape B : l'extraction complète*, cinq passes par condition, passes
entrelacées par tour (lecture, source, rendu, vl), code `c625c94e`.
`atelier.toml.exemple` y est pris tel quel, une configuration relue identique
dans les vingt fichiers de la série : décodage guidé, raisonnement désactivé,
température 0, graine 0, segments de 6 000. Le domaine 0.6 a l'empreinte
`59e485596248c570` dans les quinze `resultat.json`. Les trois documents
s'appellent `scenario.md`, parce que le nom du fichier entre dans le message
envoyé au modèle. *source* est `scenario.md` du corpus ; *rendu*, le texte
imprimé sur les pages ; *vl*, la transcription du tour. Les provenances de
rendu et vl sont reportées sur `scenario.md` par alignement des mots : sur les
94 citations de la référence, le report s'écarte d'un caractère au plus. Le
banc compare donc les trois conditions à la même référence et sur les mêmes
paragraphes. « Hors source » est la part des événements retenus dont la
citation, vérifiée contre le texte extrait, est introuvable dans
`scenario.md`.

| Condition | Extraits | Rappel | Noyau | Précision | Catégories | Dates | Couverture | Hors source | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| source | 68 [49–72] | 0,617 [0,489–0,670] | 0,780 [0,659–0,829] | 0,875 [0,824–0,939] | 0,929 [0,891–0,937] | 0,727 [0,636–0,760] | 0,679 [0,554–0,714] | 0 | 3,4 [3,1–3,7] |
| rendu | 56 [52–64] | 0,500 [0,436–0,543] | 0,659 [0,585–0,707] | 0,827 [0,774–0,839] | 0,884 [0,854–0,922] | 0,700 [0,667–0,857] | 0,625 [0,536–0,643] | 0 | 3,0 [2,7–3,3] |
| vl | 63 [60–85] | 0,585 [0,543–0,649] | 0,780 [0,732–0,780] | 0,869 [0,671–0,917] | 0,912 [0,863–0,927] | 0,739 [0,550–0,850] | 0,679 [0,661–0,768] | 0,033 [0,024–0,066] | 3,6 [3,5–3,8] + 1,6 de lecture |

Ce qui tient, à séparation complète des séries de cinq :

- **Rien ne sépare vl de source** sur les sept mesures de qualité. Le noyau a
  la même médiane, 0,780, et les étendues se recouvrent partout. Lire 179 dans
  un PDF scanné plutôt que dans son Markdown ne coûte rien de mesurable à
  l'extraction.
- **Des citations fausses passent la vérification** : 3,3 % [2,4–6,6] des
  événements retenus en vl citent un texte qui n'est pas celui du document,
  contre 0 en source et en rendu (séparé face aux deux). Ce sont les erreurs de
  lecture, recopiées dans la citation et donc retrouvées dans la transcription.
  « Conseigne » pour « consigne » revient dans les cinq passes. « Des champs
  changent de mains » pour « des camps » aussi : le mot est plausible, il change
  le sens, et c'est une minuscule. Cnèsus et Luceius complètent la liste.
- vl dépasse rendu en rappel du noyau (0,780 contre 0,659) et en couverture
  (0,679 contre 0,625), au prix de plus de temps machine et de jetons en
  sortie. **Cet écart n'est pas interprété.** Rendu est exactement le texte que
  vl lit, moins les erreurs de lecture, et rien ne dit pourquoi le texte
  exact ferait moins bien : vl en diffère surtout par ses titres faux et ses
  apostrophes droites. Ce sont aussi vingt-sept comparaisons (trois paires,
  neuf mesures) à 2/252 chacune. Rendu ne se sépare de source sur rien.

Ce qui tombe : rien de ce qui avait été affirmé, puisque rien ne l'avait été.
Mais la crainte qui motivait la mesure — que la transcription perde des années
ou des noms — ne se vérifie pas sur ce document : aucune année n'est perdue en
cinq lectures, et un seul nom propre est mal lu, de façon régulière. Les
noyaux de source (0,780) et de 0.6 dans la série du 7 novembre (0,659), même
configuration, rappellent qu'on ne compare qu'à l'intérieur d'une série.

*L'alerte candidate, mesurée avant d'être écrite.* Deux lectures du même PDF,
et le code signale les mots sur lesquels elles divergent : c'est la seule
alerte qui ne demande pas le texte d'origine. Sur les vingt paires ordonnées
des cinq lectures, elle signale 40 des 136 erreurs de mot (29 %), et autant de
mots justes, qui sont les erreurs de l'autre lecture. Pour les mots à
majuscule : 20 erreurs sur 32. À température 0, les erreurs de lecture sont
systématiques (« champs », « conseigne », « Cnèsus » reviennent d'une lecture à
l'autre), et une seconde lecture identique les répète au lieu de les
contredire. Elle n'est donc pas retenue.

Proposition :

1. **Retenir la voie mesurée, transcription puis extraction.** Elle garde une
   citation vérifiable contre un texte, et ne perd rien de mesurable sur 179.
   Envoyer les images directement à l'extraction n'a pas été mesuré, et le
   serait au prix d'un gros chantier : plus aucune position en caractères, plus
   aucune citation vérifiable par le code. Rien ne le justifie après cette
   mesure.
2. **Dire dans le résultat que la vérification porte sur une transcription.**
   Sur 179, 3 % des citations retenues en ont besoin, et le code ne peut pas
   savoir lesquelles. Fait le même jour, sans nouvelle consigne ni nouvelle
   mesure, puisque c'est du code déterministe. `atelier transcrire` enregistre
   l'empreinte du texte qu'il écrit. `atelier extraire`, sur un
   `*.transcription.md`, reprend la mesure voisine et inscrit dans chaque
   provenance les pages qu'elle touche — les deux pour une citation à cheval
   sur une coupure de page. Il pose sur chaque événement une alerte qui
   renvoie le correcteur à l'image de cette page. Si la mesure manque, ou si
   la transcription a changé depuis, aucune page n'est nommée, et l'alerte et
   le rapport le disent.
3. **Ne pas écrire d'alerte sur les années ou les noms perdus** : on ne voit
   aucune perte d'année à corriger, et l'alerte par double lecture ne trouve
   qu'un peu moins d'un tiers des erreurs, pour autant de fausses alertes. Une
   vraie contre-lecture demanderait une seconde lecture indépendante (une
   autre température, ou un OCR), à mesurer avant d'être proposée.
4. **La structure reste à reprendre**, et c'est le défaut le plus net de la
   lecture : le texte des titres est lu, mais deux deviennent des paragraphes
   et les niveaux sont faux. Deux
   remèdes, à mesurer chacun : envoyer toutes les pages en une requête (le
   serveur en accepte quarante), ou ramener les niveaux par le code, en
   reconnaissant le motif des titres de chapitre (« I. », « II. »…) propre au
   corpus.

Le rendu (`rendre.py`), la série (`serie.sh`), `lire.py`, `agreger.py`,
`separer.py`, `lectures.json`, `mesures-cinq.json` et les vingt passes sont sur
le Spark, dans `atelier/banc/images-179-2026-11-10/`, hors suivi git.

Ce qui reste non mesuré : un vrai scan (manuscrit, colonnes, tableaux,
dégradation forte), un autre document que 179, les images envoyées à
l'extraction sans transcription, et la température recommandée par la fiche
pour la vision (0,6).

## 6. Architecture minimale retenue

```text
               ┌──────────── atelier (Python, CPU) ─────────────┐
document ──►   │ lecture → segmentation → [modèle] extraction   │ ──► resultat.json
               │   → vérifications déterministes → assemblage   │ ──► rapport.md
               │   journal.jsonl · cache de reprise · banc       │ ──► banc.json
               └───────────────────────┬────────────────────────┘
                                       │ HTTP local (OpenAI)
                               vLLM + Nemotron (GPU GB10)
```

Correspondance avec les six fonctions demandées, à ce stade :

| Fonction | Réalisation actuelle |
|---|---|
| Coordinateur | Enchaînement déterministe d'étapes (`Atelier.traite`), sans modèle. |
| Chercheur | Le modèle, segment par segment, sous consigne descriptive. |
| Analyste | Code : dates, chronologie, doublons, contradictions. |
| Développeur | Absent : non nécessaire à ce premier pipeline. |
| Rédacteur | Code : rapport Markdown. |
| Vérificateur | Code : schéma, citations, dates, entités. Un second passage du modèle pourra s'y ajouter, mais seulement comme critique, et jamais à la place de ces contrôles. |

Les fonctions ne deviendront des « agents » à base de modèle que lorsqu'une
mesure montrera qu'un contrôle déterministe ne suffit pas.

## 7. Prochaines étapes, dans l'ordre

1. ~~Sur le Spark : audit, démarrage de la recette vLLM, `atelier sonder`.~~
   Fait le 6 novembre 2026 (§ 5).
2. ~~Aligner le domaine sur le glossaire.~~ Fait le 6 novembre 2026 : le
   domaine suit la section 4 du glossaire (0.2, puis 0.3 après mesure). ~~Confronter ce code au
   prototype v0.1.~~ Fait le 10 novembre 2026 (§ 5) : tel que livré, il ne
   tourne pas sur le Spark ; raisonnement désactivé, il perd deux passes sur cinq
   et ne rend aucune date normée. ~~Seule sa lecture des images est à reprendre,
   sans PyMuPDF et après mesure.~~ Reprise et mesurée le 10 novembre 2026 sur 179
   rendu en PDF scanné (§ 5) : `atelier transcrire` lit presque sans faute
   (0,02 % d'erreur caractère normalisée, aucune année perdue), et rien ne
   sépare l'extraction de la transcription de celle du Markdown. Mais 3 % des
   citations retenues recopient une erreur de lecture, et les niveaux de titre
   sont faux. ~~Le renvoi de chaque citation à sa page~~ : fait le même jour,
   chaque événement extrait d'une transcription porte la page de l'image où le
   contrôler. Restent la structure des titres et un vrai scan.
3. ~~La série des consignes du domaine, de 0.1 à 0.6, à cinq passes par
   condition.~~ Faite le 7 novembre 2026 au soir sur 179, à configuration fixe
   et passes entrelacées (§ 5) : des cinq pas de la série, trois seulement
   produisent un effet qui survive face à leur devancière. ~~La même série
   sur 335.~~ Faite le 8 novembre 2026 : seul le glossaire y sépare face à sa
   devancière, la règle d'énumération et le changement d'état collectif n'y
   séparent rien, et 0.6 dépasse 0.4 en couverture et en nombre d'événements
   sans qu'aucune mesure la place en dessous (§ 5). Restent, chacun demandant
   ses cinq passes : ~~le raisonnement désactivé, moyen et complet~~ — mesuré
   sur 179 le 9 novembre 2026 (§ 5) : le moyen coûte 3,4 fois plus de machine
   et ne gagne rien, le complet 14 fois plus, perd de la précision et tronque
   ses réponses au plafond de 16 384 jetons ; son rappel du noyau, 0,902
   [0,659–0,927], n'est pas séparé du désactivé. ~~À refaire avec un plafond
   relevé pour les trois conditions, puis sur 335~~ — fait le 16 novembre 2026
   à 65 536 jetons (§ 5) : plus aucune troncature ; sur 179, le complet sépare
   le rappel du noyau des deux autres, 0,927 [0,829–0,976], mais encadre le
   seuil, et sa précision n'est plus séparée ; sur 335, il franchit le seuil du
   noyau par toute son étendue, 0,938 [0,862–0,954], sans se séparer du
   désactivé. ~~Un troisième scénario de longueur franchement différente (#14)~~
   — 602, le plus long du corpus, mesuré les 17 et 18 novembre 2026 (§ 5), contre
   un noyau de brouillon non relu : le complet ne s'y sépare du désactivé sur
   aucune mesure de rappel. Sur les trois documents, il coûte sept à onze fois
   le désactivé et ne date pas mieux, et le moyen reste la pire des trois
   conditions. La puissance du GPU, relevée sur 602, ne dépend pas de la
   condition (37 W) : l'énergie suit le temps machine —, et
   ~~la température 0 contre 1~~ — mesurée sur 179 le 9 novembre 2026, sur 335
   le 16 et sur 602 le 17 (§ 5) : la température 1 ne gagne sur aucun des
   trois documents, et sur 602 elle perd de façon séparée en catégories et en
   nombre d'événements ; la configuration livrée reste à 0. Non mesurés : `top_p` 0,95 et la
   température 1 sous raisonnement. ~~La date plus fine que sa formulation~~
   (« 1761 à 1774 » rendu `1761-12-31`) : ramenée par le code à la précision
   écrite le 8 novembre 2026, avec une alerte (§ 5).
4. Constituer les dix références corrigées à la main (voir `PROTOCOLE.md`).
   La liste des dix a été contrôlée le 9 novembre 2026 contre le corpus
   développé : mesurée en mots et non en lignes, aucun n'est dans le dixième
   le plus long, et 830 n'y apporte aucune difficulté propre ; l'amendement
   qui met 602 à sa place a été validé par le propriétaire le 16 novembre
   2026, et la liste est figée dans `PROTOCOLE.md`.
   Deux références existent : `references/179-varron.reference.json`,
   exhaustive, et
   `references/335-henri-iv.reference.json`, limitée à son noyau. Les seuils de
   `PROTOCOLE.md` portent désormais sur le rappel du noyau : sur 179, à cinq
   passes, la meilleure médiane de la série des six consignes est 0,659 pour un
   seuil de 0,85, et le raisonnement complet, plafond relevé, porte la médiane
   à 0,927, mais son étendue [0,829–0,976] encadre le seuil, avec 0,816 de
   précision et 0,741 de dates ; sur 335, à
   cinq passes, 0.6 rend 0,908 [0,862–0,969], seuil franchi par toute
   l'étendue, et le raisonnement complet 0,938 [0,862–0,954], mais leurs dates
   restent à 0,816 et 0,844 et la précision n'y est pas
   mesurable. Aucun document ne franchit les trois seuils ensemble.
   L'appariement reste un contre un : une fusion compte en manque, et le banc
   la nomme à part depuis le 8 novembre 2026 (§ 5). Sur 179, elle fait un tiers
   des manques du noyau de 0.6 ; sur 335, presque aucun. Huit brouillons de
   noyau, non relus, attendent dans `references/brouillons/` (210, 602, 705,
   1109, 1201, 1412, 1519, 1604 ; 602 remplace 830 dans la liste des dix) :
   écrits sans voir d'extraction, ils ancrent pourtant le relecteur comme une
   ébauche, et leur README dit comment mesurer ce biais avant de s'y fier. Le
   17 novembre 2026, chacun a été contre-lu par une autre instance de Claude
   qui avait d'abord écrit son propre noyau sans l'ouvrir : 104 écarts
   maintenus après relecture du passage, dont 51 jalons possiblement oubliés,
   sont ajoutés à leurs `a_relire`. L'un d'eux, dans 210, appliquait la règle
   « au plus un événement par phrase », remplacée le 18 novembre 2026 par un
   événement par fait (point 3 de `PROTOCOLE.md`) : il est réécrit, et il
   reste 103 écarts. Les deux noyaux ne partagent que 22 à
   58 attendus selon le document, et sur 602 la contre-lecture en relève 128
   contre 65 : la frontière du noyau reste à tracer par le relecteur, et
   cette contre-lecture, faite par le même modèle, ne vaut pas accord entre
   humains.
5. ~~La phrase qui énonce plusieurs faits datés sans donner plus d'un
   événement.~~ ~~La transformation collective sans date.~~ Faits le 7 novembre
   2026 : consignes 0.4 puis 0.5 et son garde-fou 0.6. À cinq passes, la règle
   d'énumération et le changement d'état collectif séparent chacun une paire
   face à leur devancière ; le garde-fou de date n'en sépare aucune (§ 5). L'absence énoncée a été
   essayée le même jour, dans deux rédactions, et non retenue : la mesure
   montre surtout que la place d'une règle dans la consigne pèse plus que son
   contenu, ce qui justifiait de refaire l'étape 3 avant d'ajouter une règle. ~~La citation qui franchit une frontière de phrase.~~ Mesurée
   et signalée par le code le 7 novembre 2026, sans toucher à la consigne.
   ~~Le découpage des énumérations.~~ Il n'était pas intermittent : à cinq
   passes il opère cinq fois sur cinq en 0.4 et zéro fois sur cinq en 0.6 — deux
   sur cinq dans la série du raisonnement, même condition, le lendemain soir,
   et une sur cinq dans celle de la température le 9 novembre —, et
   c'est le paragraphe du changement d'état collectif qui le défait. Trois
   candidates ont été mesurées le 7 novembre 2026 au soir — la règle déplacée,
   une phrase de frontière, le paragraphe déplacé — et aucune ne le retrouve
   (§ 5). Le conflit est de fond, pas de place, donc le défaut est passé au
   code : une citation qui donne plusieurs années pour un événement sans date
   reçoit une alerte. L'arbitrage entre les dates fiables de 0.4 et le rappel du
   noyau de 0.6 a été tranché le 8 novembre 2026 en faveur de 0.6 : ni le rappel
   du noyau ni les dates ne séparent ces deux conditions, et la seule mesure qui
   les sépare, le rappel d'ensemble, le fait au bénéfice de 0.6. Rien ne commande
   donc de revenir en arrière, et la perte qui subsiste est signalée. La série sur
   335 ne la rouvre pas : aucune mesure n'y place 0.4 au-dessus de 0.6, et 0.6
   la dépasse en couverture et en nombre d'événements.
6. ~~Interface Web locale : consultation, correction et export des résultats.~~
   Faite le 9 novembre 2026 : `atelier interface`, un serveur de la
   bibliothèque standard sur la boucle locale, qui lit les résultats existants
   sans appeler le modèle. Les décisions du correcteur (valider, rejeter,
   recatégoriser, redater, redécrire) vivent dans un `corrections.json` à part
   et s'appliquent à l'export, que le code revérifie : une date posée à la main
   que le paragraphe n'écrit pas reçoit une alerte, et la correction ne peut
   pas rendre le résultat non conforme au schéma. Elle est testée contre le
   faux modèle et a été ouverte sur une passe réelle de 179 (0.6, 53
   événements) ; personne ne s'en est encore servi pour corriger un document
   entier, donc rien n'est mesuré de son coût en temps de relecture. Elle ne
   produit volontairement pas de référence : une référence s'écrit sans voir
   d'extraction (`PROTOCOLE.md`). Les trois corrections qui restaient hors de
   son champ y sont entrées le 16 novembre 2026 (#30) : corriger les entités
   (valider, rejeter, renommer, retyper, fondre), scinder un événement fondu en
   parties qui citent chacune son paragraphe, et ajouter un événement que le
   modèle a omis. Le code les vérifie comme il vérifie le modèle : une citation
   saisie doit se trouver dans le texte, une seule fois, à l'enregistrement et
   de nouveau à l'export, et reçoit les mêmes alertes ; un nom d'entité posé à
   la main doit être écrit dans le document. Elles ne sont testées que sur la
   démonstration, et rien n'est mesuré de leur usage.
7. ~~Les entités en double (#15).~~ Fait le 8 novembre 2026 : un nom court
   de personnage rejoint le seul nom long qu'il termine (§ 5). Reste ouverte
   l'instabilité des institutions, États, œuvres et techniques d'une passe à
   l'autre, qui tient à la définition de l'entité nommée dans la consigne et
   demanderait, pour être réduite, une rédaction mesurée à cinq passes.
