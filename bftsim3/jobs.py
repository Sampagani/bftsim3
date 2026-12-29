"""File de calculs longs (SQLite) et travailleur qui les exécute en arrière-plan.

Un calcul soumis attend dans la table ``calculs``. Le travailleur le lance dans un **processus
séparé** (``python -m bftsim3.jobs executer <id>``) : la page reste réactive, on peut la fermer
et revenir, et l'annulation arrête vraiment le processus.

Le tableau de bord démarre lui-même un travailleur dans son processus (variable
``BFTSIM_TRAVAILLEUR=0`` pour l'en empêcher). On peut aussi en lancer un à part :

    python -m bftsim3.jobs travailleur

Statuts : en_attente → en_cours → termine | echec | annule.
"""

from __future__ import annotations

import json
import logging
import math
import os
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import IO, Any

from bftsim3.store import chemin_db, connexion

journal = logging.getLogger("bftsim3.jobs")

STATUTS_ACTIFS = ("en_attente", "en_cours")
LIBELLE_STATUT = {"en_attente": "En attente", "en_cours": "En cours", "termine": "Terminé",
                  "echec": "Échec", "annule": "Annulé"}

_SCHEMA = """
CREATE TABLE IF NOT EXISTS calculs (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    type         TEXT NOT NULL,
    titre        TEXT NOT NULL,
    params       TEXT NOT NULL,
    statut       TEXT NOT NULL DEFAULT 'en_attente',
    progression  REAL NOT NULL DEFAULT 0,
    message      TEXT NOT NULL DEFAULT '',
    annuler      INTEGER NOT NULL DEFAULT 0,
    pid          INTEGER,
    cree_par     TEXT NOT NULL,
    cree_le      TEXT NOT NULL,
    debut        TEXT,
    fin          TEXT,
    resultat     TEXT
);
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


def _json(o: Any) -> str:
    def propre(x: Any) -> Any:                  # NaN/inf ne sont pas du JSON valide
        if isinstance(x, float) and not math.isfinite(x):
            return None
        if isinstance(x, dict):
            return {str(k): propre(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [propre(v) for v in x]
        return x
    return json.dumps(propre(o), ensure_ascii=False)


# --------------------------------------------------------------------------- file
def soumettre(type_: str, titre: str, params: dict[str, Any], *, par: str,
              path: Path | None = None) -> int:
    from bftsim3.etudes import TYPES
    if type_ not in TYPES:
        raise ValueError(f"type de calcul inconnu : {type_}")
    with _Db(path) as con:
        cur = con.execute("INSERT INTO calculs (type, titre, params, cree_par, cree_le) "
                          "VALUES (?, ?, ?, ?, ?)",
                          (type_, titre, _json(params), par, _maintenant()))
        return int(cur.lastrowid)


def _ligne(r: Any, complet: bool) -> dict[str, Any]:
    d = dict(r)
    if complet:
        d["params"] = json.loads(d["params"])
        d["resultat"] = json.loads(d["resultat"]) if d["resultat"] else None
    else:
        d.pop("params", None)
        d.pop("resultat", None)
    return d


def lire(id_: int, path: Path | None = None) -> dict[str, Any] | None:
    with _Db(path) as con:
        r = con.execute("SELECT * FROM calculs WHERE id = ?", (id_,)).fetchone()
    return _ligne(r, True) if r else None


def lister(*, par: str | None = None, type_: str | None = None, statut: str | None = None,
           limite: int = 200, path: Path | None = None) -> list[dict[str, Any]]:
    """Calculs du plus récent au plus ancien, sans paramètres ni résultats (légers)."""
    q, args = "SELECT * FROM calculs WHERE 1 = 1", []
    for col, val in (("cree_par", par), ("type", type_), ("statut", statut)):
        if val is not None:
            q += f" AND {col} = ?"
            args.append(val)
    q += " ORDER BY id DESC LIMIT ?"
    args.append(int(limite))
    with _Db(path) as con:
        return [_ligne(r, False) for r in con.execute(q, args).fetchall()]


def annuler(id_: int, path: Path | None = None) -> bool:
    """En attente : annulé tout de suite. En cours : le travailleur arrête le processus."""
    with _Db(path) as con:
        n = con.execute("UPDATE calculs SET statut = 'annule', fin = ?, message = 'Annulé' "
                        "WHERE id = ? AND statut = 'en_attente'", (_maintenant(), id_)).rowcount
        if n:
            return True
        return con.execute("UPDATE calculs SET annuler = 1 WHERE id = ? AND statut = 'en_cours'",
                           (id_,)).rowcount > 0


def _maj(id_: int, path: Path | None = None, **champs: Any) -> None:
    cols = ", ".join(f"{k} = ?" for k in champs)
    with _Db(path) as con:
        con.execute(f"UPDATE calculs SET {cols} WHERE id = ?", (*champs.values(), id_))


# --------------------------------------------------------------------------- exécution
def executer(id_: int, path: Path | None = None) -> None:
    """Exécute un calcul déjà marqué « en_cours » (dans le processus courant)."""
    from bftsim3.etudes import TYPES
    job = lire(id_, path)
    if job is None:
        raise SystemExit(f"calcul {id_} introuvable")
    dernier = [0.0]

    def rapport(fraction: float, message: str) -> None:
        now = time.monotonic()
        if fraction >= 1.0 or now - dernier[0] > 0.5:     # pas plus de 2 écritures par seconde
            dernier[0] = now
            _maj(id_, path, progression=float(min(1.0, max(0.0, fraction))), message=message)

    try:
        resultat = TYPES[job["type"]](job["params"], rapport)
    except Exception as exc:
        _maj(id_, path, statut="echec", fin=_maintenant(),
             message=f"{type(exc).__name__}: {exc}",
             resultat=_json({"trace": traceback.format_exc()}))
        raise SystemExit(1) from None
    _maj(id_, path, statut="termine", progression=1.0, fin=_maintenant(),
         message="Terminé", resultat=_json(resultat))


ATTENTE_MAX_MIN = 10            # sans calcul en cours : le programme de calcul ne tourne pas
DUREE_MAX_H = 12                # au-delà, un calcul est bloqué : il est arrêté


def _age_min(quand: str | None) -> float:
    if not quand:
        return 0.0
    d = datetime.fromisoformat(quand)
    d = d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - d).total_seconds() / 60.0


def message_attente(job: Mapping[str, Any], path: Path | None = None) -> str:
    """Explication si un calcul attend depuis trop longtemps sans qu'aucun autre ne tourne."""
    if job["statut"] != "en_attente" or _age_min(job["cree_le"]) < ATTENTE_MAX_MIN:
        return ""
    with _Db(path) as con:
        if con.execute("SELECT 1 FROM calculs WHERE statut = 'en_cours' LIMIT 1").fetchone():
            return ""                            # la file avance : il faut juste patienter
    return (f"Ce calcul attend depuis {_age_min(job['cree_le']):.0f} minutes : le programme de calcul "
            "ne semble pas en marche. Redémarrez l'application sur le serveur, ou prévenez le "
            "responsable.")


