"""Tests unitaires des briques déterministes : aucune ne dépend du modèle."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from atelier.banc import compare
from atelier.cli import trouve_reference
from atelier.client import Client, ErreurServeur, hote_autorise
from atelier.config import Config, ConfigModele, charge_config
from atelier.documents import Document, Segment, charge_document, segmente
from atelier.domaine import charge_domaine
from atelier.extraction import Atelier, Mesures, lit_json, nom_dossier
from atelier.journal import Journal
from atelier.schemas import DOSSIER_SCHEMAS, erreurs, schema_extraction, schema_resultat
from atelier.verification import (
    annees_citees,
    coupures_de_phrase,
    date_attestee,
    localise,
    precision_attestee,
    precision_de,
)

DEMO = Path(__file__).resolve().parents[1] / "demo" / "valmy-1792.md"
REFERENCES = Path(__file__).resolve().parents[1] / "references"
CORPUS = Path(__file__).resolve().parents[2] / "scenarios_par_classe"


@pytest.fixture
def domaine():
    return charge_domaine("uchronies")


def test_segments_couvrent_le_texte_avec_positions_exactes():
    document = charge_document(DEMO)
    segments = segmente(document, maximum=300)
    assert len(segments) > 2
    for s in segments:
        assert document.texte[s.debut : s.fin] == s.texte
        assert len(s.texte) <= 300
    assert [s.index for s in segments] == list(range(len(segments)))
    # Les segments se suivent sans se chevaucher.
    assert all(a.fin <= b.debut for a, b in zip(segments, segments[1:], strict=False))
    assert segments[-1].titre == "La retraite de Valmy › Les conséquences"


def test_le_segment_annonce_le_chapitre_et_pas_seulement_le_sous_titre():
    # Le plan du corpus met le point de divergence en titre de niveau 1 ; un
    # sous-titre ne doit pas le chasser du contexte donné au modèle.
    texte = (
        "# Titre du scénario\n\n"
        "## Prologue\n\nUn paragraphe de prologue.\n\n"
        "# I. Le point de divergence\n\nCe qui bifurque.\n\n"
        "## Huit jarres\n\nUn détail du chapitre.\n\n"
        "### Plus fin encore\n\nUn paragraphe de plus.\n\n"
        "# II. La suite\n\nCe qui s'ensuit.\n"
    )
    document = Document(Path("x.md"), "0" * 64, texte)
    titres = [s.titre for s in segmente(document, maximum=40)]
    assert "I. Le point de divergence" in titres
    assert "I. Le point de divergence › Huit jarres" in titres
    assert "I. Le point de divergence › Huit jarres › Plus fin encore" in titres
    # Un nouveau chapitre remet la hiérarchie à plat.
    assert "II. La suite" in titres


def test_segmentation_deterministe_et_coupe_des_paragraphes_trop_longs():
    texte = "# T\n\n" + "Une phrase assez longue pour remplir. " * 100
    document = Document(Path("x.md"), "0" * 64, texte)
    premiers, seconds = segmente(document, 500), segmente(document, 500)
    assert premiers == seconds
    assert all(len(s.texte) <= 500 for s in premiers)
    assert "".join(s.texte for s in premiers).replace("\n", "") in texte.replace("\n", "")


def test_localise_exacte_puis_normalisee():
    texte = "Le *20 septembre*, l’armée  arrête l'avance."
    assert localise("l’armée", texte)[2] == "exacte"
    debut, fin, mode = localise("20 SEPTEMBRE, l'armée arrête", texte)
    assert mode == "normalisee"
    assert texte[debut:fin] == "20 septembre*, l’armée  arrête"
    assert localise("Danton", texte) is None


def test_compte_les_citations_a_cheval_sans_se_tromper_sur_les_abreviations():
    """Une citation qui couvre deux phrases pointe vers plus que son événement."""
    assert coupures_de_phrase("Kellermann ordonne la retraite vers Sainte-Menehould") == 0
    assert coupures_de_phrase("Kellermann ordonne la retraite. Brunswick ne poursuit pas.") == 1
    assert coupures_de_phrase("Il arrive. Il repart. Il revient.") == 2
    # Le point d'une abréviation ne termine pas une phrase.
    assert coupures_de_phrase("Varron compose De re rustica vers 37 av. J.-C. pour son épouse") == 0
    assert coupures_de_phrase("une liste de précautions, etc. Les marchands la copient") == 0
    assert coupures_de_phrase("il signe avec M. Chabrol devant témoins") == 0
    # Mais il la termine quand une phrase recommence vraiment après.
    assert coupures_de_phrase("composé vers 37 av. J.-C. L'ouvrage est adressé à Fundania") == 1
    # Typographie française : « ? » et « ! » sont précédés d'une espace.
    assert coupures_de_phrase("Qui donc a ordonné la retraite ? Kellermann l'avoue") == 1
    assert coupures_de_phrase("Le marché ouvre enfin\u00a0! Les vendeurs reviennent") == 1
    # La phrase suivante peut commencer par un guillemet ouvrant ou un chiffre.
    assert coupures_de_phrase("Il arrive en 1792. « Brunswick ne poursuit pas », écrit-il") == 1
    assert coupures_de_phrase("Le foirail s'agrandit. 8 000 bêtes y passent") == 1
    # Le guillemet fermant et la parenthèse sont séparés du point par une espace.
    assert coupures_de_phrase("« Il arrive. » Puis il part sans attendre") == 1
    assert coupures_de_phrase("le registre le dit (voir plus haut.) Puis la dispute éclate") == 1
    assert coupures_de_phrase("Il hésite… Puis il paie la vache devant témoins") == 1


def test_compte_les_annees_citees_sans_prendre_les_milliers_pour_des_dates():
    """Une citation qui donne plusieurs années pour un événement sans date perd des faits."""
    assert annees_citees("Galien arrive à Rome en 161, quitte la ville en 166, puis en 168.") == {161, 166, 168}
    assert annees_citees("il prend la ville en 1203") == {1203}
    assert annees_citees("entre 1203 et 1210, la ville change deux fois de mains") == {1203, 1210}
    assert annees_citees("le 31 juillet 1914, l'ordre part") == {1914}
    # Avant notre ère, deux chiffres suffisent, mais seulement suivis de l'abréviation.
    assert annees_citees("la colonie fondée en 43 av. J.-C.") == {43}
    assert annees_citees("il réunit 43 témoins") == set()
    # Le séparateur de milliers français n'est pas une année, espace ou espace fine.
    assert annees_citees("une armée de 1 500 hommes") == set()
    assert annees_citees("8\u202f000 bêtes passent au foirail") == set()
    assert annees_citees("page 12 du registre") == set()


def test_alerte_quand_plusieurs_annees_ne_donnent_quun_evenement_sans_date(tmp_path):
    """Le défaut que la consigne ne corrige pas, le code le signale (diagnostic § 5)."""
    phrase = "Galien arrive à Rome en 161, quitte la ville en 166, puis est rappelé en 168."
    config = Config(dossier_travail=tmp_path)
    atelier = Atelier(config, charge_domaine("uchronies"), Client(config.modele), Journal(tmp_path / "journal.jsonl"))
    segment = Segment(index=0, debut=0, fin=len(phrase), texte=phrase, titre="I. Antiquité")

    def propose(citation: str, iso: str | None) -> dict:
        return {
            "evenements": [
                {
                    "citation": citation,
                    "categorie": "evenement_historique",
                    "description": "Le séjour romain de Galien.",
                    "date": {"texte": None, "iso": iso, "precision": "inconnue" if iso is None else "annee"},
                    "entites": [],
                    "incertitude": None,
                }
            ],
            "entites": [],
            "manques": [],
        }

    mesures = Mesures()
    evenements, _, _ = atelier.verifie_segment(segment, propose(phrase, None), mesures, [])
    assert mesures.dates_ecrasees == 1
    assert any("3 années citées (161, 166, 168)" in a for a in evenements[0]["alertes"])

    # Une seule année citée, ou une date retenue, ne déclenche rien.
    mesures = Mesures()
    atelier.verifie_segment(segment, propose("Galien arrive à Rome en 161", None), mesures, [])
    atelier.verifie_segment(segment, propose(phrase, "0161"), mesures, [])
    assert mesures.dates_ecrasees == 0


def test_dates_attestees_et_precision():
    segment = "En 1794, la paix de Tours est signée."
    assert date_attestee({"texte": "En 1794", "iso": "1794", "precision": "annee"}, segment)
    assert not date_attestee({"texte": None, "iso": "1795", "precision": "annee"}, segment)
    assert date_attestee({"texte": None, "iso": None, "precision": "inconnue"}, segment)
    assert [precision_de(d) for d in ("1792", "1792-09", "1792-09-20", "-0052")] == ["annee", "mois", "jour", "annee"]


def test_precision_attestee_ne_garde_que_ce_que_le_texte_ecrit():
    """Un mois ou un jour ajouté par le modèle passe `date_attestee` (diagnostic § 5)."""
    # Les cas mesurés sur 335 : une période ou une paire d'années, rendue au jour ou au mois.
    assert precision_attestee("1761-12-31", ["1761 à 1774", "Turgot exerce l'intendance de 1761 à 1774."]) == "annee"
    assert precision_attestee("1693-10", ["1693-1694", "Les crises de 1693-1694 et de 1709."]) == "annee"
    assert precision_attestee("1761-10", [None, "À l'automne 1761, la foire reprend."]) == "annee"
    # Ce que le texte écrit, il le garde, accents et « 1er » compris.
    assert precision_attestee("1914-07-31", ["le 31 juillet 1914", "x"]) == "jour"
    assert precision_attestee("1599-11-17", ["le 17 novembre", "x"]) == "jour"
    assert precision_attestee("1792-09", [None, "En septembre 1792, l'armée recule."]) == "mois"
    assert precision_attestee("1882-08", ["août 1882", "x"]) == "mois"
    assert precision_attestee("1600-02-01", ["le 1er février 1600", "x"]) == "jour"
    assert precision_attestee("1890-03-12", ["12/03/1890", "x"]) == "jour"
    # Un « jj/mm » sans année n'atteste pas le mois : une fraction s'écrit de même.
    assert precision_attestee("1890-03", [None, "Un tiers, soit 1/3 des bêtes, part en 1890."]) == "annee"
    assert precision_attestee("1792", [None, "x"]) == "annee"
    # Le mois écrit sans le jour : on garde le mois, on retire le jour.
    assert precision_attestee("1792-09-20", ["septembre 1792", "x"]) == "mois"
    # Un autre mois que celui de la date n'atteste rien.
    assert precision_attestee("1792-10", ["septembre 1792", "x"]) == "annee"


def test_une_date_plus_fine_que_le_texte_est_ramenee_a_l_annee(tmp_path):
    phrase = "Turgot exerce réellement l'intendance de Limoges de 1761 à 1774."
    config = Config(dossier_travail=tmp_path)
    atelier = Atelier(config, charge_domaine("uchronies"), Client(config.modele), Journal(tmp_path / "journal.jsonl"))
    segment = Segment(index=0, debut=0, fin=len(phrase), texte=phrase, titre="III. Ancien Régime")
    proposition = {
        "evenements": [
            {
                "citation": phrase,
                "categorie": "evenement_historique",
                "description": "Turgot intendant de Limoges.",
                "date": {"texte": "1761 à 1774", "iso": "1761-12-31", "precision": "jour"},
                "entites": [],
                "incertitude": None,
            }
        ],
        "entites": [],
        "manques": [],
    }
    mesures = Mesures()
    evenements, _, _ = atelier.verifie_segment(segment, proposition, mesures, [])
    assert evenements[0]["date"] == {"texte": "1761 à 1774", "iso": "1761", "precision": "annee"}
    assert mesures.precisions_reduites == 1
    assert any("précision réduite : 1761-12-31 → 1761" in a for a in evenements[0]["alertes"])
    # Une seule cause, une seule alerte : la précision suit la date tronquée.
    assert not any("précision corrigée" in a for a in evenements[0]["alertes"])


def test_schema_extraction_refuse_categorie_inconnue_et_champ_en_trop(domaine):
    schema = schema_extraction(domaine)
    valide = {"evenements": [], "entites": [], "manques": []}
    assert erreurs(schema, valide) == []
    evenement = {
        "categorie": "attracteur",
        "description": "x",
        "date": {"texte": None, "iso": "1792-13", "precision": "mois"},
        "citation": "abc",
        "entites": [],
        "incertitude": None,
        "cause": "inventée",
    }
    messages = " ".join(erreurs(schema, {**valide, "evenements": [evenement]}))
    assert "attracteur" in messages and "1792-13" in messages and "cause" in messages


def test_schemas_exportes_a_jour(domaine):
    """Les schémas versionnés doivent correspondre au domaine : sinon, `atelier schemas`."""
    for nom, schema in (("extraction", schema_extraction(domaine)), ("resultat", schema_resultat(domaine))):
        fichier = DOSSIER_SCHEMAS / f"uchronies.{nom}.schema.json"
        assert json.loads(fichier.read_text(encoding="utf-8")) == schema


def test_la_reference_de_demonstration_parle_le_vocabulaire_du_domaine(domaine):
    """Un renommage de catégorie qui oublierait la référence ferait mentir le banc."""
    reference = json.loads(DEMO.with_name("valmy-1792.reference.json").read_text(encoding="utf-8"))
    categories = {e["categorie"] for e in reference["evenements"]}
    assert categories <= set(domaine.categories), categories - set(domaine.categories)


def test_trouve_une_reference_rangee_a_part(tmp_path):
    """Les documents du corpus s'appellent tous `scenario.md` : le nom ne suffit pas."""
    dossier = tmp_path / "corpus" / "179 - Varron"
    dossier.mkdir(parents=True)
    document = dossier / "scenario.md"
    document.write_text("# T\n", encoding="utf-8")
    references = tmp_path / "references"
    references.mkdir()
    rangee = references / "179.reference.json"
    rangee.write_text(json.dumps({"document": "179 - Varron/scenario.md", "evenements": []}), encoding="utf-8")
    assert trouve_reference(document, references) == rangee
    assert trouve_reference(document, None) is None
    # Une référence posée à côté du document reste prioritaire.
    voisine = document.with_name("scenario.reference.json")
    voisine.write_text(json.dumps({"evenements": []}), encoding="utf-8")
    assert trouve_reference(document, references) == voisine


