"""Aliments et programme par tranche de poids (phase B du plan prix et aliments)."""

from __future__ import annotations

import warnings
from pathlib import Path

import pytest

from bftsim3 import aliments as al
from bftsim3 import store
from tests.ui import lancer, scenario_court

APP = str(Path(__file__).resolve().parents[1] / "bftsim3" / "dashboard_advanced.py")


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "a.db"))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    warnings.simplefilter("ignore")
    return tmp_path


def _dv(d, base, duree=30):
    dv = d._widget_defaults(base, None)
    dv.update(duration=duree, precision="Rapide")
    return dv


def test_controles_et_energie():
    ex = al.exemples(1.2)
    assert [round(al.energie_digestible(a), 1) for a in ex] == [14.7, 14.1, 13.4, 12.9]
    assert all(a["prix"] == 1.2 and a["exemple"] and al.est_exemple(a) for a in ex)
    assert not al.est_exemple({**ex[0], "cp": 0.41})
    assert all(not al.controler(a) for a in ex)
    assert al.energie_digestible({**ex[1], "DE": 15.0}) == 15.0
    trop = {**ex[0], "nom": "X", "cp": 0.60, "fat": 0.30}
    assert any("dépassent 100 %" in e for e in al.controler(trop))
    assert al.controler({**ex[0], "nom": al.DEFAUT})
    assert al.controler({**ex[0], "DE": 40.0})

    noms = [a["nom"] for a in ex]
    bon = [{"jusqu_a_g": 30.0, "aliment": noms[0]}, {"jusqu_a_g": None, "aliment": al.DEFAUT}]
    assert not al.controler_programme(bon, noms)
    assert al.controler_programme([{"jusqu_a_g": 30.0, "aliment": al.DEFAUT}], noms)  # pas ouverte
    assert al.controler_programme([{"jusqu_a_g": 50.0, "aliment": al.DEFAUT},
                                   {"jusqu_a_g": 20.0, "aliment": al.DEFAUT},
                                   {"jusqu_a_g": None, "aliment": al.DEFAUT}], noms)
    assert al.controler_programme([{"jusqu_a_g": None, "aliment": "Inconnu"}], noms)
    assert al.vers_moteur(list(al.PROGRAMME_DEFAUT), {}, 1.0) == ()


def test_tranches_par_defaut_donnent_le_calcul_sans_programme(db):
    import bftsim3.dashboard_advanced as d
    base = d._base_config(d.DEFAULT_YAML)
    dv = _dv(d, base)
    sans, _ = d._simulate(d._build_params(dv, d.DEFAULT_YAML, base), d.DEFAULT_YAML)
    dv["programme"] = [{"jusqu_a_g": 20.0, "aliment": al.DEFAUT},
                       {"jusqu_a_g": None, "aliment": al.DEFAUT}]
    dv["catalogue"] = {}
    p = d._build_params(dv, d.DEFAULT_YAML, base)
    assert "aliments" in p
    avec, _ = d._simulate(p, d.DEFAULT_YAML)
    assert avec["stats"]["w_mean_g"] == pytest.approx(sans["stats"]["w_mean_g"], rel=1e-9)
    assert avec["eco"]["total_cost"] == pytest.approx(sans["eco"]["total_cost"], rel=1e-9)
    assert set(avec["eco"]["inputs"]["feed_by_product"]) == {al.DEFAUT}


