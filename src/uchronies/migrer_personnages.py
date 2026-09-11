"""Éclate le référentiel `personnages.yaml` en une fiche par personnage."""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .migrer import ecrit_fiche, slugifie
from .site import SOURCE_DIR

APOSTROPHES = {"’": "'", "ʼ": "'"}


def slugifie_nom(nom: str) -> str:
    """Slugifie un nom en neutralisant d'abord les apostrophes typographiques."""
    for ancienne, nouvelle in APOSTROPHES.items():
        nom = nom.replace(ancienne, nouvelle)
    return slugifie(nom)


@dataclass
class Candidat:
    """Un personnage pressenti, avec tous les libellés qui le désignent."""

    slug: str
    libelles: dict[str, int] = field(default_factory=dict)
    wikipedia: dict[str, str] = field(default_factory=dict)

    @property
    def occurrences(self) -> int:
        return sum(self.libelles.values())

    @property
    def nom(self) -> str:
        """Retient le libellé référencé, puis le plus cité, puis le plus accentué."""
        return sorted(
            self.libelles,
            key=lambda libelle: (
                libelle not in self.wikipedia,
                -self.libelles[libelle],
                -sum(caractere > "\x7f" for caractere in libelle),
                libelle,
            ),
        )[0]

    @property
    def alias(self) -> list[str]:
        return sorted(libelle for libelle in self.libelles if libelle != self.nom)

    @property
    def lien(self) -> str | None:
        return self.wikipedia.get(self.nom) or next(iter(self.wikipedia.values()), None)


def lit_referentiel(chemin: Path) -> dict[str, str]:
    """Lit l'ancien référentiel global, s'il existe encore."""
    if not chemin.is_file():
        return {}
    contenu = yaml.safe_load(chemin.read_text(encoding="utf-8")) or []
    return {str(entree["nom"]): str(entree["wikipedia"]) for entree in contenu}


def rassemble_candidats(fiches: list[Path], referentiel: dict[str, str]) -> dict[str, Candidat]:
    """Regroupe par slug les noms cités par les fiches et ceux du référentiel."""
    candidats: dict[str, Candidat] = {}
    for libelle in referentiel:
        slug = slugifie_nom(libelle)
        candidats.setdefault(slug, Candidat(slug)).libelles.setdefault(libelle, 0)
    for fiche in fiches:
        metadata = yaml.safe_load(fiche.read_text(encoding="utf-8")) or {}
        for libelle in (metadata.get("entites") or {}).get("personnages") or []:
            slug = slugifie_nom(str(libelle))
            candidat = candidats.setdefault(slug, Candidat(slug))
            candidat.libelles[str(libelle)] = candidat.libelles.get(str(libelle), 0) + 1
    for candidat in candidats.values():
        candidat.wikipedia = {libelle: referentiel[libelle] for libelle in candidat.libelles if libelle in referentiel}
    return candidats


def merite_une_fiche(candidat: Candidat) -> bool:
    """Un personnage documenté, ou récurrent, quitte le texte libre."""
    return bool(candidat.wikipedia) or candidat.occurrences >= 2


def compose_fiche(candidat: Candidat) -> dict[str, object]:
    """Construit la fiche minimale d'un personnage, sans rien inventer."""
    fiche: dict[str, object] = {"schema_version": 1, "slug": candidat.slug, "nom": candidat.nom}
    if candidat.alias:
        fiche["alias"] = candidat.alias
    fiche["fictif"] = not candidat.wikipedia
    if candidat.lien:
        fiche["liens"] = {"wikipedia": candidat.lien}
    return fiche


def bloc_yaml(cle: str, valeurs: list[str], indentation: int, indentation_item: int) -> str:
    """Rend une clé et sa séquence, en respectant l'indentation d'origine."""
    items = yaml.safe_dump(valeurs, allow_unicode=True, default_flow_style=False, width=10000).splitlines()
    marge = " " * indentation_item
    return f"{' ' * indentation}{cle}:\n" + "".join(f"{marge}{item}\n" for item in items)