def test_un_nom_court_rejoint_le_seul_nom_long_qu_il_termine():
    """« Varron » est « Marcus Terentius Varron » ; « Mazaud » peut être Léonard ou Pierre."""

    def ent(type_, nom, debut):
        return {"type": type_, "nom": nom, "provenances": [{"segment": 0, "debut": debut, "fin": debut + 5}]}

    entites = [
        ent("personnage", "Marcus Terentius Varron", 0),
        ent("personnage", "Terentius Varron", 10),
        ent("personnage", "Varron", 20),
        ent("personnage", "varron", 25),
        ent("personnage", "Léonard Mazaud", 30),
        ent("personnage", "Pierre Mazaud", 40),
        ent("personnage", "Mazaud", 50),
        ent("personnage", "Antoine Veyssière", 60),
        ent("personnage", "Antoine", 70),  # un prénom seul : peut-être un autre Antoine
        ent("lieu", "gare de Lubersac", 80),
        ent("lieu", "Lubersac", 90),  # type non désigné : une ville n'est pas sa gare
    ]
    regroupees = {e["nom"]: e for e in Atelier.regroupe_entites(entites, ("personnage",))}
    assert sorted(regroupees) == sorted(
        ["Marcus Terentius Varron", "Léonard Mazaud", "Pierre Mazaud", "Mazaud", "Antoine Veyssière", "Antoine"]
        + ["gare de Lubersac", "Lubersac"]
    )
    varron = regroupees["Marcus Terentius Varron"]
    assert varron["alias"] == ["Terentius Varron", "Varron"]
    assert [p["debut"] for p in varron["provenances"]] == [0, 10, 20, 25]
    assert all(e["alias"] == [] for nom, e in regroupees.items() if nom != "Marcus Terentius Varron")
    # Sans type désigné, seul le nom identique regroupe.
    assert len(Atelier.regroupe_entites(entites)) == 10