def _reserver(path: Path | None = None) -> int | None:
    with _Db(path) as con:
        r = con.execute("SELECT id FROM calculs WHERE statut = 'en_attente' "
                        "ORDER BY id LIMIT 1").fetchone()
        if r is None:
            return None
        n = con.execute("UPDATE calculs SET statut = 'en_cours', debut = ?, message = "
                        "'Démarrage' WHERE id = ? AND statut = 'en_attente'",
                        (_maintenant(), r["id"])).rowcount
    return int(r["id"]) if n else None


def _orphelins(path: Path | None = None) -> None:
    """Calculs restés « en cours » quand le serveur s'est arrêté : marqués en échec."""
    with _Db(path) as con:
        con.execute("UPDATE calculs SET statut = 'echec', fin = ?, message = "
                    "'Interrompu : le serveur a redémarré pendant le calcul. Relancez-le.' "
                    "WHERE statut = 'en_cours'", (_maintenant(),))


def _annule_en_cours(id_: int, path: Path | None = None) -> None:
    """Marque annulé un calcul arrêté, sauf s'il a fini (terminé ou en échec) juste avant."""
    with _Db(path) as con:
        con.execute("UPDATE calculs SET statut = 'annule', fin = ?, message = 'Annulé' "
                    "WHERE id = ? AND statut = 'en_cours'", (_maintenant(), id_))


def _fin_erreurs(sortie: IO[bytes], n: int = 4000) -> str:
    """Derniers octets écrits par le processus dans sa sortie d'erreur."""
    sortie.seek(0, os.SEEK_END)
    sortie.seek(max(0, sortie.tell() - n))
    return sortie.read().decode("utf-8", errors="replace").strip()


