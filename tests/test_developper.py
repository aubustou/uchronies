"""Tests de l'automatisation qui développe une prémisse."""

from __future__ import annotations

import argparse
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from uchronies.developper import (
    DELAI_AGENT_DEFAUT,
    ErreurAutomatisation,
    abandonne_branche,
    appartient_a_un_miroir,
    arguments_agent,
    branche_distante_par_defaut,
    choisit_premisse,
    commande,
    commet_etape,
    developpe,
    est_premisse_a_developper,
    est_prochaine_premisse_de_cycle,
    execute,
    exige_identite_git,
    lance_agent,
    nom_branche,
    options_merge_request,
    pousse_branche,
    premisses_eligibles,
    racine_depot,
    resout_outil,
    scenario_redige,
    termine_descendance,
)
from uchronies.site import MembreParcours, Parcours, ScenarioDeveloppe, Uchronie

RACINE_DEPOT = Path(__file__).resolve().parents[1]


def titre_pousse(options: list[str]) -> str:
    """Retrouve le titre de merge request transporté par des push options."""
    prefixe = "merge_request.title="
    return next(valeur for valeur in options[1::2] if valeur.startswith(prefixe)).removeprefix(prefixe)


def uchronie_de_test(**remplacements: object) -> Uchronie:
    """Construit une fiche minimale, sans passer par un corpus sur disque."""
    champs: dict[str, object] = {
        "identifiant": "615",
        "slug": "une-divergence-plausible",
        "slug_editorial": "XVI-615-une-divergence-plausible",
        "titre": "Une divergence plausible",
        "classe": "XVI. Anticipations",
        "classe_id": 16,
        "dossier": Path("scenarios_par_classe/16 - XVI. Anticipations/615 - Une divergence plausible"),
        "resume": "Une prémisse brève et précise.",
        "date_divergence": "2026",
        "precision_date": "annee",
        "source_idee": "Idée originale",
        "annee_divergence": 2026,
        "premisse_complete": None,
        "notes_conception": None,
        "lieux_divergence": [],
        "lieux_cites": [],
        "lieux_libres": [],
        "personnages": [],
        "personnages_libres": [],
        "organisations": [],
        "organisations_libres": [],
        "scenarios": [],
        "sources": None,
        "jaquette": None,
        "intro_jaquette": None,
        "niveau": "atelier",
        "format_editorial": "premisse",
        "statut": "a_developper",
        "mise_en_avant": False,
        "date_publication": "2026-01-01",
        "date_ajout": "2026-01-01",
        "periode": "anticipation",
        "plausibilite": "speculative",
        "echelle": "francaise",
    }
    champs.update(remplacements)
    return Uchronie(**champs)  # type: ignore[arg-type]


