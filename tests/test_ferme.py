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
    assert f["kla"] == pytest.approx(6.0) and f["echange_eau"] is True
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
    assert all(x["aliment_kg"] > 0 for x in c["consignes"])
    from bftsim3.fish import repas_selon_poids
    for x, w in zip(c["consignes"], c["series"]["poids_moyen"]):      # repas selon le poids du jour
        assert x["repas"] == len(x["heures_repas"]) == repas_selon_poids(w)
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
    mesures_j0 = [p["cle"] for p in ferme.prelevements(0) if not p["si_fait"]]
    assert mesures_j0[-2:] == ["poids_moyen", "n_peses"]
    si_fait = [p for p in ferme.prelevements(1) if p["si_fait"]]      # tous les jours
    assert {p["cle"] for p in si_fait} == {"carbone", "bicarbonate", "purge_m3", "echange_m3",
                                           "curage_m3", "sel_kg", "phosphore_g", "probiotique_g"}
    assert all("si fait" in p["quand"] for p in si_fait)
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

    from bftsim3 import comptes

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
    at.selectbox(key="gmail_ferme").set_value(ferme.fermes()[0])
    next(t for t in at.text_input if t.label == "Adresse Gmail").set_value("ali@gmail.com")
    next(b for b in at.button if b.label == "Enregistrer").click()
    at.run()
    assert not at.exception, at.exception
    assert [(g["email"], g["ferme"]) for g in comptes.gmails()] == [("ali@gmail.com", "Ferme du lac")]
    next(s for s in at.selectbox if s.label == "Ferme" and s.key is None).set_value(ferme.fermes()[0])
    next(t for t in at.text_input if t.label == "Nom de la personne" and t.key is None).set_value("Ali")
    next(b for b in at.button if b.label == "Générer le code").click()
    at.run()
    assert not at.exception, at.exception
    code = at.session_state["_dernier_code"][2]
    assert ferme.acces_par_code(code)["nom"] == "Ali"


def _fiche_calage(statut="valide", version=1):
    from bftsim3 import fiches

    with fiches._Db() as con:
        return int(con.execute(
            "INSERT INTO fiches_calage (nom, version, statut, bassin, empreinte_donnees, "
            "empreinte_modele, valeurs, details, donnees, params, cree_par, cree_le) "
            "VALUES ('Ferme A', ?, ?, 'B1', 'x', ?, ?, '{}', '{}', '{}', 't', '2026-01-01')",
            (version, statut, fiches.empreinte_modele(), '{"fish.f_floc_diet_max": 0.37}')).lastrowid)


def _params_du_plan(pid):
    import json

    with ferme._Db() as con:
        return json.loads(con.execute("SELECT params FROM plans WHERE id = ?",
                                      (pid,)).fetchone()["params"])


def test_fiche_de_calage_par_ferme(db):
    from bftsim3 import etudes, fiches

    f1 = ferme.creer_ferme("Ferme A")
    brouillon, valide = _fiche_calage("brouillon", 1), _fiche_calage("valide", 2)
    with pytest.raises(ValueError, match="validée"):
        ferme.choisir_fiche_calage(f1, brouillon)
    with pytest.raises(ValueError, match="introuvable"):
        ferme.choisir_fiche_calage(f1, 999)

    b0 = ferme.creer_bassin(f1, _fiche("Sans calage"))
    p0 = ferme.demander_plan(b0, par="t")
    assert ferme.plan_reference(b0)["fiche_calage"] is None

    ferme.choisir_fiche_calage(f1, valide)
    assert ferme.fiche_calage_de(f1)["id"] == valide
    b1 = ferme.creer_bassin(f1, _fiche("Calé"))
    p1 = ferme.demander_plan(b1, par="t")
    assert ferme.plan_reference(b1)["fiche_calage"] == {"nom": "Ferme A", "version": 2}
    chemins = etudes.chemins("fish.f_floc_diet_max", _params_du_plan(p1))
    assert chemins
    for c in chemins:
        v1, v0 = _params_du_plan(p1), _params_du_plan(p0)
        for k in c.split("."):
            v1, v0 = v1[k], v0[k]
        assert v1 == pytest.approx(0.37) and v0 != pytest.approx(0.37)

    fiches.changer_statut(valide, "retire", par="t")        # retirée : retour au non calé
    b2 = ferme.creer_bassin(f1, _fiche("Après retrait"))
    ferme.demander_plan(b2, par="t")
    assert ferme.plan_reference(b2)["fiche_calage"] is None
    ferme.choisir_fiche_calage(f1, None)
    assert ferme.fiche_calage_de(f1) is None


