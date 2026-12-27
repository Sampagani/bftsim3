"""Journal de l'app mobile : lots d'entrées envoyées par le téléphone, dédoublonnées par ``uuid``.

Le téléphone note tout hors ligne (mesures, tâches faites, bilan du soir, réponses aux messages)
puis envoie ses entrées par lots dès qu'il a du réseau. Une entrée peut donc arriver deux fois
(réseau coupé avant la réponse) : son ``uuid`` la rend idempotente. Chaque entrée est acceptée
ou refusée **seule**, avec un motif lisible ; une entrée refusée n'est pas gardée, l'éleveur
peut la corriger et la renvoyer.

Types d'entrée et leur ``corps`` :

* ``mesure`` : ``{valeurs: {cle: nombre|null}, remarque?}`` → mêmes tables que la saisie
  terrain (``terrain.enregistrer``), donc visibles dans le tableau de bord et le calage ;
* ``tache`` : ``{tache: id, etat: fait|plus_tard|annule}`` → gardée au journal (l'``id`` est
  celui de ``ferme.taches``) ;
* ``bilan`` : ``{morts?, observations?}`` → morts du jour (mesure ``morts``) et observations
  (remarque du jour), visibles dans le tableau de bord Streamlit ;
* ``message`` : ``{message: id, statut: lu|fait, reponse?}`` → suite donnée à un message du
  conseiller (``suivi.marquer``).
"""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping

from bftsim3 import ferme, suivi, terrain
from bftsim3.store import aujourdhui, connexion

TYPES = ("mesure", "tache", "bilan", "message")
ETATS_TACHE = ("fait", "defait", "plus_tard", "annule")
LOT_MAX = 200                      # entrées par lot au plus
JOURS_APRES_CYCLE = 30             # comme ferme.enregistrer_journee

_SCHEMA = """
CREATE TABLE IF NOT EXISTS journal_mobile (
    ferme_id  INTEGER NOT NULL,
    uuid      TEXT NOT NULL,
    type      TEXT NOT NULL,
    bassin    TEXT NOT NULL,
    jour      INTEGER NOT NULL,
    corps     TEXT NOT NULL,
    par       TEXT NOT NULL DEFAULT '',
    recu_le   TEXT NOT NULL,
    PRIMARY KEY (ferme_id, uuid)
);
CREATE INDEX IF NOT EXISTS journal_mobile_b ON journal_mobile (bassin, jour);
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


class Refus(ValueError):
    """Entrée refusée ; le message est le motif montré à l'éleveur."""


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _jour(e: Mapping[str, Any]) -> int:
    j = e.get("jour")
    if isinstance(j, bool) or not isinstance(j, int):
        raise Refus("jour du cycle manquant (nombre entier)")
    return j


def _date_du_jour(b: Mapping[str, Any], j: int) -> date:
    duree = int(b["fiche"]["duree_j"])
    if not (0 <= j <= duree + JOURS_APRES_CYCLE):
        raise Refus(f"jour {j} hors du cycle (0 à {duree})")
    jour = date.fromisoformat(b["fiche"]["mise_en_eau"]) + timedelta(days=j)
    if jour > aujourdhui() + timedelta(days=1):
        raise Refus("jour futur : impossible d'enregistrer")
    return jour


def _nombre(x: Any, nom: str) -> float | None:
    if x is None or x == "":
        return None
    if isinstance(x, bool) or not isinstance(x, (int, float, str)):
        raise Refus(f"{nom} : nombre attendu")
    try:
        return float(x)
    except ValueError:
        raise Refus(f"{nom} : nombre attendu") from None


def _ajouter_remarque(bassin: str, jour: date, texte: str, path: Path | None) -> str:
    """Remarque du jour complétée (sans écraser celle déjà notée)."""
    df = terrain.tableau(bassin, path)
    avant = ""
    if not df.empty and "remarque" in df:
        ligne = df[df["jour"] == jour]
        if not ligne.empty and isinstance(ligne.iloc[0]["remarque"], str):
            avant = ligne.iloc[0]["remarque"]
    if texte in avant:
        return avant
    return f"{avant} · {texte}" if avant else texte


