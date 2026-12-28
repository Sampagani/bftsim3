"""Un réglage du tableau de bord doit agir, ou dire pourquoi il n'agit pas."""

from __future__ import annotations

from dataclasses import replace

import pandas as pd
import pytest

from bftsim3 import comparaison, journal_eco
from bftsim3 import dashboard_advanced as d
from bftsim3.economics import compute_economics, optimize_management, run_from_config
from bftsim3.scenario import EcoParams, ScenarioConfig


@pytest.fixture(scope="module")
def densite():
    """Limite juste sous la densité du réglage de départ (kg/m³), quel que soit le modèle."""
    cfg = replace(ScenarioConfig(), duration_d=4.0)
    return 0.995 * run_from_config(cfg).fish_stats["biomass_kg"] / cfg.volume_m3


def _optimum(taux, densite):
    base = ScenarioConfig()
    prix = {k: v * taux for k, v in vars(base.eco).items() if k.endswith("_per_kg")}
    cfg = replace(base, duration_d=4.0,
                  eco=replace(base.eco, **prix, kwh=base.eco.kwh * taux,
                              water_per_m3=base.eco.water_per_m3 * taux))
    # Le réglage de départ dépasse un peu cette densité ; donner moins d'aliment la respecte.
    return optimize_management(cfg, max_eval=10, max_density_kg_m3=densite)


@pytest.mark.parametrize("taux", [1.0, 150.0])
def test_optimum_respecte_les_limites_dans_toute_monnaie(taux, densite):
    """Prix de l'ordre de l'euro ou du dinar : les limites passent avant la marge."""
    r = _optimum(taux, densite)
    assert r["history"][0]["penalty"] > 1.0
    assert r["result"].fish_stats["biomass_kg"] / ScenarioConfig().volume_m3 <= densite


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


def _simuler(**changes):
    """Simulation du tableau de bord : les curseurs du scénario « Défaut », avec ``changes``."""
    base = d._base_config(d.DEFAULT_YAML)
    v = {**d._widget_defaults(base, None), "duration": 10, "precision": "Rapide", "monnaie": "",
         "programme": None, "catalogue": {}, **changes}
    p = d._build_params(v, d.DEFAULT_YAML, base)
    return d._simulate(p, p["yaml"])


def test_rendement_change_l_electricite_seulement():
    (a, ca), (b, cb) = _simuler(sae=1.6), _simuler(sae=0.8)
    assert (ca["eco"]["sae_kgO2_kWh"], cb["eco"]["sae_kgO2_kWh"]) == (1.6, 0.8)
    assert b["inputs"]["kwh_aer"] == pytest.approx(2.0 * a["inputs"]["kwh_aer"])
    assert b["eco"]["costs"]["electricity"] == pytest.approx(2.0 * a["eco"]["costs"]["electricity"])
    assert b["stats"]["w_mean_g"] == pytest.approx(a["stats"]["w_mean_g"], rel=1e-9)   # arrondi flottant


def test_besoin_oxygene_coherent_avec_le_moteur():
    """Bassin chargé : l'aérateur annoncé pour garder l'O₂ observé au pire moment est celui que
    le moteur a fait tourner à ce moment."""
    data, cfgp = _simuler(w0=300.0, kla=6.0, do=5.0, pilot_on=False)
    o2 = data["frame"]["o2"]
    i = int(o2.iloc[24:].to_numpy().argmin()) + 24
    r = d._besoin_oxygene(data, cfgp, float(o2.iloc[i]))
    renfort = 1.0 + cfgp["bio"]["kla_boost_max"] * max(0.0, 1.0 - float(o2.iloc[i]) / 5.0)
    moteur = 6.0 * renfort * 9.09 * cfgp["volume_m3"] / 1000.0
    assert renfort > 1.05
    assert r["sotr"] == pytest.approx(moteur, rel=0.10)
    assert r["kw"] == pytest.approx(r["sotr"] / 1.6)
    assert d._besoin_oxygene(data, cfgp, 5.5)["sotr"] > r["sotr"]
    assert d._besoin_oxygene(data, cfgp, 9.0) is None
    assert d._besoin_oxygene({**data, "gas": {}}, cfgp, 4.0) is None


def test_comparer_montre_l_aliment_distribue():
    data, cfgp = _simuler()
    s = data["stats"]
    assert comparaison.indicateurs(data, cfgp)["aliment"] == s["feed_nominal_kg"] > s["feed_kg"]
