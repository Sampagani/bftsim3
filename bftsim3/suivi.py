"""Suivi des bassins par le conseiller, et messages du conseiller à l'éleveur.

**Suivi** : pour chaque bassin d'une ferme, un niveau (rouge, orange, vert, gris) et ses raisons :

* rouge : une mesure d'aujourd'hui ou d'hier dépasse un seuil d'alerte (O₂, NO₂, NH₃, MES,
  alcalinité, pH) ;
* orange : pas de saisie depuis ``JOURS_SANS_SAISIE`` jours ou plus, poids pesé loin du plan,
  aliment noté loin de la consigne plusieurs jours de suite, protocole de mesure mal suivi, ou
  plan en échec ;
* vert : cycle en cours sans rien de tout cela ;
* gris : cycle pas commencé, terminé, ou plan pas encore calculé.

**Messages** : le conseiller écrit sur un bassin ; l'éleveur le voit en haut de son écran
« Aujourd'hui », le marque lu puis fait, et peut répondre. Tout reste dans l'historique du bassin.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping

from bftsim3 import ferme, terrain
from bftsim3.store import aujourdhui, connexion

JOURS_SANS_SAISIE = 2           # orange à partir de 2 jours sans aucune saisie
ECART_POIDS = 0.15              # pesée à plus de ±15 % du plan
ECART_ALIMENT = 0.20            # aliment noté à plus de ±20 % de la consigne…
JOURS_ECART_ALIMENT = 3         # …au moins 3 jours de suite
TAUX_PROTOCOLE_MIN = 0.60       # moins de 60 % des mesures demandées sur 7 jours
NIVEAUX = ("rouge", "orange", "vert", "gris")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS messages_bassin (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    bassin      TEXT NOT NULL,
    auteur      TEXT NOT NULL,
    texte       TEXT NOT NULL,
    cree_le     TEXT NOT NULL,
    statut      TEXT NOT NULL DEFAULT 'envoye' CHECK (statut IN ('envoye', 'lu', 'fait')),
    lu_le       TEXT,
    fait_le     TEXT,
    reponse     TEXT NOT NULL DEFAULT '',
    repondu_le  TEXT,
    reponse_vue INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS messages_bassin_b ON messages_bassin (bassin, id);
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


# --------------------------------------------------------------------------- messages
def envoyer(bassin: str, texte: str, *, par: str, path: Path | None = None) -> int:
    texte = texte.strip()
    if not texte:
        raise ValueError("message vide")
    if len(texte) > 2000:
        raise ValueError("message trop long (2000 caractères au plus)")
    if ferme.bassin_de_ferme(bassin, None, path) is None:
        raise ValueError(f"bassin {bassin} introuvable")
    with _Db(path) as con:
        return int(con.execute("INSERT INTO messages_bassin (bassin, auteur, texte, cree_le) "
                               "VALUES (?, ?, ?, ?)", (bassin, par, texte, _maintenant())).lastrowid)


def messages(bassin: str, *, ouverts: bool = False, path: Path | None = None
             ) -> list[dict[str, Any]]:
    """Messages d'un bassin, du plus récent au plus ancien (``ouverts`` : pas encore faits)."""
    q = "SELECT * FROM messages_bassin WHERE bassin = ?"
    if ouverts:
        q += " AND statut != 'fait'"
    with _Db(path) as con:
        return [dict(r) for r in con.execute(q + " ORDER BY id DESC", (bassin,))]