def _surveiller(actifs: dict[int, tuple[subprocess.Popen, IO[bytes]]],
                path: Path | None = None) -> None:
    """Applique les annulations et la durée maximale, puis range les calculs finis."""
    for id_, (proc, erreurs) in list(actifs.items()):
        job = lire(id_, path)
        if job and proc.poll() is None and _age_min(job["debut"]) > 60 * DUREE_MAX_H:
            proc.kill()
            proc.wait(10)
            _maj(id_, path, statut="echec", fin=_maintenant(),
                 message=f"Le calcul a dépassé {DUREE_MAX_H} heures : il a été arrêté. "
                         "Relancez-le avec moins d'évaluations.")
        elif job and job["annuler"] and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(10)
            except subprocess.TimeoutExpired:
                proc.kill()
            _annule_en_cours(id_, path)
        if proc.poll() is not None:
            job = lire(id_, path)
            if job and job["statut"] == "en_cours":   # mort sans rien écrire
                trace = _fin_erreurs(erreurs)
                _maj(id_, path, statut="echec", fin=_maintenant(),
                     message="Le calcul a été interrompu (ordinateur en veille, redémarré, ou "
                             "mémoire pleine). Relancez-le.",
                     resultat=_json({"trace": f"code {proc.returncode}\n{trace}".strip()}))
            del actifs[id_]                          # après l'écriture : une erreur la refait
            erreurs.close()


def _lancer_suivant(actifs: dict[int, tuple[subprocess.Popen, IO[bytes]]], db: str,
                    path: Path | None = None) -> bool:
    """Lance le premier calcul en attente ; faux s'il n'y en a pas."""
    id_ = _reserver(path)
    if id_ is None:
        return False
    try:
        erreurs = tempfile.TemporaryFile()
        proc = subprocess.Popen([sys.executable, "-m", "bftsim3.jobs", "executer", str(id_)],
                                env=dict(os.environ, BFTSIM_DB=db),
                                cwd=str(Path(__file__).resolve().parents[1]),
                                stdout=subprocess.DEVNULL, stderr=erreurs)
    except OSError as exc:                           # mémoire ou disque plein
        _maj(id_, path, statut="echec", fin=_maintenant(),
             message=f"Le calcul n'a pas pu démarrer ({exc}). Relancez-le.")
        return True
    actifs[id_] = (proc, erreurs)
    _maj(id_, path, pid=proc.pid)
    return True


def travailleur(arret: threading.Event, *, paralleles: int = 1, pause_s: float = 1.0,
                path: Path | None = None) -> None:
    """Boucle : lance les calculs en attente (``paralleles`` à la fois), applique les
    annulations, détecte les processus morts.

    Une erreur passagère (base verrouillée, disque plein) n'arrête pas la boucle : elle est écrite
    dans la console et le travail reprend un peu plus tard."""
    db = str(path or chemin_db())
    actifs: dict[int, tuple[subprocess.Popen, IO[bytes]]] = {}
    nettoye, echecs = False, 0
    while not arret.is_set():
        try:
            if not nettoye:
                _orphelins(path)
                nettoye = True
            _surveiller(actifs, path)
            while len(actifs) < paralleles and _lancer_suivant(actifs, db, path):
                pass
            echecs = 0
        except Exception as exc:
            echecs += 1
            journal.warning("travailleur de calculs : %s: %s (nouvel essai)",
                            type(exc).__name__, exc)
        arret.wait(min(60.0, pause_s * 2 ** min(echecs, 6)))
    for proc, _ in actifs.values():
        proc.terminate()


def demarrer_en_fond(paralleles: int = 1) -> threading.Event:
    """Démarre le travailleur dans un fil d'exécution ; renvoie l'évènement qui l'arrête."""
    arret = threading.Event()
    threading.Thread(target=travailleur, args=(arret,), kwargs={"paralleles": paralleles},
                     name="bftsim-travailleur", daemon=True).start()
    return arret


def main(argv: list[str]) -> None:
    if len(argv) == 2 and argv[0] == "executer":
        executer(int(argv[1]))
    elif argv and argv[0] == "travailleur":
        n = int(argv[1]) if len(argv) > 1 else int(os.environ.get("BFTSIM_PARALLELES", "1"))
        print(f"Travailleur BFTSim : {n} calcul(s) à la fois, base {chemin_db()}. Ctrl+C pour arrêter.")
        try:
            travailleur(threading.Event(), paralleles=n)
        except KeyboardInterrupt:
            pass
    else:
        print("usage : python -m bftsim3.jobs travailleur [n] | executer <id>")
        raise SystemExit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
