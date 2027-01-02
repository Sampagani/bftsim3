"""API du tableau de bord web : connexion Google, droits, prix confirmés, calculs et résultats."""

from __future__ import annotations

import functools
import json

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from bftsim3 import api, api_dashboard, comptes, etudes, jobs, journal_eco, reglages_web, store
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
    for f in ("list_scenarios", "load_scenario", "scenario_description", "save_scenario"):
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


def _reglages(cl, jeton, nom):
    r = cl.get(f"{R}/scenarios/{nom}/reglages", headers=_h(jeton))
    assert r.status_code == 200, r.text
    return r.json()


def test_formulaire_web_comme_la_barre_laterale():
    """Mêmes réglages et mêmes bornes que Streamlit, lus dans son code."""
    import ast
    import inspect

    import bftsim3.dashboard_advanced as d
    prix = {*d.CLES_PRIX, "monnaie", "_garder_prix", "programme", "catalogue", "eau"}
    vus = {}
    for n in ast.walk(ast.parse(inspect.getsource(d._sidebar))):
        if (isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript)
                and ast.unparse(n.targets[0].value) == "v"
                and isinstance(n.targets[0].slice, ast.Constant)):
            cle = n.targets[0].slice.value
            if cle not in vus or isinstance(n.value, ast.Call):     # le curseur, pas « = None »
                vus[cle] = n.value
    assert set(vus) - prix == set(reglages_web.CHAMPS)
    for cle, c in reglages_web.CHAMPS.items():
        if c.genre in ("nombre", "entier"):
            mini, maxi = (ast.literal_eval(a) for a in vus[cle].args[1:3])
            assert (c.mini, c.maxi) == (mini, maxi), cle
    assert [v for v, _ in reglages_web.CHAMPS["drain_mode"].choix] == d.DRAIN_MODES
    assert [v for v, _ in reglages_web.CHAMPS["precision"].choix] == list(d.PRECISIONS)
    assert [v for v, _ in reglages_web.CHAMPS["carbon_mode"].choix] == list(d.MODES_CARBONE)


def test_reglages_renvoyes_tels_quels_ne_changent_rien(cl, court, sans_simuler):
    x = _reglages(cl, OPERATEUR, court)
    assert x["modifiable"] is False and _reglages(cl, CHERCHEUR, court)["modifiable"] is True
    assert x["valeurs"]["duration"] == 10 and len(x["prix"]) == 14
    r = _lancer(cl, OPERATEUR, court, prix_confirmes=True, valeurs=x["valeurs"],
                programme=x["programme"], monnaie=x["monnaie"],
                prix={p["cle"]: p["prix"] for p in x["prix"]})
    assert r.status_code == 202, r.text


def test_plafond_du_floc_reserve_a_l_administrateur(cl, court, sans_simuler):
    r = _lancer(cl, CHERCHEUR, court, prix_confirmes=True, valeurs={"floc_cap": 30},
                enregistrer_sous="Floc 30")
    assert r.status_code == 403 and "administrateur" in r.json()["detail"]
    assert jobs.lister() == []
    # La ration, elle, est permise au chercheur, dans la plage publiée.
    for ration, code in ((0.60, 422), (0.75, 202)):
        r = _lancer(cl, CHERCHEUR, court, prix_confirmes=True, valeurs={"ration": ration},
                    enregistrer_sous="Ration")
        assert r.status_code == code, r.text


def test_choix_du_plafond_du_floc_selon_le_role():
    def choix(actuel, admin):
        return [x for s in reglages_web.sections({"floc_cap": actuel}, admin)
                for c in s["champs"] if c["cle"] == "floc_cap" for x, _ in c["choix"]]
    assert choix(18, False) == [18]
    assert choix(18, True) == list(range(15, 61))
    assert choix(70, True)[-1] == 70                       # ancien scénario : valeur gardée
    assert reglages_web.verifier({"floc_cap": 70}, 70) == {"floc_cap": 70}
    for x in (0, 10, 70, True):
        with pytest.raises(ValueError):
            reglages_web.verifier({"floc_cap": x}, 18)


