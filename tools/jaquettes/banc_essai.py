"""Chronomètre les modèles candidats sur des scénarios réels du corpus.

Mesure, pour chaque combinaison (modèle, nombre de pas) et chaque scénario :

* le temps de bout en bout de l'image, **hors chargement** — la première image de
  chaque série porte le coût du chargement des poids et est mesurée à part ;
* le pic de mémoire unifiée observé pendant la génération, échantillonné sur
  `/proc/meminfo` : sur Grace-Blackwell la mémoire du modèle et celle du système
  sont la même, et `nvidia-smi` ne rapporte pas l'occupation ;
* l'image produite, conservée pour jugement visuel.

Le tableau final est écrit en JSON et en Markdown.
"""

from __future__ import annotations

import argparse
import json
import statistics
import threading
import time
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

from comfy import GRAPHES, ComfyUI
from composer_prompt import compose, graine

SCENES = Path(__file__).with_name("scenes.jsonl")
SORTIE = Path(__file__).with_name("banc-essai")


def memoire_utilisee_go() -> float:
    """Mémoire réellement occupée, en gibioctets (total moins `MemAvailable`)."""
    valeurs = {}
    for ligne in Path("/proc/meminfo").read_text().splitlines():
        cle, _, reste = ligne.partition(":")
        if cle in ("MemTotal", "MemAvailable"):
            valeurs[cle] = int(reste.strip().split()[0])
        if len(valeurs) == 2:
            break
    return (valeurs["MemTotal"] - valeurs["MemAvailable"]) / 1024 / 1024


class Sonde:
    """Échantillonne la mémoire pendant une génération, dans un fil dédié."""

    def __init__(self, periode: float = 0.2) -> None:
        self.periode = periode
        self.pic = 0.0
        self._continuer = threading.Event()
        self._fil: threading.Thread | None = None

    def __enter__(self) -> Sonde:
        self.pic = memoire_utilisee_go()
        self._continuer.set()
        self._fil = threading.Thread(target=self._boucle, daemon=True)
        self._fil.start()
        return self

    def _boucle(self) -> None:
        while self._continuer.is_set():
            self.pic = max(self.pic, memoire_utilisee_go())
            time.sleep(self.periode)

    def __exit__(self, *_) -> None:
        self._continuer.clear()
        if self._fil:
            self._fil.join(timeout=2)


@dataclass
class Mesure:
    """Une image chronométrée."""

    modele: str
    pas: int
    cle: str
    titre: str
    secondes: float
    pic_memoire_go: float
    chargement_inclus: bool
    image: str