class TestSelectionDesPremisses(unittest.TestCase):
    def test_une_premisse_autonome_est_eligible(self) -> None:
        self.assertTrue(est_premisse_a_developper(uchronie_de_test()))

    def test_un_scenario_deja_redige_est_ecarte(self) -> None:
        avec_texte = uchronie_de_test(scenarios=[ScenarioDeveloppe("Scénario", "# Titre")])

        self.assertTrue(avec_texte.developpe)
        self.assertFalse(est_premisse_a_developper(avec_texte))

    def test_les_composites_et_les_variantes_sont_ecartes(self) -> None:
        self.assertFalse(est_premisse_a_developper(uchronie_de_test(classe_id=14)))
        self.assertFalse(est_premisse_a_developper(uchronie_de_test(variantes=["XVI-616-autre"])))

    def test_le_tirage_ecarte_les_miroirs_mais_le_ciblage_les_retrouve(self) -> None:
        cycle = uchronie_de_test(slug_editorial="cycle")
        miroir = uchronie_de_test(slug_editorial="miroir")
        autonome = uchronie_de_test(slug_editorial="autonome")
        parcours = {
            "cycle": Parcours(
                "cycle",
                "cycle",
                "Cycle",
                "Question ?",
                Path("."),
                membres=(MembreParcours("cycle", "Départ", "1", "principal"),),
            ),
            "miroir": Parcours(
                "miroir", "miroir", "Miroir", "Question ?", Path("."), membres=(MembreParcours("miroir", "En regard"),)
            ),
        }

        self.assertFalse(appartient_a_un_miroir(cycle, parcours))
        self.assertTrue(appartient_a_un_miroir(miroir, parcours))
        self.assertFalse(appartient_a_un_miroir(autonome, parcours))

        with (
            patch("uchronies.developper.charge_parcours", return_value=parcours),
            patch("uchronies.developper.charge_uchronies", return_value=[cycle, miroir, autonome]),
        ):
            self.assertEqual(premisses_eligibles(Path("corpus")), [cycle, autonome])
            self.assertEqual(premisses_eligibles(Path("corpus"), respecte_parcours=False), [cycle, miroir, autonome])
            self.assertIs(choisit_premisse(Path("corpus"), "miroir"), miroir)

    def test_seul_le_premier_jalon_non_redige_d_un_diptyque_chronologique_est_eligible(self) -> None:
        premier = uchronie_de_test(slug_editorial="premier")
        deuxieme = uchronie_de_test(slug_editorial="deuxieme")
        troisieme = uchronie_de_test(slug_editorial="troisieme")
        cycle = Parcours(
            "cycle",
            "cycle",
            "Cycle",
            "Question ?",
            Path("."),
            membres=(
                MembreParcours("premier", "Départ", "1", "principal"),
                MembreParcours("deuxieme", "Suite", "2", "principal"),
                MembreParcours("troisieme", "Fin", "3", "principal"),
            ),
        )
        parcours = {"cycle": cycle}
        par_slug = {uchronie.slug_editorial: uchronie for uchronie in (premier, deuxieme, troisieme)}

        self.assertTrue(est_prochaine_premisse_de_cycle(premier, parcours, par_slug))
        self.assertFalse(est_prochaine_premisse_de_cycle(deuxieme, parcours, par_slug))
        self.assertFalse(est_prochaine_premisse_de_cycle(troisieme, parcours, par_slug))

        premier.scenarios.append(ScenarioDeveloppe("Scénario", "# Premier"))

        self.assertFalse(est_prochaine_premisse_de_cycle(premier, parcours, par_slug))
        self.assertTrue(est_prochaine_premisse_de_cycle(deuxieme, parcours, par_slug))
        self.assertFalse(est_prochaine_premisse_de_cycle(troisieme, parcours, par_slug))

    def test_le_tirage_ne_propose_qu_un_jalon_par_cycle(self) -> None:
        premier = uchronie_de_test(slug_editorial="premier")
        deuxieme = uchronie_de_test(slug_editorial="deuxieme")
        autonome = uchronie_de_test(slug_editorial="autonome")
        cycle = Parcours(
            "cycle",
            "cycle",
            "Cycle",
            "Question ?",
            Path("."),
            membres=(
                MembreParcours("premier", "Départ", "1", "principal"),
                MembreParcours("deuxieme", "Suite", "2", "principal"),
            ),
        )

        with (
            patch("uchronies.developper.charge_parcours", return_value={"cycle": cycle}),
            patch("uchronies.developper.charge_uchronies", return_value=[premier, deuxieme, autonome]),
        ):
            self.assertEqual(premisses_eligibles(Path("corpus")), [premier, autonome])
            self.assertEqual(
                premisses_eligibles(Path("corpus"), respecte_parcours=False), [premier, deuxieme, autonome]
            )

            premier.scenarios.append(ScenarioDeveloppe("Scénario", "# Premier"))

            self.assertEqual(premisses_eligibles(Path("corpus")), [deuxieme, autonome])

    def test_un_episode_partage_respecte_les_deux_cycles_sans_double_tirage(self) -> None:
        commun = uchronie_de_test(slug_editorial="commun")
        avant = uchronie_de_test(slug_editorial="avant")
        suite_a = uchronie_de_test(slug_editorial="suite-a")
        suite_b = uchronie_de_test(slug_editorial="suite-b")
        parcours = {
            "cycle-a": Parcours(
                "cycle-a",
                "cycle",
                "Cycle A",
                "Question ?",
                Path("."),
                membres=(
                    MembreParcours("commun", "Prologue partagé", "0", "principal"),
                    MembreParcours("suite-a", "Première suite", "1", "principal"),
                ),
            ),
            "cycle-b": Parcours(
                "cycle-b",
                "cycle",
                "Cycle B",
                "Question ?",
                Path("."),
                membres=(
                    MembreParcours("avant", "Un autre départ", "0", "principal"),
                    MembreParcours("commun", "Épisode partagé", "1", "principal"),
                    MembreParcours("suite-b", "Seconde suite", "2", "principal"),
                ),
            ),
        }

        with (
            patch("uchronies.developper.charge_parcours", return_value=parcours),
            patch("uchronies.developper.charge_uchronies", return_value=[commun, avant, suite_a, suite_b]),
        ):
            self.assertEqual(premisses_eligibles(Path("corpus")), [avant])

            avant.scenarios.append(ScenarioDeveloppe("Scénario", "# Avant"))

            self.assertEqual(premisses_eligibles(Path("corpus")), [commun])

            commun.scenarios.append(ScenarioDeveloppe("Scénario", "# Commun"))

            self.assertEqual(premisses_eligibles(Path("corpus")), [suite_a, suite_b])

    def test_un_spin_off_est_debloque_par_son_episode_parent(self) -> None:
        principal = uchronie_de_test(slug_editorial="principal")
        spin_off = uchronie_de_test(slug_editorial="spin-off")
        cycle = Parcours(
            "cycle",
            "cycle",
            "Cycle",
            "Question ?",
            Path("."),
            membres=(
                MembreParcours("principal", "Départ", "1", "principal"),
                MembreParcours("spin-off", "Une autre focale", "1.1", "spin_off", "principal"),
            ),
        )
        par_slug = {item.slug_editorial: item for item in (principal, spin_off)}

        self.assertFalse(est_prochaine_premisse_de_cycle(spin_off, {"cycle": cycle}, par_slug))

        principal.scenarios.append(ScenarioDeveloppe("Scénario", "# Principal"))

        self.assertTrue(est_prochaine_premisse_de_cycle(spin_off, {"cycle": cycle}, par_slug))

    def test_un_ciblage_explicite_peut_choisir_un_jalon_ulterieur(self) -> None:
        jalon_ulterieur = uchronie_de_test(slug_editorial="jalon-ulterieur")

        with patch("uchronies.developper.premisses_eligibles", return_value=[jalon_ulterieur]) as appel:
            choisie = choisit_premisse(Path("corpus"), "jalon-ulterieur")

        self.assertIs(choisie, jalon_ulterieur)
        appel.assert_called_once_with(Path("corpus"), respecte_parcours=False)

    def test_un_motif_non_declare_ne_fait_pas_echouer_le_tirage(self) -> None:
        """Le vocabulaire est validé par le vérificateur : le tirage ne doit pas planter."""
        self.assertTrue(est_premisse_a_developper(uchronie_de_test(motifs=["inconnu"])))

    def test_le_corpus_du_depot_propose_des_premisses(self) -> None:
        choisie = choisit_premisse(RACINE_DEPOT / "scenarios_par_classe", None)

        self.assertEqual(choisie.statut, "a_developper")
        self.assertFalse(choisie.developpe)

    def test_une_premisse_introuvable_est_signalee(self) -> None:
        with self.assertRaises(ErreurAutomatisation):
            choisit_premisse(RACINE_DEPOT / "scenarios_par_classe", "numéro-inexistant")


