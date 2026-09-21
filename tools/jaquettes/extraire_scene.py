"""Extrait de chaque prémisse les quatre champs qui font une jaquette d'uchronie.

Les fiches ne portent pas ces champs : `lieux_divergence` n'est renseigné que pour
118 des 629 scénarios à illustrer, et **aucun** champ ne nomme l'objet matériel qui
porte la divergence. Ils sont donc déduits de `premisse_complete` par un modèle de
langage local (vLLM, compatible OpenAI), en JSON contraint par schéma.

Le résultat est un JSONL repris en place : relancer le script ne recalcule que les
scénarios absents du fichier.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from threading import Lock

import yaml

RACINE = Path(__file__).resolve().parents[2]
FILE_TRAVAIL = Path(__file__).with_name("file_travail.json")
SCENES = Path(__file__).with_name("scenes.jsonl")
MODELE_DEFAUT = "nvidia/Qwen3.6-35B-A3B-NVFP4"
HOTE_DEFAUT = "http://127.0.0.1:8000"

SCHEMA_SCENE = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "epoque",
        "lieu",
        "action",
        "objet_divergence",
        "sujet_silhouette",
        "source_lumiere",
        "accent_chaud",
        "contraintes_positives",
    ],
    "properties": {
        "epoque": {"type": "string", "minLength": 3, "maxLength": 80},
        "lieu": {"type": "string", "minLength": 3, "maxLength": 140},
        "action": {"type": "string", "minLength": 10, "maxLength": 240},
        "objet_divergence": {"type": "string", "minLength": 10, "maxLength": 240},
        "sujet_silhouette": {"type": "string", "minLength": 5, "maxLength": 140},
        "source_lumiere": {"type": "string", "minLength": 5, "maxLength": 140},
        "accent_chaud": {"type": "string", "minLength": 3, "maxLength": 100},
        "contraintes_positives": {
            "type": "array",
            "minItems": 2,
            "maxItems": 5,
            "items": {"type": "string", "minLength": 5, "maxLength": 120},
        },
    },
}

CONSIGNE = """Tu prépares la jaquette illustrée d'un scénario uchronique français.
Tu ne rédiges pas le prompt : tu isoles les éléments visuels d'UNE seule scène, en français.

Règles :
- `epoque` : la date la plus précise que le texte permet, écrite pour un peintre (« 21 juillet 1944 »,
  « mai 2002 », « automne 52 av. J.-C. »). Jamais un siècle vague si le texte donne mieux.
- `lieu` : UN seul lieu nommé et situable, avec le type d'espace qu'on verra (« la cour du Bendlerblock, à Berlin »,
  « le pas de tir de Kourou, en Guyane »). Une seule ville, une seule région : n'empile pas deux endroits
  qui ne peuvent pas tenir dans le même cadre. Si la prémisse ne nomme aucun lieu, choisis celui
  qu'elle implique le plus directement, jamais un lieu générique.
- `action` : ce qui se passe à l'instant représenté, au présent, une seule action lisible.
- `objet_divergence` : LE champ décisif. L'objet matériel, concret, fabriqué ou naturel, que l'on doit
  VOIR au premier plan et qui, à lui seul, signale que cette histoire a divergé de la nôtre.
  Un ascenseur spatial à Kourou, c'est le câble. Une machine, un document scellé, une architecture,
  un véhicule, un uniforme impossible. Jamais une abstraction, jamais une émotion, jamais une foule.
  Quand la divergence est une absence — une ressource qui n'existe pas, un empire qui n'est jamais né —
  montre l'objet de remplacement que ce monde a fabriqué à la place, pas le vide.
  Une carte, un plan ou un rapport ne comptent que si le document EST lui-même la divergence.
- `sujet_silhouette` : la forme principale, reconnaissable en ombre chinoise à 180 pixels de large.
- `source_lumiere` : une source de lumière visible ou déductible DANS la scène (fenêtre haute, lampe à arc,
  brasier, ciel couvert de fin de journée). Elle motive l'éclairage du tableau.
- `accent_chaud` : le seul élément chaud d'une palette par ailleurs désaturée (une flamme, un cuivre,
  une étoffe safran). Bref.
