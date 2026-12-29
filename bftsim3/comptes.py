"""Comptes Supabase (connexion Google) pour l'app mobile.

L'app mobile peut se connecter de deux façons :

- avec un **code d'accès** (comme avant) ;
- avec un **compte Google**, géré par Supabase. L'app envoie alors le jeton de session
  Supabase à la place du code. Le serveur le fait vérifier par Supabase, puis cherche à quelle
  ferme ce compte est relié.

Un compte Google est relié à une ferme une seule fois, en saisissant un code d'accès valide de
cette ferme (``lier``). Le lien est gardé dans la base du serveur, et recopié dans Supabase
(tables ``fermes`` et ``membres``) pour que l'app puisse y lire et y régler la position et les
photos de la ferme.

Réglages (variables d'environnement) :

- ``SUPABASE_URL`` : adresse du projet, ex. ``https://abcd.supabase.co`` ;
- ``SUPABASE_PUBLISHABLE_KEY`` : clé publique du projet (celle de l'app) ;
- ``SUPABASE_SECRET_KEY`` : clé secrète, pour recopier les liens dans Supabase. **Ne jamais la
  mettre dans l'app ni dans un dépôt.**

Sans ``SUPABASE_URL``, la connexion Google est simplement refusée ; les codes marchent.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from bftsim3 import ferme
from bftsim3.store import connexion

_SCHEMA = """
CREATE TABLE IF NOT EXISTS comptes_ferme (
    user_id TEXT PRIMARY KEY,
    ferme_id INTEGER NOT NULL REFERENCES fermes(id),
    email TEXT NOT NULL DEFAULT '',
    nom TEXT NOT NULL DEFAULT '',
    lie_le TEXT NOT NULL,
    acces_id INTEGER,
    actif INTEGER NOT NULL DEFAULT 1
);
"""

journal = logging.getLogger("bftsim3.comptes")

_CACHE_S = 300.0
_cache: dict[str, tuple[float, dict[str, Any] | None]] = {}
_verrou = threading.Lock()


class _Db:
    def __init__(self, path: Path | None = None):
        self.cm = connexion(path)

    def __enter__(self):
        con = self.cm.__enter__()
        con.executescript(ferme._SCHEMA)
        con.executescript(_SCHEMA)
        return con

    def __exit__(self, *exc):
        return self.cm.__exit__(*exc)


def _url() -> str:
    return os.environ.get("SUPABASE_URL", "").strip().rstrip("/")


def actif() -> bool:
    """La connexion Google est-elle réglée sur ce serveur ?"""
    return bool(_url() and os.environ.get("SUPABASE_PUBLISHABLE_KEY", "").strip())


def ressemble_a_un_jeton(texte: str) -> bool:
    """Un jeton de session Supabase (JWT : trois parties séparées par des points)."""
    return texte.count(".") == 2 and len(texte) > 40


def _demande(methode: str, chemin: str, cle: str, jeton: str, corps: Any = None,
             entetes: dict[str, str] | None = None) -> Any:
    donnees = None if corps is None else json.dumps(corps).encode("utf-8")
    tetes = {"apikey": cle, "Content-Type": "application/json", **(entetes or {})}
    if not jeton.startswith("sb_"):   # une clé « sb_… » n'est pas un JWT : apikey suffit
        tetes["Authorization"] = f"Bearer {jeton}"
    req = urllib.request.Request(_url() + chemin, data=donnees, method=methode, headers=tetes)
    with urllib.request.urlopen(req, timeout=10) as r:
        texte = r.read().decode("utf-8")
    return json.loads(texte) if texte else None


def _email_google(u: dict[str, Any]) -> str:
    """Adresse vérifiée par Google, ou "" si la personne n'a pas d'identité Google.

    ``u["email"]`` ne prouve rien à lui seul : sans confirmation des adresses, Supabase marque
    comme confirmée l'adresse d'un compte créé avec un simple mot de passe."""
    for i in u.get("identities") or []:
        d = i.get("identity_data") or {}
        if i.get("provider") == "google" and d.get("email_verified") is True and d.get("email"):
            return str(d["email"]).strip().lower()
    return ""


def utilisateur(jeton: str) -> dict[str, Any] | None:
    """Personne correspondant à un jeton Supabase valide (id, email, nom, email_google), ou None.

    Supabase vérifie le jeton (``/auth/v1/user``) ; la réponse est gardée 5 minutes."""
    if not actif() or not ressemble_a_un_jeton(jeton):
        return None
    cle = hashlib.sha256(jeton.encode("utf-8")).hexdigest()
    maintenant = time.monotonic()
    with _verrou:
        trouve = _cache.get(cle)
        if trouve and maintenant - trouve[0] < _CACHE_S:
            return trouve[1]
    try:
        u = _demande("GET", "/auth/v1/user", os.environ["SUPABASE_PUBLISHABLE_KEY"].strip(), jeton)
        meta = u.get("user_metadata") or {}
        res = {"id": str(u["id"]), "email": u.get("email") or "",
               "nom": meta.get("full_name") or meta.get("name") or u.get("email") or "éleveur",
               "email_google": _email_google(u)}
    except urllib.error.HTTPError as e:
        if e.code not in (401, 403):
            raise ConnectionError(f"Supabase répond {e.code}") from e
        res = None
    except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as e:
        raise ConnectionError("Supabase injoignable") from e
    with _verrou:
        if len(_cache) > 5000:
            _cache.clear()
        _cache[cle] = (maintenant, res)
    return res


def acces_par_compte(user_id: str, path: Path | None = None) -> dict[str, Any] | None:
    """Accès (même forme que ``ferme.acces_par_code``) d'un compte relié, ou None."""
    with _Db(path) as con:
        r = con.execute(
            "SELECT c.ferme_id, c.nom, f.nom AS ferme FROM comptes_ferme c "
            "JOIN fermes f ON f.id = c.ferme_id WHERE c.user_id = ? AND c.actif = 1",
            (user_id,)).fetchone()
        return None if r is None else {"id": None, "ferme_id": r["ferme_id"], "nom": r["nom"],
                                       "ferme": r["ferme"], "compte": user_id}


