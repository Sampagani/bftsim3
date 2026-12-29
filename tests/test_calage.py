"""Étape 5 : rejeu des actions notées, expériences jumelles et calage par blocs."""

from __future__ import annotations

import warnings
from dataclasses import replace

import numpy as np
import pytest

from bftsim3 import calage, etudes, jobs, terrain
from bftsim3.economics import run_from_config
from bftsim3.scenario import ScenarioConfig


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "c.db"))


@pytest.fixture(scope="module")
def params():
    import bftsim3.dashboard_advanced as d
    return d._params_compares([d.DEFAULT_SCENARIO], [], 14, "Rapide")[0][1]


def test_rejeu_aliment_et_temperature():
    warnings.simplefilter("ignore")
    cfg = replace(ScenarioConfig(), duration_d=12.0)
    r0 = run_from_config(cfg)
    ppd = int(round(1.0 / (r0.t[1] - r0.t[0])))
    jour = np.diff(r0.ration_ts[::ppd]) / 1000.0              # aliment distribué, kg/j
    r1 = run_from_config(cfg, ration_imposee_kg_j=list(jour))
    assert r1.w_mean_ts[-1] == pytest.approx(r0.w_mean_ts[-1], rel=0.01)
    assert r1.ration_ts[-1] == pytest.approx(r0.ration_ts[-1], rel=1e-6)
    assert max(r1.drift_max.values()) < 1e-10
    # Moins d'aliment et plus froid : moins de croissance, bilan toujours fermé.
    r2 = run_from_config(cfg, ration_imposee_kg_j=list(0.7 * jour), temp_imposee_c=[25.0] * 12)
    assert r2.w_mean_ts[-1] < r1.w_mean_ts[-1]
    assert r2.y[-1, 0] >= 0 and max(r2.drift_max.values()) < 1e-10
    # Jour non noté (NaN) : le modèle reprend sa propre ration ce jour-là.
    trou = list(jour)
    trou[5] = float("nan")
    r3 = run_from_config(cfg, ration_imposee_kg_j=trou)
    assert r3.w_mean_ts[-1] == pytest.approx(r1.w_mean_ts[-1], rel=0.01)


def test_jumeau_vers_mesures_et_donnees(db, params):
    jm = calage.jumeau(params, {"fish.f_floc_diet_max": 0.5}, duree_d=14, graine=3)
    assert len(jm["lignes"]) == 14 and jm["vrais"] == {"fish.f_floc_diet_max": 0.5}
    assert {"aliment", "temp", "o2", "poids_moyen", "tan"} <= set(jm["lignes"][0])
    b = calage.enregistrer_jumeau("t", jm, par="x@y.org")
    assert b == "JUMEAU-t" and calage.est_jumeau(b)
    don = calage.donnees_bassin(b)
    assert don["duree_d"] == 14 and don["jours_aliment"] == 14
    assert don["w0_g"] == pytest.approx(10.0, rel=0.15)
    assert all("temp" not in o for o in don["observations"])     # rejouée, pas calée
    assert sum(1 for o in don["observations"] if "w_mean_g" in o) == 1
    assert calage.empreinte(don) == calage.empreinte(dict(don))
    # Ré-enregistrer le même jumeau remplace ses mesures au lieu de les empiler.
    calage.enregistrer_jumeau("t", jm, par="x@y.org")
    assert len(terrain.tableau(b)) == 14


def test_caler_retrouve_sans_bruit(db, params):
    vrais = {"fish.f_floc_diet_max": 0.52}
    jm = calage.jumeau(params, vrais, duree_d=14, bruit=False)
    don = calage.donnees_bassin(calage.enregistrer_jumeau("nb", jm, par="x@y.org"))
    # Sans bruit, on ajoute des pesées quotidiennes pour que le plafond soit identifiable en 14 j.
    res, cfg = calage._lancer(etudes.appliquer(calage.preparer(params, don), vrais))
    don["observations"] = [{"t_d": float(j), "w_mean_g": v} for j, v in
                           zip(range(14), calage._serie_jour(res, cfg, "w_mean_g", range(14)))]
    r = calage.caler({"params": params, "donnees": don, "blocs": ["croissance", "solides"],
                      "max_eval": 12, "vrais": vrais}, lambda f, m: None)
    assert r["rmse_apres"]["w_mean_g"] < r["rmse_avant"]["w_mean_g"]
    assert r["valeurs"]["fish.f_floc_diet_max"] == pytest.approx(0.52, abs=0.03)
    assert r["retrouves"][0]["retrouve"]
    assert r["etapes"][1]["ignore"]                               # aucune MES : bloc sauté
    assert set(r["courbes_apres"]) == {"jours", "w_mean_g"}
    jobs._json(r)                                                 # sérialisable


