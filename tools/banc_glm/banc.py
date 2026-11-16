#!/usr/bin/env python3
"""Banc d'essai : un modèle auto-hébergé face aux scénarios de référence du corpus.

Le banc rejoue le prompt de production `prompt_scenario` — celui des Coulisses —
sur des fiches déjà développées, puis compare le texte obtenu au `scenario.md`
publié : contrôles mécaniques d'abord, jugement à l'aveugle ensuite. Il mesure
où le modèle décroche (faits, tenue sur la longueur, français, causalité) avant
de dimensionner une chaîne multi-agents.

Le point d'accès est n'importe quelle API compatible OpenAI (vLLM, Open WebUI…) :

    BANC_URL      base de l'API, sans `/chat/completions` (ex. https://hote/api ou https://hote/v1)
    BANC_CLE      clé d'API éventuelle
    BANC_MODELE   identifiant du modèle exposé
    BANC_JUGE_URL, BANC_JUGE_CLE, BANC_JUGE_MODELE   juge distinct (par défaut, le même)

Les sorties vont dans `tools/banc_glm/sorties/`, ignoré par Git.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from uchronies.site import SCENARIO_FILENAMES, SOURCE_DIR, Uchronie, charge_uchronies, prompt_scenario

ICI = Path(__file__).resolve().parent
SORTIES = ICI / "sorties"
DELAI_REQUETE = 4 * 3600

CADRE_BANC = """

Cadre de ce banc d'essai
Tu n'as accès ni au dépôt, ni aux outils, ni au web : ignore les consignes sur la fiche à mettre à jour, la vérification et le compte rendu. Réponds uniquement par le contenu Markdown complet du fichier `scenario.md`, de sa première ligne `# …` à la fin de la conclusion, sans aucun commentaire avant ni après."""

GRILLE = {
    "divergence": "La divergence est-elle unique, précise, datée, située et réellement possible dans le socle choisi ?",
    "causalite": "Chaque conséquence importante a-t-elle un mécanisme, des acteurs et une opposition identifiables, sans saut ni seconde divergence gratuite ?",
    "resistances": "Le récit montre-t-il des inerties, des coûts, des perdants et des effets imprévus ?",
    "exactitude": "Le socle historique est-il juste (dates, acteurs, institutions, chiffres), sans anachronisme ni fausse précision ?",
    "reel_et_branche": "Le texte distingue-t-il clairement l'histoire attestée de l'invention ?",
    "incarnation": "Personnes nommées, lois, lieux, scènes concrètes : le monde est-il habité plutôt que résumé ?",
    "personnages": "Les personnages fictifs et les collectifs sont-ils plausibles (époque, milieu, noms non génériques ni répétitifs) ?",
    "tenue": "Le texte tient-il sur toute sa longueur : chronologie cohérente, fils narratifs repris, état final qui découle du chapitre I ?",
    "etat_final": "L'état final est-il daté et assez concret pour qu'on puisse habiter ce présent alternatif ?",
    "francais": "Qualité de la langue française : précision, rythme, registre tenu, absence de tournures traduites ou de tics.",
}

CONSIGNE_JUGE = """Tu es un éditeur exigeant d'un atlas d'uchronies françaises. Tu compares deux versions, A et B, d'un même scénario écrit à partir de la même prémisse. Tu ignores qui les a écrites. Ne favorise ni la longueur, ni la position.

Méthode
1. Lis les deux textes en entier.
2. Pour chaque critère, relève dans chaque texte un ou deux exemples précis (citation courte ou passage situé), puis note de 1 à 10.
3. Signale les erreurs factuelles que tu identifies avec certitude, et seulement celles-là.
4. Désigne la version préférée et explique en trois phrases au plus pourquoi.

Critères
{criteres}

Prémisse
{premisse}

=== VERSION A ===
{a}

=== VERSION B ===
{b}

Réponds uniquement par un objet JSON de cette forme :
{{"criteres": {{"<critère>": {{"A": <note>, "B": <note>, "justification": "<texte>"}}}}, "erreurs_factuelles": {{"A": ["…"], "B": ["…"]}}, "preference": "A" | "B" | "egalite", "raison": "<texte>"}}"""