def test_ancienne_base_recoit_les_colonnes(db):
    import sqlite3

    con = sqlite3.connect(db / "f.db")
    con.execute("CREATE TABLE fermes (id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT NOT NULL "
                "UNIQUE, cree_le TEXT NOT NULL, cree_par TEXT NOT NULL DEFAULT '')")
    con.commit()
    con.close()
    f = ferme.creer_ferme("Ancienne")
    assert ferme.ferme(f)["fiche_calage_id"] is None


def test_page_fermes_calage(db):
    from streamlit.testing.v1 import AppTest

    f1 = ferme.creer_ferme("Ferme du lac")
    valide = _fiche_calage("valide", 1)

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("chef@ferme.org", "admin")
        dash._fermes_page()

    at = AppTest.from_function(page, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    sel_ferme = next(s for s in at.selectbox if s.label == "Ferme" and s.key is None
                     and "calage_ferme" in str(s.form_id))
    sel_ferme.set_value(ferme.ferme(f1))
    next(s for s in at.selectbox if s.label == "Fiche validée").set_value(valide)
    next(b for b in at.button if b.label == "Appliquer aux prochains plans").click()
    at.run()
    assert not at.exception, at.exception
    assert ferme.fiche_calage_de(f1)["id"] == valide
    assert any("Ferme A v1" in str(df.value) for df in at.dataframe)


def test_rappel_probiotique_et_chute_du_floc(db):
    from bftsim3 import suivi

    assert ferme.valider_fiche(_fiche())["probiotique_j"] == "7"
    with pytest.raises(ValueError, match="Rappel probiotique"):
        ferme.valider_fiche({**_fiche(), "probiotique_j": "10"})
    # Calendrier : rappel le jour 0 puis au rythme choisi, sans en faire une mesure manquante.
    rappel = lambda j, n=7: [p for p in ferme.prelevements(j, n) if p["rappel"]]   # noqa: E731
    assert [p["cle"] for p in rappel(0)] == ["probiotique_g"]
    assert rappel(7) and not rappel(8) and not rappel(7, 15) and rappel(15, 15)
    assert "rappel du probiotique" in rappel(14)[0]["quand"]

    fid = ferme.creer_ferme("Ferme R", par="a")
    b = ferme.creer_bassin(fid, {**_fiche("Quinze", recul=15), "probiotique_j": "15"})
    bb = ferme.bassin_de_ferme(b, fid)
    d = ferme.journee(bb, 15)
    assert d["rappels"] and "15 jours" in d["rappels"][0] and not d["actions_alerte"]
    assert not ferme.journee(bb, 7)["rappels"]
    # Le floc s'effondre : urgence le jour même, à la place du simple rappel.
    debut = date.fromisoformat(bb["fiche"]["mise_en_eau"])
    terrain.enregistrer(b, debut + timedelta(days=12), {"imhoff": 30}, par="t")
    terrain.enregistrer(b, debut + timedelta(days=15), {"imhoff": 8}, par="t")
    d = ferme.journee(bb, 15)
    assert any("floc s'effondre" in a for a in d["actions_alerte"]) and not d["rappels"]
    urg, rap = ferme.rappels_du_jour(b, debut + timedelta(days=15))
    assert urg and not rap
    etat = suivi.etat_bassin(bb)
    assert etat["niveau"] in ("orange", "rouge")
    assert any("floc s'effondre" in r for r in etat["raisons"])
    # Une baisse modérée n'est pas une chute.
    assert ferme.chute_du_floc({1: {"tss": 400}, 2: {"tss": 300}}, 2) is None


def test_prix_de_la_fiche(db):
    f = ferme.valider_fiche({**_fiche(), "carbone": "rice_bran", "prix_carbone": 0.9,
                             "prix_bicarbonate": 1.2, "prix_sel": 0.25, "charges_fixes": 40,
                             "prix_poisson": 30})
    eco = ferme.params_depuis_fiche(f)["sections"]["eco"]
    assert eco["rice_bran_per_kg"] == 0.9 and eco["alk_per_kg"] == 1.2
    assert eco["salt_per_kg"] == 0.25 and eco["fish_per_kg"] == 30
    assert ferme.params_depuis_fiche(f)["eco_opts"]["fixed_cost_per_d"] == 40


def test_relance_du_plan_montre_les_prix(db):
    """Phase C : le plan d'un bassin n'est relancé qu'après la fenêtre des prix."""
    from streamlit.testing.v1 import AppTest

    fid = ferme.creer_ferme("Ferme du lac")
    b = ferme.creer_bassin(fid, {**_fiche(), "prix_aliment": 150.0})

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("chef@ferme.org", "admin")
        dash._fermes_page()

    at = AppTest.from_function(page, default_timeout=120)
    at.run()
    next(x for x in at.button if x.label == "Relancer le calcul du plan").click()
    at.run()
    assert not at.exception, at.exception
    assert ferme.plan_reference(b) is None                   # rien de lancé avant de vérifier
    assert any("Prix d'exemple" in w.value and "Prix de vente du poisson" in w.value
               for w in at.warning)
    assert not any("Prix de l'aliment" in w.value for w in at.warning)   # saisi dans la fiche
    next(x for x in at.button if x.label == "Modifier").click()
    at.run()
    assert ferme.plan_reference(b) is None                   # « Modifier » ne lance rien
    next(x for x in at.button if x.label == "Relancer le calcul du plan").click()
    at.run()
    next(x for x in at.button if x.label == "Relancer avec ces prix").click()
    at.run()
    assert not at.exception, at.exception
    assert ferme.plan_reference(b)["statut"] == "calcul"


def test_plan_calcule_entre_au_journal_economique(db):
    from bftsim3 import journal_eco

    fid = ferme.creer_ferme("Ferme du lac")
    b = ferme.creer_bassin(fid, {**_fiche(duree=30), "prix_poisson": 4.5})
    ferme.demander_plan(b, par="chef@ferme.org")
    _calculer(b)
    (x,) = journal_eco.lire("chef@ferme.org")
    assert x["origine"] == "plan de bassin" and b in x["nom"]
    assert x["prix"]["Poisson vendu"] == 4.5 and x["duree_d"] == 30
    assert x["chiffre_affaires"] > 0


def test_fiche_preremplie_par_le_responsable_et_plan_fige(db, monkeypatch):
    """Phase E : fiche aux prix, à la monnaie et aux aliments du responsable ; plan figé."""
    from fastapi.testclient import TestClient

    from bftsim3 import aliments as al
    from bftsim3 import api, journal_eco, store

    monkeypatch.setattr(ferme, "params_depuis_fiche",
                        lambda f, precision="Standard", _o=ferme.params_depuis_fiche: _o(f, "Rapide"))
    chef = "chef@ferme.org"
    fid = ferme.creer_ferme("Ferme du lac", par=chef)
    store.enregistrer_prix(chef, {"f_price": 750.0, "fee_price": 160.0, "kwh_price": 12.0},
                           "DZD")
    ex = al.exemples(180.0)
    store.enregistrer_aliments(chef, aliments=ex, programme=[
        {"jusqu_a_g": 30.0, "aliment": ex[0]["nom"]},
        {"jusqu_a_g": None, "aliment": al.DEFAUT}])

    h = {"Authorization": "Bearer " + ferme.creer_acces(fid, "Ali")}
    cl = TestClient(api.app)
    schema = {c["cle"]: c["defaut"] for c in cl.get("/api/fiche", headers=h).json()}
    assert schema["monnaie"] == "DZD" and schema["prix_poisson"] == 750.0
    assert schema["prix_aliment"] == 160.0 and schema["prix_kwh"] == 12.0
    assert {c["cle"]: c["defaut"] for c in ferme.schema_fiche()}["monnaie"] == ""   # sans ferme

    r = cl.post("/api/bassins", json=_fiche(duree=30), headers=h)
    assert r.status_code == 201 and r.json()["monnaie"] == "DZD"
    b = r.json()["bassin"]
    fiche = ferme.bassin_de_ferme(b, None)["fiche"]
    assert fiche["aliments"]["programme"][0]["aliment"] == ex[0]["nom"]
    _calculer(b)
    resume = cl.get(f"/api/bassins/{b}/plan", headers=h).json()["contenu"]["resume"]
    assert resume["monnaie"] == "DZD"
    (j,) = journal_eco.lire()
    assert j["prix"]["Poisson vendu"] == 750.0 and j["monnaie"] == "DZD"
    assert [t["aliment"] for t in j["programme"]] == [ex[0]["nom"], al.DEFAUT]

    # Le responsable change ses prix : le plan déjà calculé ne bouge pas, un nouveau bassin suit.
    pid = int(ferme.plan_reference(b)["id"])
    store.enregistrer_prix(chef, {"f_price": 800.0}, "DZD")
    assert ferme.contenu_plan(pid)["resume"] == resume
    assert ferme.bassin_de_ferme(b, None)["fiche"]["prix_poisson"] == 750.0
    r2 = cl.post("/api/bassins", json=_fiche(nom="Bassin 2", duree=30), headers=h)
    assert ferme.bassin_de_ferme(r2.json()["bassin"], None)["fiche"]["prix_poisson"] == 800.0


def test_protocole_redonne_les_prelevements(db):
    """F10 : le protocole compact du plan suffit au téléphone pour retrouver chaque jour."""
    for tous_les in (7, 15):
        p = ferme.protocole(40, tous_les)
        assert p["rappel"] == ferme.texte_rappel_probiotique(tous_les)
        for j in range(40):
            attendu = ferme.prelevements(j, tous_les)
            rappel = j % tous_les == 0
            refait = [dict(p["mesures"][k], quand=p["quand_rappel"], rappel=True)
                      if k == "probiotique_g" and rappel else p["mesures"][k] for k in p["cles"][j]]
            assert refait == attendu, j


def test_code_tape_a_la_main(db):
    """Le code est reconnu en minuscules, sans tirets ou avec des espaces."""
    f = ferme.creer_ferme("Oasis")
    code = ferme.creer_acces(f, "Ali")
    assert ferme.acces_par_code(code)["ferme_id"] == f
    assert ferme.acces_par_code(code.lower())["ferme_id"] == f
    assert ferme.acces_par_code(code.replace("-", ""))["ferme_id"] == f
    assert ferme.acces_par_code(" " + code.replace("-", " ") + " ")["ferme_id"] == f
    assert ferme.acces_par_code("ABCDEF-ABCDEF-ABCDEF-ABCDE0") is None
    assert ferme.forme_code("autre jeton") == "autre jeton"


def test_plan_demande_le_bicarbonate(db):
    """Le bicarbonate compté par le calcul est aussi demandé à l'éleveur, jour par jour."""
    fid = ferme.creer_ferme("Ferme A")
    b = ferme.creer_bassin(fid, _fiche())
    ferme.demander_plan(b, par="t", precision="Rapide")
    _calculer(b)
    c = ferme.contenu_plan(ferme.plan_reference(b)["id"])
    assert min(x for x in c["series"]["alk"] if x is not None) >= 99.0
    jours = [x for x in c["consignes"] if x.get("bicarbonate_kg")]
    volume = ferme.bassin_de_ferme(b, fid)["fiche"]["volume_m3"]
    assert jours and all(x["bicarbonate_kg"] * 1000 / volume >= 4.9 for x in jours)
    t = next(t for t in ferme.taches(jours[0]["j"], jours[0]) if t["id"] == "apport-bicarbonate_kg")
    assert t["quantite"] == jours[0]["bicarbonate_kg"] and t["cles"] == ["bicarbonate"]
    # un plan d'avant (sans cette consigne) ne crée pas de tâche
    ancien = {k: v for k, v in jours[0].items() if k != "bicarbonate_kg"}
    assert all(t["id"] != "apport-bicarbonate_kg" for t in ferme.taches(ancien["j"], ancien))


def test_petites_doses_de_bicarbonate_reportees():
    import numpy as np
    import pandas as pd
    t = np.arange(0, 4.01, 0.25)
    colonnes = {col for _, col, _, _ in ferme.SERIES}
    data = {"t": t, "ration_kg": t, "fcr_dist": t, "eco": {}, "meta": {},
            "frame": pd.DataFrame({c: np.ones(len(t)) for c in colonnes}),
            "actions": [{"t_d": j + 0.5, "kind": "bicarbonate", "amount_kg": kg}
                        for j, kg in enumerate((0.1, 0.2, 0.3, 2.0))]}
    plan = ferme.construire_plan(data, 4, (8.0,), "Mélasse", 100.0)      # seuil : 0,5 kg
    assert [c.get("bicarbonate_kg") for c in plan["consignes"]] == [None, None, 0.6, 2.0]


def test_plan_donne_l_aliment_distribue(db):
    """Point 97 : les kilos du plan sont ceux que le modèle distribue (et fait payer) ; les
    redonner jour par jour au modèle rend le poids annoncé."""
    from bftsim3 import dashboard_advanced as d
    f = ferme.valider_fiche({**_fiche(duree=40), "temperature_c": 24, "n_poissons": 5000,
                             "poids_initial_g": 60})
    params = ferme.params_depuis_fiche(f, "Rapide")
    data, _ = d._simulate(params, params["yaml"])
    plan = ferme.construire_plan(data, 40, (8.0, 12.5, 17.0), "Mélasse", 50.0)
    s, r = data["stats"], plan["resume"]
    assert s["feed_nominal_kg"] > 1.02 * s["feed_kg"]                  # il y a bien une perte
    assert r["aliment_total_kg"] == pytest.approx(s["feed_nominal_kg"], abs=0.1)
    assert r["aliment_total_kg"] == pytest.approx(data["eco"]["inputs"]["feed_kg"], abs=0.1)
    assert r["fcr"] == pytest.approx(s["fcr_nominal"], abs=0.002)
    params["engine_opts"]["ration_imposee_kg_j"] = [c["aliment_kg"] for c in plan["consignes"]]
    rejoue, _ = d._simulate(params, params["yaml"])
    assert rejoue["stats"]["w_mean_g"] == pytest.approx(s["w_mean_g"], rel=0.02)


def test_plan_ne_demande_pas_plus_que_l_appetit(db):
    """Point 3 : eau froide ou bassin chargé, la ration s'arrête à ce que les poissons mangent ;
    l'aliment perdu revient à la perte normale et l'eau est plus propre (la croissance baisse :
    dans le modèle, l'aliment perdu nourrit aussi le floc)."""
    from bftsim3 import dashboard_advanced as d
    f = ferme.valider_fiche({**_fiche(duree=40), "temperature_c": 23, "n_poissons": 5000,
                             "poids_initial_g": 60})
    params = ferme.params_depuis_fiche(f, "Rapide")
    assert params["sections"]["fish"]["ration_appetit_on"] is True
    avec, _ = d._simulate(params, params["yaml"])
    params["sections"]["fish"]["ration_appetit_on"] = False
    sans, _ = d._simulate(params, params["yaml"])
    a, s = avec["stats"], sans["stats"]
    assert 0.8 * s["w_mean_g"] < a["w_mean_g"] < s["w_mean_g"]
    assert avec["frame"]["o2"].min() > sans["frame"]["o2"].min()
    assert 1.0 - a["feed_kg"] / a["feed_nominal_kg"] < 0.12
    assert a["feed_nominal_kg"] < 0.9 * s["feed_nominal_kg"]


@pytest.mark.parametrize(("mesures", "attendu", "interdit"), [
    ({"ph": 8.9}, "pH trop haut : n'ajoutez ni bicarbonate", "pH bas"),            # point 95
    ({"ph": 6.1}, "pH bas : ajoutez du bicarbonate", "pH trop haut"),
    ({"alk": 40.0}, "pH bas : ajoutez du bicarbonate", "pH trop haut"),
    ({"morts": 400.0}, "Mortalité anormale", None),                                # point 92
    ({"temp": 15.0}, "Eau trop froide", "Eau trop chaude"),
    ({"temp": 38.0}, "Eau trop chaude", "Eau trop froide"),
    ({"no3": 800.0}, "Nitrate haut", None),                                        # point 30
    ({"tss": 700.0}, "MES hautes", None),
    ({"morts": 10.0, "temp": 28.0, "no3": 250.0, "ph": 7.4, "tss": 500.0}, None, None),  # normal
])
def test_alertes_et_conseils_du_jour(db, mesures, attendu, interdit):
    fid = ferme.creer_ferme("Ferme A")
    b = ferme.creer_bassin(fid, _fiche())                             # 2 000 poissons, MES visées 400, alerte à 500
    terrain.enregistrer(b, date.today(), mesures, par="t")
    d = ferme.journee(ferme.bassin_de_ferme(b, fid), 3)
    if attendu is None:
        assert d["alertes"] == [] and d["actions_alerte"] == []
    else:
        assert d["alertes"] and any(attendu in a for a in d["actions_alerte"])
        assert interdit is None or not any(interdit in a for a in d["actions_alerte"])


def test_seuils_propres_au_bassin():
    """Point 93 : l'alerte MES reste au-dessus de la cible de purge choisie dans la fiche."""
    r = ferme.reperes_bassin({"n_poissons": 2000, "mes_cible": 650})
    assert r["tss"]["haut"] == 780 and r["morts"]["haut"] == 10
    r = ferme.reperes_bassin({"n_poissons": 100, "mes_cible": 300})
    assert r["tss"]["haut"] == 500 and r["morts"]["haut"] == 5


def _donnees(jours_calcules, duree=4, **meta):
    import numpy as np
    import pandas as pd
    t = np.arange(0, jours_calcules + 0.01, 0.25)
    return {"t": t, "ration_kg": t, "fcr_dist": t, "eco": {}, "meta": meta,
            "frame": pd.DataFrame({c: np.ones(len(t)) for c in {x[1] for x in ferme.SERIES}}),
            "actions": [{"t_d": 1.0, "kind": "sludge_drain", "amount_m3": 0.4, "amount_kg_ms": 8.0}]}


def test_plan_incomplet_refuse(db, monkeypatch):
    """Point 64 : un calcul arrêté avant la fin ne devient jamais un plan prêt."""
    with pytest.raises(ValueError, match="arrêté au jour 2 sur 4"):
        ferme.construire_plan(_donnees(2), 4, (8.0,), "Mélasse")
    with pytest.raises(ValueError, match="plan refusé"):
        ferme.construire_plan(_donnees(4, nan=3), 4, (8.0,), "Mélasse")
    from bftsim3 import dashboard_advanced as d
    b = ferme.creer_bassin(ferme.creer_ferme("Ferme A"), _fiche())
    ferme.demander_plan(b, par="t", precision="Rapide")
    monkeypatch.setattr(d, "_simulate", lambda *a, **k: (_donnees(12), {}))
    with pytest.raises(SystemExit):                          # le processus de calcul finit en échec
        _calculer(b)
    ref = ferme.plan_reference(b)
    assert ref["statut"] == "echec" and "arrêté au jour 12 sur 30" in ref["message"]


def test_curage_demande_en_m3_comme_il_est_note(db):
    """Point 94 : même unité pour la consigne et la mesure ; un ancien plan est converti."""
    import json
    plan = ferme.construire_plan(_donnees(4), 4, (8.0,), "Mélasse")
    c = plan["consignes"][1]
    assert c["curage_m3"] == 0.4 and c["curage_boues_kg"] == 8.0
    t = next(x for x in ferme.taches(1, c) if x["id"] == "apport-curage_m3")
    assert t["quantite"] == 0.4 and t["unite"] == terrain.PAR_CLE["curage_m3"].unite == "m³"
    b = ferme.creer_bassin(ferme.creer_ferme("Ferme A"), _fiche(duree=30))
    pid = ferme.demander_plan(b, par="t")
    del c["curage_m3"]                                       # plan calculé par une version d'avant
    with ferme._Db(None) as con:
        con.execute("UPDATE plans SET statut = 'pret', contenu = ? WHERE id = ?",
                    (json.dumps(plan), pid))
    assert ferme.contenu_plan(pid)["consignes"][1]["curage_m3"] == 0.4


def test_bassin_de_l_app_s_ouvre_et_se_compare_comme_un_scenario(db):
    """Le plan calculé entre dans Résultats enregistrés ; il se compare, avec ou sans variante."""
    from streamlit.testing.v1 import AppTest

    from bftsim3 import dashboard_advanced as d
    from bftsim3 import resultats as sims

    f = ferme.creer_ferme("Ferme A")
    b = ferme.creer_bassin(f, ferme.valider_fiche(
        {**_fiche(duree=30), "eau_depart": "neuve", "prix_probiotique": 10}))
    ferme.demander_plan(b, par="a", precision="Rapide")
    _calculer(b)
    resume = ferme.contenu_plan(ferme.plan_reference(b)["id"])["resume"]
    sid = ferme.resultat_du_bassin(b)
    data, cfgp, fiche = sims.charger(sid)
    assert fiche["nom"] == "Ferme A · Bassin 1" and "app" in fiche["note"]
    assert data["eco"]["net_margin"] == pytest.approx(resume["marge"], abs=0.6)
    assert float(data["frame"]["w"].iloc[-1]) == pytest.approx(resume["poids_final_g"], abs=0.01)

    # Résultat effacé, ou plan d'avant : refait à l'identique, sans toucher au plan.
    sims.supprimer(sid)
    assert ferme.resultat_du_bassin(b) is None
    refait = sims.charger(ferme.calculer_resultat(b))
    assert refait[0]["eco"]["net_margin"] == pytest.approx(data["eco"]["net_margin"])
    assert ferme.calculer_resultat(b) == refait[2]["id"]

    # Une variante ne change que son réglage : l'eau neuve et l'aération du bassin restent.
    p = ferme.plan_calcule(b)["params"]
    v = d._variante_de_params(p, "n_fish", 3000.0)
    assert v["top"].pop("n_fish") == 3000.0 and p["top"].pop("n_fish") == 2000.0
    assert v == p and v["top"]["init"] and v["sections"]["bio"]["kla_boost_max"] == 0.0

    def ecran(nom):
        import streamlit as st

        import bftsim3.dashboard_advanced as d
        st.session_state["_acces"] = ("ch@x.org", "chercheur")
        getattr(d, nom)()

    # Résultats enregistrés : visible, et ouvert directement depuis Suivi des bassins.
    at = AppTest.from_function(ecran, args=("_resultats_page",), default_timeout=120)
    at.session_state["res_ouvrir"] = refait[2]["id"]
    at.run()
    assert not at.exception, at.exception
    assert "App (bassin)" in list(at.dataframe[0].value["Auteur"])
    assert any("Ferme A · Bassin 1" in x.value for x in at.subheader)

    # Comparer : le bassin et sa variante, sans recalculer le bassin.
    at = AppTest.from_function(ecran, args=("_comparer_page",), default_timeout=120).run()
    nom = "Bassin · Ferme A · Bassin 1"
    at.multiselect(key="cmp_choix").set_value([nom])
    at.selectbox(key="var_base").set_value(nom)
    at.selectbox(key="var_cle").set_value("n_fish").run()
    at.number_input(key="var_val::n_fish").set_value(3000.0)
    next(x for x in at.button if x.label == "Ajouter la variante").click().run()
    next(x for x in at.button if x.label.startswith("Comparer (2")).click().run()
    assert not at.exception, at.exception
    next(x for x in at.button if x.label == "Calculer ce qui manque (1)").click().run()
    assert not at.exception, at.exception
    entrees = at.dataframe[0].value
    assert list(entrees["entrée"]) == ["Nombre de poissons"]
    assert any("résultat enregistré" in c.value for c in at.caption)

    # Suivi des bassins propose l'ouverture ; un résultat effacé se rajoute d'un clic.
    at = AppTest.from_function(ecran, args=("_suivi_page",), default_timeout=120)
    at.session_state["suivi_bassin"] = b
    at.run()
    assert not at.exception, at.exception
    assert any(x.label == "Ouvrir les résultats complets" for x in at.button)
    vues = {(x["Caractéristique"], x["Valeur"])
            for x in ferme.fiche_lisible(ferme.bassin_de_ferme(b, None)["fiche"])}
    assert {("Nombre de poissons mis en charge", "2 000 poissons"), ("Volume d'eau", "50 m³"),
            ("Eau du bassin au jour 0", "Eau neuve, sans floc")} <= vues
    assert any("Fiche du bassin" in x.label for x in at.expander)
    sims.supprimer(refait[2]["id"])
    at = AppTest.from_function(ecran, args=("_resultats_page",), default_timeout=120).run()
    next(x for x in at.button if x.label == "Ajouter ces bassins (1)").click().run()
    assert not at.exception, at.exception
    assert ferme.resultat_du_bassin(b) is not None