class TestNomDeBranche(unittest.TestCase):
    def test_le_slug_editorial_est_ramene_aux_caracteres_permis(self) -> None:
        uchronie = uchronie_de_test(slug_editorial="XVI-615-Été à Saint-Étienne_!")

        self.assertEqual(nom_branche(uchronie), "codex/developpe-615-xvi-615-t-saint-tienne")

    def test_un_slug_tres_long_reste_un_nom_de_branche_valide(self) -> None:
        uchronie = uchronie_de_test(slug_editorial="a" * 200)
        branche = nom_branche(uchronie)

        self.assertLessEqual(len(branche), 120)
        self.assertFalse(branche.endswith(("-", ".")))


class TestLigneDeCommandeDeLAgent(unittest.TestCase):
    def test_codex_recoit_un_bac_a_sable_ouvert_en_ecriture(self) -> None:
        """Sans `--sandbox workspace-write`, Codex ne peut pas écrire `scenario.md`."""
        arguments = arguments_agent("/usr/bin/codex", Path("/depot"), None, "workspace-write", "consigne")

        self.assertEqual(arguments[:2], ["/usr/bin/codex", "exec"])
        self.assertEqual(arguments[arguments.index("--sandbox") + 1], "workspace-write")
        self.assertEqual(arguments[arguments.index("--cd") + 1], "/depot")
        self.assertEqual(arguments[-1], "consigne")
        self.assertNotIn("--model", arguments)

    def test_aucune_approbation_n_est_demandee_a_codex(self) -> None:
        """Sous cron, une requête d'outil en attente d'un avis ne finit jamais."""
        arguments = arguments_agent("codex", Path("/depot"), None, "workspace-write", "consigne")

        self.assertEqual(arguments[arguments.index("-c") + 1], 'approval_policy="never"')
        self.assertNotIn("--approve-for-me", arguments)

    def test_le_bac_a_sable_en_acces_complet_reste_explicite(self) -> None:
        """Un autre mode conserve son option, et toujours aucune approbation."""
        arguments = arguments_agent("codex", Path("/depot"), None, "danger-full-access", "consigne")

        self.assertEqual(arguments[arguments.index("--sandbox") + 1], "danger-full-access")
        self.assertEqual(arguments[arguments.index("-c") + 1], 'approval_policy="never"')
        self.assertNotIn("--approve-for-me", arguments)

    def test_le_mode_lecture_seule_recoit_aussi_son_bac_a_sable(self) -> None:
        """Le mode lecture seule passe par la même ligne de commande."""
        arguments = arguments_agent("codex", Path("/depot"), None, "read-only", "consigne")

        self.assertEqual(arguments[arguments.index("--sandbox") + 1], "read-only")
        self.assertNotIn("--approve-for-me", arguments)

    def test_le_modele_est_transmis_quand_il_est_demande(self) -> None:
        arguments = arguments_agent("codex.cmd", Path("/depot"), "gpt-5", "workspace-write", "consigne")

        self.assertEqual(arguments[arguments.index("--model") + 1], "gpt-5")

    def test_un_autre_agent_reconnu_recoit_sa_propre_syntaxe(self) -> None:
        arguments = arguments_agent("claude", Path("/depot"), None, "workspace-write", "consigne")

        self.assertEqual(arguments[0], "claude")
        self.assertIn("--print", arguments)
        self.assertNotIn("exec", arguments)


