"""Mesures de terrain : définition, contrôle, stockage SQLite, import et lien avec le calage.

Une mesure est une valeur pour un bassin, un jour et une grandeur (``cle``). Saisir de nouveau la
même grandeur le même jour remplace l'ancienne valeur ; le journal d'activité garde la trace.

Les unités de saisie sont celles du terrain (mg/L, mg CaCO3/L, g, kg…).
:func:`observations_calage` les convertit dans les unités du modèle et donne des lignes
directement utilisables par :func:`bftsim3.calib.calibrate_v2`.
"""

from __future__ import annotations

import io
import math
import re
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from bftsim3.chemistry import pka_nh4
from bftsim3.store import connexion

MG_CACO3_PAR_EQ = 50.04


@dataclass(frozen=True)
class Mesure:
    cle: str
    libelle: str
    unite: str
    mini: float                     # bornes physiques : hors de [mini, maxi] = refusé (faute de frappe)
    maxi: float
    groupe: str
    pas: float = 0.1
    cle_calage: str | None = None   # nom de l'observation dans calib.evaluate_observations
    facteur_calage: float = 1.0     # valeur saisie × facteur = unité du modèle
    aide: str = ""


MESURES: tuple[Mesure, ...] = (
    Mesure("temp", "Température", "°C", 5.0, 45.0, "Eau", 0.1, "temp"),
    Mesure("o2", "Oxygène dissous", "mg/L", 0.0, 25.0, "Eau", 0.1, "o2",
           aide="Mesure du matin avant aération renforcée = la plus basse de la journée."),
    Mesure("ph", "pH", "", 3.0, 11.0, "Eau", 0.01, "ph"),
    Mesure("tan", "Azote ammoniacal total (TAN)", "mg N/L", 0.0, 100.0, "Azote", 0.01, "tan",
           aide="NH₄⁺ + NH₃ exprimé en azote. Un résultat en mg NH₄⁺/L se divise par 1,29."),
    Mesure("no2", "Nitrite", "mg N/L", 0.0, 100.0, "Azote", 0.01, "no2",
           aide="En azote. Un résultat en mg NO₂⁻/L se divise par 3,28."),
    Mesure("no3", "Nitrate", "mg N/L", 0.0, 2000.0, "Azote", 1.0, "no3",
           aide="En azote. Un résultat en mg NO₃⁻/L se divise par 4,43."),
    Mesure("alk", "Alcalinité titrée", "mg CaCO₃/L", 0.0, 1000.0, "Eau", 1.0, "alk",
           1.0 / MG_CACO3_PAR_EQ,
           aide="Titrage au point de virage (≈ pH 4,5). Comparée à l'alcalinité titrée du modèle."),
    Mesure("po4", "Phosphate", "mg P/L", 0.0, 500.0, "Eau", 0.01, "po4",
           aide="En phosphore. Un résultat en mg PO₄³⁻/L se divise par 3,07."),
    Mesure("salinite", "Salinité", "g/L", 0.0, 60.0, "Eau", 0.1, "sal", 1000.0,
           aide="Réfractomètre ou conductimètre réglé en salinité (g/L = ‰). Vérifie l'effet du "
                "sel ajouté."),
    Mesure("co2", "CO₂ dissous", "mg CO₂/L", 0.0, 200.0, "Eau", 0.1, "co2",
           aide="Kit de titrage ou calcul depuis pH et alcalinité. Au-delà de 20–25 mg/L, gêne "
                "respiratoire."),
    Mesure("tss", "Matières en suspension (MES)", "mg/L", 0.0, 5000.0, "Floc", 10.0, "tss",
           aide="Filtration et pesée (g MS/m³ = mg/L)."),
    Mesure("imhoff", "Cône Imhoff", "mL/L", 0.0, 1000.0, "Floc", 1.0,
           aide="Volume décanté en 15–30 min. Non utilisé pour le calage : la conversion en "
                "MES dépend du floc."),
    Mesure("poids_moyen", "Poids moyen (pesée)", "g", 0.1, 5000.0, "Poissons", 0.1, "w_mean_g",
           aide="Moyenne d'un échantillon pesé."),
    Mesure("n_peses", "Poissons pesés", "nombre", 1.0, 10000.0, "Poissons", 1.0,
           aide="Taille de l'échantillon : moins de 30 poissons donne une moyenne peu fiable."),
    Mesure("morts", "Morts du jour", "nombre", 0.0, 1e6, "Poissons", 1.0),
    Mesure("recolte_nombre", "Poissons comptés à la récolte", "nombre", 0.0, 1e7, "Poissons", 1.0,
           "n_fish", aide="Tous les poissons sortis du bassin, comptés (ou estimés par pesée "
                          "d'un lot compté). Donne la survie réelle."),
    Mesure("recolte_kg", "Biomasse récoltée", "kg", 0.0, 1e6, "Poissons", 0.1, "biomasse_kg",
           aide="Poids total des poissons sortis. Avec l'aliment total, donne le FCR réel."),
    Mesure("aliment", "Aliment distribué", "kg", 0.0, 1e5, "Conduite", 0.1),
    Mesure("carbone", "Carbone ajouté (mélasse…)", "kg", 0.0, 1e5, "Conduite", 0.1),
    Mesure("bicarbonate", "Bicarbonate ajouté", "kg", 0.0, 1e5, "Conduite", 0.1),
    Mesure("purge_m3", "Purge des boues (eau retirée)", "m³", 0.0, 1e4, "Conduite", 0.1,
           aide="Volume d'eau sorti avec les boues du décanteur ou du fond."),
    Mesure("echange_m3", "Renouvellement d'eau", "m³", 0.0, 1e4, "Conduite", 0.1,
           aide="Eau neuve ajoutée pour remplacer de l'eau du bassin (hors appoint "
                "d'évaporation)."),
    Mesure("sel_kg", "Sel ajouté (NaCl)", "kg", 0.0, 1e5, "Conduite", 0.1),
    Mesure("phosphore_g", "Phosphore ajouté", "g P", 0.0, 1e6, "Conduite", 1.0,
           aide="En phosphore (P), pas en produit."),
    Mesure("curage_m3", "Curage du fond (boue retirée)", "m³", 0.0, 1e4, "Conduite", 0.1,
           aide="Volume de boue pompée ou vidangée du fond du bassin."),
    Mesure("probiotique_g", "Probiotique ajouté (produit)", "g", 0.0, 1e5, "Conduite", 1.0,
           aide="Pour le cahier d'élevage : le modèle ne le rejoue pas (il suppose l'effet "
                "du probiotique entretenu tout le cycle)."),
)
# Apports, retraits et morts notés que le calage rejoue : clé de saisie → argument du moteur.
REJEU_ACTIONS = {
    "carbone": "carbone_impose_kg_j",
    "bicarbonate": "bicarbonate_impose_kg_j",
    "purge_m3": "purge_imposee_m3_j",
    "echange_m3": "echange_impose_m3_j",
    "sel_kg": "sel_impose_kg_j",
    "phosphore_g": "phosphore_impose_g_j",
    "curage_m3": "curage_impose_m3_j",
    "morts": "morts_imposees_j",
}
PAR_CLE = {m.cle: m for m in MESURES}
GROUPES = tuple(dict.fromkeys(m.groupe for m in MESURES))

