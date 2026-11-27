#!/usr/bin/env python3
"""Développe une prémisse tirée au sort, puis ouvre sa merge request GitLab.

L'automatisation s'appuie sur les générateurs de prompts du projet : leur
contenu ne peut donc pas diverger de celui affiché dans les « Coulisses de
production ». Elle commet, pousse et propose en merge request de brouillon le
scénario dès la première étape, puis enchaîne l'habillage, lance les contrôles
de la CI, commet, pousse et sort la merge request du brouillon.
"""

from __future__ import annotations

import argparse
import contextlib
import os
import re
import secrets
import shutil
import signal
import subprocess
import sys
from pathlib import Path

from uchronies.site import (
    SCENARIO_FILENAMES,
    Parcours,
    Uchronie,
    charge_parcours,
    charge_uchronie,
    charge_uchronies,
    prompt_fiche,
    prompt_scenario,
)

# La classe XIV rassemble les croisements : ces fiches supposent l'existence
# d'autres scénarios et ne sont donc jamais un point d'entrée.
CLASSE_COMPOSITES = 14
AGENT_DEFAUT = "codex"
SANDBOX_DEFAUT = "workspace-write"
# Les étapes observées tiennent entre sept et quinze minutes. Au-delà d'une
# heure, l'agent n'avance plus : mieux vaut une étape en échec, que le script
# sait rattraper, qu'une tâche cron qui attend sans rien signaler.
DELAI_AGENT_DEFAUT = 3600.0
# Après la mise à mort, un descendant qui aurait survécu peut garder les tubes
# ouverts : l'attente de sa fin est bornée, sans quoi l'échec de l'étape se
# transformerait lui-même en blocage.
DELAI_MISE_A_MORT = 10.0
MODULES_QUALITE = ("ruff", "pytest")

CADRE_AUTOMATISATION = """

Cadre de cette automatisation
Réalise uniquement l'étape éditoriale demandée ci-dessus. Ne crée aucun commit,
ne pousse aucune branche, ne crée aucune merge request et ne change pas de
branche : le script appelant s'en charge à la fin de chaque étape. Ne modifie
pas de fichiers hors du périmètre justifié par cette fiche et ses relations.
"""


class ErreurAutomatisation(RuntimeError):
    """Échec prévisible, rapporté à l'utilisateur sans trace d'appels Python."""


def message_echec(arguments: list[str], resultat: subprocess.CompletedProcess[str]) -> str:
    """Compose un message d'échec qui conserve la sortie capturée de la commande."""
    entete = f"Échec de la commande (code {resultat.returncode}) : {' '.join(arguments)}"
    details = [flux.strip() for flux in (resultat.stdout, resultat.stderr) if flux and flux.strip()]
    return "\n".join([entete, *details])


def environnement(racine: Path) -> dict[str, str]:
    """Expose le `src` du dépôt visé aux commandes lancées, même hors installation."""
    variables = os.environ.copy()
    source_python = racine / "src"
    if source_python.is_dir():
        chemin = variables.get("PYTHONPATH")
        variables["PYTHONPATH"] = str(source_python) + (os.pathsep + chemin if chemin else "")
    # Les sorties Git, Ruff et pytest sont lues en UTF-8 : la page de code
    # Windows tronquerait les accents des titres et des chemins du corpus.
    variables["PYTHONIOENCODING"] = "utf-8"
    return variables


