"""Lecture des documents et segmentation à positions exactes.

Chaque segment connaît sa position (début, fin) dans le texte du document :
c'est ce qui permet ensuite de rattacher chaque citation à un endroit précis.
La segmentation est déterministe : même document, mêmes segments.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

EXTENSIONS_TEXTE = {".txt", ".md", ".markdown"}
SEPARATEUR_PAGE = "\n\n"


@dataclass(frozen=True)
class Segment:
    index: int
    debut: int
    fin: int
    texte: str
    titre: str | None


@dataclass
class Document:
    chemin: Path
    sha256: str
    texte: str
    pages: list[int] = field(default_factory=list)  # position de début de chaque page (PDF)

    def page_de(self, position: int) -> int | None:
        """Numéro de page (à partir de 1) d'une position, pour un PDF."""
        if not self.pages:
            return None
        numero = 0
        for numero, debut in enumerate(self.pages, start=1):
            if debut > position:
                return numero - 1
        return numero


def normalise(texte: str) -> str:
    """Forme canonique du texte : NFC et fins de ligne Unix."""
    return unicodedata.normalize("NFC", texte.replace("\r\n", "\n").replace("\r", "\n"))


def charge_document(chemin: Path) -> Document:
    brut = chemin.read_bytes()
    empreinte = hashlib.sha256(brut).hexdigest()
    suffixe = chemin.suffix.lower()
    if suffixe in EXTENSIONS_TEXTE:
        return Document(chemin, empreinte, normalise(brut.decode("utf-8")))
    if suffixe == ".pdf":
        return _charge_pdf(chemin, empreinte)
    raise ValueError(f"Format non pris en charge : {chemin.suffix} (TXT, Markdown ou PDF).")


def _charge_pdf(chemin: Path, empreinte: str) -> Document:
    try:
        from pypdf import PdfReader
    except ImportError as erreur:  # dépendance facultative
        raise ValueError('La lecture des PDF demande pypdf : pip install -e ".[pdf]".') from erreur
    morceaux, pages, position = [], [], 0
    for page in PdfReader(chemin).pages:
        texte = normalise(page.extract_text() or "")
        pages.append(position)
        morceaux.append(texte)
        position += len(texte) + len(SEPARATEUR_PAGE)
    texte = SEPARATEUR_PAGE.join(morceaux)
    if not texte.strip():
        raise ValueError(
            f"{chemin} ne contient pas de texte extractible (PDF scanné ?) : transcrivez-le d'abord avec `atelier transcrire`."
        )
    return Document(chemin, empreinte, texte, pages)


TITRE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
# Entre le chapitre et le sous-titre le plus fin, dans le contexte donné au modèle.
SEPARATEUR_TITRE = " › "


def chemin_des_titres(hierarchie: list[tuple[int, str]]) -> str | None:
    """Les titres en vigueur, du plus général au plus fin."""
    return SEPARATEUR_TITRE.join(titre for _, titre in hierarchie) or None


def _paragraphes(texte: str) -> list[tuple[int, int]]:
    """Positions des paragraphes, séparés par une ligne vide ou un titre Markdown."""
    blocs, debut = [], None
    position = 0
    for ligne in texte.splitlines(keepends=True):
        vide = not ligne.strip()
        titre = TITRE.match(ligne.strip()) is not None
        if (vide or titre) and debut is not None:
            blocs.append((debut, position))
            debut = None
        if titre:
            blocs.append((position, position + len(ligne)))
        elif not vide and debut is None:
            debut = position
        position += len(ligne)
    if debut is not None:
        blocs.append((debut, position))
    return blocs


def _decoupe_long(texte: str, debut: int, fin: int, maximum: int) -> list[tuple[int, int]]:
    """Coupe un paragraphe trop long en fin de phrase, sinon brutalement."""
    morceaux = []
    while fin - debut > maximum:
        fenetre = texte[debut : debut + maximum]
        coupe = max(fenetre.rfind(". "), fenetre.rfind("! "), fenetre.rfind("? "))
        coupe = debut + coupe + 2 if coupe > maximum // 2 else debut + maximum
        morceaux.append((debut, coupe))
        debut = coupe
    morceaux.append((debut, fin))
    return morceaux


def segmente(document: Document, maximum: int = 6000) -> list[Segment]:
    """Regroupe les paragraphes en segments d'au plus `maximum` caractères.

    Un segment ne commence jamais au milieu d'un paragraphe (sauf paragraphe
    plus long que le maximum) et retient toute la hiérarchie des titres en
    vigueur, du chapitre au sous-titre le plus fin. Retenir le seul dernier
    titre ferait perdre le chapitre dès le premier sous-titre : sur le corpus
    Uchronies, 83 % des segments annonçaient ainsi un sous-titre à la place du
    chapitre qui les contient.
    """
    texte = document.texte
    blocs = [m for d, f in _paragraphes(texte) for m in _decoupe_long(texte, d, f, maximum)]
    segments: list[Segment] = []
    hierarchie: list[tuple[int, str]] = []
    debut = fin = None
    titre_segment: str | None = None

    def ferme() -> None:
        if debut is not None:
            segments.append(Segment(len(segments), debut, fin, texte[debut:fin], titre_segment))

    for d, f in blocs:
        correspondance = TITRE.match(texte[d:f].strip())
        if debut is not None and f - debut > maximum:
            ferme()
            debut = None
        # Le titre est pris en compte avant l'ouverture du segment : un segment
        # qui commence par un titre annonce celui-là, pas celui qui précède.
        if correspondance:
            niveau = len(correspondance.group(1))
            while hierarchie and hierarchie[-1][0] >= niveau:
                hierarchie.pop()
            hierarchie.append((niveau, correspondance.group(2)))
        if debut is None:
            debut, titre_segment = d, chemin_des_titres(hierarchie)
        fin = f
    ferme()
    return segments