def test_un_regroupement_sur_un_type_inconnu_est_refuse(tmp_path):
    source = (Path(__file__).resolve().parents[1] / "atelier" / "domaines" / "uchronies.toml").read_text(
        encoding="utf-8"
    )
    domaine = tmp_path / "d.toml"
    domaine.write_text(source.replace('par_nom_de_famille = ["personnage"]', 'par_nom_de_famille = ["personne"]'))
    with pytest.raises(ValueError, match="personne"):
        charge_domaine(str(domaine))


def test_le_banc_distingue_le_rappel_du_noyau(tmp_path):
    """Le rappel d'ensemble dépend de la granularité du correcteur, celui du noyau non."""
    document = tmp_path / "x.md"
    document.write_text("# T\n\nPremier fait attendu. Second fait attendu.\n", encoding="utf-8")
    resultat = {"evenements": [{**_ev("evenement_uchronique", "Premier fait attendu", 5), "id": "E001"}]}
    reference = {
        "evenements": [
            {"citation": "Premier fait attendu", "categorie": "evenement_uchronique", "niveau": "noyau"},
            {"citation": "Second fait attendu", "categorie": "evenement_uchronique", "niveau": "complet"},
        ]
    }
    mesure = compare(resultat, document, reference)
    assert (mesure["rappel"], mesure["rappel_noyau"]) == (0.5, 1.0)


