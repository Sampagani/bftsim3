"""Résultats de simulation enregistrés : chaque simulation de la page Simulation est gardée,
avec tous ses résultats, pour être rouverte sans recalcul ou comparée à d'autres.

Stockage dans la base SQLite (table ``simulations``) :

* les tableaux (séries temporelles, états, sorties du pilote…) dans une archive ``.npz``
  compressée, relue avec ``allow_pickle=False`` (aucun code n'est exécuté à la lecture) ;
* le reste (bilans, économie, journal des actions, configuration) en JSON.

Une simulation identique (mêmes réglages, même version du modèle) n'est enregistrée qu'une fois.
Chaque résultat garde l'**empreinte du modèle** qui l'a produit : un résultat calculé avec une
ancienne version reste lisible tel quel, et la page le signale.
"""

from __future__ import annotations

import hashlib
import io
import json
import zlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd

from bftsim3.store import connexion

_SCHEMA = """
CREATE TABLE IF NOT EXISTS simulations (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    nom               TEXT NOT NULL,
    cle               TEXT NOT NULL UNIQUE,
    cree_le           TEXT NOT NULL,
    cree_par          TEXT NOT NULL DEFAULT '',
    duree_d           REAL NOT NULL,
    empreinte_modele  TEXT NOT NULL,
    version_code      TEXT NOT NULL DEFAULT '',
    indicateurs       TEXT NOT NULL,
    params            TEXT NOT NULL,
    taille            INTEGER NOT NULL,
    tableaux          BLOB NOT NULL,
    reste             BLOB NOT NULL,
    note              TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS simulations_date ON simulations (cree_le);
"""


class _Db:
    def __init__(self, path: Path | None = None):
        self.cm = connexion(path)

    def __enter__(self):
        con = self.cm.__enter__()
        con.executescript(_SCHEMA)
        return con

    def __exit__(self, *exc):
        return self.cm.__exit__(*exc)


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# --------------------------------------------------------------------------- (dé)sérialisation
def _emballer(obj: Any, tableaux: list[np.ndarray]) -> Any:
    """Structure JSON où chaque tableau est remplacé par un renvoi vers ``tableaux``."""
    if isinstance(obj, pd.DataFrame):
        cols = []
        for c in obj.columns:
            val = np.asarray(obj[c].to_numpy())
            if val.dtype == object:         # texte : en JSON (illisible avec allow_pickle=False)
                cols.append([str(c), _emballer(val, tableaux)])
                continue
            tableaux.append(val)
            cols.append([str(c), len(tableaux) - 1])
        return {"__df__": cols}
    if isinstance(obj, pd.Series):
        tableaux.append(np.asarray(obj.to_numpy()))
        return {"__se__": len(tableaux) - 1, "nom": None if obj.name is None else str(obj.name)}
    if isinstance(obj, np.ndarray):
        if obj.dtype == object:
            return [_emballer(x, tableaux) for x in obj.tolist()]
        tableaux.append(obj)
        return {"__nd__": len(tableaux) - 1}
    if isinstance(obj, Mapping):
        return {str(k): _emballer(v, tableaux) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_emballer(x, tableaux) for x in obj]
    if isinstance(obj, np.generic):
        return obj.item()
    if obj is None or isinstance(obj, (bool, int, float, str)):
        return obj
    return str(obj)


def _deballer(obj: Any, tableaux: Mapping[str, np.ndarray]) -> Any:
    if isinstance(obj, dict):
        if "__df__" in obj and len(obj) == 1:
            return pd.DataFrame({c: _deballer(i, tableaux) if isinstance(i, list)
                                 else tableaux[f"a{i}"] for c, i in obj["__df__"]})
        if "__se__" in obj and set(obj) <= {"__se__", "nom"}:
            return pd.Series(tableaux[f"a{obj['__se__']}"], name=obj.get("nom"))
        if "__nd__" in obj and len(obj) == 1:
            return tableaux[f"a{obj['__nd__']}"]
        return {k: _deballer(v, tableaux) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_deballer(x, tableaux) for x in obj]
    return obj


def _serialiser(data: Mapping[str, Any], cfgp: Mapping[str, Any]) -> tuple[bytes, bytes]:
    tableaux: list[np.ndarray] = []
    structure = {"data": _emballer(data, tableaux), "cfgp": _emballer(cfgp, tableaux)}
    buf = io.BytesIO()
    np.savez_compressed(buf, **{f"a{i}": a for i, a in enumerate(tableaux)})
    reste = zlib.compress(json.dumps(structure, allow_nan=True).encode("utf-8"), 6)
    return buf.getvalue(), reste


def _deserialiser(tableaux: bytes, reste: bytes) -> tuple[dict[str, Any], dict[str, Any]]:
    with np.load(io.BytesIO(tableaux), allow_pickle=False) as z:
        arr = {k: z[k] for k in z.files}
    structure = json.loads(zlib.decompress(reste).decode("utf-8"))
    return _deballer(structure["data"], arr), _deballer(structure["cfgp"], arr)


