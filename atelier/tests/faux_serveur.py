"""Faux serveur compatible OpenAI, pour tester l'atelier de bout en bout sans GPU.

Il écoute réellement en HTTP sur 127.0.0.1 : le client, le réseau local, la
sérialisation et les erreurs sont donc exercés comme face à vLLM. Seul le
« modèle » est remplacé par une fonction déterministe.
"""

from __future__ import annotations

import json
import threading
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class FauxServeur:
    def __init__(self, repondeur: Callable[[dict], str]) -> None:
        self.repondeur = repondeur
        self.requetes: list[dict] = []
        serveur = self

        class Gestionnaire(BaseHTTPRequestHandler):
            def log_message(self, *_: object) -> None:
                pass

            def _envoie(self, code: int, corps: dict) -> None:
                donnees = json.dumps(corps).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(donnees)))
                self.end_headers()
                self.wfile.write(donnees)

            def do_GET(self) -> None:
                self._envoie(200, {"data": [{"id": "faux-modele"}]})

            def do_POST(self) -> None:
                charge = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                serveur.requetes.append(charge)
                texte = serveur.repondeur(charge)
                self._envoie(
                    200,
                    {
                        "choices": [{"message": {"content": texte}, "finish_reason": "stop"}],
                        "usage": {"prompt_tokens": len(json.dumps(charge)) // 4, "completion_tokens": len(texte) // 4},
                    },
                )

        self._http = ThreadingHTTPServer(("127.0.0.1", 0), Gestionnaire)
        self.url = f"http://127.0.0.1:{self._http.server_port}/v1"

    def __enter__(self) -> FauxServeur:
        threading.Thread(target=self._http.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *_: object) -> None:
        self._http.shutdown()
        self._http.server_close()


class ServeurBrut:
    """Serveur qui répond 200 avec un corps arbitraire : page HTML d'un
    intermédiaire, JSON sans `choices`. Le client doit en faire une
    `ErreurServeur`, donc un segment réessayé puis rejeté, et non un plantage.
    """

    def __init__(self, corps: str, type_contenu: str = "text/html") -> None:
        class Gestionnaire(BaseHTTPRequestHandler):
            def log_message(self, *_: object) -> None:
                pass

            def _envoie(self) -> None:
                if self.headers.get("Content-Length"):
                    self.rfile.read(int(self.headers["Content-Length"]))
                donnees = corps.encode()
                self.send_response(200)
                self.send_header("Content-Type", type_contenu)
                self.send_header("Content-Length", str(len(donnees)))
                self.end_headers()
                self.wfile.write(donnees)

            do_GET = _envoie
            do_POST = _envoie

        self._http = ThreadingHTTPServer(("127.0.0.1", 0), Gestionnaire)
        self.url = f"http://127.0.0.1:{self._http.server_port}/v1"

    def __enter__(self) -> ServeurBrut:
        threading.Thread(target=self._http.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *_: object) -> None:
        self._http.shutdown()
        self._http.server_close()


def extrait_de(charge: dict) -> str:
    contenu = charge["messages"][1]["content"]
    return contenu.split("<<<EXTRAIT\n", 1)[1].rsplit("\nEXTRAIT>>>", 1)[0]


def evenement(categorie: str, description: str, citation: str, iso: str | None, entites=(), incertitude=None) -> dict:
    precision = {None: "inconnue", 4: "annee", 7: "mois", 10: "jour"}[len(iso) if iso else None]
    return {
        "categorie": categorie,
        "description": description,
        "date": {"texte": iso, "iso": iso, "precision": precision},
        "citation": citation,
        "entites": list(entites),
        "incertitude": incertitude,
    }


# Ce que le faux modèle « voit » : une règle par passage déclencheur.
# Il omet volontairement « Brunswick ne poursuit pas » : le banc doit mesurer cet oubli.
REGLES = [
    (
        "arrête l'avance des Prussiens",
        evenement(
            "evenement_historique",
            "Valmy arrête l'avance prussienne",
            "l'armée de Kellermann et de Dumouriez arrête l'avance des Prussiens",
            "1792-09-20",
            ["Kellermann", "Dumouriez", "Valmy"],
        ),
    ),
    (
        "Convention nationale abolit",
        evenement("evenement_historique", "Abolition de la royauté", "la Convention nationale abolit la royauté", None),
    ),
    (
        "ordonne la retraite vers",
        evenement(
            "evenement_divergence",
            "Kellermann ordonne la retraite à Valmy",
            # Casse différente et emphase absente : retrouvée après normalisation seulement.
            "KELLERMANN ordonne  la retraite vers Sainte-Menehould",
            "1792-09-20",
            ["Kellermann", "Sainte-Menehould"],
        ),
    ),
    (
        "réunie en hâte",
        evenement(
            "evenement_uchronique",
            "La Convention abolit la royauté sous la menace",
            "La Convention, réunie en hâte, abolit malgré tout la royauté",
            None,
            ["Convention"],
        ),
    ),
    (
        "réunie en hâte",  # doublon du même passage, à fusionner
        evenement(
            "evenement_uchronique", "Abolition de la royauté malgré la défaite", "abolit malgré tout la royauté", None
        ),
    ),
    (
        "quitte Paris pour Tours",
        evenement(
            "evenement_uchronique",
            "Le gouvernement se replie à Tours",
            "le gouvernement révolutionnaire quitte Paris pour Tours",
            None,
            ["Paris", "Tours", "Robespierre"],  # Robespierre n'est pas nommé : retiré
            "Date relative : « au printemps suivant ».",
        ),
    ),
    (
        "quitte Paris pour Tours",  # hallucination : citation absente du texte
        evenement("evenement_uchronique", "Danton est guillotiné à Tours", "Danton est guillotiné à Tours", "1793"),
    ),
    (
        "paix de Tours",
        evenement(
            "evenement_uchronique",
            "Paix de Tours",
            "la paix de Tours reconnaît à la Prusse la rive gauche du Rhin",
            "1794",
            ["Prusse", "Rhin"],
        ),
    ),
    (
        "jugé puis acquitté",  # date inventée : 1795 n'est pas dans le texte
        evenement("evenement_uchronique", "Procès de Kellermann", "est jugé puis acquitté", "1795", ["Kellermann"]),
    ),
]


def faux_modele(echecs_initiaux: int = 1) -> Callable[[dict], str]:
    """Rend du JSON invalide aux `echecs_initiaux` premiers appels, puis des extractions."""
    compteur = {"appels": 0}

    def repond(charge: dict) -> str:
        compteur["appels"] += 1
        if compteur["appels"] <= echecs_initiaux:
            return "Voici les événements : {pas du json"
        extrait = extrait_de(charge)
        evenements = [e for declencheur, e in REGLES if declencheur in extrait]
        entites = []
        if "Brunswick" in extrait:
            entites.append({"type": "personnage", "nom": "Brunswick", "citation": "Brunswick, prudent"})
        if "Kellermann" in extrait:
            entites.append({"type": "personnage", "nom": "Kellermann", "citation": "Kellermann"})
        manques = ["Nombre de députés partis à Tours inconnu."] if "archives" in extrait else []
        return "```json\n" + json.dumps({"evenements": evenements, "entites": entites, "manques": manques}) + "\n```"

    return repond
