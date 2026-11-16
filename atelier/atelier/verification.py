"""Vérifications déterministes : rien de ce que le modèle affirme n'est cru sur parole.

- Une citation doit se retrouver dans le segment ; sinon l'élément est rejeté.
- Une date doit être attestée par le texte ; sinon elle est retirée.
- Une entité rattachée à un événement doit être nommée dans le segment.
- Les doublons se fusionnent ; les contradictions se signalent sans arbitrer.
"""

from __future__ import annotations

import re
import unicodedata

EQUIVALENCES = str.maketrans(
    {
        "’": "'",
        "‘": "'",
        "ʼ": "'",
        "«": '"',
        "»": '"',
        "“": '"',
        "”": '"',
        "–": "-",
        "—": "-",
        " ": " ",
        " ": " ",
        "…": "...",
    }
)
IGNORES = set("*_`")


def _forme(texte: str) -> tuple[str, list[int]]:
    """Texte réduit (casse, guillemets, espaces, emphase) et, pour chaque
    caractère réduit, sa position dans le texte d'origine."""
    reduit: list[str] = []
    positions: list[int] = []
    espace = False
    for i, caractere in enumerate(texte):
        if caractere in IGNORES:
            continue
        for c in unicodedata.normalize("NFC", caractere).translate(EQUIVALENCES).lower():
            if c.isspace():
                if espace or not reduit:
                    continue
                espace, c = True, " "
            else:
                espace = False
            reduit.append(c)
            positions.append(i)
    return "".join(reduit), positions


def localise(citation: str, texte: str) -> tuple[int, int, str] | None:
    """Position (début, fin, mode) d'une citation dans le texte, ou None.

    `exacte` : sous-chaîne littérale. `normalisee` : retrouvée en ignorant la
    casse, les variantes typographiques, l'emphase Markdown et les espaces.
    """
    citation = citation.strip()
    if not citation:
        return None
    debut = texte.find(citation)
    if debut >= 0:
        return debut, debut + len(citation), "exacte"
    cible, _ = _forme(citation)
    reduit, positions = _forme(texte)
    cible = cible.strip()
    trouve = reduit.find(cible) if cible else -1
    if trouve < 0:
        return None
    return positions[trouve], positions[trouve + len(cible) - 1] + 1, "normalisee"


def contient(texte: str, fragment: str) -> bool:
    return localise(fragment, texte) is not None


# Abréviations françaises dont le point ne termine pas une phrase, et initiales
# d'un seul caractère (« Léonard C. Chabrol »). « J.-C. » n'y figure pas : en fin
# de phrase il ne se distingue pas d'un « av. J.-C. » au milieu d'une phrase, et
# son point compte donc dès que la suite commence par une majuscule, ce qui est
# le cas fréquent. « av. J.-C. pour son épouse » ne compte pas.
ABREVIATIONS = frozenset("av apr etc cf ibid vol art chap fig no nos p pp m mme mlle mgr dr st ste env ca".split())
# Le signe peut être séparé du mot par une espace, fine ou insécable, comme le
# veut la typographie française pour « ? » et « ! », et suivi d'un guillemet
# fermant ou d'une parenthèse eux-mêmes séparés par une espace (« Il arrive. »
# Puis il part). Les points de suspension comptent comme une fin de phrase. La
# phrase suivante peut commencer par une majuscule, un chiffre ou un guillemet
# ouvrant, celui-ci suivi de son espace. Le motif s'arrête sur une anticipation,
# pour que deux coupures voisines — « av. J.-C. » suivi d'une nouvelle phrase —
# soient examinées l'une après l'autre.
_COUPURE = re.compile(r"(\S+?)\s*([.!?…]+)(?:\s*[\"»”’)\]]+)?(?=\s+[«“\"\'(]?\s*[0-9A-ZÀ-ÝŒ])")


def coupures_de_phrase(citation: str) -> int:
    """Nombre de frontières de phrase qu'une citation franchit.

    Une citation qui en franchit une pointe vers plus de texte que l'événement
    qu'elle atteste : la provenance devient grossière, et c'est au correcteur de
    la resserrer. Le code ne tranche pas quelle phrase porte l'événement — il ne
    peut pas le savoir — il signale seulement que la citation en couvre deux.
    """
    coupures = 0
    for trouve in _COUPURE.finditer(citation):
        mot = trouve.group(1).lower().strip("(«\"'“‘")
        if mot in ABREVIATIONS or (len(mot) == 1 and mot.isalpha()):
            continue
        coupures += 1
    return coupures


# Une année s'écrit ici en trois ou quatre chiffres, sauf avant notre ère où
# deux suffisent (« 43 av. J.-C. »). Un groupe de trois chiffres précédé d'un
# chiffre et d'une espace, fine ou insécable, est un séparateur de milliers
# français — « 1 500 hommes » ne cite aucune année.
_ANNEE = re.compile(
    r"(?<!\d)(?<!\d )(?<!\d\u202f)(?<!\d\u00a0)(\d{3,4})(?!\d)"
    r"|(?<!\d)(\d{1,2})(?=\s*av\.\s*J\.-C\.)"
)


