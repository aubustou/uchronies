"""Commande `atelier` : sonder le serveur, extraire, transcrire, exporter les schémas, banc d'essai,
méthode humaine de comparaison."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from atelier import __version__, humain
from atelier.banc import SondeGPU, compare, ecrit_banc, environnement
from atelier.client import Client, ErreurServeur
from atelier.config import Config, charge_config
from atelier.documents import charge_document
from atelier.domaine import charge_domaine
from atelier.extraction import Atelier, _resume, lit_json
from atelier.journal import Chrono, Journal
from atelier.rapport import rapport_markdown
from atelier.schemas import erreurs, exporte


def _atelier(config: Config) -> Atelier:
    journal = Journal(config.dossier_travail / "journal.jsonl")
    return Atelier(config, charge_domaine(config.domaine), Client(config.modele), journal)


def ecrit_sorties(resultat: dict, rapport: str, dossier: Path) -> None:
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "resultat.json").write_text(json.dumps(resultat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (dossier / "rapport.md").write_text(rapport, encoding="utf-8")


def cmd_extraire(args: argparse.Namespace, config: Config) -> int:
    atelier = _atelier(config)
    for chemin in args.fichiers:
        resultat, mesures, dossier = atelier.traite(chemin)
        ecrit_sorties(resultat, rapport_markdown(resultat, mesures), dossier)
        print(
            f"{chemin} : {len(resultat['evenements'])} événements, {len(resultat['entites'])} entités, "
            f"{len(resultat['rejets'])} rejets → {dossier}"
        )
    return 0


def cmd_transcrire(args: argparse.Namespace, config: Config) -> int:
    """Page numérisée → texte, par le modèle visuel ; le texte s'extrait ensuite comme un Markdown."""
    from atelier.lecture import empreinte_consigne, transcrit

    client = Client(config.modele)
    sortie = args.sortie or config.dossier_travail
    # Une sortie est nommée d'après la source : deux sources de même nom de base
    # s'écraseraient, et la première transcription serait perdue avec sa mesure.
    # Le doublon est refusé avant tout appel au modèle ; seule une même source
    # peut remplacer sa propre transcription.
    vues: dict[str, Path] = {}
    for chemin in args.fichiers:
        if chemin.stem in vues:
            raise ValueError(
                f"{vues[chemin.stem]} et {chemin} donneraient la même sortie {chemin.stem}.transcription.md."
            )
        vues[chemin.stem] = chemin
        anterieure = sortie / f"{chemin.stem}.transcription.json"
        if anterieure.is_file():
            source = json.loads(anterieure.read_text(encoding="utf-8")).get("sha256_source")
            if source != hashlib.sha256(chemin.read_bytes()).hexdigest():
                raise ValueError(
                    f"{anterieure} transcrit une autre source que {chemin} : choisissez une autre --sortie."
                )
    sortie.mkdir(parents=True, exist_ok=True)
    for chemin in args.fichiers:
        transcription = transcrit(client, chemin)
        texte = sortie / f"{chemin.stem}.transcription.md"
        texte.write_text(transcription.texte, encoding="utf-8")
        mesures = {
            "atelier": __version__,
            "date": datetime.now(UTC).isoformat(),
            "source": str(chemin),
            "sha256_source": transcription.sha256_source,
            # Ce qui lie la mesure au texte : `atelier extraire` ne renvoie une
            # citation à sa page que si la transcription n'a pas changé depuis.
            "sha256_transcription": hashlib.sha256(texte.read_bytes()).hexdigest(),
            "transcription": texte.name,
            "modele": {"parametres": config.modele.publiable(), "empreinte_consigne": empreinte_consigne()},
            "pages": transcription.pages,
            "alertes": transcription.alertes,
        }
        (sortie / f"{chemin.stem}.transcription.json").write_text(
            json.dumps(mesures, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"{chemin} : {len(transcription.pages)} page(s), {len(transcription.texte)} caractères → {texte}")
        for alerte in transcription.alertes:
            print(f"  alerte, {alerte}")
    return 0


def cmd_schemas(args: argparse.Namespace, config: Config) -> int:
    for chemin in exporte(charge_domaine(config.domaine)):
        print(chemin)
    return 0


def cmd_sonder(args: argparse.Namespace, config: Config) -> int:
    """Teste ce que le serveur fait réellement, au lieu de le présumer."""
    client = Client(config.modele)
    rapport: dict = {"date": datetime.now(UTC).isoformat(), "url": config.modele.url, "tests": {}}

    def essai(nom: str, fonction) -> None:
        chrono = Chrono()
        try:
            with chrono:
                rapport["tests"][nom] = {"ok": True, **fonction()}
        except Exception as erreur:  # un échec d'essai est un résultat, pas un plantage
            rapport["tests"][nom] = {"ok": False, "erreur": f"{type(erreur).__name__}: {erreur}"}
        rapport["tests"][nom]["duree_s"] = chrono.duree
        print(f"{nom:<20} {'OK' if rapport['tests'][nom]['ok'] else 'ÉCHEC'}  {rapport['tests'][nom]}")

    essai("modeles", lambda: {"modeles": client.modeles()})

    def court() -> dict:
        r = client.complete([{"role": "user", "content": "Réponds seulement : prêt."}])
        return {"reponse": r.texte[:80], "fin": r.fin, "jetons_sortie": r.jetons_sortie}

    essai("completion_courte", court)

    def debit() -> dict:
        r = client.complete([{"role": "user", "content": "Écris un texte de 400 mots sur la Loire, sans titre."}])
        return {
            "jetons_sortie": r.jetons_sortie,
            "debit_jetons_s": round(r.jetons_sortie / r.duree_s, 1) if r.jetons_sortie and r.duree_s else None,
            "note": "débit de bout en bout, préremplissage compris",
        }

    essai("debit", debit)

    def structure() -> dict:
        schema = {
            "type": "object",
            "additionalProperties": False,
            "required": ["annee", "lieu"],
            "properties": {"annee": {"type": "integer"}, "lieu": {"type": "string"}},
        }
        client_structure = Client(replace(config.modele, sortie_structuree=True))
        r = client_structure.complete(
            [{"role": "user", "content": "La bataille de Valmy : année et lieu, en JSON."}], schema
        )
        donnees = lit_json(r.texte)
        ecarts = erreurs(schema, donnees)
        if ecarts:
            raise ValueError("sortie non conforme : " + "; ".join(ecarts))
        return {"reponse": donnees}

    essai("sortie_structuree", structure)
    sortie = config.dossier_travail / f"sonde-{datetime.now(UTC):%Y%m%dT%H%M%SZ}.json"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"→ {sortie}")
    return 0 if all(t["ok"] for t in rapport["tests"].values()) else 1