class ErreurBanc(RuntimeError):
    """Échec prévisible, rapporté sans trace d'appels Python."""


def point_acces(prefixe: str) -> tuple[str, str | None, str]:
    """Lit l'URL, la clé et le modèle d'un point d'accès dans l'environnement."""
    url = os.environ.get(f"{prefixe}_URL") or os.environ.get("BANC_URL")
    modele = os.environ.get(f"{prefixe}_MODELE") or os.environ.get("BANC_MODELE")
    cle = os.environ.get(f"{prefixe}_CLE") or os.environ.get("BANC_CLE")
    if not url or not modele:
        raise ErreurBanc("Renseignez BANC_URL et BANC_MODELE (voir l'en-tête du script).")
    return url.rstrip("/"), cle, modele


def requete(url: str, cle: str | None, charge: dict | None = None) -> dict:
    """Envoie une requête JSON (POST si une charge est fournie, sinon GET)."""
    entetes = {"Content-Type": "application/json"}
    if cle:
        entetes["Authorization"] = f"Bearer {cle}"
    donnees = json.dumps(charge).encode("utf-8") if charge is not None else None
    demande = urllib.request.Request(url, data=donnees, headers=entetes, method="POST" if donnees else "GET")
    try:
        with urllib.request.urlopen(demande, timeout=DELAI_REQUETE) as reponse:
            return json.loads(reponse.read().decode("utf-8"))
    except urllib.error.HTTPError as erreur:
        detail = erreur.read().decode("utf-8", errors="replace")[:2000]
        raise ErreurBanc(f"HTTP {erreur.code} sur {url}\n{detail}") from erreur
    except urllib.error.URLError as erreur:
        raise ErreurBanc(f"Point d'accès injoignable : {url} ({erreur.reason})") from erreur


def completion(prefixe: str, prompt: str, effort: str) -> tuple[str, dict]:
    """Appelle le modèle et retourne le texte final, débarrassé du raisonnement, et ses métadonnées."""
    url, cle, modele = point_acces(prefixe)
    debut = time.monotonic()
    reponse = requete(
        f"{url}/chat/completions",
        cle,
        {
            "model": modele,
            "messages": [{"role": "user", "content": prompt}],
            # Réglages de la fiche du modèle : échantillonnage de ses évaluations.
            "temperature": 1.0,
            "top_p": 0.95,
            "max_tokens": 128000,
            "reasoning_effort": effort,
        },
    )
    message = reponse["choices"][0]["message"]
    texte = re.sub(r"<think>.*?</think>", "", message.get("content") or "", flags=re.S).strip()
    meta = {
        "modele": modele,
        "effort": effort,
        "duree_s": round(time.monotonic() - debut),
        "usage": reponse.get("usage"),
        "fin": reponse["choices"][0].get("finish_reason"),
    }
    return texte, meta


def fiches(numeros: list[str]) -> list[Uchronie]:
    """Retrouve les fiches développées demandées, par numéro ou par slug."""
    corpus = {u.identifiant: u for u in charge_uchronies(SOURCE_DIR)}
    corpus |= {u.slug_editorial: u for u in corpus.values()}
    resultat = []
    for numero in numeros:
        uchronie = corpus.get(numero)
        if uchronie is None:
            raise ErreurBanc(f"Fiche introuvable : {numero}.")
        if reference(uchronie) is None:
            raise ErreurBanc(f"La fiche {numero} n'a pas de scénario de référence à comparer.")
        resultat.append(uchronie)
    return resultat


def reference(uchronie: Uchronie) -> Path | None:
    """Retourne le scénario publié, quel que soit son nom accepté."""
    return next((uchronie.dossier / nom for nom in SCENARIO_FILENAMES if (uchronie.dossier / nom).is_file()), None)


def premisse(uchronie: Uchronie) -> str:
    return uchronie.premisse_complete or uchronie.resume


