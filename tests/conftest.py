"""Réglages communs aux tests."""

import pytest


@pytest.fixture(autouse=True)
def _pas_de_travailleur(monkeypatch):
    """Les tests d'interface ne démarrent pas de travailleur de calculs en arrière-plan."""
    monkeypatch.setenv("BFTSIM_TRAVAILLEUR", "0")