- `contraintes_positives` : 2 à 5 exigences formulées POSITIVEMENT, qui verrouillent l'époque et le ton.
  Chacune décrit ce qu'on VOIT, jamais ce qu'on ne doit pas voir. Écris « ciel couvert », jamais
  « pas de coucher de soleil » ; « vêtements de laine de 1830 », jamais « pas de vêtements modernes » ;
  « surfaces nues et murs lisses », jamais « absence de texte ». Les mots « aucun », « sans », « pas de »,
  « ni », « absence », « éviter » et « jamais » y sont interdits : reformule en affirmation.

Le modèle d'image reçoit déjà l'interdiction d'écrire du texte : ne la répète pas ici.
Réponds par le seul objet JSON."""

MOTS_NEGATIFS = (
    "aucun",
    "aucune",
    "sans ",
    "pas de",
    "pas d'",
    "ni ",
    "absence",
    "éviter",
    "exclure",
    "jamais",
    "dépourvu",
    "exempt",
)

# La direction artistique proscrit toute inscription : un « calendrier indiquant 1973 » ou une
# « carte annotée » ramène du texte que le modèle d'image rendra en caractères illisibles.
MOTS_TEXTE = (
    "inscription",
    "annoté",
    "annotée",
    "écriteau",
    "enseigne",
    "affiche",
    "panneau",
    "calendrier",
    "journal",
    "étiquette",
    "lettres",
    "titre lisible",
    "manuscrit",
    "écrit",
    # Repérés au banc d'essai : l'extraction réclamait « le logo Adidas et le numéro 10
    # visible sur le dos », et le modèle d'image obéissait.
    "logo",
    "numéro",
    "sigle",
    "slogan",
    "marque",
    "chiffre",
)


@dataclass(frozen=True)
class Client:
    """Appelle un service de complétion compatible OpenAI."""

    hote: str
    modele: str
    delai: int = 300

    def json_contraint(self, consigne: str, contexte: str, schema: dict) -> dict:
        corps = json.dumps(
            {
                "model": self.modele,
                "messages": [
                    {"role": "system", "content": consigne},
                    {"role": "user", "content": contexte},
                ],
                "temperature": 0.2,
                "max_tokens": 900,
                "chat_template_kwargs": {"enable_thinking": False},
                "response_format": {
                    "type": "json_schema",
                    "json_schema": {"name": "scene", "schema": schema, "strict": True},
                },
            }
        ).encode("utf-8")
        requete = urllib.request.Request(
            f"{self.hote}/v1/chat/completions",
            data=corps,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(requete, timeout=self.delai) as reponse:
            charge = json.load(reponse)
        return json.loads(charge["choices"][0]["message"]["content"])


def contexte_fiche(entree: dict) -> str:
    """Rassemble ce que la fiche donne de matériel visuel, sans le reformuler."""
    fiche = yaml.safe_load((RACINE / entree["dossier"] / "fiche.yaml").read_text(encoding="utf-8"))
    morceaux = [
        f"Titre : {fiche['titre']}",
        f"Résumé : {fiche['resume']}",
        f"Date de divergence : {fiche['date_divergence']} (précision : {fiche['precision_date']})",
    ]
    classement = fiche.get("classement", {})
    if classement:
        morceaux.append(
            "Classement : "
            + ", ".join(
                filtre
                for filtre in (
                    classement.get("periode"),
                    classement.get("plausibilite"),
                    classement.get("echelle"),
                    " et ".join(classement.get("tonalites", [])),
                )
                if filtre
            )
        )
    for lieu in fiche.get("lieux_divergence") or []:
        situation = ", ".join(p for p in (lieu.get("commune"), lieu.get("pays")) if p)
        morceaux.append(f"Lieu de divergence déclaré : {lieu['nom']}" + (f" ({situation})" if situation else ""))
    editorial = fiche.get("editorial") or {}
    for etiquette, cle in (("Question centrale", "question_centrale"), ("Singularité", "singularite")):
        if editorial.get(cle):
            morceaux.append(f"{etiquette} : {editorial[cle]}")
    if fiche.get("premisse_complete"):
        morceaux.append("Prémisse complète :\n" + fiche["premisse_complete"])
    return "\n".join(morceaux)


CHAMPS_VISUELS = ("lieu", "action", "objet_divergence", "sujet_silhouette", "source_lumiere", "accent_chaud")


def defauts(scene: dict) -> list[str]:
    """Relève ce qu'une relance peut corriger : négations déguisées et éléments porteurs de texte."""
    problemes = []
    for contrainte in scene["contraintes_positives"]:
        fautifs = [mot for mot in MOTS_NEGATIFS if mot in contrainte.lower()]
        if fautifs:
            problemes.append(
                f"« {contrainte} » est une négation (« {fautifs[0].strip()} ») : "
                "dis ce que l'on voit à la place, en affirmation."
            )
    for champ in (*CHAMPS_VISUELS, "contraintes_positives"):
        valeur = scene[champ]
        for texte in valeur if isinstance(valeur, list) else [valeur]:
            fautifs = [mot for mot in MOTS_TEXTE if mot in texte.lower()]
            if fautifs:
                problemes.append(
                    f"« {texte} » introduit une inscription (« {fautifs[0]} ») dans une jaquette qui n'en porte "
                    "aucune : remplace-le par un objet qui se lit par sa forme, sa matière ou sa couleur."
                )
    return problemes


