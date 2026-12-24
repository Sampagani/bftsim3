from bftsim3 import strategie as T


def _reg():
    return T.defaut()


def test_besoins_mix_b_2030_ordres_de_grandeur():
    reg = _reg()
    u = T.par_kg(T.REF_DEFAUT, reg["indices"])
    r = T.besoins(33_000, reg["mixes"]["B. Équilibré"], u, reg, T.REF_DEFAUT)
    assert 40_000 < r["aliment_t"] < 50_000
    assert 6 < r["usines"] < 9
    assert 60 < r["alevins_m"] < 80          # poissons de 498 g au scénario par défaut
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


def test_biofloc_pris_tel_quel_et_mis_a_l_echelle():
    """Le biofloc est le résultat du scénario sans recalcul ; la stratégie le multiplie."""
    reg = _reg()
    ref = T.REF_DEFAUT
    u = T.par_kg(ref, reg["indices"])
    assert abs(u["biofloc"]["aliment"] - ref.aliment_kg / ref.biomasse_finale_kg) < 1e-12
    assert abs(u["biofloc"]["fcr"] - ref.fcr) < 1e-12 and u["biofloc"]["survie"] == ref.survie
    tonnes = 10_000
    r = T.besoins(tonnes, {"biofloc": 100}, u, reg, ref)
    n = tonnes * 1000 / ref.biomasse_finale_kg
    b = r["par_systeme"]["biofloc"]
    assert abs(b["fois_scenario"] - n) < 1e-6
    assert abs(r["aliment_t"] - n * ref.aliment_kg / 1000) < 1e-6      # aliment = scénario × N
    assert "fonds_roulement_mda" not in r


def test_melasse_et_bicarbonate_du_scenario():
    reg = _reg()
    nom = "Mélasse (source de carbone)"
    # Scénario par défaut (carbone au besoin) : aucune mélasse, pas de ratio publié à la place.
    u = T.par_kg(T.REF_DEFAUT, reg["indices"])
    c0 = T.couts_par_kg(u, reg, T.REF_DEFAUT)["biofloc"]
    assert nom not in c0["postes"]
    assert abs(c0["quantites"]["Bicarbonate de sodium"][0]
               - T.REF_DEFAUT.bicarbonate_kg / T.REF_DEFAUT.biomasse_finale_kg) < 1e-9
    # Scénario avec mélasse : quantité par kg récolté = mélasse du scénario ÷ récolte.
    ref = T.S.Reference(**{**T.REF_DEFAUT.__dict__, "melasse_kg": 1000.0})
    c = T.couts_par_kg(T.par_kg(ref, reg["indices"]), reg, ref)["biofloc"]
    assert abs(c["quantites"][nom][0] - 1000.0 / ref.biomasse_finale_kg) < 1e-9
    assert nom in c["sources_q"]
    # Résultat sans dose connue : ratio publié du tableau.
    ref0 = T.S.Reference(**{**ref.__dict__, "melasse_kg": None})
    u0 = T.par_kg(ref0, reg["indices"])
    c3 = T.couts_par_kg(u0, reg, ref0)["biofloc"]
    assert abs(c3["quantites"][nom][0] - 0.37 * u0["biofloc"]["aliment"]) < 1e-9


def test_cycles_limites_par_les_jours_de_vide():
    reg = _reg()
    ref = T.REF_DEFAUT
    assert abs(T.cycles_effectifs("biofloc", reg, ref) - 365 / (180 + 15)) < 1e-9
    reg["parametres"]["jours_vide"] = 0
    assert T.cycles_effectifs("biofloc", reg, ref) == 2.0
    assert T.cycles_effectifs("etang_aere", reg, ref) == 1.0


def test_autres_investissements_sans_fonds_de_roulement():
    reg = _reg()
    ref = T.REF_DEFAUT
    u = T.par_kg(ref, reg["indices"])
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
    assert not any("roulement" in k for k in c1["postes"])
    assert abs(sum(c1["postes"].values()) - c1["total"]) < 1e-9          # coût = simple somme des postes
    reg["parametres"]["taux_interet_pct"] = 0.0
    c2 = T.couts_par_kg(u, reg, ref)["biofloc"]
    assert c2["postes"]["Terrain"] == 0
    db_reg = T.completer({"autres_invest": [{"nom": "Forage", "unite": "zz", "duree_ans": -3,
                                             "montant": {"biofloc": "abc"}}]})
    x = db_reg["autres_invest"][0]
    assert x["unite"] == "kg_an" and x["duree_ans"] == 0.0 and x["montant"]["biofloc"] == 0.0


def test_page_strategie_s_ouvre_et_recalcule(tmp_path, monkeypatch):
    """La page s'affiche sans erreur et montre le biofloc tel que simulé."""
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
    assert any("tel que simulé" in c.value for c in at.caption)
    at.segmented_control(key="sn_cout_sys").set_value("etang_aere").run()
    assert not at.exception, at.exception
    assert any("Relizane" in x.value for x in [*at.warning, *at.info])
    assert not any(b.label == "Stratégie nationale" for b in at.button)