def reecrit_entites(texte: str, slugs: list[str], libres: list[str]) -> str:
    """Remplace la seule séquence `personnages` d'une fiche, sans toucher au reste."""
    lignes = texte.splitlines(keepends=True)
    positions = [i for i, ligne in enumerate(lignes) if re.match(r"^\s+personnages:", ligne)]
    if not positions:
        raise ValueError("bloc `entites.personnages` introuvable")
    if len(positions) > 1:
        # YAML ne retient que le dernier bloc d'une clé dupliquée : migrer le premier
        # laisserait la fiche dans un état incohérent et silencieusement faux.
        raise ValueError("bloc `entites.personnages` dupliqué : retirez le bloc périmé avant de migrer")
    debut = positions[0]
    indentation = len(re.match(r"^(\s*)", lignes[debut]).group(1))

    def fin_de_sequence(depart: int) -> int:
        """Retourne la ligne qui suit la séquence ouverte par la clé en `depart`."""
        fin = depart + 1
        while fin < len(lignes):
            ligne = lignes[fin]
            if not ligne.strip():
                break
            marge = len(re.match(r"^(\s*)", ligne).group(1))
            if marge > indentation or (marge == indentation and ligne.lstrip().startswith("- ")):
                fin += 1
                continue
            break
        return fin

    fin = fin_de_sequence(debut)
    # Le bloc `personnages_libres` existant est réécrit lui aussi : le laisser en
    # place dupliquerait la clé, et YAML n'en retiendrait silencieusement qu'une.
    if fin < len(lignes) and re.match(r"^\s+personnages_libres:", lignes[fin]):
        fin = fin_de_sequence(fin)
    indentation_item = indentation
    for ligne in lignes[debut + 1 : fin]:
        if ligne.lstrip().startswith("- "):
            indentation_item = len(re.match(r"^(\s*)", ligne).group(1))
            break
    remplacement = ""
    if slugs:
        remplacement += bloc_yaml("personnages", slugs, indentation, indentation_item)
    if libres:
        remplacement += bloc_yaml("personnages_libres", libres, indentation, indentation_item)
    if not remplacement:
        return texte
    return "".join(lignes[:debut]) + remplacement + "".join(lignes[fin:])


def main() -> None:
    parser = argparse.ArgumentParser(description="Éclate personnages.yaml en fiches individuelles.")
    parser.add_argument("--source", type=Path, default=SOURCE_DIR, help="dossier scenarios_par_classe à migrer")
    parser.add_argument("--appliquer", action="store_true", help="écrit les fiches et réécrit les scénarios")
    args = parser.parse_args()
    source = args.source.resolve()
    racine = source.parent
    referentiel_ancien = racine / "personnages.yaml"
    dossier = racine / "personnages"
    fiches = sorted(source.glob("*/*/fiche.yaml"))
    if not referentiel_ancien.is_file():
        # Sans référentiel, une seconde passe prendrait les slugs déjà écrits pour des
        # noms et rétrograderait la moitié du corpus en texte libre.
        print(f"Rien à migrer : {referentiel_ancien} a déjà été éclaté en fiches individuelles.")
        return
    referentiel = lit_referentiel(referentiel_ancien)
    candidats = rassemble_candidats(fiches, referentiel)
    retenus = {slug: candidat for slug, candidat in candidats.items() if merite_une_fiche(candidat)}
    par_libelle = {libelle: slug for slug, candidat in retenus.items() for libelle in candidat.libelles}

    if args.appliquer:
        for slug, candidat in sorted(retenus.items()):
            (dossier / slug).mkdir(parents=True, exist_ok=True)
            ecrit_fiche(dossier / slug / "fiche.yaml", compose_fiche(candidat))

    reecrites = 0
    refusees: list[str] = []
    for fiche in fiches:
        texte = fiche.read_text(encoding="utf-8")
        metadata = yaml.safe_load(texte) or {}
        libelles = [str(libelle) for libelle in (metadata.get("entites") or {}).get("personnages") or []]
        if not libelles:
            continue
        slugs = list(dict.fromkeys(par_libelle[libelle] for libelle in libelles if libelle in par_libelle))
        libres = [libelle for libelle in libelles if libelle not in par_libelle]
        try:
            nouveau = reecrit_entites(texte, slugs, libres)
        except ValueError as erreur:
            refusees.append(f"{fiche}: {erreur}")
            continue
        if nouveau == texte:
            continue
        reecrites += 1
        if args.appliquer:
            fiche.write_text(nouveau, encoding="utf-8", newline="")

    if args.appliquer and referentiel_ancien.is_file():
        referentiel_ancien.unlink()

    a_qualifier = sorted(slug for slug, candidat in retenus.items() if not candidat.wikipedia)
    fusions = {slug: candidat.alias for slug, candidat in retenus.items() if candidat.alias}
    libres_restants = {
        libelle for slug, candidat in candidats.items() if slug not in retenus for libelle in candidat.libelles
    }
    action = "écrite(s)" if args.appliquer else "à écrire"
    print(f"{len(retenus)} fiche(s) de personnage {action} dans {dossier}.")
    print(f"{reecrites} fiche(s) de scénario réécrite(s), {len(libres_restants)} nom(s) laissé(s) en texte libre.")
    for slug, alias in sorted(fusions.items()):
        print(f"  fusion : {slug} <- {', '.join(alias)}")
    if a_qualifier:
        print(f"À qualifier à la main ({len(a_qualifier)} fiche(s) créée(s) avec `fictif: true`) :")
        for slug in a_qualifier:
            print(f"  {slug}")
    if refusees:
        raise ValueError("Fiche(s) de scénario non migrée(s) :\n" + "\n".join(refusees))


if __name__ == "__main__":
    main()
