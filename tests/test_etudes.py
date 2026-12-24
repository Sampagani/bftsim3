"""Calculs en arrière-plan, sensibilité et optimisation (étape 4 de l'interface)."""

from __future__ import annotations

import subprocess
import sys
import threading
import time

import pytest

from bftsim3 import etudes, jobs, store


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "e.db"))


@pytest.fixture(scope="module")
def params():
    import bftsim3.dashboard_advanced as d
    return d._params_compares([d.DEFAULT_SCENARIO], [], 10, "Rapide")[0][1]


def test_couplages_et_chemins(params):
    p = etudes.appliquer(params, {"pilot.feed_frac_base": 0.9, "bio.mu_max_AOB": 1.0,
                                  "racine.temp_amp_c": 2.0, "racine.n_fish": 7000})
    assert p["sections"]["pilot"]["feed_frac_base"] == p["sections"]["fish"]["feed_frac"] == 0.9
    assert p["sections"]["bio"]["mu_max_AOB"] == 1.0
    assert p["engine_opts"]["temp_amp_c"] == 2.0 and "temp_amp_c" not in p["top"]
    assert p["top"]["n_fish"] == 7000.0
    assert params["sections"]["pilot"]["feed_frac_base"] != 0.9          # original intact
    assert etudes.valeur_base(params, "fish.a_ED") == pytest.approx(5.37)
    assert etudes.valeur_base(p, "pilot.feed_frac_base") == pytest.approx(0.9)
    cands = {c["cle"] for c in etudes.candidats()}
    assert len(cands) > 200 and "fish.a_ED" in cands and "racine.duration_d" not in cands


def test_sensibilite_et_tornade(params):
    messages = []
    r = etudes.sensibilite({"params": params, "variables": [
        {"cle": "pilot.feed_frac_base", "bas": 0.7, "haut": 0.94},
        {"cle": "bio.pH_cible", "bas": 7.0, "haut": 7.6}]}, lambda f, m: messages.append(f))
    assert messages[0] == 0.0 and messages[-1] == 1.0 and len(messages) == 6
    t = etudes.tornade(r, "aliment")
    assert t[0]["cle"] == "pilot.feed_frac_base"                 # le plus influent d'abord
    assert t[0]["delta_bas"] < 0 < t[0]["delta_haut"]


def test_file_annulation_et_orphelins(db, params):
    a = jobs.soumettre("sensibilite", "a", {"params": params, "variables": []}, par="x@y.org")
    b = jobs.soumettre("optimisation", "b", {"params": params}, par="x@y.org")
    assert jobs.annuler(b) and jobs.lire(b)["statut"] == "annule"
    with pytest.raises(ValueError):
        jobs.soumettre("inconnu", "c", {}, par="x@y.org")
    assert jobs._reserver() == a and jobs._reserver() is None
    jobs._orphelins()                                            # redémarrage du serveur
    assert jobs.lire(a)["statut"] == "echec"


def test_travailleur_execute_echoue_et_annule(db, params):
    lent = etudes.appliquer(params, {"racine.n_fish": 5600})
    lent["top"]["duration_d"] = 180.0
    lent["engine_opts"]["solver_rtol"], lent["engine_opts"]["solver_atol"] = 1e-6, 1e-9
    ok = jobs.soumettre("sensibilite", "ok", {"params": params, "variables": [
        {"cle": "racine.t_c", "bas": 26.0, "haut": 30.0}]}, par="x@y.org")
    ko = jobs.soumettre("sensibilite", "ko", {"params": params, "variables": []}, par="x@y.org")
    long_ = jobs.soumettre("sensibilite", "long", {"params": lent, "variables": [
        {"cle": "racine.t_c", "bas": 26.0, "haut": 30.0}]}, par="x@y.org")
    arret = threading.Event()
    th = threading.Thread(target=jobs.travailleur, args=(arret,), kwargs={"pause_s": 0.3})
    th.start()
    try:
        t0 = time.time()
        while jobs.lire(long_)["statut"] != "en_cours" and time.time() - t0 < 120:
            time.sleep(0.3)
        assert jobs.lire(ok)["statut"] == "termine"
        assert jobs.lire(ko)["statut"] == "echec" and "aucune variable" in jobs.lire(ko)["message"]
        time.sleep(1.0)
        assert jobs.annuler(long_)
        while jobs.lire(long_)["statut"] == "en_cours" and time.time() - t0 < 120:
            time.sleep(0.3)
        assert jobs.lire(long_)["statut"] == "annule"
    finally:
        arret.set()
        th.join(30)
    r = jobs.lire(ok)["resultat"]
    assert set(r["base"]) == set(r["variables"][0]["ind_bas"])


def _tourner(jid):
    """Fait tourner le travailleur jusqu'à la fin du calcul ``jid`` ; renvoie le calcul."""
    arret = threading.Event()
    th = threading.Thread(target=jobs.travailleur, args=(arret,), kwargs={"pause_s": 0.05})
    th.start()
    try:
        t0 = time.time()
        while jobs.lire(jid)["statut"] in jobs.STATUTS_ACTIFS and time.time() - t0 < 30:
            time.sleep(0.05)
    finally:
        arret.set()
        th.join(30)
    return jobs.lire(jid)