def test_reglages_modifies_enregistres_avant_le_calcul(cl, court, sans_simuler):
    neufs = {"carbon": "rice_bran", "pilot_on": False, "outages": [[2, 3, 0]]}
    r = _lancer(cl, CHERCHEUR, court, prix_confirmes=True, valeurs=neufs)
    assert r.status_code == 422 and "nom" in r.json()["detail"]
    r = _lancer(cl, OPERATEUR, court, prix_confirmes=True, valeurs=neufs, enregistrer_sous="A")
    assert r.status_code == 403
    for nom, code in ((court.upper(), 409), ("Défaut", 422), (" ", 422)):
        r = _lancer(cl, CHERCHEUR, court, prix_confirmes=True, valeurs=neufs, enregistrer_sous=nom)
        assert r.status_code == code, nom
    assert jobs.lister() == []
    r = _lancer(cl, CHERCHEUR, court, prix_confirmes=True, valeurs=neufs, enregistrer_sous="Son de riz")
    assert r.status_code == 202, r.text
    assert r.json()["calcul"]["titre"] == "Son de riz · 10 j"
    v = _reglages(cl, CHERCHEUR, "Son de riz")["valeurs"]
    assert (v["carbon"], v["pilot_on"], v["outages"]) == ("rice_bran", False, [[2.0, 3.0, 0.0]])
    assert _reglages(cl, CHERCHEUR, court)["valeurs"]["pilot_on"] is True


@pytest.mark.parametrize("valeurs", [
    {"yaml": "/etc/passwd"}, {"volume": 1e9}, {"volume": "8"}, {"volume": True}, {"carbon": "x"},
    {"pilot_on": 1}, {"tss": 450.5}, {"outages": [[3, 2, 0]]}, {"outages": "abc"}])
def test_reglages_refuses(cl, court, sans_simuler, valeurs):
    r = _lancer(cl, CHERCHEUR, court, prix_confirmes=True, valeurs=valeurs, enregistrer_sous="B")
    assert r.status_code == 422 and jobs.lister() == []


def test_prix_modifies_gardes_ou_pour_voir(cl, court, sans_simuler):
    r = _lancer(cl, OPERATEUR, court, prix_confirmes=True, prix={"molasses_price": 60.0},
                monnaie="DZD", garder_prix=False)
    assert r.status_code == 202 and store.prix_de("op@x.org") == {}
    params = jobs.lire(r.json()["calcul"]["id"])["params"]["params"]
    assert params["sections"]["eco"]["molasses_per_kg"] == 60.0 and params["monnaie"] == "DZD"

    prix = {p["cle"]: p["prix"] for p in _reglages(cl, OPERATEUR, court)["prix"]}
    def garder(**k):
        return cl.put(f"{R}/prix", headers=_h(OPERATEUR), json={"monnaie": "DZD", **k}).status_code
    assert garder(prix={"f_price": 1.0}) == 422
    assert garder(prix={**prix, "f_price": -1.0}) == 422
    assert garder(prix=prix, monnaie="XXX") == 422
    assert garder(prix={**prix, "f_price": 650.0}) == 204
    x = _reglages(cl, OPERATEUR, court)
    assert x["monnaie"] == "DZD" and x["prix"][0]["prix"] == 650.0 and not x["prix"][0]["exemple"]


def test_programmes_nommes(cl):
    url = f"{R}/programmes"
    corps = {"nom": " Mon  programme ", "tranches": [{"jusqu_a_g": None, "aliment": "Finition 28 %"}]}
    r = cl.put(url, headers=_h(OPERATEUR), json=corps)
    assert r.status_code == 200, r.text
    assert [p["nom"] for p in r.json() if p["a_moi"]] == ["Mon programme"]
    lus = cl.get(f"{R}/scenarios/Défaut/reglages", headers=_h(OPERATEUR)).json()["programmes"]
    assert lus == r.json()
    autres = cl.get(f"{R}/scenarios/Défaut/reglages", headers=_h(CHERCHEUR)).json()["programmes"]
    assert not any(p["a_moi"] for p in autres)                          # à chaque compte les siens
    reserve = cl.put(url, headers=_h(OPERATEUR), json={**corps, "nom": "Aliment du modèle"})
    assert reserve.status_code in (400, 422)
    nom = {"nom": "Mon programme"}
    assert cl.delete(url, headers=_h(OPERATEUR), params=nom).status_code == 200
    assert cl.delete(url, headers=_h(OPERATEUR), params=nom).status_code == 404


