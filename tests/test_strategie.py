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
    assert tr[0] == (2026, 7_000) and tr[-1] == (2030, 40_000)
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
    assert abs(c1["biofloc"]["total"] - c0["biofloc"]["total"] - 2.0) < 1e-9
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
