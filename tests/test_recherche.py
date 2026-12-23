"""Étape 12 de l'app : données des fermes pour la recherche (X05, X06).

Preuves : les données ne sortent qu'avec l'accord de la base (fonction Supabase
``ouvrir_donnees``, simulée ici) ; elles sont anonymisées (ni nom de ferme ou de bassin, ni code,
ni compte, ni texte libre) ; l'export CSV et le dictionnaire couvrent chaque variable."""

from __future__ import annotations

import csv
import io
import json
import urllib.error
from datetime import date, timedelta

import pytest

from bftsim3 import comptes, ferme, recherche

PROJET = "6f1c2b9e-0d4a-4c1e-9a77-3b2f5d8e1a10"


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "f.db"))
    for v in ("SUPABASE_URL", "SUPABASE_PUBLISHABLE_KEY", "BFTSIM_RECHERCHE_ESSAI"):
        monkeypatch.delenv(v, raising=False)
    return tmp_path


def _client():
    from fastapi.testclient import TestClient

    from bftsim3 import api
    return TestClient(api.app)


def _ferme_avec_donnees(cl, nom, bassin):
    code = ferme.creer_acces(ferme.creer_ferme(nom), "Salah Benali")
    h = {"Authorization": "Bearer " + code}
    fiche = {"nom": bassin, "mise_en_eau": (date.today() - timedelta(days=5)).isoformat(),
             "duree_j": 30, "n_poissons": 2000, "volume_m3": 50, "prix_aliment": 180}
    r = cl.post("/api/bassins", json=fiche, headers=h)
    assert r.status_code == 201, r.text
    b = r.json()["bassin"]
    lot = {"entrees": [
        {"uuid": f"{b}-m", "type": "mesure", "bassin": b, "jour": 2,
         "corps": {"valeurs": {"o2": 4.2, "temp": 27, "tan": 0.8, "ph": 7.6},
                   "remarque": "appeler Salah au 0550123456"}},
        {"uuid": f"{b}-t1", "type": "tache", "bassin": b, "jour": 2, "corps": {"tache": "repas-08:00", "etat": "fait"}},
        {"uuid": f"{b}-t2", "type": "tache", "bassin": b, "jour": 2, "corps": {"tache": "pesee", "etat": "plus_tard"}},
        {"uuid": f"{b}-t3", "type": "tache", "bassin": b, "jour": 2, "corps": {"tache": "pesee", "etat": "fait"}},
        {"uuid": f"{b}-b", "type": "bilan", "bassin": b, "jour": 2,
         "corps": {"morts": 3, "observations": "Salah Benali a vu des poissons en surface"}},
    ]}
    assert cl.post("/api/journal", json=lot, headers=h).json()["refusees"] == []
    return h, b


def _rpc(fermes):
    """Remplace l'appel à Supabase : rend `fermes` et garde la trace des appels."""
    appels = []

    def faux(jeton, projet, action, quoi):
        appels.append((jeton, projet, action, quoi))
        return fermes
    return faux, appels


def test_donnees_anonymisees_et_seulement_consentantes(db, monkeypatch):
    cl = _client()
    h1, b1 = _ferme_avec_donnees(cl, "Ferme Salah", "Bassin du puits")
    _ferme_avec_donnees(cl, "Ferme Nadia", "Bassin nord")
    f1 = int(ferme.acces_par_code(h1["Authorization"][7:])["ferme_id"])
    monkeypatch.setenv("SUPABASE_URL", "https://exemple.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_essai")
    faux, appels = _rpc([{"serveur_ferme_id": f1, "alias": "F-3A2C"}])
    monkeypatch.setattr(recherche, "_rpc_ouvrir", faux)
    jwt = "a" * 20 + "." + "b" * 20 + "." + "c" * 20

    r = cl.get("/api/recherche/donnees", params={"projet": PROJET}, headers={"Authorization": "Bearer " + jwt})
    assert r.status_code == 200, r.text
    d = r.json()
    assert appels == [(jwt, PROJET, "consulter", "les mesures, tâches et fiches")]
    # seule la ferme consentante sort (Ferme Nadia n'est pas rendue par la base)
    assert [f["alias"] for f in d["fermes"]] == ["F-3A2C"]
    b = d["fermes"][0]["bassins"][0]
    assert b["alias"] == "F-3A2C/B1"
    jour = {x["j"]: x for x in b["jours"]}[2]
    assert jour["mesures"]["o2"] == 4.2 and jour["mesures"]["temp"] == 27 and jour["mesures"]["morts"] == 3
    assert "nh3_libre" in jour["mesures"]
    # dernier état de chaque tâche : la pesée reportée puis faite compte comme faite
    assert jour["taches"] == {"taches_faites": 2, "bilan_du_soir": 1}
    assert b["fiche"]["volume_m3"] == 50 and "nom" not in b["fiche"]
    assert not any(k.startswith("prix") or k == "monnaie" for k in b["fiche"])
    # anonymisation : rien qui nomme la ferme, le bassin, l'éleveur ou permette de le joindre
    texte = r.text
    for interdit in ("Salah", "Nadia", "Benali", "puits", "nord", "0550123456", h1["Authorization"][7:], b1,
                     "lat", "lng", "position", "remarque", "observations", "Ferme"):
        assert interdit not in texte, interdit