def extrait_scene(client: Client, contexte: str, tentatives: int = 2) -> tuple[dict, list[str]]:
    """Extrait la scène et relance une fois en signalant au modèle ses propres défauts."""
    scene = client.json_contraint(CONSIGNE, contexte, SCHEMA_SCENE)
    restants = defauts(scene)
    for _ in range(tentatives - 1):
        if not restants:
            break
        rappel = contexte + "\n\nTa réponse précédente a été refusée :\n- " + "\n- ".join(restants)
        scene = client.json_contraint(CONSIGNE, rappel, SCHEMA_SCENE)
        restants = defauts(scene)
    return scene, restants


def deja_extraites(chemin: Path) -> dict[str, dict]:
    if not chemin.is_file():
        return {}
    scenes = {}
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if ligne.strip():
            enregistrement = json.loads(ligne)
            scenes[enregistrement["cle"]] = enregistrement
    return scenes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=FILE_TRAVAIL)
    parser.add_argument("--sortie", type=Path, default=SCENES)
    parser.add_argument("--hote", default=HOTE_DEFAUT)
    parser.add_argument("--modele", default=MODELE_DEFAUT)
    parser.add_argument("--limite", type=int, default=0, help="N'extrait que les N premiers scénarios restants.")
    parser.add_argument("--cles", nargs="*", default=None, help="Ne traite que ces clés (par exemple 01-100).")
    parser.add_argument("--parallele", type=int, default=6)
    parser.add_argument("--force", action="store_true", help="Recalcule même les scènes déjà extraites.")
    arguments = parser.parse_args()

    entrees = json.loads(arguments.file.read_text(encoding="utf-8"))["entrees"]
    if arguments.cles:
        voulues = set(arguments.cles)
        entrees = [e for e in entrees if e["cle"] in voulues]

    acquises = {} if arguments.force else deja_extraites(arguments.sortie)
    restantes = [e for e in entrees if e["cle"] not in acquises]
    if arguments.limite:
        restantes = restantes[: arguments.limite]

    print(f"{len(entrees)} scénarios visés, {len(acquises)} déjà extraits, {len(restantes)} à traiter.")
    if not restantes:
        return

    client = Client(arguments.hote, arguments.modele)
    verrou = Lock()
    compteur = {"fait": 0, "echec": 0}

    def traite(entree: dict) -> None:
        try:
            scene, restants = extrait_scene(client, contexte_fiche(entree))
        except (urllib.error.URLError, OSError, KeyError, ValueError, json.JSONDecodeError) as erreur:
            with verrou:
                compteur["echec"] += 1
                print(f"  ÉCHEC {entree['cle']} : {type(erreur).__name__} {erreur}", file=sys.stderr)
            return
        enregistrement = {
            "cle": entree["cle"],
            "slug": entree["slug"],
            "titre": entree["titre"],
            "dossier": entree["dossier"],
            "modele_extraction": arguments.modele,
            "scene": scene,
        }
        if restants:
            enregistrement["defauts_residuels"] = restants
        with verrou:
            with arguments.sortie.open("a", encoding="utf-8") as fichier:
                fichier.write(json.dumps(enregistrement, ensure_ascii=False) + "\n")
            compteur["fait"] += 1
            if compteur["fait"] % 25 == 0 or compteur["fait"] == len(restantes):
                print(f"  {compteur['fait']}/{len(restantes)} extraits ({compteur['echec']} échecs)")

    with ThreadPoolExecutor(max_workers=arguments.parallele) as pool:
        list(pool.map(traite, restantes))

    print(f"Terminé : {compteur['fait']} extraits, {compteur['echec']} échecs → {arguments.sortie}")


if __name__ == "__main__":
    main()
