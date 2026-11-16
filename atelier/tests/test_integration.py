"""Pipeline complet contre un faux serveur HTTP compatible OpenAI.

Vérifie le contrat de bout en bout : document → extraction → validation →
JSON → rapport, y compris nouvelle tentative, rejets, dates retirées,
fusion des doublons, reprise sur cache et comparaison aux références.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from faux_serveur import FauxServeur, ServeurBrut, faux_modele

from atelier.banc import compare
from atelier.cli import main
from atelier.client import Client, ErreurServeur
from atelier.config import Config
from atelier.domaine import charge_domaine
from atelier.extraction import Atelier
from atelier.journal import Journal
from atelier.rapport import rapport_markdown

DEMO = Path(__file__).resolve().parents[1] / "demo" / "valmy-1792.md"


def _atelier(url: str, travail: Path) -> Atelier:
    config = Config(taille_segment=400, dossier_travail=travail)
    config.modele.url = url
    return Atelier(config, charge_domaine("uchronies"), Client(config.modele), Journal(travail / "journal.jsonl"))


def test_pipeline_complet(tmp_path):
    with FauxServeur(faux_modele(echecs_initiaux=1)) as serveur:
        atelier = _atelier(serveur.url, tmp_path)
        resultat, mesures, _ = atelier.traite(DEMO)

    # Aucun outil n'est jamais proposé au modèle.
    assert all("tools" not in r for r in serveur.requetes)
    # La réponse illisible a provoqué une nouvelle tentative, avec l'erreur montrée au modèle.
    assert mesures.tentatives_supplementaires == 1
    assert "refusée" in serveur.requetes[1]["messages"][-1]["content"]

    descriptions = {e["description"] for e in resultat["evenements"]}
    assert "Danton est guillotiné à Tours" not in descriptions  # citation inventée : rejetée
    assert any(r["motif"].startswith("citation introuvable") for r in resultat["rejets"])

    proces = next(e for e in resultat["evenements"] if e["description"] == "Procès de Kellermann")
    assert proces["date"]["iso"] is None and mesures.dates_retirees == 1  # 1795 n'est pas dans le texte

    repli = next(e for e in resultat["evenements"] if "Tours" in e["description"] and "Paix" not in e["description"])
    assert "Robespierre" not in repli["entites"]
    assert any("Robespierre" in a for a in repli["alertes"])

    assert mesures.doublons_fusionnes == 1  # deux extractions du même passage

    divergence = next(e for e in resultat["evenements"] if e["categorie"] == "evenement_divergence")
    assert divergence["provenances"][0]["correspondance"] == "normalisee"
    texte = DEMO.read_text(encoding="utf-8")
    for e in resultat["evenements"]:  # chaque provenance pointe vers le texte d'origine
        for p in e["provenances"]:
            assert texte[p["debut"] : p["fin"]].lower().replace("  ", " ")[:10] in texte.lower()

    ordre = resultat["chronologie"]["ordre_historique"]
    dates = [next(e for e in resultat["evenements"] if e["id"] == i)["date"]["iso"] for i in ordre]
    assert dates == sorted(dates)
    assert resultat["manques"]

    rapport = rapport_markdown(resultat, mesures)
    assert "Dates retirées faute d'attestation : 1" in rapport and "À examiner par un humain" in rapport

    # Comparaison à la référence corrigée à la main.
    reference = json.loads(DEMO.with_name("valmy-1792.reference.json").read_text(encoding="utf-8"))
    comparaison = compare(resultat, DEMO, reference)
    assert comparaison["references_introuvables"] == []
    # Le faux modèle omet exprès « Brunswick ne poursuit pas » : 7 attendus sur 8.
    assert comparaison["rappel"] == 0.875 and comparaison["precision"] == 1.0
    assert comparaison["evenements_manques"] == ["Brunswick, prudent, ne poursuit pas avant le surlendemain"]
    assert comparaison["categories_exactes"] == 1.0


def test_reprise_sur_cache_sans_nouvel_appel(tmp_path):
    with FauxServeur(faux_modele(echecs_initiaux=0)) as serveur:
        premier, _, _ = _atelier(serveur.url, tmp_path).traite(DEMO)
        appels = len(serveur.requetes)
        second, mesures, _ = _atelier(serveur.url, tmp_path).traite(DEMO)
    assert len(serveur.requetes) == appels  # tout vient du cache
    assert mesures.segments_en_cache == mesures.segments
    assert premier == second  # même entrée, même sortie


def test_un_cache_tronque_est_reextrait(tmp_path):
    """Une passe tuée en pleine écriture ne doit pas condamner toutes les suivantes."""
    with FauxServeur(faux_modele(echecs_initiaux=0)) as serveur:
        premier, _, dossier = _atelier(serveur.url, tmp_path).traite(DEMO)
        appels = len(serveur.requetes)
        abime = sorted((dossier / "segments").glob("*.json"))[0]
        abime.write_text(abime.read_text(encoding="utf-8")[:40], encoding="utf-8")
        second, mesures, _ = _atelier(serveur.url, tmp_path).traite(DEMO)
    assert mesures.caches_illisibles == 1
    assert len(serveur.requetes) == appels + 1  # le segment abîmé, et lui seul, est réextrait
    assert premier == second
    assert not list((dossier / "segments").glob("*.part"))  # l'écriture est atomique


def test_un_corps_illisible_donne_un_segment_rejete_pas_un_plantage(tmp_path):
    """Un intermédiaire qui répond 200 avec du HTML est une erreur de serveur."""
    with ServeurBrut("<html><body>503 Service Unavailable</body></html>") as serveur:
        atelier = _atelier(serveur.url, tmp_path)
        atelier.config.tentatives = 1
        resultat, mesures, _ = atelier.traite(DEMO)
    assert resultat["evenements"] == []
    assert mesures.segments_rejetes == mesures.segments
    assert any("non JSON" in e for e in mesures.erreurs)


def test_une_reponse_sans_choices_est_une_erreur_de_serveur():
    with ServeurBrut(json.dumps({"id": "chat", "usage": {}}), "application/json") as serveur:
        config = Config()
        config.modele.url = serveur.url
        with pytest.raises(ErreurServeur, match="choices"):
            Client(config.modele).complete([{"role": "user", "content": "x"}])


def test_serveur_injoignable_donne_un_segment_rejete_pas_un_plantage(tmp_path):
    atelier = _atelier("http://127.0.0.1:9/v1", tmp_path)
    atelier.config.tentatives = 1
    resultat, mesures, _ = atelier.traite(DEMO)
    assert mesures.segments_rejetes == mesures.segments
    assert resultat["evenements"] == [] and mesures.erreurs


def test_cli_extraire_et_banc(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with FauxServeur(faux_modele(echecs_initiaux=0)) as serveur:
        monkeypatch.setenv("ATELIER_URL", serveur.url)
        (tmp_path / "atelier.toml").write_text("taille_segment = 400\n")
        assert main(["extraire", str(DEMO)]) == 0
        assert main(["banc", str(DEMO), "--sortie", "banc", "--sans-cache"]) == 0
    sorties = list((tmp_path / "travail").glob("valmy-1792-*"))
    assert (sorties[0] / "resultat.json").is_file() and (sorties[0] / "rapport.md").is_file()
    banc = json.loads((tmp_path / "banc" / "banc.json").read_text())
    ligne = banc["documents"][0]
    assert ligne["comparaison"]["rappel"] == 0.875
    assert ligne["gpu"]["note"] or ligne["gpu"]["echantillons"] >= 0
    # Le banc nomme ce qui manque, sans quoi le rappel ne dit pas quoi relire.
    banc_md = (tmp_path / "banc" / "banc.md").read_text()
    assert "Événements de la référence non appariés" in banc_md and "ne poursuit pas" in banc_md
    journal = [json.loads(x) for x in (tmp_path / "travail" / "journal.jsonl").read_text().splitlines()]
    assert {"debut_document", "extraction_segment", "fin_document"} <= {j["operation"] for j in journal}
    assert all("Kellermann" not in json.dumps(j) for j in journal)  # pas de texte du document dans le journal


def test_un_dossier_a_l_ancien_nom_garde_son_cache(tmp_path):
    scenario = tmp_path / "12 - Valmy perdue" / "scenario.md"
    scenario.parent.mkdir()
    scenario.write_bytes(DEMO.read_bytes())
    travail = tmp_path / "travail"
    with FauxServeur(faux_modele(echecs_initiaux=0)) as serveur:
        _, _, dossier = _atelier(serveur.url, travail).traite(scenario)
        assert dossier.parent == travail and dossier.name.startswith("12-valmy-perdue-scenario-")
        # Le même dossier sous l'ancien nom `<stem>-<empreinte>` : il est repris, pas recréé.
        ancien = travail / ("scenario-" + dossier.name.rsplit("-", 1)[1])
        dossier.rename(ancien)
        appels = len(serveur.requetes)
        _, mesures, repris = _atelier(serveur.url, travail).traite(scenario)
    assert repris == ancien and len(serveur.requetes) == appels
    assert mesures.segments_en_cache == mesures.segments
