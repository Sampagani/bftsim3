"""Maintenance d'une installation (étape 6) : sauvegarde, restauration, purge, page admin."""

from __future__ import annotations

import zipfile

import pytest

from bftsim3 import admin, jobs, store


@pytest.fixture()
def inst(tmp_path, monkeypatch):
    db = tmp_path / "data" / "bftsim.db"
    scn = tmp_path / "scenarios"
    monkeypatch.setenv("BFTSIM_DB", str(db))
    monkeypatch.setenv("BFTSIM_SCENARIOS", str(scn))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    scn.mkdir()
    (scn / "essai.yaml").write_text("schema: x\n", encoding="utf-8")
    store.enregistrer_utilisateur("chef@ferme.org", "admin")
    return tmp_path


def test_sauvegarde_puis_restauration(inst):
    dossier = inst / "sauvegardes"
    a1 = admin.sauvegarder(dossier)
    with zipfile.ZipFile(a1) as z:
        assert {"bftsim.db", "scenarios/essai.yaml", "LISEZMOI.txt"} <= set(z.namelist())

    # on abîme l'installation, puis on restaure
    store.supprimer_utilisateur("chef@ferme.org")
    store.enregistrer_utilisateur("intrus@x.org", "admin")
    (inst / "scenarios" / "essai.yaml").unlink()
    (inst / "scenarios" / "autre.yaml").write_text("schema: y\n", encoding="utf-8")
    sec = admin.restaurer(a1, dossier_securite=inst / "securite")
    assert store.role_de("chef@ferme.org") == "admin"
    assert store.role_de("intrus@x.org") is None
    assert sorted(f.name for f in (inst / "scenarios").glob("*.yaml")) == ["essai.yaml"]
    with zipfile.ZipFile(sec) as z:                        # l'état d'avant est conservé
        assert "scenarios/autre.yaml" in z.namelist()
    assert admin.verifier() == ["ok"]


def test_rotation_et_archive_refusee(inst):
    dossier = inst / "s"
    for i in range(4):
        (dossier / f"{admin.PREFIXE}2020010{i}-000000.zip").parent.mkdir(exist_ok=True)
        (dossier / f"{admin.PREFIXE}2020010{i}-000000.zip").write_bytes(b"")
    admin.sauvegarder(dossier, garder=2)
    restants = sorted(f.name for f in dossier.glob("*.zip"))
    assert len(restants) == 2 and restants[0].startswith(f"{admin.PREFIXE}20200103")

    mauvaise = inst / "mauvaise.zip"
    with zipfile.ZipFile(mauvaise, "w") as z:
        z.writestr("autre.txt", "x")
    with pytest.raises(ValueError):
        admin.restaurer(mauvaise)
    assert store.role_de("chef@ferme.org") == "admin"     # rien n'a changé


def test_purge_etat_et_ligne_de_commande(inst, capsys):
    vieux = jobs.soumettre("sensibilite", "v", {}, par="a@b.org")
    jobs._maj(vieux, statut="termine", fin="2020-01-01T00:00:00+00:00")
    attente = jobs.soumettre("sensibilite", "w", {}, par="a@b.org")
    recent = jobs.soumettre("sensibilite", "r", {}, par="a@b.org")
    jobs._maj(recent, statut="echec", fin="2999-01-01T00:00:00+00:00")
    assert admin.purger_calculs(30) == 1
    assert {j["id"] for j in jobs.lister()} == {attente, recent}

    e = admin.etat()
    assert e["tables"]["utilisateurs"] == 1 and e["tables"]["calculs"] == 2
    assert e["n_scenarios"] == 1 and len(e["empreinte_modele"]) == 12

    assert admin.main(["verifier"]) == 0
    assert admin.main(["restaurer", str(inst / "x.zip")]) == 2   # sans --oui : refus
    assert admin.main(["sauvegarder", str(inst / "s"), "--garder", "1"]) == 0
    assert admin.main(["etat"]) == 0
    assert "utilisateurs" in capsys.readouterr().out


def test_page_maintenance(inst):
    from streamlit.testing.v1 import AppTest

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("chef@ferme.org", "admin")
        dash._maintenance_page()

    at = AppTest.from_function(page, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    next(b for b in at.button if b.label == "Vérifier la base").click()
    at.run()
    assert not at.exception, at.exception
    assert any("Base saine" in s.value for s in at.success)
    next(b for b in at.button if b.label == "Préparer une sauvegarde").click()
    at.run()
    assert not at.exception, at.exception
    assert store.lire_journal()[0]["action"] == "sauvegarde téléchargée"

    def page_chercheur():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("c@x.org", "chercheur")
        dash._maintenance_page()

    at = AppTest.from_function(page_chercheur, default_timeout=60)
    at.run()
    assert at.error and "réservée" in at.error[0].value


def test_connexion_exigee_sans_auth(inst, monkeypatch):
    from streamlit.testing.v1 import AppTest

    from tests.test_acces import APP
    monkeypatch.setenv("BFTSIM_EXIGER_CONNEXION", "1")
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    assert not at.exception, at.exception
    assert at.error and "Connexion non configurée" in at.error[0].value
    assert not at.sidebar.expander                         # aucun réglage, aucune page


def test_sauvegarde_sans_base_refusee(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "absente.db"))
    with pytest.raises(FileNotFoundError):
        admin.sauvegarder(tmp_path / "s")
    assert not list((tmp_path / "s").glob("*.zip"))
    assert admin.main(["sauvegarder", str(tmp_path / "s")]) == 1
    assert admin.main(["restaurer", str(tmp_path / "rien.zip"), "--oui"]) == 1
    assert "Erreur" in capsys.readouterr().err


def test_suivi_des_sauvegardes_de_nuit(inst, monkeypatch):
    import os
    import time

    from streamlit.testing.v1 import AppTest

    dossier = inst / "nuit"
    monkeypatch.setenv("BFTSIM_SAUVEGARDES", str(dossier))

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("chef@ferme.org", "admin")
        dash._maintenance_page()

    def messages():
        at = AppTest.from_function(page, default_timeout=120)
        at.run()
        assert not at.exception, at.exception
        return " ".join(m.value for m in [*at.warning, *at.error, *at.success])

    assert admin.derniere_sauvegarde() is None
    assert "introuvable" in messages()                           # tâche de nuit pas installée
    dossier.mkdir()
    assert "Aucune sauvegarde de nuit" in messages()             # installée mais en échec
    a = admin.sauvegarder(dossier)
    if os.name != "nt":                                           # Windows ignore ces droits
        assert oct(a.stat().st_mode & 0o777) == "0o640"           # pas lisible par tous
    d = admin.derniere_sauvegarde()
    assert d["fichier"] == a.name and d["age_h"] < 1 and d["nombre"] == 1
    assert "Dernière sauvegarde de nuit : il y a" in messages()
    vieux = time.time() - 3 * 86400                               # tâche de nuit en panne
    os.utime(a, (vieux, vieux))
    assert "ne fonctionne plus" in messages()
