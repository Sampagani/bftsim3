"""Comptes, rôles et journal d'activité du tableau de bord (SQLite, un seul fichier).

Le fichier est ``data/bftsim.db`` à la racine du dépôt, ou le chemin donné par la variable
d'environnement ``BFTSIM_DB``. Il est créé au premier appel. Sauvegarder ce fichier suffit à
sauvegarder les comptes et le journal.

Trois rôles, du plus limité au plus large :

* ``operateur`` : saisit les mesures de terrain, lance une simulation avec les seuls réglages de
  conduite, voit les résultats, le catalogue et la check-list terrain ;
* ``chercheur`` : tous les réglages, enregistre et compare des scénarios, supprime des mesures ;
* ``admin`` : tout, plus la gestion des comptes et la lecture du journal.
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import zlib
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROLES = ("operateur", "chercheur", "admin")
LIBELLE_ROLE = {"operateur": "Opérateur", "chercheur": "Chercheur", "admin": "Administrateur"}

# Ce que chaque rôle peut faire. Une seule table : les pages et les réglages la consultent.
DROITS: dict[str, frozenset[str]] = {
    "operateur": frozenset({"simuler", "catalogue", "terrain", "saisie_terrain"}),
    "chercheur": frozenset({"simuler", "catalogue", "terrain", "saisie_terrain",
                            "corriger_mesures", "reglages_experts", "enregistrer_scenario",
                            "comparer", "calculs_longs"}),
    "admin": frozenset({"simuler", "catalogue", "terrain", "saisie_terrain",
                        "corriger_mesures", "reglages_experts", "enregistrer_scenario",
                        "comparer", "calculs_longs", "toutes_fermes", "administrer"}),
}

_ROOT = Path(__file__).resolve().parents[1]

_SCHEMA = """
CREATE TABLE IF NOT EXISTS utilisateurs (
    email     TEXT PRIMARY KEY,
    nom       TEXT NOT NULL DEFAULT '',
    role      TEXT NOT NULL CHECK (role IN ('operateur', 'chercheur', 'admin')),
    actif     INTEGER NOT NULL DEFAULT 1,
    cree_le   TEXT NOT NULL,
    cree_par  TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS journal (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    horodatage  TEXT NOT NULL,
    email       TEXT NOT NULL,
    action      TEXT NOT NULL,
    detail      TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS journal_horodatage ON journal (horodatage);
CREATE TABLE IF NOT EXISTS prix_utilisateur (
    email   TEXT PRIMARY KEY,
    prix    TEXT NOT NULL,
    maj_le  TEXT NOT NULL,
    monnaie TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS journal_economique (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    horodatage       TEXT NOT NULL,
    email            TEXT NOT NULL,
    origine          TEXT NOT NULL,
    nom              TEXT NOT NULL DEFAULT '',
    duree_d          REAL,
    monnaie          TEXT NOT NULL DEFAULT '',
    prix             TEXT NOT NULL DEFAULT '{}',
    programme        TEXT NOT NULL DEFAULT '[]',
    couts            TEXT NOT NULL DEFAULT '{}',
    cout_total       REAL,
    chiffre_affaires REAL,
    marge            REAL,
    cout_kg          REAL,
    biomasse_kg      REAL
);
CREATE INDEX IF NOT EXISTS journal_eco_horodatage ON journal_economique (horodatage);
CREATE TABLE IF NOT EXISTS aliments_utilisateur (
    email      TEXT PRIMARY KEY,
    aliments   TEXT NOT NULL DEFAULT '[]',
    programme  TEXT NOT NULL DEFAULT '[]',
    maj_le     TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS programmes_aliments (
    email     TEXT NOT NULL,
    nom       TEXT NOT NULL,
    tranches  TEXT NOT NULL,
    maj_le    TEXT NOT NULL,
    PRIMARY KEY (email, nom)
);
CREATE TABLE IF NOT EXISTS eaux_utilisateur (
    email     TEXT NOT NULL,
    nom       TEXT NOT NULL,
    analyse   TEXT NOT NULL,
    maj_le    TEXT NOT NULL,
    PRIMARY KEY (email, nom)
);
"""


def chemin_db() -> Path:
    env = os.environ.get("BFTSIM_DB", "").strip()
    return Path(env) if env else _ROOT / "data" / "bftsim.db"


def dossier_scenarios() -> Path:
    """Dossier des scénarios enregistrés : ``BFTSIM_SCENARIOS`` ou ``<dépôt>/scenarios``."""
    env = os.environ.get("BFTSIM_SCENARIOS", "").strip()
    return Path(env) if env else _ROOT / "scenarios"


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def aujourdhui() -> date:
    """Date du jour des fermes.

    Fuseau de ``BFTSIM_FUSEAU`` (nom IANA, ex. ``Africa/Algiers``) ; sans elle, l'heure locale
    du serveur. Un serveur en UTC changerait sinon de jour une ou deux heures trop tôt ou trop
    tard pour les fermes (jour du cycle, journée, saisies refusées « dans le futur »).
    """
    nom = os.environ.get("BFTSIM_FUSEAU", "").strip()
    if not nom:
        return date.today()
    try:
        return datetime.now(ZoneInfo(nom)).date()
    except (ZoneInfoNotFoundError, ValueError) as e:
        raise RuntimeError(f"BFTSIM_FUSEAU inconnu : {nom!r} (attendu : un nom comme "
                           "Africa/Algiers)") from e


def _norm(email: str) -> str:
    return email.strip().lower()


def _cle(email: str) -> str:
    """Clé des prix et aliments : un compte sans adresse (mode local) écrit et lit sous « local »."""
    return _norm(email) or "local"


_ADRESSE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


# Empreinte du schéma, gardée dans ``PRAGMA user_version`` de la base : le schéma n'est rejoué
# que si la base ne l'a pas encore (base neuve, schéma modifié, ancienne sauvegarde restaurée).
_EMPREINTE_SCHEMA = zlib.crc32(_SCHEMA.encode()) & 0x7FFFFFFF

# Colonnes ajoutées après la création de leur table (une ancienne base les reçoit ici).
_COLONNES_AJOUTEES = (("prix_utilisateur", "monnaie", "TEXT NOT NULL DEFAULT ''"),)


def _preparer(con: sqlite3.Connection) -> None:
    # WAL : les lectures ne sont plus bloquées pendant une écriture (tableau de bord, API et
    # travailleur des calculs partagent ce fichier). Réglage gardé dans le fichier lui-même.
    con.execute("PRAGMA journal_mode=WAL")
    if con.execute("PRAGMA user_version").fetchone()[0] == _EMPREINTE_SCHEMA:
        return
    con.executescript(_SCHEMA)
    for table, colonne, decl in _COLONNES_AJOUTEES:
        if colonne not in {r[1] for r in con.execute(f"PRAGMA table_info({table})")}:
            con.execute(f"ALTER TABLE {table} ADD COLUMN {colonne} {decl}")
    con.execute(f"PRAGMA user_version = {_EMPREINTE_SCHEMA}")
    con.commit()


@contextmanager
def connexion(path: Path | None = None) -> Iterator[sqlite3.Connection]:
    p = path or chemin_db()
    p.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(p, timeout=30.0)  # plusieurs processus (calculs en arrière-plan)
    con.row_factory = sqlite3.Row
    try:
        _preparer(con)
        yield con
        con.commit()
    finally:
        con.close()


def admins_initiaux() -> list[str]:
    """Adresses de ``BFTSIM_ADMINS`` (séparées par des virgules) : toujours administrateurs.

    C'est ainsi qu'on crée le premier compte administrateur, avant qu'il puisse en créer d'autres.
    """
    return [_norm(e) for e in os.environ.get("BFTSIM_ADMINS", "").split(",") if e.strip()]


def role_de(email: str, path: Path | None = None) -> str | None:
    """Rôle d'un compte actif, ou None s'il n'existe pas ou est désactivé."""
    e = _norm(email)
    if e in admins_initiaux():
        return "admin"
    with connexion(path) as con:
        row = con.execute("SELECT role FROM utilisateurs WHERE email = ? AND actif = 1",
                          (e,)).fetchone()
    return row["role"] if row else None


def enregistrer_utilisateur(email: str, role: str, *, nom: str = "", actif: bool = True,
                            par: str = "", path: Path | None = None) -> None:
    """Crée le compte ou met à jour son rôle, son nom et son état."""
    e = _norm(email)
    if not _ADRESSE.fullmatch(e):
        raise ValueError(f"adresse invalide : {email!r}")
    if role not in ROLES:
        raise ValueError(f"rôle inconnu : {role!r} (attendu : {', '.join(ROLES)})")
    with connexion(path) as con:
        con.execute(
            "INSERT INTO utilisateurs (email, nom, role, actif, cree_le, cree_par) "
            "VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(email) DO UPDATE SET "
            "nom = excluded.nom, role = excluded.role, actif = excluded.actif",
            (e, nom.strip(), role, int(actif), _maintenant(), _norm(par)))


def supprimer_utilisateur(email: str, path: Path | None = None) -> bool:
    with connexion(path) as con:
        cur = con.execute("DELETE FROM utilisateurs WHERE email = ?", (_norm(email),))
    return cur.rowcount > 0


def utilisateurs(path: Path | None = None) -> list[dict[str, object]]:
    with connexion(path) as con:
        rows = con.execute("SELECT email, nom, role, actif, cree_le, cree_par "
                           "FROM utilisateurs ORDER BY role DESC, email").fetchall()
    return [dict(r) for r in rows]


def monnaie_de(email: str, path: Path | None = None) -> str:
    """Monnaie choisie par ce compte ("" s'il n'en a pas encore choisi)."""
    with connexion(path) as con:
        r = con.execute("SELECT monnaie FROM prix_utilisateur WHERE email = ?",
                        (_cle(email),)).fetchone()
    return str(r["monnaie"]) if r else ""


def prix_de(email: str, path: Path | None = None) -> dict[str, float]:
    """Prix des intrants que ce compte a saisis (vide s'il n'en a jamais saisi)."""
    with connexion(path) as con:
        r = con.execute("SELECT prix FROM prix_utilisateur WHERE email = ?",
                        (_cle(email),)).fetchone()
    if r is None:
        return {}
    try:
        return {str(k): float(v) for k, v in json.loads(r["prix"]).items()}
    except (TypeError, ValueError):
        return {}


def enregistrer_prix(email: str, prix: dict[str, float], monnaie: str = "",
                     path: Path | None = None) -> None:
    """Garde les prix et la monnaie d'un compte : chaque utilisateur a les siens."""
    propres = {str(k): float(v) for k, v in prix.items()}
    with connexion(path) as con:
        con.execute("INSERT INTO prix_utilisateur (email, prix, maj_le, monnaie) "
                    "VALUES (?, ?, ?, ?) ON CONFLICT(email) DO UPDATE SET prix = excluded.prix, "
                    "maj_le = excluded.maj_le, monnaie = excluded.monnaie",
                    (_cle(email), json.dumps(propres, sort_keys=True),
                     _maintenant(), str(monnaie or "")))


def aliments_de(email: str, path: Path | None = None) -> dict[str, list[dict[str, Any]]]:
    """Aliments (« Mes aliments ») et dernier programme d'un compte ; listes vides sinon."""
    with connexion(path) as con:
        r = con.execute("SELECT aliments, programme FROM aliments_utilisateur WHERE email = ?",
                        (_cle(email),)).fetchone()
    if r is None:
        return {"aliments": [], "programme": []}
    return {"aliments": _liste_json(r["aliments"]), "programme": _liste_json(r["programme"])}


def _liste_json(texte: Any) -> list[dict[str, Any]]:
    """Liste lue en JSON ; vide si le texte est abîmé (la page reste utilisable)."""
    try:
        v = json.loads(texte)
    except (TypeError, ValueError):
        return []
    return list(v) if isinstance(v, list) else []


def enregistrer_aliments(email: str, *, aliments: list[dict[str, Any]] | None = None,
                         programme: list[dict[str, Any]] | None = None,
                         path: Path | None = None) -> None:
    """Garde les aliments et/ou le programme d'un compte (None : inchangé).

    Une seule instruction, qui ne réécrit que la colonne fournie : deux enregistrements
    simultanés (aliments d'un côté, programme de l'autre) ne s'écrasent plus.
    """
    if aliments is None and programme is None:
        return
    a = "[]" if aliments is None else json.dumps(aliments)
    pr = "[]" if programme is None else json.dumps(programme)
    maj = ", ".join([*(["aliments = excluded.aliments"] if aliments is not None else []),
                     *(["programme = excluded.programme"] if programme is not None else []),
                     "maj_le = excluded.maj_le"])
    with connexion(path) as con:
        con.execute("INSERT INTO aliments_utilisateur (email, aliments, programme, maj_le) "
                    f"VALUES (?, ?, ?, ?) ON CONFLICT(email) DO UPDATE SET {maj}",
                    (_cle(email), a, pr, _maintenant()))


def programmes_de(email: str, path: Path | None = None) -> dict[str, list[dict[str, Any]]]:
    """Programmes d'aliments que ce compte garde sous un nom, par ordre alphabétique."""
    with connexion(path) as con:
        lignes = con.execute("SELECT nom, tranches FROM programmes_aliments WHERE email = ?",
                             (_cle(email),)).fetchall()
    lus = {str(r["nom"]): _liste_json(r["tranches"]) for r in lignes}
    return {n: lus[n] for n in sorted(lus, key=str.casefold) if lus[n]}


def enregistrer_programme(email: str, nom: str, tranches: list[dict[str, Any]],
                          path: Path | None = None) -> None:
    """Garde un programme sous un nom ; remplace celui du même nom (majuscules ignorées)."""
    with connexion(path) as con:
        con.execute("BEGIN IMMEDIATE")
        _effacer_nomme(con, "programmes_aliments", _cle(email), nom)
        con.execute("INSERT INTO programmes_aliments (email, nom, tranches, maj_le) "
                    "VALUES (?, ?, ?, ?)", (_cle(email), nom, json.dumps(tranches), _maintenant()))


def supprimer_programme(email: str, nom: str, path: Path | None = None) -> bool:
    """Supprime un programme du compte ; False s'il n'existe pas."""
    with connexion(path) as con:
        con.execute("BEGIN IMMEDIATE")
        return _effacer_nomme(con, "programmes_aliments", _cle(email), nom) > 0


def eaux_de(email: str, path: Path | None = None) -> dict[str, dict[str, Any]]:
    """Analyses d'eau claire (« Mon eau ») de ce compte, par ordre alphabétique."""
    with connexion(path) as con:
        rows = con.execute("SELECT nom, analyse FROM eaux_utilisateur WHERE email = ?",
                           (_cle(email),)).fetchall()
    lues: dict[str, dict[str, Any]] = {}
    for r in rows:
        try:
            v = json.loads(r["analyse"])
        except (TypeError, ValueError):
            continue
        if isinstance(v, dict):
            lues[str(r["nom"])] = {**v, "nom": str(r["nom"])}
    return {n: lues[n] for n in sorted(lues, key=str.casefold)}


def enregistrer_eau(email: str, eau: dict[str, Any], path: Path | None = None) -> None:
    """Garde une analyse d'eau ; remplace celle du même nom (majuscules ignorées)."""
    nom = str(eau["nom"])
    with connexion(path) as con:
        con.execute("BEGIN IMMEDIATE")
        _effacer_nomme(con, "eaux_utilisateur", _cle(email), nom)
        con.execute("INSERT INTO eaux_utilisateur (email, nom, analyse, maj_le) "
                    "VALUES (?, ?, ?, ?)", (_cle(email), nom, json.dumps(eau), _maintenant()))


def supprimer_eau(email: str, nom: str, path: Path | None = None) -> bool:
    """Supprime une analyse d'eau du compte ; False si elle n'existe pas."""
    with connexion(path) as con:
        con.execute("BEGIN IMMEDIATE")
        return _effacer_nomme(con, "eaux_utilisateur", _cle(email), nom) > 0


def _effacer_nomme(con: sqlite3.Connection, table: str, cle: str, nom: str) -> int:
    # ``table`` vient toujours de ce fichier, jamais d'une saisie. Comparaison en Python :
    # SQLite ne sait pas ignorer la casse des lettres accentuées.
    noms = [str(r["nom"]) for r in con.execute(
        f"SELECT nom FROM {table} WHERE email = ?", (cle,)).fetchall()]
    pareils = [n for n in noms if n.casefold() == nom.casefold()]
    for n in pareils:
        con.execute(f"DELETE FROM {table} WHERE email = ? AND nom = ?", (cle, n))
    return len(pareils)


def journaliser(email: str, action: str, detail: str = "", path: Path | None = None) -> None:
    with connexion(path) as con:
        con.execute("INSERT INTO journal (horodatage, email, action, detail) VALUES (?, ?, ?, ?)",
                    (_maintenant(), _norm(email) or "inconnu", action, detail))


def lire_journal(limite: int = 500, path: Path | None = None) -> list[dict[str, object]]:
    with connexion(path) as con:
        rows = con.execute("SELECT horodatage, email, action, detail FROM journal "
                           "ORDER BY id DESC LIMIT ?", (int(limite),)).fetchall()
    return [dict(r) for r in rows]