def _appliquer(e: Mapping[str, Any], b: Mapping[str, Any], par: str, path: Path | None) -> None:
    corps = e["corps"]
    t = e["type"]
    if t == "message":
        try:
            mid = int(corps.get("message"))
        except (TypeError, ValueError):
            raise Refus("message : identifiant attendu") from None
        try:
            suivi.marquer(mid, b["bassin"], str(corps.get("statut", "")),
                          reponse=str(corps.get("reponse") or ""), path=path)
        except LookupError:
            raise Refus("message introuvable pour ce bassin") from None
        return
    jour = _date_du_jour(b, _jour(e))
    quand = terrain.note_le(e.get("age_s"))
    if t == "tache":
        if not str(corps.get("tache") or "").strip():
            raise Refus("tâche : identifiant manquant")
        if corps.get("etat") not in ETATS_TACHE:
            raise Refus("tâche : état « fait », « defait », « plus_tard » ou « annule »")
        return
    if t == "mesure":
        valeurs = corps.get("valeurs")
        if not isinstance(valeurs, Mapping):
            raise Refus("mesure : valeurs manquantes")
        propres = {str(k): _nombre(v, str(k)) for k, v in valeurs.items()}
        remarque = str(corps.get("remarque") or "").strip()[:1000]
        terrain.enregistrer(b["bassin"], jour, propres, par=par, source="mobile",
                            remarque=remarque, note_le=quand, path=path)
        return
    # bilan du soir
    morts = _nombre(corps.get("morts"), "morts")
    obs = str(corps.get("observations") or "").strip()[:1000]
    if morts is None and not obs:
        raise Refus("bilan vide : ni morts ni observations")
    remarque = _ajouter_remarque(b["bassin"], jour, f"Bilan du soir : {obs}", path) if obs else ""
    if morts is not None:                       # total du jour : le bilan noté en dernier l'emporte
        terrain.enregistrer(b["bassin"], jour, {"morts": morts}, par=par, source="mobile",
                            note_le=quand, path=path)
    if remarque:                                # observations : toujours ajoutées, jamais effacées
        terrain.enregistrer(b["bassin"], jour, {}, par=par, source="mobile", remarque=remarque,
                            path=path)


def recevoir(ferme_id: int, entrees: list[Mapping[str, Any]], *, par: str,
             path: Path | None = None) -> dict[str, Any]:
    """Traite un lot ; renvoie ``{acceptees, doublons, refusees: [{uuid, motif}]}``.

    ``acceptees`` liste les ``uuid`` enregistrés, doublons compris (déjà reçus : le téléphone
    peut les retirer de sa file) ; ``doublons`` en donne le nombre."""
    if len(entrees) > LOT_MAX:
        raise ValueError(f"lot trop gros : {LOT_MAX} entrées au plus")
    acceptees: list[str] = []
    refusees: list[dict[str, str]] = []
    doublons = 0
    vus: set[str] = set()
    for e in entrees:
        uid = str(e.get("uuid") or "").strip()
        if not uid:
            refusees.append({"uuid": "", "motif": "uuid manquant"})
            continue
        if uid in vus:                                   # deux fois dans le même lot
            doublons += 1
            acceptees.append(uid)
            continue
        vus.add(uid)
        with _Db(path) as con:
            deja = con.execute("SELECT 1 FROM journal_mobile WHERE ferme_id = ? AND uuid = ?",
                               (ferme_id, uid)).fetchone()
        if deja:
            doublons += 1
            acceptees.append(uid)
            continue
        try:
            if e.get("type") not in TYPES:
                raise Refus(f"type inconnu : {e.get('type')!r}")
            if not isinstance(e.get("corps"), Mapping):
                raise Refus("corps manquant")
            b = ferme.bassin_de_ferme(str(e.get("bassin") or ""), ferme_id, path)
            if b is None:
                raise Refus("bassin inconnu")
            _appliquer(e, b, par, path)
        except ValueError as exc:                        # Refus, ou bornes de terrain.controler
            refusees.append({"uuid": uid, "motif": str(exc)})
            continue
        with _Db(path) as con:
            con.execute("INSERT OR IGNORE INTO journal_mobile (ferme_id, uuid, type, bassin, jour, "
                        "corps, par, recu_le) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (ferme_id, uid, e["type"], b["bassin"], e["jour"] if isinstance(e.get("jour"), int) else 0,
                         json.dumps(e["corps"], ensure_ascii=False), par, _maintenant()))
        acceptees.append(uid)
    return {"acceptees": acceptees, "doublons": doublons, "refusees": refusees}


def entrees(bassin: str, *, type_: str | None = None, ferme_id: int | None = None,
            jour: int | None = None, path: Path | None = None) -> list[dict[str, Any]]:
    """Entrées reçues d'un bassin (les plus anciennes d'abord), filtrables par type, ferme et jour."""
    q = "SELECT * FROM journal_mobile WHERE bassin = ?"
    args: tuple[Any, ...] = (bassin,)
    if type_:
        q += " AND type = ?"
        args += (type_,)
    if ferme_id is not None:
        q += " AND ferme_id = ?"
        args += (ferme_id,)
    if jour is not None:
        q += " AND jour = ?"
        args += (jour,)
    with _Db(path) as con:
        rows = con.execute(q + " ORDER BY recu_le, rowid", args).fetchall()
    return [{**dict(r), "corps": json.loads(r["corps"])} for r in rows]
