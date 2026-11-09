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
