"""Tests de non-régression des corrections (voir « BFTSim v3 — problèmes et solutions »)."""

from __future__ import annotations

import math

import pytest

from bftsim3 import run_v2
from bftsim3.states import S


@pytest.fixture(scope="module")
def run_court():
    """Run de 3 j au réglage par défaut, partagé par plusieurs tests."""
    return run_v2(duration_d=3.0)


def test_bug1_diagnostic_limites_pilote_desactive():
    from bftsim3.advisor import PilotConfig
    res = run_v2(duration_d=2.0, pilot_cfg=PilotConfig(enabled=False))
    diag = res.diagnostic
    assert diag is not None
    assert diag.dominant_limit != "indéterminé"
    assert math.isclose(sum(diag.limit_shares_pct.values()), 100.0, rel_tol=1e-9)


def test_bug2_salage_garde_le_chlorure_de_la_salinite():
    sal, no2, ratio = 20.0, 2.0, 8.0           # 0,55 x 20 = 11 mg Cl/L ; cible 16
    # Sans nitrifiants, le NO2 reste stable et le salage se déclenche au premier pas.
    res = run_v2(duration_d=1.0 / 24.0, dt_max_min=15.0, record_min=15.0, n_fish=0,
                 init={S.SAL: sal, S.NO2: no2, S.XNOB: 0.0, S.XAOB: 0.0}, salt_no2_cible_ratio=ratio)
    salts = [a for a in res.action_log if a["kind"] == "salt"]
    assert salts, "le salage aurait dû se déclencher"
    i = 1                                      # premier enregistrement (fin du premier pas)
    cl = res.y[i, S.CL]
    # Le chlorure enregistré ne peut pas être inférieur à celui apporté par la salinité initiale
    assert cl >= 0.55 * sal - 1e-9
    # NO2 au moment du salage = NO2 de fin de pas (salage appliqué après l'intégration)
    assert cl >= ratio * res.y[i, S.NO2] - 1e-9


def test_point3_meme_defaut_run_v2_et_scenarioconfig():
    import numpy as np
    from bftsim3.economics import run_from_config
    from bftsim3.scenario import ScenarioConfig
    cfg = ScenarioConfig(duration_d=2.0)
    a = run_v2(duration_d=2.0)
    b = run_from_config(cfg)
    assert np.allclose(a.y, b.y, rtol=1e-9, atol=1e-9)
    assert a.fish_stats["w_mean_g"] == pytest.approx(b.fish_stats["w_mean_g"], rel=1e-12)


def test_point4_reglages_lus_depuis_le_yaml(tmp_path):
    from bftsim3.economics import run_from_config
    from bftsim3.scenario import load_scenario_v2
    f = tmp_path / "sc.yaml"
    f.write_text(
        "duration_d: 1.0\n"
        "n_fish: 0\n"
        "temp_amp_c: 2.0\n"
        "carbon_interval_d: 2.0\n"
        "salt_dosing: {enabled: true, cl_no2_ratio: 10.0, no2_trigger: 0.5}\n"
        "po4_dosing: {enabled: true, min: 0.1, target: 0.4}\n"
        "init: {water.po4: 0.0, water.no2: 3.0, water.x_nob: 0.0, water.x_aob: 0.0}\n",
        encoding="utf-8",
    )
    cfg = load_scenario_v2(f)
    assert (cfg.temp_amp_c, cfg.carbon_interval_d) == (2.0, 2.0)
    assert (cfg.salt_no2_cible_ratio, cfg.salt_no2_trigger) == (10.0, 0.5)
    assert (cfg.po4_min_cible, cfg.po4_dose_target) == (0.1, 0.4)
    res = run_from_config(cfg)
    kinds = {a["kind"] for a in res.action_log}
    assert {"salt", "po4_dose"} <= kinds
    temp = res.y[:, S.TEMP]
    assert temp.max() - temp.min() > 1.0          # amplitude thermique bien appliquée


def test_point5_yaml_introuvable_signale_et_chemin_relatif_racine(tmp_path, monkeypatch):
    pytest.importorskip("streamlit")
    from bftsim3 import dashboard_advanced as dash
    cfg = dash._base_config("n_existe_pas.yaml")
    assert any("introuvable" in w for w in cfg.warnings)
    # Un chemin relatif à la racine du projet est trouvé même depuis un autre dossier courant
    monkeypatch.chdir(tmp_path)
    assert dash._resolve_yaml("bftsim3/__init__.py") is not None
    assert dash._yaml_signature("n_existe_pas.yaml") == ""