def test_aliments_et_tranches(cl, court, sans_simuler):
    mien = {"nom": "Mon  aliment", "cp": 0.32, "fat": 0.06, "ash": 0.09, "fiber": 0.05,
            "moisture": 0.10, "P": 0.01, "DE": None, "prix": 190.0}
    def garder(*a):
        return cl.put(f"{R}/aliments", headers=_h(OPERATEUR), json=list(a))
    assert garder().status_code == 422
    assert garder(mien, mien).status_code == 422
    assert garder({**mien, "cp": 0.9}).status_code == 422
    r = garder(mien)
    assert r.status_code == 200, r.text
    assert r.json()[0]["nom"] == "Mon aliment" and r.json()[0]["energie"] > 5
    tranches = [{"jusqu_a_g": None, "aliment": "Mon aliment"}]
    r = _lancer(cl, OPERATEUR, court, prix_confirmes=True, programme=tranches)
    assert r.status_code == 202, r.text
    params = jobs.lire(r.json()["calcul"]["id"])["params"]["params"]
    assert params["aliments"]["programme"] == tranches
    r = _lancer(cl, OPERATEUR, court, prix_confirmes=True,
                programme=[{"jusqu_a_g": 10.0, "aliment": "Inconnu"}])
    assert r.status_code == 422


def test_calculs_cloisonnes_limites_et_annules(cl, court, sans_simuler):
    ids = [_lancer(cl, CHERCHEUR, court, prix_confirmes=True).json()["calcul"]["id"]
           for _ in range(4)]           # de quoi comparer 4 scénarios
    assert _lancer(cl, CHERCHEUR, court, prix_confirmes=True).status_code == 429
    url = f"{R}/calculs/{ids[0]}"
    assert cl.get(url, headers=_h(OPERATEUR)).status_code == 404
    assert cl.delete(url, headers=_h(OPERATEUR)).status_code == 404
    assert cl.get(f"{R}/calculs", headers=_h(OPERATEUR)).json() == []
    assert len(cl.get(f"{R}/calculs", headers=_h(ADMIN)).json()) == 4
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


def test_comparer_deux_a_quatre_resultats(cl):
    from bftsim3 import comparaison as cmp

    def garder(n, monnaie="DZD", par="ch@x.org"):
        t = [i / 4 for i in range(8)]                                # 2 jours, 4 points par jour
        data = {"frame": pd.DataFrame({"t": t, "w": [10.0 * n] * 8, "o2": [6.0, 2.0] * 4}),
                "stats": {"w_mean_g": 100.0 * n, "fcr_eaten": 1.5}, "inputs": {},
                "eco": {"net_margin": 50.0 * n},
                "meta": {"duration_d": 2.0, "nan": 0, "monnaie": monnaie}}
        params = {"yaml": "", "monnaie": monnaie, "top": {"n_fish": 1000.0 * n}}
        return sims.enregistrer(data, {}, params, nom=f"S{n}", par=par)[0]

    def comparer(*ids, jeton=CHERCHEUR, **k):
        return cl.get(f"{R}/resultats/comparaison", headers=_h(jeton),
                      params={"ids": ",".join(map(str, ids)), **k})

    a, b, c, d, e = (garder(n) for n in range(1, 6))
    r = comparer(a, b, c, d)
    assert r.status_code == 200, r.text
    x = r.json()
    assert [y["id"] for y in x["resultats"]] == [a, b, c, d] and x["monnaie"] == "DZD"
    lignes = {y["cle"]: y for y in x["indicateurs"]}
    assert list(lignes) == [k for k, *_ in cmp.INDICATEURS]
    assert lignes["w_final"]["valeurs"] == [100.0, 200.0, 300.0, 400.0]
    assert lignes["w_final"]["ecarts_pct"] == [None, 100.0, 200.0, 300.0]
    assert lignes["w_final"]["meilleur"] == d and lignes["marge"]["meilleur"] == d
    assert lignes["fcr"]["meilleur"] is None and lignes["survie"]["valeurs"] == [None] * 4
    assert len(x["entrees"]) == 1 and len(x["entrees"][0]["valeurs"]) == 4
    assert [y["cle"] for y in x["courbes"]] == ["w", "o2"]           # no2, tss absents ici
    assert x["courbes"][1]["traces"][0] == {"id": a, "t": [0.5, 1.5], "y": [4.0, 4.0]}
    brut = comparer(b, a, courbes="o2", journalier=False).json()
    assert brut["resultats"][0]["id"] == b                           # l'ordre demandé est gardé
    assert min(brut["courbes"][0]["traces"][0]["y"]) == 2.0

    seul = comparer(a).json()                                        # un seul : on l'ouvre
    assert seul["indicateurs"][0]["valeurs"] == [100.0] and seul["entrees"] == []
    assert all(y["meilleur"] is None and y["ecarts_pct"] == [None] for y in seul["indicateurs"])

    for mauvais in ((), (a, b, c, d, e), ("x", a)):
        assert comparer(*mauvais).status_code == 422
    assert comparer(a, b, courbes="faux").status_code == 422
    assert comparer(a, b, jeton=OPERATEUR).status_code == 404        # résultats d'un autre
    assert comparer(a, garder(6, par="op@x.org")).status_code == 404
    assert comparer(a, garder(7, par="op@x.org"), jeton=ADMIN).status_code == 200
    m = comparer(a, garder(8, monnaie="TND")).json()
    assert m["monnaie"] is None
    assert next(y for y in m["indicateurs"] if y["cle"] == "marge")["meilleur"] is None


