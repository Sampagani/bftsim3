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
    next(b for b in at.sidebar.button if b.label == "Lancer la simulation").click()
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


def test_chaque_compte_saisit_ses_prix(db, monkeypatch):
    store.enregistrer_prix("A@ferme.org", {"f_price": 9.5, "salt_price": 0.3}, "TND")
    assert store.prix_de("a@ferme.org") == {"f_price": 9.5, "salt_price": 0.3}
    assert store.monnaie_de("a@ferme.org") == "TND"
    assert store.prix_de("b@ferme.org") == {} and store.monnaie_de("b@ferme.org") == ""

    at = _app(db, monkeypatch, "operateur")
    assert "Mes prix" in _expanders(at)                       # visible même pour l'opérateur
    monnaie = next(sb for sb in at.sidebar.selectbox if sb.label == "Monnaie")
    assert monnaie.value is None                              # à choisir
    monnaie.set_value("DZD")
    prix = {n.label: n for n in at.sidebar.number_input}
    assert {"Mélasse (par kg)", "Bicarbonate (par kg)", "Sel (par kg)",
            "Charges fixes et main-d'œuvre (par jour)"} <= set(prix)
    prix["Poisson vendu (par kg)"].set_value(7.25)
    prix["Bicarbonate (par kg)"].set_value(1.4)
    at.sidebar.select_slider[0].set_value(10)
    next(b for b in at.sidebar.button if b.label == "Lancer la simulation").click()
    at.run()
    assert not at.exception, at.exception
    gardes = store.prix_de("local")
    assert gardes["f_price"] == 7.25 and gardes["alk_price"] == 1.4
    eco = at.session_state["params"]["sections"]["eco"]
    assert eco["fish_per_kg"] == 7.25 and eco["alk_per_kg"] == 1.4
    assert at.session_state["params"]["monnaie"] == "DZD" and store.monnaie_de("local") == "DZD"
    assert any("DZD" in str(m.value) for m in at.metric)      # marge affichée avec sa monnaie

    # Nouvelle session : les prix gardés reviennent par défaut.
    at2 = _app(db, monkeypatch, "operateur")
    prix2 = {n.label: n.value for n in at2.sidebar.number_input}
    assert prix2["Poisson vendu (par kg)"] == 7.25 and prix2["Bicarbonate (par kg)"] == 1.4
    assert next(sb for sb in at2.sidebar.selectbox if sb.label == "Monnaie").value == "DZD"

    # Prix « pour voir » : case décochée, le calcul les utilise sans remplacer les miens.
    prix2 = {n.label: n for n in at2.sidebar.number_input}
    prix2["Aliment (par kg)"].set_value(3.5)
    next(c for c in at2.sidebar.checkbox if c.label == "Garder ces prix comme les miens"
         ).uncheck()
    at2.sidebar.select_slider[0].set_value(10)
    next(b for b in at2.sidebar.button if b.label == "Lancer la simulation").click()
    at2.run()
    assert not at2.exception, at2.exception
    assert at2.session_state["params"]["sections"]["eco"]["feed_per_kg"] == 3.5
    assert store.prix_de("local").get("fee_price") != 3.5