# Repères d'alerte = seuils du pilote (advisor.PilotConfig) et de l'audit terrain.
REPERES = {
    "o2": ("<", 3.0, "hypoxie (seuil du pilote)"),
    "no2": (">", 2.0, "nitrite chronique (seuil du pilote)"),
    "tss": (">", 500.0, "branchies gênées et appétit en baisse : purger (haut de la plage conseillée)"),
    "imhoff": (">", 50.0, "floc trop chargé : purger (audit terrain)"),
    "alk": ("<", 1.6 * MG_CACO3_PAR_EQ, "alcalinité basse : tamponner (seuil du pilote)"),
    "po4": ("<", 0.05, "phosphore limitant (seuil du pilote)"),
    "co2": (">", 20.0, "CO₂ élevé : gêne respiratoire, renforcez l'aération ou le dégazage"),
    "nh3_libre": (">", 0.08, "NH₃ libre toxique (seuil du pilote)"),
    # Tilapia du Nil : pas plus de 500 mg N/L (Monsees et al. 2017) ; stress chronique au-delà de
    # 300 mg N/L. On prévient à 300, pour avoir le temps de renouveler l'eau.
    "no3": (">", 300.0, "nitrate accumulé : stress chronique, 500 au plus pour le tilapia"),
}
PH_PLAGE = (6.5, 8.5)                    # pH hors de cette plage : alerte (seuils du pilote)
TEMP_PLAGE = (23.0, 32.0)                # °C : plage de température des plans de ferme
# Repères de plage : hors de [bas ; haut], alerte.
PLAGES = {
    "ph": (*PH_PLAGE, "hors de 6,5–8,5 (seuils du pilote)"),
    "temp": (*TEMP_PLAGE, "hors de 23–32 °C (plage du plan pour le tilapia)"),
}
# D'où vient chaque seuil (montré à l'éleveur et au chercheur à côté de la valeur).
SOURCES_REPERES = {
    "o2": "Tran-Duy et al. 2012 : sous 3 mg/L les petits tilapias mangent moins ; les gros en "
          "demandent plus",
    "nh3_libre": "El-Shafai et al. 2004 : aucun effet à 0,068 mg N/L, croissance réduite à 0,144",
    "no2": "choix prudent du projet, pas une limite publiée ; dépend du chlorure",
    "alk": "choix prudent du projet, pas une limite publiée",
    "po4": "choix du projet, pas une limite publiée",
    "ph": "choix prudent du projet, pas une limite publiée",
    "no3": "Monsees et al. 2017 (tilapia du Nil)", "temp": "plage de température de la fiche",
    "tss": "Hargreaves 2013, SRAC 4503 : 200 à 500 mg/L conseillés en biofloc",
    "imhoff": "terrain (seuil prudent)", "co2": "terrain (seuil prudent)",
}


