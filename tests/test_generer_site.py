"""Tests de régression du générateur de site."""

from __future__ import annotations

import json
import re
import shutil
import tempfile
import unittest
from importlib import resources
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

import yaml
from PIL import Image

from uchronies.renumerer import cle_numero, renomme_classe
from uchronies.site import (
    EMPREINTES_LEAFLET,
    VERSION_LEAFLET,
    charge_entites,
    charge_personnages,
    charge_schema,
    charge_uchronies,
    charge_vignettes,
    dates_ajout_git,
    dates_publication_git,
    ecrit_fiche,
    genere,
    libelle_date_divergence,
    lit_fiche,
    optimise_image_webp,
    parametres_echelle_frise,
    periode_filtre,
    position_logarithmique_frise,
    rend_markdown,
    trouve_dossiers_sans_fiche,
    url_site,
    verifie_entites,
    verifie_fiche,
    verifie_personnages,
)
from uchronies.verifier import (
    fiches_sans_lieux,
    verifie_classement_dossiers,
    verifie_numeros_uniques,
    verifie_relations,
    verifie_style_fiche,
)
from uchronies.verifier import main as verifie_corpus

RACINE_DEPOT = Path(__file__).resolve().parents[1]


class TestRenduMarkdown(unittest.TestCase):
    def test_les_retours_simples_restent_dans_le_meme_paragraphe(self) -> None:
        """Les fichiers peuvent être enveloppés sans fragmenter le rendu en ligne."""
        html, _ = rend_markdown(
            "Dans cette branche,\nNostradame ne connaît pas le\nfutur : il reçoit des scènes possibles.\n\n"
            "Le paragraphe suivant reste distinct."
        )

        self.assertIn(
            "<p>Dans cette branche, Nostradame ne connaît pas le futur : il reçoit des scènes possibles.</p>",
            html,
        )
        self.assertIn("<p>Le paragraphe suivant reste distinct.</p>", html)
        self.assertNotIn("<p>Nostradame ne connaît pas le</p>", html)