@pytest.mark.parametrize("cp", [0.28, 0.44])
def test_point6_azote_fecal_suit_la_digestibilite(cp):
    from bftsim3.fish import I_N_XS, CohortsL0, FeedSpec, FishParams
    feed = FeedSpec("essai", cp=cp, ADC_P=0.88, P=0.010)
    fp = FishParams(feeds=(feed,))
    fish = CohortsL0(fp, 1000.0, 50.0, 10.0)
    fish.gut_feed_g = 500.0                      # intestin plein : digestion en cours
    fish.gut_n_g = 500.0 * cp / 6.25
    y = run_v2(duration_d=1.0 / 24.0, record_min=60.0, n_fish=0).y[0].copy()
    y[S.HOUR] = 3.0                              # hors repas : seules les fèces comptent
    f = fish._fluxes(y, 15.0 / 1440.0)
    assert f["n_dig"] > 0.0
    n_fec_attendu = f["n_dig"] * (1.0 - feed.ADC_P)
    n_fec_particulaire = I_N_XS * f["cod_fec_xs"]
    assert n_fec_particulaire <= n_fec_attendu + 1e-12
    assert f["cod_fec_xs"] + f["cod_fec_xf"] == pytest.approx(f["cod_fec"], rel=1e-12)
    assert f["cod_fec_xf"] > 0.0                 # la DCO sans azote part en XF


def test_point6_bilans_fermes_avec_aliment_pauvre_en_proteines():
    from bftsim3.fish import FeedSpec, FishParams
    fp = FishParams(feeds=(FeedSpec("g28", cp=0.28, P=0.008),))
    res = run_v2(duration_d=3.0, fish_params=fp)
    assert max(res.drift_max.values()) < 1e-11
    assert res.y[-1, S.XF] > 0.0


def test_point7_conversion_alcalinite_titree():
    from bftsim3.chemistry import MOLAR_MASS_P, alk_modele, alk_titree
    assert alk_titree(alk_modele(2.0, 31.0), 31.0) == pytest.approx(2.0)
    assert alk_modele(2.0, 31.0) == pytest.approx(2.0 + 31.0 / MOLAR_MASS_P)


def test_point7_alcalinite_de_terrain_convertie_a_l_entree(tmp_path):
    from bftsim3.chemistry import MOLAR_MASS_P
    from bftsim3.scenario import load_scenario_v2
    f = tmp_path / "sc.yaml"
    f.write_text("duration_d: 1.0\ninit: {water.alk_mg_caco3: 100.0, water.po4: 31.0}\n",
                 encoding="utf-8")
    cfg = load_scenario_v2(f)
    assert cfg.init[S.ALK] == pytest.approx(100.0 / 50.04 + 31.0 / MOLAR_MASS_P)
    assert not any("inconnu" in w for w in cfg.warnings)


def test_point7_alerte_sur_l_alcalinite_titree():
    from bftsim3.advisor import PilotConfig
    from bftsim3.chemistry import MOLAR_MASS_P
    # ALK modèle 2,5 eq/m³ mais 40 mg P/L : alcalinité titrée ~1,2 meq/L, sous le seuil de 1,6
    res = run_v2(duration_d=1.0 / 24.0, record_min=15.0,
                 init={S.ALK: 2.5, S.PO4: 40.0}, pilot_cfg=PilotConfig(enabled=False))
    ta = res.y[:, S.ALK] - res.y[:, S.PO4] / MOLAR_MASS_P
    assert res.diagnostic.min_alk_titree_eq_m3 == pytest.approx(ta.min(), abs=0.05)
    assert any("Alcalinité titrée basse" in r for r in res.diagnostic.recommendations)


def test_point7_phosphore_excrete_compense():
    from bftsim3.chemistry import MOLAR_MASS_P
    from bftsim3.fish import ALK_PER_N, CohortsL0, FishParams
    y = run_v2(duration_d=1.0 / 24.0, record_min=60.0, n_fish=0).y[0].copy()
    for eq, attendu_p in ((1.0, 1.0), (0.0, 0.0)):
        fish = CohortsL0(FishParams(P_excr_alk_eq_mol=eq), 1000.0, 50.0, 10.0)
        ex = fish.exchange(y, 15.0 / 1440.0)
        f = fish._last_flux
        assert f["p_diss"] > 0.0
        alk_attendu = (f["tan"] * ALK_PER_N + attendu_p * f["p_diss"] / MOLAR_MASS_P) / fish.V
        assert ex.rates[S.ALK] == pytest.approx(alk_attendu, rel=1e-12)