def reperes() -> dict[str, dict[str, Any]]:
    """Repères d'alerte pour l'app (bande des courbes, alerte avant envoi) : une seule source,
    ``REPERES`` et ``PLAGES``, celle de ``alertes``."""
    out: dict[str, dict[str, Any]] = {}
    for cle, (sens, seuil, texte) in REPERES.items():
        m = PAR_CLE.get(cle)
        out[cle] = {"libelle": m.libelle if m else "NH₃ libre", "unite": m.unite if m else "mg N/L",
                    "bas": seuil if sens == "<" else None, "haut": seuil if sens == ">" else None,
                    "texte": texte, "source": SOURCES_REPERES[cle]}
    for cle, (bas, haut, texte) in PLAGES.items():
        out[cle] = {"libelle": PAR_CLE[cle].libelle, "unite": PAR_CLE[cle].unite, "bas": bas,
                    "haut": haut, "texte": texte, "source": SOURCES_REPERES[cle]}
    return out

_SCHEMA = """
CREATE TABLE IF NOT EXISTS mesures (
    bassin    TEXT NOT NULL,
    jour      TEXT NOT NULL,
    cle       TEXT NOT NULL,
    valeur    REAL NOT NULL,
    saisi_par TEXT NOT NULL,
    saisi_le  TEXT NOT NULL,
    source    TEXT NOT NULL DEFAULT 'formulaire',
    PRIMARY KEY (bassin, jour, cle)
);
CREATE TABLE IF NOT EXISTS remarques (
    bassin TEXT NOT NULL, jour TEXT NOT NULL, texte TEXT NOT NULL,
    saisi_par TEXT NOT NULL, saisi_le TEXT NOT NULL,
    PRIMARY KEY (bassin, jour)
);
CREATE TABLE IF NOT EXISTS bassins (
    bassin       TEXT PRIMARY KEY,
    mise_en_eau  TEXT,           -- date d'empoissonnement = jour 0 du modèle
    volume_m3    REAL,
    n_poissons   REAL
);
"""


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


