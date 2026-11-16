"""Rapport d'assurance qualité d'un document, lisible par un humain.

Le rapport ne juge pas le texte : il dit ce qui a été extrait, ce qui a été
refusé et pourquoi, ce qui reste incertain, et ce qui demande une décision.
"""

from __future__ import annotations

from atelier.extraction import Mesures


def _ligne(evenement: dict) -> str:
    date = evenement["date"]["iso"] or "?"
    return f"- `{evenement['id']}` **{date}** [{evenement['categorie']}] {evenement['description']}"


def rapport_markdown(resultat: dict, mesures: Mesures) -> str:
    evenements = {e["id"]: e for e in resultat["evenements"]}
    doc = resultat["document"]
    lignes = [
        f"# Rapport de qualité — {doc['chemin']}",
        "",
        f"- Empreinte SHA-256 : `{doc['sha256']}`",
        f"- Modèle : `{resultat['modele']['nom']}` · domaine `{resultat['domaine']['nom']} "
        f"{resultat['domaine']['version']}` · atelier {resultat['atelier']}",
        f"- Segments : {mesures.segments} (dont {mesures.segments_en_cache} repris du cache, "
        f"{mesures.segments_rejetes} sans extraction valide)",
        f"- Appels au modèle : {mesures.appels} (+{mesures.tentatives_supplementaires} nouvelles tentatives), "
        f"{mesures.duree_machine_s:.1f} s, {mesures.jetons_entree} jetons en entrée, {mesures.jetons_sortie} en sortie",
        "",
    ]
    transcription = doc.get("transcription")
    if transcription:
        lignes += [
            f"- Transcription de `{transcription['source']}`, {transcription['pages']} page(s) : chaque citation est "
            "vérifiée contre le texte lu par le modèle, pas contre l'image, et renvoie à sa page."
            if transcription["alerte"] is None
            else f"- **Transcription sans renvoi aux pages** : {transcription['alerte']}.",
            "",
        ]
    lignes += [
        "## Bilan des vérifications déterministes",
        "",
        f"- Événements proposés : {mesures.evenements_proposes} · rejetés (citation introuvable) : "
        f"{mesures.evenements_rejetes} · retenus après fusion : {len(evenements)}",
        f"- Entités proposées : {mesures.entites_proposees} · rejetées : {mesures.entites_rejetees} · "
        f"distinctes retenues : {len(resultat['entites'])} · noms courts rattachés : "
        f"{sum(len(e['alias']) for e in resultat['entites'])}",
        f"- Dates retirées faute d'attestation : {mesures.dates_retirees}",
        f"- Dates ramenées à la précision que le texte écrit : {mesures.precisions_reduites}",
        f"- Citations à cheval sur deux phrases : {mesures.citations_a_cheval}",
        f"- Événements sans date citant plusieurs années : {mesures.dates_ecrasees}",
        f"- Doublons fusionnés : {mesures.doublons_fusionnes} · contradictions signalées : {mesures.contradictions}",
        "",
    ]
    if mesures.erreurs:
        lignes += ["## Erreurs du serveur", "", *[f"- {e}" for e in mesures.erreurs], ""]

    lignes += ["## Frise — ordre historique", ""]
    lignes += [_ligne(evenements[i]) for i in resultat["chronologie"]["ordre_historique"]] or [
        "- (aucun événement daté)"
    ]
    non_dates = resultat["chronologie"]["non_dates"]
    if non_dates:
        lignes += ["", "### Événements sans date attestée (ordre du récit)", ""]
        lignes += [_ligne(evenements[i]) for i in non_dates]
    historique = [i for i in resultat["chronologie"]["ordre_narratif"] if evenements[i]["date"]["iso"]]
    if historique != resultat["chronologie"]["ordre_historique"]:
        lignes += [
            "",
            "> L'ordre du récit diffère de l'ordre historique (retours en arrière ou anticipations) : "
            "la frise ci-dessus suit les dates, pas le texte.",
        ]

    # Aucune catégorie en dur ici : un doute du modèle se déclare dans `incertitude`.
    a_decider = [e for e in evenements.values() if e["alertes"] or e["incertitude"]]
    lignes += ["", "## À examiner par un humain", ""]
    if not a_decider:
        lignes.append("- Rien à signaler.")
    for e in a_decider:
        lignes.append(_ligne(e))
        if e["incertitude"]:
            lignes.append(f"  - incertitude déclarée : {e['incertitude']}")
        lignes += [f"  - {alerte}" for alerte in e["alertes"]]
        if any(p["correspondance"] == "normalisee" for p in e["provenances"]):
            lignes.append("  - citation retrouvée après normalisation (typographie ou casse différente)")

    rattachees = [e for e in resultat["entites"] if e["alias"]]
    if rattachees:
        # Le rattachement est une inférence du code, pas une vérification : il se relit.
        lignes += ["", "## Noms courts rattachés à une entité", ""]
        lignes += [f"- {e['nom']} ({e['type']}) ← {', '.join(e['alias'])}" for e in rattachees]

    if resultat["manques"]:
        lignes += ["", "## Informations absentes signalées", ""]
        lignes += [f"- (segment {m['segment']}) {m['texte']}" for m in resultat["manques"]]
    if resultat["rejets"]:
        lignes += ["", "## Éléments rejetés", ""]
        for r in resultat["rejets"]:
            libelle = (r["element"] or {}).get("description") or (r["element"] or {}).get("nom") or ""
            lignes.append(f"- (segment {r['segment']}, {r['nature']}) {r['motif']} : {libelle}")
    return "\n".join(lignes) + "\n"