def trouve_reference(chemin: Path, dossier: Path | None) -> Path | None:
    """Référence collée au document, sinon cherchée dans `dossier`.

    Les documents du corpus s'appellent tous `scenario.md` : une référence
    rangée à part ne peut donc pas être retrouvée par le nom du fichier. Elle
    déclare le document qu'elle corrige dans un champ `document`, qui doit
    terminer le chemin de celui-ci.
    """
    voisine = chemin.with_name(chemin.stem + ".reference.json")
    if voisine.is_file():
        return voisine
    if dossier is None:
        return None
    cible = str(chemin.resolve())
    for candidate in sorted(dossier.glob("*.reference.json")):
        declare = json.loads(candidate.read_text(encoding="utf-8")).get("document")
        if declare and cible.endswith(str(Path(declare))):
            return candidate
    return None


def cmd_banc(args: argparse.Namespace, config: Config) -> int:
    atelier = _atelier(config)
    lignes = []
    for chemin in args.fichiers:
        reference = trouve_reference(chemin, args.references)
        if args.sans_cache:
            config.dossier_travail = args.sortie / f"travail-{time.time_ns()}"
            atelier = _atelier(config)
        with SondeGPU() as sonde, Chrono() as total:
            resultat, mesures, dossier = atelier.traite(chemin)
        ecrit_sorties(resultat, rapport_markdown(resultat, mesures), dossier)
        lignes.append(
            {
                "document": str(chemin),
                "reference": str(reference) if reference else None,
                "duree_totale_s": total.duree,
                "mesures": _resume(mesures),
                "evenements_retenus": len(resultat["evenements"]),
                "gpu": sonde.synthese(),
                "comparaison": compare(resultat, chemin, json.loads(reference.read_text(encoding="utf-8")))
                if reference
                else None,
            }
        )
        print(f"{chemin.name} : {total.duree:.1f} s")
    contexte = {
        "atelier": __version__,
        "date": datetime.now(UTC).isoformat(),
        "modele": config.modele.publiable(),
        "domaine": config.domaine,
        "taille_segment": config.taille_segment,
        "environnement": environnement(),
    }
    for chemin in ecrit_banc(args.sortie, lignes, contexte):
        print(f"→ {chemin}")
    return 0


