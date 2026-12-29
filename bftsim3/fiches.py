"""Fiches de calage : jeux de paramètres calés, figés, versionnés et traçables.

Une fiche naît d'un calage terminé (page Calage). Ses valeurs ne sont **jamais modifiées** :
de nouvelles données donnent une nouvelle version du même nom. Seul le statut évolue :

* ``brouillon`` : calée, pas encore validée ;
* ``valide`` : a prédit au moins un **autre** jeu de données (autre bassin ou autre cycle) mieux
  que les paramètres par défaut, sans être recalée ;
* ``retire`` : ne plus utiliser (reste consultable pour la traçabilité).

Chaque fiche garde une copie des données et des paramètres du calage, l'empreinte de ces
données et l'empreinte du code du modèle. Si le modèle change, la fiche est signalée « à
recontrôler » : on rejoue alors son calage sur ses propres données pour voir si l'erreur
s'est dégradée.
"""

from __future__ import annotations

import ast
import functools
import hashlib
import json
import math
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from bftsim3 import calage, etudes
from bftsim3.store import connexion

STATUTS = ("brouillon", "valide", "retire")
LIBELLE_STATUT = {"brouillon": "Brouillon", "valide": "Validée", "retire": "Retirée"}
# Une validation compte si l'erreur de la fiche ne dépasse pas celle des paramètres par défaut,
# et un contrôle signale une dégradation au-delà de 10 % de l'erreur d'origine.
TOLERANCE_CONTROLE = 0.10

_SCHEMA = """
CREATE TABLE IF NOT EXISTS fiches_calage (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    nom               TEXT NOT NULL,
    version           INTEGER NOT NULL,
    statut            TEXT NOT NULL DEFAULT 'brouillon'
                      CHECK (statut IN ('brouillon', 'valide', 'retire')),
    bassin            TEXT NOT NULL,
    empreinte_donnees TEXT NOT NULL,
    empreinte_modele  TEXT NOT NULL,
    calcul_id         INTEGER,
    valeurs           TEXT NOT NULL,
    details           TEXT NOT NULL,
    donnees           TEXT NOT NULL,
    params            TEXT NOT NULL,
    note              TEXT NOT NULL DEFAULT '',
    cree_par          TEXT NOT NULL,
    cree_le           TEXT NOT NULL,
    statut_par        TEXT,
    statut_le         TEXT,
    UNIQUE (nom, version)
);
CREATE TABLE IF NOT EXISTS fiches_validations (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    fiche_id          INTEGER NOT NULL REFERENCES fiches_calage (id),
    type              TEXT NOT NULL CHECK (type IN ('validation', 'controle')),
    bassin            TEXT NOT NULL,
    empreinte_donnees TEXT NOT NULL,
    empreinte_modele  TEXT NOT NULL,
    rmse_defaut       TEXT NOT NULL,
    rmse_fiche        TEXT NOT NULL,
    reussi            INTEGER NOT NULL,
    calcul_id         INTEGER,
    cree_le           TEXT NOT NULL
);
"""

# Fichiers dont le contenu définit le comportement du modèle.
_FICHIERS_MODELE = ("engine.py", "fish.py", "biology.py", "chemistry.py", "env.py", "states.py",
                    "solver.py", "scenario.py", "advisor.py", "calib.py",
                    "economics.py", "aliments.py", "eaux.py")
# Fonctions de dashboard_advanced.py qui font partie du calcul (_simulate et ses aides).
_FONCTIONS_TABLEAU = ("_simulate", "_apply", "_base_config", "_plain", "_clamp")


class _Db:
    def __init__(self, path: Path | None = None):
        self.cm = connexion(path)

    def __enter__(self):
        self.con = self.cm.__enter__()
        self.con.executescript(_SCHEMA)
        return self.con

    def __exit__(self, *exc):
        return self.cm.__exit__(*exc)


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _json(obj: Any) -> str:
    def propre(x: Any) -> Any:
        if isinstance(x, float) and not math.isfinite(x):
            return None
        if isinstance(x, Mapping):
            return {k: propre(v) for k, v in x.items()}
        if isinstance(x, list | tuple):
            return [propre(v) for v in x]
        return x
    return json.dumps(propre(obj), ensure_ascii=False, default=str)