def marquer(message_id: int, bassin: str, statut: str, *, reponse: str = "",
            path: Path | None = None) -> dict[str, Any]:
    """L'éleveur marque un message lu ou fait, et peut répondre (le bassin doit correspondre)."""
    if statut not in ("lu", "fait"):
        raise ValueError("statut : « lu » ou « fait »")
    reponse = reponse.strip()
    if len(reponse) > 1000:
        raise ValueError("réponse trop longue (1000 caractères au plus)")
    now = _maintenant()
    with _Db(path) as con:
        m = con.execute("SELECT * FROM messages_bassin WHERE id = ? AND bassin = ?",
                        (message_id, bassin)).fetchone()
        if m is None:
            raise LookupError("message introuvable")
        nouveau = "fait" if statut == "fait" or m["statut"] == "fait" else "lu"
        con.execute(
            "UPDATE messages_bassin SET statut = ?, lu_le = COALESCE(lu_le, ?), "
            "fait_le = CASE WHEN ? = 'fait' THEN COALESCE(fait_le, ?) ELSE fait_le END "
            "WHERE id = ?", (nouveau, now, nouveau, now, message_id))
        if reponse:
            con.execute("UPDATE messages_bassin SET reponse = ?, repondu_le = ?, reponse_vue = 0 "
                        "WHERE id = ?", (reponse, now, message_id))
        return dict(con.execute("SELECT * FROM messages_bassin WHERE id = ?",
                                (message_id,)).fetchone())


def reponses_vues(bassin: str, path: Path | None = None) -> int:
    """Le conseiller a lu les réponses de l'éleveur sur ce bassin."""
    with _Db(path) as con:
        return con.execute("UPDATE messages_bassin SET reponse_vue = 1 WHERE bassin = ? "
                           "AND reponse_vue = 0", (bassin,)).rowcount


def _compter_messages(path: Path | None) -> dict[str, dict[str, int]]:
    with _Db(path) as con:
        rows = con.execute(
            "SELECT bassin, SUM(statut = 'envoye') AS non_lus, SUM(statut != 'fait') AS ouverts, "
            "SUM(reponse_vue = 0) AS reponses FROM messages_bassin GROUP BY bassin").fetchall()
    return {r["bassin"]: {"non_lus": int(r["non_lus"] or 0), "ouverts": int(r["ouverts"] or 0),
                          "reponses": int(r["reponses"] or 0)} for r in rows}


# --------------------------------------------------------------------------- suivi
def _protocole(mesures: Mapping[int, set[str]], j_cur: int, duree: int) -> tuple[int, int]:
    """(mesures faites, mesures demandées) sur les 7 derniers jours révolus du cycle."""
    faites = demandees = 0
    for j in range(max(0, j_cur - 7), min(j_cur, duree)):
        voulues = {p["cle"] for p in ferme.prelevements(j) if not p["si_fait"]}
        demandees += len(voulues)
        faites += len(voulues & mesures.get(j, set()))
    return faites, demandees


