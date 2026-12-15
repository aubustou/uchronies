"""Produit les jaquettes manquantes par lot, en pilotant ComfyUI par son API HTTP.

Trois propriétés tiennent le lot, qui tourne plusieurs heures sans surveillance :

* **idempotence** : un scénario dont le dossier porte déjà `jaquette.png` est sauté,
  sauf `--force`. Relancer le script après une interruption ne refait rien d'inutile.
* **reprise** : l'état est écrit sur disque après *chaque* image (`journal.jsonl`),
  jamais en fin de lot. Un plantage à l'image 400 conserve les 399 précédentes.
* **modèle chargé une seule fois** : les images sont soumises l'une après l'autre au
  même serveur ComfyUI, qui garde les poids en mémoire d'une requête à l'autre.

L'artefact produit est `jaquette.png` en 1024 × 1536 dans le dossier du scénario :
c'est la source versionnée du dépôt. La conversion en WebP 720 × 1080, le nommage
`assets/jaquettes/<classe>-<numéro>.webp` et le paramètre de cache `?v=` restent
l'affaire de `uchronies-generer`, qui les fait déjà.

Chaque image est accompagnée d'un `jaquette-prompt.md` consignant le triplet
(prompt, graine, modèle), comme le font déjà les scénarios développés du dépôt.
Un `jaquette-prompt.md` déjà présent est préservé, conformément à `AGENTS.md` :
c'est le signe d'une jaquette composée à la main, dont la consigne ne doit pas
être remplacée. `--regenerer-prompt` force sa réécriture.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from comfy import GRAPHES, PAS_NOMINAUX, ComfyUI

RACINE = Path(__file__).resolve().parents[2]
PROMPTS = Path(__file__).with_name("prompts.json")
JOURNAL = Path(__file__).with_name("journal.jsonl")


@dataclass
class Reglages:
    """Paramètres de génération consignés avec chaque image."""

    modele: str
    pas: int
    largeur: int
    hauteur: int


def duree_lisible(secondes: float) -> str:
    secondes = int(secondes)
    heures, reste = divmod(secondes, 3600)
    minutes, secondes = divmod(reste, 60)
    return f"{heures}h{minutes:02d}m{secondes:02d}s" if heures else f"{minutes}m{secondes:02d}s"


def journalise(chemin: Path, enregistrement: dict) -> None:
    """Écrit et synchronise immédiatement : le journal doit survivre à une coupure."""
    with chemin.open("a", encoding="utf-8") as fichier:
        fichier.write(json.dumps(enregistrement, ensure_ascii=False) + "\n")
        fichier.flush()


def cles_reussies(chemin: Path) -> set[str]:
    if not chemin.is_file():
        return set()
    return {
        json.loads(ligne)["cle"]
        for ligne in chemin.read_text(encoding="utf-8").splitlines()
        if ligne.strip() and json.loads(ligne).get("statut") == "produite"
    }


def fiche_prompt(entree: dict, reglages: Reglages) -> str:
    """Rédige le mémo reproductible déposé à côté de l'image."""
    scene = entree["scene"]
    return "\n".join(
        [
            f"# Jaquette — {entree['titre']}",
            "",
            f"Générée localement le {datetime.now(UTC).strftime('%Y-%m-%d')} en {reglages.largeur} × "
            f"{reglages.hauteur}, réduite en 720 × 1080 par `uchronies-generer`.",
            "",
            "## Reproduire",
            "",
            f"- modèle : `{reglages.modele}`",
            f"- pas : {reglages.pas}",
            f"- graine : `{entree['graine']}`",
            f"- extraction de la scène : `{entree['modele_extraction']}`",
            "",
            "## Objet de la divergence",
            "",
            scene["objet_divergence"],
            "",
            "## Prompt",
            "",
            entree["prompt"],
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompts", type=Path, default=PROMPTS)
    parser.add_argument("--journal", type=Path, default=JOURNAL)
    parser.add_argument("--hote", default="http://127.0.0.1:8188")
    parser.add_argument("--modele", default="z-image", choices=sorted(GRAPHES))
    parser.add_argument("--pas", type=int, default=0, help="Par défaut, le régime nominal du modèle.")
    parser.add_argument("--largeur", type=int, default=1024)
    parser.add_argument("--hauteur", type=int, default=1536)
    parser.add_argument("--limite", type=int, default=0, help="S'arrête après N images (pilote).")
    parser.add_argument("--cles", nargs="*", help="Ne produit que ces scénarios.")
    parser.add_argument("--force", action="store_true", help="Régénère même les jaquettes déjà présentes.")
    parser.add_argument(
        "--regenerer-prompt",
        action="store_true",
        help="Réécrit jaquette-prompt.md même s'il existe déjà ; par défaut un prompt présent est préservé.",
    )
    parser.add_argument(
        "--racine-sortie",
        type=Path,
        default=RACINE,
        help="Racine où déposer les jaquettes. Par défaut le dépôt ; pointer ailleurs pour un pilote "
        "qui ne touche pas aux fichiers versionnés.",
    )
    arguments = parser.parse_args()

    reglages = Reglages(
        modele=arguments.modele,
        pas=arguments.pas or PAS_NOMINAUX[arguments.modele],
        largeur=arguments.largeur,
        hauteur=arguments.hauteur,
    )

    client = ComfyUI(arguments.hote)
    if not client.disponible():
        raise SystemExit(f"ComfyUI ne répond pas sur {arguments.hote}")

    registre = json.loads(arguments.prompts.read_text(encoding="utf-8"))["entrees"]
    if arguments.cles:
        registre = {c: e for c, e in registre.items() if c in arguments.cles}

    deja = cles_reussies(arguments.journal)
    a_faire = []
    for cle, entree in sorted(registre.items()):
        destination = arguments.racine_sortie / entree["dossier"] / "jaquette.png"
        deja_dans_depot = (RACINE / entree["dossier"] / "jaquette.png").is_file()
        if not arguments.force and (destination.is_file() or deja_dans_depot or cle in deja):
            continue
        a_faire.append((cle, entree, destination))
    if arguments.limite:
        a_faire = a_faire[: arguments.limite]

    total = len(a_faire)
    print(
        f"{len(registre)} scénarios au registre, {len(registre) - total} déjà pourvus ou journalisés, "
        f"{total} à produire."
    )
    print(f"Modèle {reglages.modele}, {reglages.pas} pas, {reglages.largeur} × {reglages.hauteur}.\n")
    if not total:
        return

    debut = time.monotonic()
    produites = 0
    echouees = 0
    for rang, (cle, entree, destination) in enumerate(a_faire, start=1):
        graphe = GRAPHES[reglages.modele](
            prompt=entree["prompt"],
            graine=entree["graine"],
            largeur=reglages.largeur,
            hauteur=reglages.hauteur,
            pas=reglages.pas,
            prefixe=f"lot/{cle}",
        )
        instant = time.monotonic()
        try:
            execution = client.attend(client.soumet(graphe))
            images = client.images_produites(execution)
            if not images:
                raise RuntimeError("ComfyUI n'a retourné aucune image")
            destination.parent.mkdir(parents=True, exist_ok=True)
            client.telecharge(images[0], destination)
            prompt = destination.parent / "jaquette-prompt.md"
            if arguments.regenerer_prompt or not prompt.is_file():
                prompt.write_text(fiche_prompt(entree, reglages), encoding="utf-8")
            statut, detail = "produite", ""
            produites += 1
        except Exception as erreur:  # noqa: BLE001 — un lot de plusieurs heures ne doit jamais s'arrêter net
            statut, detail = "echec", f"{type(erreur).__name__}: {erreur}"
            echouees += 1
            print(f"  ÉCHEC {cle} : {detail}", file=sys.stderr)

        secondes = time.monotonic() - instant
        journalise(
            arguments.journal,
            {
                "cle": cle,
                "statut": statut,
                "detail": detail,
                "secondes": round(secondes, 2),
                "modele": reglages.modele,
                "pas": reglages.pas,
                "graine": entree["graine"],
                "resolution": [reglages.largeur, reglages.hauteur],
                "horodatage": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            },
        )

        ecoule = time.monotonic() - debut
        restant = (ecoule / rang) * (total - rang)
        print(
            f"[{rang}/{total}] {cle} — {secondes:.1f} s — écoulé {duree_lisible(ecoule)} — "
            f"reste ~{duree_lisible(restant)} — {entree['titre'][:48]}",
            flush=True,
        )

    print(f"\nTerminé : {produites} produites, {echouees} en échec, en {duree_lisible(time.monotonic() - debut)}.")
    if echouees:
        print("Relancer la même commande reprendra uniquement les scénarios en échec.")


if __name__ == "__main__":
    main()