def empreinte_modele() -> str:
    """Empreinte courte du code du modèle : change dès qu'une équation change."""
    h = hashlib.sha256()
    racine = Path(__file__).resolve().parent
    for nom in _FICHIERS_MODELE:
        h.update(nom.encode())
        h.update((racine / nom).read_bytes())
    # Séries dérivées (MES, boue au fond, H2S, alcalinité…) calculées dans le tableau de bord :
    # seules ces fonctions entrent, pas l'affichage (lu sans importer Streamlit).
    tableau = racine / "dashboard_advanced.py"
    h.update(_code_calcul_tableau(str(tableau), tableau.stat().st_mtime_ns))
    return h.hexdigest()[:12]


@functools.lru_cache(maxsize=4)
def _code_calcul_tableau(chemin: str, _mtime_ns: int) -> bytes:
    """Code source des fonctions de calcul du tableau de bord (relu si le fichier change)."""
    source = Path(chemin).read_text(encoding="utf-8")
    return b"".join((ast.get_source_segment(source, n) or "").encode()
                    for n in ast.parse(source).body
                    if isinstance(n, ast.FunctionDef) and n.name in _FONCTIONS_TABLEAU)


def _ligne(r: Any) -> dict[str, Any]:
    d = dict(r)
    for k in ("valeurs", "details", "donnees", "params"):
        if k in d:
            d[k] = json.loads(d[k])
    return d


# --------------------------------------------------------------------------- fiches
def creer(nom: str, job: Mapping[str, Any], *, par: str, note: str = "",
          path: Path | None = None) -> int:
    """Nouvelle fiche (version suivante du même nom) à partir d'un calcul de calage terminé."""
    nom = nom.strip()
    if not nom:
        raise ValueError("nom de fiche vide")
    if job.get("type") != "calage" or job.get("statut") != "termine":
        raise ValueError("une fiche se crée depuis un calage terminé")
    r = job["resultat"]
    if r.get("vrais"):
        raise ValueError("une expérience jumelle ne donne pas de fiche : ses mesures sont "
                         "fabriquées par le modèle")
    if not r.get("valeurs"):
        raise ValueError("ce calage n'a calé aucun paramètre")
    details = {"etapes": r["etapes"], "rmse_avant": r["rmse_avant"],
               "rmse_apres": r["rmse_apres"], "duree_d": r["duree_d"],
               "n_mesures": r["n_mesures"], "jours_aliment": r.get("jours_aliment")}
    with _Db(path) as con:
        v = con.execute("SELECT COALESCE(MAX(version), 0) + 1 FROM fiches_calage WHERE nom = ?",
                        (nom,)).fetchone()[0]
        cur = con.execute(
            "INSERT INTO fiches_calage (nom, version, bassin, empreinte_donnees, empreinte_modele,"
            " calcul_id, valeurs, details, donnees, params, note, cree_par, cree_le) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (nom, int(v), r["bassin"], r["empreinte"], empreinte_modele(), job.get("id"),
             _json(r["valeurs"]), _json(details), _json(job["params"]["donnees"]),
             _json(job["params"]["params"]), note.strip(), par, _maintenant()))
        return int(cur.lastrowid)


def lire(id_: int, path: Path | None = None) -> dict[str, Any] | None:
    with _Db(path) as con:
        r = con.execute("SELECT * FROM fiches_calage WHERE id = ?", (int(id_),)).fetchone()
    return _ligne(r) if r else None


def lister(*, avec_retirees: bool = True, path: Path | None = None) -> list[dict[str, Any]]:
    """Fiches les plus récentes d'abord, sans les copies de données (légères)."""
    q = ("SELECT id, nom, version, statut, bassin, empreinte_donnees, empreinte_modele, "
         "calcul_id, valeurs, note, cree_par, cree_le, statut_par, statut_le FROM fiches_calage")
    if not avec_retirees:
        q += " WHERE statut != 'retire'"
    with _Db(path) as con:
        return [_ligne(r) for r in con.execute(q + " ORDER BY nom, version DESC")]


