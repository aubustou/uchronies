"""Interface Web locale : corrections humaines, export, et défenses du serveur.

Le résultat vient du pipeline réel face au faux serveur des tests : aucun
modèle n'est appelé, et l'interface elle-même n'en appelle jamais.
"""

from __future__ import annotations

import http.client
import json
import shutil
import threading
from pathlib import Path
from urllib.parse import urlencode

import pytest
from faux_serveur import FauxServeur, faux_modele

from atelier import corrections as corr
from atelier.client import Client
from atelier.config import Config
from atelier.domaine import charge_domaine
from atelier.extraction import Atelier
from atelier.interface import Catalogue, serveur
from atelier.journal import Journal
from atelier.schemas import erreurs, schema_resultat

DEMO = Path(__file__).resolve().parents[1] / "demo" / "valmy-1792.md"
DOMAINE = charge_domaine("uchronies")
CATEGORIES = list(DOMAINE.categories)


@pytest.fixture
def extraction(tmp_path):
    """Un document copié, son résultat écrit comme le fait `atelier extraire`."""
    document = tmp_path / "docs" / "valmy-1792.md"
    document.parent.mkdir()
    shutil.copy(DEMO, document)
    config = Config(taille_segment=400, dossier_travail=tmp_path / "travail")
    with FauxServeur(faux_modele(echecs_initiaux=0)) as faux:
        config.modele.url = faux.url
        atelier = Atelier(config, DOMAINE, Client(config.modele), Journal(tmp_path / "journal.jsonl"))
        resultat, _, dossier = atelier.traite(document)
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "resultat.json").write_text(json.dumps(resultat, ensure_ascii=False), encoding="utf-8")
    return resultat, dossier, document


def _par_id(resultat: dict, identifiant: str) -> dict:
    return next(e for e in resultat["evenements"] if e["id"] == identifiant)


def test_une_decision_ne_garde_que_ce_qui_change(extraction):
    resultat, dossier, _ = extraction
    corrections = corr.charge(dossier, resultat)
    e = resultat["evenements"][0]
    saisie = {"decision": "a_examiner", "categorie": e["categorie"], "description": e["description"]}
    assert corr.decide(corrections, resultat, CATEGORIES, e["id"], {**saisie, "date_iso": e["date"]["iso"] or ""}) == {
        "decision": "a_examiner"
    }
    assert corrections["evenements"] == {}  # renvoyer la proposition telle quelle n'est pas corriger

    entree = corr.decide(corrections, resultat, CATEGORIES, e["id"], {**saisie, "description": "  Autre   texte "})
    assert entree["description"] == "Autre texte" and "categorie" not in entree


@pytest.mark.parametrize(
    ("saisie", "message"),
    [
        ({"decision": "peut-etre"}, "décision inconnue"),
        ({"categorie": "evenement_inventé"}, "catégorie inconnue"),
        ({"date_iso": "20 septembre 1792"}, "date ISO mal formée"),
        ({"date_iso": "1792-13"}, "date ISO mal formée"),
        ({"description": "   "}, "description"),
    ],
)
def test_une_saisie_invalide_est_refusee(extraction, saisie, message):
    resultat, dossier, _ = extraction
    with pytest.raises(ValueError, match=message):
        corr.decide(corr.charge(dossier, resultat), resultat, CATEGORIES, "E001", saisie)


