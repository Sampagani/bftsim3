"""Fichiers de sonde : relevés horodatés (O₂, température, pH, salinité) toutes les quelques
minutes, exportés par l'enregistreur de la sonde.

- :func:`lire` lit le fichier (CSV ou Excel), trouve la ligne d'en-tête, la date et l'heure,
  et convertit les unités (°F → °C, O₂ en % de saturation → mg/L).
- :func:`resumer` résume chaque jour : minimum, moyenne et maximum, heure du minimum d'O₂,
  nombre de relevés et part de la journée couverte.
- :func:`importer` garde tous les relevés et écrit une valeur par jour dans les mesures :
  **O₂ = minimum du jour**, température et pH = moyenne du jour. Une valeur saisie à la main le
  même jour est gardée. Un jour couvert à moins de 50 % n'écrit pas de valeur du jour (le
  minimum d'O₂ de l'aube peut manquer), mais ses relevés sont gardés.
"""

from __future__ import annotations

import io
import math
import re
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from bftsim3 import terrain
from bftsim3.chemistry import o2_sat_bk

GRANDEURS = ("o2", "temp", "ph", "salinite")
COUVERTURE_MIN = 0.5            # part de la journée en dessous de laquelle le jour est incomplet
P_ATM_KPA = 93.76               # pression du modèle (même saturation que la simulation)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS releves_sonde (
    bassin      TEXT NOT NULL,
    horodatage  TEXT NOT NULL,
    cle         TEXT NOT NULL,
    valeur      REAL NOT NULL,
    importe_par TEXT NOT NULL,
    importe_le  TEXT NOT NULL,
    fichier     TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (bassin, horodatage, cle)
);
"""


def _simple(s: Any) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9%]+", " ", s).strip()


# Mots d'en-tête des logiciels de sonde courants (YSI, Hanna, HOBO, Atlas, PASCO…), simplifiés.
_TEMPS = ("horodatage", "timestamp", "date heure", "date time", "datetime", "date et heure",
          "date/heure")
_DATE = ("date", "jour", "day")
_HEURE = ("heure", "time", "hour", "temps")
_BASSIN = ("bassin", "tank", "pond", "site", "location")
_MOTS = {
    "o2": ("o2", "od", "do", "oxygene", "oxygen", "dissolved oxygen", "oxygene dissous", "odo",
           "ldo"),
    "temp": ("temp", "temperature", "t", "water temp", "temp eau"),
    "ph": ("ph",),
    "salinite": ("sal", "salinite", "salinity", "psu", "ppt"),
}


def _grandeur(col: str) -> str | None:
    """Grandeur d'une colonne d'après son nom (« ODO mg/L », « Temp (°F) », « DO % sat »…)."""
    s = _simple(col)
    mots = s.split()
    if not mots:
        return None
    if "ph" in mots and "mv" not in mots:
        return "ph"
    for cle in ("o2", "temp", "salinite"):
        for m in _MOTS[cle]:
            if (" " in m and m in s) or m in mots:
                return cle
    return None


def _unite_o2(col: str) -> str:
    s = _simple(col)
    return "pct" if ("%" in s or "sat" in s.split() or "saturation" in s) else "mg_l"


def _unite_temp(col: str) -> str:
    brut = str(col)
    s = _simple(col)
    return "F" if ("°f" in brut.lower() or "degf" in s.replace(" ", "")
                   or re.search(r"\(\s*f\s*\)|\bf\b", s)) else "C"


def _ligne_entete(lignes: list[str]) -> int:
    """Indice de la ligne d'en-tête : la première qui nomme une date ou une heure et au moins
    une grandeur (les exports de sonde commencent souvent par des lignes d'informations)."""
    for i, l in enumerate(lignes[:40]):
        cellules = re.split(r"[;,\t]", l)
        noms = [_simple(c) for c in cellules]
        a_temps = any(n in _TEMPS + _DATE + _HEURE or any(t in n for t in _TEMPS) for n in noms)
        if a_temps and any(_grandeur(c) for c in cellules):
            return i
    raise ValueError("en-tête introuvable : il faut une colonne de date (ou date et heure) et au "
                     "moins une colonne O₂, température, pH ou salinité")


def _nombre(serie: pd.Series) -> pd.Series:
    return pd.to_numeric(serie.astype(str).str.strip().str.replace(",", ".", regex=False)
                         .replace({"nan": None, "": None, "None": None}), errors="coerce")


def lire(nom: str, contenu: bytes, bassin_defaut: str = "") -> dict[str, Any]:
    """Lit un fichier de sonde. Renvoie ``{"releves": DataFrame(bassin, horodatage, o2, temp,
    ph, salinite), "ignorees": [...], "conversions": [...]}``."""
    if nom.lower().endswith((".xlsx", ".xls")):
        brut0 = pd.read_excel(io.BytesIO(contenu), header=None, dtype=str)
        lignes = [";".join("" if pd.isna(x) else str(x) for x in r) for r in brut0.values]
        i = _ligne_entete(lignes)
        brut = brut0.iloc[i + 1:].copy()
        brut.columns = [str(c) for c in brut0.iloc[i]]
    else:
        texte = contenu.decode("utf-8-sig", errors="replace")
        lignes = texte.splitlines()
        i = _ligne_entete(lignes)
        tete = lignes[i]
        sep = max((";", "\t", ","), key=tete.count)
        brut = pd.read_csv(io.StringIO("\n".join(lignes[i:])), sep=sep, dtype=str,
                           skip_blank_lines=True)
    brut = brut.dropna(how="all")
    brut.columns = [str(c).strip() for c in brut.columns]

    col_temps = next((c for c in brut.columns if _simple(c) in _TEMPS
                      or any(t in _simple(c) for t in _TEMPS)), None)
    col_date = next((c for c in brut.columns if _simple(c) in _DATE), None)
    col_heure = next((c for c in brut.columns if _simple(c) in _HEURE), None)
    col_bassin = next((c for c in brut.columns if _simple(c) in _BASSIN), None)
    if col_temps is not None:
        brut_temps = brut[col_temps].astype(str)
    elif col_date is not None and col_heure is not None:
        brut_temps = brut[col_date].astype(str).str.strip() + " " + brut[col_heure].astype(str)
    else:
        raise ValueError("il faut une colonne date et heure, ou une colonne date et une colonne "
                         "heure : une sonde donne plusieurs relevés par jour")
    iso = brut_temps.str.strip().str.match(r"^\d{4}-\d{2}-\d{2}")
    horo = pd.to_datetime(brut_temps.str.strip(), dayfirst=not bool(iso.all()), errors="coerce",
                          format="mixed")
    if horo.isna().any():
        mauvaises = [int(k) + i + 2 for k in np.flatnonzero(horo.isna().to_numpy())[:5]]
        raise ValueError(f"date ou heure illisible (lignes {mauvaises} du fichier) ; format "
                         "attendu 2027-03-01 06:10 ou 01/03/2027 06:10")
    if getattr(horo.dt, "tz", None) is not None:
        horo = horo.dt.tz_localize(None)

    out = pd.DataFrame({"horodatage": horo.to_numpy()})
    if col_bassin is not None:
        out["bassin"] = brut[col_bassin].astype(str).str.strip().to_numpy()
    elif bassin_defaut.strip():
        out["bassin"] = bassin_defaut.strip()
    else:
        raise ValueError("pas de colonne « bassin » : choisir le bassin avant l'import")

    conversions, ignorees, vues = [], [], set()
    for c in brut.columns:
        if c in (col_temps, col_date, col_heure, col_bassin):
            continue
        g = _grandeur(c)
        if g is None or g in vues:
            ignorees.append(c)
            continue
        vues.add(g)
        v = _nombre(brut[c]).to_numpy(dtype=float)
        if g == "temp" and _unite_temp(c) == "F":
            v = (v - 32.0) * 5.0 / 9.0
            conversions.append(f"« {c} » : °F convertis en °C")
        out[g] = v
        if g == "o2":
            out.attrs["o2_unite"] = (_unite_o2(c), c)
    if not vues & {"o2", "temp", "ph"}:
        raise ValueError("aucune colonne O₂, température ou pH reconnue")
    unite, col_o2 = out.attrs.pop("o2_unite", ("mg_l", ""))
    if unite == "pct":
        if "temp" not in out.columns:
            raise ValueError(f"« {col_o2} » est en % de saturation : il faut aussi la "
                             "température dans le fichier pour la convertir en mg/L")
        sal = out["salinite"] if "salinite" in out.columns else pd.Series(0.0, index=out.index)
        out["o2"] = [p / 100.0 * o2_sat_bk(round(float(t), 1),
                                           0.0 if pd.isna(s) else float(s), P_ATM_KPA)
                     if pd.notna(p) and pd.notna(t) else np.nan
                     for p, t, s in zip(out["o2"], out["temp"], sal)]
        conversions.append(f"« {col_o2} » : % de saturation converti en mg/L (température du "
                           "relevé, salinité si donnée, pression du modèle)")
    for g in GRANDEURS:
        if g not in out.columns:
            out[g] = np.nan
    out = out[["bassin", "horodatage", *GRANDEURS]]
    out = out.dropna(subset=list(GRANDEURS), how="all")
    out = out.sort_values(["bassin", "horodatage"]).drop_duplicates(
        ["bassin", "horodatage"], keep="last").reset_index(drop=True)
    return {"releves": out, "ignorees": ignorees, "conversions": conversions}


def controler(releves: pd.DataFrame) -> list[str]:
    """Valeurs hors des bornes physiques des mesures (faute d'unité ou sonde en panne)."""
    erreurs = []
    for g in GRANDEURS:
        m = terrain.PAR_CLE[g]
        v = releves[g]
        hors = releves[(v.notna()) & ((v < m.mini) | (v > m.maxi))]
        if len(hors):
            ex = hors.iloc[0]
            erreurs.append(f"{m.libelle} : {len(hors)} relevé(s) hors de [{m.mini:g} ; "
                           f"{m.maxi:g}] {m.unite} (ex. {ex[g]:g} le "
                           f"{ex['horodatage']:%d/%m/%Y %H:%M})")
    return erreurs


def resumer(releves: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par bassin et par jour : relevés, couverture, min/moyenne/max, heure du
    minimum d'O₂, et la valeur du jour proposée pour chaque grandeur."""
    lignes = []
    if releves.empty:
        return pd.DataFrame()
    df = releves.copy()
    df["jour"] = df["horodatage"].dt.date
    pas_med = {}
    for b, g in df.groupby("bassin"):
        ecarts = g["horodatage"].diff().dt.total_seconds().dropna()
        ecarts = ecarts[ecarts > 0]
        pas_med[b] = float(ecarts.median()) if len(ecarts) else 3600.0
    for (b, j), g in df.groupby(["bassin", "jour"]):
        pas = min(pas_med[b], 3600.0)
        couverture = min(1.0, len(g) * pas / 86400.0)
        r: dict[str, Any] = {"bassin": b, "jour": j, "releves": len(g),
                             "pas_min": round(pas_med[b] / 60.0, 1),
                             "couverture": round(couverture, 3)}
        for c in ("o2", "temp", "ph", "salinite"):
            v = g[c].dropna()
            r[f"{c}_min"] = float(v.min()) if len(v) else math.nan
            r[f"{c}_moy"] = float(v.mean()) if len(v) else math.nan
            r[f"{c}_max"] = float(v.max()) if len(v) else math.nan
        o2 = g.dropna(subset=["o2"])
        r["o2_heure_min"] = (o2.loc[o2["o2"].idxmin(), "horodatage"].strftime("%H:%M")
                             if len(o2) else "")
        r["complet"] = couverture >= COUVERTURE_MIN
        r["valeurs"] = ({k: round(v, 2) for k, v in (("o2", r["o2_min"]), ("temp", r["temp_moy"]),
                                           ("ph", r["ph_moy"]), ("salinite", r["salinite_moy"]))
                         if not math.isnan(v)} if r["complet"] else {})
        lignes.append(r)
    return pd.DataFrame(lignes)


class _Db(terrain._Db):
    def __enter__(self):
        con = super().__enter__()
        con.executescript(_SCHEMA)
        return con


def _manuelles(bassin: str, jour: date, path: Path | None) -> set[str]:
    """Grandeurs déjà saisies ce jour-là par un autre moyen que la sonde."""
    with _Db(path) as con:
        return {r["cle"] for r in con.execute(
            "SELECT cle FROM mesures WHERE bassin = ? AND jour = ? AND source != 'sonde'",
            (bassin, jour.isoformat()))}


def importer(releves: pd.DataFrame, *, par: str, fichier: str = "",
             path: Path | None = None) -> dict[str, Any]:
    """Tout ou rien : si une valeur est hors bornes, rien n'est écrit. Garde tous les relevés
    (un réimport remplace, sans doublon) et écrit la valeur du jour des jours complets, sans
    remplacer une valeur saisie à la main."""
    erreurs = controler(releves)
    if erreurs:
        return {"erreurs": erreurs, "releves": 0, "jours": [], "gardees": [], "incomplets": []}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    lignes = [(str(r.bassin), r.horodatage.isoformat(timespec="minutes"), g, float(getattr(r, g)),
               par, now, fichier)
              for r in releves.itertuples(index=False) for g in GRANDEURS
              if pd.notna(getattr(r, g))]
    with _Db(path) as con:
        con.executemany(
            "INSERT INTO releves_sonde VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT(bassin, "
            "horodatage, cle) DO UPDATE SET valeur = excluded.valeur, importe_par = "
            "excluded.importe_par, importe_le = excluded.importe_le, fichier = excluded.fichier",
            lignes)
    jours, gardees, incomplets = [], [], []
    for r in resumer(releves).itertuples(index=False):
        if not r.complet:
            incomplets.append((r.bassin, r.jour))
            continue
        deja = _manuelles(r.bassin, r.jour, path)
        valeurs = {k: v for k, v in r.valeurs.items() if k not in deja}
        gardees += [(r.bassin, r.jour, k) for k in r.valeurs if k in deja]
        if valeurs:
            terrain.enregistrer(r.bassin, r.jour, valeurs, par=par, source="sonde", path=path)
            jours.append((r.bassin, r.jour))
    return {"erreurs": [], "releves": len(lignes), "jours": jours, "gardees": gardees,
            "incomplets": incomplets}


def releves(bassin: str, debut: datetime | None = None, fin: datetime | None = None,
            path: Path | None = None) -> pd.DataFrame:
    """Relevés gardés d'un bassin, une colonne par grandeur."""
    q, args = "SELECT horodatage, cle, valeur FROM releves_sonde WHERE bassin = ?", [bassin]
    if debut is not None:
        q, args = q + " AND horodatage >= ?", [*args, debut.isoformat(timespec="minutes")]
    if fin is not None:
        q, args = q + " AND horodatage < ?", [*args, fin.isoformat(timespec="minutes")]
    with _Db(path) as con:
        long = pd.read_sql_query(q, con, params=args)
    if long.empty:
        return pd.DataFrame(columns=["horodatage", *GRANDEURS])
    large = long.pivot_table(index="horodatage", columns="cle", values="valeur",
                             aggfunc="last").reset_index()
    large.columns.name = None
    large["horodatage"] = pd.to_datetime(large["horodatage"])
    for g in GRANDEURS:
        if g not in large.columns:
            large[g] = np.nan
    return large[["horodatage", *GRANDEURS]].sort_values("horodatage").reset_index(drop=True)


def jours_avec_releves(bassin: str, path: Path | None = None) -> list[date]:
    with _Db(path) as con:
        return [date.fromisoformat(r[0]) for r in con.execute(
            "SELECT DISTINCT substr(horodatage, 1, 10) FROM releves_sonde WHERE bassin = ? "
            "ORDER BY 1", (bassin,))]
