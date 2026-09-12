"""Injecte les prémisses atomiques d'un document Markdown dans les fiches JSON.

Le document source est structuré avec des titres de niveau 3, suivis de
``**Prémisse.**`` et de ``**Conception.**``. Le script ne modifie une fiche que
lorsque son titre correspond sans ambiguïté à un titre du document (après
normalisation typographique). Il est volontairement en simulation par défaut.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from difflib import get_close_matches
from pathlib import Path

TITRE = re.compile(r"^### (?P<titre>.+?)\s*$", re.MULTILINE)
PREMISSE = re.compile(r"^\*\*Prémisse\.\*\* (?P<texte>.+?)\s*$", re.MULTILINE)
CONCEPTION = re.compile(r"^\*\*Conception\.\*\* (?P<texte>.+?)\s*$", re.MULTILINE)

# Les titres de la note éditoriale ont parfois été resserrés avant la création
# des répertoires. Ces correspondances sont explicites afin qu'aucune proximité
# lexicale ne décide silencieusement de la fiche à modifier.
ALIAS_TITRES = {
    "Maysaloun": "Maysaloun tourne autrement",
    "Il n’y a pas de premier coup d’État": "Le premier coup d’État n’a pas lieu",
    "La victoire du 5:5:3": "Le 5:5:3 devient doctrine",
    "Le 26 février n’a jamais commencé": "Le 26 février est éventé",
    "Panipat": "Les Marathes gagnent Panipat",
    "Le chữ Nôm devient l’écriture de l’État": "Le chữ Nôm devient écriture d’État",
    "Pas de propriété personnelle de Léopold": "Pas d’État personnel de Léopold II",
    "Des officiers congolais en 1950": "Des officiers congolais avant l’indépendance",
    "Lumumba arrive vivant à Stanleyville": "Lumumba atteint Stanleyville",
    "1948, deux sièges de plus": "1948 bascule de deux sièges",
    "Le canal est colombien": "Le canal reste colombien",
    "Les élections de 1970 ne sentent pas la fraude": "Les élections de 1970 sont irréprochables",
    "L’école éthique": "La politique éthique est prise au sérieux",
    "François-Joseph signe": "François-Joseph accepte l’Okolie",
    "Bulatović dit non": "Podgorica rompt tôt avec Milošević",
    "Le Shabdrung désigne son successeur": "Le Shabdrung règle sa succession",
    "Personne n’appelle les Anglais à Cooch Behar": "Personne n’appelle les Britanniques à Cooch Behar",
    "Ugyen Wangchuck devient médiateur de l’Himalaya": "Ugyen Wangchuck devient médiateur permanent",
    "Port-Vila, Bruxelles de la Mélanésie": "Port-Vila devient Bruxelles de la Mélanésie",
    "La pénicilline ne tue pas le roi": "Mutara III survit en 1959",
    "Arusha est appliqué en septembre": "Arusha est appliqué dès 1993",
    "Il pleut encore cinquante ans sur Tiwanaku": "Il pleut encore sur Tiwanaku",
    "Paz Estenssoro rentre chez lui": "Paz Estenssoro passe la main",
    "Le gouverneur prend le bateau pour Castries": "Le gouverneur s’installe à Castries",
    "Garibaldi invente la neutralité saint-marinaise": "Garibaldi invente la neutralité",
    "Charlotte est reconnue en 1911": "Charlotte est reconnue plus tôt",
    "Les cinquante gendarmes restent chez eux": "Les gendarmes restent chez eux",
    "Aquí Radio Andorra": "Radio Andorra devient la voix des Pyrénées",
    "Brazzaville reste une ville de l’intérieur": "Brazzaville reste une ville intérieure",
    "On met un camion sur la piste": "Trois camions sur la piste",
    "Pritchard ne fait pas expulser les deux prêtres": "Pritchard ne fait pas expulser les prêtres",
    "Destremau ne brûle pas assez vite le charbon": "Le charbon ne brûle pas",
    "Les deux villes ne font plus qu’un corps": "Les deux villes ne font qu’un corps",
    "L’université de Strasbourg prend le mauvais train": "Strasbourg prend le mauvais train",
    "La SNCF ne ferme jamais les ateliers": "La SNCF garde les ateliers",
    "Le navire de Goa arrive en janvier": "Le navire de Goa arrive à temps",
    "Ahmed Pacha revient mourir chez lui": "Ahmed Pacha revient à Bonneval",
    "Le quatrième mandat de Léon Lebreau": "Le quatrième mandat de Léon Lebreau — « Le progrès gagne à Meuzac »",
}

# La source demande expressément une preuve documentaire avant d'ajouter cette
# piste au corpus ; aucune fiche n'a donc été créée pour elle.
TITRES_ECARTES = {"Le Lycium de Gohory"}


@dataclass(frozen=True)
class Entree:
    """Une prémisse et sa note de conception extraites du document source."""

    titre: str
    premisse: str
    conception: str


def normalise(texte: str) -> str:
    """Compare des titres sans tenir compte de la casse, des accents ou de la ponctuation."""
    decomposé = unicodedata.normalize("NFD", texte.casefold())
    sans_accents = "".join(caractere for caractere in decomposé if unicodedata.category(caractere) != "Mn")
    return "".join(caractere for caractere in sans_accents if caractere.isalnum())


def extrait_entrees(source: Path) -> list[Entree]:
    """Extrait les triplets titre, prémisse et conception du Markdown fourni."""
    texte = source.read_text(encoding="utf-8")
    entrees: list[Entree] = []
    for titre in TITRE.finditer(texte):
        debut = titre.end()
        suivant = TITRE.search(texte, debut)
        bloc = texte[debut : suivant.start() if suivant else len(texte)]
        premisse = PREMISSE.search(bloc)
        conception = CONCEPTION.search(bloc)
        if premisse is None or conception is None:
            raise ValueError(f"{titre.group('titre')} : prémisse ou conception absente.")
        entrees.append(
            Entree(
                titre=titre.group("titre"),
                premisse=premisse.group("texte").strip(),
                conception=conception.group("texte").strip(),
            )
        )
    if not entrees:
        raise ValueError("Aucune prémisse n'a été trouvée dans le document source.")
    return entrees


def indexe_fiches(racine: Path) -> dict[str, Path]:
    """Retourne les fiches JSON indexées par leur titre normalisé."""
    index: dict[str, Path] = {}
    for fiche in racine.glob("scenarios_par_classe/**/fiche.yaml"):
        texte = fiche.read_text(encoding="utf-8")
        if not texte.lstrip().startswith("{"):
            continue
        metadata = json.loads(texte)
        cle = normalise(str(metadata["titre"]))
        if cle in index:
            raise ValueError(f"Titre ambigu : {metadata['titre']!r} est présent dans {index[cle]} et {fiche}.")
        index[cle] = fiche
    return index


def remplace_fiche(fiche: Path, entree: Entree) -> None:
    """Met à jour uniquement la prémisse détaillée et sa directive de conception."""
    texte = fiche.read_text(encoding="utf-8")
    for cle, valeur in {
        "premisse_complete": entree.premisse,
        "notes_conception": entree.conception,
    }.items():
        motif = re.compile(rf'("{re.escape(cle)}"\s*:\s*)"(?:[^"\\]|\\.)*"')
        texte, nombre = motif.subn(rf"\g<1>{json.dumps(valeur, ensure_ascii=False)}", texte, count=1)
        if nombre != 1:
            raise ValueError(f"{fiche} : champ JSON {cle!r} absent ou ambigu.")
    fiche.write_text(texte, encoding="utf-8", newline="\n")


def arguments() -> argparse.Namespace:
    """Définit l'interface de la commande."""
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument("source", type=Path, help="Document Markdown qui contient les prémisses.")
    analyseur.add_argument(
        "--racine", type=Path, default=Path.cwd(), help="Racine du dépôt (défaut : répertoire courant)."
    )
    analyseur.add_argument(
        "--appliquer", action="store_true", help="Écrit les changements ; sinon, affiche seulement le bilan."
    )
    return analyseur.parse_args()