def test_le_banc_nomme_a_part_l_attendu_fondu_dans_un_autre(tmp_path):
    """Un contre un : la fusion compte en manque, mais elle n'est pas une omission."""
    document = tmp_path / "x.md"
    document.write_text("# T\n\nPremier fait attendu. Second fait attendu. Troisième fait omis.\n", encoding="utf-8")
    # Une seule citation couvre les deux premières phrases.
    citation = "Premier fait attendu. Second fait attendu."
    fusion = _ev("evenement_uchronique", citation, 5)
    fusion["provenances"][0]["fin"] = 5 + len(citation)
    resultat = {"evenements": [{**fusion, "id": "E001"}]}
    reference = {
        "evenements": [
            {"citation": c, "categorie": "evenement_uchronique", "niveau": n}
            for c, n in [
                ("Premier fait attendu", "noyau"),
                ("Second fait attendu", "noyau"),
                ("Troisième fait omis", "complet"),
            ]
        ]
    }
    mesure = compare(resultat, document, reference)
    assert mesure["rappel"] == 0.333 and mesure["rappel_noyau"] == 0.5
    assert mesure["evenements_manques"] == ["Second fait attendu", "Troisième fait omis"]
    assert mesure["evenements_fondus"] == ["Second fait attendu"]
    assert (mesure["fondus"], mesure["fondus_noyau"]) == (1, 1)


