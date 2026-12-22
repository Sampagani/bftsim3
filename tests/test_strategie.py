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
    reg["parametres"]["prix_aliment_da_kg"] = 340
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
