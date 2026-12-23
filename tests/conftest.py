"""Réglages communs aux tests."""

import pytest


@pytest.fixture(autouse=True)
def _pas_de_travailleur(monkeypatch):
    """Les tests d'interface ne démarrent pas de travailleur de calculs en arrière-plan."""
    monkeypatch.setenv("BFTSIM_TRAVAILLEUR", "0")
    monkeypatch.setenv("BFTSIM_LIMITE_MINUTE", "0")   # R13 : test_limite.py la règle lui-même


@pytest.fixture()
def db(tmp_path, monkeypatch):
    """Base vide propre au test (les fichiers qui définissent leur propre ``db`` la masquent)."""
    path = tmp_path / "test.db"
    monkeypatch.setenv("BFTSIM_DB", str(path))
    monkeypatch.setenv("BFTSIM_SCENARIOS", str(tmp_path / "scenarios"))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    return path