def annees_citees(citation: str) -> set[int]:
    """Années que la citation écrit en chiffres, sans doublon.

    Sert à repérer la phrase qui énonce plusieurs faits datés : quand le modèle
    n'arrive pas à choisir entre les années d'une telle phrase, il rend un seul
    événement sans date, et les nœuds datés de la frise sont perdus en silence.
    """
    trouvees = set()
    for quatre, deux in _ANNEE.findall(citation):
        valeur = int(quatre or deux)
        if 1 <= valeur <= 2100:
            trouvees.add(valeur)
    return trouvees


def precision_de(iso: str) -> str:
    profondeur = iso.lstrip("-").count("-")
    return ("annee", "mois", "jour")[profondeur]


def annee(iso: str) -> int:
    signe = -1 if iso.startswith("-") else 1
    return signe * int(iso.lstrip("-").split("-")[0])


def date_attestee(date: dict, texte: str) -> bool:
    """Une date ISO est attestée si son année figure dans le segment
    (en chiffres), ou si sa formulation `texte` y figure telle quelle."""
    iso = date.get("iso")
    if not iso:
        return True
    if date.get("texte") and contient(texte, date["texte"]):
        valeur = abs(annee(iso))
        return str(valeur) in date["texte"] or re.search(rf"\b{valeur}\b", texte) is not None
    return re.search(rf"\b{abs(annee(iso))}\b", texte) is not None


MOIS = tuple("janvier fevrier mars avril mai juin juillet aout septembre octobre novembre decembre".split())


def _sans_accents(texte: str) -> str:
    decompose = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in decompose if not unicodedata.combining(c))


def precision_attestee(iso: str, formulations: list[str]) -> str:
    """Précision la plus fine que les formulations écrivent pour cette date.

    `date_attestee` ne vérifie que l'année : un mois ou un jour ajouté par le
    modèle passerait sans elle. « 1761 à 1774 » rendu `1761-12-31`, « 1693-1694 »
    rendu `1693-10` (diagnostic § 5). Le mois est attesté par son nom, ou par
    l'écriture `aaaa-mm` ou `mm/aaaa`, donc aussi `jj/mm/aaaa` ; un `jj/mm` sans
    année n'atteste rien, puisque « 1/3 des bêtes » s'écrit de même. Le jour, une
    fois le mois attesté, l'est par son nombre devant le nom du mois (« 1er »
    pour le premier), ou par l'écriture `jj/mm` ou `aaaa-mm-jj`.
    """
    precision = precision_de(iso)
    if precision == "annee":
        return "annee"
    morceaux = iso.lstrip("-").split("-")
    an, mois = morceaux[0].lstrip("0") or "0", int(morceaux[1])
    nom = MOIS[mois - 1] if 1 <= mois <= 12 else None
    textes = [_sans_accents(f) for f in formulations if f]
    numerique = rf"(?<!\d)(?:0?{mois}/0*{an}|0*{an}-0?{mois})(?!\d)"
    if nom is None or not any(re.search(rf"\b{nom}\b", t) or re.search(numerique, t) for t in textes):
        return "annee"
    if precision == "mois":
        return "mois"
    jour = int(morceaux[2])
    premier = r"1er|1" if jour == 1 else str(jour)
    du_jour = (
        rf"(?<!\d)0?(?:{premier})\s+{nom}\b",
        rf"(?<!\d)0?{jour}/0?{mois}(?!\d)",
        rf"(?<!\d)0*{an}-0?{mois}-0?{jour}(?!\d)",
    )
    return "jour" if any(re.search(m, t) for m in du_jour for t in textes) else "mois"


def tronque(iso: str, precision: str) -> str:
    """La date ISO ramenée à la précision donnée : `1761-12-31` → `1761`."""
    signe = "-" if iso.startswith("-") else ""
    morceaux = iso.lstrip("-").split("-")
    return signe + "-".join(morceaux[: ("annee", "mois", "jour").index(precision) + 1])


def cle_tri(iso: str) -> tuple[int, int, int]:
    morceaux = iso.lstrip("-").split("-")
    mois = int(morceaux[1]) if len(morceaux) > 1 else 0
    jour = int(morceaux[2]) if len(morceaux) > 2 else 0
    return annee(iso), mois, jour


MOTS_VIDES = set(
    "le la les l un une des de du d et à au aux en dans par pour sur avec sans que qui ne pas se sa son ses il elle est".split()
)


def mots(texte: str) -> set[str]:
    reduit, _ = _forme(texte)
    return {m for m in re.findall(r"\w+", reduit) if m not in MOTS_VIDES and len(m) > 2}


def similarite(a: str, b: str) -> float:
    ma, mb = mots(a), mots(b)
    return len(ma & mb) / len(ma | mb) if ma and mb else 0.0


def chevauche(p: dict, q: dict) -> bool:
    return p["debut"] < q["fin"] and q["debut"] < p["fin"]
