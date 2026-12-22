from bftsim3 import strategie as T


def _reg():
    return T.defaut()


def test_besoins_mix_b_2030_ordres_de_grandeur():
    reg = _reg()
    u = T.par_kg(T.REF_DEFAUT, reg["indices"])
    r = T.besoins(33_000, reg["mixes"]["B. Équilibré"], u, reg, T.REF_DEFAUT)
    assert 40_000 < r["aliment_t"] < 50_000
    assert 6 < r["usines"] < 9
    assert 45 < r["alevins_m"] < 60
    assert 1_000 < r["surface_ha"] < 1_200
    assert abs(sum(x["tonnes"] for x in r["par_systeme"].values()) - 33_000) < 1


def test_parts_ramenees_a_100_et_prix_modifiables():
    reg = _reg()
    u = T.par_kg(T.REF_DEFAUT, reg["indices"])
    a = T.besoins(10_000, {"biofloc": 50, "etang_aere": 50}, u, reg, T.REF_DEFAUT)
    b = T.besoins(10_000, {"biofloc": 1, "etang_aere": 1}, u, reg, T.REF_DEFAUT)
    assert abs(a["aliment_t"] - b["aliment_t"]) < 1e-6
    reg["prix_calcules"]["aliment"]["prix"] = dict.fromkeys(T.SYSTEMES, 340.0)
    c = T.besoins(10_000, {"biofloc": 50, "etang_aere": 50}, u, reg, T.REF_DEFAUT)
    assert abs(c["cout_aliment_mda"] - 2 * a["cout_aliment_mda"]) < 1e-9


def test_trajectoire_et_stockage(tmp_path):
    reg = _reg()
    tr = T.trajectoire(reg)
    assert tr[0] == (2023, 7_000) and tr[-1] == (2030, 40_000)
    reg["parametres"]["annee_actuelle"] = 2026
    assert T.trajectoire(reg)[0] == (2026, 7_000)
    db = tmp_path / "t.db"
    assert T.charger(db)[1] == ""
    reg["parametres"]["prime_da_kg"] = 80
    reg["mixes"] = {"Ma stratégie": {"etang_aere": 100}}
    T.enregistrer(reg, par="a@b.c", path=db)
    r2, quand, par = T.charger(db)
    assert r2["parametres"]["prime_da_kg"] == 80 and list(r2["mixes"]) == ["Ma stratégie"] and par == "a@b.c"
    T.reinitialiser(db)
    assert T.charger(db)[0]["parametres"]["prime_da_kg"] == 50


def test_couts_detailles_intrant_ajoute_et_investissement():
    reg = _reg()
    u = T.par_kg(T.REF_DEFAUT, reg["indices"])
    c0 = T.couts_par_kg(u, reg, T.REF_DEFAUT)
    for s in T.SYSTEMES:
        assert abs(sum(c0[s]["postes"].values()) - c0[s]["total"]) < 1e-9
        assert c0[s]["postes"]["Aliment"] > 0 and c0[s]["postes"]["Main-d'œuvre"] > 0
    # Un intrant ajouté par l'utilisateur : 2 DA par kg de poisson, en biofloc seulement.
    reg["intrants"].append({"nom": "Gasoil", "unite": "L", "prix": 2.0, "base": "par_kg_poisson",
                            "q": {"biofloc": 1.0}, "statut": "hypothèse", "source": "test"})
    reg = T.completer(reg)
    c1 = T.couts_par_kg(u, reg, T.REF_DEFAUT)
    assert abs(c1["biofloc"]["postes"]["Gasoil"] - 2.0) < 1e-9
    assert c1["etang_aere"]["total"] == c0["etang_aere"]["total"]
    # Sans intérêt, l'investissement est remboursé à parts égales sur la durée.
    assert T.annuite(0, 10) == 0.1 and T.annuite(6, 10) > 0.1
    r = T.besoins(10_000, {"ras_aere": 100}, u, reg, T.REF_DEFAUT)
    assert abs(r["investissement_mda"] - 10_000 * 1000 * 399.0 / 1e9) < 1e-6
    assert abs(r["cout_kg"] - c1["ras_aere"]["total"]) < 1e-6


def test_anciens_prix_enregistres_repris(tmp_path):
    vieux = {"parametres": {"prix_aliment_da_kg": 200.0, "prix_alevin_da": 15.0, "prime_da_kg": 50}}
    reg = T.completer(vieux)
    assert reg["prix_calcules"]["aliment"]["prix"]["ras_aere"] == 200.0
    assert reg["prix_calcules"]["alevins"]["prix"]["biofloc"] == 15.0
    db = tmp_path / "t.db"
    reg["intrants"] = reg["intrants"][:1]
    T.enregistrer(reg, par="a@b.c", path=db)
    assert [x["nom"] for x in T.charger(db)[0]["intrants"]] == [reg["intrants"][0]["nom"]]


def test_biofloc_valeurs_publiees_ou_simulateur():
    reg = _reg()
    ref = T.REF_DEFAUT
    sim = T.par_kg(ref, reg["indices"], biofloc={**reg["biofloc"], "mode": "simulateur"})
    ter = T.par_kg(ref, reg["indices"], biofloc=reg["biofloc"])
    assert abs(sim["biofloc"]["fcr"] - ref.fcr) < 1e-9 and abs(ter["biofloc"]["fcr"] - 1.4) < 1e-9
    gain = 1 - ref.biomasse_initiale_kg / ref.biomasse_finale_kg
    assert abs(ter["biofloc"]["aliment"] - 1.4 * gain) < 1e-9 and ter["biofloc"]["survie"] == 0.90
    assert ter["biofloc"]["aliment"] > sim["biofloc"]["aliment"]
    assert ter["ras_aere"] == sim["ras_aere"]
    # Valeurs saisies hors bornes ramenées dans les bornes.
    r = T.completer({"biofloc": {"mode": "xx", "fcr": 99, "survie": -1}})
    assert r["biofloc"]["mode"] == "terrain" and r["biofloc"]["fcr"] == 5.0 and r["biofloc"]["survie"] == 0.05