def cmd_humain_verifier(args: argparse.Namespace, config: Config) -> int:
    """Vérifie une saisie humaine comme le code vérifie le modèle, sans rien corriger."""
    domaine = charge_domaine(config.domaine)
    code = 0
    for chemin in args.saisies:
        saisie = humain.charge_saisie(chemin)
        texte = charge_document(humain.document_de(saisie, args.racine)).texte
        problemes = humain.verifie(saisie, texte, list(domaine.categories), list(domaine.types_entite))
        bloquants = [m for niveau, m in problemes if niveau == humain.BLOQUANT]
        alertes = [m for niveau, m in problemes if niveau == humain.ALERTE]
        verdict = "à reprendre" if bloquants else "recevable"
        print(
            f"{chemin.name} : {len(saisie['evenements'])} événements, {verdict} "
            f"({len(bloquants)} bloquant(s), {len(alertes)} alerte(s))"
        )
        for message in bloquants:
            print(f"  - bloquant : {message}")
        for message in alertes:
            print(f"  - alerte : {message}")
        # Une alerte n'empêche pas la mesure : seul un point bloquant fait échouer.
        code = code or (1 if bloquants else 0)
    return code


def cmd_humain_chrono(args: argparse.Namespace, config: Config) -> int:
    """Ouvre ou ferme une étape chronométrée dans `humain.csv`."""
    etape = "stop" if args.scenario == "stop" else args.etape
    scenario = None if args.scenario == "stop" else args.scenario
    if etape is None:
        raise ValueError("préciser l'étape : lecture, saisie ou verification, ou `atelier humain chrono stop`")
    for message in humain.chrono(args.fichier, scenario, etape, args.relecteur, datetime.now().astimezone()):
        print(message)
    return 0