def test_l_export_applique_les_corrections_et_reste_conforme(extraction):
    resultat, dossier, document = extraction
    texte = document.read_text(encoding="utf-8")
    dates = [e for e in resultat["evenements"] if e["date"]["iso"]]
    rejete, recategorise, redate = dates[0], dates[1], resultat["chronologie"]["non_dates"][0]
    corrections = corr.charge(dossier, resultat)
    corr.decide(corrections, resultat, CATEGORIES, rejete["id"], {"decision": "rejete", "note": "mention seule"})
    autre = next(c for c in CATEGORIES if c != recategorise["categorie"])
    corr.decide(corrections, resultat, CATEGORIES, recategorise["id"], {"decision": "valide", "categorie": autre})
    # Une année que le paragraphe de la citation n'écrit pas : acceptée, mais signalée.
    corr.decide(corrections, resultat, CATEGORIES, redate, {"date_iso": "1801"})
    corr.enregistre(dossier, corrections)

    corrige = corr.applique(resultat, corr.charge(dossier, resultat), texte)
    assert erreurs(schema_resultat(DOMAINE), corrige) == []
    ids = {e["id"] for e in corrige["evenements"]}
    assert rejete["id"] not in ids and rejete["id"] not in corrige["chronologie"]["ordre_historique"]
    assert any(r["motif"] == f"{corr.MOTIF_REJET} : mention seule" for r in corrige["rejets"])
    assert _par_id(corrige, recategorise["id"])["categorie"] == autre
    assert "validé par le correcteur" in _par_id(corrige, recategorise["id"])["alertes"]
    date = _par_id(corrige, redate)
    assert date["date"] == {"texte": date["date"]["texte"], "iso": "1801", "precision": "annee"}
    assert any("non écrite dans le paragraphe" in a for a in date["alertes"])
    assert redate in corrige["chronologie"]["ordre_historique"]
    assert redate not in corrige["chronologie"]["non_dates"]
    assert resultat == json.loads((dossier / "resultat.json").read_text(encoding="utf-8"))  # jamais réécrit
    assert corr.frise_csv(corrige).splitlines()[0].startswith("id,date_iso")


def test_une_date_ecrite_dans_le_paragraphe_n_est_pas_signalee(extraction):
    resultat, dossier, document = extraction
    e = next(e for e in resultat["evenements"] if e["date"]["iso"] == "1792-09-20")
    corrections = corr.charge(dossier, resultat)
    corr.decide(corrections, resultat, CATEGORIES, e["id"], {"date_iso": "1792"})
    corrige = corr.applique(resultat, corrections, document.read_text(encoding="utf-8"))
    alertes = _par_id(corrige, e["id"])["alertes"]
    assert not any("non écrite" in a for a in alertes)
    assert "corrigé à la main : date 1792-09-20 → 1792" in alertes


def test_des_corrections_d_un_autre_etat_du_document_sont_refusees(extraction):
    resultat, dossier, _ = extraction
    (dossier / corr.FICHIER).write_text(json.dumps({"document_sha256": "0" * 64, "evenements": {}}), encoding="utf-8")
    with pytest.raises(ValueError, match="autre état du document"):
        corr.charge(dossier, resultat)


def test_un_document_modifie_depuis_l_extraction_n_est_pas_montre(extraction):
    resultat, _, document = extraction
    assert corr.texte_verifie(resultat, [Path.cwd()])[0] is not None
    document.write_text(document.read_text(encoding="utf-8") + "\nAjout.\n", encoding="utf-8")
    texte, motif = corr.texte_verifie(resultat, [Path.cwd()])
    assert texte is None and "a changé" in motif


def test_un_chemin_absolu_d_une_autre_machine_est_retrouve_sous_une_racine(extraction, tmp_path):
    resultat, _, document = extraction
    resultat = {**resultat, "document": {**resultat["document"], "chemin": "/ailleurs/spark/docs/valmy-1792.md"}}
    texte, origine = corr.texte_verifie(resultat, [tmp_path])
    assert texte == document.read_text(encoding="utf-8") and origine == str(tmp_path / "docs" / "valmy-1792.md")


# --- Scission, ajout et entités ------------------------------------------------

TYPES = list(DOMAINE.types_entite)
VALMY = "l'armée de Kellermann et de Dumouriez arrête l'avance des Prussiens"
ROYAUTE = "la Convention nationale abolit la royauté"


def _texte(document: Path) -> str:
    return document.read_text(encoding="utf-8")