def test_programme_a_l_ecran_egal_au_fichier(db, tmp_path):
    import bftsim3.dashboard_advanced as d
    (tmp_path / "a.yaml").write_text("n_fish: 2000\n", encoding="utf-8")
    (tmp_path / "b.yaml").write_text(
        "n_fish: 2000\nfeeds:\n"
        "  - {name: D40, cp: 0.40, DE: 14.67, P: 0.012, f_ash: 0.10, fat: 0.08, fiber: 0.04,"
        " moisture: 0.10, price_per_kg: 1.5, w_max_g: 30}\n"
        "  - {name: F28, cp: 0.28, DE: 12.87, P: 0.009, f_ash: 0.09, fat: 0.05, fiber: 0.06,"
        " moisture: 0.10, price_per_kg: 1.1}\n", encoding="utf-8")
    ya, yb = str(tmp_path / "a.yaml"), str(tmp_path / "b.yaml")
    base_b = d._base_config(yb)
    fichier, _ = d._simulate(d._build_params(_dv(d, base_b), yb, base_b), yb)

    base_a = d._base_config(ya)
    dv = _dv(d, base_a)
    prog, cat = al.depuis_moteur(base_b.fish.feeds)          # même programme, saisi à l'écran
    dv["programme"], dv["catalogue"] = prog, {a["nom"]: a for a in cat}
    ecran, _ = d._simulate(d._build_params(dv, ya, base_a), ya)
    for k in ("w_mean_g", "biomass_kg", "feed_kg", "fcr_eaten"):
        assert ecran["stats"][k] == pytest.approx(fichier["stats"][k], rel=1e-9), k
    assert ecran["eco"]["costs"] == pytest.approx(fichier["eco"]["costs"], rel=1e-9)
    assert set(ecran["eco"]["inputs"]["feed_by_product"]) == {"D40", "F28"}
    colonnes = d._csv_columns(ecran)                          # export : aliment de chaque instant
    assert colonnes["Aliment"][0] == "D40" and colonnes["Aliment"][-1] == "F28"
    rapport = d._md_bytes(ecran, _)
    assert "Coût D40" in rapport and "Coût F28" in rapport


def test_facteur_proteine_agit_sur_le_programme(db):
    """« Échelle protéines » : même calcul qu'avec des aliments saisis à 85 % de leur protéine."""
    import math

    import bftsim3.dashboard_advanced as d
    base = d._base_config(d.DEFAULT_YAML)

    def run(facteur, aliments):
        dv = _dv(d, base)
        dv.update(cp_scale=facteur, programme=[dict(t) for t in al.PROGRAMME_FAO],
                  catalogue={a["nom"]: a for a in aliments})
        return d._simulate(d._build_params(dv, d.DEFAULT_YAML, base), d.DEFAULT_YAML)[0]["stats"]

    ex = al.exemples(1.2)
    entier, facteur = run(1.0, ex), run(0.85, ex)
    saisi = run(1.0, [{**a, "cp": 0.85 * a["cp"]} for a in ex])
    assert facteur["w_mean_g"] < entier["w_mean_g"]
    for k in ("w_mean_g", "feed_kg", "fcr_eaten", "survival_pct"):
        assert facteur[k] == pytest.approx(saisi[k], rel=1e-6), k

    spec = al.vers_moteur([{"jusqu_a_g": None, "aliment": "Finition 28 %"}],
                          {a["nom"]: {**a, "DE": 13.5} for a in ex}, 1.0)[0]
    assert spec.proteine_a_l_echelle(1.0) is spec
    bas = spec.proteine_a_l_echelle(0.85)
    assert bas.cp == pytest.approx(0.238) and bas.price_per_kg == spec.price_per_kg
    assert bas.cp + bas.carb_g_g() == pytest.approx(spec.cp + spec.carb_g_g())
    assert bas.DE < 13.5 and math.isinf(bas.w_max_g)          # énergie de l'étiquette ajustée


def test_aliments_par_compte(db):
    ex = al.exemples(1.0)
    store.enregistrer_aliments("a@f.org", aliments=[{**ex[0], "prix": 2.0}])
    store.enregistrer_aliments("a@f.org", programme=[{"jusqu_a_g": None, "aliment": al.DEFAUT}])
    a = store.aliments_de("A@f.org")
    assert a["aliments"][0]["prix"] == 2.0 and a["programme"][0]["aliment"] == al.DEFAUT
    assert store.aliments_de("b@f.org") == {"aliments": [], "programme": []}


