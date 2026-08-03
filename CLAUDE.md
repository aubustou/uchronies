# Guide de contribution pour Claude

## Fiches de scénarios

Chaque scénario vit dans `scenarios_par_classe/<classe>/<numéro> - <titre>/`
et contient une `fiche.yaml`. Les champs requis sont des chaînes JSON :
`numero`, `titre`, `resume` et `date_divergence`. Les champs facultatifs sont
`source_idee`, `premisse_complete` et `lieux_divergence`.

`date_divergence` accepte une année ou une date ISO (`1789`, `1914-07-31`,
`-0052`). Les valeurs textuelles sont toujours écrites entre guillemets
doubles, car le générateur lit le sous-ensemble YAML dont les scalaires sont
du JSON valide.

## Lieux de divergence

`lieux_divergence` est une liste JSON facultative. Chaque élément doit avoir
exactement `nom`, `latitude` et `longitude` ; les coordonnées sont des nombres
décimaux, avec une latitude entre -90 et 90 et une longitude entre -180 et
180. Utiliser un ou plusieurs lieux représentatifs, sans inventer de précision
excessive pour un événement étendu.

```yaml
lieux_divergence: [{"nom": "Paris, France", "latitude": 48.8566, "longitude": 2.3522}, {"nom": "Versailles, France", "latitude": 48.8049, "longitude": 2.1204}]
```

Le contrat de référence est [schemas/fiche.schema.json](schemas/fiche.schema.json).

## Vérification

Avant de proposer une fiche, lancer :

```powershell
python verifier_fiches.py
python -m py_compile generer_site.py verifier_fiches.py
python generer_site.py --sortie public
```

La tâche GitLab CI `verify-fiches` applique cette vérification à toutes les
fiches, y compris celles nouvellement ajoutées.
