# Diagnostic technique — phase 1

Date : 6 novembre 2026. Ce document sépare strictement **ce qui a été vérifié**,
**ce qui est documenté par une source** et **ce qui reste à mesurer**.

## 1. Ce qui n'a pas pu être audité

| Élément | Situation | Étape bloquante |
|---|---|---|
| `atelier_uchronies_spark_v0.1.zip` | Absent de la session. | Déposer l'archive (dans le dépôt ou en pièce jointe). Le code d'ici devra être confronté au prototype : reprendre ce qui y fonctionne, ne pas dupliquer. |
| `Glossaire_Uchronies_v0.1.pdf` | Déposé le 6 novembre 2026. | `domaines/uchronies.toml` suit sa section 4 depuis la version 0.2 du domaine. |
| Licence OpenMDW-1.1 | Texte non consulté (site injoignable depuis la session). | La lire avant tout usage autre que personnel, en particulier ses obligations de redistribution et d'usage. |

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
  commercial ou non commercial possible, mais la licence elle-même reste à lire
  (voir § 1).

**Incohérences relevées dans la fiche** : le tableau de déploiement annonce
pour le Spark un MTP à 5 jetons de brouillon, alors que la recette vLLM du
Spark utilise LiLiCorr avec 7 jetons spéculatifs. De plus, le titre
« 1× DGX Spark » de la section vLLM précède une commande `sglang serve`. Il
faudra donc tester la recette plutôt que la recopier.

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

Ce qui n'est pas mesuré, et qu'il faut dire : **les comptes ont chuté de moitié**
et rien ici ne permet de répartir cette chute entre redondance supprimée et faits
perdus. La comparaison des provenances dit que 85 des 146 passages cités par une
ancienne passe de 335 ne le sont plus, mais les sondages montrent que le fait est
souvent porté par un autre événement, ailleurs dans le texte : l'acte de
franchise de douze ans, cœur de la divergence, est bien là dans les deux
nouvelles passes, en `evenement_divergence`, là où l'ancienne passe l'énonçait
deux fois sous deux formes. Trancher demande les références corrigées à la main
du protocole, qui n'existent pas encore pour ces deux scénarios.

Ce qui reste non mesuré : les images, le PDF scanné, le raisonnement activé, la
qualité face à une référence sur du texte de corpus, et l'énergie de la machine
complète.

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
   domaine 0.2 suit la section 4 du glossaire. Reste à confronter ce code au
   prototype v0.1.
3. Le banc du document de démonstration est fait (§ 5) ; reste trois scénarios
   du corpus, avec raisonnement désactivé, moyen et complet, et température 0
   contre 1 — chaque condition demandant plusieurs passes, le serveur n'étant pas
   déterministe (§ 5).
4. Constituer les dix références corrigées à la main (voir `PROTOCOLE.md`).
5. Interface Web locale : consultation, correction et export des résultats.
