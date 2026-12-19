"""Suivi sur ferme : fiche, codes d'accès, plan figé du jour 0, consignes, API mobile."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from bftsim3 import ferme, jobs, store, terrain


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "f.db"))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    return tmp_path


def _fiche(nom="Bassin 1", recul=3, duree=30):
    return {"nom": nom, "mise_en_eau": (date.today() - timedelta(days=recul)).isoformat(),
            "duree_j": duree, "n_poissons": 2000, "volume_m3": 50}


def _calculer(bassin):
    jobs.executer(int(ferme.plan_reference(bassin)["calcul_id"]))


def test_fiche_par_defaut_et_controles(db):
    schema = {c["cle"]: c for c in ferme.schema_fiche()}
    assert schema["duree_j"]["defaut"] == 180
    assert schema["ration_pct"]["defaut"] == pytest.approx(82)          # 0,82 × 100
    assert schema["carbone"]["choix"][0][0] == "molasses"
    f = ferme.valider_fiche(_fiche())
    assert f["kla"] == pytest.approx(6.0) and f["echange_eau"] is False
    with pytest.raises(ValueError, match="Volume"):
        ferme.valider_fiche({**_fiche(), "volume_m3": 0})
    with pytest.raises(ValueError, match="Source de carbone"):
        ferme.valider_fiche({**_fiche(), "carbone": "sucre"})
    p = ferme.params_depuis_fiche({**f, "ration_pct": 70}, "Rapide")
    assert p["top"]["n_fish"] == 2000 and p["top"]["duration_d"] == 30
    assert p["sections"]["fish"]["feed_frac"] == pytest.approx(0.70)


def test_codes_et_isolation(db):
    f1, f2 = ferme.creer_ferme("Ferme A"), ferme.creer_ferme("Ferme B")
    with pytest.raises(ValueError):
        ferme.creer_ferme("Ferme A")
    c1 = ferme.creer_acces(f1, "Ali")
    assert ferme.acces_par_code(c1)["ferme_id"] == f1
    assert ferme.acces_par_code("FAUX") is None
    b = ferme.creer_bassin(f1, _fiche())
    assert ferme.bassin_de_ferme(b, f1) is not None
    assert ferme.bassin_de_ferme(b, f2) is None                      # autre ferme : invisible
    with pytest.raises(ValueError, match="existe déjà"):
        ferme.creer_bassin(f1, _fiche())
    assert terrain.bassins()[0]["n_poissons"] == 2000                 # visible du calage
    ferme.desactiver_acces(ferme.acces(f1)[0]["id"])
    assert ferme.acces_par_code(c1) is None


def test_plan_fige_consignes_et_alertes(db):
    fid = ferme.creer_ferme("Ferme A")
    b = ferme.creer_bassin(fid, _fiche())
    pid = ferme.demander_plan(b, par="t", precision="Rapide")
    assert ferme.plan_reference(b)["statut"] == "calcul"
    _calculer(b)
    ref = ferme.plan_reference(b)
    assert ref["statut"] == "pret" and ref["id"] == pid
    c = ferme.contenu_plan(pid)
    assert len(c["consignes"]) == 30 and len(c["series"]["poids_moyen"]) == 31
    assert c["series"]["poids_moyen"][-1] > c["series"]["poids_moyen"][0]
    assert all(x["aliment_kg"] > 0 and x["repas"] == 3 for x in c["consignes"])
    assert c["resume"]["aliment_total_kg"] == pytest.approx(
        sum(x["aliment_kg"] for x in c["consignes"]), rel=0.02)

    # figé : ni modification, ni suppression, ni second plan de référence
    with pytest.raises(Exception, match="figé"):
        with ferme._Db() as con:
            con.execute("UPDATE plans SET contenu = '{}' WHERE id = ?", (pid,))
    with pytest.raises(Exception, match="figé"):
        with ferme._Db() as con:
            con.execute("DELETE FROM plans WHERE id = ?", (pid,))
    with pytest.raises(ValueError, match="figé"):
        ferme.demander_plan(b, par="t")

    bb = ferme.bassin_de_ferme(b, fid)
    assert [p["cle"] for p in ferme.prelevements(0)][-2:] == ["poids_moyen", "n_peses"]
    assert "tan" in [p["cle"] for p in ferme.prelevements(2)]
    assert "tan" not in [p["cle"] for p in ferme.prelevements(1)]
    d = ferme.journee(bb, 3)
    assert d["consignes"]["j"] == 3 and d["prevu"]["poids_moyen"] > 0
    r = ferme.enregistrer_journee(bb, 3, {"o2": 2.5, "temp": 28, "aliment": 9.0}, par="t")
    assert r["enregistrees"] == 3 and r["saisi"]["o2"] == 2.5
    assert r["actions_alerte"] and "aération" in r["actions_alerte"][0]   # l'alerte d'abord
    with pytest.raises(ValueError, match="futur"):
        ferme.enregistrer_journee(bb, 10, {"o2": 5}, par="t")
    comp = ferme.comparaison(bb)
    assert comp["reel"]["aliment_kg"] == [[3, 9.0]] and len(comp["prevu"]["o2"]) == 31


def test_plan_en_echec_puis_relance(db):
    fid = ferme.creer_ferme("Ferme A")
    b = ferme.creer_bassin(fid, _fiche())
    ferme.demander_plan(b, par="t", precision="Rapide")
    jobs._maj(int(ferme.plan_reference(b)["calcul_id"]), statut="echec", message="panne")
    assert ferme.plan_reference(b)["statut"] == "echec"
    ferme.demander_plan(b, par="t", precision="Rapide")             # autorisé après un échec
    _calculer(b)
    assert ferme.plan_reference(b)["statut"] == "pret"


def test_api_mobile(db, monkeypatch):
    from fastapi.testclient import TestClient

    from bftsim3 import api

    monkeypatch.setattr(ferme, "params_depuis_fiche",
                        lambda f, precision="Standard", _o=ferme.params_depuis_fiche: _o(f, "Rapide"))
    f1, f2 = ferme.creer_ferme("Ferme A"), ferme.creer_ferme("Ferme B")
    h1 = {"Authorization": "Bearer " + ferme.creer_acces(f1, "Ali")}
    h2 = {"Authorization": "Bearer " + ferme.creer_acces(f2, "Bea")}
    cl = TestClient(api.app)

    assert cl.get("/api/moi").status_code == 401
    assert cl.get("/api/moi", headers={"Authorization": "Bearer FAUX"}).status_code == 401
    assert cl.get("/api/moi", headers=h1).json()["ferme"] == "Ferme A"
    assert any(c["cle"] == "volume_m3" for c in cl.get("/api/fiche", headers=h1).json())

    r = cl.post("/api/bassins", json={**_fiche(), "volume_m3": 0}, headers=h1)
    assert r.status_code == 422 and "Volume" in r.json()["detail"]
    r = cl.post("/api/bassins", json=_fiche(), headers=h1)
    assert r.status_code == 201, r.text
    b = r.json()["bassin"]
    assert r.json()["plan"]["statut"] == "calcul" and r.json()["jour"] == 3

    assert cl.get(f"/api/bassins/{b}", headers=h2).status_code == 404     # autre ferme
    assert cl.get("/api/bassins", headers=h2).json() == []
    _calculer(b)
    p = cl.get(f"/api/bassins/{b}/plan", headers=h1).json()
    assert p["plan"]["statut"] == "pret" and len(p["contenu"]["consignes"]) == 30
    assert cl.post(f"/api/bassins/{b}/plan", headers=h1).status_code == 409

    a = cl.get(f"/api/bassins/{b}/aujourdhui", headers=h1).json()
    assert a["j"] == 3 and a["consignes"]["aliment_kg"] > 0
    r = cl.put(f"/api/bassins/{b}/jour/3", json={"valeurs": {"o2": 6.1, "aliment": 8}},
               headers=h1)
    assert r.status_code == 200 and r.json()["saisi"]["o2"] == 6.1
    r = cl.put(f"/api/bassins/{b}/jour/3", json={"valeurs": {"o2": 99}}, headers=h1)
    assert r.status_code == 422 and "hors de la plage" in r.json()["detail"]
    assert cl.put(f"/api/bassins/{b}/jour/3", json={"valeurs": {"o2": 5}},
                  headers=h2).status_code == 404
    assert cl.get(f"/api/bassins/{b}/comparaison", headers=h1).json()["reel"]["o2"] == [[3, 6.1]]
    assert store.lire_journal()[0]["action"] == "mesures (mobile)"

    assert "BFTSim" in cl.get("/").text
    assert cl.get("/sw.js").status_code == 200
    assert cl.get("/app/manifest.webmanifest").status_code == 200


def test_page_fermes(db):
    from streamlit.testing.v1 import AppTest

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("chef@ferme.org", "admin")
        dash._fermes_page()

    at = AppTest.from_function(page, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    at.text_input[0].set_value("Ferme du lac")
    next(b for b in at.button if b.label == "Créer").click()
    at.run()
    assert not at.exception, at.exception
    assert ferme.fermes()[0]["nom"] == "Ferme du lac"
    at.selectbox[0].set_value(ferme.fermes()[0])
    at.text_input[1].set_value("Ali")
    next(b for b in at.button if b.label == "Générer le code").click()
    at.run()
    assert not at.exception, at.exception
    code = at.session_state["_dernier_code"][2]
    assert ferme.acces_par_code(code)["nom"] == "Ali"