def test_une_scission_remplace_l_evenement_par_ses_parties(extraction):
    resultat, dossier, document = extraction
    texte = _texte(document)
    corrections = corr.charge(dossier, resultat)
    corr.decide(corrections, resultat, CATEGORIES, "E001", {"decision": "valide"})
    saisie = {
        "citation_1": VALMY,
        "description_1": "Valmy arrête les Prussiens",
        "date_iso_1": "1792-09-20",
        "citation_2": ROYAUTE,
        "description_2": "Abolition de la royauté",
        "date_iso_2": "1792",
        "entites_2": "",
        "note": "deux faits",
    }
    corr.scinde(corrections, resultat, CATEGORIES, "E001", saisie, texte)
    assert "E001" not in corrections["evenements"]  # la décision sur le tout ne vaut plus

    corrige = corr.applique(resultat, corrections, texte)
    assert erreurs(schema_resultat(DOMAINE), corrige) == []
    ids = [e["id"] for e in corrige["evenements"]]
    assert "E001" not in ids and {"E001a", "E001b"} <= set(ids)
    a, b = _par_id(corrige, "E001a"), _par_id(corrige, "E001b")
    assert a["categorie"] == _par_id(resultat, "E001")["categorie"]  # catégorie d'origine par défaut
    assert a["entites"] == _par_id(resultat, "E001")["entites"] and b["entites"] == []
    assert texte[a["provenances"][0]["debut"] : a["provenances"][0]["fin"]] == VALMY
    assert "scindé à la main depuis E001 (2/2)" in b["alertes"]
    # La seconde partie redit E002, que le modèle avait déjà rendu à part.
    assert "citation qui recouvre celle de E002 : doublon possible" in b["alertes"]
    assert not any("recouvre" in x for x in a["alertes"])
    assert not any("non écrite" in x for x in a["alertes"] + b["alertes"])
    assert corrige["chronologie"]["ordre_historique"][:2] == ["E001b", "E001a"]  # 1792 avant 1792-09-20

    with pytest.raises(ValueError, match="scindé"):
        corr.decide(corrections, resultat, CATEGORIES, "E001", {"decision": "rejete"})
    corr.annule_scission(corrections, "E001")
    assert "E001" in {e["id"] for e in corr.applique(resultat, corrections, texte)["evenements"]}


@pytest.mark.parametrize(
    ("saisie", "message"),
    [
        ({"citation_1": VALMY, "description_1": "seule"}, "au moins deux parties"),
        # Une partie doit citer le paragraphe de l'événement d'origine, pas un autre.
        (
            {
                "citation_1": VALMY,
                "description_1": "a",
                "citation_2": "Paris apprend la retraite",
                "description_2": "b",
            },
            "partie 2 : citation introuvable",
        ),
        (
            {"citation_1": VALMY, "description_1": "a", "citation_2": ROYAUTE, "description_2": ""},
            "partie 2 : une desc",
        ),
        (
            {
                "citation_1": VALMY,
                "description_1": "a",
                "citation_2": ROYAUTE,
                "description_2": "b",
                "entites_2": "Paris",
            },
            "partie 2 : entité absente",
        ),
        (
            {
                "citation_1": VALMY,
                "description_1": "a",
                "citation_2": ROYAUTE,
                "description_2": "b",
                "date_iso_2": "an I",
            },
            "partie 2 : date ISO",
        ),
    ],
)
def test_une_scission_invalide_est_refusee(extraction, saisie, message):
    resultat, dossier, document = extraction
    corrections = corr.charge(dossier, resultat)
    with pytest.raises(ValueError, match=message):
        corr.scinde(corrections, resultat, CATEGORIES, "E001", saisie, _texte(document))
    assert corrections["scissions"] == {}


def test_un_evenement_omis_s_ajoute_s_il_cite_le_texte(extraction):
    resultat, dossier, document = extraction
    texte = _texte(document)
    corrections = corr.charge(dossier, resultat)
    citation = "Paris apprend la retraite de Valmy dans la nuit"
    base = {"categorie": "evenement_uchronique", "description": "Paris apprend la retraite", "citation": citation}
    assert corr.ajoute(corrections, CATEGORIES, {**base, "entites": "Paris, Valmy"}, texte) == "A001"
    # Une date que le paragraphe n'écrit pas passe, mais signalée ; une citation qui
    # recouvre celle d'un événement du modèle aussi.
    autre = {**base, "citation": "quitte Paris pour Tours", "date_iso": "1793"}
    assert corr.ajoute(corrections, CATEGORIES, autre, texte) == "A002"

    corrige = corr.applique(resultat, corrections, texte)
    assert erreurs(schema_resultat(DOMAINE), corrige) == []
    a1, a2 = _par_id(corrige, "A001"), _par_id(corrige, "A002")
    assert a1["entites"] == ["Paris", "Valmy"] and a1["alertes"] == ["ajouté à la main"]
    assert a1["provenances"][0]["segment"] == 2 and "A001" in corrige["chronologie"]["non_dates"]
    assert any("non écrite dans le paragraphe de la citation : 1793" in x for x in a2["alertes"])
    assert any("recouvre celle de E005" in x for x in a2["alertes"])
    corr.retire_ajout(corrections, "A001")
    assert corr.ajoute(corrections, CATEGORIES, {**base, "description": "encore"}, texte) == "A003"