# --------------------------------------------------------------------------- contrôles
def nh3_libre(tan: float, ph: float, temp: float) -> float:
    """NH₃ libre (mg N/L) à partir du TAN, du pH et de la température (même pKa que le modèle)."""
    return tan / (1.0 + 10.0 ** (pka_nh4(temp) - ph))


def controler(valeurs: dict[str, float | None]) -> tuple[dict[str, float], list[str]]:
    """Garde les valeurs renseignées ; lève ValueError si une valeur est hors bornes physiques."""
    propres: dict[str, float] = {}
    erreurs: list[str] = []
    for cle, v in valeurs.items():
        if v is None or (isinstance(v, float) and math.isnan(v)):
            continue
        m = PAR_CLE.get(cle)
        if m is None:
            erreurs.append(f"grandeur inconnue : {cle}")
            continue
        v = float(v)
        if not (m.mini <= v <= m.maxi):
            erreurs.append(f"{m.libelle} = {v:g} {m.unite} : hors de la plage possible "
                           f"[{m.mini:g} ; {m.maxi:g}] (faute de frappe ou d'unité ?)")
            continue
        propres[cle] = v
    if erreurs:
        raise ValueError(" ; ".join(erreurs))
    return propres, alertes(propres)


# Saut étonnant entre deux mesures : (écart en jours au plus, règle, valeur sous laquelle on ignore).
# « x5 » : cinq fois plus ou moins ; « ±x » : écart ; « -10% » : baisse. Même règle dans l'app
# (``app-mobile/src/lib/seuils.ts``).
SAUTS: dict[str, tuple[int, str, float]] = {
    "tan": (7, "x5", 2.0), "no2": (7, "x5", 2.0), "no3": (14, "x5", 50.0), "tss": (7, "x5", 200.0),
    "alk": (7, "x5", 50.0), "imhoff": (7, "x5", 10.0), "ph": (3, "±1.5", 0.0),
    "temp": (3, "±6", 0.0), "poids_moyen": (60, "-10%", 0.0),
}


def sauts(valeurs: Mapping[str, float], avant: Mapping[int, Mapping[str, float]], j: int) -> list[str]:
    """Questions « êtes-vous sûr ? » : valeurs très loin de la mesure précédente (faute de frappe,
    d'unité, ou vrai changement). ``avant`` : mesures par jour du cycle."""
    out = []
    for cle, (recul, regle, mini) in SAUTS.items():
        v = valeurs.get(cle)
        jours = [k for k in avant if j - recul <= k < j and avant[k].get(cle) is not None]
        if v is None or not jours:
            continue
        p = float(avant[max(jours)][cle])
        if regle[0] == "x":
            f = float(regle[1:])
            etrange = max(v, p) >= mini and (v > f * p or p > f * v)
        elif regle[0] == "±":
            etrange = abs(v - p) > float(regle[1:])
        else:
            etrange = v < p * (1.0 + float(regle[:-1]) / 100.0)
        if etrange:
            m = PAR_CLE[cle]
            out.append(f"{m.libelle} : {v:g} contre {p:g} au jour {max(jours)}")
    return out


