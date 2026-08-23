#!/usr/bin/env python3
"""Développe une prémisse au hasard et ouvre sa merge request GitLab.

Le script s'appuie sur les générateurs de prompts du projet : leur contenu ne
peut donc pas diverger de celui affiché dans les « Coulisses de production ».
"""

from __future__ import annotations

import argparse
import os
import re
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "scenarios_par_classe"
sys.path.insert(0, str(RACINE / "src"))

from uchronies.site import (  # noqa: E402
    Motif,
    Uchronie,
    charge_motifs,
    charge_uchronie,
    charge_uchronies,
    prompt_fiche,
    prompt_scenario,
)


def commande(
    arguments: list[str], *, capture_sortie: bool = False, verifier: bool = True
) -> subprocess.CompletedProcess[str]:
    """Exécute une commande depuis la racine du dépôt, en affichant son activité."""
    environnement = os.environ.copy()
    chemin_python = environnement.get("PYTHONPATH")
    environnement["PYTHONPATH"] = str(RACINE / "src") + (os.pathsep + chemin_python if chemin_python else "")
    return subprocess.run(
        arguments,
        check=verifier,
        cwd=RACINE,
        env=environnement,
        text=True,
        capture_output=capture_sortie,
    )


def sortie(arguments: list[str]) -> str:
    """Retourne la sortie standard non vide d'une commande."""
    resultat = commande(arguments, capture_sortie=True)
    return resultat.stdout.strip()


def exige_outil(nom: str) -> None:
    """Échoue tôt avec un message clair lorsqu'un outil nécessaire manque."""
    if shutil.which(nom) is None:
        raise RuntimeError(f"Outil requis introuvable : {nom}.")


def exige_depot_propre() -> None:
    """Empêche d'embarquer, au commit final, des modifications étrangères."""
    modifications = sortie(["git", "status", "--porcelain=v1"])
    if modifications:
        raise RuntimeError(
            "Le dépôt doit être propre avant l'automatisation, afin de ne pas commettre des modifications étrangères.\n"
            + modifications
        )


def branche_distante_par_defaut() -> str:
    """Détermine la branche par défaut exposée par origin/HEAD."""
    reference = sortie(["git", "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD"])
    prefixe = "refs/remotes/origin/"
    if not reference.startswith(prefixe):
        raise RuntimeError(f"Référence de branche distante par défaut inattendue : {reference!r}.")
    return reference.removeprefix(prefixe)


def est_premisse_a_developper(uchronie: Uchronie, motifs: dict[str, Motif]) -> bool:
    """Sélectionne une prémisse autonome, sans scénario déjà rédigé.

    Les cycles, les compositions en miroir et les scénarios composites ne sont
    pas des points d'entrée : ils supposent l'existence d'autres prémisses.
    Les scénarios apparentés restent éligibles, car ce lien est seulement une
    proximité éditoriale et ne rend pas la prémisse dépendante.
    """
    if uchronie.format_editorial != "premisse" or uchronie.statut != "a_developper" or uchronie.developpe:
        return False
    if uchronie.classe_id == 14 or uchronie.variantes:
        return False
    return all(
        motifs[motif].type_collection != "Cycle" and motifs[motif].presentation != "miroir" for motif in uchronie.motifs
    )


def choisit_premisse(numero: str | None) -> Uchronie:
    """Tire une fiche éligible, ou retrouve celle demandée pour un essai ciblé."""
    motifs = charge_motifs(SOURCE)
    candidates = [uchronie for uchronie in charge_uchronies(SOURCE) if est_premisse_a_developper(uchronie, motifs)]
    if not candidates:
        raise RuntimeError("Aucune prémisse à développer n'est disponible.")
    if numero is None:
        return secrets.choice(candidates)
    for uchronie in candidates:
        if uchronie.identifiant == numero or uchronie.slug_editorial == numero:
            return uchronie
    raise RuntimeError(f"La prémisse éligible {numero!r} est introuvable.")


def nom_branche(uchronie: Uchronie) -> str:
    """Construit un nom de branche stable et Git-compatible pour la fiche choisie."""
    slug = re.sub(r"[^a-z0-9-]+", "-", uchronie.slug_editorial.lower()).strip("-")
    return f"codex/developpe-{uchronie.identifiant}-{slug}"[:120]