@pytest.mark.parametrize(
    ("saisie", "message"),
    [
        ({"citation": "Napoléon débarque à Fréjus"}, "citation introuvable"),
        ({"citation": "Kellermann"}, "ambiguë"),
        ({"citation": "Paris apprend la retraite", "entites": "Brunswick"}, "entité absente du paragraphe"),
        ({"citation": "Paris apprend la retraite", "categorie": "inventee"}, "catégorie inconnue"),
        ({"citation": "Pa"}, "citation du texte est obligatoire"),
    ],
)
def test_un_ajout_invalide_est_refuse(extraction, saisie, message):
    resultat, dossier, document = extraction
    corrections = corr.charge(dossier, resultat)
    complete = {"categorie": "evenement_uchronique", "description": "essai", **saisie}
    with pytest.raises(ValueError, match=message):
        corr.ajoute(corrections, CATEGORIES, complete, _texte(document))
    assert corrections["ajouts"] == {}


def test_sans_le_document_rien_de_saisi_ne_se_verifie(extraction):
    resultat, dossier, document = extraction
    corrections = corr.charge(dossier, resultat)
    with pytest.raises(ValueError, match="ne peut pas être vérifié"):
        corr.ajoute(corrections, CATEGORIES, {"categorie": "evenement_uchronique", "citation": "x"}, None)
    with pytest.raises(ValueError, match="ne peut pas être vérifié"):
        corr.decide_entite(corrections, resultat, TYPES, "N002", {"nom": "duc de Brunswick"}, None)
    corr.ajoute(
        corrections,
        CATEGORIES,
        {"categorie": "evenement_uchronique", "description": "d", "citation": "Paris apprend la retraite"},
        _texte(document),
    )
    # À l'export, le document a disparu : l'événement ajouté ne part pas sans revérification.
    with pytest.raises(ValueError, match="ne peut pas être vérifié"):
        corr.applique(resultat, corrections, None)


def test_les_corrections_d_entites_suivent_les_noms_dans_les_evenements(extraction):
    resultat, dossier, document = extraction
    texte = _texte(document)
    corrections = corr.charge(dossier, resultat)
    corr.decide_entite(corrections, resultat, TYPES, "N002", {"nom": "duc de Brunswick", "decision": "valide"}, texte)
    with pytest.raises(ValueError, match="nom absent du document"):
        corr.decide_entite(corrections, resultat, TYPES, "N001", {"nom": "François Christophe Kellermann"}, texte)
    corr.decide_entite(corrections, resultat, TYPES, "N001", {"decision": "rejete", "note": "essai"}, texte)
    corrige = corr.applique(resultat, corrections, texte)
    assert erreurs(schema_resultat(DOMAINE), corrige) == []
    assert [n["id"] for n in corrige["entites"]] == ["N002"]
    assert corrige["entites"][0]["nom"] == "duc de Brunswick" and corrige["entites"][0]["alias"] == ["Brunswick"]
    assert any(r["nature"] == "entite" and r["motif"].endswith(": essai") for r in corrige["rejets"])
    e003 = _par_id(corrige, "E003")
    assert "Kellermann" not in e003["entites"]
    assert "entité rejetée par le correcteur, retirée : Kellermann" in e003["alertes"]