def alertes(v: dict[str, float],
            du_bassin: Mapping[str, Mapping[str, Any]] | None = None) -> list[str]:
    """Messages d'alerte d'une journée de mesures. ``du_bassin`` : repères propres au bassin
    (``ferme.reperes_bassin``), de même forme que ``reperes()``, qui remplacent les généraux."""
    du_bassin = du_bassin or {}
    out: list[str] = []
    vals = dict(v)
    if {"tan", "ph", "temp"} <= vals.keys():
        vals["nh3_libre"] = nh3_libre(vals["tan"], vals["ph"], vals["temp"])
    for cle, (sens, seuil, texte) in REPERES.items():
        if cle not in vals or cle in du_bassin:
            continue
        x = vals[cle]
        if (sens == "<" and x < seuil) or (sens == ">" and x > seuil):
            lib = PAR_CLE[cle].libelle if cle in PAR_CLE else "NH₃ libre"
            unite = PAR_CLE[cle].unite if cle in PAR_CLE else "mg N/L"
            out.append(f"{lib} {x:.3g} {unite} {sens} {seuil:.3g} : {texte}")
    for cle, r in du_bassin.items():
        if cle in vals and vals[cle] > r["haut"]:
            out.append(f"{r['libelle']} {vals[cle]:.3g} {r['unite']} > {r['haut']:.3g} : {r['texte']}")
    for cle, (bas, haut, texte) in PLAGES.items():
        if cle in vals and not (bas <= vals[cle] <= haut):
            m = PAR_CLE[cle]
            u = f" {m.unite}" if m.unite else ""
            out.append(f"{m.libelle} {vals[cle]:.2f}{u} {texte}")
    if "n_peses" in vals and "poids_moyen" in vals and vals["n_peses"] < 30:
        out.append(f"Seulement {vals['n_peses']:.0f} poissons pesés : moyenne peu fiable (≥ 30 conseillé)")
    return out


# --------------------------------------------------------------------------- stockage
def note_le(age_s: float | None) -> str:
    """Heure de la saisie, à l'horloge du serveur : maintenant moins ``age_s`` (secondes écoulées
    depuis la saisie, comptées par le téléphone). Une horloge de téléphone fausse ne gêne pas."""
    age = max(0.0, float(age_s)) if age_s is not None and math.isfinite(float(age_s)) else 0.0
    return (datetime.now(timezone.utc) - timedelta(seconds=min(age, 400 * 86400.0))
            ).isoformat(timespec="seconds")


def enregistrer(bassin: str, jour: date, valeurs: dict[str, float], *, par: str,
                source: str = "formulaire", remarque: str = "", note_le: str | None = None,
                path: Path | None = None) -> int:
    """Enregistre (ou remplace) les valeurs d'une journée ; renvoie le nombre de valeurs écrites.

    ``note_le`` : heure de la saisie (UTC). Une saisie notée avant celle déjà enregistrée (téléphone
    resté sans réseau) ne la remplace pas : la plus récemment notée gagne, pas la dernière arrivée."""
    b = bassin.strip()
    if not b:
        raise ValueError("nom de bassin vide")
    propres, _ = controler(valeurs)
    j, now = jour.isoformat(), note_le or _maintenant()
    with _Db(path) as con:
        con.execute("INSERT OR IGNORE INTO bassins (bassin) VALUES (?)", (b,))
        ecrites = con.executemany(
            "INSERT INTO mesures (bassin, jour, cle, valeur, saisi_par, saisi_le, source) "
            "VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT(bassin, jour, cle) DO UPDATE SET "
            "valeur = excluded.valeur, saisi_par = excluded.saisi_par, "
            "saisi_le = excluded.saisi_le, source = excluded.source "
            "WHERE excluded.saisi_le >= mesures.saisi_le",
            [(b, j, k, v, par, now, source) for k, v in propres.items()]).rowcount if propres else 0
        if remarque.strip():
            con.execute("INSERT INTO remarques VALUES (?, ?, ?, ?, ?) ON CONFLICT(bassin, jour) "
                        "DO UPDATE SET texte = excluded.texte, saisi_par = excluded.saisi_par, "
                        "saisi_le = excluded.saisi_le WHERE excluded.saisi_le >= remarques.saisi_le",
                        (b, j, remarque.strip(), par, now))
    return int(ecrites)


def supprimer_jour(bassin: str, jour: date, path: Path | None = None) -> int:
    with _Db(path) as con:
        n = con.execute("DELETE FROM mesures WHERE bassin = ? AND jour = ?",
                        (bassin, jour.isoformat())).rowcount
        con.execute("DELETE FROM remarques WHERE bassin = ? AND jour = ?",
                    (bassin, jour.isoformat()))
    return n