def test_page_calage(db, params):
    from streamlit.testing.v1 import AppTest

    assert "calage" in etudes.TYPES
    assert calage.BLOCS["croissance"]["params"] == ("fish.f_floc_diet_max",)   # a_ED non calé
    jm = calage.jumeau(params, {"fish.f_floc_diet_max": 0.5}, duree_d=14)
    b = calage.enregistrer_jumeau("p", jm, par="x@y.org")
    don = calage.donnees_bassin(b)
    r = calage.caler({"params": params, "donnees": don, "blocs": ["croissance"], "max_eval": 3,
                      "vrais": jm["vrais"]}, lambda f, m: None)
    jid = jobs.soumettre("calage", "c", {"params": params, "donnees": don}, par="ch@x.org")
    jobs._maj(jid, statut="termine", resultat=jobs._json(r), fin="2027-01-01T00:00:00+00:00")
    debut = next(x for x in terrain.bassins() if x["bassin"] == b)["mise_en_eau"]
    terrain.enregistrer(b, __import__("datetime").date.fromisoformat(debut), {"carbone": 2.0},
                        par="t")

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("ch@x.org", "chercheur")
        dash._calage_page()

    at = AppTest.from_function(page, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    assert any("Apports rejoués" in i.value and "Carbone" in i.value for i in at.info)
    assert any("Décidés par le modèle" in c.value for c in at.caption)
    next(x for x in at.button if x.label == "Lancer le calage").click()
    at.run()
    assert not at.exception, at.exception
    j = jobs.lister()[0]
    assert j["type"] == "calage" and j["statut"] == "en_attente"
    assert any("retrouvé" in s.value for s in [*at.warning, *at.success])


def test_rejeu_des_apports():
    """Carbone, bicarbonate, purge, renouvellement, sel et phosphore notés : rejoués tels quels."""
    from bftsim3.states import S

    warnings.simplefilter("ignore")
    n = 12
    cfg = replace(ScenarioConfig(), duration_d=float(n))
    r0 = run_from_config(cfg)
    # Le carbone automatique du modèle, rejoué jour par jour : même total, même croissance.
    carb = [0.0] * n
    for a in r0.action_log:
        if a["kind"] == "carbon":
            carb[min(n - 1, int(np.floor(a["t_d"] - 1e-9)))] += a["amount_product_g"] / 1000.0
    r1 = run_from_config(cfg, carbone_impose_kg_j=carb)
    assert r1.inputs_used["carbon_product_g"] == pytest.approx(r0.inputs_used["carbon_product_g"])
    assert r1.w_mean_ts[-1] == pytest.approx(r0.w_mean_ts[-1], rel=0.01)
    assert max(r1.drift_max.values()) < 1e-10
    # Rien de noté (zéros ou NaN) : aucune action automatique remplacée ne se déclenche.
    rien = run_from_config(cfg, carbone_impose_kg_j=[float("nan")] * n,
                           bicarbonate_impose_kg_j=[0.0] * n, purge_imposee_m3_j=[0.0] * n,
                           echange_impose_m3_j=[0.0] * n, sel_impose_kg_j=[0.0] * n,
                           phosphore_impose_g_j=[0.0] * n)
    iu = rien.inputs_used
    assert iu["carbon_product_g"] == 0 and iu["alk_eq"] == 0 and iu["water_m3"] == 0
    assert iu["salt_added_kg"] == 0 and iu["po4_added_gP"] == 0
    # Chaque apport noté arrive en entier, le jour noté ; le bilan de matière reste fermé.
    apports = {"carbone_impose_kg_j": carb,
               "purge_imposee_m3_j": [0.0] * 3 + [2.0] + [0.0] * (n - 4),
               "echange_impose_m3_j": [0.0] * 6 + [5.0] + [0.0] * (n - 7),
               "sel_impose_kg_j": [0.0] * 4 + [3.0] + [0.0] * (n - 5),
               "phosphore_impose_g_j": [0.0] * 8 + [20.0] + [0.0] * (n - 9)}
    r2 = run_from_config(cfg, bicarbonate_impose_kg_j=[0.5] * n, **apports)
    iu = r2.inputs_used
    assert iu["alk_eq"] == pytest.approx(n * 500.0 / 84.007)
    assert iu["purged_water_m3"] == pytest.approx(2.0)
    assert iu["exchanged_water_m3"] == pytest.approx(5.0)
    assert iu["salt_added_kg"] == pytest.approx(3.0) and iu["po4_added_gP"] == pytest.approx(20.0)
    jours = {a["kind"]: a["t_d"] for a in r2.action_log if a.get("rejeu")
             and a["kind"] != "carbon" and a["kind"] != "bicarbonate"}
    assert jours == {"purge": 3.0, "exchange": 6.0, "salt": 4.0, "po4_dose": 8.0}
    assert max(r2.drift_max.values()) < 1e-10
    # Le bicarbonate tamponne : seule différence entre les deux calculs.
    r3 = run_from_config(cfg, bicarbonate_impose_kg_j=[0.0] * n, **apports)
    assert r2.y[-1, S.ALK] > r3.y[-1, S.ALK]


def test_donnees_bassin_avec_apports(db, params):
    from datetime import date, timedelta

    jm = calage.jumeau(params, {"fish.f_floc_diet_max": 0.5}, duree_d=10, graine=1)
    b = calage.enregistrer_jumeau("ap", jm, par="x@y.org")
    debut = date.fromisoformat(next(x for x in terrain.bassins() if x["bassin"] == b)["mise_en_eau"])
    terrain.enregistrer(b, debut + timedelta(days=2), {"carbone": 4.0, "purge_m3": 1.5}, par="t")
    terrain.enregistrer(b, debut + timedelta(days=5), {"carbone": 3.0}, par="t")
    don = calage.donnees_bassin(b)
    assert set(don["actions"]) == {"carbone", "purge_m3"}         # jamais notés : modèle
    assert don["actions"]["carbone"][2] == 4.0 and don["actions"]["carbone"][5] == 3.0
    assert don["actions"]["carbone"][3] == 0.0                    # non noté = rien fait
    assert don["actions"]["purge_m3"][2] == 1.5
    eng = calage.preparer(params, don)["engine_opts"]
    assert eng["carbone_impose_kg_j"][2] == 4.0 and "sel_impose_kg_j" not in eng
    # Un ancien jeu de données, sans « actions », reste rejouable.
    ancien = {k: v for k, v in don.items() if k != "actions"}
    assert "carbone_impose_kg_j" not in calage.preparer(params, ancien)["engine_opts"]
    res, _ = calage._lancer(calage.preparer(params, don))
    assert res.inputs_used["carbon_product_g"] == pytest.approx(7000.0)


def test_curage_rejoue():
    warnings.simplefilter("ignore")
    n = 10
    cfg = replace(ScenarioConfig(), duration_d=float(n))
    # Pas de purge : l'eau utilisée est celle du curage seul.
    pas = {"purge_imposee_m3_j": [0.0] * n}
    sans = run_from_config(cfg, curage_impose_m3_j=[0.0] * n, **pas)
    avec = run_from_config(cfg, curage_impose_m3_j=[0.0] * 8 + [0.5, 0.0], **pas)
    from bftsim3.states import S
    assert sans.inputs_used["drained_ms_kg"] == 0
    assert avec.inputs_used["drained_ms_kg"] > 0 and avec.inputs_used["water_m3"] == pytest.approx(0.5)
    assert avec.y[-1, S.XSED] < sans.y[-1, S.XSED]
    assert [a["t_d"] for a in avec.action_log if a["kind"] == "sludge_drain"] == [8.0]
    assert max(avec.drift_max.values()) < 1e-10


def test_nouvelles_observations_et_imhoff(db, params):
    from datetime import date, timedelta

    from bftsim3.calib import evaluate_observations

    jm = calage.jumeau(params, {"fish.f_floc_diet_max": 0.5}, duree_d=12, graine=2)
    b = calage.enregistrer_jumeau("ob", jm, par="x@y.org")
    debut = date.fromisoformat(next(x for x in terrain.bassins() if x["bassin"] == b)["mise_en_eau"])
    jour = lambda j: debut + timedelta(days=j)                       # noqa: E731
    # Trois couples MES + Imhoff réguliers (rapport ≈ 20), puis deux jours avec l'Imhoff seul.
    for j, (tss, imh) in {1: (400, 20), 4: (420, 21), 7: (380, 19)}.items():
        terrain.enregistrer(b, jour(j), {"tss": tss, "imhoff": imh}, par="t")
    for j in (5, 9):
        terrain.enregistrer(b, jour(j), {"imhoff": 22.0}, par="t")
    terrain.enregistrer(b, jour(10), {"salinite": 2.5, "co2": 8.0, "recolte_nombre": 1900,
                                     "recolte_kg": 30.0}, par="t")
    don = calage.donnees_bassin(b)
    imh = don["imhoff"]
    assert imh["utilisable"] and imh["paires"] == 3 and imh["jours_convertis"] == 2
    assert imh["rapport"] == pytest.approx(20.0)
    o5 = next(o for o in don["observations"] if o["t_d"] == 5.0)
    assert o5["tss"] == pytest.approx(440.0)
    o10 = next(o for o in don["observations"] if o["t_d"] == 10.0)
    assert o10["sal"] == pytest.approx(2500.0) and o10["n_fish"] == 1900
    # Le modèle sait comparer chacune des nouvelles grandeurs.
    res, cfg = calage._lancer(calage.preparer(params, don))
    _, rmse = evaluate_observations(res, [o10], **calage._eval_kwargs(cfg))
    assert set(rmse) >= {"sal", "co2", "n_fish", "biomasse_kg"}
    assert all(np.isfinite(v) for v in rmse.values())
    courbes = calage._courbes(res, cfg, [o10], 12)
    assert len(courbes["co2"]) == 12 and courbes["n_fish"][0] > 0
    # Rapports trop variables : pas de conversion.
    terrain.enregistrer(b, jour(2), {"tss": 900, "imhoff": 10}, par="t")
    imh2 = calage.donnees_bassin(b)["imhoff"]
    assert not imh2["utilisable"] and "variable" in imh2["raison"]
    assert imh2["jours_convertis"] == 0


def test_probiotique_entretenu():
    from bftsim3.biology import BioParams

    n = 8
    bio = BioParams()
    cfg = replace(ScenarioConfig(), duration_d=float(n),
                  bio=replace(bio, probiotic_interval_d=0.0,
                              probiotic_cfu_ml=bio.probiotic_full_cfu_ml))
    with warnings.catch_warnings(record=True) as alertes:
        warnings.simplefilter("always")
        r = run_from_config(cfg)
    assert not [w for w in alertes if "probiotic" in str(w.message)]   # mode voulu
    # Effet maintenu : niveau constant à pleine dose, aucune dose à programmer.
    assert np.allclose(r.probiotic_ts, bio.probiotic_full_cfu_ml)
    assert not [a for a in r.action_log if a["kind"] == "probiotic"]
    assert max(r.drift_max.values()) < 1e-10
    # Le carnet note le produit versé, sans le rejouer dans le modèle.
    assert "probiotique_g" in terrain.PAR_CLE and "probiotique_g" not in terrain.REJEU_ACTIONS


def test_probiotique_seul_l_apport_decroit():
    from bftsim3.biology import BioParams

    warnings.simplefilter("ignore")
    bio = BioParams()
    dose = 10.0 * bio.probiotic_ref_cfu                      # dose faible devant le fond
    cfg = replace(ScenarioConfig(), duration_d=6.0,
                  bio=replace(bio, probiotic_interval_d=30.0, probiotic_dose_cfu_ml=dose,
                              probiotic_half_life_d=2.0))
    r = run_from_config(cfg)
    ppj = int(round(1.0 / (r.t[1] - r.t[0])))
    exces = r.probiotic_ts[2 * ppj] - bio.probiotic_ref_cfu
    # Deux jours = une demi-vie : il reste la moitié de l'apport (avant, la dose disparaissait).
    assert exces == pytest.approx(0.5 * (dose - bio.probiotic_ref_cfu), rel=0.05)
    assert min(r.probiotic_ts) >= bio.probiotic_ref_cfu * (1 - 1e-9)


def test_probiotique_entretenu_dans_le_tableau_de_bord():
    import bftsim3.dashboard_advanced as d

    base = d._base_config(d.DEFAULT_YAML)
    dv = d._widget_defaults(base, None)
    assert not ({"prob_g", "prob_ufc_g", "prob_int", "prob_demi_vie"} & set(dv))
    dv.update(probiotic=True)
    p = d._build_params(dv, d.DEFAULT_YAML, base)["sections"]["bio"]
    assert p["probiotic_interval_d"] == 0.0
    assert p["probiotic_cfu_ml"] == base.bio.probiotic_full_cfu_ml
    dv.update(probiotic=False)
    p = d._build_params(dv, d.DEFAULT_YAML, base)["sections"]["bio"]
    assert p["probiotic_cfu_ml"] == base.bio.probiotic_ref_cfu