def test_une_fusion_rassemble_les_mentions_et_ne_s_enchaine_pas(extraction):
    resultat, dossier, document = extraction
    texte = _texte(document)
    corrections = corr.charge(dossier, resultat)
    corr.decide_entite(corrections, resultat, TYPES, "N002", {"fusion_vers": "N001", "type": "personnage"}, texte)
    for saisie, message in (
        ({"fusion_vers": "N002"}, "y sont fondues"),
        ({"decision": "rejete"}, "y sont fondues"),
        ({"type": "dragon"}, "type d'entité inconnu"),
    ):
        with pytest.raises(ValueError, match=message):
            corr.decide_entite(corrections, resultat, TYPES, "N001", saisie, texte)
    with pytest.raises(ValueError, match="destination inconnue"):
        corr.decide_entite(corrections, resultat, TYPES, "N002", {"fusion_vers": "N002"}, texte)
    corrige = corr.applique(resultat, corrections, texte)
    assert erreurs(schema_resultat(DOMAINE), corrige) == []
    (kellermann,) = corrige["entites"]
    assert kellermann["alias"] == ["Brunswick"]
    nb = sum(len(n["provenances"]) for n in resultat["entites"])
    assert len(kellermann["provenances"]) == nb
    assert [p["debut"] for p in kellermann["provenances"]] == sorted(p["debut"] for p in kellermann["provenances"])


def test_un_fichier_de_corrections_anterieur_reste_lisible(extraction):
    resultat, dossier, _ = extraction
    ancien = {"document_sha256": resultat["document"]["sha256"], "evenements": {"E001": {"decision": "rejete"}}}
    (dossier / corr.FICHIER).write_text(json.dumps(ancien), encoding="utf-8")
    corrections = corr.charge(dossier, resultat)
    assert corrections["ajouts"] == {} and corrections["scissions"] == {} and corrections["entites"] == {}
    assert "E001" not in {e["id"] for e in corr.applique(resultat, corrections, None)["evenements"]}


# --- Serveur ------------------------------------------------------------------


@pytest.fixture
def interface(extraction):
    resultat, dossier, _ = extraction
    httpd = serveur([dossier.parent], [Path.cwd()], port=0)
    fil = threading.Thread(target=httpd.serve_forever, daemon=True)
    fil.start()
    identifiant = next(iter(Catalogue([dossier.parent], []).resultats()))
    yield httpd.server_address[1], identifiant, resultat, dossier
    httpd.shutdown()
    httpd.server_close()


def _requete(port: int, methode: str, chemin: str, corps: dict | None = None, entetes: dict | None = None):
    connexion = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    donnees = urlencode(corps).encode() if corps is not None else None
    tous = {"Content-Type": "application/x-www-form-urlencoded", **(entetes or {})}
    connexion.request(methode, chemin, body=donnees, headers=tous)
    reponse = connexion.getresponse()
    return reponse.status, dict(reponse.getheaders()), reponse.read().decode("utf-8")


def test_consultation_correction_et_export_par_le_serveur(interface):
    port, identifiant, resultat, dossier = interface
    statut, _, index = _requete(port, "GET", "/")
    assert statut == 200 and f"/resultat/{identifiant}" in index

    statut, _, page = _requete(port, "GET", f"/resultat/{identifiant}?ordre=historique&filtre=alertes")
    assert statut == 200 and "<mark>" in page  # le passage source est retrouvé et surligné

    statut, entetes, _ = _requete(
        port, "POST", f"/resultat/{identifiant}/evenement/E001", {"decision": "rejete", "note": "essai"}
    )
    assert statut == 303 and entetes["Location"].endswith("#E001")
    assert (
        json.loads((dossier / corr.FICHIER).read_text(encoding="utf-8"))["evenements"]["E001"]["decision"] == "rejete"
    )

    statut, _, corps = _requete(port, "GET", f"/resultat/{identifiant}/resultat.corrige.json")
    assert statut == 200 and "E001" not in {e["id"] for e in json.loads(corps)["evenements"]}

    statut, _, page = _requete(port, "POST", f"/resultat/{identifiant}/evenement/E002", {"date_iso": "an II"})
    assert statut == 422 and "date ISO mal formée" in page

    assert _requete(port, "POST", f"/resultat/{identifiant}/exporter", {})[0] == 303
    assert (dossier / "resultat.corrige.json").is_file() and (dossier / "frise.csv").is_file()


def test_le_texte_du_modele_est_echappe(extraction):
    resultat, dossier, _ = extraction
    resultat["evenements"][0]["description"] = "<script>alert(1)</script>"
    (dossier / "resultat.json").write_text(json.dumps(resultat, ensure_ascii=False), encoding="utf-8")
    from atelier.interface import page_resultat

    catalogue = Catalogue([dossier.parent], [Path.cwd()])
    page = page_resultat(catalogue, next(iter(catalogue.resultats())), {})
    assert "<script>" not in page and "&lt;script&gt;" in page