def validations(fiche_id: int, path: Path | None = None) -> list[dict[str, Any]]:
    with _Db(path) as con:
        rows = con.execute("SELECT * FROM fiches_validations WHERE fiche_id = ? ORDER BY id DESC",
                           (int(fiche_id),)).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["rmse_defaut"], d["rmse_fiche"] = json.loads(d["rmse_defaut"]), json.loads(d["rmse_fiche"])
        d["reussi"] = bool(d["reussi"])
        out.append(d)
    return out


def peut_valider(fiche_id: int, path: Path | None = None) -> tuple[bool, str]:
    f = lire(fiche_id, path)
    if f is None:
        return False, "fiche introuvable"
    if f["statut"] != "brouillon":
        return False, f"la fiche est déjà « {LIBELLE_STATUT[f['statut']]} »"
    ok = [v for v in validations(fiche_id, path) if v["type"] == "validation" and v["reussi"]
          and v["empreinte_modele"] == empreinte_modele()]
    if not ok:
        return False, ("il faut d'abord une validation réussie sur un autre jeu de données "
                       "(autre bassin ou autre cycle), avec le modèle actuel")
    return True, ""


def changer_statut(fiche_id: int, statut: str, *, par: str, path: Path | None = None) -> None:
    """brouillon → validée (si une validation l'autorise) ; brouillon ou validée → retirée."""
    if statut not in STATUTS:
        raise ValueError(f"statut inconnu : {statut}")
    f = lire(fiche_id, path)
    if f is None:
        raise ValueError("fiche introuvable")
    if f["statut"] == "retire":
        raise ValueError("une fiche retirée ne revient pas : créez une nouvelle version")
    if statut == "valide":
        ok, raison = peut_valider(fiche_id, path)
        if not ok:
            raise ValueError(raison)
    elif statut == "brouillon":
        raise ValueError("une fiche ne redevient pas brouillon")
    with _Db(path) as con:
        con.execute("UPDATE fiches_calage SET statut = ?, statut_par = ?, statut_le = ? "
                    "WHERE id = ?", (statut, par, _maintenant(), int(fiche_id)))


def etat_modele(fiche: Mapping[str, Any], path: Path | None = None) -> dict[str, Any]:
    """La fiche a-t-elle été calée (ou recontrôlée) avec le modèle actuel ?"""
    actuel = empreinte_modele()
    if fiche["empreinte_modele"] == actuel:
        return {"a_jour": True, "texte": "calée avec le modèle actuel"}
    ctrl = [v for v in validations(fiche["id"], path)
            if v["type"] == "controle" and v["empreinte_modele"] == actuel]
    if not ctrl:
        return {"a_jour": False, "texte": "le modèle a changé depuis le calage : à recontrôler"}
    if ctrl[0]["reussi"]:
        return {"a_jour": True, "texte": "recontrôlée avec le modèle actuel : erreur stable"}
    return {"a_jour": False, "degradee": True,
            "texte": "recontrôlée avec le modèle actuel : l'erreur s'est dégradée, recaler"}


def resume(fiche: Mapping[str, Any]) -> str:
    """Une ligne lisible : nom, version, statut, valeurs."""
    vals = ", ".join(f"{k.split('.', 1)[1]} = {v:.3g}" for k, v in fiche["valeurs"].items())
    return (f"{fiche['nom']} v{fiche['version']} ({LIBELLE_STATUT[fiche['statut']]}) · "
            f"{fiche['bassin']} · {vals}")