def test_le_banc_mesure_la_couverture_sans_rien_savoir_de_la_reference(tmp_path):
    """La couverture ne dépend pas de la granularité du correcteur, seulement du texte."""
    document = tmp_path / "x.md"
    premier = "Un premier paragraphe, assez long pour compter dans la couverture, que l'extraction touche ici."
    second = "Un second paragraphe, tout aussi long, que l'extraction laisse entièrement de côté dans ce test."
    document.write_text(f"# Titre\n\n{premier}\n\n{second}\n", encoding="utf-8")
    resultat = {"evenements": [{**_ev("evenement_uchronique", "Un premier paragraphe", 9), "id": "E001"}]}
    mesure = compare(resultat, document, {"evenements": []})
    assert (mesure["paragraphes"], mesure["paragraphes_couverts"], mesure["couverture"]) == (2, 1, 0.5)


def test_une_reference_partielle_ne_rend_ni_rappel_ni_precision(tmp_path):
    """Sur une référence qui ne relève que son noyau, ces deux mesures mentiraient."""
    document = tmp_path / "x.md"
    document.write_text("# T\n\nPremier fait attendu. Second fait non relevé.\n", encoding="utf-8")
    resultat = {"evenements": [{**_ev("evenement_uchronique", "Premier fait attendu", 5), "id": "E001"}]}
    reference = {
        "exhaustive": False,
        "evenements": [{"citation": "Premier fait attendu", "categorie": "evenement_uchronique", "niveau": "noyau"}],
    }
    mesure = compare(resultat, document, reference)
    assert mesure["rappel_noyau"] == 1.0
    assert mesure["rappel"] is None and mesure["precision"] is None
    assert mesure["exhaustive"] is False