def bassins(path: Path | None = None) -> list[dict[str, object]]:
    with _Db(path) as con:
        return [dict(r) for r in con.execute("SELECT * FROM bassins ORDER BY bassin")]


def regler_bassin(bassin: str, *, mise_en_eau: date | None, volume_m3: float | None = None,
                  n_poissons: float | None = None, path: Path | None = None) -> None:
    with _Db(path) as con:
        con.execute(
            "INSERT INTO bassins VALUES (?, ?, ?, ?) ON CONFLICT(bassin) DO UPDATE SET "
            "mise_en_eau = excluded.mise_en_eau, volume_m3 = excluded.volume_m3, "
            "n_poissons = excluded.n_poissons",
            (bassin.strip(), mise_en_eau.isoformat() if mise_en_eau else None,
             volume_m3, n_poissons))


def tableau(bassin: str | None = None, path: Path | None = None) -> pd.DataFrame:
    """Mesures en tableau large : une ligne par bassin et par jour, une colonne par grandeur."""
    with _Db(path) as con:
        q = "SELECT bassin, jour, cle, valeur FROM mesures"
        args: tuple = ()
        if bassin:
            q += " WHERE bassin = ?"
            args = (bassin,)
        long = pd.read_sql_query(q, con, params=args)
        rem = pd.read_sql_query("SELECT bassin, jour, texte AS remarque FROM remarques", con)
    if long.empty:
        return pd.DataFrame(columns=["bassin", "jour"])
    large = long.pivot_table(index=["bassin", "jour"], columns="cle", values="valeur",
                             aggfunc="last").reset_index()
    large.columns.name = None
    ordre = [m.cle for m in MESURES if m.cle in large.columns]
    large = large[["bassin", "jour"] + ordre].merge(rem, on=["bassin", "jour"], how="left")
    if {"tan", "ph", "temp"} <= set(large.columns):
        large["nh3_libre"] = [nh3_libre(t, p, c) if pd.notna(t) and pd.notna(p) and pd.notna(c)
                              else float("nan")
                              for t, p, c in zip(large["tan"], large["ph"], large["temp"])]
    large["jour"] = pd.to_datetime(large["jour"]).dt.date
    return large.sort_values(["bassin", "jour"]).reset_index(drop=True)


# --------------------------------------------------------------------------- calage
def observations_calage(bassin: str, path: Path | None = None) -> list[dict[str, float]]:
    """Lignes d'observation pour ``calib.calibrate_v2`` : t_d depuis la mise en eau du bassin,
    valeurs converties dans les unités du modèle. Les grandeurs sans équivalent modèle
    (Imhoff, aliment, morts…) sont ignorées."""
    info = {b["bassin"]: b for b in bassins(path)}.get(bassin)
    if not info or not info.get("mise_en_eau"):
        raise ValueError(f"date de mise en eau inconnue pour « {bassin} » : la renseigner "
                         "dans la page des mesures")
    debut = date.fromisoformat(str(info["mise_en_eau"]))
    df = tableau(bassin, path)
    lignes: list[dict[str, float]] = []
    for _, r in df.iterrows():
        t_d = float((r["jour"] - debut).days)
        if t_d < 0:
            continue
        obs = {"t_d": t_d}
        for m in MESURES:
            if m.cle_calage and m.cle in df.columns and pd.notna(r[m.cle]):
                obs[m.cle_calage] = float(r[m.cle]) * m.facteur_calage
        if len(obs) > 1:
            lignes.append(obs)
    return lignes