def test_defenses_du_serveur(interface):
    port, identifiant, _, dossier = interface
    # Rebond DNS : un nom étranger qui pointerait sur la boucle locale.
    assert _requete(port, "GET", "/", entetes={"Host": "attaquant.example"})[0] == 421
    # Falsification de requête depuis une page ouverte ailleurs.
    statut, _, _ = _requete(
        port, "POST", f"/resultat/{identifiant}/evenement/E001", {"decision": "rejete"}, {"Origin": "https://x.example"}
    )
    assert statut == 403 and not (dossier / corr.FICHIER).exists()
    # Une adresse n'est jamais un chemin : seuls les résultats du catalogue sont servis.
    assert _requete(port, "GET", "/resultat/..%2F..%2Fetc")[0] == 404
    assert _requete(port, "GET", "/resultat/000000000000")[0] == 404
    assert _requete(port, "POST", f"/resultat/{identifiant}/evenement/E999", {"decision": "valide"})[0] == 404


@pytest.mark.parametrize("hote", ["0.0.0.0", "192.168.1.10", "exemple.fr"])
def test_l_interface_n_ecoute_que_sur_la_boucle_locale(hote):
    with pytest.raises(ValueError, match="boucle locale"):
        serveur([], [], hote=hote, port=0)


def test_un_resultat_d_une_version_anterieure_reste_consultable_et_corrigeable(extraction):
    """Les résultats du 7 novembre 2026 n'ont pas d'`alias` : le schéma actuel les refuse."""
    from atelier.interface import export, page_resultat

    resultat, dossier, _ = extraction
    for entite in resultat["entites"]:
        del entite["alias"]
    (dossier / "resultat.json").write_text(json.dumps(resultat, ensure_ascii=False), encoding="utf-8")
    catalogue = Catalogue([dossier.parent], [Path.cwd()])
    identifiant = next(iter(catalogue.resultats()))
    assert "version antérieure" in page_resultat(catalogue, identifiant, {})
    corrections = corr.charge(dossier, resultat)
    corr.decide(corrections, resultat, CATEGORIES, "E001", {"decision": "rejete"})
    corr.enregistre(dossier, corrections)
    assert "E001" not in {e["id"] for e in export(resultat, dossier, [Path.cwd()])["evenements"]}


def test_une_categorie_d_un_domaine_anterieur_n_est_pas_changee_en_silence(extraction):
    """Une catégorie que le domaine actuel ne connaît plus reste choisie dans le formulaire."""
    from atelier.interface import page_resultat

    resultat, dossier, _ = extraction
    resultat["evenements"][0]["categorie"] = "categorie_retiree"
    (dossier / "resultat.json").write_text(json.dumps(resultat, ensure_ascii=False), encoding="utf-8")
    catalogue = Catalogue([dossier.parent], [Path.cwd()])
    page = page_resultat(catalogue, next(iter(catalogue.resultats())), {})
    assert "<option selected>categorie_retiree</option>" in page
    corrections = corr.charge(dossier, resultat)
    entree = corr.decide(
        corrections, resultat, CATEGORIES, "E001", {"decision": "valide", "categorie": "categorie_retiree"}
    )
    assert "categorie" not in entree
    with pytest.raises(ValueError, match="catégorie inconnue"):
        corr.decide(corrections, resultat, CATEGORIES, "E002", {"categorie": "categorie_retiree"})


def test_la_requete_n_est_jamais_reecrite_dans_la_page(interface):
    port, identifiant, _, _ = interface
    statut, _, page = _requete(port, "GET", f"/resultat/{identifiant}?filtre=piege%27%3E%3Cform%3E&ordre=leurre%27%3E")
    assert statut == 200 and "piege" not in page and "leurre" not in page
    assert "?ordre=narratif&amp;filtre=tous" in page


def test_un_resultat_mal_forme_n_emporte_pas_la_liste(extraction):
    from atelier.interface import page_index

    _, dossier, _ = extraction
    intrus = dossier.parent / "intrus"
    intrus.mkdir()
    (intrus / "resultat.json").write_text('{"document": {}}', encoding="utf-8")
    page = page_index(Catalogue([dossier.parent], []))
    assert "illisible" in page and "valmy-1792.md" in page


