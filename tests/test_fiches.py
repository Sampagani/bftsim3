"""Fiches de calage : versions figées, validation sur d'autres données, contrôle, export."""

from __future__ import annotations

import pytest
import yaml

from bftsim3 import calage, fiches, jobs


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "f.db"))


@pytest.fixture(scope="module")
def params():
    import bftsim3.dashboard_advanced as d
    return d._params_compares([d.DEFAULT_SCENARIO], [], 14, "Rapide")[0][1]


def _bassin(params, nom, graine):
    jm = calage.jumeau(params, {"fish.f_floc_diet_max": 0.55}, duree_d=14, graine=graine,
                       bruit=False, protocole="intensif")
    return calage.donnees_bassin(calage.enregistrer_jumeau(nom, jm, par="x@y.org"))


def _job_calage(params, don, vrais=None):
    # 12 essais : avec 6, le calage part de 0,18 et s'arrête à 0,45, avant la valeur cachée 0,55.
    r = calage.caler({"params": params, "donnees": don, "blocs": ["croissance"], "max_eval": 12,
                      **({"vrais": vrais} if vrais else {})}, lambda f, m: None)
    jid = jobs.soumettre("calage", "c", {"params": params, "donnees": don}, par="x@y.org")
    jobs._maj(jid, statut="termine", resultat=jobs._json(r), fin="2027-01-01T00:00:00+00:00")
    return jobs.lire(jid)


def test_cycle_de_vie_d_une_fiche(db, params, monkeypatch):
    a = _bassin(params, "a", 1)
    job = _job_calage(params, a)
    with pytest.raises(ValueError, match="jumelle"):
        fiches.creer("x", _job_calage(params, a, vrais={"fish.f_floc_diet_max": 0.55}),
                     par="x@y.org")
    f1 = fiches.lire(fiches.creer("Ferme A", job, par="x@y.org", note="essai"))
    f2 = fiches.lire(fiches.creer("Ferme A", job, par="x@y.org"))
    assert (f1["version"], f2["version"], f1["statut"]) == (1, 2, "brouillon")
    assert f1["valeurs"]["fish.f_floc_diet_max"] > 0.45          # parti de 0,24 vers 0,55
    assert f1["donnees"]["bassin"] == "JUMEAU-a" and f1["empreinte_donnees"] == calage.empreinte(a)

    # Pas de validation sans autres données.
    ok, raison = fiches.peut_valider(f1["id"])
    assert not ok and "autre" in raison
    with pytest.raises(ValueError):
        fiches.changer_statut(f1["id"], "valide", par="x@y.org")
    with pytest.raises(ValueError, match="autres données"):
        fiches.valider({"fiche_id": f1["id"], "donnees": a, "type": "validation"},
                       lambda f, m: None)

    # Validation sur un autre bassin : la fiche prédit mieux que le défaut.
    b = _bassin(params, "b", 2)
    v = fiches.valider({"fiche_id": f1["id"], "donnees": b, "type": "validation"},
                       lambda f, m: None)
    assert v["type"] == "validation" and v["reussi"], v
    assert v["rmse_fiche"]["w_mean_g"] < v["rmse_defaut"]["w_mean_g"]
    jobs._json(v)
    assert fiches.peut_valider(f1["id"])[0]
    fiches.changer_statut(f1["id"], "valide", par="chef@y.org")
    assert fiches.lire(f1["id"])["statut"] == "valide"

    # Contrôle sur ses propres données, avec le même modèle : stable.
    c = fiches.valider({"fiche_id": f1["id"], "type": "controle"}, lambda f, m: None)
    assert c["type"] == "controle" and c["reussi"]
    assert [x["type"] for x in fiches.validations(f1["id"])] == ["controle", "validation"]

    # Modèle modifié : la fiche est signalée à recontrôler.
    assert fiches.etat_modele(f1)["a_jour"]
    vraie = fiches.empreinte_modele
    monkeypatch.setattr(fiches, "empreinte_modele", lambda: "autre")
    assert not fiches.etat_modele(fiches.lire(f1["id"]))["a_jour"]
    monkeypatch.setattr(fiches, "empreinte_modele", vraie)

    # Export et application.
    y = yaml.safe_load(fiches.exporter_yaml(f1))
    assert y == {"fish": {"f_floc_diet_max": pytest.approx(f1["valeurs"]["fish.f_floc_diet_max"])}}
    p = fiches.appliquer(params, f1)
    assert p["sections"]["fish"]["f_floc_diet_max"] == f1["valeurs"]["fish.f_floc_diet_max"]

    # Retrait définitif.
    fiches.changer_statut(f2["id"], "retire", par="x@y.org")
    with pytest.raises(ValueError, match="retirée"):
        fiches.changer_statut(f2["id"], "valide", par="x@y.org")
    assert [f["id"] for f in fiches.lister(avec_retirees=False)] == [f1["id"]]


def test_pages_fiches(db, params):
    from streamlit.testing.v1 import AppTest

    a = _bassin(params, "p", 1)
    fiches.creer("Ferme P", _job_calage(params, a), par="ch@x.org")

    def page(nom):
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("ch@x.org", "chercheur")
        getattr(dash, nom)()

    at = AppTest.from_function(page, args=("_calage_page",), default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    assert any(b.label == "Recontrôler sur ses données" for b in at.button)
    assert next(b for b in at.button if b.label == "Marquer validée").disabled

    at = AppTest.from_function(page, args=("_simulation_page",), default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    assert any("Non calé" in w.value for w in at.warning)
    at.selectbox(key="sim_fiche").select_index(1)
    at.run()
    assert not at.exception, at.exception
    assert any("Calé" in i.value for i in at.info)
