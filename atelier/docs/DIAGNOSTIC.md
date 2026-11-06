# Diagnostic technique — phase 1

Date : 6 novembre 2026. Ce document sépare strictement **ce qui a été vérifié**,
**ce qui est documenté par une source** et **ce qui reste à mesurer**.

## 1. Ce qui n'a pas pu être audité

| Élément | Situation | Étape bloquante |
|---|---|---|
| DGX Spark | Aucune machine reliée à la session de développement (environnement cloud x86_64, sans GPU). | Lancer `bash scripts/audit_spark.sh` sur le Spark et transmettre le fichier produit, ou relier la machine à la session par Remote Control. |
| `atelier_uchronies_spark_v0.1.zip` | Absent de la session. | Déposer l'archive (dans le dépôt ou en pièce jointe). Le code d'ici devra être confronté au prototype : reprendre ce qui y fonctionne, ne pas dupliquer. |
| `Glossaire_Uchronies_v0.1.pdf` | Absent. | Le déposer ; aligner ensuite `domaines/uchronies.toml` sur son vocabulaire. |
| Licence OpenMDW-1.1 | Texte non consulté (site injoignable depuis la session). | La lire avant tout usage autre que personnel, en particulier ses obligations de redistribution et d'usage. |

Rien de ce qui suit n'a donc été mesuré sur le Spark.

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

## 5. Architecture minimale retenue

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

## 6. Prochaines étapes, dans l'ordre

1. Sur le Spark : audit, démarrage de la recette vLLM, `atelier sonder`. On
   relève le débit, la mémoire, la sortie structurée et le contexte maximal.
2. Confronter ce code au prototype v0.1 et aligner le domaine sur le glossaire.
3. Premier banc réel sur le document de démonstration, puis sur trois scénarios
   du corpus, avec raisonnement désactivé, moyen et complet, et température 0
   contre 1.
4. Constituer les dix références corrigées à la main (voir `PROTOCOLE.md`).
5. Interface Web locale : consultation, correction et export des résultats.