@pytest.mark.parametrize(
    ("longueur", "corps"),
    [("abc", b"decision=valide"), ("-1", b"decision=valide"), (None, b"decision=\xff\xfe")],
)
def test_une_requete_mal_formee_recoit_400(interface, longueur, corps):
    port, identifiant, _, dossier = interface
    connexion = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    connexion.putrequest("POST", f"/resultat/{identifiant}/evenement/E001")
    connexion.putheader("Content-Length", longueur if longueur is not None else str(len(corps)))
    connexion.endheaders(corps)
    assert connexion.getresponse().status == 400
    assert not (dossier / corr.FICHIER).exists()


def test_la_frise_neutralise_les_formules_mais_garde_les_dates_negatives(extraction):
    resultat, _, _ = extraction
    e = resultat["evenements"][0]
    e["description"], e["date"]["iso"] = '=HYPERLINK("http://x")', "-0037"
    ligne = next(r for r in corr.frise_csv(resultat).splitlines() if r.startswith(e["id"]))
    assert "'=HYPERLINK" in ligne and ",-0037," in ligne


def test_scission_ajout_et_entites_par_le_serveur(interface):
    port, identifiant, _, dossier = interface
    base = f"/resultat/{identifiant}"
    ajout = {"categorie": "evenement_uchronique", "description": "La nouvelle", "citation": "Paris apprend la retraite"}
    statut, entetes, _ = _requete(port, "POST", f"{base}/ajout", ajout)
    assert statut == 303 and entetes["Location"].endswith("#A001")

    parties = {"citation_1": VALMY, "description_1": "a", "citation_2": ROYAUTE, "description_2": "b"}
    statut, entetes, _ = _requete(port, "POST", f"{base}/evenement/E001/scinder", parties)
    assert statut == 303 and entetes["Location"].endswith("#E001")
    statut, _, page = _requete(
        port, "POST", f"{base}/evenement/E002/scinder", {"citation_1": VALMY, "description_1": "a"}
    )
    assert statut == 422 and "au moins deux parties" in page

    statut, _, _ = _requete(port, "POST", f"{base}/entite/N002", {"decision": "rejete", "nom": "Brunswick"})
    assert statut == 303
    assert _requete(port, "POST", f"{base}/entite/N999", {"decision": "valide"})[0] == 404
    assert _requete(port, "POST", f"{base}/ajout/A009/retirer", {})[0] == 404

    statut, _, page = _requete(port, "GET", base)
    assert statut == 200 and "Événements ajoutés à la main (1)" in page and "Annuler la scission" in page
    assert "E001b" in page and "→ rejetée" in page

    statut, _, corps = _requete(port, "GET", f"{base}/resultat.corrige.json")
    corrige = json.loads(corps)
    ids = {e["id"] for e in corrige["evenements"]}
    assert {"A001", "E001a", "E001b"} <= ids and "E001" not in ids
    assert "N002" not in {n["id"] for n in corrige["entites"]}

    assert _requete(port, "POST", f"{base}/ajout/A001/retirer", {})[0] == 303
    assert json.loads((dossier / corr.FICHIER).read_text(encoding="utf-8"))["ajouts"] == {}


def test_vider_la_date_dans_le_formulaire_retire_la_date(interface):
    port, identifiant, resultat, dossier = interface
    e = next(e for e in resultat["evenements"] if e["date"]["iso"])
    saisie = {"decision": "a_examiner", "categorie": e["categorie"], "description": e["description"], "date_iso": ""}
    assert _requete(port, "POST", f"/resultat/{identifiant}/evenement/{e['id']}", saisie)[0] == 303
    assert json.loads((dossier / corr.FICHIER).read_text(encoding="utf-8"))["evenements"][e["id"]]["date_iso"] is None