def test_melasse_et_bicarbonate_du_simulateur():
    reg = _reg()
    ref = T.REF_DEFAUT
    u = T.par_kg(ref, reg["indices"], biofloc=reg["biofloc"])
    c = T.couts_par_kg(u, reg, ref)["biofloc"]
    nom = "Mélasse (source de carbone)"
    assert abs(c["quantites"][nom][0] - ref.melasse_kg / ref.aliment_kg * u["biofloc"]["aliment"]) < 1e-9
    assert nom in c["sources_q"]
    reg["biofloc"]["intrants_simulateur"] = False
    c2 = T.couts_par_kg(u, reg, ref)["biofloc"]
    assert abs(c2["quantites"][nom][0] - 0.37 * u["biofloc"]["aliment"]) < 1e-9
    # Résultat sans dose connue : ratio publié du tableau.
    reg["biofloc"]["intrants_simulateur"] = True
    ref0 = T.S.Reference(**{**ref.__dict__, "melasse_kg": 0.0})
    c3 = T.couts_par_kg(u, reg, ref0)["biofloc"]
    assert abs(c3["quantites"][nom][0] - 0.37 * u["biofloc"]["aliment"]) < 1e-9


def test_cycles_limites_par_les_jours_de_vide():
    reg = _reg()
    ref = T.REF_DEFAUT
    assert abs(T.cycles_effectifs("biofloc", reg, ref) - 365 / (180 + 15)) < 1e-9
    reg["parametres"]["jours_vide"] = 0
    assert T.cycles_effectifs("biofloc", reg, ref) == 2.0
    assert T.cycles_effectifs("etang_aere", reg, ref) == 1.0


def test_autres_investissements_et_fonds_de_roulement():
    reg = _reg()
    ref = T.REF_DEFAUT
    u = T.par_kg(ref, reg["indices"], biofloc=reg["biofloc"])
    c0 = T.couts_par_kg(u, reg, ref)["biofloc"]
    serre, terrain = reg["autres_invest"][0], reg["autres_invest"][2]
    serre["montant"]["biofloc"] = 10_000.0          # DA par m³ de bassin
    terrain["montant"]["biofloc"] = 50.0            # DA par kg/an, non amorti
    reg = T.completer(reg)
    c1 = T.couts_par_kg(u, reg, ref)["biofloc"]
    cap = T.capacite_kg_an("biofloc", u, reg, ref=ref)["m3"]
    p = reg["parametres"]
    assert abs(c1["invest_kg_an"] - c0["invest_kg_an"] - 10_000 / cap - 50.0) < 1e-6
    assert abs(c1["postes"][serre["nom"]] - 10_000 / cap * (T.annuite(p["taux_interet_pct"], 10)
                                                            + p["entretien_pct"] / 100)) < 1e-6
    assert abs(c1["postes"]["Terrain"] - 50.0 * p["taux_interet_pct"] / 100) < 1e-9
    assert c1["postes"]["Intérêts du fonds de roulement"] > 0
    reg["parametres"]["taux_interet_pct"] = 0.0
    c2 = T.couts_par_kg(u, reg, ref)["biofloc"]
    assert c2["postes"]["Intérêts du fonds de roulement"] == 0 and c2["postes"]["Terrain"] == 0
    r = T.besoins(10_000, {"biofloc": 100}, u, reg, ref)
    assert abs(r["fonds_roulement_mda"] - 10_000 * 1000 * c2["fonds_roulement_kg_an"] / 1e9) < 1e-9
    db_reg = T.completer({"autres_invest": [{"nom": "Forage", "unite": "zz", "duree_ans": -3,
                                             "montant": {"biofloc": "abc"}}]})
    x = db_reg["autres_invest"][0]
    assert x["unite"] == "kg_an" and x["duree_ans"] == 0.0 and x["montant"]["biofloc"] == 0.0


def test_page_strategie_s_ouvre_et_recalcule(tmp_path, monkeypatch):
    """La page s'affiche sans erreur ; passer le biofloc au simulateur change le coût affiché."""
    from streamlit.testing.v1 import AppTest

    from bftsim3 import store
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "data" / "bftsim.db"))
    monkeypatch.setenv("BFTSIM_SCENARIOS", str(tmp_path / "scenarios"))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    (tmp_path / "scenarios").mkdir()
    store.enregistrer_utilisateur("chef@ferme.org", "admin")

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("chef@ferme.org", "admin")
        dash._strategie_page()

    at = AppTest.from_function(page, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    assert any("essais publiés" in c.value for c in at.caption)
    at.segmented_control(key="sn_cout_sys").set_value("etang_aere").run()
    assert not at.exception, at.exception
    assert any("Relizane" in x.value for x in [*at.warning, *at.info])
    at.segmented_control(key="sn_bmode0").set_value("simulateur").run()
    assert not at.exception, at.exception
    assert any("(simulateur)" in c.value for c in at.caption)
    assert not any(b.label == "Stratégie nationale" for b in at.button)
