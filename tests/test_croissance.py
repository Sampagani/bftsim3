"""Page Croissance : valeurs conseillées, plages publiées, scénario de départ intact."""
import copy
import math

import pytest

import bftsim3.dashboard_advanced as d
from bftsim3 import catalogue as cat
from bftsim3 import croissance as cr
from bftsim3 import etudes


@pytest.fixture()
def params(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "c.db"))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    return d._params_compares([d.DEFAULT_SCENARIO], [], None, None)[0][1]


def test_chaque_variable_a_plage_et_source():
    connues = {f"{r['groupe']}.{r['parametre']}" for r in cat.parametres()}
    cles = [v.cle for v in cr.VARIABLES]
    assert len(cles) == len(set(cles))
    for v in cr.VARIABLES:
        assert v.bas < v.haut and v.bas <= v.conseille <= v.haut, v.cle
        assert v.groupe in cr.GROUPES and v.sources and v.plage and v.pourquoi, v.cle
        assert v.cle == cr.DENSITE or v.cle in connues, v.cle
        assert any(s.url.startswith("https://") for s in v.sources), v.cle
    assert set(cr.SANS_PLAGE) <= connues and not set(cr.SANS_PLAGE) & set(cles)


def test_hors_plage_refuse(params):
    with pytest.raises(ValueError):
        cr.appliquer(params, {"racine.t_c": 24.0})
    with pytest.raises(ValueError):
        cr.appliquer(params, {"fish.DENS_50": 35.0})
    assert cr.controler({"pilot.feed_frac_base": float("nan")})
    assert cr.controler({"fish.meals_per_day": 1}) and not cr.controler({"fish.meals_per_day": 0})


def test_applique_sans_toucher_au_depart(params):
    avant = copy.deepcopy(params)
    out = cr.appliquer(params, {"pilot.feed_frac_base": 0.9, cr.DENSITE: 40,
                                "fish.meals_per_day": 4})
    assert params == avant
    assert out["sections"]["pilot"]["feed_frac_base"] == 0.9
    assert out["sections"]["fish"]["feed_frac"] == 0.9                     # réglage lié
    assert out["top"]["n_fish"] == 40 * etudes.valeur_base(params, "racine.volume_m3")
    assert etudes.valeur_base(out, "fish.meals_per_day") == 4


def test_valeur_egale_au_scenario_ne_change_rien(params):
    memes = {v.cle: cr.valeur_scenario(params, v) for v in cr.VARIABLES}
    memes = {k: x for k, x in memes.items() if math.isfinite(x)
             and not cr.controler({k: x})}
    assert cr.changements(params, memes) == {}


def _ouvrir(monkeypatch, tmp_path, role):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "c.db"))
    monkeypatch.setenv("BFTSIM_ROLE_LOCAL", role)

    def page(role):
        import streamlit as st

        import bftsim3.dashboard_advanced as d
        from bftsim3 import store
        st.session_state["_acces"] = ("local", role)
        assert role in store.DROITS
        d._croissance_page()

    return AppTest.from_function(page, default_timeout=120, args=(role,)).run()


def test_page_reservee(monkeypatch, tmp_path):
    at = _ouvrir(monkeypatch, tmp_path, "operateur")
    assert not at.exception and any("réservée" in e.value for e in at.error)
    assert not at.slider


def test_page_part_des_valeurs_conseillees(monkeypatch, tmp_path):
    at = _ouvrir(monkeypatch, tmp_path, "chercheur")
    assert not at.exception, at.exception
    par_nom = {s.label: s for s in at.slider}
    choix = [v for v in cr.VARIABLES if v.choix]
    assert {s.label: s.value for s in at.select_slider} == {v.libelle: v.conseille for v in choix}
    conduite = [v for v in cr.VARIABLES if v.groupe == "conduite" and not v.choix]
    assert set(par_nom) == {v.libelle for v in conduite}       # le reste est éteint au départ
    for v in conduite:
        s = par_nom[v.libelle]
        assert (s.value, s.min, s.max) == pytest.approx((v.conseille, v.bas, v.haut))
    for t in at.toggle:
        t.set_value(True)
    at.run()
    assert not at.exception, at.exception
    assert len(at.slider) + len(at.select_slider) == len(cr.VARIABLES)
