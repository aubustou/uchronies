"""Méthode humaine de comparaison : vérification, chronométrage et confrontation d'une saisie."""

from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

import pytest

from atelier import humain
from atelier.cli import main
from atelier.documents import charge_document
from atelier.domaine import charge_domaine

ATELIER = Path(__file__).resolve().parents[1]
DEMO = ATELIER / "demo" / "valmy-1792.md"
SEANCE = ATELIER / "seance-humaine"
RACINE_DEPOT = ATELIER.parent


@pytest.fixture
def domaine():
    return charge_domaine("uchronies")


@pytest.fixture
def texte():
    return charge_document(DEMO).texte


def saisie_demo() -> dict:
    """La référence de la démonstration, mise au format d'une saisie humaine."""
    reference = json.loads((ATELIER / "demo" / "valmy-1792.reference.json").read_text(encoding="utf-8"))
    return {
        "document": "demo/valmy-1792.md",
        "exhaustive": True,
        "evenements": [
            {**e, "niveau": "noyau", "description": "Fait de la démonstration.", "entites": []}
            for e in reference["evenements"]
        ],
        "entites": [{"nom": "Kellermann", "type": "personnage"}],
    }


def test_une_saisie_conforme_ne_signale_rien(domaine, texte):
    saisie = saisie_demo()
    assert humain.verifie(saisie, texte, list(domaine.categories), list(domaine.types_entite)) == []


def _par_niveau(problemes: list[tuple[str, str]]) -> tuple[str, str]:
    bloquants = "\n".join(m for niveau, m in problemes if niveau == humain.BLOQUANT)
    alertes = "\n".join(m for niveau, m in problemes if niveau == humain.ALERTE)
    return bloquants, alertes


def test_la_verification_separe_le_bloquant_de_l_alerte(domaine, texte):
    saisie = saisie_demo()
    saisie["evenements"] += [
        {"citation": "une phrase que le texte n'écrit pas", "categorie": "evenement_historique", "niveau": "noyau"},
        {"citation": "Kellermann ordonne la retraite", "categorie": "inventee", "niveau": "central"},
        {
            "citation": "la Convention nationale abolit la royauté",
            "categorie": "evenement_historique",
            "date_iso": "1799",
            "niveau": "complet",
            "description": "",
            "entites": "Convention",
        },
        {
            "citation": "la paix de Tours",
            "categorie": "evenement_uchronique",
            "date_iso": "94",
            "niveau": "noyau",
            "description": "Paix.",
            "entites": ["Napoléon"],
        },
    ]
    saisie["entites"].append({"nom": "Talleyrand", "type": "diplomate"})
    bloquants, alertes = _par_niveau(
        humain.verifie(saisie, texte, list(domaine.categories), list(domaine.types_entite))
    )
    assert "citation introuvable" in bloquants
    assert "catégorie inconnue : 'inventee'" in bloquants
    assert "niveau à choisir" in bloquants
    assert "même passage que l'événement" in bloquants
    assert "date mal formée : '94'" in bloquants
    assert "description absente" in bloquants
    assert "`entites` doit être une liste" in bloquants
    assert "`date_iso` absente" in bloquants
    assert "type inconnu : 'diplomate'" in bloquants
    # Ce que le code signale aussi au modèle, et qu'une saisie recevable garde.
    assert "non écrite dans le paragraphe de la citation : 1799" in alertes
    assert "entité non écrite dans le document : 'Napoléon'" in alertes
    assert "'Talleyrand' : nom non écrit dans le document" in alertes


def test_une_phrase_a_plusieurs_faits_donne_plusieurs_evenements(domaine, texte):
    """Un événement par fait : deux propositions d'une même phrase passent, pas deux citations qui se chevauchent."""
    saisie = saisie_demo()
    commun = {"categorie": "evenement_uchronique", "date_iso": None, "niveau": "complet", "description": "Fait."}
    saisie["evenements"].append({**commun, "citation": "avant la fin de l'après-midi", "entites": []})
    assert humain.verifie(saisie, texte, list(domaine.categories), list(domaine.types_entite)) == []
    saisie["evenements"].append({**commun, "citation": "la retraite vers Sainte-Menehould", "entites": []})
    bloquants, _ = _par_niveau(humain.verifie(saisie, texte, list(domaine.categories), list(domaine.types_entite)))
    assert "même passage que l'événement 3" in bloquants