def termine_descendance(processus: subprocess.Popen[str], *, session_propre: bool) -> None:
    """Tue le processus et ce qu'il a lancé.

    La CLI d'un agent enchaîne plusieurs processus : tuer le premier laisserait
    les suivants écrire dans le dépôt après l'échec de l'étape. Sous Windows,
    où il n'existe pas de groupe tuable, `taskkill /T` suit l'arborescence que
    le système connaît. Le repli sur `kill` n'atteint que le premier processus :
    c'est la limite assumée là où ni l'un ni l'autre n'est disponible.

    `session_propre` dit si la commande a été isolée, ce que seul un `delai` lui
    accorde. Sans cette isolation, son groupe de processus est celui du script
    appelant : le viser enverrait `SIGKILL` au script lui-même, qui ne
    nettoierait plus le dépôt, n'annoncerait rien et sortirait en 137 au lieu de
    130.
    """
    if session_propre and hasattr(os, "killpg"):
        try:
            os.killpg(os.getpgid(processus.pid), getattr(signal, "SIGKILL", signal.SIGTERM))
            return
        except OSError:
            pass
    elif os.name == "nt" and shutil.which("taskkill"):
        arbre = subprocess.run(
            ["taskkill", "/T", "/F", "/PID", str(processus.pid)],
            check=False,
            capture_output=True,
        )
        if arbre.returncode == 0:
            return
    processus.kill()


def attend_la_mise_a_mort(processus: subprocess.Popen[str]) -> None:
    """Récupère le processus tué, sans se laisser retenir par un survivant."""
    with contextlib.suppress(subprocess.TimeoutExpired):
        processus.communicate(timeout=DELAI_MISE_A_MORT)