def lier(u: dict[str, Any], code: str, path: Path | None = None) -> dict[str, Any]:
    """Relie le compte ``u`` à la ferme du code d'accès ``code``. Lève ValueError si le code
    est inconnu ou désactivé.

    Le lien est fait ici. Si Supabase ne répond pas, il reste valable et ``recopie_faite`` vaut
    False : relier de nouveau le compte refait la copie (position et photos de la ferme)."""
    a = ferme.acces_par_code(code, path)
    if a is None:
        raise ValueError("code d'accès inconnu ou désactivé")
    with _Db(path) as con:
        con.execute(
            "INSERT INTO comptes_ferme (user_id, ferme_id, email, nom, lie_le, acces_id, actif) "
            "VALUES (?, ?, ?, ?, ?, ?, 1) ON CONFLICT(user_id) DO UPDATE SET "
            "ferme_id = excluded.ferme_id, email = excluded.email, nom = excluded.nom, "
            "lie_le = excluded.lie_le, acces_id = excluded.acces_id, actif = 1",
            (u["id"], int(a["ferme_id"]), u.get("email", ""), " ".join(str(u.get("nom", "")).split())[:80],
             ferme._maintenant(), a["id"]))
    faite = True
    try:
        recopier_dans_supabase(u["id"], int(a["ferme_id"]), str(a["ferme"]))
    except (OSError, ValueError, LookupError, TypeError) as e:   # réseau, refus, réponse inattendue
        faite = False
        journal.warning("compte relié à la ferme %s, copie Supabase échouée : %s",
                        a["ferme_id"], type(e).__name__)
    return {"ferme_id": a["ferme_id"], "ferme": a["ferme"], "nom": u.get("nom", ""),
            "recopie_faite": faite}


def delier(user_id: str, path: Path | None = None) -> bool:
    with _Db(path) as con:
        return con.execute("UPDATE comptes_ferme SET actif = 0 WHERE user_id = ?",
                           (user_id,)).rowcount > 0


def comptes(ferme_id: int | None = None, path: Path | None = None) -> list[dict[str, Any]]:
    q = ("SELECT c.user_id, c.ferme_id, f.nom AS ferme, c.email, c.nom, c.lie_le, c.actif "
         "FROM comptes_ferme c JOIN fermes f ON f.id = c.ferme_id")
    args: tuple[Any, ...] = ()
    if ferme_id is not None:
        q += " WHERE c.ferme_id = ?"
        args = (ferme_id,)
    with _Db(path) as con:
        return [dict(r) for r in con.execute(q + " ORDER BY c.lie_le DESC", args)]


def recopier_dans_supabase(user_id: str, ferme_id: int, nom_ferme: str) -> bool:
    """Crée la ferme et le lien « membre » dans Supabase (clé secrète). Renvoie False, sans
    erreur, si la clé secrète n'est pas réglée : la position et les photos de la ferme ne
    seront alors pas disponibles dans l'app."""
    secret = os.environ.get("SUPABASE_SECRET_KEY", "").strip()
    if not (_url() and secret):
        return False
    rep = _demande("POST", "/rest/v1/fermes?on_conflict=serveur_ferme_id", secret, secret,
                   {"serveur_ferme_id": ferme_id, "nom": nom_ferme},
                   {"Prefer": "resolution=merge-duplicates,return=representation"})
    fid = rep[0]["id"]
    _demande("POST", "/rest/v1/membres?on_conflict=ferme_id,user_id", secret, secret,
             {"ferme_id": fid, "user_id": user_id, "role": "eleveur"},
             {"Prefer": "resolution=ignore-duplicates,return=minimal"})
    return True
