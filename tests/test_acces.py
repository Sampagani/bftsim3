"""Comptes, rôles et journal (étape 1 de l'interface)."""

from __future__ import annotations

from pathlib import Path

import pytest

from bftsim3 import store
from tests.ui import lancer, regler_prix, scenario_court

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
    assert not labels & {"Expert", "Système, aliment, économie", "Eau, sel, alcalinité, PO₄, sédiment, pannes"}
    assert not [b for b in at.sidebar.button if "Enregistrer" in b.label]

    # Réglages modifiés sans enregistrement : rien ne se lance.
    at.sidebar.select_slider[0].set_value(10)
    next(b for b in at.sidebar.button if b.label == "Lancer la simulation").click()
    at.run()
    assert not at.exception, at.exception
    assert any("non enregistrés" in e.value for e in at.sidebar.error)
    assert not [b for b in at.button if b.label == "Lancer avec ces prix"]
    assert not [r for r in store.lire_journal() if r["action"] == "simulation"]

    # Scénario enregistré, lancé tel quel : il part.
    at = _app(db, monkeypatch, "operateur")
    scenario_court(at)
    lancer(at)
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
    assert "Prix et monnaie" in {b.label for b in at.sidebar.button}   # aussi pour l'opérateur
    assert any("Monnaie : **à choisir**" in m.value for m in at.sidebar.markdown)
    next(b for b in at.sidebar.button if b.label == "Prix et monnaie").click()
    at.run()
    assert next(sb for sb in at.selectbox if sb.label == "Monnaie").value is None   # à choisir
    assert {"Mélasse (par kg)", "Bicarbonate (par kg)", "Sel (par kg)",
            "Charges fixes et main-d'œuvre (par jour)"} <= {n.label for n in at.number_input}
    regler_prix(at, monnaie="DZD", Poisson_vendu=7.25, Bicarbonate=1.4)
    assert store.prix_de("local")["f_price"] == 7.25                # gardés dès la fenêtre
    assert any("Prix (DZD)" in m.value and "7.25\u00a0/\u00a0kg" in m.value for m in at.sidebar.markdown)
    scenario_court(at)
    lancer(at)
    assert not at.exception, at.exception
    gardes = store.prix_de("local")
    assert gardes["f_price"] == 7.25 and gardes["alk_price"] == 1.4
    eco = at.session_state["params"]["sections"]["eco"]
    assert eco["fish_per_kg"] == 7.25 and eco["alk_per_kg"] == 1.4
    assert at.session_state["params"]["monnaie"] == "DZD" and store.monnaie_de("local") == "DZD"
    assert any("DZD" in str(m.value) for m in at.metric)      # marge affichée avec sa monnaie

    # Nouvelle session : les prix gardés reviennent par défaut.
    at2 = _app(db, monkeypatch, "operateur")
    assert any("Dinar algérien" in m.value and "Prix (DZD)" in m.value and "7.25\u00a0/\u00a0kg" in m.value
               for m in at2.sidebar.markdown)

    # Prix « pour voir » : case décochée, le calcul les utilise sans remplacer les miens.
    regler_prix(at2, garder=False, Aliment=3.5)
    assert any("Prix pour voir" in c.value for c in at2.sidebar.caption)
    scenario_court(at2)
    lancer(at2)
    assert not at2.exception, at2.exception
    assert at2.session_state["params"]["sections"]["eco"]["feed_per_kg"] == 3.5
    assert store.prix_de("local").get("fee_price") != 3.5
