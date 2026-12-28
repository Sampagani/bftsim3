"""Modes d'apport du carbone : continu (pilote), une fois par jour (Avnimelech), seuil de TAN."""
from dataclasses import replace

import pytest

from bftsim3.biology import carbon_source
from bftsim3.economics import run_from_config
from bftsim3.scenario import ScenarioConfig, load_scenario_v2
from bftsim3.states import S


def _carbone(res):
    return [a for a in res.action_log if a["kind"] == "carbon"]


@pytest.fixture(scope="module")
def cfg():
    return replace(ScenarioConfig(), duration_d=6.0)


def test_quotidien_un_apport_par_jour_a_l_heure_choisie(cfg):
    cont = run_from_config(cfg, carbon_mode="continu")
    quot = run_from_config(cfg, carbon_mode="quotidien", carbon_heure_h=13.0)
    ac = _carbone(quot)
    assert len(ac) == 6
    for j, a in enumerate(ac):
        # La simulation commence à 6 h : 13 h tombe 7 h après le début de chaque jour simulé.
        assert a["t_d"] == pytest.approx(j + 7 / 24, abs=0.02)
        assert a["mode"] == "quotidien"
    # Même logique de dose (TAN excrété × ratio) : total proche du dosage continu.
    total_q = sum(a["amount_gCOD"] for a in ac)
    total_c = sum(a["amount_gCOD"] for a in _carbone(cont))
    assert total_q == pytest.approx(total_c, rel=0.2)


def test_continu_garde_le_comportement_historique(cfg):
    a = run_from_config(cfg, carbon_mode="continu")
    b = run_from_config(cfg, carbon_mode="continu", carbon_heure_h=5.0, carbon_tan_seuil=4.0)
    assert len(_carbone(a)) == len(_carbone(b)) > 6       # une ligne par pas d'enregistrement
    assert a.y[-1, S.TAN] == pytest.approx(b.y[-1, S.TAN], rel=1e-9)   # arrondi flottant


def test_tan_rien_sous_le_seuil(cfg):
    res = run_from_config(cfg, carbon_mode="tan", carbon_tan_seuil=4.0)
    assert _carbone(res) == []


def test_tan_apport_dose_sur_le_tan_present(cfg):
    # Sans pilote : son frein (MES au-dessus de la cible) réduirait la dose.
    c = replace(cfg, init={**cfg.init, S.TAN: 6.0}, pilot=replace(cfg.pilot, enabled=False))
    res = run_from_config(c, carbon_mode="tan", carbon_heure_h=6.0, carbon_tan_seuil=2.0)
    ac = _carbone(res)
    assert ac, "un TAN de 6 mg/L doit déclencher un apport"
    a = ac[0]
    assert a["mode"] == "tan" and a["tan_mg_l"] > 2.0
    src = carbon_source(c.bio.carbon_source)
    attendu = c.bio.carbon_ratio * a["tan_mg_l"] * c.volume_m3     # g DCO, O2 suffisant
    assert a["amount_gCOD"] == pytest.approx(attendu, rel=0.05)
    assert a["amount_product_g"] == pytest.approx(a["amount_gCOD"] / src.g_cod_per_g)
    # Chaque apport suit un contrôle où le TAN dépassait le seuil, au plus un par jour.
    assert all(x["tan_mg_l"] > 2.0 for x in ac)
    assert len({int(x["t_d"]) for x in ac}) == len(ac)


def test_mode_inconnu_refuse(cfg):
    with pytest.raises(ValueError, match="carbon_mode"):
        run_from_config(cfg, carbon_mode="hebdo")


def test_yaml_carbon_dosing(tmp_path):
    p = tmp_path / "s.yaml"
    p.write_text("duration_d: 1.0\ncarbon_dosing: {mode: tan, heure_h: 7, tan_seuil: 1.5}\n",
                 encoding="utf-8")
    c = load_scenario_v2(p)
    assert (c.carbon_mode, c.carbon_heure_h, c.carbon_tan_seuil) == ("tan", 7.0, 1.5)
    p.write_text("duration_d: 1.0\ncarbon_dosing: {mode: semaine}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="carbon_dosing.mode"):
        load_scenario_v2(p)


def test_choix_du_mode_dans_le_tableau_de_bord(db, monkeypatch):
    from tests.test_acces import _app
    from tests.ui import lancer

    at = _app(db, monkeypatch, "chercheur")
    radio = next(r for r in at.sidebar.radio if r.label == "Apport du carbone")
    assert radio.value == "tan"                     # défaut : carbone au besoin
    next(n for n in at.sidebar.number_input if n.label == "Seuil de TAN (mg N/L)").set_value(1.5)
    at.sidebar.select_slider[0].set_value(10)
    next(t for t in at.sidebar.text_input if t.label == "Nom du nouveau scénario").set_value(
        "Carbone au seuil de TAN")
    lancer(at, bouton="Enregistrer et lancer")
    assert not at.exception, at.exception
    eng = at.session_state["params"]["engine_opts"]
    assert (eng["carbon_mode"], eng["carbon_tan_seuil"], eng["carbon_heure_h"]) == ("tan", 1.5, 13.0)


def test_defaut_carbone_au_besoin():
    """Défaut : carbone seulement si le TAN dépasse le seuil (bassin mûr, SRAC 4503)."""
    assert ScenarioConfig().carbon_mode == "tan"


@pytest.mark.parametrize("heure", [0.0, 5.0, 8.0, 23.0])
def test_apport_a_l_heure_du_modele(cfg, heure):
    """L'heure demandée est celle de l'horloge qui règle la lumière et la température."""
    res = run_from_config(replace(cfg, duration_d=2.0), carbon_mode="quotidien",
                          carbon_heure_h=heure)
    ac = _carbone(res)
    assert len(ac) == 2
    for a in ac:
        ecart = ((6.0 + 24.0 * a["t_d"]) % 24.0 - heure + 12.0) % 24.0 - 12.0
        assert abs(ecart) < 0.5


def test_tan_le_pilote_freine_le_carbone(cfg):
    """MES au-dessus de la cible : même en mode « tan », le pilote réduit la dose."""
    c = replace(cfg, duration_d=1.0, purge_tss_cible=None, init={**cfg.init, S.TAN: 6.0})
    kw = dict(carbon_mode="tan", carbon_heure_h=7.0, carbon_tan_seuil=2.0)
    libre = _carbone(run_from_config(replace(c, pilot=replace(c.pilot, enabled=False)), **kw))[0]
    bas = replace(c, pilot=replace(c.pilot, tss_cible=470.0))
    frein = _carbone(run_from_config(bas, **kw))[0]
    dose = lambda a: a["amount_gCOD"] / a["tan_mg_l"]          # noqa: E731
    assert 0.0 < dose(frein) < 0.95 * dose(libre)