@pytest.mark.skipif(not CORPUS.is_dir(), reason="corpus absent d'une installation isolée de l'atelier")
def test_les_references_du_banc_citent_le_texte_mot_pour_mot(domaine):
    """Une citation qu'on ne retrouve plus signale un texte modifié sous sa référence.

    Les brouillons non relus de `references/brouillons/` sont vérifiés aussi :
    le banc ne les lit pas, mais un brouillon dont le texte a bougé ferait
    relire des citations qui n'existent plus.
    """
    fichiers = sorted(REFERENCES.glob("*.reference.json"))
    assert fichiers
    fichiers += sorted((REFERENCES / "brouillons").glob("*.reference.json"))
    for fichier in fichiers:
        reference = json.loads(fichier.read_text(encoding="utf-8"))
        texte = charge_document(CORPUS.parent / reference["document"]).texte
        for evenement in reference["evenements"]:
            assert evenement["categorie"] in domaine.categories, (fichier.name, evenement)
            assert evenement["niveau"] in ("noyau", "complet"), (fichier.name, evenement)
            assert localise(evenement["citation"], texte), (fichier.name, evenement["citation"])


def test_lit_json_tolere_cloture_de_code():
    assert lit_json('```json\n{"a": 1}\n```') == {"a": 1}
    with pytest.raises(ValueError):
        lit_json("pas de json")


def test_souverainete_refuse_un_serveur_distant():
    assert hote_autorise("http://127.0.0.1:8000/v1", [])
    assert hote_autorise("http://192.168.1.20:8000/v1", [])
    assert hote_autorise("http://spark.local:8000/v1", ["spark.local"])
    assert not hote_autorise("https://api.example.com/v1", [])
    with pytest.raises(ErreurServeur):
        Client(ConfigModele(url="https://api.example.com/v1"))


def test_config_refuse_une_cle_dans_le_fichier(tmp_path):
    fichier = tmp_path / "atelier.toml"
    fichier.write_text('[modele]\ncle = "secret"\n')
    with pytest.raises(ValueError):
        charge_config(fichier)


def _ev(categorie, description, debut, iso=None):
    return {
        "categorie": categorie,
        "description": description,
        "date": {"texte": None, "iso": iso, "precision": precision_de(iso) if iso else "inconnue"},
        "citation": description,
        "provenances": [{"segment": 0, "debut": debut, "fin": debut + 10, "correspondance": "exacte"}],
        "entites": [],
        "incertitude": None,
        "alertes": [],
    }