def test_une_saisie_qui_ne_se_dit_pas_exhaustive_bloque(domaine, texte):
    saisie = saisie_demo()
    del saisie["exhaustive"]
    bloquants, _ = _par_niveau(humain.verifie(saisie, texte, list(domaine.categories), list(domaine.types_entite)))
    assert "`exhaustive` doit valoir true" in bloquants


def test_la_saisie_se_mesure_comme_une_passe_du_modele(texte):
    saisie = saisie_demo()
    saisie["evenements"].append({"citation": "absente du texte", "categorie": "evenement_historique"})
    extraction = humain.en_resultat(saisie, texte)
    # La citation introuvable est écartée, comme celle du modèle.
    assert len(extraction["evenements"]) == len(saisie["evenements"]) - 1
    reference = json.loads((ATELIER / "demo" / "valmy-1792.reference.json").read_text(encoding="utf-8"))
    mesure = humain.compare(extraction, DEMO, reference)
    assert mesure["rappel"] == 1.0 and mesure["precision"] == 1.0 and mesure["dates_exactes"] == 1.0


def test_le_chronometre_ferme_l_etape_ouverte_avant_d_en_ouvrir_une(tmp_path):
    fichier = tmp_path / "humain.csv"
    humain.chrono(fichier, "1412", "lecture", "R", datetime(2026, 11, 18, 9, 0))
    messages = humain.chrono(fichier, "1412", "saisie", "R", datetime(2026, 11, 18, 9, 40))
    assert messages[0] == "fermé : 1412 lecture, 40.0 min"
    humain.chrono(fichier, None, "stop", "R", datetime(2026, 11, 18, 11, 10, 30))
    lignes = humain.lit_temps(fichier)
    assert [(ligne["etape"], ligne["minutes"]) for ligne in lignes] == [("lecture", "40.0"), ("saisie", "90.5")]
    assert list(csv.reader(fichier.open(encoding="utf-8")))[0] == list(humain.COLONNES_TEMPS)
    assert humain.temps_par_etape(lignes, "1412") == {"lecture": 40.0, "saisie": 90.5}
    with pytest.raises(ValueError):
        humain.chrono(fichier, None, "saisie", "R", datetime(2026, 11, 18, 12, 0))
    # Une faute de frappe ne passe pas : ses minutes sortiraient de la méthode sans bruit.
    with pytest.raises(ValueError, match="étape inconnue"):
        humain.chrono(fichier, "1412", "lecure", "R", datetime(2026, 11, 18, 12, 0))
    assert len(humain.lit_temps(fichier)) == 2
    # L'écriture passe par un fichier voisin, remplacé d'un coup, qui ne reste pas.
    assert [f.name for f in tmp_path.iterdir()] == ["humain.csv"]


def test_les_minutes_saisies_a_la_main_l_emportent_sur_les_heures():
    assert humain.minutes({"minutes": "12,5", "debut": "2026-11-18T09:00", "fin": "2026-11-18T10:00"}) == 12.5
    assert humain.minutes({"minutes": "", "debut": "2026-11-18T09:00", "fin": "2026-11-18T10:00"}) == 60.0
    assert humain.minutes({"minutes": "", "debut": "2026-11-18T09:00", "fin": ""}) is None


def test_la_confrontation_donne_mediane_et_etendue_des_passes(tmp_path, texte):
    saisie = saisie_demo()
    empreinte = hashlib.sha256(DEMO.read_bytes()).hexdigest()
    # Trois fausses passes du modèle : toute la saisie, puis les deux premiers
    # événements, puis le premier seul.
    complet = humain.en_resultat(saisie, texte)["evenements"]
    for rang, garde in enumerate((len(complet), 2, 1)):
        dossier = tmp_path / "banc" / f"tour-{rang}"
        dossier.mkdir(parents=True)
        resultat = {"document": {"sha256": empreinte}, "evenements": complet[:garde]}
        (dossier / "resultat.json").write_text(json.dumps(resultat), encoding="utf-8")
    # Un résultat corrigé ou d'un autre document n'est pas une passe.
    (tmp_path / "banc" / "tour-0" / "resultat.corrige.json").write_text("{}", encoding="utf-8")
    autre = tmp_path / "banc" / "autre"
    autre.mkdir()
    (autre / "resultat.json").write_text(json.dumps({"document": {"sha256": "0" * 64}}), encoding="utf-8")
    passes = humain.passes_de(DEMO, [tmp_path / "banc"])
    assert len(passes) == 3
    temps = [
        {"scenario": "demo", "etape": "lecture", "minutes": "10"},
        {"scenario": "demo", "etape": "saisie", "minutes": "20"},
        {"scenario": "demo", "etape": "verification", "minutes": "5"},
    ]
    references = humain.references_de(DEMO, [ATELIER / "references"])
    assert references == []
    c = humain.confronte(saisie, DEMO, [ATELIER / "demo" / "valmy-1792.reference.json"], passes, temps)
    modele = c["modele_face_a_la_saisie"]
    assert modele["passes"] == 3
    total = len(complet)
    assert modele["rappel"] == {"mediane": round(2 / total, 3), "min": round(1 / total, 3), "max": 1.0}
    assert c["face_aux_references"][0]["humain"]["rappel"] == 1.0
    # La vérification est chronométrée, mais hors de la méthode seule.
    assert c["temps"]["methode_seule_min"] == 30.0
    assert "médiane [étendue]" in humain.rapport_markdown([c])