class TestOuvertureDeLaMergeRequest(unittest.TestCase):
    def test_la_merge_request_est_demandee_au_serveur_pendant_la_poussee(self) -> None:
        options = options_merge_request(uchronie_de_test(), "master", brouillon=False)

        self.assertEqual(options[::2], ["--push-option"] * 4)
        valeurs = options[1::2]
        self.assertIn("merge_request.create", valeurs)
        self.assertIn("merge_request.target=master", valeurs)
        self.assertIn("merge_request.title=Développe le scénario Une divergence plausible", valeurs)

    def test_le_brouillon_porte_le_prefixe_reconnu_par_gitlab(self) -> None:
        """L'étape 1 ouvre la MR sans prétendre que l'habillage existe."""
        options = options_merge_request(uchronie_de_test(), "master", brouillon=True)
        valeurs = options[1::2]
        description = next(valeur for valeur in valeurs if valeur.startswith("merge_request.description="))

        self.assertIn("merge_request.create", valeurs)
        self.assertIn("merge_request.title=Draft: Développe le scénario Une divergence plausible", valeurs)
        self.assertIn("Étape 1 sur 2", description)

    def test_aucune_valeur_ne_contient_de_saut_de_ligne_litteral(self) -> None:
        """Git refuse les sauts de ligne dans une push option ; GitLab relit `\\n`."""
        options = options_merge_request(uchronie_de_test(), "master", brouillon=False)
        description = next(valeur for valeur in options[1::2] if valeur.startswith("merge_request.description="))

        self.assertNotIn("\n", "".join(options))
        self.assertIn("\\n", description)
        self.assertIn("615", description)