# --------------------------------------------------------------------------- stockage
def _plain(x: Any) -> Any:
    if isinstance(x, pd.DataFrame):
        return x.to_dict(orient="records")
    if isinstance(x, Mapping):
        return {str(k): _plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    if isinstance(x, np.generic):
        return x.item()
    if isinstance(x, (datetime,)):
        return x.isoformat()
    return x


def cle(params: Mapping[str, Any], empreinte: str, par: str = "") -> str:
    """Identité d'une simulation : réglages + version du modèle (+ auteur : chacun ne voit que
    ses propres résultats, donc chacun garde le sien)."""
    txt = json.dumps(_plain(params), sort_keys=True, default=str) + "|" + empreinte
    if par:
        txt += "|" + par
    return hashlib.sha256(txt.encode("utf-8")).hexdigest()[:24]


def chercher(params: Mapping[str, Any], path: Path | None = None, *, par: str = "",
             tous: bool = False) -> int | None:
    """Résultat de ces réglages exacts, pour ``par`` ; ``tous`` : à défaut, le plus récent d'une
    autre personne (même calcul fait sous un autre compte, par exemple depuis le site web)."""
    from bftsim3 import fiches
    empreinte = fiches.empreinte_modele()
    with _Db(path) as con:
        def lire_id(auteurs: list[str]) -> int | None:
            cles = [cle(params, empreinte, a) for a in auteurs]
            r = con.execute(f"SELECT MAX(id) AS id FROM simulations WHERE cle IN "
                            f"({', '.join('?' * len(cles))})", cles).fetchone()
            return None if r["id"] is None else int(r["id"])
        sid = lire_id([par])
        if sid is None and tous:
            autres = [r["cree_par"] for r in
                      con.execute("SELECT DISTINCT cree_par FROM simulations").fetchall()]
            sid = lire_id(autres) if autres else None
    return sid


def enregistrer(data: Mapping[str, Any], cfgp: Mapping[str, Any], params: Mapping[str, Any], *,
                nom: str, par: str = "", path: Path | None = None) -> tuple[int, bool]:
    """Enregistre une simulation ; renvoie (identifiant, nouvelle ?). Une simulation identique
    déjà enregistrée n'est pas dupliquée."""
    from bftsim3 import admin, comparaison, fiches

    empreinte = fiches.empreinte_modele()
    k = cle(params, empreinte, par)
    with _Db(path) as con:
        r = con.execute("SELECT id FROM simulations WHERE cle = ?", (k,)).fetchone()
        if r:
            return int(r["id"]), False
    tab, reste = _serialiser(data, cfgp)
    ind = comparaison.indicateurs(data, cfgp)
    with _Db(path) as con:
        try:
            sid = con.execute(
                "INSERT INTO simulations (nom, cle, cree_le, cree_par, duree_d, empreinte_modele, "
                "version_code, indicateurs, params, taille, tableaux, reste) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (" ".join(nom.split())[:120] or "Simulation", k, _maintenant(), par,
                 float(data["meta"]["duration_d"]), empreinte, admin.version_code(),
                 json.dumps(_plain(ind), allow_nan=True),
                 json.dumps(_plain(params), default=str), len(tab) + len(reste), tab,
                 reste)).lastrowid
        except Exception as exc:     # enregistrée entre-temps par une autre session
            if "UNIQUE" not in str(exc):
                raise
            r = con.execute("SELECT id FROM simulations WHERE cle = ?", (k,)).fetchone()
            return int(r["id"]), False
    return int(sid), True


_COLS = ("id, nom, cree_le, cree_par, duree_d, empreinte_modele, version_code, indicateurs, "
         "taille, note, COALESCE(json_extract(params, '$.monnaie'), '') AS monnaie")


def _ligne(r: Any) -> dict[str, Any]:
    d = dict(r)
    d["indicateurs"] = json.loads(d["indicateurs"])
    return d


def _fiche(r: Any) -> dict[str, Any]:
    d = _ligne(r)
    d["params"] = json.loads(d["params"])
    return d


def lister(*, par: str | None = None, path: Path | None = None) -> list[dict[str, Any]]:
    """Résultats enregistrés, du plus récent au plus ancien (``par`` : ceux d'une personne)."""
    q = f"SELECT {_COLS} FROM simulations"
    args: tuple = ()
    if par is not None:
        q += " WHERE cree_par = ?"
        args = (par,)
    with _Db(path) as con:
        return [_ligne(r) for r in con.execute(q + " ORDER BY id DESC", args)]


def lire(sid: int, path: Path | None = None) -> dict[str, Any] | None:
    """Fiche du résultat (sans les séries)."""
    with _Db(path) as con:
        r = con.execute(f"SELECT {_COLS}, params FROM simulations WHERE id = ?",
                        (sid,)).fetchone()
    if r is None:
        return None
    return _fiche(r)


def charger(sid: int, path: Path | None = None
            ) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]] | None:
    """(data, cfgp, fiche) tels que la page Simulation les affiche."""
    with _Db(path) as con:
        # Une seule lecture : le résultat peut être supprimé entre deux requêtes.
        r = con.execute(f"SELECT {_COLS}, params, tableaux, reste FROM simulations WHERE id = ?",
                        (sid,)).fetchone()
    if r is None:
        return None
    fiche = dict(r)
    data, cfgp = _deserialiser(fiche.pop("tableaux"), fiche.pop("reste"))
    return data, cfgp, _fiche(fiche)


def renommer(sid: int, nom: str, note: str | None = None, path: Path | None = None) -> bool:
    nom = " ".join(nom.split())[:120]
    if not nom:
        raise ValueError("nom vide")
    with _Db(path) as con:
        if note is None:
            n = con.execute("UPDATE simulations SET nom = ? WHERE id = ?", (nom, sid)).rowcount
        else:
            n = con.execute("UPDATE simulations SET nom = ?, note = ? WHERE id = ?",
                            (nom, note.strip()[:2000], sid)).rowcount
    return n > 0


def supprimer(sid: int, path: Path | None = None) -> bool:
    with _Db(path) as con:
        return con.execute("DELETE FROM simulations WHERE id = ?", (sid,)).rowcount > 0


def taille_totale(path: Path | None = None) -> int:
    with _Db(path) as con:
        return int(con.execute("SELECT COALESCE(SUM(taille), 0) FROM simulations").fetchone()[0])
