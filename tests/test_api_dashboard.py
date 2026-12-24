"""API du tableau de bord web : connexion Google, droits, prix confirmés, calculs et résultats."""

from __future__ import annotations

import functools
import json

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from bftsim3 import api, api_dashboard, comptes, etudes, jobs, journal_eco, store
from bftsim3 import resultats as sims

ADMIN, CHERCHEUR, OPERATEUR, INCONNU, SANS_GOOGLE = (c * 20 + "." + c * 20 + ".x" for c in "acoiz")
R = "/api/dashboard"


def _h(jeton):
    return {"Authorization": f"Bearer {jeton}"}


@pytest.fixture()
def cl(db, monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://exemple.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_test")
    gens = {j: {"id": e, "email": e, "nom": e, "email_google": e} for j, e in (
        (ADMIN, "admin@x.org"), (CHERCHEUR, "ch@x.org"), (OPERATEUR, "op@x.org"),
        (INCONNU, "inconnu@x.org"))}
    # Compte Supabase créé avec un mot de passe et l'adresse de l'administrateur.
    gens[SANS_GOOGLE] = {"id": "z", "email": "admin@x.org", "nom": "z", "email_google": ""}
    monkeypatch.setattr(comptes, "utilisateur", gens.get)
    for email, role in (("admin@x.org", "admin"), ("ch@x.org", "chercheur"),
                        ("op@x.org", "operateur")):
        store.enregistrer_utilisateur(email, role)
    return TestClient(api.app)


@pytest.fixture()
def court(tmp_path, monkeypatch):
    """Scénario enregistré de 10 jours, en précision rapide."""
    import bftsim3.dashboard_advanced as d
    dossier = tmp_path / "sc"
    params = d._params_compares([d.DEFAULT_SCENARIO], [], 10, "Rapide")[0][1]
    d.save_scenario("Essai court", params, folder=dossier)
    for f in ("list_scenarios", "load_scenario", "scenario_description"):
        monkeypatch.setattr(d, f, functools.partial(getattr(d, f), folder=dossier))
    return "Essai court"


@pytest.fixture()
def sans_simuler(monkeypatch):
    """Aucune simulation, même si un travailleur prenait le calcul."""
    monkeypatch.setitem(etudes.TYPES, api_dashboard.TYPE, lambda job, rapport: {})


def _lancer(cl, jeton, scenario, **k):
    return cl.post(f"{R}/simulations", headers=_h(jeton), json={"scenario": scenario, **k})


# --------------------------------------------------------------------------- accès
def test_connexion_google_obligatoire(cl, monkeypatch):
    assert cl.get(f"{R}/moi").status_code == 401
    assert cl.get(f"{R}/moi", headers=_h("jeton.inconnu.x")).status_code == 401
    assert cl.get(f"{R}/moi", headers=_h(INCONNU)).status_code == 403
    assert cl.get(f"{R}/moi", headers=_h(SANS_GOOGLE)).status_code == 403
    moi = cl.get(f"{R}/moi", headers=_h(CHERCHEUR)).json()
    assert moi["role"] == "chercheur" and "administrer" not in moi["droits"]
    store.enregistrer_utilisateur("ch@x.org", "chercheur", actif=False)     # effet immédiat
    assert cl.get(f"{R}/moi", headers=_h(CHERCHEUR)).status_code == 403
    monkeypatch.delenv("SUPABASE_URL")
    assert cl.get(f"{R}/moi", headers=_h(ADMIN)).status_code == 503


def test_adresse_verifiee_par_google_seulement():
    def u(fournisseur, **d):
        return {"email": "admin@x.org",
                "identities": [{"provider": fournisseur, "identity_data": d}]}
    assert comptes._email_google(u("google", email="A@X.org", email_verified=True)) == "a@x.org"
    assert comptes._email_google(u("google", email="a@x.org", email_verified=False)) == ""
    assert comptes._email_google(u("email", email="admin@x.org", email_verified=True)) == ""
    assert comptes._email_google({"email": "admin@x.org"}) == ""


def test_schema_de_l_app_mobile_inchange(cl):
    assert not any(c.startswith(R) for c in api.app.openapi()["paths"])
    assert "/simulations" in cl.get(f"{R}/openapi.json").json()["paths"]


# --------------------------------------------------------------------------- lancement
def test_prix_a_confirmer_puis_gardes(cl, court, sans_simuler):
    r = _lancer(cl, OPERATEUR, court)
    assert r.status_code == 409
    prix = r.json()["detail"]["prix"]
    assert prix == cl.get(f"{R}/scenarios/{court}/prix", headers=_h(OPERATEUR)).json()
    assert "Aliment" in prix["exemples"] and not store.prix_de("op@x.org")
    assert jobs.lister() == []

    r = _lancer(cl, OPERATEUR, court, prix_confirmes=True)
    assert r.status_code == 202, r.text
    assert r.json()["calcul"]["statut"] == "en_attente"
    assert store.prix_de("op@x.org")
    assert cl.get(f"{R}/scenarios/{court}/prix", headers=_h(OPERATEUR)).json()["exemples"] == []


def test_le_navigateur_n_envoie_pas_de_parametres(cl, court, sans_simuler):
    r = _lancer(cl, CHERCHEUR, court, prix_confirmes=True, params={"yaml": "/etc/passwd"})
    assert r.status_code == 422
    assert _lancer(cl, CHERCHEUR, "../secret", prix_confirmes=True).status_code == 404
    assert _lancer(cl, CHERCHEUR, court, prix_confirmes=True, fiche=99).status_code == 404
    assert jobs.lister() == []


def test_calculs_cloisonnes_limites_et_annules(cl, court, sans_simuler):
    ids = [_lancer(cl, CHERCHEUR, court, prix_confirmes=True).json()["calcul"]["id"]
           for _ in range(3)]
    assert _lancer(cl, CHERCHEUR, court, prix_confirmes=True).status_code == 429
    url = f"{R}/calculs/{ids[0]}"
    assert cl.get(url, headers=_h(OPERATEUR)).status_code == 404
    assert cl.delete(url, headers=_h(OPERATEUR)).status_code == 404
    assert cl.get(f"{R}/calculs", headers=_h(OPERATEUR)).json() == []
    assert len(cl.get(f"{R}/calculs", headers=_h(ADMIN)).json()) == 3
    assert cl.delete(url, headers=_h(CHERCHEUR)).json()["statut"] == "annule"
    assert _lancer(cl, CHERCHEUR, court, prix_confirmes=True).status_code == 202


def test_trace_reservee_a_l_administrateur(cl, court, sans_simuler):
    jid = _lancer(cl, CHERCHEUR, court, prix_confirmes=True).json()["calcul"]["id"]
    jobs._maj(jid, statut="echec", message="ValueError: non", resultat=json.dumps({"trace": "secret"}))
    r = cl.get(f"{R}/calculs/{jid}", headers=_h(CHERCHEUR))
    assert r.json()["message"] == "ValueError: non" and "secret" not in r.text
    assert cl.get(f"{R}/calculs/{jid}", headers=_h(ADMIN)).json()["trace"] == "secret"


# --------------------------------------------------------------------------- résultats
@pytest.fixture()
def enregistre(cl, monkeypatch):
    from bftsim3 import comparaison
    monkeypatch.setattr(comparaison, "indicateurs", lambda d, c: {"fcr": float("nan"), "survie": 90.0})
    data = {"frame": pd.DataFrame({"t": [0.0, 1.0], "o2": [6.0, float("nan")], "tan": [0.1, 0.2]}),
            "meta": {"duration_d": 10.0, "nan": 0}, "eco": {"revenue": float("inf")}}
    return sims.enregistrer(data, {}, {"yaml": "", "monnaie": "DZD"}, nom="S", par="ch@x.org")[0]


def test_resultat_lisible_par_le_navigateur(cl, enregistre):
    url = f"{R}/resultats/{enregistre}"
    r = cl.get(url, headers=_h(CHERCHEUR))
    assert r.status_code == 200, r.text
    assert "NaN" not in r.text and "Infinity" not in r.text
    d = r.json()
    assert d["indicateurs"] == {"fcr": None, "survie": 90.0} and d["modele_actuel"] is True
    assert d["donnees"]["eco"] == {"revenue": None} and d["series"] == ["o2", "tan"]
    s = cl.get(f"{url}/series", params={"cles": "o2"}, headers=_h(CHERCHEUR)).json()
    assert s == {"t": [0.0, 1.0], "series": {"o2": [6.0, None]}}
    assert cl.get(f"{url}/series", params={"cles": "faux"}, headers=_h(CHERCHEUR)).status_code == 422


def test_resultats_cloisonnes_renommes_supprimes(cl, enregistre):
    url = f"{R}/resultats/{enregistre}"
    assert cl.get(f"{R}/resultats", headers=_h(OPERATEUR)).json() == []
    for appel in (cl.get(url, headers=_h(OPERATEUR)), cl.delete(url, headers=_h(OPERATEUR)),
                  cl.get(f"{url}/series", params={"cles": "o2"}, headers=_h(OPERATEUR)),
                  cl.patch(url, headers=_h(OPERATEUR), json={"nom": "x"})):
        assert appel.status_code == 404
    assert [x["id"] for x in cl.get(f"{R}/resultats", headers=_h(ADMIN)).json()] == [enregistre]
    r = cl.patch(url, headers=_h(CHERCHEUR), json={"nom": " Densité  basse ", "note": "n"}).json()
    assert r["nom"] == "Densité basse" and r["note"] == "n"
    assert cl.patch(url, headers=_h(CHERCHEUR), json={"nom": " "}).status_code == 422
    assert cl.delete(url, headers=_h(CHERCHEUR)).status_code == 204
    assert cl.get(url, headers=_h(CHERCHEUR)).status_code == 404


# --------------------------------------------------------------------------- bout en bout
def test_calcul_reel_puis_repris_sans_recalcul(cl, court):
    jid = _lancer(cl, CHERCHEUR, court, prix_confirmes=True).json()["calcul"]["id"]
    jobs._maj(jid, statut="en_cours")
    jobs.executer(jid)                                       # le travail du travailleur
    j = cl.get(f"{R}/calculs/{jid}", headers=_h(CHERCHEUR)).json()
    assert j["statut"] == "termine", j
    d = cl.get(f"{R}/resultats/{j['resultat_id']}", headers=_h(CHERCHEUR)).json()
    assert d["duree_d"] == 10 and d["indicateurs"]["w_final"] > 10 and "o2" in d["series"]
    # Même clé qu'un calcul fait par Streamlit : le second lancement reprend le résultat.
    r = _lancer(cl, CHERCHEUR, court, prix_confirmes=True)
    assert r.status_code == 200 and r.json() == {"resultat_id": j["resultat_id"]}
    assert len(jobs.lister()) == 1
    assert len(journal_eco.lire("ch@x.org")) == 2            # une ligne par lancement