class TestDelaiDeLAgent(unittest.TestCase):
    def test_une_commande_qui_n_avance_plus_est_interrompue(self) -> None:
        """Sans borne, une tâche cron attendrait indéfiniment sans rien signaler."""
        with self.assertRaises(ErreurAutomatisation) as capture:
            commande(RACINE_DEPOT, [sys.executable, "-c", "import time; time.sleep(30)"], delai=0.5)

        self.assertIn("interrompue", str(capture.exception))

    def test_le_delai_demande_accompagne_l_agent(self) -> None:
        with patch("uchronies.developper.commande") as appel:
            lance_agent(RACINE_DEPOT, "codex", "prompt", None, "workspace-write", 1800.0)

        self.assertEqual(appel.call_args.kwargs["delai"], 1800.0)

    def test_l_agent_ne_lit_pas_l_entree_standard_heritee(self) -> None:
        """`codex exec` attendrait une entrée qui ne se ferme pas forcément."""
        with patch("uchronies.developper.commande") as appel:
            lance_agent(RACINE_DEPOT, "codex", "prompt", None, "workspace-write", 1800.0)

        self.assertTrue(appel.call_args.kwargs["sans_entree"])

    def test_une_interruption_clavier_tue_aussi_l_agent(self) -> None:
        """L'agent a sa propre session : le SIGINT du terminal ne l'atteint plus.

        `os.name` est fixé, l'isolement n'étant accordé que sous POSIX : sans
        cela le test vérifierait l'inverse de son intention sous Windows.
        """
        processus = MagicMock()
        processus.communicate.side_effect = [KeyboardInterrupt, ("", "")]
        with (
            patch("uchronies.developper.os.name", "posix"),
            patch("uchronies.developper.subprocess.Popen", return_value=processus),
            patch("uchronies.developper.termine_descendance") as mise_a_mort,
            self.assertRaises(KeyboardInterrupt),
        ):
            commande(RACINE_DEPOT, ["agent"], delai=60.0)

        mise_a_mort.assert_called_once_with(processus, session_propre=True)

    def test_une_interruption_sans_delai_ne_vise_pas_le_groupe_du_script(self) -> None:
        """`git push`, `ruff` et `pytest` partagent le groupe de processus du script."""
        processus = MagicMock()
        processus.communicate.side_effect = [KeyboardInterrupt, ("", "")]
        with (
            patch("uchronies.developper.os.name", "posix"),
            patch("uchronies.developper.subprocess.Popen", return_value=processus),
            patch("uchronies.developper.os.killpg", create=True) as signal_groupe,
            self.assertRaises(KeyboardInterrupt),
        ):
            commande(RACINE_DEPOT, ["git", "push"])

        signal_groupe.assert_not_called()
        processus.kill.assert_called_once()

    def test_l_attente_de_la_mise_a_mort_est_bornee(self) -> None:
        """Un survivant qui garde les tubes ouverts ne doit pas retenir l'échec."""
        processus = MagicMock()
        processus.communicate.side_effect = [
            subprocess.TimeoutExpired(["agent"], 60.0),
            subprocess.TimeoutExpired(["agent"], 10.0),
        ]
        with (
            patch("uchronies.developper.subprocess.Popen", return_value=processus),
            patch("uchronies.developper.termine_descendance"),
            self.assertRaises(ErreurAutomatisation),
        ):
            commande(RACINE_DEPOT, ["agent"], delai=60.0)

        self.assertEqual(processus.communicate.call_count, 2)

    def test_l_entree_fermee_est_vide_pour_la_commande(self) -> None:
        resultat = commande(
            RACINE_DEPOT,
            [sys.executable, "-c", "import sys; print(len(sys.stdin.read()))"],
            capture_sortie=True,
            sans_entree=True,
        )

        self.assertEqual(resultat.stdout.strip(), "0")

    def test_un_delai_nul_leve_la_limite(self) -> None:
        """Le réglage reste disponible pour une exécution surveillée."""
        with patch("uchronies.developper.commande") as appel:
            lance_agent(RACINE_DEPOT, "codex", "prompt", None, "workspace-write", 0.0)

        self.assertIsNone(appel.call_args.kwargs["delai"])


class TestMiseAMortDeLAgent(unittest.TestCase):
    """`os.killpg` et `os.getpgid` sont absents sous Windows, d'où `create=True`."""

    def test_le_signal_vise_tout_le_groupe_de_processus(self) -> None:
        processus = MagicMock(pid=4242)
        with (
            patch("uchronies.developper.os.getpgid", create=True, return_value=4242) as groupe,
            patch("uchronies.developper.os.killpg", create=True) as signal_groupe,
        ):
            termine_descendance(processus, session_propre=True)

        groupe.assert_called_once_with(4242)
        signal_groupe.assert_called_once()
        processus.kill.assert_not_called()

    def test_sans_session_propre_le_groupe_n_est_jamais_vise(self) -> None:
        """Ce groupe est celui du script : le viser tuerait l'appelant lui-même."""
        processus = MagicMock(pid=4242)
        with patch("uchronies.developper.os.killpg", create=True) as signal_groupe:
            termine_descendance(processus, session_propre=False)

        signal_groupe.assert_not_called()
        processus.kill.assert_called_once()

    def test_un_groupe_introuvable_retombe_sur_le_seul_processus(self) -> None:
        """Le processus a pu mourir entre l'expiration et sa mise à mort."""
        processus = MagicMock(pid=4242)
        with (
            patch("uchronies.developper.os.getpgid", create=True, side_effect=ProcessLookupError),
            patch("uchronies.developper.os.killpg", create=True),
        ):
            termine_descendance(processus, session_propre=True)

        processus.kill.assert_called_once()

    def test_sous_windows_l_arborescence_passe_par_taskkill(self) -> None:
        processus = MagicMock(pid=4242)
        with (
            patch("uchronies.developper.os.name", "nt"),
            patch("uchronies.developper.shutil.which", return_value="taskkill.exe"),
            patch(
                "uchronies.developper.subprocess.run",
                return_value=subprocess.CompletedProcess(["taskkill"], 0, "", ""),
            ) as appel,
        ):
            termine_descendance(processus, session_propre=False)

        self.assertEqual(appel.call_args.args[0], ["taskkill", "/T", "/F", "/PID", "4242"])
        processus.kill.assert_not_called()

    def test_un_taskkill_en_echec_retombe_sur_le_seul_processus(self) -> None:
        processus = MagicMock(pid=4242)
        with (
            patch("uchronies.developper.os.name", "nt"),
            patch("uchronies.developper.shutil.which", return_value="taskkill.exe"),
            patch(
                "uchronies.developper.subprocess.run",
                return_value=subprocess.CompletedProcess(["taskkill"], 1, "", "introuvable"),
            ),
        ):
            termine_descendance(processus, session_propre=False)

        processus.kill.assert_called_once()