def dossier_sortie(uchronie: Uchronie) -> Path:
    dossier = SORTIES / uchronie.identifiant
    dossier.mkdir(parents=True, exist_ok=True)
    return dossier


def generer(args: argparse.Namespace) -> None:
    for uchronie in fiches(args.numeros):
        cible = dossier_sortie(uchronie) / f"{args.etiquette}.md"
        if cible.exists() and not args.ecraser:
            print(f"{uchronie.identifiant} : {cible.name} existe déjà, ignoré (--ecraser pour refaire).")
            continue
        print(f"{uchronie.identifiant} — {uchronie.titre} : génération ({args.effort})…", flush=True)
        texte, meta = completion("BANC", prompt_scenario(uchronie, premisse(uchronie)) + CADRE_BANC, args.effort)
        if meta["fin"] == "length" or not texte:
            # Écrite, une réponse coupée ou vide serait jugée comme la vraie
            # sortie du modèle, et la passe suivante la sauterait en silence.
            echec = cible.with_name(f"{args.etiquette}.echec.json")
            echec.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
            motif = "réponse vide" if not texte else "réponse coupée (finish_reason = length)"
            print(f"  REFUSÉ : {motif}. Rien n'est écrit, métadonnées dans {echec.relative_to(ICI)}.")
            continue
        cible.write_text(texte + "\n", encoding="utf-8")
        cible.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  {len(texte.splitlines())} lignes en {meta['duree_s']} s → {cible.relative_to(ICI)}")


def mesures(texte: str) -> dict:
    """Contrôles déterministes du plan et du Markdown accepté par le site."""
    lignes = texte.splitlines()
    titres = [ligne for ligne in lignes if re.match(r"#{1,3} ", ligne)]
    chapitres = [t for t in titres if re.match(r"# [IVXLC]+\. ", t)]
    return {
        "lignes": len(lignes),
        "mots": len(texte.split()),
        "chapitres": len(chapitres),
        "divergence_I": any(t.startswith("# I. Le point de divergence") for t in titres),
        "etat_final": any(t.startswith("# État final") for t in titres),
        "conclusion": any(t.startswith("# Conclusion") for t in titres),
        "interdits": sum(
            bool(re.match(r"####|\s*\|.*\|\s*$", ligne) or re.search(r"</?[a-zA-Z][^>]*>", ligne)) for ligne in lignes
        ),
        "scenes_###": sum(t.startswith("### ") for t in titres),
    }


def controler(args: argparse.Namespace) -> None:
    for uchronie in fiches(args.numeros):
        versions = {"référence": reference(uchronie)}
        versions |= {p.stem: p for p in sorted(dossier_sortie(uchronie).glob("*.md"))}
        print(f"\n{uchronie.identifiant} — {uchronie.titre}")
        for nom, chemin in versions.items():
            m = mesures(chemin.read_text(encoding="utf-8"))
            print(f"  {nom:<14} " + "  ".join(f"{cle}={valeur}" for cle, valeur in m.items()))


def extrait_json(texte: str) -> dict:
    debut, fin = texte.find("{"), texte.rfind("}")
    if debut < 0 or fin < 0:
        raise ErreurBanc("Le juge n'a pas rendu de JSON.\n" + texte[:2000])
    try:
        return json.loads(texte[debut : fin + 1])
    except json.JSONDecodeError as erreur:
        raise ErreurBanc(f"Le JSON du juge est invalide ({erreur}).\n" + texte[:2000]) from erreur