class TestVignettes(unittest.TestCase):
    def setUp(self) -> None:
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.racine = Path(temporaire.name)
        self.source = self.racine / "scenarios_par_classe"
        self.dossier = self.source / "01 - Antiquité" / "1-0 - Récit de test"
        for numero, titre, format_editorial in (("1-0", "Récit de test", "scenario"), ("1-1", "Prémisse", "premisse")):
            dossier = self.source / "01 - Antiquité" / f"{numero} - {titre}"
            dossier.mkdir(parents=True)
            metadata = {
                "schema_version": 2,
                "numero": numero,
                "slug": f"recit-{numero}",
                "titre": titre,
                "resume": "Un chantier transforme la ville.",
                "date_divergence": "1789",
                "precision_date": "annee",
                "source_idee": {"type": "originale", "auteur": "moi"},
                "publication": {"format": format_editorial, "statut": "publie", "niveau_editorial": "atelier"},
                "classement": {"classe": "I"},
                "relations": {"variantes": [], "scenarios_apparentes": []},
            }
            (dossier / "fiche.yaml").write_text(
                yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False), encoding="utf-8"
            )
        self.recit = self.dossier / "scenario.md"
        self.recit.write_text(
            "# Récit de test\n\n## Prologue\n\nUne ville.\n\n# I. Le chantier\n\nLes plans.\n\n"
            "## Les ouvriers\n\nLe chantier avance.\n\n# II. La mise en service\n\nLe train circule.\n",
            encoding="utf-8",
        )
        self.images = self.dossier / "vignettes"
        self.images.mkdir()
        Image.new("RGB", (1600, 900), "navy").save(self.images / "Chantier illustré.png")
        self.manifeste = self.images / "vignettes.yaml"
        self.entree = {
            "nom": "Chantier illustré.png",
            "legende": 'Les plans <secrets> & le "chantier".',
            "position": "I. Le chantier",
        }
        self.ecrit_manifeste([self.entree])
        shutil.copytree(RACINE_DEPOT / "assets" / "site", self.racine / "assets" / "site")
        self.sortie = self.racine / "site"

    def ecrit_manifeste(self, entrees: list[dict[str, str]]) -> None:
        self.manifeste.write_text(
            yaml.safe_dump({"schema_version": 1, "vignettes": entrees}, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )

    def test_les_images_sont_placees_apres_le_chapitre_et_ses_sous_parties(self) -> None:
        genere(self.sortie, self.source)
        fiche = (self.sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")
        figure = fiche.index('<figure class="vignette-scenario">')
        self.assertLess(fiche.index("Le chantier avance."), figure)
        self.assertLess(figure, fiche.index('<h2 id="section-ii-la-mise-en-service">'))
        self.assertEqual(fiche.count('class="vignette-scenario"'), 1)
        self.assertIn("<figcaption>Les plans &lt;secrets&gt; &amp; le &quot;chantier&quot;.</figcaption>", fiche)
        self.assertRegex(fiche, r'<figure class="vignette-scenario"><img [^>]+ alt="" ')
        self.assertEqual(fiche.count("Les plans &lt;secrets&gt; &amp; le &quot;chantier&quot;."), 1)
        self.assertRegex(fiche, r"\.\./assets/vignettes/1-0-1\.webp\?v=[0-9a-f]{12}")
        self.assertIn('width="1200" height="675" loading="lazy"', fiche)
        with Image.open(self.sortie / "assets" / "vignettes" / "1-0-1.webp") as image:
            self.assertEqual((image.format, image.size), ("WEBP", (1200, 675)))
        premisse = (self.sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")
        self.assertNotIn('class="vignette-scenario"', premisse)

    def test_le_dernier_chapitre_et_les_anciens_chapitres_en_niveau_deux_sont_illustres(self) -> None:
        self.recit.write_text(
            "# Récit de test\n\n## I. Le chantier\n\nLes plans.\n\n"
            "### Les ouvriers\n\nLe chantier avance.\n\n## II. La mise en service\n\nLe train circule.\n",
            encoding="utf-8",
        )
        self.ecrit_manifeste([self.entree | {"position": "II. La mise en service"}])
        genere(self.sortie, self.source)
        fiche = (self.sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")
        self.assertEqual(fiche.count('class="vignette-scenario"'), 1)
        self.assertLess(fiche.index("Le train circule."), fiche.index('<figure class="vignette-scenario">'))

    def test_les_variantes_et_les_noms_historiques_gardent_leurs_propres_images(self) -> None:
        self.recit.rename(self.dossier / "developpement.md")
        (self.dossier / "scenario-2.md").write_text(
            self.recit.with_name("developpement.md").read_text(), encoding="utf-8"
        )
        self.ecrit_manifeste(
            [
                self.entree | {"legende": "Récit principal."},
                self.entree | {"legende": "Autre branche.", "scenario": "scenario-2.md"},
            ]
        )
        genere(self.sortie, self.source)
        fiche = (self.sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")
        principal, variante = fiche.split('id="contenu-1-0-2"', 1)
        self.assertIn("<figcaption>Récit principal.</figcaption>", principal)
        self.assertNotIn("<figcaption>Autre branche.</figcaption>", principal)
        self.assertIn("<figcaption>Autre branche.</figcaption>", variante)
        self.assertNotIn("<figcaption>Récit principal.</figcaption>", variante)

    def test_le_cache_est_reutilise_et_les_derives_disparus_sont_nettoyes(self) -> None:
        genere(self.sortie, self.source)
        with patch("uchronies.site.optimise_image_webp", wraps=optimise_image_webp) as optimisation:
            genere(self.sortie, self.source)
            optimisation.assert_not_called()
        self.manifeste.unlink()
        genere(self.sortie, self.source)
        self.assertEqual(list((self.sortie / "assets" / "vignettes").iterdir()), [])
        self.assertTrue((self.images / "Chantier illustré.png").is_file())
        fiche = (self.sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")
        self.assertNotIn('class="vignette-scenario"', fiche)

    def test_le_schema_refuse_les_champs_inconnus_et_les_chemins_non_locaux(self) -> None:
        for modification in (
            {"nom": "../image.png"},
            {"nom": "sous-dossier\\image.png"},
            {"nom": "image.svg"},
            {"legende": "   "},
            {"position": 3},
            {"scenario": "sources.md"},
            {"champ_inconnu": "texte"},
        ):
            with self.subTest(modification=modification):
                self.ecrit_manifeste([self.entree | modification])
                with self.assertRaisesRegex(ValueError, "vignettes.yaml"):
                    charge_vignettes(self.dossier)
        self.manifeste.write_text("schema_version: 1\nvignettes: []\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "vignettes.yaml"):
            charge_vignettes(self.dossier)

    def test_les_references_absentes_ou_ambigues_sont_refusees(self) -> None:
        for modification, message in (
            ({"nom": "absente.png"}, "image introuvable"),
            ({"position": "III. Absent"}, "chapitre introuvable"),
            ({"position": "Les ouvriers"}, "chapitre introuvable"),
            ({"scenario": "scenario-9.md"}, "récit introuvable"),
        ):
            with self.subTest(modification=modification):
                self.ecrit_manifeste([self.entree | modification])
                with self.assertRaisesRegex(ValueError, message):
                    charge_vignettes(self.dossier)
        self.ecrit_manifeste([self.entree])
        self.recit.write_text(self.recit.read_text() + "\n# I. Le chantier\n\nUn autre chantier.\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "chapitre ambigu"):
            charge_vignettes(self.dossier)

    def test_le_yaml_invalide_et_les_declarations_en_double_sont_refuses(self) -> None:
        self.manifeste.write_text("schema_version: 1\nvignettes: [\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "YAML invalide"):
            charge_vignettes(self.dossier)
        self.manifeste.write_text("schema_version: 1\nschema_version: 1\nvignettes: []\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "clé dupliquée"):
            charge_vignettes(self.dossier)
        self.ecrit_manifeste([self.entree, self.entree | {"scenario": "scenario.md"}])
        with self.assertRaisesRegex(ValueError, "vignette dupliquée"):
            charge_vignettes(self.dossier)

    def test_une_premisse_ne_peut_pas_declarer_de_vignettes(self) -> None:
        self.recit.unlink()
        with self.assertRaisesRegex(ValueError, "scénario développé"):
            charge_vignettes(self.dossier)

    def test_le_verificateur_et_la_generation_refusent_le_manifeste_invalide(self) -> None:
        self.ecrit_manifeste([self.entree | {"position": "Chapitre disparu"}])
        with patch("sys.argv", ["uchronies-verifier", "--source", str(self.source)]):
            with self.assertRaisesRegex(ValueError, "chapitre introuvable"):
                verifie_corpus()
        with self.assertRaisesRegex(ValueError, "chapitre introuvable"):
            genere(self.sortie, self.source)

    def test_le_schema_embarque_fonctionne_sans_contrat_local(self) -> None:
        with patch("uchronies.site.trouve_schema", return_value=None):
            vignettes = charge_vignettes(self.dossier)
        self.assertEqual([(v.nom, v.position) for v in vignettes], [(self.entree["nom"], self.entree["position"])])


class TestFiltrageFrise(unittest.TestCase):
    def setUp(self) -> None:
        self.temporaire = tempfile.TemporaryDirectory()
        self.racine = Path(self.temporaire.name)
        self.source = self.racine / "scenarios_par_classe"
        self._cree_corpus()

    def tearDown(self) -> None:
        self.temporaire.cleanup()

    def test_l_echelle_logarithmique_resserre_le_passe_prehistorique(self) -> None:
        """La préhistoire ne réduit plus l'époque moderne à l'extrémité de la frise."""
        annee_min, annee_max = -9000, 2050

        self.assertEqual(parametres_echelle_frise(annee_min, annee_max), (2025, 90.0))
        self.assertEqual(position_logarithmique_frise(annee_min, annee_min, annee_max), 0.0)
        self.assertEqual(position_logarithmique_frise(annee_max, annee_min, annee_max), 100.0)
        self.assertLess(position_logarithmique_frise(0, annee_min, annee_max), 35)
        self.assertGreater(position_logarithmique_frise(1789, annee_min, annee_max), 65)

    def _cree_corpus(self) -> None:
        """Construit un corpus indépendant du contenu réel du dépôt."""
        ressources = self.racine / "assets" / "site"
        ressources.mkdir(parents=True)
        for nom in ("style.css", "app.js"):
            shutil.copyfile(RACINE_DEPOT / "assets" / "site" / nom, ressources / nom)
        (self.racine / "motifs.yaml").write_text(
            "\n".join(
                (
                    "- id: victoire-empoisonnee",
                    "  titre: Victoire empoisonnée",
                    "  question: Que coûte une victoire à ceux qui l’ont remportée ?",
                    "",
                )
            ),
            encoding="utf-8",
        )
        personnages = self.racine / "personnages"
        (personnages / "vercingetorix").mkdir(parents=True)
        (personnages / "vercingetorix" / "fiche.yaml").write_text(
            """schema_version: 1
slug: vercingetorix
nom: Vercingétorix
alias:
- Vercingétorix l’Arverne
fictif: false
qualite: Chef arverne
naissance: "-0082"
mort: "-0046"
liens:
  wikipedia: https://fr.wikipedia.org/wiki/Vercingétorix
  wikidata: Q133386
""",
            encoding="utf-8",
        )
        (personnages / "vercingetorix" / "notice.md").write_text(
            "# Vercingétorix\n\nLe recours gaulois du corpus.\n", encoding="utf-8"
        )
        (personnages / "jules-cesar").mkdir(parents=True)
        (personnages / "jules-cesar" / "fiche.yaml").write_text(
            """schema_version: 1
slug: jules-cesar
nom: Jules César
fictif: false
liens:
  wikipedia: https://fr.wikipedia.org/wiki/Jules_César
""",
            encoding="utf-8",
        )
        entites = self.racine / "entites"
        (entites / "senat-romain").mkdir(parents=True)
        (entites / "senat-romain" / "fiche.yaml").write_text(
            "\n".join(
                (
                    "schema_version: 1",
                    "slug: senat-romain",
                    "nom: Sénat romain",
                    "type: institution",
                    "alias:",
                    "- Sénat de Rome",
                    "qualite: Assemblée politique de la République romaine",
                    "liens:",
                    "  wikipedia: https://fr.wikipedia.org/wiki/S%C3%A9nat_romain",
                    "  wikidata: Q610738",
                    "",
                )
            ),
            encoding="utf-8",
        )
        (entites / "alesia").mkdir()
        (entites / "alesia" / "fiche.yaml").write_text(
            "\n".join(("schema_version: 1", "slug: alesia", "nom: Alésia", "type: lieu", "")),
            encoding="utf-8",
        )
        jaquettes = self.racine / "assets" / "jaquettes-defaut"
        jaquettes.mkdir(parents=True)
        (jaquettes / "historique.webp").write_bytes(b"webp")
        classe = self.source / "01 - Antiquité"
        premisse = classe / "1-0 - Prémisse"
        premisse.mkdir(parents=True)
        (premisse / "fiche.yaml").write_text(
            "\n".join(
                (
                    'numero: "1-0"',
                    "schema_version: 2",
                    "slug: premisse-de-test",
                    'titre: "Prémisse de test"',
                    'resume: "Une divergence de test."',
                    'date_divergence: "-0052"',
                    'precision_date: "annee"',
                    'lieux_divergence: [{"nom": "Alésia", "latitude": 47.5373, "longitude": 4.4996}]',
                    'entites: {"personnages": ["vercingetorix", "jules-cesar"], "personnages_libres": ["Un légat anonyme"], "organisations": ["senat-romain"], "organisations_libres": ["Cohorte municipale"], "lieux": ["alesia"]}',
                    'source_idee: {"type": "originale", "auteur": "moi"}',
                    'publication: {"format": "premisse", "statut": "publie", "niveau_editorial": "atelier"}',
                    'classement: {"classe": "I"}',
                    'relations: {"variantes": [], "scenarios_apparentes": []}',
                    "",
                )
            ),
            encoding="utf-8",
        )
        developpe = classe / "1-1 - Scénario développé"
        developpe.mkdir()
        (developpe / "fiche.yaml").write_text(
            "\n".join(
                (
                    'numero: "1-1"',
                    "schema_version: 2",
                    "slug: scenario-developpe",
                    'titre: "Scénario développé"',
                    'resume: "Un scénario de test."',
                    'date_divergence: "1789"',
                    'precision_date: "annee"',
                    'source_idee: {"type": "originale", "auteur": "moi"}',
                    'publication: {"format": "scenario", "statut": "publie", "niveau_editorial": "canon",'
                    ' "mise_en_avant": true}',
                    'classement: {"classe": "I", "plausibilite": "historique", "echelle": "europeenne",'
                    ' "dominantes": ["militaire"]}',
                    'editorial: {"question_centrale": "Une question ?", "singularite": "Une singularité.",'
                    ' "conflit_structurant": "Un conflit.", "motifs": ["victoire-empoisonnee"]}',
                    'relations: {"variantes": [], "scenarios_apparentes": ["premisse-a-revoir"]}',
                    "",
                )
            ),
            encoding="utf-8",
        )
        (developpe / "scenario.md").write_text(
            "\n".join(
                (
                    "# Scénario développé",
                    "",
                    "## Préambule",
                    "",
                    "Texte de test.",
                    "",
                    "# I. Premier chapitre",
                    "",
                    "## Une sous-partie",
                    "",
                    "Texte de test.",
                    "",
                    "# II. Second chapitre",
                    "",
                    "Texte de test.",
                    "",
                )
            ),
            encoding="utf-8",
        )
        Image.new("RGB", (1024, 1536), "#8b0000").save(developpe / "jaquette.png")
        a_revoir = classe / "1-2 - Prémisse à revoir"
        a_revoir.mkdir()
        (a_revoir / "fiche.yaml").write_text(
            "\n".join(
                (
                    'numero: "1-2"',
                    "schema_version: 2",
                    "slug: premisse-a-revoir",
                    'titre: "Prémisse à revoir"',
                    'resume: "Une prémisse mal formatée."',
                    'date_divergence: "1980"',
                    'precision_date: "annee"',
                    'source_idee: {"type": "originale", "auteur": "moi"}',
                    'publication: {"format": "premisse", "statut": "a_revoir", "niveau_editorial": "atelier"}',
                    'classement: {"classe": "I"}',
                    'editorial: {"motifs": ["victoire-empoisonnee"]}',
                    'revision: {"categorie": "format", "problemes": ["Note exploratoire plutôt que scénario."]}',
                    'relations: {"variantes": [], "scenarios_apparentes": ["scenario-developpe"]}',
                    "",
                )
            ),
            encoding="utf-8",
        )
        a_developper = classe / "1-3 - Prémisse à développer"
        a_developper.mkdir()
        (a_developper / "fiche.yaml").write_text(
            "\n".join(
                (
                    'numero: "1-3"',
                    "schema_version: 2",
                    "slug: premisse-a-developper",
                    'titre: "Prémisse à développer"',
                    'resume: "Une prémisse encore en chantier."',
                    'date_divergence: "1650"',
                    'precision_date: "annee"',
                    'source_idee: {"type": "originale", "auteur": "moi"}',
                    'publication: {"format": "premisse", "statut": "a_developper", "niveau_editorial": "atelier"}',
                    'classement: {"classe": "I"}',
                    'relations: {"variantes": [], "scenarios_apparentes": []}',
                    "",
                )
            ),
            encoding="utf-8",
        )

    def genere(self, sortie: Path) -> None:
        genere(sortie, self.source)

    def cree_parcours_de_test(self) -> None:
        """Crée un miroir dans son dossier, avec une redirection historique."""
        dossier = self.racine / "parcours" / "miroir-test"
        dossier.mkdir(parents=True)
        (dossier / "fiche.yaml").write_text(
            """id: miroir-test
type: miroir
titre: Victoire empoisonnée
question: Que coûte une victoire à ceux qui l’ont remportée ?
resume: Deux divergences en regard.
niveau_editorial: canon
redirections: [duo-test]
membres:
- scenario: scenario-developpe
  role: Première réponse
- scenario: premisse-a-revoir
  role: Seconde réponse
""",
            encoding="utf-8",
        )
        (dossier / "tronc-commun.md").write_text(
            "# Tronc commun\n\nUne chronologie partagée éclaire les scénarios sans devenir un épisode.\n",
            encoding="utf-8",
        )

    def test_les_liens_locaux_des_pages_generees_existent(self) -> None:
        """Chaque page publique doit référencer uniquement des ressources locales présentes."""
        self.cree_parcours_de_test()
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            pages = sorted(sortie.rglob("*.html"))
            liens = []
            for page in pages:
                contenu = page.read_text(encoding="utf-8")
                for cible in re.findall(r'(?:href|src)="([^"]+)"', contenu):
                    if cible.startswith(("http://", "https://", "#")):
                        continue
                    liens.append((page, cible.split("?", 1)[0].split("#", 1)[0]))

            manquants = [f"{page}: {cible}" for page, cible in liens if not (page.parent / cible).is_file()]

        self.assertEqual(manquants, [])

    def test_un_parcours_a_sa_fiche_et_sa_redirection(self) -> None:
        """Un miroir porte ses rôles et ses anciennes URL depuis son propre dossier."""
        self.cree_parcours_de_test()
        dossier = self.racine / "parcours" / "miroir-test"
        Image.new("RGB", (1920, 1080), "#004488").save(dossier / "couverture.png")
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            parcours = (sortie / "parcours" / "miroir-test.html").read_text(encoding="utf-8")
            redirection = (sortie / "collections" / "duo-test.html").read_text(encoding="utf-8")
            couverture = sortie / "assets" / "parcours" / "miroir-test.webp"

            self.assertTrue(couverture.is_file())

        self.assertIn('href="parcours/miroir-test.html"', accueil)
        self.assertIn('class="meta">Miroir <span class="badge badge-canon">', accueil)
        self.assertRegex(accueil, r"assets/parcours/miroir-test\.webp\?v=[0-9a-f]{12}")
        self.assertIn("Scénarios en regard", parcours)
        self.assertIn('class="carte-image"', parcours)
        self.assertIn("Première réponse", parcours)
        self.assertIn("Deux divergences en regard.", parcours)
        self.assertIn("Tronc commun", parcours)
        self.assertIn("Une chronologie partagée éclaire les scénarios", parcours)
        self.assertIn('http-equiv="refresh"', redirection)
        self.assertIn("../parcours/miroir-test.html", redirection)

    def test_les_anciennes_urls_redirigent_vers_la_fiche_actuelle(self) -> None:
        """Une adresse d'avant la renumérotation mène à la page actuelle, et survit au nettoyage."""
        (self.racine / "redirections-scenarios.yaml").write_text('"01-100": "1-0"\n', encoding="utf-8")
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            redirection = (sortie / "scenarios" / "01-100.html").read_text(encoding="utf-8")
            self.genere(sortie)
            conservee = (sortie / "scenarios" / "01-100.html").is_file()

        self.assertIn('http-equiv="refresh" content="0; url=1-0.html"', redirection)
        self.assertIn('href="1-0.html"', redirection)
        self.assertIn('<meta name="robots" content="noindex">', redirection)
        self.assertTrue(conservee)

    def test_une_redirection_vers_un_numero_inconnu_est_refusee(self) -> None:
        """La table ne peut pas renvoyer vers une fiche qui n'existe pas."""
        (self.racine / "redirections-scenarios.yaml").write_text('"01-999": "1-999"\n', encoding="utf-8")
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            with self.assertRaisesRegex(ValueError, "numéro inconnu"):
                self.genere(Path(dossier_temporaire))

    def test_un_scenario_et_une_premisse_peuvent_appartenir_a_deux_cycles(self) -> None:
        """Les numéros, rôles et liens de chaque cycle restent indépendants."""
        for identifiant, membres in {
            "cycle-a": """- scenario: scenario-developpe
  numero: '0'
  relation: principal
  role: La guerre commune
- scenario: premisse-a-developper
  numero: '1'
  relation: principal
  role: Le premier avenir
""",
            "cycle-b": """- scenario: scenario-developpe
  numero: '3'
  relation: principal
  role: Le point de départ partagé
- scenario: premisse-a-developper
  numero: '3.1'
  relation: spin_off
  rattache_a: scenario-developpe
  role: Une autre bifurcation
""",
        }.items():
            dossier = self.racine / "parcours" / identifiant
            dossier.mkdir(parents=True)
            (dossier / "fiche.yaml").write_text(
                f"id: {identifiant}\ntype: cycle\ntitre: {identifiant}\n"
                f"question: Quel avenir après la victoire ?\nmembres:\n{membres}",
                encoding="utf-8",
            )

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            for numero in ("1-1", "1-3"):
                with self.subTest(numero=numero):
                    fiche = (sortie / "scenarios" / f"{numero}.html").read_text(encoding="utf-8")
                    for identifiant in ("cycle-a", "cycle-b"):
                        self.assertEqual(fiche.count(f'href="../parcours/{identifiant}.html"'), 1)
                    self.assertIn("Épisode 0" if numero == "1-1" else "Épisode 1", fiche)
                    self.assertIn("Épisode 3" if numero == "1-1" else "Épisode 3.1", fiche)
                    if numero == "1-3":
                        self.assertIn("Spin-off de l’épisode 3", fiche)

            for identifiant, role in (("cycle-a", "La guerre commune"), ("cycle-b", "Le point de départ partagé")):
                with self.subTest(cycle=identifiant):
                    parcours = (sortie / "parcours" / f"{identifiant}.html").read_text(encoding="utf-8")
                    self.assertIn(f'href="parcours/{identifiant}.html"', accueil)
                    self.assertIn(role, parcours)
                    self.assertEqual(parcours.count('href="../scenarios/1-1.html"'), 1)
                    self.assertEqual(parcours.count('href="../scenarios/1-3.html"'), 1)

            self.assertEqual(len(list((sortie / "scenarios").glob("*.html"))), 4)

    def test_le_generateur_refuse_un_parcours_incomplet(self) -> None:
        """Le schéma du parcours signale une liste de membres trop courte."""
        self.cree_parcours_de_test()
        fiche = self.racine / "parcours" / "miroir-test" / "fiche.yaml"
        fiche.write_text(
            fiche.read_text(encoding="utf-8").replace("- scenario: premisse-a-revoir\n  role: Seconde réponse\n", ""),
            encoding="utf-8",
        )

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            with self.assertRaisesRegex(ValueError, "liste trop courte"):
                self.genere(Path(dossier_temporaire))

    def test_le_chargement_du_schema_est_mutualise_par_fichier(self) -> None:
        """Deux fiches du même corpus partagent le dictionnaire du contrat JSON."""
        fiches = sorted(self.source.glob("*/*/fiche.yaml"))

        premier = charge_schema(fiches[0], "fiche.schema.json")
        second = charge_schema(fiches[1], "fiche.schema.json")

        self.assertIs(premier, second)

    def test_le_site_genere_expose_l_atelier_et_ses_outils(self) -> None:
        """Une seule sortie : la page Atelier, ses outils et les coulisses sont publics."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            atelier = (sortie / "atelier.html").read_text(encoding="utf-8")
            fiche = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")
            assets = sorted(chemin.name for chemin in (sortie / "assets").glob("*.js"))

        self.assertIn('<a href="atelier.html">Atelier</a>', accueil)
        self.assertIn('<a href="atelier.html">Atelier &amp; coulisses</a>', accueil)
        self.assertIn("À reprendre en priorité", atelier)
        self.assertIn("Fiches en chantier", atelier)
        self.assertIn("Note exploratoire plutôt que scénario.", atelier)
        # L'atelier ne porte plus de prompt : il renvoie aux coulisses de chaque fiche.
        self.assertIn("Coulisses de production", atelier)
        self.assertIn('href="#chantiers"', atelier)
        self.assertIn("Coulisses de production", fiche)
        self.assertIn("Source de l’idée", fiche)
        self.assertIn("Générer le prompt", fiche)
        self.assertIn("schemas/fiche.schema.json", fiche)
        self.assertIn("relations.scenarios_apparentes", fiche)
        self.assertIn("publication.format", fiche)
        # Un seul script : atelier.js a été fondu dans app.js avec la fin des deux modes.
        self.assertEqual(assets, ["app.js"])

    def test_la_fiche_porte_les_prompts_de_production_et_de_reprise(self) -> None:
        """Une fiche développée ajoute un prompt de reprise aux deux outils de production."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            premisse = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")
            developpee = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")

        self.assertEqual(premisse.count('class="prompt-outil"'), 2)
        self.assertEqual(premisse.count('class="prompt-texte"'), 2)
        self.assertEqual(premisse.count("copier-prompt"), 2)
        self.assertEqual(developpee.count('class="prompt-outil"'), 3)
        self.assertEqual(developpee.count('class="prompt-texte"'), 3)
        self.assertEqual(developpee.count("copier-prompt"), 3)
        # Le prompt de rédaction énonce le plan canonique et la règle de statut.
        self.assertIn("Conclusion — Ce que la France a gagné, perdu et déformé", premisse)
        self.assertIn("État final", premisse)
        self.assertIn("ne peut pas rester en `publication.statut: a_developper`", premisse)
        self.assertIn("Pas de tableaux", premisse)
        self.assertIn("Personnages fictifs et groupes humains", premisse)
        self.assertIn("composition globale de tout collectif fictif", premisse)
        # Les deux prompts sont interpolés avec les données de la fiche.
        self.assertIn("scenarios_par_classe/01 - Antiquité/1-0 - Prémisse", premisse)
        self.assertIn("Vercingétorix", premisse)
        # Le prompt d'habillage s'ouvre différemment selon que le scénario existe.
        self.assertIn("Ce prompt suppose que le `scenario.md` de cette fiche existe", premisse)
        self.assertIn("Le scénario de cette fiche est écrit", developpee)
        self.assertNotIn("remise à niveau éditoriale", premisse)
        self.assertIn("Générer le prompt de remise à niveau éditoriale", developpee)
        self.assertIn("Ne forge ni citation, ni chiffre, ni loi, ni source", developpee)
        self.assertIn("`publication.statut` à `publie`", developpee)
        self.assertIn("Audite les personnages fictifs et les collectifs", developpee)

    def test_l_atelier_reprend_la_barre_de_filtres_du_catalogue(self) -> None:
        """L'atelier est un index filtrable, avec les mêmes contrôles que le catalogue."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            atelier = (sortie / "atelier.html").read_text(encoding="utf-8")
            script = (sortie / "assets" / "app.js").read_text(encoding="utf-8")

        self.assertIn('id="recherche"', atelier)
        self.assertIn('class="chips-sortie"', atelier)
        self.assertIn('data-libelle="fiche(s)"', atelier)
        self.assertIn('data-filtre="statut"', atelier)
        self.assertIn('data-valeur="a_developper"', atelier)
        self.assertIn('data-valeur="a_revoir"', atelier)
        self.assertIn('data-filtre="periode"', atelier)
        # Les cartes filtrables du catalogue remplacent les anciennes vignettes .chantier.
        self.assertIn('class="carte"', atelier)
        self.assertIn('data-statut="a_developper"', atelier)
        self.assertIn('href="scenarios/1-3.html"', atelier)
        self.assertIn('href="scenarios/1-2.html"', atelier)
        self.assertNotIn('class="chantier"', atelier)
        # La bascule « disponibles » et la frise restent propres à l'accueil.
        self.assertNotIn('id="filtre-disponibles"', atelier)
        self.assertNotIn('id="frise-debut"', atelier)
        # Le JS lit désormais n'importe quelle facette déclarée par les chips.
        self.assertIn("function facettesRetenues(", script)
        self.assertNotIn("selection.niveau", script)

    def test_les_modeles_webp_sont_partages_par_les_premisses(self) -> None:
        """Une prémisse reçoit un modèle partagé plutôt qu'une copie PNG par slug."""
        uchronie = next(
            item
            for item in charge_uchronies(self.source)
            if not item.scenarios and item.jaquette and item.jaquette.parent.name == "jaquettes-defaut"
        )
        nom_jaquette = f"defaut-{uchronie.jaquette.name}"
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            fiche = (sortie / "scenarios" / f"{uchronie.slug}.html").read_text(encoding="utf-8")
            jaquette = sortie / "assets" / "jaquettes" / nom_jaquette
            jaquette_existe = jaquette.is_file()
            taille_jaquette = jaquette.stat().st_size if jaquette_existe else 0

        self.assertTrue(jaquette_existe)
        self.assertIn(f"assets/jaquettes/{nom_jaquette}?v=", fiche)
        self.assertLess(taille_jaquette, 250_000)

    def test_l_accueil_hierarchise_le_canon_avant_le_catalogue(self) -> None:
        """La page d'accueil ouvre sur le canon et repousse la muraille de fiches."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            script = (sortie / "assets" / "app.js").read_text(encoding="utf-8")

        self.assertIn("Le canon", accueil)
        self.assertIn('class="canon-diapositive vedette"', accueil)
        self.assertIn('class="carrousel-piste" id="canon-piste"', accueil)
        self.assertIn("data-carrousel-precedent", accueil)
        self.assertIn("data-carrousel-suivant", accueil)
        self.assertIn("document.querySelectorAll('.carrousel-canon')", script)
        self.assertIn("piste.append(...diapositives)", script)
        self.assertIn("piste.scrollLeft=0", script)
        self.assertIn("function positionDansPiste(diapositive)", script)
        self.assertIn("Scénario développé", accueil)
        self.assertLess(accueil.index('id="canon"'), accueil.index('id="catalogue"'))
        self.assertIn('data-niveau="canon"', accueil)
        self.assertIn('data-filtre="periode"', accueil)
        self.assertIn('id="ordre-catalogue"', accueil)
        self.assertIn('data-critere-catalogue="ajout"', accueil)
        self.assertEqual(accueil.count('class="chips-groupe chips-ordre"'), 1)
        self.assertIn("data-date-ajout=", accueil)
        self.assertIn("function appliqueOrdreCatalogue()", script)
        self.assertIn("let critereCatalogueActif='divergence'", script)
        self.assertNotIn("classesTriees", script)
        self.assertNotIn("catalogue.append(classe)", script)
        self.assertIn('id="tirage-aleatoire"', accueil)

    def test_les_dernieres_publications_suivent_les_modifications_git(self) -> None:
        """Une publication récente remonte sans modifier sa fiche à la main."""
        classe = self.source / "01 - Antiquité"
        ancienne = classe / "1-1 - Scénario développé"
        recente = classe / "1-3 - Prémisse à développer"
        fiche_recente = recente / "fiche.yaml"
        fiche_recente.write_text(
            fiche_recente.read_text(encoding="utf-8").replace(
                '"format": "premisse", "statut": "a_developper"', '"format": "scenario", "statut": "publie"'
            ),
            encoding="utf-8",
        )
        (recente / "scenario.md").write_text("# Prémisse encore en chantier.\n\nTexte de test.\n", encoding="utf-8")
        with patch(
            "uchronies.site.dates_publication_git",
            return_value={
                ancienne: "2026-08-10T10:00:00+00:00",
                recente: "2026-08-13T10:00:00+00:00",
            },
        ):
            with tempfile.TemporaryDirectory() as dossier_temporaire:
                sortie = Path(dossier_temporaire)
                self.genere(sortie)
                accueil = (sortie / "index.html").read_text(encoding="utf-8")

        publications = re.search(r'<section class="section" id="publications">.*?</section>', accueil, re.DOTALL)
        self.assertIsNotNone(publications)
        self.assertLess(
            publications.group().index("Prémisse à développer"),
            publications.group().index("Scénario développé"),
        )

    def test_les_dates_git_sont_lues_depuis_scenario_md(self) -> None:
        """Le journal Git fournit la date de publication du texte principal."""
        scenario = self.source / "01 - Antiquité" / "1-1 - Scénario développé" / "scenario.md"
        chemin_git = scenario.relative_to(self.racine).as_posix().encode("utf-8")
        historique = b"\0" + (b"f" * 40) + b"\0" + b"2026-08-13T10:00:00+00:00\0\nM\0" + chemin_git + b"\0"
        with patch(
            "uchronies.site.subprocess.run",
            side_effect=[
                CompletedProcess([], 0, stdout=f"{self.racine}\n"),
                CompletedProcess([], 0, stdout=chemin_git + b"\0"),
                CompletedProcess([], 0, stdout=historique),
            ],
        ):
            dates = dates_publication_git(self.source)

        self.assertEqual(dates[scenario.parent], "2026-08-13T10:00:00+00:00")

    def test_les_dates_git_ignorent_les_modifications_hors_scenario_md(self) -> None:
        """Une modification de fiche ne fait pas remonter une publication."""
        dossier = self.source / "01 - Antiquité" / "1-1 - Scénario développé"
        scenario = dossier / "scenario.md"
        fiche = dossier / "fiche.yaml"
        chemin_scenario = scenario.relative_to(self.racine).as_posix().encode("utf-8")
        chemin_fiche = fiche.relative_to(self.racine).as_posix().encode("utf-8")
        fichiers_suivis = chemin_scenario + b"\0" + chemin_fiche + b"\0"
        historique = (
            b"\0"
            + (b"f" * 40)
            + b"\0"
            + b"2026-08-13T10:00:00+00:00\0\nM\0"
            + chemin_fiche
            + b"\0\0"
            + (b"e" * 40)
            + b"\0"
            + b"2026-08-10T10:00:00+00:00\0\nM\0"
            + chemin_scenario
            + b"\0"
        )
        with patch(
            "uchronies.site.subprocess.run",
            side_effect=[
                CompletedProcess([], 0, stdout=f"{self.racine}\n"),
                CompletedProcess([], 0, stdout=fichiers_suivis),
                CompletedProcess([], 0, stdout=historique),
            ],
        ):
            dates = dates_publication_git(self.source)

        self.assertEqual(dates[dossier], "2026-08-10T10:00:00+00:00")

    def test_un_renommage_pur_ne_republie_pas_un_scenario(self) -> None:
        """Renommer le dossier d'un scénario ne change pas la date de son texte."""
        scenario = self.source / "01 - Antiquité" / "1-1 - Scénario développé" / "scenario.md"
        ancien = b"scenarios_par_classe/01 - Antiquit\xc3\xa9/101 - Ancien nom/scenario.md"
        chemin = scenario.relative_to(self.racine).as_posix().encode("utf-8")
        fichiers_suivis = chemin + b"\0"
        historique = (
            b"\0"
            + (b"a" * 40)
            + b"\0"
            + b"2026-09-01T10:00:00+00:00\0\nR100\0"
            + ancien
            + b"\0"
            + chemin
            + b"\0\0"
            + (b"b" * 40)
            + b"\0"
            + b"2026-08-20T10:00:00+00:00\0\nM\0"
            + ancien
            + b"\0"
        )
        with patch(
            "uchronies.site.subprocess.run",
            side_effect=[
                CompletedProcess([], 0, stdout=f"{self.racine}\n"),
                CompletedProcess([], 0, stdout=fichiers_suivis),
                CompletedProcess([], 0, stdout=historique),
            ],
        ):
            dates = dates_publication_git(self.source)

        self.assertEqual(dates[scenario.parent], "2026-08-20T10:00:00+00:00")

    def test_la_date_d_ajout_git_suit_la_premiere_creation_de_la_fiche(self) -> None:
        """Le tri par ajout s'appuie sur la création Git de fiche.yaml."""
        fiche = self.source / "01 - Antiquité" / "1-1 - Scénario développé" / "fiche.yaml"
        chemin_git = fiche.relative_to(self.racine).as_posix().encode("utf-8")
        historique = b"\0" + (b"a" * 40) + b"\0" + b"2026-08-01T10:00:00+00:00\0\nA\0" + chemin_git + b"\0"
        with patch(
            "uchronies.site.subprocess.run",
            side_effect=[
                CompletedProcess([], 0, stdout=f"{self.racine}\n"),
                CompletedProcess([], 0, stdout=historique),
            ],
        ):
            dates = dates_ajout_git(self.source)

        self.assertEqual(dates[fiche.parent], "2026-08-01T10:00:00+00:00")

    def test_la_date_d_ajout_suit_un_dossier_renomme(self) -> None:
        """Une fiche renommée garde la date de sa création, pas celle du renommage."""
        fiche = self.source / "01 - Antiquité" / "1-1 - Scénario développé" / "fiche.yaml"
        ancien = b"scenarios_par_classe/01 - Antiquit\xc3\xa9/101 - Ancien nom/fiche.yaml"
        chemin = fiche.relative_to(self.racine).as_posix().encode("utf-8")
        historique = (
            b"\0"
            + (b"a" * 40)
            + b"\0"
            + b"2026-09-01T10:00:00+00:00\0\nR100\0"
            + ancien
            + b"\0"
            + chemin
            + b"\0\0"
            + (b"b" * 40)
            + b"\0"
            + b"2026-08-01T10:00:00+00:00\0\nA\0"
            + ancien
            + b"\0"
        )
        with patch(
            "uchronies.site.subprocess.run",
            side_effect=[
                CompletedProcess([], 0, stdout=f"{self.racine}\n"),
                CompletedProcess([], 0, stdout=historique),
            ],
        ):
            dates = dates_ajout_git(self.source)

        self.assertEqual(dates[fiche.parent], "2026-08-01T10:00:00+00:00")

    def test_la_fiche_expose_sa_couche_editoriale_et_son_sommaire(self) -> None:
        """Une fiche canonique présente sa question centrale, ses motifs et ses chapitres."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            fiche = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")

        self.assertIn(">Canon</span>", fiche)
        self.assertIn("Une question ?", fiche)
        self.assertIn("Une singularité.", fiche)
        self.assertIn("Victoire empoisonnée", fiche)
        self.assertIn("Motifs structurants", fiche)
        self.assertIn('href="../parcours/victoire-empoisonnee.html"', fiche)
        self.assertIn("Échelle</span> européenne", fiche)
        self.assertIn('href="#section-preambule"', fiche)
        self.assertIn('href="#section-i-premier-chapitre"', fiche)
        self.assertNotIn('href="#section-une-sous-partie"', fiche)
        self.assertIn('id="section-ii-second-chapitre"', fiche)
        self.assertIn("Scénarios apparentés", fiche)
        self.assertIn('href="../scenarios/1-2.html"', fiche)

    def test_une_fiche_sans_sommaire_occupe_toute_la_largeur(self) -> None:
        """Sans sommaire, le texte ne doit pas rester coincé dans la colonne de 260 px."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            sans_sommaire = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")
            avec_sommaire = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")
            style = (sortie / "assets" / "style.css").read_text(encoding="utf-8")

        self.assertNotIn('class="sommaire"', sans_sommaire)
        self.assertIn('class="sommaire"', avec_sommaire)
        # La règle doit viser le conteneur de grille, pas seulement styler l'enfant :
        # `grid-template-columns` sur `.texte` n'aurait aucun effet.
        self.assertIn(".fiche-corps > .texte:only-child { grid-column:1 / -1; }", style)

    def test_les_apparentes_se_deduisent_des_listes_deja_declarees(self) -> None:
        """Aucune fiche n'a besoin de recopier ses voisins : les motifs suffisent."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            developpe = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")

        # 101 partage un motif avec 102 et le déclare aussi explicitement : une seule carte.
        self.assertEqual(developpe.count('href="../scenarios/1-2.html"'), 1)
        self.assertIn("Scénario apparenté", developpe)
        # Une fiche ne peut pas être sa propre apparentée.
        bloc = developpe[developpe.index("Scénarios apparentés") :]
        self.assertNotIn('href="../scenarios/1-1.html"', bloc[: bloc.index("</section>")])

    def test_le_vocabulaire_des_motifs_est_declare_et_verifie(self) -> None:
        """Un motif non déclaré arrête la génération au lieu d'afficher son identifiant brut."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            fiche_generee = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")
            self.assertIn("Victoire empoisonnée", fiche_generee)

            fiche = self.source / "01 - Antiquité" / "1-2 - Prémisse à revoir" / "fiche.yaml"
            fiche.write_text(
                fiche.read_text(encoding="utf-8").replace("victoire-empoisonnee", "motif-jamais-declare"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "motif non déclaré : motif-jamais-declare"):
                self.genere(sortie)

    def test_les_parcours_regroupent_les_scenarios_declarés(self) -> None:
        """Un parcours produit des cartes avec jaquette et prémisse courte."""
        self.cree_parcours_de_test()
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            parcours = (sortie / "parcours" / "victoire-empoisonnee.html").read_text(encoding="utf-8")
            styles = (sortie / "assets" / "style.css").read_text(encoding="utf-8")

        self.assertIn('href="parcours/miroir-test.html"', accueil)
        self.assertIn("<h3>Motifs</h3>", accueil)
        self.assertIn('href="parcours/victoire-empoisonnee.html"', accueil)
        self.assertIn('alt="Visuel du motif : Victoire empoisonnée"', accueil)
        self.assertIn("2 scénarios", parcours)
        self.assertIn("Scénario développé", parcours)
        self.assertIn("Prémisse à revoir", parcours)
        self.assertIn('class="carte-image"', parcours)
        self.assertIn("Une prémisse mal formatée.", parcours)
        self.assertIn(".parcours-page .carte-image { aspect-ratio:2/3; }", styles)

    def test_un_motif_decouvre_son_visuel_sans_champ_dans_son_vocabulaire(self) -> None:
        """Un PNG nommé comme le motif remplace sa jaquette de repli."""
        dossier_motifs = self.racine / "motifs"
        dossier_motifs.mkdir()
        Image.new("RGB", (1920, 1080), "#004488").save(dossier_motifs / "victoire-empoisonnee.png")

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            visuel = sortie / "assets" / "motifs" / "victoire-empoisonnee.webp"

            self.assertTrue(visuel.is_file())

        self.assertRegex(accueil, r"assets/motifs/victoire-empoisonnee\.webp\?v=[0-9a-f]{12}")

    def test_les_dates_de_divergence_sont_rendues_en_francais(self) -> None:
        """La fiche affiche une date lisible plutôt que la valeur ISO stockée."""
        self.assertEqual(libelle_date_divergence("-0052", "annee"), "52 av. J.-C.")
        self.assertEqual(libelle_date_divergence("-12000", "annee"), "12000 av. J.-C.")
        self.assertEqual(libelle_date_divergence("1794-05-07", "jour"), "7 mai 1794")
        self.assertEqual(libelle_date_divergence("1871-03-01", "jour"), "1er mars 1871")
        self.assertEqual(libelle_date_divergence("1940-06", "mois"), "juin 1940")
        self.assertEqual(libelle_date_divergence("1789", "annee"), "1789")

    def test_une_divergence_geologique_traverse_les_fiches_et_la_frise(self) -> None:
        """Une année de huit chiffres se charge et se publie, avec ou sans scénario."""
        for nom in ("1-0 - Prémisse", "1-1 - Scénario développé"):
            dossier = self.source / "01 - Antiquité" / nom
            metadata = lit_fiche(dossier)
            metadata["date_divergence"] = "-66000000"
            ecrit_fiche(dossier, metadata)

        uchronies = {uchronie.identifiant: uchronie for uchronie in charge_uchronies(self.source)}
        for identifiant in ("1-0", "1-1"):
            with self.subTest(identifiant=identifiant):
                self.assertEqual(uchronies[identifiant].annee_divergence, -66000000)
                self.assertEqual(uchronies[identifiant].precision_date, "annee")
                self.assertEqual(uchronies[identifiant].periode_filtre, "avant1500")

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            self.assertIn('data-annee-min="-66000000"', accueil)
            self.assertIn('data-annee-divergence="-66000000"', accueil)
            for identifiant in ("1-0", "1-1"):
                with self.subTest(identifiant=identifiant):
                    fiche = (sortie / "scenarios" / f"{identifiant}.html").read_text(encoding="utf-8")
                    self.assertIn('class="fait-cle">Divergence</span> 66000000 av. J.-C.', fiche)
            developpe = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")
            self.assertIn("Premier chapitre", developpe)

    def test_une_revelation_ne_devient_pas_l_origine_du_monde_alternatif(self) -> None:
        """La qualification temporelle traverse le YAML, les cartes, la fiche et ses prompts."""
        dossier = self.source / "01 - Antiquité" / "1-0 - Prémisse"
        metadata = lit_fiche(dossier)
        metadata["date_divergence"] = "1945-03"
        metadata["precision_date"] = "mois"
        metadata["ancrage_temporel"] = {
            "nature": "revelation",
            "origine": "Les machines existent depuis des millénaires, avant leur découverte.",
        }
        ecrit_fiche(dossier, metadata)
        uchronie = next(uchronie for uchronie in charge_uchronies(self.source) if uchronie.identifiant == "1-0")
        self.assertEqual(uchronie.annee_divergence, 1945)
        self.assertEqual(uchronie.nature_date, "revelation")

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            fiche = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")
            ordinaire = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")

        self.assertIn("Révélation : 1945", accueil)
        self.assertIn('class="fait-cle">Révélation</span> mars 1945', fiche)
        self.assertIn("Les machines existent depuis des millénaires, avant leur découverte.", fiche)
        self.assertIn("Révélation : mars 1945", fiche)
        self.assertIn("La révélation ne crée pas cette réalité", fiche)
        self.assertNotIn('class="fait-cle">Divergence</span> mars 1945', fiche)
        self.assertIn('class="fait-cle">Divergence</span>', ordinaire)

    def test_le_bloc_temporel_refuse_les_qualifications_inconnues_ou_incompletes(self) -> None:
        metadata = lit_fiche(self.source / "01 - Antiquité" / "1-0 - Prémisse")
        for ancrage in (
            {"nature": "publication", "origine": "Un monde ancien."},
            {"nature": "revelation"},
            {"nature": "revelation", "origine": ""},
        ):
            with self.subTest(ancrage=ancrage):
                metadata["ancrage_temporel"] = ancrage
                with self.assertRaises(ValueError):
                    verifie_fiche(metadata, Path("fiche.yaml"))

    def test_les_periodes_de_filtre_suivent_la_classe_et_l_annee(self) -> None:
        """Les classes métahistoriques échappent au découpage chronologique."""
        self.assertEqual(periode_filtre(1, -52), "avant1500")
        self.assertEqual(periode_filtre(3, 1534), "moderne")
        self.assertEqual(periode_filtre(4, 1871), "xixe")
        self.assertEqual(periode_filtre(8, 1945), "xxe")
        self.assertEqual(periode_filtre(13, 2020), "xxie")
        self.assertEqual(periode_filtre(16, 2041), "meta")

    def test_les_dossiers_sans_fiche_sont_detectes(self) -> None:
        """Aucun dossier de scénario incomplet ne peut être ignoré."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            source = Path(dossier_temporaire) / "scenarios"
            incomplet = source / "01 - Classe" / "100 - Incomplet"
            incomplet.mkdir(parents=True)

            self.assertEqual(trouve_dossiers_sans_fiche(source), [incomplet])

    def test_le_chargement_trie_les_numeros_numeriquement(self) -> None:
        """« 1-10 » est chargé après « 1-9 » : le nom du dossier ne dit plus l'ordre."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            source = Path(dossier_temporaire) / "scenarios_par_classe"
            for numero in ("1-10", "1-2", "1-9"):
                dossier = source / "01 - Antiquité" / f"{numero} - Fiche {numero}"
                dossier.mkdir(parents=True)
                (dossier / "fiche.yaml").write_text(
                    "\n".join(
                        (
                            "schema_version: 2",
                            f'numero: "{numero}"',
                            f"slug: fiche-{numero}",
                            f"titre: Fiche {numero}",
                            'resume: "Une divergence de test."',
                            'date_divergence: "1789"',
                            'precision_date: "annee"',
                            'source_idee: {"type": "originale", "auteur": "moi"}',
                            'publication: {"format": "premisse", "statut": "publie", "niveau_editorial": "atelier"}',
                            'classement: {"classe": "I"}',
                            'relations: {"variantes": [], "scenarios_apparentes": []}',
                        )
                    ),
                    encoding="utf-8",
                )

            identifiants = [uchronie.identifiant for uchronie in charge_uchronies(source)]

        self.assertEqual(identifiants, ["1-2", "1-9", "1-10"])

    def test_la_renumerotation_conserve_toutes_les_metadonnees(self) -> None:
        """Seul numero change, et la fiche garde sa mise en forme d'origine."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            classe = Path(dossier_temporaire) / "11 - Test"
            dossier = classe / "1199 - Fiche de test"
            dossier.mkdir(parents=True)
            (dossier / "fiche.yaml").write_text(
                "\n".join(
                    (
                        'numero: "1199"',
                        'titre: "Fiche de test"',
                        'resume: "Résumé de test."',
                        'date_divergence: "2026"',
                        'source_idee: {"type": "originale", "auteur": "source"}',
                        "premisse_complete: >-",
                        "  Une prémisse longue,",
                        "  repliée sur deux lignes.",
                        'lieux_divergence: [{"nom": "Paris", "latitude": 48.8566, "longitude": 2.3522}]',
                        "",
                    )
                ),
                encoding="utf-8",
                newline="\n",
            )
            avant = (dossier / "fiche.yaml").read_bytes()

            self.assertEqual(renomme_classe(classe, appliquer=False), 1)
            self.assertTrue(dossier.is_dir())
            self.assertEqual(renomme_classe(classe, appliquer=True), 1)
            metadata = lit_fiche(classe / "11-0 - Fiche de test")
            contenu = (classe / "11-0 - Fiche de test" / "fiche.yaml").read_bytes()

        self.assertEqual(metadata["numero"], "11-0")
        self.assertEqual(contenu, avant.replace(b'numero: "1199"', b'numero: "11-0"'))
        self.assertEqual(metadata["source_idee"]["auteur"], "source")
        self.assertEqual(metadata["premisse_complete"], "Une prémisse longue, repliée sur deux lignes.")
        self.assertEqual(metadata["lieux_divergence"][0]["nom"], "Paris")
        self.assertNotIn(b"\r\n", contenu)

    def test_la_renumerotation_garde_le_titre_du_dossier(self) -> None:
        """Un titre que Windows refuse dans un chemin ne revient pas dans le nom du dossier."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            classe = Path(dossier_temporaire) / "11 - Test"
            dossier = classe / "1105 - Fiche de test"
            dossier.mkdir(parents=True)
            (dossier / "fiche.yaml").write_text(
                "\n".join(
                    (
                        'numero: "1105"',
                        'titre: "Fiche de test ?"',
                        'resume: "Résumé de test."',
                        'date_divergence: "2026"',
                        "",
                    )
                ),
                encoding="utf-8",
            )

            self.assertEqual(renomme_classe(classe, appliquer=True), 1)

            renomme = classe / "11-0 - Fiche de test"
            self.assertTrue(renomme.is_dir())
            self.assertEqual(lit_fiche(renomme)["titre"], "Fiche de test ?")

    def test_cle_numero_range_les_anciens_numeros_apres_les_nouveaux(self) -> None:
        """Un numéro hors format ne s'intercale pas : il vient après les numéros classe-rang."""
        self.assertLess(cle_numero("1-2"), cle_numero("1-10"))
        self.assertLess(cle_numero("15-123"), cle_numero("1598"))
        self.assertLess(cle_numero("7-236"), cle_numero("http"))

    def test_la_renumerotation_n_insere_pas_un_ancien_numero_dans_la_classe(self) -> None:
        """Une fiche d'une branche ancienne prend le rang max + 1, sans décaler les autres."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            classe = Path(dossier_temporaire) / "15 - XV. Test"
            fiches = (
                ("15-0 - Première", "15-0", "Première"),
                ("15-1 - Deuxième", "15-1", "Deuxième"),
                ("15-3 - Troisième", "15-3", "Troisième"),
                ("1598 - La marge commune", "1598", "La marge commune"),
                ("15-02 - Ancienne forme", "15-02", "Ancienne forme"),
            )
            for rang, (nom, numero, titre) in enumerate(fiches):
                dossier = classe / nom
                dossier.mkdir(parents=True)
                (dossier / "fiche.yaml").write_text(
                    "\n".join(
                        (
                            "schema_version: 2",
                            f'numero: "{numero}"',
                            f"slug: fiche-{rang}",
                            f"titre: {titre}",
                            'resume: "Un résumé."',
                            'date_divergence: "1598"',
                        )
                    ),
                    encoding="utf-8",
                )

            self.assertEqual(renomme_classe(classe, appliquer=True), 2)

            noms = sorted(dossier.name for dossier in classe.iterdir())
            numeros = sorted(str(lit_fiche(dossier)["numero"]) for dossier in classe.iterdir())

        self.assertEqual(
            noms,
            [
                "15-0 - Première",
                "15-1 - Deuxième",
                "15-3 - Troisième",
                "15-4 - La marge commune",
                "15-5 - Ancienne forme",
            ],
        )
        self.assertEqual(numeros, ["15-0", "15-1", "15-3", "15-4", "15-5"])

    def test_les_cartes_masquees_restent_invisibles(self) -> None:
        """Le style des cartes ne doit pas annuler leur attribut HTML hidden."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)

            styles = (sortie / "assets" / "style.css").read_text(encoding="utf-8")
            accueil = (sortie / "index.html").read_text(encoding="utf-8")

        self.assertIn("[hidden] { display:none !important; }", styles)
        self.assertIn("data-annee-divergence=", accueil)
        self.assertIn('id="frise-debut"', accueil)
        self.assertRegex(accueil, r"assets/style\.css\?v=[0-9a-f]{12}")
        self.assertRegex(accueil, r"assets/app\.js\?v=[0-9a-f]{12}")

    def test_les_jaquettes_sont_copiees_et_affichees(self) -> None:
        """Une jaquette est disponible dans la vignette et la fiche associées."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)

            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            fiche = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")

            jaquette = sortie / "assets" / "jaquettes" / "1-1.webp"
            self.assertTrue(jaquette.is_file())
            with Image.open(jaquette) as image:
                self.assertEqual(image.format, "WEBP")
                self.assertEqual(image.width, 720)
            self.assertIn('class="vedette-image"', accueil)
            self.assertIn("assets/jaquettes/1-1.webp?v=", accueil)
            self.assertIn('class="jaquette-fiche"', fiche)
            self.assertIn("../assets/jaquettes/1-1.webp?v=", fiche)

    def test_les_images_optimisees_sont_reemployees_depuis_le_cache(self) -> None:
        """Une seconde sortie ne doit pas déclencher le coûteux encodage WebP."""
        with tempfile.TemporaryDirectory() as premier_dossier, tempfile.TemporaryDirectory() as second_dossier:
            self.genere(Path(premier_dossier))
            cache = self.racine / ".uchronies-cache" / "images"
            self.assertEqual(len(list(cache.glob("*.webp"))), 1)

            with patch("uchronies.site.optimise_image_webp") as optimisation:
                self.genere(Path(second_dossier))

            optimisation.assert_not_called()
            jaquette = Path(second_dossier) / "assets" / "jaquettes" / "1-1.webp"
            with Image.open(jaquette) as image:
                self.assertEqual(image.format, "WEBP")

    def test_le_cache_d_images_peut_etre_desactive(self) -> None:
        """Le mode de diagnostic conserve le réencodage sans écrire de cache."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            genere(Path(dossier_temporaire), self.source, utiliser_cache=False)

        self.assertFalse((self.racine / ".uchronies-cache").exists())

    def test_un_webp_de_cache_invalide_est_reencode(self) -> None:
        """Une entrée incomplète est remplacée au lieu de produire un site cassé."""
        with tempfile.TemporaryDirectory() as premier_dossier, tempfile.TemporaryDirectory() as second_dossier:
            self.genere(Path(premier_dossier))
            cache = next((self.racine / ".uchronies-cache" / "images").glob("*.webp"))
            cache.write_bytes(b"webp tronque")

            with patch("uchronies.site.optimise_image_webp", wraps=optimise_image_webp) as optimisation:
                self.genere(Path(second_dossier))

            optimisation.assert_called_once()
            with Image.open(Path(second_dossier) / "assets" / "jaquettes" / "1-1.webp") as image:
                self.assertEqual(image.format, "WEBP")

    def test_l_intro_video_precede_la_jaquette_quand_elle_existe(self) -> None:
        """Le scénario qui porte une video-intro.mp4 la joue par-dessus sa jaquette."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            sans_intro = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")

            developpe = self.source / "01 - Antiquité" / "1-1 - Scénario développé"
            (developpe / "video-intro.webm").write_bytes(b"webm de test")
            self.genere(sortie)
            avec_intro = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")
            publiee = sortie / "assets" / "intros" / "1-1.webm"
            self.assertTrue(publiee.is_file())
            self.assertEqual(publiee.read_bytes(), b"webm de test")
            styles = (sortie / "assets" / "style.css").read_text(encoding="utf-8")
            autre_fiche = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")

        self.assertNotIn("jaquette-intro", sans_intro)
        self.assertNotIn("jaquette-intro", autre_fiche)
        self.assertRegex(
            avec_intro,
            r'<video class="jaquette-intro" src="\.\./assets/intros/1-1\.webm\?v=[0-9a-f]{12}"',
        )
        self.assertIn('<div class="jaquette-cadre">', avec_intro)
        self.assertIn('.jaquette-intro[data-etat="joue"]', styles)

    def test_l_intro_video_disparait_du_site_quand_sa_source_est_retiree(self) -> None:
        """Retirer la vidéo du dossier la retire aussi de la sortie déjà générée.

        Ce cas emploie le format MP4, encore accepté à côté du WebM du corpus.
        """
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            intro = self.source / "01 - Antiquité" / "1-1 - Scénario développé" / "video-intro.mp4"
            intro.write_bytes(b"mp4 de test")
            self.genere(sortie)
            self.assertTrue((sortie / "assets" / "intros" / "1-1.mp4").is_file())

            intro.unlink()
            self.genere(sortie)

            self.assertFalse((sortie / "assets" / "intros" / "1-1.mp4").is_file())
            fiche = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")

        self.assertNotIn("jaquette-intro", fiche)

    def test_les_pages_contiennent_des_metadonnees_de_partage(self) -> None:
        """Les aperçus sociaux exposent titre, résumé, URL et jaquette."""
        site = url_site()
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)

            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            fiche = (sortie / "scenarios" / "1-1.html").read_text(encoding="utf-8")
            premisse = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")

        self.assertIn(f'href="{site}/"', accueil)
        self.assertIn(f'property="og:image" content="{site}/assets/jaquettes/', accueil)
        self.assertIn(f'content="{site}/scenarios/1-1.html"', fiche)
        self.assertIn(
            f'property="og:image" content="{site}/assets/jaquettes/1-1.webp"',
            fiche,
        )
        self.assertNotIn('property="og:image"', premisse)
        self.assertIn('href="https://gitlab.com/aubustou-group/uchronies"', accueil)

    def test_les_lieux_de_divergence_sont_valides_et_affiches(self) -> None:
        """Les coordonnées de fiche alimentent des liens de carte dans la page."""
        uchronie = next(item for item in charge_uchronies(self.source) if item.identifiant == "1-0")
        self.assertEqual(uchronie.lieux_divergence[0].nom, "Alésia")
        self.assertAlmostEqual(uchronie.lieux_divergence[0].latitude, 47.5373)

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            fiche = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")

        self.assertIn(">Lieu</span>", fiche)
        self.assertIn("Alésia", fiche)
        self.assertIn("openstreetmap.org/?mlat=47.537300", fiche)

    def test_les_personnages_sont_valides_et_affiches(self) -> None:
        """Les slugs d'une fiche sont résolus, et la ligne de faits mène aux pages locales."""
        uchronie = next(item for item in charge_uchronies(self.source) if item.identifiant == "1-0")
        self.assertEqual([personnage.nom for personnage in uchronie.personnages], ["Vercingétorix", "Jules César"])
        self.assertEqual(uchronie.personnages_libres, ["Un légat anonyme"])
        self.assertEqual(
            charge_personnages(self.source)["vercingetorix"].wikipedia,
            "https://fr.wikipedia.org/wiki/Vercingétorix",
        )

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            fiche = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")

        self.assertIn(">Personnages</span>", fiche)
        self.assertIn('class="personnage-lien" href="../personnages/vercingetorix.html">Vercingétorix</a>', fiche)
        self.assertIn('class="personnage-lien" href="../personnages/jules-cesar.html">Jules César</a>', fiche)
        self.assertIn("Un légat anonyme", fiche)
        self.assertNotIn("fr.wikipedia.org", fiche)

    def test_une_fiche_refuse_un_personnage_inconnu(self) -> None:
        """Une faute de frappe dans un slug ne peut plus dégrader silencieusement le rendu."""
        fiche = self.source / "01 - Antiquité" / "1-0 - Prémisse" / "fiche.yaml"
        fiche.write_text(
            fiche.read_text(encoding="utf-8").replace('"vercingetorix"', '"vercingetorics"'),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "personnage inconnu : vercingetorics"):
            charge_uchronies(self.source)

    def test_les_entites_sont_validees_liees_et_indexees(self) -> None:
        """Une organisation documentée se résout par slug et reçoit sa page."""
        uchronie = next(item for item in charge_uchronies(self.source) if item.identifiant == "1-0")
        self.assertEqual([entite.nom for entite in uchronie.organisations], ["Sénat romain"])
        self.assertEqual([entite.nom for entite in uchronie.lieux_cites], ["Alésia"])
        self.assertEqual(uchronie.organisations_libres, ["Cohorte municipale"])
        self.assertEqual(charge_entites(self.source)["senat-romain"].wikidata, "Q610738")

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            fiche = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")
            page = (sortie / "entites" / "senat-romain.html").read_text(encoding="utf-8")
            index = (sortie / "entites.html").read_text(encoding="utf-8")

        self.assertIn('class="entite-lien" href="../entites/senat-romain.html">Sénat romain</a>', fiche)
        self.assertIn('class="entite-lien" href="../entites/alesia.html">Alésia</a>', fiche)
        self.assertIn("Cohorte municipale", fiche)
        self.assertIn("Assemblée politique de la République romaine", page)
        self.assertIn('href="../scenarios/1-0.html"', page)
        self.assertIn('href="entites/senat-romain.html"', index)
        self.assertIn('data-ordre-entites="apparitions" aria-pressed="false"', index)

    def test_une_organisation_inconnue_est_refusee(self) -> None:
        """Un slug erroné ne peut pas dégrader une fiche en texte non lié."""
        fiche = self.source / "01 - Antiquité" / "1-0 - Prémisse" / "fiche.yaml"
        fiche.write_text(
            fiche.read_text(encoding="utf-8").replace('"senat-romain"', '"senat-romains"'),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "entité inconnue : senat-romains"):
            charge_uchronies(self.source)

    def test_une_organisation_libre_recurrente_est_refusee(self) -> None:
        """Le texte libre est une exception locale, comme pour les figurants."""
        autre = self.source / "01 - Antiquité" / "1-1 - Second"
        autre.mkdir(parents=True)
        modele = (self.source / "01 - Antiquité" / "1-0 - Prémisse" / "fiche.yaml").read_text(encoding="utf-8")
        (autre / "fiche.yaml").write_text(
            modele.replace('"1-0"', '"1-1"').replace("premisse-de-test", "second-test"),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "Cohorte municipale revient dans 2 scénarios"):
            verifie_entites(charge_uchronies(self.source), charge_entites(self.source))

    def test_le_referentiel_des_personnages_refuse_un_libelle_partage(self) -> None:
        """Un même libellé ne peut pas désigner deux fiches de personnage concurrentes."""
        double = self.racine / "personnages" / "vercingetorix-bis"
        double.mkdir()
        (double / "fiche.yaml").write_text(
            """schema_version: 1
slug: vercingetorix-bis
nom: Vercingétorix
fictif: false
""",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "Vercingétorix.* désigne déjà"):
            charge_personnages(self.source)

    def test_l_index_range_un_personnage_a_son_nom_de_tri(self) -> None:
        """On cherche Hitler à H, pas parmi les Adolphe."""
        fiche_personnage = self.racine / "personnages" / "jules-cesar" / "fiche.yaml"
        fiche_personnage.write_text(
            fiche_personnage.read_text(encoding="utf-8") + 'nom_de_tri: "César, Jules"\n',
            encoding="utf-8",
        )

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            index = (sortie / "personnages.html").read_text(encoding="utf-8")

        self.assertIn("<h3>C</h3>", index)
        self.assertNotIn("<h3>J</h3>", index)
        self.assertLess(index.index("<h3>C</h3>"), index.index("<h3>V</h3>"))
        self.assertIn('<span class="carte-titre">Jules César</span>', index)

    def test_l_index_des_personnages_se_classe_par_nom_ou_par_apparitions(self) -> None:
        """Deux puces suffisent : la carte porte son compte, le script fait le reste."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            index = (sortie / "personnages.html").read_text(encoding="utf-8")
            script = (sortie / "assets" / "app.js").read_text(encoding="utf-8")

        self.assertIn('data-ordre-personnages="alphabetique" aria-pressed="true"', index)
        self.assertIn('data-ordre-personnages="apparitions" aria-pressed="false"', index)
        self.assertIn('data-apparitions="1"', index)
        self.assertIn('<span class="etat">1 scénario</span>', index)
        self.assertIn("classList.toggle('ordre-apparitions'", script)
        self.assertIn("dataset.apparitions", script)

    def test_la_qualite_d_un_personnage_reste_une_ligne(self) -> None:
        """La qualité s'affiche sous le nom : au-delà de cent caractères, c'est une notice."""
        fiche_personnage = self.racine / "personnages" / "jules-cesar" / "fiche.yaml"
        fiche_personnage.write_text(
            fiche_personnage.read_text(encoding="utf-8") + f'qualite: "{"Général romain, " * 10}"\n',
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "qualite"):
            charge_personnages(self.source)

    def test_le_referentiel_des_personnages_refuse_un_slug_deplace(self) -> None:
        """Le slug déclaré doit rester celui du dossier, sinon les liens du site cassent."""
        fiche = self.racine / "personnages" / "jules-cesar" / "fiche.yaml"
        fiche.write_text(fiche.read_text(encoding="utf-8").replace("slug: jules-cesar", "slug: cesar"), "utf-8")

        with self.assertRaisesRegex(ValueError, "ne correspond pas au dossier"):
            charge_personnages(self.source)

    def test_un_personnage_recurrent_ne_peut_pas_rester_en_texte_libre(self) -> None:
        """Un figurant cité par deux scénarios doit recevoir sa propre fiche."""
        autre = self.source / "01 - Antiquité" / "1-1 - Second"
        autre.mkdir(parents=True)
        modele = (self.source / "01 - Antiquité" / "1-0 - Prémisse" / "fiche.yaml").read_text(encoding="utf-8")
        (autre / "fiche.yaml").write_text(
            modele.replace('"1-0"', '"1-1"').replace("premisse-de-test", "second-test"),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "Un légat anonyme revient dans 2 scénarios"):
            verifie_personnages(charge_uchronies(self.source), charge_personnages(self.source))

    def test_un_personnage_documente_ne_peut_pas_etre_cite_en_texte_libre(self) -> None:
        """Le texte libre ne doit pas doubler une fiche existante."""
        fiche = self.source / "01 - Antiquité" / "1-0 - Prémisse" / "fiche.yaml"
        fiche.write_text(
            fiche.read_text(encoding="utf-8").replace('"Un légat anonyme"', '"Vercingétorix l’Arverne"'),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "doit être cité par son slug vercingetorix"):
            verifie_personnages(charge_uchronies(self.source), charge_personnages(self.source))

    def test_chaque_personnage_historique_recoit_sa_page_et_son_index(self) -> None:
        """Une page par personnage historique liste ses apparitions ; l'index y mène."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            page = (sortie / "personnages" / "vercingetorix.html").read_text(encoding="utf-8")
            index = (sortie / "personnages.html").read_text(encoding="utf-8")

        self.assertIn("<h1>Vercingétorix</h1>", page)
        self.assertIn("Chef arverne", page)
        self.assertIn(">Naissance</span> 82 av. J.-C.", page)
        self.assertIn(">Mort</span> 46 av. J.-C.", page)
        self.assertIn(">Aussi appelé</span> Vercingétorix l’Arverne", page)
        self.assertIn('href="https://fr.wikipedia.org/wiki/Vercingétorix"', page)
        self.assertIn('href="https://www.wikidata.org/wiki/Q133386"', page)
        self.assertIn('rel="noopener noreferrer"', page)
        self.assertIn('href="../scenarios/1-0.html"', page)
        self.assertIn("<h2>Le recours gaulois du corpus.</h2>", page.replace("<p>", "<h2>").replace("</p>", "</h2>"))
        self.assertIn('href="personnages/vercingetorix.html"', index)
        self.assertIn('data-libelle="personnage(s)"', index)
        self.assertIn("<h3>V</h3>", index)

    def test_le_site_ne_publie_pas_le_fictif_isole_et_garde_le_fictif_recurrent(self) -> None:
        """Une fiche fictive locale n'est pas publiée : son scénario la cite sous son seul nom."""
        fictif = self.racine / "personnages" / "figurant-fictif"
        fictif.mkdir()
        (fictif / "fiche.yaml").write_text(
            """schema_version: 1
slug: figurant-fictif
nom: Figurant fictif
fictif: true
""",
            encoding="utf-8",
        )
        fiche = self.source / "01 - Antiquité" / "1-0 - Prémisse" / "fiche.yaml"
        fiche.write_text(
            fiche.read_text(encoding="utf-8").replace('"jules-cesar"', '"jules-cesar", "figurant-fictif"'),
            encoding="utf-8",
        )

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            index = (sortie / "personnages.html").read_text(encoding="utf-8")
            page = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")

            self.assertNotIn("Figurant fictif", index)
            self.assertFalse((sortie / "personnages" / "figurant-fictif.html").exists())
            self.assertNotIn("personnages/figurant-fictif.html", page)
            self.assertIn('<span class="fait-cle">Personnages</span>', page)
            self.assertIn("· Figurant fictif ·", page)

            autre = self.source / "01 - Antiquité" / "1-2 - Second scénario"
            autre.mkdir()
            (autre / "fiche.yaml").write_text(
                fiche.read_text(encoding="utf-8")
                .replace('"1-0"', '"1-2"')
                .replace("premisse-de-test", "second-scenario")
                .replace('"personnages_libres": ["Un légat anonyme"]', '"personnages_libres": []')
                .replace('"organisations_libres": ["Cohorte municipale"]', '"organisations_libres": []'),
                encoding="utf-8",
            )
            self.genere(sortie)
            index = (sortie / "personnages.html").read_text(encoding="utf-8")

            page = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")
            publiee = (sortie / "personnages" / "figurant-fictif.html").exists()

        self.assertIn('href="personnages/figurant-fictif.html"', index)
        self.assertIn("2 scénarios", index)
        # Le second scénario lui vaut sa page : la fiche du premier la lie de nouveau.
        self.assertTrue(publiee)
        self.assertIn('href="../personnages/figurant-fictif.html">Figurant fictif</a>', page)

    def test_une_figure_rassemble_les_scenarios_de_ses_decalques(self) -> None:
        """`inspire_de` est directionnel, mais la figure d'origine montre sa descendance."""
        decalque = self.racine / "personnages" / "vercingetorix-de-mars"
        decalque.mkdir()
        (decalque / "fiche.yaml").write_text(
            """schema_version: 1
slug: vercingetorix-de-mars
nom: Vercingétorix de Mars
fictif: true
inspire_de: vercingetorix
""",
            encoding="utf-8",
        )
        fiche = self.source / "01 - Antiquité" / "1-0 - Prémisse" / "fiche.yaml"
        fiche.write_text(
            fiche.read_text(encoding="utf-8").replace('"jules-cesar"', '"jules-cesar", "vercingetorix-de-mars"'),
            encoding="utf-8",
        )

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            figure = (sortie / "personnages" / "vercingetorix.html").read_text(encoding="utf-8")
            page_decalque = (sortie / "personnages" / "vercingetorix-de-mars.html").read_text(encoding="utf-8")
            index = (sortie / "personnages.html").read_text(encoding="utf-8")

        self.assertIn("<h2>Incarnations</h2>", figure)
        self.assertIn("1 personnage · 1 scénario", figure)
        self.assertIn('href="../personnages/vercingetorix-de-mars.html">Vercingétorix de Mars</a>', figure)
        self.assertIn('<span class="carte-role">Vercingétorix de Mars</span>', figure)
        self.assertIn('href="personnages/vercingetorix-de-mars.html"', index)
        # Les deux se partagent l'unique scénario : la portée le compte une fois.
        self.assertIn('data-apparitions="1"', index)
        self.assertNotIn('data-apparitions="2"', index)
        self.assertIn('>D’après</span> <a class="personnage-lien"', page_decalque)
        self.assertNotIn("<h2>Incarnations</h2>", page_decalque)

    def test_la_notice_d_un_personnage_ne_produit_pas_un_second_titre(self) -> None:
        """Le titre de `notice.md` est rendu sous le nom du personnage, pas à sa place."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            page = (sortie / "personnages" / "vercingetorix.html").read_text(encoding="utf-8")

        self.assertEqual(page.count("<h1>"), 1)
        self.assertIn(">Vercingétorix</h2>", page)

    def _depose_portrait(self, slug: str = "vercingetorix", nom: str = "portrait.jpg") -> None:
        """Dépose un portrait source dans le dossier d'un personnage."""
        Image.new("RGB", (900, 1200), "#3a3a3a").save(self.racine / "personnages" / slug / nom)

    def test_un_portrait_depose_est_publie_en_webp_et_affiche(self) -> None:
        """Une image déposée dans le dossier suffit : rien à déclarer dans la fiche."""
        self._depose_portrait()
        fiche_personnage = self.racine / "personnages" / "vercingetorix" / "fiche.yaml"
        fiche_personnage.write_text(
            fiche_personnage.read_text(encoding="utf-8") + 'credit_portrait: "Domaine public"\n',
            encoding="utf-8",
        )

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            publie = sortie / "assets" / "portraits" / "vercingetorix.webp"
            page = (sortie / "personnages" / "vercingetorix.html").read_text(encoding="utf-8")
            index = (sortie / "personnages.html").read_text(encoding="utf-8")

            self.assertTrue(publie.is_file())
            with Image.open(publie) as image:
                self.assertEqual(image.format, "WEBP")
                self.assertEqual(image.width, 480)

        self.assertIn('class="portrait-image" src="../assets/portraits/vercingetorix.webp?v=', page)
        self.assertIn('alt="Portrait de Vercingétorix"', page)
        self.assertIn("<figcaption", page)
        self.assertIn("Domaine public", page)
        self.assertIn("carte-personnage carte-illustree", index)
        self.assertIn('src="assets/portraits/vercingetorix.webp?v=', index)

    def test_le_texte_alternatif_d_un_portrait_elide_la_preposition(self) -> None:
        """« Portrait de Adolphe Thiers » se lit mal : la préposition s'accorde au nom."""
        self._depose_portrait("jules-cesar", "portrait.png")
        fiche_personnage = self.racine / "personnages" / "jules-cesar" / "fiche.yaml"
        fiche_personnage.write_text(
            fiche_personnage.read_text(encoding="utf-8").replace("nom: Jules César", "nom: Auguste"),
            encoding="utf-8",
        )

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            page = (sortie / "personnages" / "jules-cesar.html").read_text(encoding="utf-8")

        self.assertIn('alt="Portrait d’Auguste"', page)

    def test_le_portrait_d_un_fictif_isole_n_est_pas_publie(self) -> None:
        """Une fiche que le site ne publie pas n'expose pas non plus son image."""
        fictif = self.racine / "personnages" / "figurant-fictif"
        fictif.mkdir()
        (fictif / "fiche.yaml").write_text(
            """schema_version: 1
slug: figurant-fictif
nom: Figurant fictif
fictif: true
""",
            encoding="utf-8",
        )
        self._depose_portrait("figurant-fictif")
        fiche = self.source / "01 - Antiquité" / "1-0 - Prémisse" / "fiche.yaml"
        fiche.write_text(
            fiche.read_text(encoding="utf-8").replace('"jules-cesar"', '"jules-cesar", "figurant-fictif"'),
            encoding="utf-8",
        )

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)

            self.assertFalse((sortie / "assets" / "portraits" / "figurant-fictif.webp").exists())

    def test_un_personnage_sans_portrait_garde_une_carte_sans_visuel(self) -> None:
        """L'index reste homogène quand un personnage n'a pas encore d'image."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            index = (sortie / "personnages.html").read_text(encoding="utf-8")
            page = (sortie / "personnages" / "jules-cesar.html").read_text(encoding="utf-8")

        self.assertNotIn("carte-illustree", index)
        self.assertNotIn("portrait-image", page)
        self.assertFalse((sortie / "assets" / "portraits" / "jules-cesar.webp").is_file())

    def test_un_portrait_retire_est_nettoye(self) -> None:
        """La source supprimée, l'image publiée disparaît à la génération suivante."""
        self._depose_portrait()

        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            self.assertTrue((sortie / "assets" / "portraits" / "vercingetorix.webp").is_file())

            (self.racine / "personnages" / "vercingetorix" / "portrait.jpg").unlink()
            self.genere(sortie)

            self.assertFalse((sortie / "assets" / "portraits" / "vercingetorix.webp").is_file())

    def test_un_credit_de_portrait_sans_image_est_refuse(self) -> None:
        """Un crédit orphelin signale une image oubliée, pas une fiche valide."""
        fiche_personnage = self.racine / "personnages" / "jules-cesar" / "fiche.yaml"
        fiche_personnage.write_text(
            fiche_personnage.read_text(encoding="utf-8") + 'credit_portrait: "Domaine public"\n',
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "credit_portrait est renseigné"):
            charge_personnages(self.source)

    def test_le_referentiel_refuse_deux_fiches_sur_le_meme_article(self) -> None:
        """Un même article Wikipédia ne peut pas adosser deux personnages distincts."""
        double = self.racine / "personnages" / "vercingetorix-le-jeune"
        double.mkdir()
        (double / "fiche.yaml").write_text(
            """schema_version: 1
slug: vercingetorix-le-jeune
nom: Vercingétorix le Jeune
fictif: false
liens:
  wikipedia: https://fr.wikipedia.org/wiki/Vercingétorix
""",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "renvoie déjà à"):
            charge_personnages(self.source)

    def test_la_navigation_expose_l_index_des_personnages(self) -> None:
        """L'index est joignable depuis la racine comme depuis une page de scénario."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            fiche = (sortie / "scenarios" / "1-0.html").read_text(encoding="utf-8")

        self.assertIn('<a href="personnages.html">Personnages</a>', accueil)
        self.assertIn('<a href="../personnages.html">Personnages</a>', fiche)

    def test_les_pages_de_personnages_retirees_sont_nettoyees(self) -> None:
        """Une fiche de personnage supprimée ne laisse pas sa page derrière elle."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            self.assertTrue((sortie / "personnages" / "jules-cesar.html").is_file())

            fiche = self.source / "01 - Antiquité" / "1-0 - Prémisse" / "fiche.yaml"
            fiche.write_text(
                fiche.read_text(encoding="utf-8").replace(', "jules-cesar"', ""),
                encoding="utf-8",
            )
            shutil.rmtree(self.racine / "personnages" / "jules-cesar")
            self.genere(sortie)

            self.assertFalse((sortie / "personnages" / "jules-cesar.html").is_file())

    def test_le_catalogue_peut_etre_filtre_par_personnage(self) -> None:
        """Les personnages de fiche alimentent une saisie avec suggestions et le filtre client."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            script = (sortie / "assets" / "app.js").read_text(encoding="utf-8")

        self.assertIn('for="personnage"', accueil)
        self.assertIn('id="personnage" type="search" list="personnages"', accueil)
        self.assertIn('<option value="Vercingétorix"></option>', accueil)
        self.assertIn('<option value="Un légat anonyme"></option>', accueil)
        self.assertIn(
            'data-personnages="Vercingétorix | Jules César | Un légat anonyme | Vercingétorix l’Arverne"',
            accueil,
        )
        self.assertIn("const personnage=document.querySelector('#personnage');", script)
        self.assertIn("const comprendPersonnage=", script)

    def test_la_mappemonde_precede_la_frise_et_suit_ses_filtres(self) -> None:
        """Les repères géographiques sont rendus et filtrés par la période."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            script = (sortie / "assets" / "app.js").read_text(encoding="utf-8")

        self.assertIn("Carte &amp; frise des divergences", accueil)
        self.assertLess(accueil.index("scénarios géolocalisés"), accueil.index('id="frise-debut"'))
        self.assertIn('class="repere-carte"', accueil)
        self.assertIn('data-annee-divergence="-52"', accueil)
        self.assertIn("function appliqueFiltresCarte()", script)
        self.assertIn("correspondAuxFiltres(repere,repere.dataset.recherche)", script)

    def test_la_carte_est_une_integration_openstreetmap(self) -> None:
        """La carte vient de Leaflet et des tuiles OpenStreetMap, sans fond dessiné."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            sortie = Path(dossier_temporaire)
            self.genere(sortie)
            accueil = (sortie / "index.html").read_text(encoding="utf-8")
            script = (sortie / "assets" / "app.js").read_text(encoding="utf-8")

        self.assertIn(f"https://unpkg.com/leaflet@{VERSION_LEAFLET}/dist/leaflet.js", accueil)
        self.assertIn(EMPREINTES_LEAFLET["leaflet.js"], accueil)
        self.assertIn(EMPREINTES_LEAFLET["leaflet.css"], accueil)
        self.assertIn('id="carte-divergences"', accueil)
        self.assertIn('data-latitude="47.537300" data-longitude="4.499600"', accueil)
        self.assertNotIn("fond-mappemonde", accueil)
        self.assertIn("https://tile.openstreetmap.org/{z}/{x}/{y}.png", script)

    def test_la_validation_rejette_les_champs_hors_schema(self) -> None:
        """La vérification CI refuse une fiche non conforme au schéma."""
        metadata = {
            "schema_version": 2,
            "numero": "999",
            "slug": "fiche-de-test",
            "titre": "Fiche de test",
            "resume": "Résumé de test.",
            "date_divergence": "2026",
            "precision_date": "annee",
            "source_idee": {"type": "originale", "auteur": "moi"},
            "publication": {"format": "premisse", "statut": "publie", "niveau_editorial": "atelier"},
            "classement": {"classe": "I", "echelle": "interplanetaire"},
            "relations": {"variantes": [], "scenarios_apparentes": []},
            "champ_inconnu": "interdit",
        }
        with self.assertRaises(ValueError) as contexte:
            verifie_fiche(metadata, Path("fiche.yaml"))
        self.assertIn("champ non autorisé : champ_inconnu", str(contexte.exception))
        self.assertIn("classement.echelle: valeur non autorisée", str(contexte.exception))

    def test_la_validation_rejette_un_vocabulaire_editorial_inconnu(self) -> None:
        """Les catégories de filtre restent limitées au vocabulaire documenté."""
        metadata = {
            "schema_version": 2,
            "numero": "999",
            "slug": "fiche-de-test",
            "titre": "Fiche de test",
            "resume": "Résumé de test.",
            "date_divergence": "2026",
            "precision_date": "annee",
            "source_idee": {"type": "originale", "auteur": "moi"},
            "publication": {"format": "premisse", "statut": "publie", "niveau_editorial": "atelier"},
            "classement": {"classe": "I", "echelle": "interplanetaire"},
            "relations": {"variantes": [], "scenarios_apparentes": []},
        }

        with self.assertRaisesRegex(ValueError, "classement.echelle"):
            verifie_fiche(metadata, Path("fiche.yaml"))

    def test_la_validation_limite_le_resume_a_400_caracteres(self) -> None:
        """Le résumé reste assez court pour les aperçus du site."""
        metadata = {
            "schema_version": 2,
            "numero": "999",
            "slug": "fiche-de-test",
            "titre": "Fiche de test",
            "resume": "x" * 401,
            "date_divergence": "2026",
            "precision_date": "annee",
            "source_idee": {"type": "originale", "auteur": "moi"},
            "publication": {"format": "premisse", "statut": "publie", "niveau_editorial": "atelier"},
            "classement": {"classe": "I"},
            "relations": {"variantes": [], "scenarios_apparentes": []},
        }

        with self.assertRaisesRegex(ValueError, "resume: texte trop long"):
            verifie_fiche(metadata, Path("fiche.yaml"))

    def test_la_validation_rejette_un_support_d_inspiration_inconnu(self) -> None:
        """Le type de média d'une inspiration reste dans le vocabulaire documenté."""
        metadata = {
            "schema_version": 2,
            "numero": "999",
            "slug": "fiche-de-test",
            "titre": "Fiche de test",
            "resume": "Résumé de test.",
            "date_divergence": "2026",
            "precision_date": "annee",
            "source_idee": {"type": "inspiration", "oeuvre": "Test", "support": "podcast"},
            "publication": {"format": "premisse", "statut": "a_developper", "niveau_editorial": "atelier"},
            "classement": {"classe": "I"},
            "relations": {"variantes": [], "scenarios_apparentes": []},
        }

        with self.assertRaisesRegex(ValueError, "source_idee.support: valeur non autorisée"):
            verifie_fiche(metadata, Path("fiche.yaml"))

    def test_les_relations_rejettent_les_references_invalides(self) -> None:
        """Les règles inter-fiches restent couvertes hors du corpus réel."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            racine = Path(dossier_temporaire)
            fiche_alpha = racine / "alpha" / "fiche.yaml"
            fiche_beta = racine / "beta" / "fiche.yaml"
            fiche_alpha.parent.mkdir()
            fiche_beta.parent.mkdir()

            def metadata(slug: str, apparentes: list[str] | None = None) -> dict[str, object]:
                return {
                    "slug": slug,
                    "publication": {"statut": "publie"},
                    "relations": {"variantes": [], "scenarios_apparentes": apparentes or []},
                }

            alpha = metadata("alpha", ["beta"])
            beta = metadata("beta", ["alpha"])
            fiches = [(fiche_alpha, alpha), (fiche_beta, beta)]
            self.assertIsNone(verifie_relations(fiches))

            with self.assertRaisesRegex(ValueError, "slug inconnu"):
                verifie_relations([(fiche_alpha, metadata("alpha", ["inconnu"]))])
            self.assertIsNone(verifie_relations([(fiche_alpha, metadata("alpha", ["beta"]))], {"beta"}))
            with self.assertRaisesRegex(ValueError, "auto-référencer"):
                verifie_relations([(fiche_alpha, metadata("alpha", ["alpha"]))])
            with self.assertRaisesRegex(ValueError, "réciproque"):
                verifie_relations([(fiche_alpha, metadata("alpha", ["beta"])), (fiche_beta, metadata("beta"))])
            with self.assertRaisesRegex(ValueError, "Slug dupliqué"):
                verifie_relations([(fiche_alpha, metadata("alpha")), (fiche_beta, metadata("alpha"))])

            (fiche_alpha.parent / "scenario.md").write_text("# Scénario", encoding="utf-8")
            alpha_developper = metadata("alpha")
            alpha_developper["publication"] = {"statut": "a_developper"}
            with self.assertRaisesRegex(ValueError, "scénario développé"):
                verifie_relations([(fiche_alpha, alpha_developper)])

    def test_les_numeros_de_fiches_sont_uniques(self) -> None:
        """Un même numéro ne peut désigner deux scénarios distincts."""
        fiche_alpha = Path("alpha/fiche.yaml")
        fiche_beta = Path("beta/fiche.yaml")
        self.assertIsNone(verifie_numeros_uniques([(fiche_alpha, {"numero": "1-0"}), (fiche_beta, {"numero": "1-1"})]))
        with self.assertRaisesRegex(ValueError, "Numéro dupliqué '1-0'"):
            verifie_numeros_uniques([(fiche_alpha, {"numero": "1-0"}), (fiche_beta, {"numero": "1-0"})])
        fiche_autre_classe = Path("autre-classe/gamma/fiche.yaml")
        with self.assertRaisesRegex(ValueError, "Numéro dupliqué '1-0'"):
            verifie_numeros_uniques([(fiche_alpha, {"numero": "1-0"}), (fiche_autre_classe, {"numero": "1-0"})])

    def test_le_classement_suit_le_dossier_et_le_numero(self) -> None:
        """Une fiche déplacée doit déclarer la classe, la période et le préfixe de son dossier."""
        fiche = Path("scenarios/05 - V. Test/5-0 - Test/fiche.yaml")
        metadata: dict[str, object] = {
            "numero": "5-0",
            "classement": {"classe": "V", "periode": "Test"},
        }

        self.assertIsNone(verifie_classement_dossiers([(fiche, metadata)]))

        metadata["numero"] = "4-0"
        with self.assertRaisesRegex(ValueError, "ne correspond pas à la classe 05"):
            verifie_classement_dossiers([(fiche, metadata)])

        metadata["numero"] = "500"
        with self.assertRaisesRegex(ValueError, "doit s'écrire <classe>-<rang>, sans zéro de tête"):
            verifie_classement_dossiers([(fiche, metadata)])

        metadata["numero"] = "05-0"
        with self.assertRaisesRegex(ValueError, "sans zéro de tête"):
            verifie_classement_dossiers([(fiche, metadata)])

        metadata["numero"] = "5-1"
        with self.assertRaisesRegex(ValueError, "ne commence pas par le numéro"):
            verifie_classement_dossiers([(fiche, metadata)])

        metadata["numero"] = "5-0"
        metadata["classement"] = {"classe": "IV", "periode": "Autre période"}
        with self.assertRaisesRegex(ValueError, "classement.classe doit valoir 'V'"):
            verifie_classement_dossiers([(fiche, metadata)])

    def test_le_readme_documente_tout_le_schema_des_fiches(self) -> None:
        """Le contrat et sa description en français ne peuvent pas diverger en silence."""
        contrat = json.loads((RACINE_DEPOT / "schemas" / "fiche.schema.json").read_text(encoding="utf-8"))
        readme = (RACINE_DEPOT / "README.md").read_text(encoding="utf-8")

        champs: set[str] = set()
        valeurs: set[str] = set()

        def collecte(bloc: dict[str, object]) -> None:
            for nom, propriete in bloc.get("properties", {}).items():
                champs.add(nom)
                if not isinstance(propriete, dict):
                    continue
                enumeration = propriete.get("enum") or propriete.get("items", {}).get("enum")
                if enumeration:
                    valeurs.update(str(valeur) for valeur in enumeration)

        collecte(contrat)
        for definition in contrat["$defs"].values():
            collecte(definition)

        non_documentes = sorted(nom for nom in champs if f"`{nom}`" not in readme)
        vocabulaire_absent = sorted(valeur for valeur in valeurs if f"`{valeur}`" not in readme)

        self.assertEqual(non_documentes, [], "champs du schéma absents du README")
        self.assertEqual(vocabulaire_absent, [], "valeurs de vocabulaire fermé absentes du README")

    def test_les_schemas_embarques_restent_identiques_aux_contrats_du_corpus(self) -> None:
        """Une roue installée embarque les mêmes contrats que le dépôt."""
        for nom in (
            "fiche.schema.json",
            "motifs.schema.json",
            "personnage.schema.json",
            "entite.schema.json",
            "vignettes.schema.json",
        ):
            contrat = (RACINE_DEPOT / "schemas" / nom).read_text(encoding="utf-8")
            embarque = resources.files("uchronies").joinpath("schemas", nom).read_text(encoding="utf-8")
            self.assertEqual(embarque, contrat)


class TestFormatDesFiches(unittest.TestCase):
    """Le corpus est écrit en YAML bloc : l'écrivain le produit, le vérificateur l'exige."""

    PROSE = "Une prémisse assez longue pour dépasser la limite au-delà de laquelle la prose est repliée en bloc."

    def test_l_ecrivain_replie_la_prose_et_garde_les_valeurs(self) -> None:
        """La prose longue sort en `>-`, les valeurs courtes restent en ligne, et tout se relit à l'identique."""
        metadata = {
            "schema_version": 2,
            "numero": "176",
            "titre": "Zénobie",
            "resume": self.PROSE,
            "premisse_complete": "Premier paragraphe.\n\nSecond paragraphe.",
            "relations": {"variantes": [], "scenarios_apparentes": []},
        }
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            dossier = Path(dossier_temporaire)
            ecrit_fiche(dossier, metadata)
            contenu = (dossier / "fiche.yaml").read_bytes()
            relu = lit_fiche(dossier)

        texte = contenu.decode("utf-8")
        self.assertTrue(texte.startswith("schema_version: 2\nnumero: '176'\ntitre: Zénobie\nresume: >-\n"), texte)
        self.assertIn("premisse_complete: >-\n", texte)
        self.assertNotIn(b"\r\n", contenu)
        self.assertEqual(relu, metadata)

    def test_une_source_d_inspiration_n_est_pas_une_fiche_orpheline(self) -> None:
        """Une fiche visée par `inspire_de` est employée même si aucun scénario ne la cite directement."""
        from io import StringIO
        from types import SimpleNamespace

        from uchronies.site import Personnage

        source = Personnage(slug="source", nom="Source", fictif=False)
        decalque = Personnage(slug="decalque", nom="Décalque", fictif=True, inspire_de="source")
        uchronie = SimpleNamespace(slug_editorial="premisse", personnages=[decalque], personnages_libres=[])
        with patch("sys.stdout", new_callable=StringIO) as sortie:
            verifie_personnages([uchronie], {"source": source, "decalque": decalque})

        self.assertEqual(sortie.getvalue(), "")

    def test_le_verificateur_refuse_une_fiche_serialisee_en_json(self) -> None:
        """Une fiche en accolades passe `yaml.safe_load` mais pas la revue : elle doit être refusée."""
        with tempfile.TemporaryDirectory() as dossier_temporaire:
            fiche = Path(dossier_temporaire) / "fiche.yaml"
            fiche.write_text('{\n  "schema_version": 2,\n  "numero": "176"\n}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "YAML bloc"):
                verifie_style_fiche(fiche)
            fiche.write_text("schema_version: 2\nnumero: '176'\n", encoding="utf-8")
            verifie_style_fiche(fiche)

    def test_le_rapport_des_lieux_manquants_ignore_les_fiches_geolocalisees(self) -> None:
        """Seules les fiches sans `lieux_divergence` renseigné sont listées."""
        fiches = [
            (Path("a/fiche.yaml"), {"lieux_divergence": [{"nom": "Paris", "latitude": 48.85, "longitude": 2.35}]}),
            (Path("b/fiche.yaml"), {"lieux_divergence": []}),
            (Path("c/fiche.yaml"), {}),
        ]

        self.assertEqual(fiches_sans_lieux(fiches), [Path("b/fiche.yaml"), Path("c/fiche.yaml")])


if __name__ == "__main__":
    unittest.main()
