"""Comptes, rôles et journal (étape 1 de l'interface)."""

from __future__ import annotations

from pathlib import Path

import pytest

from bftsim3 import store

APP = str(Path(__file__).resolve().parents[1] / "bftsim3" / "dashboard_advanced.py")


@pytest.fixture()
def db(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("BFTSIM_DB", str(path))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    return path


def test_comptes_roles_et_journal(db, monkeypatch):
    assert store.role_de("a@ferme.org") is None
    store.enregistrer_utilisateur(" A@Ferme.org ", "operateur", nom="Ali", par="chef@ferme.org")
    assert store.role_de("a@ferme.org") == "operateur"
    store.enregistrer_utilisateur("a@ferme.org", "chercheur")
    assert store.role_de("A@FERME.ORG") == "chercheur"
    store.enregistrer_utilisateur("a@ferme.org", "chercheur", actif=False)
    assert store.role_de("a@ferme.org") is None          # désactivé = pas d'accès
    with pytest.raises(ValueError):
        store.enregistrer_utilisateur("a@ferme.org", "patron")
    with pytest.raises(ValueError):
        store.enregistrer_utilisateur("sans-arobase", "admin")
    assert store.supprimer_utilisateur("a@ferme.org")
    assert store.utilisateurs() == []

    monkeypatch.setenv("BFTSIM_ADMINS", "chef@ferme.org, Autre@ferme.org")
    assert store.role_de("autre@ferme.org") == "admin"

    store.journaliser("chef@ferme.org", "simulation", "180 j")
    store.journaliser("chef@ferme.org", "connexion")
    j = store.lire_journal()
    assert [r["action"] for r in j] == ["connexion", "simulation"]


def test_droits_croissants():
    op, ch, ad = (store.DROITS[r] for r in store.ROLES)
    assert op < ch < ad
    assert "reglages_experts" not in op and "administrer" not in ch


def _app(db, monkeypatch, role):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("BFTSIM_ROLE_LOCAL", role)
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    return at


def _expanders(at):
    return {e.label for e in at.sidebar.expander}


def test_operateur_ne_voit_que_la_conduite(db, monkeypatch):
    at = _app(db, monkeypatch, "operateur")
    labels = _expanders(at)
    assert "Conduite" in labels
    assert not labels & {"Expert", "Système, aliment, économie", "Eau, sel, PO₄, sédiment, pannes"}
    assert not [b for b in at.sidebar.button if "Enregistrer" in b.label]

    at.sidebar.select_slider[0].set_value(10)
    at.sidebar.button[0].click()            # « Lancer la simulation »
    at.run()
    assert not at.exception, at.exception
    j = [r for r in store.lire_journal() if r["action"] == "simulation"]
    assert j and "10 j" in j[0]["detail"]
    assert store.lire_journal()[0]["action"] == "résultat enregistré"


def test_chercheur_voit_tous_les_reglages(db, monkeypatch):
    at = _app(db, monkeypatch, "chercheur")
    assert {"Conduite", "Expert"} <= _expanders(at)
    assert [b for b in at.sidebar.button if "Enregistrer" in b.label]


def test_connexion_configuree_exige_un_compte(db):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=60)
    at.secrets["auth"] = {"redirect_uri": "http://localhost:8501/oauth2callback",
                          "cookie_secret": "test", "client_id": "x", "client_secret": "y",
                          "server_metadata_url": "https://example.invalid/.well-known/x"}
    at.run()
    assert not at.exception, at.exception
    assert [b for b in at.button if b.label == "Se connecter"]
    assert not at.sidebar.expander                     # aucun réglage avant connexion