def juger(args: argparse.Namespace) -> None:
    criteres = "\n".join(f"- {cle} : {question}" for cle, question in GRILLE.items())
    for uchronie in fiches(args.numeros):
        candidat = dossier_sortie(uchronie) / f"{args.etiquette}.md"
        if not candidat.is_file():
            raise ErreurBanc(f"Rien à juger : {candidat} n'existe pas (lancez d'abord `generer`).")
        textes = {
            "référence": reference(uchronie).read_text(encoding="utf-8"),
            args.etiquette: candidat.read_text(encoding="utf-8"),
        }
        # Deux passes en ordre inverse : le biais de position se compense au lieu de fausser le verdict.
        ordres = [list(textes), list(textes)[::-1]]
        random.shuffle(ordres)
        verdicts = []
        cible = dossier_sortie(uchronie) / f"juge-{args.etiquette}.json"
        for a, b in ordres:
            print(f"{uchronie.identifiant} : jugement (A = {a}, B = {b})…", flush=True)
            prompt = CONSIGNE_JUGE.format(criteres=criteres, premisse=premisse(uchronie), a=textes[a], b=textes[b])
            brut, meta = completion("BANC_JUGE", prompt, args.effort)
            verdicts.append({"A": a, "B": b, "meta": meta, "verdict": extrait_json(brut)})
            # Écrite dès qu'elle est rendue : un échec de la seconde passe ne
            # doit pas jeter la première, qui est longue et coûteuse.
            cible.write_text(json.dumps(verdicts, ensure_ascii=False, indent=2), encoding="utf-8")
        synthese(uchronie, verdicts)


def lit_note(valeur: object) -> float | None:
    """Une note du juge, qui écrit parfois « 8/10 » ou « 8,5 » au lieu d'un nombre."""
    if isinstance(valeur, int | float):
        return float(valeur)
    if not isinstance(valeur, str):
        return None
    try:
        return float(valeur.split("/")[0].strip().replace(",", "."))
    except ValueError:
        return None


def synthese(uchronie: Uchronie, verdicts: list[dict]) -> None:
    """Moyenne les notes des deux passes, par auteur démasqué."""
    notes: dict[str, dict[str, list[float]]] = {}
    preferences = []
    for passe in verdicts:
        for critere, detail in passe["verdict"].get("criteres", {}).items():
            if not isinstance(detail, dict):
                print(f"  critère illisible, ignoré : {critere} = {detail!r}")
                continue
            for lettre in ("A", "B"):
                note = lit_note(detail.get(lettre))
                if note is None:
                    print(f"  note illisible, ignorée : {critere} ({lettre}) = {detail.get(lettre)!r}")
                    continue
                notes.setdefault(passe[lettre], {}).setdefault(critere, []).append(note)
        choix = passe["verdict"].get("preference")
        preferences.append(passe.get(choix, "egalite") if choix in ("A", "B") else "egalite")
    print(f"\n{uchronie.identifiant} — {uchronie.titre}")
    for critere in GRILLE:
        ligne = "  ".join(
            f"{auteur}={sum(n.get(critere, [0])) / max(len(n.get(critere, [])), 1):.1f}" for auteur, n in notes.items()
        )
        print(f"  {critere:<16} {ligne}")
    print(f"  préférences : {', '.join(preferences)}")


def modeles(_: argparse.Namespace) -> None:
    url, cle, _modele = point_acces("BANC")
    for modele in requete(f"{url}/models", cle).get("data", []):
        print(modele.get("id"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sous = parser.add_subparsers(dest="commande", required=True)
    sous.add_parser("modeles", help="liste les modèles exposés par BANC_URL").set_defaults(action=modeles)
    for nom, action, aide in (
        ("generer", generer, "rejoue prompt_scenario sur des fiches développées"),
        ("controler", controler, "compare plan, longueur et Markdown aux références"),
        ("juger", juger, "jugement à l'aveugle, en deux passes croisées"),
    ):
        commande = sous.add_parser(nom, help=aide)
        commande.add_argument("numeros", nargs="+", help="numéros ou slugs de fiches développées")
        commande.add_argument("--etiquette", default="glm", help="nom de la version produite (glm)")
        commande.add_argument("--effort", default="max", choices=("low", "high", "max"), help="reasoning_effort (max)")
        commande.add_argument("--ecraser", action="store_true", help="régénère une version déjà produite")
        commande.set_defaults(action=action)
    args = parser.parse_args(argv)
    try:
        args.action(args)
    except ErreurBanc as erreur:
        print(erreur, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