def test_la_commande_verifie_et_confronte(tmp_path, capsys):
    chemin = tmp_path / "demo.saisie.json"
    chemin.write_text(json.dumps(saisie_demo(), ensure_ascii=False), encoding="utf-8")
    assert main(["humain", "verifier", str(chemin), "--racine", str(ATELIER)]) == 0
    assert "recevable (0 bloquant(s), 0 alerte(s))" in capsys.readouterr().out
    # Une alerte seule laisse la saisie recevable ; un point bloquant fait échouer.
    saisie = saisie_demo()
    saisie["evenements"][0]["date_iso"] = "1799"
    chemin.write_text(json.dumps(saisie, ensure_ascii=False), encoding="utf-8")
    assert main(["humain", "verifier", str(chemin), "--racine", str(ATELIER)]) == 0
    assert "1 alerte(s)" in capsys.readouterr().out
    saisie["evenements"][0]["categorie"] = "inventee"
    chemin.write_text(json.dumps(saisie, ensure_ascii=False), encoding="utf-8")
    assert main(["humain", "verifier", str(chemin), "--racine", str(ATELIER)]) == 1
    assert "à reprendre" in capsys.readouterr().out
    sortie = tmp_path / "mesure"
    code = main(
        [
            "humain",
            "comparer",
            str(chemin),
            "--racine",
            str(ATELIER),
            "--passes",
            str(tmp_path),
            "--temps",
            str(tmp_path / "absent.csv"),
            "--sortie",
            str(sortie),
        ]
    )
    assert code == 0
    assert json.loads((sortie / "humain.json").read_text(encoding="utf-8"))[0]["mots"] > 0
    assert (sortie / "humain.md").is_file()


def test_les_gabarits_de_la_seance_sont_vides_et_pointent_sur_les_trois_documents(domaine):
    """Les trois scénarios fixés le 17 novembre 2026 : documents présents, brouillons à l'écart."""
    gabarits = sorted(SEANCE.glob("*.saisie.json"))
    assert [humain.numero_scenario(humain.charge_saisie(g)) for g in gabarits] == ["14-11", "2-10", "7-5"]
    for gabarit in gabarits:
        saisie = humain.charge_saisie(gabarit)
        assert saisie["evenements"] == [] and saisie["entites"] == [] and saisie["exhaustive"] is True
        document = humain.document_de(saisie, RACINE_DEPOT)
        # Aucun d'eux n'a de référence relue : sa saisie est la première écrite à l'aveugle.
        assert humain.references_de(document, [ATELIER / "references"]) == []
        assert len(humain.references_de(document, [ATELIER / "references" / "brouillons"])) == 1
    entete = (SEANCE / "humain.csv").read_text(encoding="utf-8").splitlines()
    assert entete == [",".join(humain.COLONNES_TEMPS)]


def test_des_passes_de_configurations_differentes_ne_s_agregent_pas(tmp_path):
    empreinte = hashlib.sha256(DEMO.read_bytes()).hexdigest()
    for rang, consigne in enumerate(("aaaa", "aaaa", "bbbb")):
        dossier = tmp_path / f"tour-{rang}"
        dossier.mkdir()
        resultat = {
            "document": {"sha256": empreinte},
            "modele": {"nom": "m", "parametres": {"temperature": 0}, "empreinte_consigne": consigne},
            "domaine": {"nom": "uchronies", "version": "0.6"},
            "evenements": [],
        }
        (dossier / "resultat.json").write_text(json.dumps(resultat), encoding="utf-8")
    with pytest.raises(ValueError, match="mêlent 2 configurations"):
        humain.passes_de(DEMO, [tmp_path])
    assert len(humain.passes_de(DEMO, [tmp_path / "tour-0", tmp_path / "tour-1"])) == 2
