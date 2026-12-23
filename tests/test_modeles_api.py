"""Les modèles de réponse (``modeles_api.py``) ne changent pas le JSON de l'API mobile.

Pour chaque route, on compare la réponse HTTP (passée par le modèle) au dictionnaire que la
fonction de la route renvoie elle-même (sans modèle). Le schéma OpenAPI doit aussi nommer
chaque modèle, puisque l'app en génère ses types.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest
from fastapi.encoders import jsonable_encoder

from bftsim3 import ferme, jobs, suivi


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "f.db"))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    return tmp_path


def test_json_identique_avec_et_sans_modeles(db, monkeypatch):
    from fastapi.testclient import TestClient

    from bftsim3 import api

    monkeypatch.setattr(ferme, "params_depuis_fiche",
                        lambda f, precision="Standard", _o=ferme.params_depuis_fiche: _o(f, "Rapide"))
    code = ferme.creer_acces(ferme.creer_ferme("Ferme A"), "Ali")
    a = ferme.acces_par_code(code)
    h = {"Authorization": "Bearer " + code}
    cl = TestClient(api.app)

    def meme(reponse, brut):
        assert reponse.status_code < 300, reponse.text
        assert reponse.json() == jsonable_encoder(brut)
        return reponse.json()

    fiche = {"nom": "B1", "mise_en_eau": (date.today() - timedelta(days=3)).isoformat(),
             "duree_j": 30, "n_poissons": 2000, "volume_m3": 50}
    cree = cl.post("/api/bassins", json=fiche, headers=h)
    b = cree.json()["bassin"]
    meme(cree, api.lire_bassin(b, a))
    meme(cl.get(f"/api/bassins/{b}/plan", headers=h), api.plan(b, a))          # en calcul
    jobs.executer(int(ferme.plan_reference(b)["calcul_id"]))
    mid = suivi.envoyer(b, "Vérifiez l'aérateur", par="conseiller")

    meme(cl.get("/api/sante"), api.sante())
    meme(cl.get("/api/aujourdhui"), api.date_serveur())
    meme(cl.get("/api/moi", headers=h), api.moi(a))
    meme(cl.get("/api/fiche", headers=h), api.fiche_schema(a))
    meme(cl.get("/api/mesures", headers=h), api.mesures_schema(a))
    r = meme(cl.get("/api/reperes", headers=h), api.reperes(a))
    assert r["o2"]["bas"] == 3.0 and r["ph"]["haut"] == 8.5
    meme(cl.get("/api/bassins", headers=h), api.bassins(a))
    meme(cl.get(f"/api/bassins/{b}", headers=h), api.lire_bassin(b, a))
    p = meme(cl.get(f"/api/bassins/{b}/plan", headers=h), api.plan(b, a))       # prêt
    assert p["contenu"]["consignes"][0]["j"] == 0
    j = meme(cl.get(f"/api/bassins/{b}/jour/2", headers=h), api.jour(b, 2, a))
    assert j["messages"][0]["texte"] == "Vérifiez l'aérateur"
    meme(cl.get(f"/api/bassins/{b}/jour/40", headers=h), api.jour(b, 40, a))   # hors cycle
    s = cl.put(f"/api/bassins/{b}/jour/3", json={"valeurs": {"o2": 2.7, "aliment": 8}},
               headers=h)
    assert s.status_code == 200 and s.json()["enregistrees"] == 2
    assert s.json()["saisi"]["o2"] == 2.7 and s.json()["alertes"]
    meme(cl.get(f"/api/bassins/{b}/aujourdhui", headers=h), api.aujourdhui(b, a))
    meme(cl.get(f"/api/bassins/{b}/comparaison", headers=h), api.comparer(b, a))
    jf = meme(cl.get("/api/journee", headers=h), api.journee_ferme(a))
    assert jf["bassins"][0]["journee"]["taches"]
    lot = api.LotJournal(entrees=[api.EntreeJournal(uuid="u1", type="bilan", bassin=b, jour=3,
                                                    corps={"morts": 2})])
    api.envoyer_journal(lot, a)                       # reçu une fois : les deux suivants = doublon
    meme(cl.post("/api/journal", json=lot.model_dump(), headers=h), api.envoyer_journal(lot, a))
    hist = meme(cl.get(f"/api/bassins/{b}/journal", headers=h), api.historique(b, None, None, a))
    assert hist[0]["uuid"] == "u1"
    m = cl.post(f"/api/bassins/{b}/messages/{mid}", json={"statut": "fait", "reponse": "fait"},
                headers=h)
    assert m.status_code == 200 and m.json()["statut"] == "fait"
    meme(cl.get(f"/api/bassins/{b}/messages", headers=h), api.lire_messages(b, a))


def test_schema_openapi_nomme_les_modeles():
    from bftsim3 import api

    schemas = api.app.openapi()["components"]["schemas"]
    for nom in ("ResumeBassin", "Plan", "Journee", "JourneeEnregistree", "Comparaison",
                "ChampFiche", "Mesure", "Message", "Moi", "Consigne", "Prelevement"):
        assert nom in schemas, nom
    assert schemas["PlanResume"]["properties"]["statut"]["enum"] == ["calcul", "pret", "echec"]
