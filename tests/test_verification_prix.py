"""Phase C : aucun calcul ne part sans la fenêtre de vérification des prix."""

from __future__ import annotations

from bftsim3 import store
from tests.test_acces import _app, db  # noqa: F401  (fixture)
from tests.ui import lancer


def _simulations():
    return [r for r in store.lire_journal() if r["action"] == "simulation"]


def _bouton(at, label):
    return next(b for b in at.button if b.label == label)


def test_aucun_calcul_sans_la_fenetre(db, monkeypatch):
    at = _app(db, monkeypatch, "operateur")
    next(b for b in at.sidebar.button if b.label == "Lancer la simulation").click()
    at.run()
    assert not at.exception, at.exception
    assert not _simulations() and "params" not in at.session_state   # rien n'est parti
    assert any("Prix d'exemple" in w.value and "Électricité" in w.value for w in at.warning)
    case = next(c for c in at.checkbox if c.label == "Ne plus me demander pour ce scénario")
    assert case.disabled                                     # prix d'exemple pas encore vérifiés

    _bouton(at, "Modifier").click()
    at.run()
    assert not at.exception, at.exception
    assert not _simulations() and "params" not in at.session_state   # « Modifier » ne lance rien
    assert store.prix_de("local") == {}


def test_prix_verifies_puis_plus_de_question(db, monkeypatch):
    at = _app(db, monkeypatch, "operateur")
    lancer(at)
    assert not at.exception, at.exception
    assert len(_simulations()) == 1
    assert store.prix_de("local")                            # vus et confirmés : gardés

    next(b for b in at.sidebar.button if b.label == "Lancer la simulation").click()
    at.run()
    assert not any("Prix d'exemple" in w.value for w in at.warning)
    case = next(c for c in at.checkbox if c.label == "Ne plus me demander pour ce scénario")
    assert not case.disabled
    case.check().run()
    _bouton(at, "Lancer avec ces prix").click()
    at.run()
    assert len(_simulations()) == 2

    next(b for b in at.sidebar.button if b.label == "Lancer la simulation").click()
    at.run()
    assert not at.exception, at.exception
    assert len(_simulations()) == 3                          # lancé sans la fenêtre
    assert not [b for b in at.button if b.label == "Lancer avec ces prix"]