class TestPublicationDesEtapes(unittest.TestCase):
    def arguments(self, **remplacements: object) -> argparse.Namespace:
        """Compose les arguments que `execute` aurait préparés avant les étapes."""
        champs: dict[str, object] = {
            "modele": None,
            "sandbox": "workspace-write",
            "delai_agent": DELAI_AGENT_DEFAUT,
            "branche": "codex/developpe-615-une-divergence-plausible",
            "branche_cible": "master",
            "sans_publication": False,
            "poussee": False,
        }
        champs.update(remplacements)
        return argparse.Namespace(**champs)

    def deroule(self, args: argparse.Namespace) -> list[str]:
        """Rejoue les deux étapes en consignant les seules opérations Git."""
        journal: list[str] = []
        uchronie = uchronie_de_test()
        with (
            patch("uchronies.developper.prompt_scenario", return_value="prompt"),
            patch("uchronies.developper.prompt_fiche", return_value="prompt"),
            patch("uchronies.developper.lance_agent"),
            patch("uchronies.developper.charge_uchronie", return_value=uchronie),
            patch("uchronies.developper.scenario_redige", return_value=Path("scenario.md")),
            patch("uchronies.developper.verifie_fiches"),
            patch("uchronies.developper.verifie_qualite"),
            patch(
                "uchronies.developper.commet_etape",
                side_effect=lambda racine, message: bool(journal.append(f"commit : {message}")) or True,
            ),
            patch(
                "uchronies.developper.pousse_branche",
                side_effect=lambda racine, branche, options=None: journal.append(
                    f"poussée : {titre_pousse(options)}" if options else "poussée sans merge request"
                ),
            ),
        ):
            developpe(uchronie, RACINE_DEPOT, "codex", args)
        return journal

    def test_la_poussee_de_l_etape_1_est_consignee_pour_le_message_d_echec(self) -> None:
        args = self.arguments()
        self.deroule(args)

        self.assertTrue(args.poussee)

    def test_la_merge_request_est_ouverte_en_brouillon_des_la_premiere_etape(self) -> None:
        """Un quota épuisé pendant l'habillage doit laisser la MR du scénario ouverte."""
        self.assertEqual(
            self.deroule(self.arguments()),
            [
                "commit : Rédige le scénario Une divergence plausible",
                "poussée : Draft: Développe le scénario Une divergence plausible",
                "commit : Habille le scénario Une divergence plausible",
                "poussée : Développe le scénario Une divergence plausible",
            ],
        )

    def test_sans_publication_ne_pousse_aucune_des_deux_etapes(self) -> None:
        journal = self.deroule(self.arguments(sans_publication=True))

        self.assertEqual([ligne for ligne in journal if ligne.startswith("poussée")], [])
        self.assertEqual(len([ligne for ligne in journal if ligne.startswith("commit")]), 2)

    def test_un_depot_propre_ne_produit_aucun_commit(self) -> None:
        with patch("uchronies.developper.sortie", return_value=""), patch("uchronies.developper.commande") as appel:
            self.assertFalse(commet_etape(RACINE_DEPOT, "Rédige le scénario"))

        appel.assert_not_called()

    def test_la_poussee_finale_leve_exactement_le_prefixe_du_brouillon(self) -> None:
        """La MR de l'étape 1 et celle de l'étape 2 ne diffèrent que par `Draft:`."""
        uchronie = uchronie_de_test()
        brouillon = options_merge_request(uchronie, "master", brouillon=True)
        finale = options_merge_request(uchronie, "master", brouillon=False)

        self.assertEqual(titre_pousse(brouillon), f"Draft: {titre_pousse(finale)}")
        self.assertNotIn("Draft:", titre_pousse(finale))
        # La seconde poussée repasse `merge_request.create` : GitLab ne duplique
        # pas la MR ouverte à l'étape 1 et lui applique le nouveau titre.
        self.assertIn("merge_request.create", finale[1::2])

    def test_la_poussee_porte_ses_push_options(self) -> None:
        with patch("uchronies.developper.commande") as appel:
            pousse_branche(RACINE_DEPOT, "codex/x", ["--push-option", "merge_request.create"])

        self.assertEqual(
            appel.call_args.args[1],
            ["git", "push", "--set-upstream", "origin", "codex/x", "--push-option", "merge_request.create"],
        )


