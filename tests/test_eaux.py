"""Eau claire : défauts 1 à 5 de l'audit, analyse « Mon eau », choix dans la fiche du bassin."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pytest

from bftsim3 import dashboard_advanced as d
from bftsim3 import comparaison as cmp
from bftsim3 import eaux, ferme, journal_eco, store
from bftsim3.chemistry import MOLAR_MASS_P, dic_depuis_alcalinite, speciate_newton
from bftsim3.economics import compute_economics, run_from_config
from bftsim3.engine import eau_ajoutee, run_v2
from bftsim3.env import EnvParams
from bftsim3.scenario import EcoParams, ScenarioConfig
from bftsim3.states import S

APP = str(Path(__file__).resolve().parents[1] / "bftsim3" / "dashboard_advanced.py")
FORAGE = {"nom": "Forage", "alcalinite": 250.0, "ph": 7.5, "chlorure": 400.0, "salinite": 1.5,
          "ammonium": None, "nitrite": None, "nitrate": 44.3, "phosphate": None, "sulfate": 300.0,
          "durete": 600.0, "fer": 0.2}


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "e.db"))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    return tmp_path


# --------------------------------------------------------------------------- moteur
@pytest.mark.parametrize("ph", [6.5, 7.5, 8.3])
@pytest.mark.parametrize("sel,po4", [(0.0, 0.0), (3.0, 5.0)])
def test_carbone_redonne_le_ph(ph, sel, po4):
    dic = dic_depuis_alcalinite(4.0, ph, 25.0, sel, po4)
    assert speciate_newton(4.0, dic, 25.0, sel, po4).ph == pytest.approx(ph, abs=1e-6)


def test_eau_neuve_complete():
    """Défauts 1 et 2 : carbone cohérent, et rien ne tombe à zéro si l'eau est donnée en partie."""
    assert eau_ajoutee(None)[S.DIC] == pytest.approx(24.0)                    # 12 g C par éq
    mk = eau_ajoutee({S.NO3: 8.0})
    assert (mk[S.ALK], mk[S.O2], mk[S.NO3]) == (2.0, 7.0, 8.0) and mk[S.DIC] == pytest.approx(24.0)
    assert eau_ajoutee({S.ALK: 5.0})[S.DIC] == pytest.approx(60.0)
    assert eau_ajoutee({S.ALK: 5.0, S.DIC: 70.0})[S.DIC] == 70.0              # donné : gardé


def test_alcalinite_de_depart_seule():
    """Défaut 3 : le carbone de départ suit l'alcalinité donnée."""
    y0 = run_v2(duration_d=1 / 24, record_min=60.0, n_fish=0, init={S.ALK: 1.0, S.PO4: 0.0}).y[0]
    assert y0[S.DIC] == pytest.approx(12.0)
    y0 = run_v2(duration_d=1 / 24, record_min=60.0, n_fish=0).y[0]
    assert (y0[S.ALK], y0[S.DIC]) == (4.0, 48.0)                               # défaut inchangé


def test_evaporation_remplacee_par_l_eau_neuve():
    def fin(mk, **env):
        return run_v2(duration_d=2.0, n_fish=0, floc_seed_on=False, makeup=mk,
                      purge_tss_cible=None, env_params=EnvParams(evap_rate_d=0.1, **env)).y[-1]
    sale = fin({S.SAL: 1000.0, S.SO4: 50.0})
    # Évaporation : l'eau part sans ses sels, 10 % du volume par jour revient avec 1000 g/m³.
    assert sale[S.SAL] == pytest.approx(200.0, rel=1e-3)
    assert fin({S.SAL: 1000.0}, makeup_o2=7.0)[S.SAL] == pytest.approx(0.0, abs=1e-9)  # exprès


def test_azote_sans_diazote_et_premier_remplissage():
    """Défauts 4 et 5."""
    base = d._base_config(d.DEFAULT_YAML)
    dv = d._widget_defaults(base, None)
    dv.update(duration=10, precision="Rapide")
    data = d._simulate(d._build_params(dv, d.DEFAULT_YAML, base), d.DEFAULT_YAML)[0]
    s = data["states"]
    assert np.allclose(data["tn"], s["TAN"] + s["NO2"] + s["NO3"] + s["UREA"])

    cfg = ScenarioConfig(duration_d=2.0, volume_m3=80.0, eco=EcoParams(water_per_m3=0.5))
    res = run_from_config(cfg)
    avec, sans = compute_economics(res, cfg), compute_economics(res, cfg, premier_remplissage=False)
    assert avec["costs"]["water_fill"] == pytest.approx(40.0) and "water_fill" not in sans["costs"]
    assert sans["net_margin"] - avec["net_margin"] == pytest.approx(40.0)
    assert avec["inputs"]["water_m3"] == sans["inputs"]["water_m3"]    # le remplissage est à part
    assert "water_fill" in journal_eco.POSTES