def lance_codex(prompt: str, modele: str | None) -> None:
    """Lance une étape de production, sans lui confier les opérations Git finales."""
    consigne = f"""{prompt}

Cadre de cette automatisation
Réalise uniquement l'étape éditoriale demandée ci-dessus. Ne crée aucun commit,
ne pousse aucune branche, ne crée aucune merge request et ne change pas de
branche : le script appelant s'en charge après les deux étapes. Ne modifie pas
de fichiers hors du périmètre justifié par cette fiche et ses relations.
"""
    arguments = [
        "codex",
        "exec",
        "--sandbox",
        "workspace-write",
        "--approve-for-me",
        "--cd",
        str(RACINE),
    ]
    if modele:
        arguments.extend(["--model", modele])
    arguments.append(consigne)
    commande(arguments)


def verifie_qualite() -> None:
    """Exécute les contrôles de CI avant toute publication Git."""
    commandes = (
        [sys.executable, "-m", "uchronies.verifier"],
        [sys.executable, "-m", "ruff", "check", "."],
        [sys.executable, "-m", "ruff", "format", "--check", "."],
        [sys.executable, "-m", "pytest"],
        [sys.executable, "-m", "uchronies.site", "--sortie", "public"],
    )
    for verification in commandes:
        commande(verification)


def cree_merge_request(uchronie: Uchronie, branche: str, branche_cible: str) -> None:
    """Crée une MR GitLab non interactive et affiche l'URL renvoyée par glab."""
    titre = f"Développe le scénario {uchronie.titre}"
    description = f"""## Génération Codex

Développe la prémisse n° {uchronie.identifiant} — {uchronie.titre} — en deux étapes :

- rédaction de `scenario.md` ;
- fiche, habillage, jaquette et sources associés.

Contrôles lancés : `uchronies-verifier`, Ruff, pytest et génération de `public/`.
"""
    resultat = commande(
        [
            "glab",
            "mr",
            "create",
            "--source-branch",
            branche,
            "--target-branch",
            branche_cible,
            "--title",
            titre,
            "--description",
            description,
            "--yes",
        ],
        capture_sortie=True,
    )
    if resultat.stdout.strip():
        print(resultat.stdout.strip())


def arguments_cli() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="affiche la prémisse et la branche qui seraient choisies sans modifier le dépôt",
    )
    parser.add_argument(
        "--numero",
        help="choisit cette prémisse (numéro ou slug) au lieu d'un tirage aléatoire ; utile pour un essai",
    )
    parser.add_argument("--modele", help="modèle à transmettre à `codex exec --model`")
    return parser.parse_args()


def main() -> None:
    args = arguments_cli()
    if not (RACINE / ".git").is_dir():
        raise RuntimeError(f"Le script doit être exécuté depuis un clone Git : {RACINE}.")

    uchronie = choisit_premisse(args.numero)
    branche = nom_branche(uchronie)
    print(f"Prémisse choisie : n° {uchronie.identifiant} — {uchronie.titre}")
    print(f"Dossier : {uchronie.dossier.relative_to(RACINE)}")
    print(f"Branche : {branche}")
    if args.dry_run:
        return

    for outil in ("codex", "git", "glab"):
        exige_outil(outil)
    exige_depot_propre()
    branche_cible = branche_distante_par_defaut()
    commande(["git", "fetch", "origin", branche_cible])
    if commande(["git", "show-ref", "--verify", "--quiet", f"refs/heads/{branche}"], verifier=False).returncode == 0:
        raise RuntimeError(f"La branche locale existe déjà : {branche}.")
    commande(["git", "switch", "--create", branche, f"origin/{branche_cible}"])

    premisse = uchronie.premisse_complete or uchronie.resume
    lance_codex(prompt_scenario(uchronie, premisse), args.modele)
    scenario = uchronie.dossier / "scenario.md"
    if not scenario.is_file():
        raise RuntimeError(f"Codex n'a pas créé le scénario attendu : {scenario.relative_to(RACINE)}.")

    # La seconde étape est volontairement préparée après la première : elle
    # exploite les métadonnées réellement mises à jour par le scénario.
    uchronie_habillee = charge_uchronie(uchronie.dossier / "fiche.yaml", RACINE / "assets" / "jaquettes-defaut")
    premisse_habillage = uchronie_habillee.premisse_complete or uchronie_habillee.resume
    lance_codex(prompt_fiche(uchronie_habillee, premisse_habillage), args.modele)

    verifie_qualite()
    if not sortie(["git", "status", "--porcelain=v1"]):
        raise RuntimeError("Codex n'a produit aucune modification à commettre.")
    commande(["git", "add", "--all"])
    commande(["git", "commit", "--message", f"Développe le scénario {uchronie.titre}"])
    commande(["git", "push", "--set-upstream", "origin", branche])
    cree_merge_request(uchronie_habillee, branche, branche_cible)


if __name__ == "__main__":
    main()
