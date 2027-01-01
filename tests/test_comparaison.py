"""Comparaison de scénarios (étape 3 de l'interface)."""

from __future__ import annotations

from pathlib import Path

import math

import pytest

from bftsim3 import comparaison as cmp
from bftsim3 import store


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "c.db"))


def test_variante_ne_change_qu_une_valeur_et_indicateurs():
    import bftsim3.dashboard_advanced as dash
    variantes = [{"nom": "ration 0,9", "base": dash.DEFAULT_SCENARIO, "cle": "ration",
                  "valeur": 0.9, "avant": 0.82}]
    demande = dash._params_compares([dash.DEFAULT_SCENARIO], variantes, 10, "Rapide")
    ecarts = cmp.ecarts_reglages(demande)
    assert set(ecarts["réglage"]) == {"sections.fish.feed_frac", "sections.pilot.feed_frac_base"}
    assert all(p["top"]["duration_d"] == 10.0 for _, p in demande)

    res = []
    for nom, params in demande:
        data, cfgp = dash._simulate(params, params["yaml"])
        res.append((nom, cmp.indicateurs(data, cfgp)))
    for _, ind in res:
        assert set(ind) == {k for k, *_ in cmp.INDICATEURS}
        assert ind["w_final"] > 10.0 and 0.0 < ind["survie"] <= 100.0
    assert res[1][1]["aliment"] > res[0][1]["aliment"]           # plus de ration = plus d'aliment

    df = cmp.tableau_indicateurs(res)
    ligne = df[df["indicateur"].str.startswith("Aliment")].iloc[0]
    attendu = 100.0 * (res[1][1]["aliment"] - res[0][1]["aliment"]) / res[0][1]["aliment"]
    assert ligne["écart ration 0,9 (%)"] == pytest.approx(attendu)


def test_meilleur_et_egalites():
    a = {k: 1.0 for k, *_ in cmp.INDICATEURS}
    b = dict(a, w_final=2.0, fcr=0.5)
    best = cmp.meilleur([("A", a), ("B", b)])
    assert best == {"w_final": "B", "fcr": "B"}                  # égalités : pas de gagnant
    assert math.isnan(cmp.tableau_indicateurs([("A", dict(a, marge=0.0)),
                                               ("B", b)]).iloc[6]["écart B (%)"])


def test_page_comparer(db):
    from streamlit.testing.v1 import AppTest

    def page():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("ch@x.org", "chercheur")
        dash._comparer_page()

    at = AppTest.from_function(page, default_timeout=180)
    at.run()
    assert not at.exception, at.exception
    at.number_input(key="var_val::ration").set_value(0.9)
    next(b for b in at.button if b.label == "Ajouter la variante").click()
    at.run()
    assert len(at.session_state["variantes"]) == 1
    for tg in at.toggle:
        if tg.label.startswith("Même "):
            tg.set_value(True)
    at.run()
    at.select_slider[0].set_value(10)
    at.select_slider[1].set_value("Rapide")
    def cliquer(debut):
        next(b for b in at.button if b.label.startswith(debut)).click()
        at.run()
        assert not at.exception, at.exception
    from bftsim3 import resultats as sims
    cliquer("Comparer")                          # comparer ne calcule rien
    assert not at.dataframe and not sims.lister()
    assert any("Rien n'a été calculé" in w.value for w in at.warning)
    cliquer("Calculer ce qui manque (2)")
    assert len(at.dataframe) == 2                                 # indicateurs + écarts
    assert store.lire_journal()[0]["action"] == "comparaison"
    assert not sims.lister()                   # comparer n'ajoute aucun résultat
    assert any("calculé ici, non enregistré" in c.value for c in at.caption)
    import bftsim3.dashboard_advanced as dash    # comme la page Simulation
    (_, p), = dash._params_compares([dash.DEFAULT_SCENARIO], [], 10, "Rapide", "ch@x.org")
    sims.enregistrer(*dash._simulate(p, p["yaml"]), p, nom="S", par="ch@x.org")
    cliquer("Comparer")                          # deuxième fois : seule la variante manque
    cliquer("Calculer ce qui manque (1)")
    assert len(sims.lister()) == 1
    assert any(c.value.count("sans recalcul") == 1 and "variante calculée" in c.value
               for c in at.caption)


def test_operateur_sans_comparaison():
    assert "comparer" not in store.DROITS["operateur"]
    assert "comparer" in store.DROITS["chercheur"]


def test_moyenne_journaliere_et_couleurs():
    import numpy as np
    t = np.append(np.arange(0, 3, 1 / 24), 3.0)                 # + instant final isolé
    y = 5 + np.sin(2 * np.pi * t)                                # cycle jour/nuit pur
    tj, yj = cmp.moyenne_journaliere(t, y)
    assert list(tj) == [0.5, 1.5, 2.5] and np.allclose(yj, 5.0)
    spec = cmp.spec_superposee([("A", t, y), ("B", t, y)], "", journalier=True)
    assert len(spec["series"][0]["data"]) == 3 and len(set(spec["color"])) == 4