# --------------------------------------------------------------------------- analyse
def test_controles_de_l_analyse():
    assert not eaux.controler(FORAGE)
    assert not eaux.controler({"nom": "A", "alcalinite": 0.0})
    for faux, mot in (({"nom": ""}, "nom"), ({"alcalinite": 1200.0}, "Alcalinité"),
                      ({"ph": 75}, "pH"), ({"chlorure": 2000.0}, "salinité"),
                      ({"nom": eaux.NON_ANALYSEE}, "réservé"), ({"fer": "x"}, "Fer")):
        assert any(mot in e for e in eaux.controler({**FORAGE, **faux})), faux
    assert "Montez" in eaux.controler_nitrate_vise({**FORAGE, "nitrate": 400.0}, 50.0)
    assert not eaux.controler_nitrate_vise(FORAGE, 50.0) and not eaux.controler_nitrate_vise(None, 50.0)


def test_conversion_vers_le_moteur():
    m = eaux.vers_moteur(FORAGE)
    assert m["NO3"] == pytest.approx(10.0, abs=0.02) and m["SO4"] == pytest.approx(100.1, abs=0.1)
    assert (m["SAL"], m["CL"]) == (1500.0, 400.0) and m["ALK"] == pytest.approx(250 / 50.04)
    assert speciate_newton(m["ALK"], m["DIC"], 25.0, 1.5).ph == pytest.approx(7.5, abs=1e-6)
    assert not {"TAN", "NO2", "PO4"} & set(m)                       # non mesuré : rien d'inventé
    p = eaux.vers_moteur({"nom": "A", "alcalinite": 100.0, "phosphate": 9.4971, "salinite": 2.0})
    assert p["PO4"] == pytest.approx(MOLAR_MASS_P / 10) and p["CL"] == pytest.approx(1100.0)
    assert p["ALK"] == pytest.approx(100 / 50.04 + 0.1)             # titrée -> ALK du modèle
    with pytest.raises(ValueError, match="nom"):
        eaux.vers_moteur({"alcalinite": 100.0})


def test_alcalinite_non_mesuree():
    """Vide : la valeur du moteur, annoncée comme supposée ; 0 reste une vraie mesure."""
    vide = {"nom": "A", "chlorure": 50.0}
    m, defaut = eaux.vers_moteur(vide), eau_ajoutee(None)
    assert not eaux.controler(vide)
    assert (m["ALK"], m["DIC"]) == pytest.approx((defaut[S.ALK], defaut[S.DIC]))
    assert eaux.vers_moteur({"nom": "A", "alcalinite": 0.0})["ALK"] == 0.0
    assert "supposée" in eaux.resume(vide) and "non mesurée" in eaux.avertissements(vide)[0]
    assert "°f" in eaux.avertissements({"nom": "A", "alcalinite": 18.5})[0]


def test_unites_d_alcalinite():
    u = list(eaux.UNITES_ALCALINITE)
    lues = [eaux.alcalinite_mg_caco3(x, k) for x, k in zip((185.0, 18.5, 3.697, 225.58), u)]
    assert lues == pytest.approx([185.0] * 4, abs=0.05)
    assert eaux.alcalinite_mg_caco3(None, u[1]) is None


def test_balance_ionique():
    # 5 + 5 + 10 meq/L de cations ; 5 + 10 + 5 meq/L d'anions.
    juste = {"nom": "A", "alcalinite": 250.2, "calcium": 100.2, "magnesium": 60.76, "sodium": 229.9,
             "chlorure": 354.53, "sulfate": 240.15}
    assert eaux.balance_ionique(juste) == pytest.approx((20.0, 20.0), abs=0.01)
    assert not eaux.avertissements(juste)
    assert "équilibré" in eaux.avertissements({**juste, "sodium": 22.99})[0]
    assert eaux.balance_ionique({**juste, "calcium": None}) is None    # incomplet : pas de contrôle


def test_analyses_par_compte(db):
    store.enregistrer_eau("a@f.org", FORAGE)
    store.enregistrer_eau("a@f.org", {**FORAGE, "nom": "FORAGE", "ph": 7.0})   # même nom : remplace
    assert {n: e["ph"] for n, e in store.eaux_de("a@f.org").items()} == {"FORAGE": 7.0}
    assert store.eaux_de("b@f.org") == {}
    assert store.supprimer_eau("a@f.org", "forage") and not store.supprimer_eau("a@f.org", "forage")


def test_eau_gardee_avec_le_scenario(db, tmp_path):
    base = d._base_config(d.DEFAULT_YAML)
    dv = d._widget_defaults(base, None)
    sans = d._build_params(dv, d.DEFAULT_YAML, base)
    assert "eau" not in sans
    avec = d._build_params({**dv, "eau": FORAGE}, d.DEFAULT_YAML, base)
    d.save_scenario("Avec eau", avec, folder=tmp_path)
    relu = d.load_scenario("Avec eau", folder=tmp_path)
    cfg = d._apply(base, relu)
    assert cfg.makeup[S.CL] == 400.0 and cfg.init[S.CL] == 400.0
    assert cfg.init.get(S.NO3) == base.init.get(S.NO3)               # le reste du départ ne change pas
    # Rouvert puis enregistré sans rien toucher : identique.
    assert d._build_params(d._widget_defaults(cfg, relu), relu["yaml"], cfg)["eau"] == avec["eau"]
    e = cmp.entrees_modifiees([("A", sans), ("B", avec)])
    assert list(e["entrée"]) == ["Eau claire (analyse)"]
    assert e["A"][0] == eaux.NON_ANALYSEE and "Forage" in e["B"][0]


