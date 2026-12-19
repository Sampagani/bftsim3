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
    jm = calage.jumeau(params, {"fish.a_ED": 5.0}, duree_d=14, graine=3)
    assert len(jm["lignes"]) == 14 and jm["vrais"] == {"fish.a_ED": 5.0}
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
    vrais = {"fish.a_ED": 4.8}
    jm = calage.jumeau(params, vrais, duree_d=14, bruit=False)
    don = calage.donnees_bassin(calage.enregistrer_jumeau("nb", jm, par="x@y.org"))
    # Sans bruit, on ajoute des pesées fréquentes pour que a_ED soit identifiable en 14 j.
    res, cfg = calage._lancer(etudes.appliquer(calage.preparer(params, don), vrais))
    don["observations"] = [{"t_d": float(j), "w_mean_g": v} for j, v in
                           zip(range(14), calage._serie_jour(res, cfg, "w_mean_g", range(14)))]
    bloc = dict(calage.BLOCS["croissance"], params=("fish.a_ED",))
    calage.BLOCS["_test"] = bloc
    try:
        r = calage.caler({"params": params, "donnees": don, "blocs": ["_test", "solides"],
                          "max_eval": 12, "vrais": vrais}, lambda f, m: None)
    finally:
        del calage.BLOCS["_test"]
    assert r["rmse_apres"]["w_mean_g"] < r["rmse_avant"]["w_mean_g"]
    assert r["valeurs"]["fish.a_ED"] == pytest.approx(4.8, abs=0.1)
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

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("ch@x.org", "chercheur")
        dash._calage_page()

    at = AppTest.from_function(page, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    next(x for x in at.button if x.label == "Lancer le calage").click()
    at.run()
    assert not at.exception, at.exception
    j = jobs.lister()[0]
    assert j["type"] == "calage" and j["statut"] == "en_attente"
    assert any("retrouvé" in s.value for s in [*at.warning, *at.success])