def test_calcul_fini_pendant_l_annulation_reste_termine(db, monkeypatch):
    jid = jobs.soumettre("sensibilite", "a", {}, par="x@y.org")

    class Proc:                                  # finit juste quand on l'arrête
        pid, returncode = 1, None

        def __init__(self, *a, **k):
            jobs.annuler(jid)

        def poll(self):
            return self.returncode

        def terminate(self):
            if self.returncode is None:
                jobs._maj(jid, statut="termine", message="Terminé", resultat='{"x": 1}')
                self.returncode = 0

        def wait(self, delai=None):
            return self.returncode

    monkeypatch.setattr(jobs.subprocess, "Popen", Proc)
    j = _tourner(jid)
    assert j["statut"] == "termine" and j["resultat"] == {"x": 1}


def test_processus_mort_garde_sa_sortie_d_erreur(db, monkeypatch):
    vrai = subprocess.Popen
    code = "import sys; sys.stderr.write('ImportError: boum'); sys.exit(3)"
    monkeypatch.setattr(jobs.subprocess, "Popen",
                        lambda cmd, **k: vrai([sys.executable, "-c", code], **k))
    j = _tourner(jobs.soumettre("sensibilite", "a", {}, par="x@y.org"))
    assert j["statut"] == "echec" and "code 3" in j["message"]
    assert "boum" in j["resultat"]["trace"]


def test_optimisation_courte(params):
    r = etudes.optimisation({"params": params, "max_eval": 3, "n_departs": 2,
                             "contraintes": {"min_o2_limit": 3.5}}, lambda f, m: None)
    assert len(r["departs"]) == 2 and r["departs"][1]["x0"] == [0.75, 4.5, 450.0]
    best = r["departs"][r["meilleur"]]
    assert r["params_opt"]["sections"]["fish"]["feed_frac"] == pytest.approx(best["feed_frac"])
    # l'optimum réévalué comme une simulation du tableau de bord donne la même marge
    assert r["ind_opt"]["marge"] == pytest.approx(best["net_margin"], rel=1e-6)


def test_pages_calculs(db, params):
    from streamlit.testing.v1 import AppTest

    def page(nom):
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("ch@x.org", "chercheur")
        getattr(dash, nom)()

    at = AppTest.from_function(page, args=("_sensibilite_page",), default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    at.select_slider[0].set_value(10)
    next(b for b in at.button if b.label == "Lancer l'étude").click()
    at.run()
    assert not at.exception, at.exception
    j = jobs.lister()[0]
    assert j["type"] == "sensibilite" and j["statut"] == "en_attente"
    assert store.lire_journal()[0]["action"] == "calcul lancé"

    # Résultats : on exécute le calcul ici même puis on relit la page.
    jobs._reserver()
    sens = etudes.sensibilite({"params": params, "variables": [
        {"cle": "racine.t_c", "bas": 26.0, "haut": 30.0}]}, lambda f, m: None)
    jobs._maj(j["id"], statut="termine", resultat=jobs._json(sens), fin="2027-01-01T00:00:00+00:00")
    opt = etudes.optimisation({"params": params, "max_eval": 3, "n_departs": 1},
                              lambda f, m: None)
    oid = jobs.soumettre("optimisation", "o", {"params": params}, par="ch@x.org")
    jobs._maj(oid, statut="termine", resultat=jobs._json(opt), fin="2027-01-01T00:00:00+00:00")
    for nom in ("_sensibilite_page", "_optimisation_page", "_calculs_page"):
        at = AppTest.from_function(page, args=(nom,), default_timeout=120)
        at.run()
        assert not at.exception, (nom, at.exception)
    assert "comparer" in store.DROITS["chercheur"]
    assert "calculs_longs" not in store.DROITS["operateur"]


def test_plafond_du_floc_zero_veut_dire_illimite():
    """fish.py : f_floc_diet_max = 0 supprime le plafond. Aucune plage proposée ne doit y aller."""
    from bftsim3 import catalogue as cat
    from bftsim3 import comparaison as cmp
    assert cmp.VARIABLES_VARIANTE["floc_cap"][1] > 0
    floc = next(c for c in etudes.candidats() if c["cle"] == "fish.f_floc_diet_max")
    assert floc["bas"] > 0
    ligne = next(r for r in cat.parametres() if r["cle_yaml"] == "fish.f_floc_diet_max")
    assert (ligne["plage_min"], ligne["plage_max"]) == ("0.3", "0.6")
    assert ligne["source_plage"].startswith("littérature")


def test_energie_du_gain_fixe_par_defaut(params):
    """ed_inc_const = 6,5 kJ/g par défaut (littérature), réglable de 6,0 à 6,8 ; 0 = ancienne droite."""
    from bftsim3 import catalogue as cat
    from bftsim3.fish import FishParams
    assert FishParams().ed_inc_const == 6.5
    assert etudes.valeur_base(params, "fish.ed_inc_const") == 6.5
    ligne = next(r for r in cat.parametres() if r["cle_yaml"] == "fish.ed_inc_const")
    assert (ligne["plage_min"], ligne["plage_max"]) == ("6", "6.8")
    assert "fish.a_ED" not in cat.SENSIBILITE and "fish.ed_inc_const" in cat.SENSIBILITE
