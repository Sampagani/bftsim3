"""Tableau de suivi des bassins et messages du conseiller à l'éleveur."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from bftsim3 import ferme, jobs, store, suivi


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "s.db"))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    monkeypatch.setattr(ferme, "params_depuis_fiche",
                        lambda f, precision="Standard", _o=ferme.params_depuis_fiche: _o(f, "Rapide"))
    return tmp_path


def _bassin(fid, nom="Bassin 1", recul=10, duree=30, plan=True):
    b = ferme.creer_bassin(fid, {"nom": nom, "duree_j": duree, "n_poissons": 2000,
                                 "volume_m3": 50,
                                 "mise_en_eau": (date.today() - timedelta(days=recul)).isoformat()})
    if plan:
        ferme.demander_plan(b, par="t")
        jobs.executer(int(ferme.plan_reference(b)["calcul_id"]))
    return ferme.bassin_de_ferme(b, fid)


def _etat(b):
    return next(e for e in suivi.tableau() if e["bassin"] == b["bassin"])


def _msgs(b):
    return next(e for e in suivi.tableau() if e["bassin"] == b)["messages"]


def _protocole_complet(b, jours):
    for j in jours:
        jr = ferme.journee(b, j)
        base = {"temp": 28, "o2": 6.0, "ph": 7.5, "aliment": jr["consignes"]["aliment_kg"],
                "morts": 0, "tan": 0.3, "no2": 0.2, "no3": 20, "po4": 5, "tss": 300,
                "imhoff": 10, "alk": 150, "poids_moyen": jr["prevu"]["poids_moyen"], "n_peses": 30}
        voulues = {p["cle"] for p in ferme.prelevements(j)}
        ferme.enregistrer_journee(b, j, {k: v for k, v in base.items() if k in voulues}, par="t")


def test_niveaux(db):
    fid = ferme.creer_ferme("Ferme A")
    vert = _bassin(fid, "Vert")
    _protocole_complet(vert, range(0, 10))
    e = _etat(vert)
    assert e["niveau"] == "vert", e["raisons"]
    assert e["derniere_saisie_j"] == 9 and e["taux_protocole"] == pytest.approx(1.0)

    rouge = _bassin(fid, "Rouge")
    _protocole_complet(rouge, range(0, 10))
    ferme.enregistrer_journee(rouge, 10, {"o2": 2.0}, par="t")
    e = _etat(rouge)
    assert e["niveau"] == "rouge" and "j10" in e["raisons"][0]

    muet = _bassin(fid, "Muet")
    _protocole_complet(muet, range(0, 5))
    e = _etat(muet)
    assert e["niveau"] == "orange"
    assert any("aucune saisie depuis 6 jours (dernière : j4)" in r for r in e["raisons"])

    gros = _bassin(fid, "Lourd")
    _protocole_complet(gros, range(0, 10))
    prevu = ferme.journee(gros, 9)["prevu"]["poids_moyen"]
    ferme.enregistrer_journee(gros, 9, {"poids_moyen": prevu * 1.4, "n_peses": 30}, par="t")
    e = _etat(gros)
    assert e["niveau"] == "orange" and any("poids pesé j9" in r for r in e["raisons"])

    trop = _bassin(fid, "Trop")
    _protocole_complet(trop, range(0, 10))
    for j in (7, 8, 9):
        c = ferme.journee(trop, j)["consignes"]["aliment_kg"]
        ferme.enregistrer_journee(trop, j, {"aliment": c * 1.5}, par="t")
    e = _etat(trop)
    assert any("aliment noté à +50 %" in r and "3 jours" in r for r in e["raisons"])

    negl = _bassin(fid, "Negligent")
    for j in range(0, 10):
        ferme.enregistrer_journee(negl, j, {"o2": 6.0}, par="t")
    e = _etat(negl)
    assert e["niveau"] == "orange" and any("protocole suivi" in r for r in e["raisons"])

    futur = _bassin(fid, "Futur", recul=-5)
    sans = _bassin(fid, "Sans plan", recul=0, plan=False)
    assert _etat(futur)["niveau"] == "gris" and "démarre dans 5 j" in _etat(futur)["infos"]
    assert _etat(sans)["niveau"] == "gris" and "pas de plan" in _etat(sans)["infos"]

    ordre = [e["niveau"] for e in suivi.tableau()]
    assert ordre == sorted(ordre, key=suivi.NIVEAUX.index)


def test_messages(db):
    fid = ferme.creer_ferme("Ferme A")
    b = _bassin(fid, plan=False)["bassin"]
    with pytest.raises(ValueError):
        suivi.envoyer(b, "   ", par="c")
    with pytest.raises(ValueError):
        suivi.envoyer("F9-INCONNU", "bonjour", par="c")
    mid = suivi.envoyer(b, "Baissez la ration à 80 %.", par="conseil@x.org")
    assert [m["statut"] for m in suivi.messages(b, ouverts=True)] == ["envoye"]
    assert _msgs(b) == {"non_lus": 1, "ouverts": 1, "reponses": 0}
    suivi.marquer(mid, b, "lu")
    suivi.marquer(mid, b, "fait", reponse="Fait ce matin.")
    m = suivi.messages(b)[0]
    assert m["statut"] == "fait" and m["reponse"] == "Fait ce matin." and m["fait_le"]
    assert suivi.messages(b, ouverts=True) == []
    assert _msgs(b)["reponses"] == 1
    assert suivi.reponses_vues(b) == 1
    assert _msgs(b)["reponses"] == 0
    with pytest.raises(LookupError):
        suivi.marquer(mid, "F1-AUTRE", "lu")


def test_api_messages(db):
    from fastapi.testclient import TestClient

    from bftsim3 import api

    f1, f2 = ferme.creer_ferme("Ferme A"), ferme.creer_ferme("Ferme B")
    h1 = {"Authorization": "Bearer " + ferme.creer_acces(f1, "Ali")}
    h2 = {"Authorization": "Bearer " + ferme.creer_acces(f2, "Bea")}
    b = _bassin(f1)["bassin"]
    mid = suivi.envoyer(b, "Contrôlez l'aérateur.", par="c")
    cl = TestClient(api.app)
    a = cl.get(f"/api/bassins/{b}/aujourdhui", headers=h1).json()
    assert [m["texte"] for m in a["messages"]] == ["Contrôlez l'aérateur."]
    assert cl.get(f"/api/bassins/{b}/messages", headers=h2).status_code == 404
    assert cl.post(f"/api/bassins/{b}/messages/{mid}", json={"statut": "fait"},
                   headers=h2).status_code == 404
    assert cl.post(f"/api/bassins/{b}/messages/{mid}", json={"statut": "efface"},
                   headers=h1).status_code == 422
    assert cl.post(f"/api/bassins/{b}/messages/9999", json={"statut": "lu"},
                   headers=h1).status_code == 404
    r = cl.post(f"/api/bassins/{b}/messages/{mid}", json={"statut": "fait", "reponse": "OK"},
                headers=h1)
    assert r.status_code == 200, r.text
    assert cl.get(f"/api/bassins/{b}/aujourdhui", headers=h1).json()["messages"] == []
    assert cl.get(f"/api/bassins/{b}/messages", headers=h1).json()[0]["reponse"] == "OK"
    assert store.lire_journal()[0]["action"] == "message fait (mobile)"


def test_page_suivi(db):
    from streamlit.testing.v1 import AppTest

    fid = ferme.creer_ferme("Ferme du lac")
    b = _bassin(fid)
    ferme.enregistrer_journee(b, 10, {"o2": 2.0}, par="t")
    mid = suivi.envoyer(b["bassin"], "Premier message", par="c")
    suivi.marquer(mid, b["bassin"], "fait", reponse="Vu")

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("chef@ferme.org", "chercheur")
        dash._suivi_page()

    at = AppTest.from_function(page, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    assert any("Ferme du lac · Bassin 1" in m.value for m in at.markdown)
    next(x for x in at.button if x.label == "Ouvrir").click()
    at.run()
    assert not at.exception, at.exception
    assert any("Vu" in i.value for i in at.info)
    assert suivi.tableau()[0]["messages"]["reponses"] == 1          # pas lue tant qu'on ne clique pas
    next(x for x in at.button if x.label == "Marquer les réponses comme lues").click()
    at.run()
    assert not at.exception, at.exception
    assert suivi.tableau()[0]["messages"]["reponses"] == 0          # réponse lue
    at.text_area[0].set_value("Ajoutez un aérateur la nuit.")
    next(x for x in at.button if x.label == "Envoyer").click()
    at.run()
    assert not at.exception, at.exception
    assert suivi.messages(b["bassin"])[0]["texte"] == "Ajoutez un aérateur la nuit."
    assert store.lire_journal()[0]["action"] == "message à l'éleveur"


def test_page_suivi_operateur_refuse(db):
    from streamlit.testing.v1 import AppTest

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("op@ferme.org", "operateur")
        dash._suivi_page()

    at = AppTest.from_function(page, default_timeout=60)
    at.run()
    assert at.error and "réservée" in at.error[0].value
