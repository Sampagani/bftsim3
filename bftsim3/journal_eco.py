"""Journal de calcul économique : pour chaque calcul, les prix utilisés et les résultats.

Une ligne par simulation lancée (page Simulation) et par plan de bassin calculé. Le journal ne
s'efface pas depuis l'écran ; il est dans la base, donc dans les sauvegardes de nuit.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

from bftsim3 import store

# Prix de la configuration résolue (section eco) et des options économiques, dans l'ordre de
# « Mes prix ».
PRIX_CONFIG: tuple[tuple[str, str], ...] = (
    ("fish_per_kg", "Poisson vendu"), ("feed_per_kg", "Aliment"),
    ("molasses_per_kg", "Mélasse"), ("wheat_flour_per_kg", "Farine de blé"),
    ("wheat_bran_per_kg", "Son de blé"), ("rice_bran_per_kg", "Son de riz"),
    ("alk_per_kg", "Bicarbonate"), ("salt_per_kg", "Sel"),
    ("phosphorus_per_kg", "Phosphore"), ("kwh", "Électricité"),
    ("water_per_m3", "Eau"))
PRIX_OPTIONS: tuple[tuple[str, str], ...] = (
    ("fingerling_price", "Alevin"), ("fixed_cost_per_d", "Charges fixes et main-d'œuvre"))
POSTES = {"feed": "Aliment", "carbon": "Carbone", "alk": "Bicarbonate", "salt": "Sel", "phosphorus": "Phosphore",
          "probiotic": "Probiotique",
          "electricity": "Électricité", "water": "Eau", "water_fill": "Eau du premier remplissage",
          "fingerlings": "Alevins",
          "fixed_labor": "Charges fixes"}


def _nombre(x: Any) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def ligne(data: Mapping[str, Any], cfgp: Mapping[str, Any],
          params: Mapping[str, Any]) -> dict[str, Any]:
    """Prix, programme d'aliments et résultats économiques d'un calcul."""
    eco_cfg = cfgp.get("eco") or {}
    opts = params.get("eco_opts") or {}
    prix = {lib: _nombre(eco_cfg.get(k)) for k, lib in PRIX_CONFIG}
    prix.update({lib: _nombre(opts.get(k, 0.0)) for k, lib in PRIX_OPTIONS})
    programme = [{"aliment": f.get("name") or "", "jusqu_a_g": _nombre(f.get("w_max_g")),
                  "prix": _nombre(f.get("price_per_kg"))}
                 for f in (cfgp.get("fish") or {}).get("feeds") or ()]
    eco = data.get("eco") or {}
    couts = {}
    for k, v in (eco.get("costs") or {}).items():
        if k.startswith("feed:"):
            couts[f"Aliment : {k[5:]}"] = _nombre(v)
        elif not (k == "feed" and any(c.startswith("feed:") for c in eco["costs"])):
            couts[POSTES.get(k, k)] = _nombre(v)
    return {"duree_d": _nombre((data.get("meta") or {}).get("duration_d")),
            "monnaie": str(params.get("monnaie") or ""), "prix": prix, "programme": programme,
            "couts": couts, "cout_total": _nombre(eco.get("total_cost")),
            "chiffre_affaires": _nombre(eco.get("revenue")),
            "marge": _nombre(eco.get("net_margin")),
            "cout_kg": _nombre(eco.get("cost_per_kg_fish")),
            "biomasse_kg": _nombre((data.get("stats") or {}).get("biomass_kg"))}


def ajouter(email: str, origine: str, nom: str, data: Mapping[str, Any],
            cfgp: Mapping[str, Any], params: Mapping[str, Any], path=None) -> int:
    """Ajoute la ligne d'un calcul ; renvoie son numéro."""
    x = ligne(data, cfgp, params)
    with store.connexion(path) as con:
        return int(con.execute(
            "INSERT INTO journal_economique (horodatage, email, origine, nom, duree_d, monnaie, "
            "prix, programme, couts, cout_total, chiffre_affaires, marge, cout_kg, biomasse_kg) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (datetime.now(timezone.utc).isoformat(timespec="seconds"), store._norm(email),
             origine, nom, x["duree_d"], x["monnaie"], json.dumps(x["prix"]),
             json.dumps(x["programme"]), json.dumps(x["couts"]), x["cout_total"],
             x["chiffre_affaires"], x["marge"], x["cout_kg"], x["biomasse_kg"])).lastrowid)


def lire(email: str | None = None, path=None) -> list[dict[str, Any]]:
    """Lignes du journal, la plus récente d'abord (``email=None`` : tous les comptes)."""
    sql, args = "SELECT * FROM journal_economique", ()
    if email is not None:
        sql, args = sql + " WHERE email = ?", (store._norm(email),)
    with store.connexion(path) as con:
        rows = con.execute(sql + " ORDER BY id DESC", args).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        for k, vide in (("prix", "{}"), ("programme", "[]"), ("couts", "{}")):
            d[k] = json.loads(d[k] or vide)
        out.append(d)
    return out


def _tranche(t: Mapping[str, Any]) -> str:
    quand = "fin" if t.get("jusqu_a_g") is None else f"jusqu'à {t['jusqu_a_g']:g} g"
    prix = "" if t.get("prix") is None else f" ({t['prix']:g})"
    return f"{quand} : {t.get('aliment') or 'défaut'}{prix}"


def tableau(lignes: list[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Une ligne plate par calcul (export CSV et affichage) : prix et postes en colonnes."""
    out = []
    for r in lignes:
        d: dict[str, Any] = {
            "n°": r["id"], "Date (UTC)": str(r["horodatage"])[:16].replace("T", " "),
            "Compte": r["email"], "Origine": r["origine"], "Nom": r["nom"],
            "Durée (j)": r["duree_d"], "Monnaie": r["monnaie"] or "non précisée",
            "Chiffre d'affaires": r["chiffre_affaires"], "Coût total": r["cout_total"],
            "Marge": r["marge"], "Coût par kg": r["cout_kg"], "Biomasse (kg)": r["biomasse_kg"],
            "Aliments": " · ".join(_tranche(t) for t in r["programme"])}
        d.update({f"Prix {k}": v for k, v in r["prix"].items()})
        d.update({f"Coût {k}": v for k, v in r["couts"].items()})
        out.append(d)
    return out
