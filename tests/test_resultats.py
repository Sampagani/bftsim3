"""Résultats de simulation enregistrés : à l'identique, sans doublon, rouverts et comparés."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from bftsim3 import resultats as sims
from bftsim3 import store
from tests.test_acces import APP
from tests.ui import lancer, scenario_court


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "r.db"))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    return tmp_path


@pytest.fixture(scope="module")
def deux_runs():
    import bftsim3.dashboard_advanced as d
    out = []
    for n in (3000.0, 5000.0):
        base = d._base_config(d.DEFAULT_YAML)
        dv = d._widget_defaults(base, None)
        dv.update(duration=10, precision="Rapide", n_fish=n)
        p = d._build_params(dv, d.DEFAULT_YAML, base)
        data, cfgp = d._simulate(p, d.DEFAULT_YAML)
        out.append((p, data, cfgp))
    return out


def _egal(a, b):
    if isinstance(a, dict):
        assert set(a) == set(b)
        for k in a:
            _egal(a[k], b[k])
    elif isinstance(a, pd.DataFrame):
        pd.testing.assert_frame_equal(a, b)
    elif isinstance(a, pd.Series):
        np.testing.assert_array_equal(a.to_numpy(), b.to_numpy())
    elif isinstance(a, np.ndarray):
        np.testing.assert_array_equal(a, b)
    elif isinstance(a, (list, tuple)):
        assert len(a) == len(b)
        for x, y in zip(a, b):
            _egal(x, y)
    elif isinstance(a, float) and a != a:
        assert b != b
    else:
        assert a == b


def test_enregistrer_relire_a_l_identique(db, deux_runs):
    p, data, cfgp = deux_runs[0]
    sid, nouvelle = sims.enregistrer(data, cfgp, p, nom="Essai · 10 j", par="a@x.org")
    assert nouvelle
    assert sims.enregistrer(data, cfgp, p, nom="autre", par="a@x.org") == (sid, False)
    autre, nouvelle = sims.enregistrer(data, cfgp, p, nom="autre", par="b@x.org")
    assert nouvelle and autre != sid                 # chacun garde la sienne (cloisonnement)
    assert sims.chercher(p, par="a@x.org") == sid
    assert sims.chercher(p, par="inconnu@x.org") is None        # chacun les siens
    assert sims.chercher(p, par="inconnu@x.org", tous=True) is not None
    d2, c2, fiche = sims.charger(sid)
    _egal(data, d2)
    _egal(cfgp, c2)
    assert fiche["nom"] == "Essai · 10 j" and fiche["indicateurs"]["w_final"] > 10
    assert fiche["params"]["top"]["n_fish"] == 3000.0


def test_charger_lit_tout_en_une_fois(db, deux_runs, monkeypatch):
    p, data, cfgp = deux_runs[0]
    sid, _ = sims.enregistrer(data, cfgp, p, nom="S", par="a@x.org")
    attendu = sims.lire(sid)
    monkeypatch.setattr(sims, "lire", lambda *a, **k: None)      # supprimé entre-temps
    assert sims.charger(sid)[2] == attendu


def test_colonne_de_texte_relue():
    df = pd.DataFrame({"t": [0.0, 1.0], "note": ["purge", "panne"]})
    d2, _ = sims._deserialiser(*sims._serialiser({"frame": df}, {}))
    assert d2["frame"]["t"].tolist() == [0.0, 1.0]
    assert d2["frame"]["note"].tolist() == ["purge", "panne"]


def test_lister_renommer_supprimer(db, deux_runs):
    ids = [sims.enregistrer(d, c, p, nom=f"S{i}", par=f"u{i}@x.org")[0]
           for i, (p, d, c) in enumerate(deux_runs)]
    assert [r["id"] for r in sims.lister()] == ids[::-1]               # plus récent d'abord
    assert [r["nom"] for r in sims.lister(par="u0@x.org")] == ["S0"]
    assert sims.renommer(ids[0], "  Densité   basse ", "note")
    assert sims.lire(ids[0])["nom"] == "Densité basse" and sims.lire(ids[0])["note"] == "note"
    with pytest.raises(ValueError):
        sims.renommer(ids[0], "  ")
    assert sims.supprimer(ids[1]) and sims.charger(ids[1]) is None
    assert sims.taille_totale() > 0


def test_ancien_modele_garde_ses_resultats(db, deux_runs, monkeypatch):
    from bftsim3 import fiches
    p, data, cfgp = deux_runs[0]
    sid, _ = sims.enregistrer(data, cfgp, p, nom="v1")
    monkeypatch.setattr(fiches, "empreinte_modele", lambda: "autre-modele")
    sid2, nouvelle = sims.enregistrer(data, cfgp, p, nom="v2")      # nouveau modèle : nouveau
    assert nouvelle and sid2 != sid
    assert sims.lire(sid)["empreinte_modele"] != "autre-modele"


def test_simulation_enregistree_automatiquement(db, monkeypatch):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("BFTSIM_ROLE_LOCAL", "chercheur")
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    scenario_court(at)
    lancer(at)
    assert not at.exception, at.exception
    liste = sims.lister()
    assert len(liste) == 1 and liste[0]["duree_d"] == 10 and liste[0]["cree_par"] == "local"
    assert any("Résultat enregistré" in c.value for c in at.caption)
    at.run()                                                     # relance : pas de doublon
    assert len(sims.lister()) == 1
    assert store.lire_journal()[0]["action"] in ("résultat enregistré", "simulation")


def test_page_resultats(db, deux_runs):
    from streamlit.testing.v1 import AppTest
    for i, (p, d, c) in enumerate(deux_runs):
        sims.enregistrer(d, c, p, nom=f"S{i}", par="ch@x.org")

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("ch@x.org", "chercheur")
        dash._resultats_page()

    at = AppTest.from_function(page, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    assert len(at.dataframe[0].value) == 2


def test_supprimer_dit_que_le_scenario_reste(db, deux_runs):
    """Point 89 : la fenêtre de suppression dit que le scénario reste dans « Comparer »."""
    from streamlit.testing.v1 import AppTest
    p, d, c = deux_runs[0]
    sims.enregistrer(d, c, p, nom="S0", par="ch@x.org")

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("ch@x.org", "chercheur")
        dash._resultats_page()
    import bftsim3.dashboard_advanced as dash
    vrai = dash.st.dataframe

    class _Choix:
        class selection:
            rows = [0]
    dash.st.dataframe = lambda *a, **k: _Choix() if k.get("on_select") else vrai(*a, **k)
    try:
        at = AppTest.from_function(page, default_timeout=120).run()
    finally:
        dash.st.dataframe = vrai
    assert not at.exception, at.exception
    assert any("reste enregistré" in x.value for x in at.caption)