class TestAbandonDeLaBranche(unittest.TestCase):
    def abandonne(self, *, produit: bool, poussee: bool) -> tuple[str, list[list[str]]]:
        """Rejoue l'abandon et retourne le message d'échec et les commandes Git lancées."""
        journal: list[list[str]] = []
        message = io.StringIO()
        with (
            patch("uchronies.developper.travail_produit", return_value=produit),
            patch(
                "uchronies.developper.commande",
                side_effect=lambda racine, arguments, **options: journal.append(arguments),
            ),
            contextlib.redirect_stderr(message),
        ):
            abandonne_branche(RACINE_DEPOT, "codex/x", "master", "master", poussee=poussee)
        return message.getvalue(), journal

    def test_une_branche_poussee_est_annoncee_comme_telle(self) -> None:
        message, journal = self.abandonne(produit=True, poussee=True)

        self.assertIn("origin", message)
        self.assertIn("brouillon", message)
        self.assertEqual(journal, [])

    def test_une_branche_restee_locale_ne_promet_aucune_merge_request(self) -> None:
        """Une référence de suivi ancienne ne doit plus faire croire à une poussée."""
        message, journal = self.abandonne(produit=True, poussee=False)

        self.assertIn("codex/x", message)
        self.assertNotIn("origin", message)
        self.assertEqual(journal, [])

    def test_une_branche_sans_travail_est_supprimee(self) -> None:
        message, journal = self.abandonne(produit=False, poussee=False)

        self.assertIn("supprimée", message)
        self.assertEqual(journal, [["git", "switch", "master"], ["git", "branch", "--delete", "--force", "codex/x"]])