def main() -> int:
    """Contrôle les correspondances puis applique la mise à jour demandée."""
    sys.stdout.reconfigure(encoding="utf-8")
    args = arguments()
    entrees = extrait_entrees(args.source)
    fiches = indexe_fiches(args.racine)
    entrees_ecartees = [entree for entree in entrees if entree.titre in TITRES_ECARTES]
    entrees_a_mettre_a_jour = [entree for entree in entrees if entree.titre not in TITRES_ECARTES]
    cibles = {
        entree.titre: normalise(ALIAS_TITRES.get(entree.titre, entree.titre)) for entree in entrees_a_mettre_a_jour
    }
    introuvables = [entree for entree in entrees_a_mettre_a_jour if cibles[entree.titre] not in fiches]
    if introuvables:
        for entree in introuvables:
            suggestions = get_close_matches(normalise(entree.titre), fiches, n=3, cutoff=0.45)
            titres = [json.loads(fiches[suggestion].read_text(encoding="utf-8"))["titre"] for suggestion in suggestions]
            print(f"Titre source introuvable : {entree.titre} (candidats : {', '.join(titres) or 'aucun'})")
        return 1

    if args.appliquer:
        for entree in entrees_a_mettre_a_jour:
            remplace_fiche(fiches[cibles[entree.titre]], entree)
        print(f"{len(entrees_a_mettre_a_jour)} fiches mises à jour.")
    else:
        print(
            f"Simulation : {len(entrees_a_mettre_a_jour)} fiches seraient mises à jour"
            f"; {len(entrees_ecartees)} piste reste écartée. Ajoutez --appliquer pour écrire."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
