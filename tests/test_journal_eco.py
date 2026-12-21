"""Phase D : journal de calcul économique."""

from __future__ import annotations

import pytest

from bftsim3 import journal_eco, store
from tests.test_acces import _app
from tests.ui import lancer, regler_prix


def test_deux_calculs_deux_prix_deux_lignes(db, monkeypatch):
    at = _app(db, monkeypatch, "operateur")
    regler_prix(at, monnaie="TND")
    at.sidebar.select_slider[0].set_value(10)
    lancer(at)
    assert not at.exception, at.exception
    at.run()                                         # un nouvel affichage n'ajoute rien
    assert len(journal_eco.lire("local")) == 1

    regler_prix(at, Poisson_vendu=9.0)
    lancer(at)
    assert not at.exception, at.exception
    deux, un = journal_eco.lire("local")             # le plus récent d'abord
    assert deux["prix"]["Poisson vendu"] == 9.0 and un["prix"]["Poisson vendu"] == 2.8
    assert deux["monnaie"] == un["monnaie"] == "TND"
    assert deux["chiffre_affaires"] > un["chiffre_affaires"]
    assert deux["marge"] - un["marge"] == pytest.approx(
        deux["chiffre_affaires"] - un["chiffre_affaires"], rel=1e-9)
    assert deux["couts"] == pytest.approx(un["couts"], rel=1e-9)   # seul le prix de vente change
    # Programme FAO par défaut : 4 tranches, au prix « Aliment » du compte.
    assert [t["aliment"] for t in un["programme"]] == [
        "Alevin 40 %", "Juvénile 35 %", "Grossissement 30 %", "Finition 28 %"]
    assert un["duree_d"] == 10

    t = journal_eco.tableau([deux, un])
    assert t[0]["Prix Poisson vendu"] == 9.0 and t[1]["Prix Poisson vendu"] == 2.8
    assert {"Coût Aliment : Juvénile 35 %", "Coût Électricité", "Marge", "Monnaie"} <= set(t[0])


def test_page_chacun_ses_calculs(db, monkeypatch):
    from streamlit.testing.v1 import AppTest

    autre = {"duration_d": 5.0}
    journal_eco.ajouter("autre@ferme.org", "simulation", "X", {"meta": autre, "eco": {}},
                        {}, {})

    def page(role):
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("moi@ferme.org", role)
        dash._journal_eco_page()

    journal_eco.ajouter("moi@ferme.org", "simulation", "Mien", {"meta": autre, "eco": {}},
                        {}, {"monnaie": "EUR"})
    at = AppTest.from_function(page, args=("operateur",), default_timeout=60)
    at.run()
    assert not at.exception, at.exception
    assert list(at.dataframe[0].value["Nom"]) == ["Mien"]
    at = AppTest.from_function(page, args=("admin",), default_timeout=60)
    at.run()
    assert sorted(at.dataframe[0].value["Nom"]) == ["Mien", "X"]
    assert any("même monnaie" in w.value for w in at.warning)
    assert store.connexion  # le journal est dans la base, donc dans les sauvegardes