class TestExecutionDesCommandes(unittest.TestCase):
    def test_un_echec_conserve_la_sortie_de_la_commande(self) -> None:
        arguments = [sys.executable, "-c", "import sys; sys.stderr.write('détail utile'); sys.exit(3)"]

        with self.assertRaises(ErreurAutomatisation) as capture:
            commande(RACINE_DEPOT, arguments, capture_sortie=True)

        message = str(capture.exception)
        self.assertIn("code 3", message)
        self.assertIn("détail utile", message)

    def test_un_executable_absent_ne_remonte_pas_en_traceback(self) -> None:
        """Un runner sans `git` doit obtenir un message, pas un `FileNotFoundError`."""
        with self.assertRaises(ErreurAutomatisation):
            commande(RACINE_DEPOT, ["outil-qui-nexiste-pas"], capture_sortie=True)

    def test_un_outil_absent_est_signale_par_son_nom(self) -> None:
        with self.assertRaises(ErreurAutomatisation) as capture:
            resout_outil("outil-qui-nexiste-pas")

        self.assertIn("outil-qui-nexiste-pas", str(capture.exception))

    def test_une_identite_git_incomplete_est_signalee(self) -> None:
        for variable_manquante in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
            with self.subTest(variable=variable_manquante):

                def identite(
                    _racine: Path, arguments: list[str], **_options: object
                ) -> subprocess.CompletedProcess[str]:
                    if arguments[-1] == variable_manquante:
                        return subprocess.CompletedProcess(
                            arguments, 128, "", "fatal: unable to auto-detect email address\n"
                        )
                    return subprocess.CompletedProcess(arguments, 0, "Ada <ada@example.net> 0 +0000\n", "")

                with patch("uchronies.developper.commande", side_effect=identite):
                    with self.assertRaises(ErreurAutomatisation) as capture:
                        exige_identite_git(RACINE_DEPOT)

                message = str(capture.exception)
                self.assertIn(variable_manquante, message)
                self.assertIn("git config --global user.email", message)
                self.assertIn("GIT_AUTHOR_EMAIL", message)
                self.assertIn("unable to auto-detect email address", message)

    def test_une_identite_git_complete_est_acceptee(self) -> None:
        reponses = [
            subprocess.CompletedProcess([], 0, "Ada Lovelace <ada@example.net> 0 +0000\n", ""),
            subprocess.CompletedProcess([], 0, "Ada Lovelace <ada@example.net> 0 +0000\n", ""),
        ]
        with patch("uchronies.developper.commande", side_effect=reponses) as appel:
            exige_identite_git(RACINE_DEPOT)

        self.assertEqual(
            [invocation.args[1] for invocation in appel.call_args_list],
            [["git", "var", "GIT_AUTHOR_IDENT"], ["git", "var", "GIT_COMMITTER_IDENT"]],
        )

    @unittest.skipUnless(shutil.which("git"), "Git n'est pas installé sur cette machine.")
    def test_une_identite_fournie_par_l_environnement_est_acceptee(self) -> None:
        # Sans aucun fichier de configuration, une tâche cron ou un job de CI
        # peut donner l'identité par l'environnement : Git commit, le contrôle aussi.
        with tempfile.TemporaryDirectory() as dossier:
            environnement = {
                "HOME": dossier,
                "XDG_CONFIG_HOME": dossier,
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_AUTHOR_NAME": "Ada Lovelace",
                "GIT_AUTHOR_EMAIL": "ada@example.net",
                "GIT_COMMITTER_NAME": "Ada Lovelace",
                "GIT_COMMITTER_EMAIL": "ada@example.net",
            }
            with patch.dict(os.environ, environnement):
                subprocess.run(["git", "init", "-q", dossier], check=True)
                exige_identite_git(Path(dossier))

    def test_l_identite_git_est_controlee_avant_de_resoudre_l_agent(self) -> None:
        args = argparse.Namespace(depot=None, numero=None, dry_run=False, agent="codex")
        uchronie = uchronie_de_test(dossier=RACINE_DEPOT / "scenarios_par_classe" / "scenario-de-test")
        with (
            patch("uchronies.developper.racine_depot", return_value=RACINE_DEPOT),
            patch("uchronies.developper.choisit_premisse", return_value=uchronie),
            patch("uchronies.developper.exige_modules_qualite"),
            patch("uchronies.developper.exige_depot_propre"),
            patch(
                "uchronies.developper.exige_identite_git",
                side_effect=ErreurAutomatisation("Identité Git incomplète"),
            ),
            patch("uchronies.developper.resout_outil", return_value="outil") as resolution,
        ):
            with self.assertRaises(ErreurAutomatisation):
                execute(args)

        resolution.assert_called_once_with("git")

    @unittest.skipUnless(shutil.which("git"), "Git n'est pas installé sur cette machine.")
    def test_la_racine_se_deduit_de_git_et_non_du_fichier_installe(self) -> None:
        self.assertEqual(racine_depot(RACINE_DEPOT / "src"), RACINE_DEPOT)

    def test_un_dossier_hors_depot_est_signale(self) -> None:
        with self.assertRaises(ErreurAutomatisation):
            racine_depot(Path(RACINE_DEPOT.anchor))


class TestBrancheDistanteParDefaut(unittest.TestCase):
    def test_origin_head_absent_est_recalcule(self) -> None:
        """Un clone sans origin/HEAD ne doit pas faire échouer l'automatisation."""
        reponses = [
            subprocess.CompletedProcess([], 1, "", "fatal"),
            subprocess.CompletedProcess([], 0, "", ""),
            subprocess.CompletedProcess([], 0, "refs/remotes/origin/master\n", ""),
        ]
        with patch("uchronies.developper.commande", side_effect=reponses) as appel:
            self.assertEqual(branche_distante_par_defaut(RACINE_DEPOT), "master")

        self.assertIn("set-head", " ".join(appel.call_args_list[1].args[1]))

    def test_une_reference_definitivement_absente_est_signalee(self) -> None:
        reponses = [subprocess.CompletedProcess([], 1, "", "") for _ in range(3)]
        with patch("uchronies.developper.commande", side_effect=reponses):
            with self.assertRaises(ErreurAutomatisation):
                branche_distante_par_defaut(RACINE_DEPOT)


class TestDetectionDuScenario(unittest.TestCase):
    def test_les_noms_historiques_sont_acceptes(self) -> None:
        dossier = RACINE_DEPOT / "scenarios_par_classe"

        self.assertIsNone(scenario_redige(dossier))


if __name__ == "__main__":
    unittest.main()