def test_monnaies_dans_la_comparaison():
    assert cmp.monnaie_commune(["DZD", "DZD"]) == "DZD"
    assert cmp.monnaie_commune(["DZD", "EUR"]) is None
    assert cmp.monnaie_commune(["", ""]) is None                 # ancien résultat : non précisée
    a = {k: 1.0 for k, *_ in cmp.INDICATEURS}
    b = dict(a, marge=5.0, cout_kg=0.5, w_final=2.0)
    assert set(cmp.meilleur([("A", a), ("B", b)])) >= {"marge", "cout_kg"}
    sans = cmp.meilleur([("A", a), ("B", b)], ignorer=cmp.MONETAIRES)
    assert "marge" not in sans and "cout_kg" not in sans and sans["w_final"] == "B"
    lib = list(cmp.tableau_indicateurs([("A", a), ("B", b)], "TND")["indicateur"])
    assert "Marge (TND)" in lib and "Coût par kg de poisson (TND/kg)" in lib
    lib = list(cmp.tableau_indicateurs([("A", a), ("B", b)])["indicateur"])
    assert "Marge (monnaie)" in lib
    assert not any("u. éco" in x for x in lib)


def test_comparer_avec_mes_prix_et_monnaie(db):
    import bftsim3.dashboard_advanced as dash
    store.enregistrer_prix("ch@x.org", {"f_price": 750.0, "fee_price": 160.0}, "DZD")
    (_, p), = dash._params_compares([dash.DEFAULT_SCENARIO], [], 10, "Rapide", "ch@x.org")
    assert p["monnaie"] == "DZD" and p["sections"]["eco"]["fish_per_kg"] == 750.0
    (_, p0), = dash._params_compares([dash.DEFAULT_SCENARIO], [], 10, "Rapide")
    assert p0["monnaie"] == "" and p0["sections"]["eco"]["fish_per_kg"] != 750.0
    data, _ = dash._simulate(p, p["yaml"])
    assert cmp.monnaie_de(data) == "DZD"


def test_entrees_modifiees_libelles_lisibles():
    from bftsim3 import comparaison as cmp
    a = {"yaml": "x", "top": {"t_c": 28.0, "n_fish": 5600.0}, "sections": {"pilot": {"enabled": True}}}
    b = {"yaml": "y", "top": {"t_c": 31.0, "n_fish": 5600.0}, "sections": {"pilot": {"enabled": False}}}
    df = cmp.entrees_modifiees([("A", a), ("B", b)])
    assert list(df.columns) == ["entrée", "A", "B"]
    lignes = {r["entrée"]: (r["A"], r["B"]) for _, r in df.iterrows()}
    assert lignes == {"Température de l'eau (°C)": ("28", "31"),
                      "Pilote adaptatif activé": ("oui", "non")}


def test_entrees_modifiees_un_reglage_compte_une_fois():
    """Ration et O₂ visé sont écrits à deux endroits : une ligne, sauf si les valeurs diffèrent."""
    from bftsim3 import comparaison as cmp

    def p(ration, o2, ration_pilote=None):
        return {"sections": {"fish": {"feed_frac": ration}, "bio": {"DO_cible": o2},
                             "pilot": {"feed_frac_base": ration_pilote or ration, "target_do": o2}}}
    df = cmp.entrees_modifiees([("A", p(0.8, 5.0)), ("B", p(0.9, 5.5))])
    assert sorted(df["entrée"]) == ["O₂ visé par l'aération (mg/L)", "Ration (part de la table)"]
    assert len(cmp.entrees_modifiees([("A", p(0.8, 5.0)), ("B", p(0.9, 5.0, 0.7))])) == 2


def test_cache_simulation_suit_le_code():
    """Le cache des simulations change de clé quand le code du moteur change."""
    from bftsim3 import dashboard_advanced as dash
    sig = dash._signature_code()
    assert sig == dash.CODE_SIGNATURE and len(sig) == 16
    import inspect
    assert "code_sig" in inspect.signature(dash._simulate_versionne).parameters


def test_memes_reglages_que_la_page_simulation(db):
    """Sans conditions communes, la comparaison reconstruit exactement les réglages de la page
    Simulation : elle retrouve donc le résultat enregistré au lieu de recalculer."""
    from bftsim3 import aliments
    from bftsim3 import dashboard_advanced as dash
    from bftsim3 import scenarios_exemples
    ecrits = scenarios_exemples.ecrire(dash.SCENARIO_DIR)
    try:
        _memes_reglages(dash, aliments)
    finally:
        for f in ecrits:                    # le dossier des scénarios est lu à l'import
            Path(f).unlink(missing_ok=True)