def scenarios(chemin: Path, cles: list[str] | None, nombre: int) -> list[dict]:
    """Retient des scénarios réels, répartis dans le corpus plutôt que pris en tête."""
    enregistrements = [json.loads(ligne) for ligne in chemin.read_text(encoding="utf-8").splitlines() if ligne.strip()]
    enregistrements.sort(key=lambda e: e["cle"])
    if cles:
        voulus = {c: None for c in cles}
        for enregistrement in enregistrements:
            if enregistrement["cle"] in voulus:
                voulus[enregistrement["cle"]] = enregistrement
        manquants = [c for c, v in voulus.items() if v is None]
        if manquants:
            raise SystemExit(f"Clés absentes de {chemin} : {', '.join(manquants)}")
        return list(voulus.values())
    pas = max(1, len(enregistrements) // nombre)
    return enregistrements[::pas][:nombre]


def serie(
    client: ComfyUI,
    modele: str,
    pas: int,
    choisis: list[dict],
    largeur: int,
    hauteur: int,
    dossier: Path,
) -> list[Mesure]:
    """Enchaîne les images d'une série sans décharger le modèle entre deux."""
    mesures: list[Mesure] = []
    for rang, enregistrement in enumerate(choisis):
        cle = enregistrement["cle"]
        prefixe = f"banc/{modele}-{pas}pas-{cle}"
        graphe = GRAPHES[modele](
            prompt=compose(enregistrement["scene"]),
            graine=graine(cle),
            largeur=largeur,
            hauteur=hauteur,
            pas=pas,
            prefixe=prefixe,
        )
        with Sonde() as sonde:
            debut = time.monotonic()
            execution = client.attend(client.soumet(graphe))
            duree = time.monotonic() - debut
        images = client.images_produites(execution)
        if not images:
            raise RuntimeError(f"{modele} {pas} pas {cle} : aucune image produite")
        destination = dossier / f"{modele}-{pas}pas-{cle}.png"
        client.telecharge(images[0], destination)
        mesure = Mesure(
            modele=modele,
            pas=pas,
            cle=cle,
            titre=enregistrement["titre"],
            secondes=round(duree, 2),
            pic_memoire_go=round(sonde.pic, 1),
            chargement_inclus=rang == 0,
            image=str(destination.relative_to(dossier.parent)),
        )
        mesures.append(mesure)
        marque = " (chargement inclus)" if mesure.chargement_inclus else ""
        print(f"  {modele} {pas} pas — {cle} : {mesure.secondes} s, pic {mesure.pic_memoire_go} Go{marque}")
    return mesures


def tableau_markdown(mesures: list[Mesure], repos_go: float) -> str:
    """Résume chaque série par sa médiane hors chargement, seule valeur comparable."""
    lignes = [
        f"Mémoire au repos avant mesure : {repos_go:.1f} Go.",
        "",
        "| Modèle | Pas | s/image (médiane, hors chargement) | min–max | 1re image (chargement inclus) | Pic mémoire | Images |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    series: dict[tuple[str, int], list[Mesure]] = {}
    for mesure in mesures:
        series.setdefault((mesure.modele, mesure.pas), []).append(mesure)
    for (modele, pas), groupe in sorted(series.items()):
        stables = [m.secondes for m in groupe if not m.chargement_inclus]
        premiere = next((m.secondes for m in groupe if m.chargement_inclus), float("nan"))
        pic = max(m.pic_memoire_go for m in groupe)
        mediane = statistics.median(stables) if stables else float("nan")
        etendue = f"{min(stables):.1f}–{max(stables):.1f}" if stables else "—"
        lignes.append(
            f"| {modele} | {pas} | **{mediane:.1f} s** | {etendue} | {premiere:.1f} s | {pic:.1f} Go | {len(groupe)} |"
        )
    return "\n".join(lignes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenes", type=Path, default=SCENES)
    parser.add_argument("--sortie", type=Path, default=SORTIE)
    parser.add_argument("--hote", default="http://127.0.0.1:8188")
    parser.add_argument("--nombre", type=int, default=5, help="Nombre de scénarios réels mesurés.")
    parser.add_argument("--cles", nargs="*", help="Scénarios imposés plutôt qu'échantillonnés.")
    parser.add_argument("--largeur", type=int, default=1024)
    parser.add_argument("--hauteur", type=int, default=1536)
    parser.add_argument(
        "--series",
        nargs="+",
        default=["z-image:8", "qwen21:20", "qwen21:30", "qwen21:40"],
        metavar="MODELE:PAS",
        help="Séries à mesurer, par exemple z-image:8 qwen21:30.",
    )
    arguments = parser.parse_args()

    client = ComfyUI(arguments.hote)
    if not client.disponible():
        raise SystemExit(f"ComfyUI ne répond pas sur {arguments.hote}")

    choisis = scenarios(arguments.scenes, arguments.cles, arguments.nombre)
    print(f"{len(choisis)} scénarios mesurés : " + ", ".join(f"{e['cle']} ({e['titre']})" for e in choisis))
    arguments.sortie.mkdir(parents=True, exist_ok=True)
    dossier_images = arguments.sortie / "images"
    dossier_images.mkdir(exist_ok=True)

    repos = memoire_utilisee_go()
    print(f"Mémoire occupée au repos : {repos:.1f} Go")

    mesures: list[Mesure] = []
    for specification in arguments.series:
        modele, _, pas_texte = specification.partition(":")
        if modele not in GRAPHES:
            raise SystemExit(f"Modèle inconnu : {modele} (attendus : {', '.join(GRAPHES)})")
        print(f"\n=== {modele}, {pas_texte} pas ===")
        mesures.extend(
            serie(client, modele, int(pas_texte), choisis, arguments.largeur, arguments.hauteur, dossier_images)
        )

    resultat = {
        "mesure_le": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "resolution": [arguments.largeur, arguments.hauteur],
        "memoire_repos_go": round(repos, 1),
        "scenarios": [e["cle"] for e in choisis],
        "mesures": [asdict(m) for m in mesures],
    }
    (arguments.sortie / "mesures.json").write_text(json.dumps(resultat, ensure_ascii=False, indent=2) + "\n", "utf-8")
    tableau = tableau_markdown(mesures, repos)
    (arguments.sortie / "mesures.md").write_text(tableau + "\n", "utf-8")
    print("\n" + tableau)


if __name__ == "__main__":
    main()