def test_un_ajout_reste_retirable_quand_l_export_est_bloque(extraction):
    """Document modifié depuis l'extraction : l'ajout ne se revérifie plus, mais se retire."""
    from atelier.interface import page_resultat

    resultat, dossier, document = extraction
    corrections = corr.charge(dossier, resultat)
    saisie = {
        "categorie": "evenement_uchronique",
        "description": "La nouvelle",
        "citation": "Paris apprend la retraite",
    }
    corr.ajoute(corrections, CATEGORIES, saisie, _texte(document))
    corr.enregistre(dossier, corrections)
    document.write_text(_texte(document) + "\nAjout.\n", encoding="utf-8")
    catalogue = Catalogue([dossier.parent], [Path.cwd()])
    identifiant = next(iter(catalogue.resultats()))
    page = page_resultat(catalogue, identifiant, {})
    assert "l&#x27;export est bloqué" in page and "Retirer A001" in page and "Paris apprend la retraite" in page
    assert f"/resultat/{identifiant}/ajout/A001/retirer" in page


def test_une_entite_sans_alias_d_un_resultat_anterieur_se_renomme_et_se_fond(extraction):
    from atelier.interface import export

    resultat, dossier, document = extraction
    for entite in resultat["entites"]:
        del entite["alias"]
    texte = _texte(document)
    corrections = corr.charge(dossier, resultat)
    corr.decide_entite(corrections, resultat, TYPES, "N001", {"nom": "Kellermann et de Dumouriez"}, texte)
    corr.decide_entite(corrections, resultat, TYPES, "N002", {"fusion_vers": "N001"}, texte)
    corr.enregistre(dossier, corrections)
    (entite,) = export(resultat, dossier, [Path.cwd()])["entites"]
    assert entite["nom"] == "Kellermann et de Dumouriez" and entite["alias"] == ["Brunswick", "Kellermann"]


@pytest.mark.parametrize(
    ("iso", "alerte"),
    [
        ("1792", None),
        ("1792-09", None),
        ("1792-09-20", None),
        # « Le lendemain » : le jour se calcule, le texte ne l'écrit pas.
        ("1792-09-21", "plus fine que le paragraphe de la citation, qui n'en écrit que le mois : 1792-09-21"),
        ("1792-10", "plus fine que le paragraphe de la citation, qui n'en écrit que l'année : 1792-10"),
        ("1793", "non écrite dans le paragraphe de la citation : 1793"),
    ],
)
def test_une_date_posee_plus_fine_que_le_texte_est_signalee(extraction, iso, alerte):
    resultat, dossier, document = extraction
    corrections = corr.charge(dossier, resultat)
    corr.decide(corrections, resultat, CATEGORIES, "E002", {"date_iso": iso})  # « Le lendemain, la Convention… »
    alertes = _par_id(corr.applique(resultat, corrections, _texte(document)), "E002")["alertes"]
    posees = [a for a in alertes if a.startswith("date posée")]
    assert posees == ([] if alerte is None else [posees[0]]) and (alerte is None or alerte in posees[0])


def test_le_texte_annote_marque_chaque_passage_et_ses_recouvrements():
    from atelier.interface import texte_annote

    texte = "Avant <b>. Un deux trois. Après."
    evenements = [
        {"id": "E001", "provenances": [{"debut": 11, "fin": 24}]},  # « Un deux trois »
        {"id": "A001", "provenances": [{"debut": 14, "fin": 18}]},  # « deux », dans le premier
    ]
    html = texte_annote(texte, evenements)
    assert "&lt;b&gt;" in html and "<b>" not in html  # le document est échappé
    assert "<span id='t-E001'></span><mark data-ev='E001'>Un </mark>" in html
    assert "<span id='t-A001'></span><mark data-ev='E001 A001'>deux</mark>" in html
    assert html.endswith(". Après.")


def test_le_texte_complet_est_a_cote_des_evenements(interface):
    port, identifiant, resultat, _ = interface
    statut, _, page = _requete(port, "GET", f"/resultat/{identifiant}")
    assert statut == 200 and "class='texte'" in page and '<script src="/atelier.js"' in page
    for e in resultat["evenements"]:
        assert f"data-cible='{e['id']}'" in page and f"<span id='t-{e['id']}'></span>" in page
        assert f"href='#t-{e['id']}'" in page  # sans script, un lien y mène
    statut, entetes, script = _requete(port, "GET", "/atelier.js")
    assert statut == 200 and entetes["Content-Type"].startswith("text/javascript") and "scrollTo" in script
    assert "script-src 'self'" in entetes["Content-Security-Policy"]