def _memes_reglages(dash, aliments):
    email = "ch@x.org"
    for nom in ("Opérateur 3 - Forte densité", "Chercheur 2 - Carbone une fois par jour"):
        dv, yaml_path, base = dash._reglages_scenario(nom)      # comme la barre latérale
        dv.update(dash._mes_prix(email))
        dv["monnaie"] = dash._ma_monnaie(email)
        mes = dash._mes_aliments(email, dv["fee_price"])
        du_scen = [a for a in aliments.depuis_moteur(base.fish.feeds)[1]
                   if a["nom"] not in {m["nom"] for m in mes}]
        catalogue = {a["nom"]: a for a in mes + du_scen}
        dv["catalogue"] = catalogue
        dv["programme"] = dash._programme_initial(base, email, list(catalogue))
        page_simulation = dash._build_params(dv, yaml_path, base)
        [(_, compare)] = dash._params_compares([nom], [], None, None, email)
        assert compare == page_simulation
        # Enregistré depuis la page Simulation, le scénario garde son programme d'aliments : la
        # comparaison doit le reprendre, pas calculer avec l'aliment du modèle.
        assert page_simulation["aliments"]["programme"]
        copie = dash.save_scenario(f"{nom} copie", page_simulation)
        try:
            [(_, compare)] = dash._params_compares([copie.stem], [], None, None, email)
            assert compare == page_simulation
            [(_, sans_compte)] = dash._params_compares([copie.stem], [], None, None)
            assert sans_compte["aliments"]["programme"] == page_simulation["aliments"]["programme"]
        finally:
            copie.unlink()


def test_entrees_modifiees_aliments_lisibles():
    """Programme d'aliments en une ligne lisible, ni « nan » ni détail du catalogue."""
    from bftsim3 import comparaison as cmp
    prog = [{"jusqu_a_g": 10.0, "aliment": "Alevin 40 %"},
            {"jusqu_a_g": None, "aliment": "Finition 28 %"}]
    cat = {"Alevin 40 %": {"nom": "Alevin 40 %", "cp": 0.4, "prix": 220, "exemple": True}}
    a = {"yaml": "", "sections": {"bio": {"carbon_source": "molasses"}}}
    b = {"yaml": "", "sections": {"bio": {"carbon_source": "wheat_bran"}},
         "aliments": {"programme": prog, "catalogue": cat}}
    df = cmp.entrees_modifiees([("A", a), ("B", b)])
    lignes = {r["entrée"]: (r["A"], r["B"]) for _, r in df.iterrows()}
    assert lignes == {
        "Programme d'aliments": ("aliment par défaut du modèle (un seul)",
                                 "Alevin 40 % jusqu'à 10 g → Finition 28 %"),
        "Carbone : source": ("Mélasse de canne", "Son de blé")}
    assert "nan" not in df.to_string()


def test_journal_des_actions_en_francais():
    """Colonnes et valeurs du journal des actions en français (plus de « wheat_bran »)."""
    from bftsim3 import libelles
    df = libelles.actions_fr([
        {"t_d": 1.0, "kind": "carbon", "source": "wheat_bran", "amount_gCOD": 10.0,
         "amount_product_g": 9.0, "mode": "quotidien", "rejeu": 1.0},
        {"t_d": 0.0, "kind": "sludge_drain", "amount_m3": 1.2, "amount_kg_ms": 24.0}])
    assert list(df["action"]) == ["Curage du sédiment", "Carbone"]
    assert df["produit"].iloc[1] == "Son de blé"
    assert df["mode de dosage"].iloc[1] == "une fois par jour"
    texte = " ".join(map(str, df.columns)) + " " + df.astype(str).to_string()
    import re
    for mot in ("wheat_bran", "amount", "kind", "sludge", "carbon", "t_d"):
        assert not re.search(rf"\b{mot}\b", texte), mot


def test_tous_les_reglages_ont_un_nom_francais():
    import bftsim3.dashboard_advanced as dash
    from bftsim3 import comparaison as cmp
    p = dash._params_compares([dash.DEFAULT_SCENARIO], [], None, None)[0][1]
    sans = [k for k in cmp._aplatir(p)
            if k != "yaml" and cmp.libelle_entree(k) == k.removeprefix("sections.")]
    assert not sans, sans


def test_repas_lisibles_dans_la_comparaison():
    """0 = « selon le poids » ; un scénario qui n'a rien choisi suit le réglage par défaut."""
    def p(**fish):
        return {"yaml": "", "top": {}, "sections": {"fish": fish}}
    df = cmp.entrees_modifiees([("A", p(meals_per_day=0.0)), ("B", p(meals_per_day=4.0)), ("C", p())])
    assert df.iloc[0].to_dict() == {"entrée": "Repas par jour", "A": "selon le poids", "B": "4",
                                    "C": "réglage par défaut"}
