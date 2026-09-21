"""Compose le prompt de jaquette de chaque scénario et fige son triplet reproductible.

Le prompt réunit deux blocs :

* un **bloc de direction artistique**, identique pour les 629, qui fixe la facture,
  le cadrage, la lumière, la palette et la lisibilité en vignette ;
* un **bloc variable** qui déroule les quatre champs extraits de la prémisse —
  époque datée, lieu nommé, action en cours et, surtout, l'objet matériel qui porte
  la divergence.

Les modèles visés (Z-Image-Turbo, Qwen-Image 2.1) n'exploitent pas de prompt négatif
comme SD 1.5 : tout interdit est donc écrit en contrainte positive, aussi bien dans
le bloc fixe que dans les contraintes remontées par l'extraction.

La graine est dérivée de la clé du scénario : une même jaquette se régénère à
l'identique sans stocker d'état, et le fichier `prompts.json` conserve le triplet
(prompt, graine, modèle) de chaque image.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

SCENES = Path(__file__).with_name("scenes.jsonl")
PROMPTS = Path(__file__).with_name("prompts.json")

# Le bloc demandé, corrigé sur deux défauts constatés au banc d'essai (étape B) :
#
# 1. « Peinture numérique narrative » ne pesait pas assez : les deux modèles rendaient
#    des photographies. La facture picturale passe donc en tête et se dit en matière
#    (brosse, empâtement, grain de toile), pas en étiquette de style.
# 2. « Palette désaturée » était lue au pied de la lettre par Z-Image, qui produisait
#    un effet « couleur sélective » (tout en gris, un seul objet orange). « Palette
#    sourde à dominante froide » obtient la retenue voulue sans le cliché.
#
# L'intention d'origine — cadrage, lumière motivée, accent chaud unique, focale,
# lisibilité en vignette, absence de texte — est conservée mot pour mot ailleurs.
DIRECTION_ARTISTIQUE = (
    "Illustration peinte à la main pour une couverture de roman historique français : matière de peinture "
    "visible, touches de brosse, empâtements légers, grain de toile. Peinture narrative, non photographique. "
    "Cadrage vertical 2:3. Lumière naturelle motivée par une source identifiable dans la scène. "
    "Palette sourde à dominante froide, un seul accent chaud. Focale 35 mm, profondeur de champ modérée. "
    "Sujet principal lisible en silhouette à 180 px de large."
)

# Les interdits de fin, verrouillés d'abord en positif — ces modèles n'ont pas de canal
# négatif et une négation seule agit comme une évocation. Au banc d'essai, Z-Image a
# floqué « ZIDANÉ 10 » sur un maillot et Qwen a posé un logo de marque sur un torse.
CLOTURE = (
    "Étoffes d'un seul ton, maillots et uniformes vierges, papiers et façades nus, métal lisse et sans gravure. "
    "Aucun texte, aucune inscription, aucun logo, aucune signature."
)


def graine(cle: str) -> int:
    """Dérive une graine stable et reproductible de la clé du scénario."""
    return int(hashlib.sha256(f"uchronies-jaquette\0{cle}".encode()).hexdigest()[:12], 16)


def bloc_variable(scene: dict) -> str:
    """Déroule les quatre champs obligatoires, l'objet de divergence en position forte."""
    contraintes = " ; ".join(scene["contraintes_positives"])
    return (
        f"{scene['epoque']}, {scene['lieu']}. {scene['action'].rstrip('. ')}. "
        f"Au premier plan, bien visible et net : {scene['objet_divergence'].rstrip('. ')} — "
        "c'est cet objet qui montre que cette histoire a divergé de la nôtre. "
        f"Sujet principal : {scene['sujet_silhouette'].rstrip('. ')}, lisible d'un seul coup d'œil. "
        f"La lumière vient de {scene['source_lumiere'].rstrip('. ')}. "
        f"Unique accent chaud : {scene['accent_chaud'].rstrip('. ')}. "
        f"{contraintes}."
    )


def compose(scene: dict) -> str:
    return f"{DIRECTION_ARTISTIQUE} {bloc_variable(scene)} {CLOTURE}"


def charge_scenes(chemin: Path) -> list[dict]:
    return [json.loads(ligne) for ligne in chemin.read_text(encoding="utf-8").splitlines() if ligne.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenes", type=Path, default=SCENES)
    parser.add_argument("--sortie", type=Path, default=PROMPTS)
    parser.add_argument(
        "--modele",
        default="a-decider",
        help="Modèle de production retenu à l'issue du banc d'essai (étape B).",
    )
    parser.add_argument("--largeur", type=int, default=1024)
    parser.add_argument("--hauteur", type=int, default=1536)
    parser.add_argument("--montre", metavar="CLE", help="Affiche le prompt composé pour une clé et s'arrête.")
    arguments = parser.parse_args()

    scenes = charge_scenes(arguments.scenes)
    if arguments.montre:
        for enregistrement in scenes:
            if enregistrement["cle"] == arguments.montre:
                print(compose(enregistrement["scene"]))
                print(f"\n[graine {graine(arguments.montre)}]")
                return
        raise SystemExit(f"Clé inconnue dans {arguments.scenes} : {arguments.montre}")

    registre = {
        "direction_artistique": DIRECTION_ARTISTIQUE,
        "cloture": CLOTURE,
        "resolution_generation": [arguments.largeur, arguments.hauteur],
        "modele": arguments.modele,
        "entrees": {
            enregistrement["cle"]: {
                "slug": enregistrement["slug"],
                "titre": enregistrement["titre"],
                "dossier": enregistrement["dossier"],
                "prompt": compose(enregistrement["scene"]),
                "graine": graine(enregistrement["cle"]),
                "modele": arguments.modele,
                "modele_extraction": enregistrement["modele_extraction"],
                "scene": enregistrement["scene"],
            }
            for enregistrement in sorted(scenes, key=lambda e: e["cle"])
        },
    }
    arguments.sortie.write_text(json.dumps(registre, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    longueurs = [len(e["prompt"]) for e in registre["entrees"].values()]
    print(f"{len(longueurs)} prompts écrits dans {arguments.sortie}")
    print(
        f"Longueur : {min(longueurs)} à {max(longueurs)} caractères (médiane {sorted(longueurs)[len(longueurs) // 2]})"
    )


if __name__ == "__main__":
    main()