def test_gaz_et_pilote_avec_les_autres_courbes(cl):
    def garder(**plus):
        data = {"frame": pd.DataFrame({"t": [0.0, 0.5], "o2": [6.0, 5.0]}), "stats": {},
                "inputs": {}, "eco": {}, "meta": {"duration_d": 1.0, "nan": 0}, **plus}
        return sims.enregistrer(data, {}, {"yaml": "", "n": len(plus)}, nom="S", par="ch@x.org")[0]

    a = garder(gas={"o2_prod": np.array([1.0, 3.0])},
               pilot={"carbon_scale": np.array([1.0, 0.5]), "feed_frac": np.array([0.8])})
    d = cl.get(f"{R}/resultats/{a}", headers=_h(CHERCHEUR)).json()
    assert d["series"] == ["o2", "pilot.carbon_scale", "gas.o2_prod"]    # feed_frac : tronquée
    assert d["donnees"]["bilans"] == {}                                  # états non gardés
    s = cl.get(f"{R}/resultats/{a}/series", params={"cles": "gas.o2_prod,pilot.carbon_scale"},
               headers=_h(CHERCHEUR)).json()["series"]
    assert s == {"gas.o2_prod": [1.0, 3.0], "pilot.carbon_scale": [100.0, 50.0]}

    def comparer(*ids):
        return cl.get(f"{R}/resultats/comparaison", headers=_h(CHERCHEUR),
                      params={"ids": ",".join(map(str, ids)), "courbes": "gas.o2_prod"}).json()
    assert comparer(a)["courbes"][0]["traces"][0]["y"] == [2.0]          # moyenne du jour
    assert comparer(a, garder())["courbes"] == []                        # absente de l'un des deux


def test_bilans_avec_libelle_et_unite():
    lignes = api_dashboard._lignes_bilans([{"Floc produit (kg MS, approx.)": 2.0}, {}])
    assert lignes == [{"libelle": "Floc produit", "unite": "kg MS, approx.", "valeurs": [2.0, None]}]


# --------------------------------------------------------------------------- bout en bout
def test_calcul_reel_puis_repris_sans_recalcul(cl, court):
    jid = _lancer(cl, CHERCHEUR, court, prix_confirmes=True).json()["calcul"]["id"]
    jobs._maj(jid, statut="en_cours")
    jobs.executer(jid)                                       # le travail du travailleur
    j = cl.get(f"{R}/calculs/{jid}", headers=_h(CHERCHEUR)).json()
    assert j["statut"] == "termine", j
    d = cl.get(f"{R}/resultats/{j['resultat_id']}", headers=_h(CHERCHEUR)).json()
    assert d["donnees"]["bilans"]["Aliment ingéré (kg)"] > 0
    assert {"gas.o2_prod", "gas.dic_gas", "pilot.feed_frac"} <= set(d["series"])
    x = cl.get(f"{R}/resultats/comparaison", headers=_h(CHERCHEUR),
               params={"ids": j["resultat_id"], "courbes": "pilot.feed_frac"}).json()
    assert len(x["bilans"]) == len(d["donnees"]["bilans"]) and len(x["courbes"]) == 1
    assert d["duree_d"] == 10 and d["indicateurs"]["w_final"] > 10 and "o2" in d["series"]
    # Même clé qu'un calcul fait par Streamlit : le second lancement reprend le résultat.
    r = _lancer(cl, CHERCHEUR, court, prix_confirmes=True)
    assert r.status_code == 200 and r.json() == {"scenario": court, "resultat_id": j["resultat_id"]}
    assert len(jobs.lister()) == 1
    assert len(journal_eco.lire("ch@x.org")) == 2            # une ligne par lancement