def etat_bassin(b: Mapping[str, Any], aujourd_hui: date | None = None,
                path: Path | None = None) -> dict[str, Any]:
    """Niveau et raisons d'un bassin (voir le docstring du module)."""
    auj = aujourd_hui or aujourdhui()
    fiche = b["fiche"]
    debut = date.fromisoformat(fiche["mise_en_eau"])
    duree = int(fiche["duree_j"])
    j_cur = (auj - debut).days
    ref = ferme.plan_reference(b["bassin"], path)
    contenu = (ferme.contenu_plan(int(ref["id"]), path, avec_taches=False)
               if ref and ref["statut"] == "pret" else None)

    df = terrain.tableau(b["bassin"], path)
    par_jour: dict[int, dict[str, float]] = {}
    if not df.empty:
        for _, r in df.iterrows():
            j = (r["jour"] - debut).days
            par_jour[j] = {m.cle: float(r[m.cle]) for m in terrain.MESURES
                           if m.cle in r and r[m.cle] == r[m.cle]}
    jours_saisis = sorted(j for j, v in par_jour.items() if v)
    derniere = jours_saisis[-1] if jours_saisis else None

    rouges: list[str] = []
    oranges: list[str] = []
    infos: list[str] = []

    # Alertes sur les mesures d'aujourd'hui ou d'hier
    for j in (j_cur, j_cur - 1):
        if j in par_jour:
            for a in terrain.alertes(par_jour[j], ferme.reperes_bassin(fiche)):
                rouges.append(f"j{j} : {a}")
            break

    en_cours = 0 <= j_cur < duree
    for j in (j_cur, j_cur - 1):
        chute = ferme.chute_du_floc(par_jour, j)
        if chute:
            oranges.append(f"j{j} : {chute}")
            break
    if en_cours:
        attente = j_cur - (derniere if derniere is not None else -1)
        if derniere is None and j_cur >= JOURS_SANS_SAISIE:
            oranges.append(f"aucune saisie depuis le début du cycle ({j_cur} jours)")
        elif derniere is not None and attente > JOURS_SANS_SAISIE:
            oranges.append(f"aucune saisie depuis {attente} jours (dernière : j{derniere})")

    if contenu:
        s, cons = contenu["series"], contenu["consignes"]
        pesees = [j for j in jours_saisis if "poids_moyen" in par_jour[j] and 0 <= j <= duree]
        if pesees:
            j = pesees[-1]
            prevu = s["poids_moyen"][j]
            reel = par_jour[j]["poids_moyen"]
            if prevu:
                e = reel / prevu - 1.0
                if abs(e) > ECART_POIDS:
                    oranges.append(f"poids pesé j{j} : {reel:.0f} g contre {prevu:.0f} g prévu "
                                   f"({100 * e:+.0f} %)")
        suite = 0
        pire = 0.0
        for j in range(min(j_cur, duree) - 1, -1, -1):
            v = par_jour.get(j, {}).get("aliment")
            c = cons[j]["aliment_kg"] if j < len(cons) else None
            if v is None or not c:
                break
            e = v / c - 1.0
            if abs(e) <= ECART_ALIMENT:
                break
            if suite and (e > 0) != (pire > 0):
                break
            suite += 1
            pire = e if abs(e) > abs(pire) else pire
        if suite >= JOURS_ECART_ALIMENT:
            oranges.append(f"aliment noté à {100 * pire:+.0f} % de la consigne, {suite} jours "
                           "de suite")

    taux = None
    if en_cours and j_cur >= 1:
        mes = {j: set(v) for j, v in par_jour.items()}
        faites, demandees = _protocole(mes, j_cur, duree)
        if demandees:
            taux = faites / demandees
            if taux < TAUX_PROTOCOLE_MIN and j_cur >= 3:
                oranges.append(f"protocole suivi à {100 * taux:.0f} % sur 7 jours "
                               f"({faites} mesures sur {demandees})")

    if ref is None:
        infos.append("pas de plan")
    elif ref["statut"] == "calcul":
        infos.append("plan en calcul")
    elif ref["statut"] == "echec":
        oranges.append(f"plan en échec : {ref.get('message', '')}")
    if j_cur < 0:
        infos.append(f"démarre dans {-j_cur} j")
    elif j_cur >= duree:
        infos.append("cycle terminé")

    if rouges:
        niveau = "rouge"
    elif oranges:
        niveau = "orange"
    elif en_cours and contenu:
        niveau = "vert"
    else:
        niveau = "gris"
    return {"bassin": b["bassin"], "nom": b["nom"], "ferme": b.get("ferme", ""),
            "ferme_id": b["ferme_id"], "j": j_cur, "duree": duree, "niveau": niveau,
            "raisons": rouges + oranges, "infos": infos,
            "derniere_saisie": None if derniere is None else (debut + timedelta(days=derniere)
                                                              ).isoformat(),
            "derniere_saisie_j": derniere, "taux_protocole": taux,
            "jours_saisis": len(jours_saisis)}


def tableau(aujourd_hui: date | None = None, path: Path | None = None) -> list[dict[str, Any]]:
    """Tous les bassins des fermes, du plus urgent au moins urgent."""
    msgs = _compter_messages(path)
    out = []
    for b in ferme.tous_les_bassins(path):
        e = etat_bassin(b, aujourd_hui, path)
        e["messages"] = msgs.get(b["bassin"], {"non_lus": 0, "ouverts": 0, "reponses": 0})
        out.append(e)
    out.sort(key=lambda e: (NIVEAUX.index(e["niveau"]), -len(e["raisons"]), e["ferme"], e["nom"]))
    return out