def test_refus_sans_session_google_ou_sans_supabase(db, monkeypatch):
    cl = _client()
    h, _ = _ferme_avec_donnees(cl, "Ferme A", "B1")
    # sans Supabase ni mode d'essai : indisponible
    assert cl.get("/api/recherche/donnees", params={"projet": PROJET}, headers=h).status_code == 503
    monkeypatch.setenv("SUPABASE_URL", "https://exemple.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_essai")
    monkeypatch.setenv("BFTSIM_RECHERCHE_ESSAI", "1")       # ignoré quand Supabase est réglé
    assert cl.get("/api/recherche/donnees", params={"projet": PROJET}, headers=h).status_code == 401
    assert cl.get("/api/recherche/donnees", params={"projet": PROJET}).status_code == 401
    jwt = {"Authorization": "Bearer " + "a" * 20 + "." + "b" * 20 + "." + "c" * 20}
    assert cl.get("/api/recherche/donnees", params={"projet": "1; drop"}, headers=jwt).status_code == 422


def test_refus_de_la_base_transmis(db, monkeypatch):
    """La base refuse (pas membre, projet clos) : le serveur rend le même refus, sans données."""
    monkeypatch.setenv("SUPABASE_URL", "https://exemple.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_essai")

    def refus(*a, **k):
        raise urllib.error.HTTPError("u", 403, "x", {}, io.BytesIO(
            json.dumps({"message": "réservé aux chercheurs membres du projet"}).encode()))
    monkeypatch.setattr(comptes, "_demande", refus)
    jwt = {"Authorization": "Bearer " + "a" * 20 + "." + "b" * 20 + "." + "c" * 20}
    r = _client().get("/api/recherche/donnees.csv", params={"projet": PROJET}, headers=jwt)
    assert r.status_code == 403 and "membres du projet" in r.json()["detail"]


def test_export_csv_et_dictionnaire(db, monkeypatch):
    cl = _client()
    h, _ = _ferme_avec_donnees(cl, "Ferme Salah", "Bassin du puits")
    monkeypatch.setenv("BFTSIM_RECHERCHE_ESSAI", "1")          # sans Supabase : mode d'essai
    r = cl.get("/api/recherche/donnees.csv", params={"projet": PROJET}, headers=h)
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
    assert "attachment" in r.headers["content-disposition"]
    lignes = list(csv.DictReader(io.StringIO(r.text)))
    assert list(lignes[0]) == list(recherche.COLONNES_DONNEES)
    alias = recherche.alias_essai(PROJET, int(ferme.acces_par_code(h["Authorization"][7:])["ferme_id"]))
    assert {x["ferme"] for x in lignes} == {alias}
    o2 = [x for x in lignes if x["variable"] == "o2"]
    assert o2 == [{"ferme": alias, "bassin": alias + "/B1", "j": "2", "date": o2[0]["date"],
                   "variable": "o2", "valeur": "4.2", "unite": "mg/L"}]
    assert any(x["variable"] == "fiche.volume_m3" and x["j"] == "" for x in lignes)
    assert "Salah" not in r.text and "puits" not in r.text
    # chaque variable exportée est décrite dans le dictionnaire, avec son unité
    dico = {v["variable"]: v for v in cl.get("/api/recherche/dictionnaire").json()}
    assert {x["variable"] for x in lignes} <= set(dico)
    assert dico["o2"]["unite"] == "mg/L" and dico["o2"]["seuil_bas"] == 3.0 and dico["o2"]["source_seuil"]
    dcsv = cl.get("/api/recherche/dictionnaire.csv")
    assert dcsv.status_code == 200
    assert next(csv.reader(io.StringIO(dcsv.text))) == list(recherche.COLONNES_DICTIONNAIRE)


def test_alias_essai_stable_et_propre_au_projet():
    a = recherche.alias_essai(PROJET, 1)
    assert a == recherche.alias_essai(PROJET, 1) and a.startswith("F-") and len(a) == 6
    assert a != recherche.alias_essai("0b1c2b9e-0d4a-4c1e-9a77-3b2f5d8e1a10", 1)
