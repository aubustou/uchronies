"""Client minimal du protocole OpenAI Chat Completions, sans dépendance.

Garde-fous :

- souveraineté : le client refuse tout serveur qui n'est pas local ou
  explicitement autorisé dans la configuration ;
- aucun outil n'est jamais déclaré au modèle : un document analysé ne peut
  donc déclencher ni commande, ni accès réseau, ni écriture ;
- chaque appel est mesuré (durée, jetons) pour le journal et le banc.
"""

from __future__ import annotations

import ipaddress
import json
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from urllib.parse import urlparse

from atelier.config import ConfigModele


class ErreurServeur(RuntimeError):
    """Le serveur d'inférence est injoignable ou a répondu par une erreur."""


@dataclass
class Reponse:
    texte: str
    raisonnement: str | None
    fin: str | None
    duree_s: float
    jetons_entree: int | None
    jetons_sortie: int | None


def hote_autorise(url: str, hotes: list[str]) -> bool:
    """Vrai pour une boucle locale, un réseau privé ou un hôte listé explicitement."""
    hote = urlparse(url).hostname or ""
    if hote in hotes or hote == "localhost":
        return True
    try:
        adresse = ipaddress.ip_address(hote)
    except ValueError:
        return False
    return adresse.is_loopback or adresse.is_private


class Client:
    def __init__(self, config: ConfigModele) -> None:
        if not config.autoriser_distant and not hote_autorise(config.url, config.hotes_autorises):
            raise ErreurServeur(
                f"Serveur non local refusé : {config.url}. Ajoutez son nom à `hotes_autorises` "
                "ou passez `autoriser_distant = true` si l'envoi des documents est consenti."
            )
        self.config = config

    def _requete(self, chemin: str, charge: dict | None = None) -> dict:
        entetes = {"Content-Type": "application/json"}
        if self.config.cle:
            entetes["Authorization"] = f"Bearer {self.config.cle}"
        donnees = json.dumps(charge).encode("utf-8") if charge is not None else None
        url = self.config.url.rstrip("/") + chemin
        demande = urllib.request.Request(url, data=donnees, headers=entetes, method="POST" if donnees else "GET")
        try:
            with urllib.request.urlopen(demande, timeout=self.config.delai_s) as reponse:
                corps = reponse.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as erreur:
            detail = erreur.read().decode("utf-8", errors="replace")[:1500]
            raise ErreurServeur(f"HTTP {erreur.code} sur {url} : {detail}") from erreur
        except (urllib.error.URLError, TimeoutError, ConnectionError) as erreur:
            raise ErreurServeur(f"Serveur injoignable : {url} ({erreur})") from erreur
        try:
            return json.loads(corps)
        except ValueError as erreur:
            # Un intermédiaire peut répondre 200 avec une page HTML. C'est une
            # erreur de serveur : le segment doit être réessayé, puis compté.
            raise ErreurServeur(f"Réponse non JSON de {url} : {corps[:300]}") from erreur

    def modeles(self) -> list[str]:
        return [m.get("id", "?") for m in self._requete("/models").get("data", [])]

    def complete(self, messages: list[dict], schema: dict | None = None) -> Reponse:
        c = self.config
        charge: dict = {
            "model": c.nom,
            "messages": messages,
            "temperature": c.temperature,
            "top_p": c.top_p,
            "max_tokens": c.max_jetons,
        }
        if c.seed is not None:
            charge["seed"] = c.seed
        if c.chat_template_kwargs:
            charge["chat_template_kwargs"] = c.chat_template_kwargs
        if schema is not None and c.sortie_structuree:
            charge["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "extraction", "schema": schema, "strict": True},
            }
        debut = time.monotonic()
        url_complete = c.url.rstrip("/") + "/chat/completions"
        brut = self._requete("/chat/completions", charge)
        duree = time.monotonic() - debut
        rendus = brut.get("choices")
        if not rendus:
            raise ErreurServeur(f"Réponse sans `choices` de {url_complete} : {json.dumps(brut)[:300]}")
        choix = rendus[0]
        message = choix.get("message", {})
        contenu = message.get("content") or ""
        # Selon le parseur de raisonnement, la réflexion arrive à part ou dans le texte.
        raisonnement = message.get("reasoning_content") or message.get("reasoning")
        pense = re.search(r"<think>(.*?)</think>", contenu, flags=re.S)
        if pense:
            raisonnement = raisonnement or pense.group(1)
            contenu = contenu.replace(pense.group(0), "")
        usage = brut.get("usage") or {}
        return Reponse(
            texte=contenu.strip(),
            raisonnement=raisonnement,
            fin=choix.get("finish_reason"),
            duree_s=duree,
            jetons_entree=usage.get("prompt_tokens"),
            jetons_sortie=usage.get("completion_tokens"),
        )