# --------------------------------------------------------------------------- fiche du bassin
def test_eau_dans_la_fiche_du_bassin(db):
    store.enregistrer_eau("r@f.org", FORAGE)
    f = ferme.creer_ferme("Ferme A", par="r@f.org")
    autre = ferme.creer_ferme("Ferme B", par="x@f.org")

    def choix(fid):
        return [k for k, _ in next(c for c in ferme.schema_fiche(fid) if c["cle"] == "eau_analyse")["choix"]]
    assert choix(f) == ["", "Forage"] and choix(autre) == [""]
    entree = {"nom": "B1", "mise_en_eau": date.today().isoformat(), "eau_analyse": "Forage",
              "eau_depart": "neuve", "evaporation_mm": 5}
    with pytest.raises(ValueError, match="Analyse de l'eau"):
        ferme.creer_bassin(autre, entree)
    fiche = ferme.bassin_de_ferme(ferme.creer_bassin(f, entree), f)["fiche"]
    store.supprimer_eau("r@f.org", "Forage")                         # la fiche garde sa copie
    assert fiche["eau"]["chlorure"] == 400.0 and fiche["alcalinite_eau"] == 250.0
    assert any(x["Caractéristique"] == "Chlorure" for x in ferme.fiche_lisible(fiche))

    p = json.loads(json.dumps(ferme.params_depuis_fiche(fiche, "Rapide")))
    cfg = d._apply(d._base_config(p["yaml"]), p)
    assert cfg.makeup[S.CL] == cfg.init[S.CL] == 400.0
    assert cfg.init[S.NO3] == pytest.approx(cfg.makeup[S.NO3]) and "premier_remplissage" not in p["eco_opts"]
    mur = ferme.params_depuis_fiche({**fiche, "eau_depart": "mur"}, "Rapide")
    assert mur["eco_opts"]["premier_remplissage"] is False and "init" not in mur["top"]


def test_fiche_complete_l_analyse(db):
    """Alcalinité et nitrate non mesurés : ceux de la fiche, et non ceux du modèle."""
    store.enregistrer_eau("r@f.org", {"nom": "Puits", "chlorure": 300.0})
    f = ferme.creer_ferme("Ferme A", par="r@f.org")
    b = ferme.creer_bassin(f, {"nom": "B1", "mise_en_eau": date.today().isoformat(),
                               "eau_analyse": "Puits", "alcalinite_eau": 200, "nitrate_eau": 5})
    fiche = ferme.bassin_de_ferme(b, f)["fiche"]
    assert fiche["eau"].get("alcalinite") is None
    assert any("200" in x["Valeur"] and "supposée" in x["Valeur"] for x in ferme.fiche_lisible(fiche))
    p = ferme.params_depuis_fiche(fiche, "Rapide")
    cfg = d._apply(d._base_config(p["yaml"]), p)
    assert cfg.makeup[S.ALK] == pytest.approx(200 / 50.04) and cfg.makeup[S.NO3] == pytest.approx(5.0)


# --------------------------------------------------------------------------- écran
def test_ecran_mon_eau(db, monkeypatch):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("BFTSIM_ROLE_LOCAL", "chercheur")
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    assert not at.exception, at.exception

    def liste():
        return next(s for s in at.sidebar.selectbox if s.label == "Eau claire")
    assert liste().value == eaux.NON_ANALYSEE
    next(b for b in at.sidebar.button if b.label == "Mes analyses d'eau").click()
    at.run()
    next(t for t in at.text_input if t.label == "Nom de cette eau").set_value("Puits")
    next(n for n in at.number_input if n.label.startswith("Alcalinité (TAC)")).set_value(0.0)
    next(b for b in at.button if b.label == "Garder cette eau").click()
    at.run()
    assert any("alcalinité à 0" in e.value for e in at.error) and not store.eaux_de("local")
    next(n for n in at.number_input if n.label.startswith("Alcalinité (TAC)")).set_value(18.0)
    next(s for s in at.selectbox if s.label == "Unité de l'alcalinité").set_value(
        "°f (degré français)")
    next(b for b in at.button if b.label == "Garder cette eau").click()
    at.run()
    assert not at.exception, at.exception
    assert store.eaux_de("local")["Puits"]["alcalinite"] == 180.0 and liste().value == "Puits"
    # Une eau choisie mais pas enregistrée avec le scénario ne se lance pas.
    next(b for b in at.sidebar.button if b.label == "Lancer la simulation").click()
    at.run()
    assert any("non enregistrés" in e.value for e in at.sidebar.error)
