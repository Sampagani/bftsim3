"""Cas d'alerte exportés du serveur pour l'app (K01, K03, K10).

Écrit :
- ``tests/cas_alertes.json`` : journées de mesures → repères dépassés selon ``terrain.alertes``,
  NH₃ libre, et cas de ``ferme.chute_du_floc`` ; le test jest ``alertes.test.ts`` les rejoue en TS ;
- ``app-mobile/src/lib/reperesSecours.json`` : copie datée de ``terrain.reperes()``, utilisée par l'app
  tant que le serveur n'a pas répondu (K03).

Usage (racine du dépôt) : ``python app-mobile/outils/cas_alertes.py``.
``tests/test_cas_alertes.py`` vérifie que les deux fichiers sont à jour.
"""
from __future__ import annotations

import json
import random
import sys
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from bftsim3 import ferme, limites, terrain  # noqa: E402

CAS = RACINE / "tests" / "cas_alertes.json"
SECOURS = RACINE / "app-mobile" / "src" / "lib" / "reperesSecours.json"
LIMITES = RACINE / "app-mobile" / "src" / "lib" / "limites.json"


def textes_limites() -> list[dict[str, str]]:
    return [{"titre": t, "texte": x} for t, x in limites.LIMITES]


def _sauts() -> list[dict]:
    avant = {5: {"tan": 0.5, "ph": 7.4, "poids_moyen": 60.0, "tss": 400.0, "alk": 100.0},
             8: {"tan": 1.0, "temp": 28.0, "no2": 0.1}}
    return [{"valeurs": v, "avant": {str(k): x for k, x in avant.items()}, "j": j,
             "textes": terrain.sauts(v, avant, j)}
            for v, j in (({"tan": 10.0}, 10), ({"tan": 4.9}, 10), ({"tan": 10.0}, 20), ({"no2": 1.0}, 10),
                         ({"no2": 2.5}, 9), ({"poids_moyen": 50.0}, 19), ({"poids_moyen": 55.0}, 19),
                         ({"temp": 21.0}, 9), ({"temp": 34.0}, 9), ({"ph": 5.5}, 7), ({"ph": 6.0}, 7),
                         ({"tss": 60.0, "alk": 600.0, "tan": 0.15}, 10), ({}, 10))]


def _cle_du_message(msg: str) -> str:
    for cle in terrain.PLAGES:
        if msg.startswith(terrain.PAR_CLE[cle].libelle + " "):
            return cle
    for cle in terrain.REPERES:
        lib = terrain.PAR_CLE[cle].libelle if cle in terrain.PAR_CLE else "NH₃ libre"
        if msg.startswith(lib + " "):
            return cle
    raise ValueError(f"message sans grandeur connue : {msg}")


def _journees() -> list[dict[str, float]]:
    """Cas choisis (juste au seuil, de part et d'autre) puis tirages au hasard (graine fixe)."""
    cas: list[dict[str, float]] = [
        {}, {"o2": 3.0}, {"o2": 2.99}, {"o2": 5.5}, {"no2": 2.0}, {"no2": 2.01},
        {"tss": 550}, {"tss": 551}, {"imhoff": 50}, {"imhoff": 60}, {"alk": 79}, {"alk": 81},
        {"po4": 0.05}, {"po4": 0.04}, {"co2": 25}, {"co2": 20},
        {"no3": 300}, {"no3": 301}, {"temp": 23}, {"temp": 22.9}, {"temp": 32}, {"temp": 32.1},
        {"ph": 6.5}, {"ph": 6.49}, {"ph": 8.5}, {"ph": 8.51},
        {"tan": 2.5, "ph": 8.2, "temp": 30}, {"tan": 0.5, "ph": 7.0, "temp": 25},
        {"tan": 1.0, "ph": 8.0, "temp": 28}, {"tan": 3.0, "ph": 7.5}, {"tan": 4.0, "ph": 7.8, "temp": 31},
        {"o2": 2.5, "no2": 3, "tss": 700, "imhoff": 80, "ph": 9, "tan": 5, "temp": 32, "co2": 30},
    ]
    rnd = random.Random(2026)
    bornes = {"o2": (0.5, 9), "no2": (0, 5), "tss": (50, 900), "imhoff": (0, 120), "alk": (20, 250),
              "po4": (0, 2), "co2": (0, 40), "ph": (6.0, 9.0), "tan": (0, 6), "temp": (18, 34)}
    for _ in range(30):
        cles = rnd.sample(sorted(bornes), rnd.randint(1, len(bornes)))
        cas.append({k: round(rnd.uniform(*bornes[k]), 3) for k in cles})
    return cas


def _chutes() -> list[dict]:
    def serie(cle: str, valeurs: list[float | None], j0: int = 10) -> dict[int, dict[str, float]]:
        return {j0 + i: ({cle: v} if v is not None else {}) for i, v in enumerate(valeurs)}
    cas = [
        (serie("imhoff", [40, 42, 38, 41, 39, 40, 43, 20]), 17),
        (serie("imhoff", [40, 42, 38, 41, 39, 40, 43, 22]), 17),
        (serie("imhoff", [40, 42, 38, 41, 39, 40, 43, 21.4]), 17),
        (serie("tss", [500, 520, None, 510, None, 530, 540, 250]), 17),
        (serie("tss", [500, 520, None, 510, None, 530, 540, 300]), 17),
        (serie("tss", [None, None, None, None, None, None, None, 100]), 17),
        ({**serie("imhoff", [30] * 7 + [25]), 17: {"imhoff": 25, "tss": 200}, 12: {"imhoff": 30, "tss": 600}}, 17),
        (serie("imhoff", [0, 0, 0, 0, 0, 0, 0, 0]), 17),
        (serie("imhoff", [40, 10]), 11),
        (serie("imhoff", [40] + [None] * 7 + [10]), 18),
    ]
    out = []
    for par_jour, j in cas:
        texte = ferme.chute_du_floc(par_jour, j)
        out.append({"par_jour": {str(k): v for k, v in par_jour.items()}, "j": j, "texte": texte})
    return out


def construire() -> tuple[dict, dict]:
    journees = []
    for v in _journees():
        msgs = terrain.alertes(v)
        nh3 = terrain.nh3_libre(v["tan"], v["ph"], v["temp"]) if {"tan", "ph", "temp"} <= v.keys() else None
        journees.append({"valeurs": v, "alertes": sorted(_cle_du_message(m) for m in msgs), "nh3_libre": nh3})
    cas = {"source": "bftsim3.terrain.alertes, bftsim3.ferme.chute_du_floc", "journees": journees,
           "sauts": _sauts(), "chute_floc": _chutes(), "chute_floc_ratio": ferme.CHUTE_FLOC}
    secours = {"date": date.today().isoformat(), "source": "bftsim3.terrain.reperes()", "reperes": terrain.reperes()}
    return cas, secours


def ecrire(cas: dict, secours: dict) -> None:
    CAS.write_text(json.dumps(cas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    LIMITES.write_text(json.dumps(textes_limites(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    SECOURS.write_text(json.dumps(secours, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    c, s = construire()
    ecrire(c, s)
    print(f"{len(c['journees'])} journées, {len(c['chute_floc'])} cas de chute du floc → {CAS.relative_to(RACINE)}")