def test_fusion_des_doublons_et_signalement_des_contradictions():
    mesures = Mesures()
    evenements = [
        _ev("evenement_uchronique", "Paix de Tours signée avec la Prusse", 100, "1794"),
        _ev("evenement_uchronique", "Signature de la paix de Tours avec la Prusse", 500, "1794"),
        _ev("evenement_uchronique", "Paix de Tours signée avec la Prusse", 900, "1796"),
        _ev("evenement_divergence", "Retraite de Kellermann", 50, "1792"),
    ]
    resultat = Atelier.fusionne(evenements, mesures)
    assert mesures.doublons_fusionnes == 1
    assert mesures.contradictions >= 1
    assert [e["id"] for e in resultat] == ["E001", "E002", "E003"]
    paix = next(e for e in resultat if len(e["provenances"]) == 2)
    assert any("contradiction" in a for a in paix["alertes"])


def test_chronologie_distingue_ordre_historique_et_narratif():
    evenements = Atelier.fusionne(
        [
            _ev("evenement_uchronique", "B tardif", 10, "1800"),
            _ev("evenement_historique", "A ancien", 20, "1700"),
            _ev("evenement_uchronique", "C", 30),
        ],
        Mesures(),
    )
    chrono = Atelier.chronologie(evenements)
    assert chrono["ordre_narratif"] == ["E001", "E002", "E003"]
    assert chrono["ordre_historique"] == ["E002", "E001"]
    assert chrono["non_dates"] == ["E003"]


def _pdf_minimal(lignes: list[str]) -> bytes:
    """PDF d'une page, texte ASCII en Helvetica, construit sans bibliothèque."""
    flux = "BT /F1 12 Tf 72 720 Td 14 TL " + " ".join(f"({ligne}) Tj T*" for ligne in lignes) + " ET"
    objets = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        f"<< /Length {len(flux)} >>\nstream\n{flux}\nendstream",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    corps, positions = b"%PDF-1.4\n", []
    for numero, objet in enumerate(objets, start=1):
        positions.append(len(corps))
        corps += f"{numero} 0 obj\n{objet}\nendobj\n".encode()
    xref = len(corps)
    corps += f"xref\n0 {len(objets) + 1}\n0000000000 65535 f \n".encode()
    corps += "".join(f"{p:010d} 00000 n \n" for p in positions).encode()
    corps += f"trailer\n<< /Size {len(objets) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return corps


def test_lecture_pdf_texte(tmp_path):
    pytest.importorskip("pypdf")
    chemin = tmp_path / "valmy.pdf"
    chemin.write_bytes(
        _pdf_minimal(["Le 20 septembre 1792, Kellermann ordonne la retraite.", "Brunswick ne poursuit pas."])
    )
    document = charge_document(chemin)
    assert "Kellermann ordonne la retraite" in document.texte
    assert document.pages == [0] and document.page_de(10) == 1
    assert localise("Brunswick ne poursuit pas", document.texte) is not None


def test_configuration_exemple_se_charge():
    config = charge_config(Path(__file__).resolve().parents[1] / "atelier.toml.exemple")
    assert config.modele.nom == "nemotron-3.5-super-vl"
    assert config.modele.chat_template_kwargs == {"enable_thinking": False}
    assert not config.modele.autoriser_distant


def test_nom_dossier_prend_le_dossier_parent_d_un_scenario(tmp_path):
    empreinte = "0123456789abcdef"
    scenario = tmp_path / "179 - Varron démontre les contagions invisibles" / "scenario.md"
    assert nom_dossier(scenario, empreinte) == "179-varron-demontre-les-contagions-invisibles-scenario-0123456789ab"
    variante = tmp_path / "335 - Henri IV accorde le vendredi" / "scenario-2.md"
    assert nom_dossier(variante, empreinte) == "335-henri-iv-accorde-le-vendredi-scenario-2-0123456789ab"
    # Un nom déjà parlant reste le sien : le dossier parent n'y ajoute rien.
    assert nom_dossier(tmp_path / "corpus" / "valmy-1792.md", empreinte) == "valmy-1792-0123456789ab"
    long = tmp_path / ("x" * 200) / "scenario.md"
    assert len(nom_dossier(long, empreinte)) <= 60 + len("-scenario-") + 12