def test_programmes_nommes(db):
    un = [{"jusqu_a_g": 50.0, "aliment": "Alevin 40 %"}, {"jusqu_a_g": None, "aliment": al.DEFAUT}]
    store.enregistrer_programme("a@f.org", "Été", un)
    store.enregistrer_programme("a@f.org", "Autre", [dict(t) for t in al.PROGRAMME_DEFAUT])
    store.enregistrer_programme("A@f.org", "ÉTÉ", un)                    # remplace « Été »
    miens = store.programmes_de("a@f.org")
    assert list(miens) == ["Autre", "ÉTÉ"] and miens["ÉTÉ"] == un
    assert store.programmes_de("b@f.org") == {}

    proposes = al.programmes_proposes(miens)
    assert [p["nom"] for p in proposes if not p["a_moi"]] == list(al.PROGRAMMES_FOURNIS)
    assert al.nom_du_programme(un, proposes) == "ÉTÉ"
    assert al.nom_du_programme(al.PROGRAMME_DEFAUT, proposes, "Autre") == "Autre"
    assert al.nom_du_programme(al.PROGRAMME_DEFAUT, proposes) == "Aliment du modèle"
    assert al.nom_du_programme(un[1:] + un[:1], proposes) == al.PERSONNALISE
    assert al.controler_nom_programme("fao (4 tranches)") and al.controler_nom_programme("")
    assert not al.controler_nom_programme("Mon fournisseur")

    assert store.supprimer_programme("a@f.org", "ÉTÉ")
    assert not store.supprimer_programme("a@f.org", "ÉTÉ")


def test_choix_du_programme_a_l_ecran(db, monkeypatch):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("BFTSIM_ROLE_LOCAL", "operateur")
    store.enregistrer_programme("local", "Un seul", [{"jusqu_a_g": None, "aliment": "Finition 28 %"}])
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    assert not at.exception, at.exception

    def liste():
        return next(s for s in at.sidebar.selectbox if s.label == "Programme")
    assert liste().value == "FAO (4 tranches)" and "Un seul" in liste().options
    liste().set_value("Un seul")
    at.run()
    assert not at.exception, at.exception
    assert liste().value == "Un seul"
    tableau = next(m.value for m in at.sidebar.markdown if "| Poids |" in m.value)
    assert "Finition 28" in tableau and "Alevin" not in tableau


def test_ecran_aliments(db, monkeypatch):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("BFTSIM_ROLE_LOCAL", "operateur")
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    boutons = {b.label for b in at.sidebar.button}
    assert {"Modifier ou créer", "Mes aliments"} <= boutons                  # aussi pour l'opérateur
    # Rien d'enregistré : programme FAO par défaut, en tableau.
    tableau = next(m.value for m in at.sidebar.markdown if "| Poids |" in m.value)
    nb = "\u00a0"
    assert all(x in tableau for x in (f"≤{nb}10{nb}g", f"Alevin 40{nb}%", f"10\u2060–\u206025{nb}g",
                                      f"25\u2060–\u2060100{nb}g", f">{nb}100{nb}g", f"Finition 28{nb}%"))
    assert any("classes de poids et protéines repères de la FAO" in c.value
               for c in at.sidebar.caption)

    # Programme valable : 3 tranches, coût détaillé par aliment.
    store.enregistrer_aliments("local", programme=[
        {"jusqu_a_g": 30.0, "aliment": "Alevin 40 %"},
        {"jusqu_a_g": 120.0, "aliment": al.DEFAUT},
        {"jusqu_a_g": None, "aliment": "Finition 28 %"}])
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    scenario_court(at, duree=30)
    lancer(at)
    assert not at.exception, at.exception
    p = at.session_state["params"]
    assert p["aliments"]["programme"][0]["aliment"] == "Alevin 40 %"
    assert set(p["aliments"]["catalogue"]) == {"Alevin 40 %",
                                               "Finition 28 %"}