def test_resultat_de_reference_choisi_en_haut_et_garde(tmp_path, monkeypatch):
    """Les résultats enregistrés sont proposés, reconnaissables, et le choix est gardé."""
    import pandas as pd
    from streamlit.testing.v1 import AppTest

    from bftsim3 import resultats
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "s.db"))
    data = {"frame": pd.DataFrame({"t": [0.0, 1.0]}), "stats": {"w_mean_g": 507.0}, "inputs": {},
            "eco": {}, "meta": {"duration_d": 180.0, "nan": 0}}
    sid, _ = resultats.enregistrer(data, {}, {"yaml": ""}, nom="bassin A", par="x")

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("chef@ferme.org", "admin")
        dash._strategie_page()

    at = AppTest.from_function(page, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    choix = at.selectbox(key="sn_ref0")
    assert choix.value == "defaut" and choix.options[0].startswith(f"n° {sid} · bassin A · 507 g")
    choix.set_value(str(sid)).run()
    assert not at.exception, at.exception
    assert T.charger()[0]["reference"] == str(sid)
    assert any("ne peut pas servir de référence" in w.value for w in at.warning)   # sans séries


def test_probiotique_compte_avec_son_prix():
    from dataclasses import replace
    from bftsim3.economics import compute_economics, run_from_config
    from bftsim3.scenario import ScenarioConfig
    cfg = ScenarioConfig(duration_d=6.0)
    sans = compute_economics(run_from_config(cfg), cfg)
    assert "probiotic" not in sans["costs"]
    cfg = replace(cfg, bio=replace(cfg.bio, probiotic_cfu_ml=cfg.bio.probiotic_full_cfu_ml),
                  eco=replace(cfg.eco, probiotic_per_kg=10.0))
    avec = compute_economics(run_from_config(cfg), cfg)
    kg = 2 * 3.0 * cfg.volume_m3 / 1000.0          # 6 jours, un apport tous les 3 jours
    assert abs(avec["inputs"]["probiotic_kg"] - kg) < 1e-9
    assert abs(avec["costs"]["probiotic"] - 10.0 * kg) < 1e-9
    ligne = next(x for x in T.INTRANTS_DEFAUT if x["nom"] == "Probiotiques")
    assert ligne["q"]["biofloc"] == 0.18 and ligne["prix"] > 0


def test_investissement_et_prix_saisis_gardes_meme_a_zero():
    d = T.defaut()
    d["fixes"]["biofloc"]["invest"] = 0.0
    d["fixes"]["ras_aere"]["duree_ans"] = 15.0
    d["prix_calcules"]["aliment"]["prix"]["biofloc"] = 0.0
    r = T.completer(d)
    assert r["fixes"]["biofloc"]["invest"] == 0.0 and r["fixes"]["ras_aere"]["duree_ans"] == 15.0
    assert r["prix_calcules"]["aliment"]["prix"]["biofloc"] == 0.0
    c = T.couts_par_kg(T.par_kg(T.REF_DEFAUT, r["indices"]), r, T.REF_DEFAUT)["biofloc"]["postes"]
    assert c["Investissement (remboursement et intérêts)"] == 0.0 and c["Entretien"] == 0.0
    assert c["Aliment"] == 0.0


def test_probiotique_ancienne_ligne_et_prix_sans_quantite():
    d = T.defaut()
    ligne = next(x for x in d["intrants"] if x["nom"] == "Probiotiques")
    ligne.update(prix=2000.0, q=dict.fromkeys(T.SYSTEMES, 0.0), source="Dose et prix du fournisseur")
    r = T.completer(d)
    assert next(x for x in r["intrants"] if x["nom"] == "Probiotiques")["q"]["biofloc"] == 0.18
    c = T.couts_par_kg(T.par_kg(T.REF_DEFAUT, r["indices"]), r, T.REF_DEFAUT)["biofloc"]["postes"]
    assert c["Probiotiques"] > 0
    ligne.update(source="mon fournisseur")
    assert T.prix_sans_quantite(T.completer(d)) == ["Probiotiques"]
    assert T.prix_sans_quantite(T.defaut()) == []


def test_enregistrer_puis_charger_garde_toutes_les_donnees(tmp_path):
    import json
    d = T.defaut()
    d["parametres"]["taux_interet_pct"] = 1.23
    d["cycles"]["biofloc"] = 3.0
    d["fixes"]["biofloc"].update(invest=0.0, duree_ans=7.0, t_par_ouvrier=9.0, unite="m3", source="x")
    d["prix_calcules"]["kwh"]["prix"]["ras_aere"] = 9.9
    d["intrants"][0]["prix"] = 11.0
    for x in d["intrants"]:
        x["auto"] = x.get("auto") or ""
    p = tmp_path / "s.db"
    T.enregistrer(d, "moi", p)
    r, _, _ = T.charger(p)
    for k in d:
        assert json.dumps(d[k], sort_keys=True) == json.dumps(r[k], sort_keys=True), k
