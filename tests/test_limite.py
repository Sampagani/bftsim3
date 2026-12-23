"""R13 : limitation de débit et journal des accès."""

from __future__ import annotations

import logging

import pytest

from bftsim3 import ferme, limite


def test_fenetre_glissante():
    f = limite.Fenetre()
    assert all(f.accepter("a", 3, maintenant=t) == 0 for t in (0, 1, 2))
    assert f.accepter("a", 3, maintenant=10) == pytest.approx(50)   # la plus ancienne sort à 60 s
    assert f.accepter("b", 3, maintenant=10) == 0                   # une autre clé n'est pas gênée
    assert f.accepter("a", 3, maintenant=60.5) == 0
    assert f.accepter("a", 0, maintenant=61) == 0                   # 0 = pas de limite


def test_cle_sans_le_jeton():
    c = limite.cle("Bearer secret-123", "1.2.3.4")
    assert c.startswith("j:") and "secret" not in c
    assert limite.cle(None, "1.2.3.4") == "ip:1.2.3.4"


def test_429_au_dela_du_seuil_et_journal(tmp_path, monkeypatch, caplog):
    from fastapi.testclient import TestClient

    from bftsim3 import api
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "f.db"))
    monkeypatch.setenv("BFTSIM_LIMITE_MINUTE", "5")
    limite.fenetre.vider()
    code = ferme.creer_acces(ferme.creer_ferme("Ferme L"), "Ali")
    h = {"Authorization": "Bearer " + code}
    cl = TestClient(api.app)
    with caplog.at_level(logging.INFO, logger="bftsim3.acces"):
        statuts = [cl.get("/api/bassins", headers=h).status_code for _ in range(6)]
    assert statuts == [200] * 5 + [429]
    r = cl.get("/api/bassins", headers=h)
    assert r.status_code == 429 and int(r.headers["Retry-After"]) >= 1
    assert cl.get("/api/sante").status_code == 200                  # la santé n'est pas comptée
    lignes = [m for m in caplog.messages if "/api/bassins" in m]
    assert len(lignes) == 6 and lignes[-1].split()[2] == "429" and code not in " ".join(lignes)
    limite.fenetre.vider()