def exporter_yaml(fiche: Mapping[str, Any]) -> str:
    """Les seules valeurs calées, au format des sections d'un scénario YAML, avec l'origine."""
    sections: dict[str, dict[str, float]] = {}
    for cle, v in fiche["valeurs"].items():
        groupe, nom = cle.split(".", 1)
        sections.setdefault(groupe, {})[nom] = round(float(v), 6)
    entete = (f"# Fiche de calage « {fiche['nom']} » version {fiche['version']} "
              f"({LIBELLE_STATUT[fiche['statut']]})\n"
              f"# Bassin {fiche['bassin']} · données {fiche['empreinte_donnees']} · "
              f"modèle {fiche['empreinte_modele']} · créée le {fiche['cree_le'][:10]} "
              f"par {fiche['cree_par']}\n"
              "# À fusionner dans les sections d'un scénario (fish:, bio:).\n")
    return entete + yaml.safe_dump(sections, allow_unicode=True, sort_keys=True)


def appliquer(params: Mapping[str, Any], fiche: Mapping[str, Any]) -> dict[str, Any]:
    """Paramètres du tableau de bord avec les valeurs de la fiche par-dessus."""
    return etudes.appliquer(params, fiche["valeurs"])


# --------------------------------------------------------------------------- validation
def _reussi(type_: str, rmse_defaut: Mapping[str, float], rmse_fiche: Mapping[str, float],
            reference: Mapping[str, float], cles: list[str]) -> bool:
    cles = [k for k in cles if k in rmse_fiche]
    if not cles:
        return False
    if type_ == "validation":
        return all(rmse_fiche[k] <= rmse_defaut.get(k, math.inf) for k in cles)
    return all(rmse_fiche[k] <= (1.0 + TOLERANCE_CONTROLE) * reference.get(k, math.inf)
               for k in cles)


def valider(job: Mapping[str, Any], rapport: etudes.Rapport) -> dict[str, Any]:
    """Prédit un jeu de données avec les valeurs de la fiche, **sans recaler**, et compare aux
    paramètres de départ. ``job`` : ``{"fiche_id", "donnees"?, "type"}`` ; sans ``donnees``,
    ce sont celles de la fiche (contrôle après un changement de modèle)."""
    f = lire(int(job["fiche_id"]))
    if f is None:
        raise ValueError("fiche introuvable")
    donnees = job.get("donnees") or f["donnees"]
    type_ = job.get("type") or ("controle" if donnees is f["donnees"] else "validation")
    if type_ == "validation" and calage.empreinte(donnees) == f["empreinte_donnees"]:
        raise ValueError("une validation se fait sur d'autres données que celles du calage")
    obs = list(donnees["observations"])
    p = calage.preparer(f["params"], donnees)
    rapport(0.05, "Simulation avec les paramètres de départ")
    res0, cfg0 = calage._lancer(p)
    rmse_defaut = calage._rmse(res0, cfg0, obs)
    rapport(0.5, "Simulation avec les valeurs de la fiche")
    res1, cfg1 = calage._lancer(etudes.appliquer(p, f["valeurs"]))
    rmse_fiche = calage._rmse(res1, cfg1, obs)
    cles = [o for e in f["details"]["etapes"] if not e["ignore"]
            for o in calage.BLOCS[e["bloc"]]["obs"]]
    reussi = _reussi(type_, rmse_defaut, rmse_fiche, f["details"]["rmse_apres"], cles)
    with _Db() as con:
        con.execute(
            "INSERT INTO fiches_validations (fiche_id, type, bassin, empreinte_donnees, "
            "empreinte_modele, rmse_defaut, rmse_fiche, reussi, calcul_id, cree_le) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (f["id"], type_, donnees.get("bassin") or "", calage.empreinte(donnees),
             empreinte_modele(), _json(rmse_defaut), _json(rmse_fiche), int(reussi),
             job.get("calcul_id"), _maintenant()))
    rapport(1.0, "Terminé")
    return {"fiche_id": f["id"], "type": type_, "bassin": donnees.get("bassin"),
            "rmse_defaut": rmse_defaut, "rmse_fiche": rmse_fiche, "reussi": reussi,
            "cles": cles, "observations": obs,
            "courbes_defaut": calage._courbes(res0, cfg0, obs, donnees["duree_d"]),
            "courbes_fiche": calage._courbes(res1, cfg1, obs, donnees["duree_d"])}
