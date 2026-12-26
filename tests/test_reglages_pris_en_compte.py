"""Un réglage du tableau de bord doit agir, ou dire pourquoi il n'agit pas."""

from __future__ import annotations

from dataclasses import replace

import pandas as pd
import pytest

from bftsim3 import comparaison, journal_eco
from bftsim3 import dashboard_advanced as d
from bftsim3.economics import compute_economics, optimize_management, run_from_config
from bftsim3.scenario import EcoParams, ScenarioConfig


DENSITE = 0.685      # kg/m³


def _optimum(taux):
    base = ScenarioConfig()
    prix = {k: v * taux for k, v in vars(base.eco).items() if k.endswith("_per_kg")}
    cfg = replace(base, duration_d=4.0,
                  eco=replace(base.eco, **prix, kwh=base.eco.kwh * taux,
                              water_per_m3=base.eco.water_per_m3 * taux))
    # Le réglage de départ dépasse un peu cette densité ; donner moins d'aliment la respecte.
    return optimize_management(cfg, max_eval=10, max_density_kg_m3=DENSITE)


@pytest.mark.parametrize("taux", [1.0, 150.0])
def test_optimum_respecte_les_limites_dans_toute_monnaie(taux):
    """Prix de l'ordre de l'euro ou du dinar : les limites passent avant la marge."""
    r = _optimum(taux)
    assert r["history"][0]["penalty"] > 1.0
    assert r["result"].fish_stats["biomass_kg"] / ScenarioConfig().volume_m3 <= DENSITE


def test_eau_comptee_une_fois():
    data = {"stats": {}, "eco": {}, "meta": {}, "frame": pd.DataFrame({"o2": [5.0]}),
            "inputs": {"water_m3": 120.0, "purged_water_m3": 100.0, "exchanged_water_m3": 8.0}}
    assert comparaison.indicateurs(data, {})["eau"] == 120.0


def test_phosphore_compte_avec_son_prix():
    cfg = ScenarioConfig(duration_d=2.0, eco=EcoParams(phosphorus_per_kg=20.0))
    sans = compute_economics(run_from_config(cfg), cfg)
    assert "phosphorus" not in sans["costs"]
    res = run_from_config(cfg, phosphore_impose_g_j=[500.0, 0.0])
    avec = compute_economics(res, cfg)
    assert avec["inputs"]["phosphorus_kg"] == pytest.approx(0.5)
    assert avec["costs"]["phosphorus"] == pytest.approx(10.0)
    assert avec["total_cost"] == pytest.approx(sum(
        v for k, v in avec["costs"].items() if not k.startswith("feed:")))
    assert journal_eco.POSTES["phosphorus"] == "Phosphore"


def test_panne_apres_la_recolte_absente_du_journal():
    cfg = ScenarioConfig(duration_d=2.0, outages=((1.9, 3.0, 0.0), (100.0, 100.5, 0.0)))
    pannes = [a for a in run_from_config(cfg).action_log if a["kind"] == "outage"]
    assert [(a["t_d"], a["end_d"]) for a in pannes] == [(1.9, 2.0)]


def test_pannes_incompletes_signalees():
    df = pd.DataFrame([(1.0, 1.5, None), (3.0, None, 0.0), (5.0, 4.0, 0.0), (None, None, None)],
                      columns=["debut_j", "fin_j", "aer_mult"], dtype=float)
    assert d._pannes_a_corriger(df) == ["panne 2 : début et fin à remplir",
                                        "panne 3 : la fin doit venir après le début"]
    assert "jour 5" in d._alerte_pannes({"outages": df, "duration": 4})
    assert not d._alerte_pannes({"outages": df, "duration": 10})


def test_message_si_aucun_carbone():
    p = {"engine_opts": {"carbon_mode": "tan", "carbon_tan_seuil": 2.5}}
    assert "2,5 mg N/L" in d._carbone_jamais_donne({"inputs": {"carbon_product_g": 0.0}}, p)
    assert not d._carbone_jamais_donne({"inputs": {"carbon_product_g": 5.0}}, p)
    assert not d._carbone_jamais_donne({"inputs": {}}, {"engine_opts": {"carbon_mode": "continu"}})
