"""Défauts trouvés à la relecture du 29/12/2026 : heures du plan, morts rejoués, travailleur, etc."""

from __future__ import annotations

import sqlite3
import threading
import time
import urllib.error
import warnings
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from bftsim3 import calage, comptes, ferme, fiches, jobs, lancer, simulations, terrain
from bftsim3.economics import run_from_config
from bftsim3.scenario import ScenarioConfig


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "v.db"))


def _fiche(**plus):
    return {"nom": "B1", "mise_en_eau": "2026-12-01", "duree_j": 30, "n_poissons": 2000,
            "volume_m3": 50, "poids_initial_g": 20, **plus}


# --------------------------------------------------------------------------- 1. heures
def _plan_ou_la_valeur_est_l_heure(duree=3):
    """Chaque série vaut l'heure civile : t = 0 est 6 h du matin."""
    t = np.arange(0, duree * 24 + 1) / 24.0
    heure = 6.0 + t * 24.0                                   # heures depuis minuit du jour 0
    colonnes = {col for _, col, _, _ in ferme.SERIES}
    return ferme.construire_plan(
        {"t": t, "ration_kg": t, "fcr_dist": t, "eco": {}, "meta": {}, "actions": [],
         "frame": pd.DataFrame({c: heure for c in colonnes})}, duree, (8.0,), "Mélasse")


def test_heures_du_plan():
    plan = _plan_ou_la_valeur_est_l_heure()
    assert plan["series"]["tan"][:3] == [7.0, 31.0, 55.0]    # eau prévue à 7 h, chaque jour
    o2 = plan["o2_horaire"]
    assert o2[0] == [None] * 6 + [float(h) for h in range(6, 24)]
    assert o2[1] == [24.0 + h for h in range(24)]


def test_ancien_plan_remis_en_heure_civile():
    nouveau = _plan_ou_la_valeur_est_l_heure()["o2_horaire"]
    ancien = [[6.0 + 24 * j + h for h in range(24)] for j in range(3)]    # décalé de 6 h
    assert ferme._o2_en_heure_civile(ancien) == nouveau
    assert ferme._o2_en_heure_civile(nouveau) == nouveau
    assert ferme._o2_en_heure_civile([]) == []


# --------------------------------------------------------------------------- 2. morts notés
def test_morts_notes_rejoues():
    warnings.simplefilter("ignore")
    cfg = replace(ScenarioConfig(), duration_d=6.0)
    n0 = float(cfg.n_fish)
    r = run_from_config(cfg, morts_imposees_j=[0.0, 50.0, float("nan"), 100.0])
    ppd = int(round(1.0 / (r.t[1] - r.t[0])))
    attendu = [n0, n0, n0 - 50, n0 - 50, n0 - 150, n0 - 150, n0 - 150]
    assert list(r.n_ts[::ppd]) == pytest.approx(attendu, abs=0.5)
    assert max(r.drift_max.values()) < 1e-10
    with pytest.raises(ValueError, match="poissons morts notés"):
        run_from_config(cfg, morts_imposees_j=[2.0 * n0])


def test_calage_prend_les_morts_et_les_pertes_de_depart(db):
    from datetime import date, timedelta
    b = ferme.creer_bassin(ferme.creer_ferme("F"), _fiche(pertes_depart_pct=10))
    debut = date(2026, 12, 1)
    terrain.enregistrer(b, debut, {"poids_moyen": 20.0, "aliment": 1.0}, par="t")
    terrain.enregistrer(b, debut + timedelta(days=2), {"morts": 7.0, "aliment": 1.0}, par="t")
    don = calage.donnees_bassin(b)
    assert don["n_poissons"] == 1800
    assert don["actions"]["morts"] == [0.0, 0.0, 7.0]


# --------------------------------------------------------------------------- 3, 4, 6
def test_empreinte_couvre_l_argent_et_les_aliments():
    assert {"economics.py", "aliments.py"} <= set(fiches._FICHIERS_MODELE)


def test_tableau_de_bord_ferme_au_reseau(monkeypatch):
    commandes = []

    class Proc:
        def __init__(self, cmd, **_):
            commandes.append(cmd)

        def terminate(self): ...
        def wait(self, _): ...

    monkeypatch.setattr(lancer.subprocess, "Popen", Proc)
    monkeypatch.setattr(lancer.jobs, "travailleur", lambda *a, **k: None)
    monkeypatch.delenv("BFTSIM_ADRESSE_TDB", raising=False)
    lancer.main([])
    assert commandes[0][commandes[0].index("--server.address") + 1] == "127.0.0.1"
    monkeypatch.setenv("BFTSIM_ADRESSE_TDB", "0.0.0.0")
    lancer.main([])
    assert commandes[2][commandes[2].index("--server.address") + 1] == "0.0.0.0"


def test_plage_de_temperature_du_chercheur():
    assert simulations.PAR_REGLAGE["t_c"][3:5] == (23.0, 32.0)
    assert (ScenarioConfig().t_min_c, ScenarioConfig().t_max_c) == (23.0, 32.0)


# --------------------------------------------------------------------------- 5. travailleur
def test_travailleur_survit_a_une_erreur_de_base(db, monkeypatch):
    vrai, essais = jobs._reserver, []

    def reserver(path=None):
        essais.append(1)
        if len(essais) == 1:
            raise sqlite3.OperationalError("database is locked")
        return vrai(path)

    monkeypatch.setattr(jobs, "_reserver", reserver)
    arret = threading.Event()
    fil = threading.Thread(target=jobs.travailleur, args=(arret,), kwargs={"pause_s": 0.01})
    fil.start()
    try:
        t0 = time.time()
        while len(essais) < 3 and time.time() - t0 < 10:
            time.sleep(0.01)
        assert len(essais) >= 3 and fil.is_alive()
    finally:
        arret.set()
        fil.join(10)


# --------------------------------------------------------------------------- 7. compte Google
def test_lier_malgre_supabase_injoignable(db, monkeypatch):
    f = ferme.creer_ferme("Ferme A")
    code = ferme.creer_acces(f, "Amina")

    def panne(*_a):
        raise urllib.error.URLError("hors ligne")

    monkeypatch.setattr(comptes, "recopier_dans_supabase", panne)
    r = comptes.lier({"id": "u-1", "email": "a@exemple.fr", "nom": "Amina"}, code)
    assert r["ferme"] == "Ferme A" and r["recopie_faite"] is False
    assert comptes.acces_par_compte("u-1")["ferme_id"] == f
    monkeypatch.setattr(comptes, "recopier_dans_supabase", lambda *_a: True)
    assert comptes.lier({"id": "u-1"}, code)["recopie_faite"] is True
