"""Calculatrices de terrain (app mobile, onglet Outils), tirées des formules du moteur.

Chaque fonction est pure et reprend la constante du module qui la porte dans le simulateur,
pour que l'app (portage TypeScript, ``app-mobile/src/lib/calculatrices.ts``) rende les mêmes
chiffres que le serveur. ``python -m bftsim3.calculatrices`` écrit les cas de référence que les
tests de l'app comparent (``app-mobile/src/lib/calculatricesCas.json``).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from bftsim3.advisor import PilotConfig
from bftsim3.biology import BioParams, carbon_source
from bftsim3.fish import _MEAL_SCHEDULES, _RATE_TABLE, _log_interp

# Rapport des masses molaires Na/Cl : 1 g de chlorure vient avec 0,648 g de sodium (NaCl).
NA_SUR_CL = 22.98977 / 35.453
# Part du chlorure dans la salinité de l'eau douce salée (engine : 0,55 × SAL).
CL_PAR_SAL = 0.55
# Avnimelech (1999) : la moitié de l'azote de l'aliment est rejetée en ammonium dans l'eau.
PART_N_REJETEE = 0.5
# Protéine → azote (facteur de Jones, 6,25).
PROTEINE_PAR_N = 6.25
# Purge : le floc décanté sort concentré (engine.purge_c_conc par défaut).
CONCENTRATION_PURGE = 4.5
# Cible de purge du modèle (scenario.purge_tss_cible) ; 200 à 500 : Hargreaves 2013, SRAC 4503.
MES_CIBLE = 400.0
IMHOFF_HAUT = 50.0


def sel_salinite(volume_m3: float, actuelle_g_l: float, visee_g_l: float) -> float:
    """Sel (kg) pour passer d'une salinité à une autre : 1 g/L = 1 kg/m³."""
    return round(max(0.0, visee_g_l - actuelle_g_l) * max(0.0, volume_m3), 3)


def sel_nitrite(volume_m3: float, no2_mg_n_l: float, salinite_g_l: float = 0.0,
                ratio: float | None = None) -> dict[str, float]:
    """Sel (kg) pour tenir Cl⁻/NO₂ ≥ ratio, comme le salage du moteur (``engine.simulate``)."""
    r = PilotConfig().cl_no2_min_ratio if ratio is None else ratio
    cl_vise = r * max(0.0, no2_mg_n_l)
    cl = CL_PAR_SAL * max(0.0, salinite_g_l) * 1000.0
    d_cl = max(0.0, cl_vise - cl)
    kg = d_cl * (1.0 + NA_SUR_CL) * max(0.0, volume_m3) / 1000.0
    return {"ratio": r, "cl_vise_mg_l": round(cl_vise, 3), "cl_mg_l": round(cl, 3), "sel_kg": round(kg, 3)}


def ration(nombre: float, poids_g: float, repas: int = 3, part_table: float = 1.0) -> dict[str, Any]:
    """Ration du jour selon la table du modèle (``fish._RATE_TABLE``), répartie en repas."""
    repas = int(min(5, max(2, repas)))
    taux = _log_interp(_RATE_TABLE, poids_g)
    biomasse = max(0.0, nombre) * max(0.0, poids_g) / 1000.0
    kg = taux * biomasse * max(0.0, part_table)
    return {"taux_pct": round(taux * 100.0, 4), "biomasse_kg": round(biomasse, 3),
            "ration_kg": round(kg, 3), "par_repas_kg": round(kg / repas, 3),
            "heures": list(_MEAL_SCHEDULES[repas])}


def carbone(aliment_kg: float, proteine_pct: float, source: str = "molasses",
            o2_mg_l: float | None = None) -> dict[str, float]:
    """Produit carboné (kg) du mode « une fois par jour » : ratio DCO/N du moteur × ammonium rejeté.

    Le moteur réduit l'apport quand l'O₂ baisse (``BioSystem.carbon_pulse``) : même plafond ici.
    """
    p = BioParams()
    src = carbon_source(source)
    n_rejete = max(0.0, aliment_kg) * max(0.0, proteine_pct) / 100.0 / PROTEINE_PAR_N * PART_N_REJETEE
    f_o2 = 1.0
    if o2_mg_l is not None and p.DO_min_carbone > 0.0:
        f_o2 = min(1.0, max(0.0, (o2_mg_l - p.DO_min_carbone) / p.ramp_o2_carbone))
    kg = p.carbon_ratio * n_rejete / src.g_cod_per_g * f_o2
    return {"n_rejete_kg": round(n_rejete, 4), "ratio_dco_n": p.carbon_ratio, "dco_par_g": src.g_cod_per_g,
            "part_o2": round(f_o2, 4), "produit_kg": round(kg, 3)}


def purge(volume_m3: float, mes_mg_l: float | None = None, imhoff_ml_l: float | None = None,
          mes_cible: float = MES_CIBLE) -> dict[str, Any]:
    """Décision de purge : volume d'eau boueuse à retirer pour revenir à la cible de MES.

    Même bilan que ``engine._apply_purge`` (floc décanté concentré ×4,5), sans la part des algues :
    le volume est donc un peu fort, du côté prudent pour l'eau.
    """
    trop_mes = mes_mg_l is not None and mes_mg_l > mes_cible
    trop_imhoff = imhoff_ml_l is not None and imhoff_ml_l > IMHOFF_HAUT
    v = 0.0
    if trop_mes and mes_mg_l:
        v = max(0.0, volume_m3) * (mes_mg_l - mes_cible) / (CONCENTRATION_PURGE * mes_mg_l)
    return {"purger": bool(trop_mes or trop_imhoff), "volume_m3": round(v, 3),
            "raison": "mes" if trop_mes else ("imhoff" if trop_imhoff else "")}


def cas_reference() -> dict[str, list[dict[str, Any]]]:
    """Cas que les tests de l'app comparent au portage TypeScript."""
    return {
        "sel_salinite": [{"in": a, "out": sel_salinite(*a)} for a in ([100, 0, 3], [50, 2.5, 4], [10, 5, 3])],
        "sel_nitrite": [{"in": a, "out": sel_nitrite(*a)} for a in ([100, 2, 0], [100, 2, 0.5], [30, 0.5, 0.2], [80, 5, 1, 8])],
        "ration": [{"in": a, "out": ration(*a)} for a in ([5000, 10, 3], [2000, 80, 4], [1000, 300, 2, 0.8], [500, 0.5, 5], [100, 3000, 3])],
        "carbone": [{"in": a, "out": carbone(*a)} for a in (
            [10, 30], [10, 30, "wheat_flour"], [5, 35, "molasses", 2.7], [5, 35, "rice_bran", 2.0], [8, 28, "wheat_bran", 6])],
        "purge": [{"in": a, "out": purge(*a)} for a in ([100, 700], [100, 400], [100, 380, 60], [50, None, 30], [100, 1200, 70])],
    }


if __name__ == "__main__":
    cible = Path(__file__).resolve().parents[1] / "app-mobile" / "src" / "lib" / "calculatricesCas.json"
    cible.write_text(json.dumps(cas_reference(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(cible, math.fsum(len(v) for v in cas_reference().values()), "cas")