def cmd_humain_comparer(args: argparse.Namespace, config: Config) -> int:
    """Confronte chaque saisie aux références et aux passes du modèle sur le même document."""
    temps = humain.lit_temps(args.temps)
    confrontations = []
    for chemin in args.saisies:
        saisie = humain.charge_saisie(chemin)
        document = humain.document_de(saisie, args.racine)
        confrontations.append(
            humain.confronte(
                saisie,
                document,
                humain.references_de(document, args.references),
                humain.passes_de(document, args.passes),
                temps,
            )
        )
    args.sortie.mkdir(parents=True, exist_ok=True)
    chemin_json = args.sortie / "humain.json"
    chemin_json.write_text(json.dumps(confrontations, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    chemin_md = args.sortie / "humain.md"
    chemin_md.write_text(humain.rapport_markdown(confrontations), encoding="utf-8")
    for chemin in (chemin_json, chemin_md):
        print(f"→ {chemin}")
    return 0


def cmd_interface(args: argparse.Namespace, config: Config) -> int:
    """Sert l'interface de consultation et de correction, sur la boucle locale seulement."""
    from atelier.interface import serveur

    dossiers = args.dossiers or [config.dossier_travail]
    racines = [Path.cwd(), *args.documents]
    httpd = serveur(dossiers, racines, args.hote, args.port)
    print(f"Interface : http://{args.hote}:{httpd.server_address[1]}/ (Ctrl-C pour arrêter)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="atelier", description="Atelier local d'extraction documentaire.")
    parser.add_argument("--config", type=Path, help="fichier TOML (par défaut ./atelier.toml s'il existe)")
    parser.add_argument("--version", action="version", version=__version__)
    sous = parser.add_subparsers(dest="commande", required=True)
    sous.add_parser("sonder", help="teste le serveur d'inférence réel").set_defaults(action=cmd_sonder)
    transcrire = sous.add_parser("transcrire", help="PDF scanné ou image de page → texte, par le modèle visuel")
    transcrire.add_argument("fichiers", nargs="+", type=Path)
    transcrire.add_argument("--sortie", type=Path, help="dossier des transcriptions (par défaut : dossier_travail)")
    transcrire.set_defaults(action=cmd_transcrire)
    sous.add_parser("schemas", help="exporte les schémas JSON du domaine").set_defaults(action=cmd_schemas)
    extraire = sous.add_parser("extraire", help="document → JSON vérifié + rapport de qualité")
    extraire.add_argument("fichiers", nargs="+", type=Path)
    extraire.set_defaults(action=cmd_extraire)
    banc = sous.add_parser("banc", help="extraction mesurée, comparée aux références *.reference.json")
    banc.add_argument("fichiers", nargs="+", type=Path)
    banc.add_argument("--sortie", type=Path, default=Path("banc"))
    banc.add_argument("--sans-cache", action="store_true", help="ignore les extractions déjà en cache")
    banc.add_argument(
        "--references",
        type=Path,
        help="dossier de références rangées à l'écart du corpus (champ `document`)",
    )
    banc.set_defaults(action=cmd_banc)
    methode = sous.add_parser("humain", help="méthode humaine sans IA : vérifier, chronométrer, confronter au banc")
    actions = methode.add_subparsers(dest="action_humaine", required=True)
    racine = {"type": Path, "default": Path(".."), "help": "racine du dépôt, d'où partent les chemins `document`"}
    verifier = actions.add_parser("verifier", help="vérifie une saisie comme le code vérifie le modèle")
    verifier.add_argument("saisies", nargs="+", type=Path)
    verifier.add_argument("--racine", **racine)
    verifier.set_defaults(action=cmd_humain_verifier)
    chronometre = actions.add_parser("chrono", help="ouvre une étape dans humain.csv (ferme la précédente), ou `stop`")
    chronometre.add_argument("scenario", help="numéro du scénario, ou `stop`")
    chronometre.add_argument("etape", nargs="?", choices=humain.ETAPES, help="lecture, saisie ou verification")
    chronometre.add_argument("--fichier", type=Path, default=Path("seance-humaine/humain.csv"))
    chronometre.add_argument("--relecteur", default="relecteur")
    chronometre.set_defaults(action=cmd_humain_chrono)
    comparer = actions.add_parser("comparer", help="saisie face aux références et aux passes du modèle")
    comparer.add_argument("saisies", nargs="+", type=Path)
    comparer.add_argument("--racine", **racine)
    comparer.add_argument(
        "--references",
        type=Path,
        action="append",
        default=[],
        help="dossier de références (répétable : references, references/brouillons)",
    )
    comparer.add_argument(
        "--passes", type=Path, action="append", default=[], help="dossier où chercher les resultat.json (répétable)"
    )
    comparer.add_argument("--temps", type=Path, default=Path("seance-humaine/humain.csv"))
    comparer.add_argument("--sortie", type=Path, default=Path("seance-humaine/mesure"))
    comparer.set_defaults(action=cmd_humain_comparer)
    interface = sous.add_parser("interface", help="consulter, corriger et exporter les résultats dans un navigateur")
    interface.add_argument("dossiers", nargs="*", type=Path, help="dossiers à parcourir (par défaut : dossier_travail)")
    interface.add_argument(
        "--documents",
        type=Path,
        action="append",
        default=[],
        help="racine où chercher les documents extraits, en plus du dossier courant (répétable)",
    )
    interface.add_argument("--hote", default="127.0.0.1", help="adresse d'écoute, sur la boucle locale seulement")
    interface.add_argument("--port", type=int, default=8765)
    interface.set_defaults(action=cmd_interface)
    args = parser.parse_args(argv)
    try:
        return args.action(args, charge_config(args.config))
    except (ErreurServeur, ValueError, FileNotFoundError) as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