def test_point7_calibration_compare_l_alcalinite_titree(run_court):
    from bftsim3.calib import evaluate_observations
    from bftsim3.chemistry import alk_titree
    t = float(run_court.t[-1])
    ta = alk_titree(run_court.y[-1, S.ALK], run_court.y[-1, S.PO4])
    _, rmse = evaluate_observations(run_court, [{"t_d": t, "alk": ta}])
    assert rmse["alk"] == pytest.approx(0.0, abs=1e-9)


def test_point8_runner_de_calage_croissance():
    import numpy as np

    from bftsim3.calib import GROWTH_PARAMS, make_fish_runner
    from bftsim3.scenario import ScenarioConfig
    cfg = ScenarioConfig(duration_d=2.0)
    runner = make_fish_runner(cfg)
    x0 = np.array([getattr(cfg.fish, n) for n in GROWTH_PARAMS])
    w_ref = runner(x0).w_mean_ts[-1]
    x1 = x0.copy()
    x1[0] *= 1.3                                   # énergie du gain plus élevée -> gain plus coûteux
    assert runner(x1).w_mean_ts[-1] < w_ref


def test_point9_purge_atteint_la_cible_avec_des_algues(run_court):
    from bftsim3.biology import BioParams
    from bftsim3.engine import _apply_purge
    from bftsim3.states import tss_gMS_m3
    bp = BioParams()
    y = run_court.y[-1].copy()
    y[S.XALG] = 150.0                              # beaucoup d'algues en suspension
    args = (bp.conv_COD_VSS, bp.conv_COD_MS, bp.xmin_on)
    tss = tss_gMS_m3(y, *args)
    cible = 0.9 * tss
    y2, _, v_purge, _ = _apply_purge(y, 100.0, cible, 4.5, *args, makeup={})
    assert v_purge > 0.0
    assert tss_gMS_m3(y2, *args) == pytest.approx(cible, rel=1e-9)


def test_point9_altitude_et_pression(tmp_path):
    from bftsim3.biology import BioParams
    from bftsim3.scenario import load_scenario_v2
    assert BioParams().P_atm_kPa == pytest.approx(101.325)
    f = tmp_path / "sc.yaml"
    f.write_text("duration_d: 1.0\naltitude_m: 650\n", encoding="utf-8")
    assert load_scenario_v2(f).bio.P_atm_kPa == pytest.approx(93.76, abs=0.01)


def test_point9_libelle_de_marge_et_parametres_morts():
    from bftsim3.biology import BioParams, carbon_ratio_assimilation_totale
    from bftsim3.economics import compute_economics, run_from_config
    from bftsim3.scenario import ScenarioConfig
    bp = BioParams()
    for nom in ("theta_H", "T_ref_H", "TAN_seuil"):
        assert not hasattr(bp, nom)
    assert carbon_ratio_assimilation_totale(bp) == pytest.approx(18.68, abs=0.01)
    cfg = ScenarioConfig(duration_d=1.0)
    res = run_from_config(cfg)
    assert "fcr_economic" not in res.fish_stats
    assert compute_economics(res, cfg)["margin_label"] == "Marge sur coûts variables"
    eco = compute_economics(res, cfg, fingerling_price=0.05, fixed_cost_per_d=10.0)
    assert eco["margin_label"] == "Marge nette" and eco["costs_complete"]


# --- Catalogue et journal des actions -------------------------------------

def test_catalogue_complet_et_decrit():
    from bftsim3 import catalogue as cat
    rows = cat.parametres()
    assert len(rows) > 300
    for r in rows:
        assert r["description"], r["cle_yaml"]
        assert r["utilise"], r["cle_yaml"]
        if isinstance(r["defaut"], (int, float)) and not isinstance(r["defaut"], bool) \
                and r["plage_min"] is not None:
            assert r["plage_min"] <= r["plage_max"], r["cle_yaml"]
    tables = cat.toutes_les_tables()
    for nom in ("dispositifs", "actions", "entrees", "sorties"):
        assert any(nom in k for k in tables), nom


def test_journal_actions_purge_vidange_panne_et_pilote():
    res = run_v2(duration_d=3.0, outages=((1.0, 1.1, 0.0),))
    kinds = {a["kind"] for a in res.action_log}
    assert "outage" in kinds
    assert res.pilot_ts is not None
    n = len(res.t)
    for k in ("feed_frac", "do_cible", "carbon_scale"):
        assert len(res.pilot_ts[k]) == n