# --------------------------------------------------------------------------- import
def _simplifier(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", s)


_ALIAS = {_simplifier(m.cle): m.cle for m in MESURES}
_ALIAS.update({_simplifier(m.libelle): m.cle for m in MESURES})
_ALIAS.update({_simplifier(k): v for k, v in {
    "date": "jour", "jour": "jour", "bassin": "bassin", "tank": "bassin", "pond": "bassin",
    "temperature": "temp", "t": "temp", "oxygene": "o2", "od": "o2", "do": "o2",
    "nh4": "tan", "ammoniac": "tan", "nitrite": "no2", "nitrate": "no3",
    "alcalinite": "alk", "alkalinity": "alk", "mes": "tss", "poids": "poids_moyen",
    "mortalite": "morts", "remarque": "remarque", "commentaire": "remarque",
}.items()})


def modele_import() -> bytes:
    """Fichier CSV vide avec les colonnes attendues (séparateur ;)."""
    cols = ["date", "bassin"] + [m.cle for m in MESURES] + ["remarque"]
    exemple = {"date": "2027-03-01", "bassin": "Bassin 1", "temp": 28.4, "o2": 5.6, "ph": 7.4,
               "tan": 0.35, "no2": 0.4, "alk": 140, "imhoff": 22, "aliment": 18.5}
    df = pd.DataFrame([exemple], columns=cols)
    return df.to_csv(index=False, sep=";").encode("utf-8-sig")


def lire_fichier(nom: str, contenu: bytes, bassin_defaut: str = "") -> tuple[pd.DataFrame, list[str]]:
    """Lit un CSV (; ou ,) ou un Excel ; renvoie le tableau normalisé et les colonnes ignorées."""
    if nom.lower().endswith((".xlsx", ".xls")):
        brut = pd.read_excel(io.BytesIO(contenu))
    else:
        texte = contenu.decode("utf-8-sig", errors="replace")
        sep = ";" if texte.splitlines()[0].count(";") >= texte.splitlines()[0].count(",") else ","
        brut = pd.read_csv(io.StringIO(texte), sep=sep, decimal="," if sep == ";" else ".")
    renom, ignorees = {}, []
    for c in brut.columns:
        cible = _ALIAS.get(_simplifier(c))
        if cible:
            renom[c] = cible
        else:
            ignorees.append(str(c))
    df = brut.rename(columns=renom)[list(renom.values())]
    if "jour" not in df.columns:
        raise ValueError("colonne « date » introuvable")
    if "bassin" not in df.columns:
        if not bassin_defaut.strip():
            raise ValueError("pas de colonne « bassin » : choisir le bassin avant l'import")
        df["bassin"] = bassin_defaut.strip()
    iso = df["jour"].astype(str).str.match(r"^\d{4}-\d{2}-\d{2}")
    df["jour"] = pd.to_datetime(df["jour"], dayfirst=not bool(iso.all()), errors="coerce").dt.date
    if df["jour"].isna().any():
        lignes = [i + 2 for i in df.index[df["jour"].isna()]]
        raise ValueError(f"date illisible aux lignes {lignes} (format attendu 2027-03-01 "
                         "ou 01/03/2027)")
    for m in MESURES:
        if m.cle in df.columns:
            df[m.cle] = pd.to_numeric(df[m.cle].astype(str).str.replace(",", ".")
                                      .replace({"nan": None, "": None}), errors="coerce")
    return df, ignorees


def importer(df: pd.DataFrame, *, par: str, path: Path | None = None) -> tuple[int, list[str]]:
    """Enregistre un tableau lu par :func:`lire_fichier`. Tout ou rien : si une ligne est
    invalide, rien n'est écrit. Renvoie (valeurs écrites, erreurs)."""
    erreurs: list[str] = []
    lots = []
    for i, r in df.iterrows():
        vals = {m.cle: r[m.cle] for m in MESURES if m.cle in df.columns and pd.notna(r[m.cle])}
        try:
            controler(vals)
        except ValueError as exc:
            erreurs.append(f"ligne {i + 2} : {exc}")
            continue
        rem = r.get("remarque")
        lots.append((str(r["bassin"]), r["jour"], vals, "" if pd.isna(rem) else str(rem)))
    if erreurs:
        return 0, erreurs
    n = sum(enregistrer(b, j, v, par=par, source="import", remarque=rem, path=path)
            for b, j, v, rem in lots)
    return n, []
