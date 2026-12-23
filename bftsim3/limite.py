"""R13 : limitation de débit et journal des accès des routes de l'app (/api/…).

Fenêtre glissante d'une minute par clé : l'empreinte du jeton (jamais le jeton lui-même), sinon
l'adresse du client. Au-delà de ``BFTSIM_LIMITE_MINUTE`` demandes (240 par défaut ; 0 = pas de
limite), réponse 429 avec ``Retry-After``. Mémoire du processus seulement : un serveur à plusieurs
processus a une limite par processus, ce qui suffit contre une boucle d'un téléphone. Chaque accès
est écrit dans le journal ``bftsim3.acces`` (méthode, chemin, statut, durée, clé courte).
"""

from __future__ import annotations

import hashlib
import logging
import os
import time
from collections import deque
from threading import Lock

journal = logging.getLogger("bftsim3.acces")


def limite_par_minute() -> int:
    try:
        return max(0, int(os.environ.get("BFTSIM_LIMITE_MINUTE", "240")))
    except ValueError:
        return 240


def cle(autorisation: str | None, adresse: str | None) -> str:
    jeton = (autorisation or "").removeprefix("Bearer ").strip()
    if jeton:
        return "j:" + hashlib.sha256(jeton.encode()).hexdigest()[:12]
    return "ip:" + (adresse or "?")


class Fenetre:
    """Compte les demandes de chaque clé sur les 60 dernières secondes."""

    def __init__(self) -> None:
        self._vus: dict[str, deque[float]] = {}
        self._verrou = Lock()

    def accepter(self, cle_: str, limite: int, maintenant: float | None = None) -> float:
        """0 si la demande passe, sinon le nombre de secondes à attendre."""
        if limite <= 0:
            return 0.0
        t = time.monotonic() if maintenant is None else maintenant
        with self._verrou:
            q = self._vus.setdefault(cle_, deque())
            while q and q[0] <= t - 60:
                q.popleft()
            if len(q) >= limite:
                return max(1.0, 60 - (t - q[0]))
            q.append(t)
            if len(self._vus) > 10_000:                       # clés anciennes oubliées
                for k in [k for k, v in self._vus.items() if not v or v[-1] <= t - 60]:
                    del self._vus[k]
            return 0.0

    def vider(self) -> None:
        with self._verrou:
            self._vus.clear()


fenetre = Fenetre()