def test_energie_montree_mais_gardee_calculee():
    """Le tableau montre l'énergie calculée au lieu de « None », sans la figer à l'enregistrement."""
    from bftsim3 import dashboard_advanced as dash

    ex = al.exemples(1.15)
    df = dash._aliments_vers_tableau(ex)
    assert df["Énergie digestible (MJ/kg)"].notna().all()
    retour = dash._tableau_vers_aliments(df)
    assert all(a["DE"] is None and a["exemple"] for a in retour)
    df.loc[0, "Énergie digestible (MJ/kg)"] = 15.5                  # valeur de l'étiquette
    assert dash._tableau_vers_aliments(df)[0]["DE"] == 15.5


def test_changement_de_composition_signale(db, tmp_path, monkeypatch):
    import bftsim3.dashboard_advanced as d
    ex = al.exemples(1.2)
    assert not al.compositions_changees(ex, [{**a, "prix": 9.0} for a in ex])       # prix seul
    assert not al.compositions_changees(ex, ex + [{**ex[0], "nom": "Nouveau", "cp": 0.2}])
    assert al.compositions_changees(ex, [{**ex[0], "cp": 0.34}, *ex[1:]]) == ["Alevin 40 %"]
    # Le tableau de l'écran, non modifié, ne signale rien.
    assert not al.compositions_changees(ex, d._tableau_vers_aliments(d._aliments_vers_tableau(ex)))

    base = d._base_config(d.DEFAULT_YAML)
    dv = _dv(d, base)
    sans = d._build_params(dv, d.DEFAULT_YAML, base)
    dv.update(programme=[dict(t) for t in al.PROGRAMME_FAO], catalogue={a["nom"]: a for a in ex})
    avec = d._build_params(dv, d.DEFAULT_YAML, base)
    contenu = {"Avec": avec, "Sans": sans}
    monkeypatch.setattr(d, "list_scenarios", lambda *a: list(contenu))
    monkeypatch.setattr(d, "load_scenario", lambda n, *a: contenu[n])
    assert d._scenarios_avec_aliment(["Alevin 40 %"]) == ["Avec"]
    assert d._scenario_existant(" avec ") == "Avec" and d._scenario_existant("Autre") is None
    assert d._scenario_existant("") is None


def test_ration_sous_le_plancher_signalee():
    import bftsim3.dashboard_advanced as d
    v = {"pilot_on": True, "ration": 0.60, "ff_min": 0.65}
    assert "0,60" in d._alerte_ration(v) and "0,65" in d._alerte_ration(v)
    assert not d._alerte_ration({**v, "ration": 0.65})
    assert not d._alerte_ration({**v, "pilot_on": False})


def test_nom_deja_pris_demande_confirmation(db, monkeypatch):
    from streamlit.testing.v1 import AppTest

    import bftsim3.dashboard_advanced as d
    monkeypatch.setenv("BFTSIM_ROLE_LOCAL", "chercheur")
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    nom = "Test nom pris"
    fichier = store.dossier_scenarios() / f"{nom}.yaml"
    try:
        scenario_court(at, nom)
        avant = fichier.read_bytes()
        next(s for s in at.sidebar.selectbox if s.label == "Scénario").set_value(d.DEFAULT_SCENARIO)
        at.run()

        def enregistrer():
            next(t for t in at.sidebar.text_input
                 if t.label == "Nom du nouveau scénario").set_value(nom.upper())
            next(b for b in at.sidebar.button if b.label == "Enregistrer et lancer").click()
            at.run()
            assert not at.exception, at.exception
            return [b for b in at.button if b.label == "Lancer avec ces prix"]

        assert not enregistrer()                           # refusé : rien n'est écrasé
        assert any("existe déjà" in e.value for e in at.sidebar.error)
        assert fichier.read_bytes() == avant
        next(c for c in at.sidebar.checkbox if c.label.startswith("Remplacer un autre")).check()
        assert enregistrer()                               # accepté : la fenêtre des prix s'ouvre
    finally:
        fichier.unlink(missing_ok=True)