def commande(
    racine: Path,
    arguments: list[str],
    *,
    capture_sortie: bool = False,
    verifier: bool = True,
    delai: float | None = None,
    sans_entree: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Exécute une commande depuis la racine du dépôt, en décodant sa sortie en UTF-8.

    `delai` borne l'attente en secondes et transforme un processus qui n'avance
    plus en étape échouée : sans lui, une tâche cron attend indéfiniment sans
    rien signaler. La commande part alors dans sa propre session, pour que
    l'expiration emporte aussi sa descendance.

    Une interruption au clavier est traitée comme l'expiration : la commande
    ayant sa propre session, le `SIGINT` du terminal ne l'atteint plus, et
    l'appelant s'apprête à nettoyer le dépôt — jusqu'à supprimer la branche de
    travail — pendant que l'agent continuerait d'y écrire.

    `sans_entree` ferme l'entrée standard. `codex exec` lit celle qu'il hérite
    pour l'ajouter à sa consigne : sous cron elle vaut `/dev/null` et se ferme
    aussitôt, mais depuis une unité systemd, un job de CI ou un terminal
    redirigé, elle peut ne jamais se fermer — l'agent reste alors avant même
    d'avoir démarré, et le délai s'écoule pour rien.
    """
    flux = subprocess.PIPE if capture_sortie else None
    # Seule une commande bornée mérite sa propre session : l'isolement sert à
    # pouvoir tuer sa descendance, et il coûte le chemin du SIGINT du terminal.
    session_propre = delai is not None and os.name == "posix"
    try:
        processus = subprocess.Popen(
            arguments,
            cwd=racine,
            env=environnement(racine),
            encoding="utf-8",
            errors="replace",
            stdin=subprocess.DEVNULL if sans_entree else None,
            stdout=flux,
            stderr=flux,
            start_new_session=session_propre,
        )
    except OSError as erreur:
        raise ErreurAutomatisation(f"Commande impossible à lancer : {' '.join(arguments)}\n{erreur}") from erreur
    try:
        standard, erreurs = processus.communicate(timeout=delai)
    except subprocess.TimeoutExpired:
        termine_descendance(processus, session_propre=session_propre)
        attend_la_mise_a_mort(processus)
        raise ErreurAutomatisation(
            f"Commande interrompue après {delai:.0f} s sans se terminer : {' '.join(arguments)}"
        ) from None
    except KeyboardInterrupt:
        termine_descendance(processus, session_propre=session_propre)
        attend_la_mise_a_mort(processus)
        raise
    resultat = subprocess.CompletedProcess(arguments, processus.returncode, standard, erreurs)
    if verifier and resultat.returncode != 0:
        raise ErreurAutomatisation(message_echec(arguments, resultat))
    return resultat


def sortie(racine: Path, arguments: list[str]) -> str:
    """Retourne la sortie standard d'une commande, débarrassée de ses espaces."""
    return commande(racine, arguments, capture_sortie=True).stdout.strip()


def resout_outil(nom: str) -> str:
    """Résout un exécutable du PATH et retourne son chemin complet.

    Le chemin complet est indispensable sous Windows : `CreateProcess` ne
    complète que les `.exe`, si bien qu'un agent installé en `.cmd` reste
    introuvable lorsqu'on se contente de son nom.
    """
    chemin = shutil.which(nom)
    if chemin is None:
        raise ErreurAutomatisation(f"Outil requis introuvable : {nom}.")
    return chemin


def exige_modules_qualite() -> None:
    """Échoue avant d'appeler l'agent si les contrôles de la CI sont indisponibles."""
    for module in MODULES_QUALITE:
        resultat = subprocess.run([sys.executable, "-c", f"import {module}"], capture_output=True, check=False)
        if resultat.returncode != 0:
            raise ErreurAutomatisation(
                f"Module requis introuvable : {module}. "
                'Installez les outils du dépôt avec `python -m pip install -e ".[dev]"`.'
            )


def racine_depot(depart: Path) -> Path:
    """Retrouve la racine du clone Git qui contient le dossier indiqué.

    Le module étant installé, `__file__` ne désigne plus le dépôt : la racine se
    déduit de Git, ce qui fonctionne aussi depuis un `git worktree`, où `.git`
    est un fichier et non un dossier.
    """
    try:
        resultat = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            check=False,
            cwd=depart,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as erreur:
        raise ErreurAutomatisation(f"Git est introuvable ou le dossier est inaccessible : {erreur}") from erreur
    if resultat.returncode != 0:
        raise ErreurAutomatisation(f"Le dossier n'appartient à aucun clone Git : {depart}.")
    return Path(resultat.stdout.strip()).resolve()


def exige_depot_propre(racine: Path) -> None:
    """Empêche d'embarquer, au commit final, des modifications étrangères."""
    modifications = sortie(racine, ["git", "status", "--porcelain=v1"])
    if modifications:
        raise ErreurAutomatisation(
            "Le dépôt doit être propre avant l'automatisation, "
            "afin de ne pas commettre des modifications étrangères.\n" + modifications
        )


def exige_identite_git(racine: Path) -> None:
    """Échoue avant l'agent quand Git ne pourrait pas signer ses commits.

    `git var` résout l'identité comme le fera `git commit` : configuration,
    mais aussi `GIT_AUTHOR_NAME`, `GIT_COMMITTER_EMAIL`, `EMAIL`… qu'une tâche
    cron ou un job de CI peut fournir sans fichier de configuration. Lire
    `git config --get user.name` refuserait une identité dont Git se contente.
    """
    for variable in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
        resultat = commande(
            racine,
            ["git", "var", variable],
            capture_sortie=True,
            verifier=False,
        )
        if resultat.returncode != 0 or not resultat.stdout.strip():
            raison = next((ligne for ligne in reversed(resultat.stderr.splitlines()) if ligne.strip()), "")
            raise ErreurAutomatisation(
                f"Identité Git incomplète ({variable}) : Git ne pourrait pas committer. "
                "Configurez-la avec `git config --global user.name …` et `git config --global user.email …`, "
                "ou par les variables GIT_AUTHOR_NAME, GIT_AUTHOR_EMAIL, GIT_COMMITTER_NAME et GIT_COMMITTER_EMAIL."
                + (f" Git répond : {raison.strip()}" if raison else "")
            )


def branche_courante(racine: Path) -> str:
    """Retourne la branche sur laquelle le dépôt se trouve au démarrage."""
    return sortie(racine, ["git", "rev-parse", "--abbrev-ref", "HEAD"])


def branche_distante_par_defaut(racine: Path) -> str:
    """Détermine la branche par défaut exposée par origin/HEAD, en la réparant au besoin."""
    prefixe = "refs/remotes/origin/"
    for reparation in (False, True):
        if reparation:
            # Un clone créé avec `--single-branch`, ou dont le HEAD distant a
            # changé, ne publie pas origin/HEAD : la référence se recalcule.
            print("origin/HEAD est absent : détection de la branche par défaut.")
            commande(racine, ["git", "remote", "set-head", "origin", "--auto"], capture_sortie=True, verifier=False)
        resultat = commande(
            racine,
            ["git", "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD"],
            capture_sortie=True,
            verifier=False,
        )
        reference = resultat.stdout.strip()
        if reference.startswith(prefixe):
            return reference.removeprefix(prefixe)
    raise ErreurAutomatisation(
        "La branche par défaut d'origin reste indéterminée. "
        "Vérifiez le dépôt distant, puis lancez `git remote set-head origin --auto`."
    )


def est_premisse_a_developper(uchronie: Uchronie) -> bool:
    """Indique qu'une prémisse peut être développée par l'automatisation.

    Les scénarios composites et les variantes supposent l'existence d'un autre
    récit : ils ne sont jamais développables. Les contraintes qui tiennent aux
    parcours — miroirs et ordre des cycles — sont appliquées à part par
    :func:`premisses_eligibles`, car un ciblage explicite les lève. Les
    scénarios apparentés restent éligibles, car ce lien est seulement une
    proximité éditoriale et ne rend pas la prémisse dépendante.
    """
    if uchronie.format_editorial != "premisse" or uchronie.statut != "a_developper" or uchronie.developpe:
        return False
    return not (uchronie.classe_id == CLASSE_COMPOSITES or uchronie.variantes)


def appartient_a_un_miroir(uchronie: Uchronie, parcours: dict[str, Parcours]) -> bool:
    """Indique qu'une fiche est prise dans une composition en miroir.

    Un miroir s'écrit en regard de ses autres membres : il n'est pas un point
    d'entrée du tirage, mais reste développable quand on le désigne.
    """
    return any(
        ensemble.type_parcours == "miroir"
        for ensemble in parcours.values()
        if any(membre.scenario == uchronie.slug_editorial for membre in ensemble.membres)
    )


def premiere_premisse_non_developpee(parcours: Parcours, par_slug: dict[str, Uchronie]) -> Uchronie | None:
    """Retourne le premier épisode principal non rédigé d'un cycle."""
    for membre in sorted(parcours.membres, key=lambda item: item.cle_numero):
        if membre.relation != "principal":
            continue
        uchronie = par_slug.get(membre.scenario)
        if uchronie is not None and not uchronie.developpe:
            return uchronie
    return None


def est_prochaine_premisse_de_cycle(
    uchronie: Uchronie, parcours: dict[str, Parcours], par_slug: dict[str, Uchronie]
) -> bool:
    """Vérifie qu'une fiche est développable à ce stade dans chacun de ses cycles.

    Un épisode principal doit être le premier principal non rédigé. Un récit
    parallèle ou un spin-off est disponible dès que son épisode-parent l'est.
    Une fiche hors cycle reste éligible.
    """
    apparitions = [
        (ensemble, membre)
        for ensemble in parcours.values()
        if ensemble.type_parcours == "cycle"
        for membre in ensemble.membres
        if membre.scenario == uchronie.slug_editorial
    ]
    for ensemble, membre in apparitions:
        if membre.relation == "principal":
            if premiere_premisse_non_developpee(ensemble, par_slug) is not uchronie:
                return False
        elif membre.rattache_a:
            parent = par_slug.get(membre.rattache_a)
            if parent is None or not parent.developpe:
                return False
    return True


def premisses_eligibles(source: Path, *, respecte_parcours: bool = True) -> list[Uchronie]:
    """Liste les fiches développables.

    Le tirage aléatoire écarte les miroirs et ne conserve que le prochain jalon
    de chaque parcours chronologique. Un ciblage explicite désactive ces deux
    contraintes, pour développer une étape précise d'un cycle ou un membre
    choisi d'un miroir.
    """
    parcours = charge_parcours(source)
    uchronies = charge_uchronies(source)
    candidates = [uchronie for uchronie in uchronies if est_premisse_a_developper(uchronie)]
    if not respecte_parcours:
        return candidates
    par_slug = {uchronie.slug_editorial: uchronie for uchronie in uchronies}
    return [
        uchronie
        for uchronie in candidates
        if not appartient_a_un_miroir(uchronie, parcours)
        and est_prochaine_premisse_de_cycle(uchronie, parcours, par_slug)
    ]


def choisit_premisse(source: Path, numero: str | None) -> Uchronie:
    """Tire une fiche, ou retrouve la prémisse développable demandée explicitement."""
    candidates = premisses_eligibles(source, respecte_parcours=numero is None)
    if not candidates:
        raise ErreurAutomatisation("Aucune prémisse à développer n'est disponible.")
    if numero is None:
        return secrets.choice(candidates)
    for uchronie in candidates:
        if uchronie.identifiant == numero or uchronie.slug_editorial == numero:
            return uchronie
    raise ErreurAutomatisation(f"La prémisse développable {numero!r} est introuvable.")


def nom_branche(uchronie: Uchronie) -> str:
    """Construit un nom de branche stable et Git-compatible pour la fiche choisie."""
    slug = re.sub(r"-+", "-", re.sub(r"[^a-z0-9-]+", "-", uchronie.slug_editorial.lower())).strip("-")
    return f"codex/developpe-{uchronie.identifiant}-{slug}"[:120].rstrip("-.")


def arguments_agent(executable: str, racine: Path, modele: str | None, sandbox: str, consigne: str) -> list[str]:
    """Compose la ligne de commande de l'agent, selon la CLI reconnue.

    L'automatisation tourne en cron sans surveillance : `approval_policy` est
    forcée à `never` par `-c`, pour qu'aucune requête d'outil ne puisse rester
    pendante. Le défaut de `codex exec` ne suffit pas, car un
    `approvals_reviewer` déclaré dans `~/.codex/config.toml` le rebascule en
    `on-request`. Le bac à sable est alors transmis explicitement, quel que
    soit le mode.

    `--approve-for-me` ne convient pas ici : il laisse `approval: on-request`
    en confiant les demandes à une revue automatique qui peut aussi les
    refuser, et il ne se combine pas avec `--sandbox`.
    """
    nom = Path(executable).stem.lower()
    if nom.startswith("codex"):
        arguments = [
            executable,
            "exec",
            "-c",
            'approval_policy="never"',
            "--sandbox",
            sandbox,
            "--cd",
            racine.as_posix(),
        ]
        if modele:
            arguments.extend(["--model", modele])
        return [*arguments, consigne]
    if nom.startswith("claude"):
        arguments = [executable, "--print", "--permission-mode", "acceptEdits"]
        if modele:
            arguments.extend(["--model", modele])
        return [*arguments, consigne]
    arguments = [executable]
    if modele:
        arguments.extend(["--model", modele])
    return [*arguments, consigne]


def lance_agent(racine: Path, executable: str, prompt: str, modele: str | None, sandbox: str, delai: float) -> None:
    """Lance une étape de production, sans lui confier les opérations Git finales.

    Un `delai` nul lève la limite : l'étape attend alors l'agent sans borne.
    """
    consigne = prompt + CADRE_AUTOMATISATION
    commande(
        racine,
        arguments_agent(executable, racine, modele, sandbox, consigne),
        delai=delai or None,
        sans_entree=True,
    )


def scenario_redige(dossier: Path) -> Path | None:
    """Retourne le texte produit par l'agent, quel que soit son nom accepté."""
    for nom in SCENARIO_FILENAMES:
        chemin = dossier / nom
        if chemin.is_file():
            return chemin
    return None


def verifie_fiches(racine: Path) -> None:
    """Rejoue la validation du corpus, seul contrôle utile entre les deux étapes.

    Ruff et pytest portent sur le code Python, qu'une étape éditoriale ne
    touche pas : les relancer entre les deux étapes doublerait leur durée sans
    rien apprendre.
    """
    commande(racine, [sys.executable, "-m", "uchronies.verifier"])


def commet_etape(racine: Path, message: str) -> bool:
    """Commet le travail en attente et indique si un commit a été créé."""
    if not sortie(racine, ["git", "status", "--porcelain=v1"]):
        return False
    commande(racine, ["git", "add", "--all"])
    commande(racine, ["git", "commit", "--message", message])
    return True


def pousse_branche(racine: Path, branche: str, options: list[str] | None = None) -> None:
    """Pousse la branche de travail sur origin, avec ses éventuelles push options."""
    commande(racine, ["git", "push", "--set-upstream", "origin", branche, *(options or [])])


def verifie_qualite(racine: Path) -> None:
    """Exécute les contrôles de CI avant toute publication Git."""
    commandes = (
        [sys.executable, "-m", "uchronies.verifier"],
        [sys.executable, "-m", "ruff", "check", "."],
        [sys.executable, "-m", "ruff", "format", "--check", "."],
        [sys.executable, "-m", "pytest"],
        [sys.executable, "-m", "uchronies.site", "--sortie", "public"],
    )
    for verification in commandes:
        commande(racine, verification)


def valeur_option_poussee(valeur: str) -> str:
    """Met une valeur en forme pour une push option Git.

    Git n'accepte aucun saut de ligne littéral dans une push option : GitLab
    reconvertit en revanche la séquence `\\n` en retour à la ligne dans la
    description de la merge request.
    """
    return valeur.replace("\r\n", "\n").replace("\n", "\\n")


def options_merge_request(uchronie: Uchronie, branche_cible: str, *, brouillon: bool) -> list[str]:
    """Compose les push options qui font ouvrir la merge request par GitLab.

    Elles évitent un outil supplémentaire : le serveur crée la MR pendant le
    `git push` et renvoie son URL dans les messages `remote:`. Une MR déjà
    ouverte pour la branche n'est pas dupliquée : les mêmes options, repassées
    à la poussée suivante, mettent à jour son titre et sa description.

    `brouillon` ouvre la MR de l'étape 1 derrière le préfixe `Draft:` de
    GitLab : elle porte le scénario rédigé sans prétendre que l'habillage
    existe, et la poussée finale lève ce préfixe.
    """
    titre = f"Développe le scénario {uchronie.titre}"
    etapes = """- rédaction de `scenario.md` ;
- fiche, habillage, jaquette et sources associés."""
    if brouillon:
        titre = f"Draft: {titre}"
        reste = """**Étape 1 sur 2.** Le scénario est rédigé ; la fiche, l'habillage, la jaquette
et les relations restent à produire. La merge request sortira du brouillon à la
poussée de la seconde étape.

Contrôle lancé : `uchronies-verifier`."""
    else:
        reste = "Contrôles lancés : `uchronies-verifier`, Ruff, pytest et génération de `public/`."
    description = f"""## Génération automatique

Développe la prémisse n° {uchronie.identifiant} — {uchronie.titre} — en deux étapes :

{etapes}

{reste}"""
    options = (
        "merge_request.create",
        f"merge_request.target={branche_cible}",
        f"merge_request.title={valeur_option_poussee(titre)}",
        f"merge_request.description={valeur_option_poussee(description)}",
    )
    return [argument for option in options for argument in ("--push-option", option)]


def travail_produit(racine: Path, branche_cible: str) -> bool:
    """Indique si l'agent a laissé quelque chose derrière lui, commis ou non."""
    if sortie(racine, ["git", "status", "--porcelain=v1"]):
        return True
    commits = commande(
        racine,
        ["git", "rev-list", "--count", f"origin/{branche_cible}..HEAD"],
        capture_sortie=True,
        verifier=False,
    )
    return commits.returncode == 0 and commits.stdout.strip() not in ("", "0")


def abandonne_branche(racine: Path, branche: str, branche_initiale: str, branche_cible: str, *, poussee: bool) -> None:
    """Après un échec, restaure la branche de départ lorsque rien n'a été produit.

    `poussee` vient de l'étape 1 elle-même, et non d'un
    `refs/remotes/origin/<branche>` : le nom de branche étant déterministe, une
    référence de suivi laissée par une exécution antérieure ferait annoncer une
    poussée qui n'a pas eu lieu ici.
    """
    if travail_produit(racine, branche_cible):
        publiee = (
            " Elle est déjà poussée sur origin, où sa merge request porte le scénario de l'étape 1 en brouillon."
            if poussee
            else ""
        )
        print(
            f"Le travail de l'agent est conservé sur la branche {branche}.{publiee} "
            f"Revenez à votre point de départ avec `git switch {branche_initiale}` une fois inspecté.",
            file=sys.stderr,
        )
        return
    commande(racine, ["git", "switch", branche_initiale], capture_sortie=True, verifier=False)
    commande(racine, ["git", "branch", "--delete", "--force", branche], capture_sortie=True, verifier=False)
    print(f"Rien n'a été produit : la branche {branche} a été supprimée.", file=sys.stderr)


def developpe(uchronie: Uchronie, racine: Path, agent: str, args: argparse.Namespace) -> None:
    """Enchaîne les deux étapes éditoriales, les contrôles, puis la publication Git.

    Le scénario rédigé est commis, poussé et proposé en merge request de
    brouillon dès la fin de la première étape : la branche et sa MR portent
    donc déjà le texte si l'habillage, les contrôles ou la poussée finale
    échouent ensuite.
    """
    premisse = uchronie.premisse_complete or uchronie.resume
    print("Étape 1/2 : rédaction du scénario.")
    lance_agent(racine, agent, prompt_scenario(uchronie, premisse), args.modele, args.sandbox, args.delai_agent)
    if scenario_redige(uchronie.dossier) is None:
        attendu = uchronie.dossier.relative_to(racine) / SCENARIO_FILENAMES[0]
        raise ErreurAutomatisation(f"L'agent n'a pas créé le scénario attendu : {attendu}.")

    # Le texte est commis, poussé et proposé en merge request avant d'être
    # validé : l'étape la plus longue de l'automatisation est ainsi à l'abri,
    # même si la fiche réécrite se révèle fautive, si le quota de l'agent
    # s'épuise pendant l'habillage ou si les contrôles échouent ensuite.
    if not commet_etape(racine, f"Rédige le scénario {uchronie.titre}"):
        raise ErreurAutomatisation("L'étape 1 n'a laissé aucune modification à commettre.")
    if args.sans_publication:
        print("Publication ignorée : le scénario reste commis localement.")
    else:
        print("Poussée du scénario rédigé et ouverture de la merge request en brouillon.")
        pousse_branche(racine, args.branche, options_merge_request(uchronie, args.branche_cible, brouillon=True))
        args.poussee = True
    verifie_fiches(racine)

    # La seconde étape est volontairement préparée après la première : elle
    # exploite les métadonnées réellement mises à jour par le scénario.
    try:
        uchronie_habillee = charge_uchronie(uchronie.dossier / "fiche.yaml", racine / "assets" / "jaquettes-defaut")
    except Exception as erreur:
        raise ErreurAutomatisation(f"La fiche réécrite à l'étape 1 est illisible : {erreur}") from erreur
    premisse_habillage = uchronie_habillee.premisse_complete or uchronie_habillee.resume
    print("Étape 2/2 : fiche, habillage et relations.")
    lance_agent(
        racine, agent, prompt_fiche(uchronie_habillee, premisse_habillage), args.modele, args.sandbox, args.delai_agent
    )

    print("Contrôles de qualité.")
    verifie_qualite(racine)
    if not commet_etape(racine, f"Habille le scénario {uchronie.titre}"):
        raise ErreurAutomatisation("L'étape 2 n'a produit aucune modification à commettre.")
    if args.sans_publication:
        print("Publication ignorée : les commits restent locaux.")
        return
    print("Publication de l'habillage et sortie du brouillon.")
    pousse_branche(racine, args.branche, options_merge_request(uchronie_habillee, args.branche_cible, brouillon=False))


def arguments_cli(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--depot",
        type=Path,
        default=None,
        help="racine du clone à traiter ; par défaut, celle du dossier courant",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="affiche la prémisse et la branche qui seraient choisies sans modifier le dépôt",
    )
    parser.add_argument(
        "--numero",
        help=(
            "choisit cette prémisse (numéro « classe-rang », par exemple 12-34, ou slug) "
            "au lieu d'un tirage aléatoire, même si elle est ultérieure dans un cycle ou prise dans un miroir"
        ),
    )
    parser.add_argument("--agent", default=AGENT_DEFAUT, help=f"agent en ligne de commande à lancer ({AGENT_DEFAUT})")
    parser.add_argument("--modele", help="modèle à transmettre à l'agent")
    parser.add_argument(
        "--sandbox",
        default=SANDBOX_DEFAUT,
        help=f"bac à sable passé à Codex ({SANDBOX_DEFAUT}) ; l'agent doit pouvoir écrire dans le dépôt",
    )
    parser.add_argument(
        "--delai-agent",
        type=float,
        default=DELAI_AGENT_DEFAUT,
        help=(
            f"secondes accordées à chaque étape de l'agent ({DELAI_AGENT_DEFAUT:.0f}) ; "
            "au-delà, l'étape échoue au lieu d'attendre, et 0 lève la limite"
        ),
    )
    parser.add_argument(
        "--sans-publication",
        action="store_true",
        help="s'arrête aux commits locaux, sans jamais pousser la branche ni créer la merge request",
    )
    return parser.parse_args(argv)


def execute(args: argparse.Namespace) -> None:
    """Déroule l'automatisation complète à partir des arguments déjà analysés."""
    racine = racine_depot(args.depot.resolve() if args.depot else Path.cwd())
    source = racine / "scenarios_par_classe"
    if not source.is_dir():
        raise ErreurAutomatisation(f"Le clone ne contient pas de corpus : {source}.")

    uchronie = choisit_premisse(source, args.numero)
    args.branche = nom_branche(uchronie)
    print(f"Dépôt : {racine}")
    print(f"Prémisse choisie : n° {uchronie.identifiant} — {uchronie.titre}")
    print(f"Dossier : {uchronie.dossier.relative_to(racine)}")
    print(f"Branche : {args.branche}")
    if args.dry_run:
        return

    resout_outil("git")
    exige_modules_qualite()
    exige_depot_propre(racine)
    exige_identite_git(racine)
    agent = resout_outil(args.agent)

    branche_initiale = branche_courante(racine)
    args.branche_cible = branche_distante_par_defaut(racine)
    args.poussee = False
    commande(racine, ["git", "fetch", "origin", args.branche_cible])
    existante = commande(
        racine, ["git", "show-ref", "--verify", "--quiet", f"refs/heads/{args.branche}"], verifier=False
    )
    if existante.returncode == 0:
        raise ErreurAutomatisation(f"La branche locale existe déjà : {args.branche}.")
    commande(racine, ["git", "switch", "--create", args.branche, f"origin/{args.branche_cible}"])
    try:
        developpe(uchronie, racine, agent, args)
    except BaseException:
        abandonne_branche(racine, args.branche, branche_initiale, args.branche_cible, poussee=args.poussee)
        raise


def main(argv: list[str] | None = None) -> int:
    try:
        execute(arguments_cli(argv))
    except ErreurAutomatisation as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrompu.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
