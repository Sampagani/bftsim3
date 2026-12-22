"""Saisie et import des mesures de terrain (étape 2 de l'interface)."""

from __future__ import annotations

import io
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from bftsim3 import store, terrain

APP = str(Path(__file__).resolve().parents[1] / "bftsim3" / "dashboard_advanced.py")


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "t.db"))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)


def test_controle_bornes_et_alertes(db):
    with pytest.raises(ValueError, match="hors de la plage"):
        terrain.controler({"ph": 74.0})                    # virgule oubliée
    vals, alertes = terrain.controler({"o2": 2.5, "tan": 2.0, "ph": 8.2, "temp": 30.0,
                                       "no3": None, "poids_moyen": 120.0, "n_peses": 12})
    assert "no3" not in vals
    texte = " ".join(alertes)
    assert "Oxygène" in texte and "NH₃ libre" in texte and "peu fiable" in texte
    # NH3 libre : pKa ~ 9,1 à 30 °C ; pH 8,2 -> ~11 % du TAN
    assert 0.15 < terrain.nh3_libre(2.0, 8.2, 30.0) < 0.3


def test_saisie_remplacement_et_calage(db):
    j0 = date(2027, 3, 1)
    terrain.enregistrer("Bassin 1", j0, {"o2": 6.0, "alk": 150.0}, par="a@x.org")
    terrain.enregistrer("Bassin 1", j0, {"o2": 5.5}, par="b@x.org", remarque="RAS")
    terrain.enregistrer("Bassin 1", date(2027, 3, 31), {"poids_moyen": 60.0, "imhoff": 20},
                        par="a@x.org")
    df = terrain.tableau("Bassin 1")
    assert len(df) == 2 and df.loc[0, "o2"] == 5.5 and df.loc[0, "alk"] == 150.0
    assert df.loc[0, "remarque"] == "RAS"

    with pytest.raises(ValueError, match="mise en eau"):
        terrain.observations_calage("Bassin 1")
    terrain.regler_bassin("Bassin 1", mise_en_eau=date(2027, 2, 28), volume_m3=100)
    obs = terrain.observations_calage("Bassin 1")
    assert obs[0]["t_d"] == 1.0 and obs[0]["o2"] == 5.5
    assert obs[0]["alk"] == pytest.approx(150.0 / 50.04)
    assert obs[1] == {"t_d": 31.0, "w_mean_g": 60.0}          # Imhoff non utilisé

    # Les lignes sont acceptées telles quelles par le calage
    from bftsim3 import run_v2
    from bftsim3.calib import evaluate_observations
    cost, rmse = evaluate_observations(run_v2(duration_d=2.0), [obs[0]])
    assert set(rmse) == {"o2", "alk"} and cost >= 0

    assert terrain.supprimer_jour("Bassin 1", j0) == 2
    assert len(terrain.tableau("Bassin 1")) == 1


def test_import_csv_francais_et_excel(db):
    csv = ("Date;Bassin;Température;Oxygène;pH;Nitrite;Colonne inconnue\n"
           "01/03/2027;B2;28,5;5,9;7,4;0,3;x\n"
           "02/03/2027;B2;28,1;;7,3;0,5;y\n").encode()
    df, ignorees = terrain.lire_fichier("m.csv", csv)
    assert ignorees == ["Colonne inconnue"]
    assert list(df["jour"]) == [date(2027, 3, 1), date(2027, 3, 2)]
    n, err = terrain.importer(df, par="a@x.org")
    assert err == [] and n == 7

    buf = io.BytesIO()
    pd.DataFrame({"date": ["2027-03-03"], "o2": [55.0]}).to_excel(buf, index=False)
    df2, _ = terrain.lire_fichier("m.xlsx", buf.getvalue(), bassin_defaut="B2")
    n, err = terrain.importer(df2, par="a@x.org")
    assert n == 0 and "ligne 2" in err[0]                      # 55 mg/L refusé, rien écrit
    assert len(terrain.tableau("B2")) == 2

    modele, _ = terrain.lire_fichier("modele.csv", terrain.modele_import())
    assert terrain.importer(modele, par="a@x.org")[1] == []


def test_droits_mesures():
    assert "saisie_terrain" in store.DROITS["operateur"]
    assert "corriger_mesures" not in store.DROITS["operateur"]
    assert "corriger_mesures" in store.DROITS["chercheur"]


def test_pages_terrain_saisie_et_historique(db):
    """Rend les deux pages hors navigateur, puis saisit une valeur par le formulaire."""
    from streamlit.testing.v1 import AppTest
    terrain.enregistrer("Bassin 1", date(2027, 3, 1), {"o2": 5.0, "tan": 0.4, "ph": 7.5,
                                                       "temp": 28.0}, par="a@x.org")
    terrain.regler_bassin("Bassin 1", mise_en_eau=date(2027, 2, 20))

    def saisie():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("op@x.org", "operateur")
        dash._saisie_page()

    def mesures():
        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("ch@x.org", "chercheur")
        dash._mesures_page()

    at = AppTest.from_function(mesures, default_timeout=60)
    at.run()
    assert not at.exception, at.exception
    assert at.dataframe                                         # tableau + observations

    at = AppTest.from_function(saisie, default_timeout=60)
    at.run()
    assert not at.exception, at.exception
    next(n for n in at.number_input if n.label.startswith("Oxygène")).set_value(2.0)
    next(b for b in at.button if b.label == "Enregistrer").click()
    at.run()
    assert not at.exception, at.exception
    assert any("Oxygène" in w.value for w in at.warning)        # alerte hypoxie affichée
    df = terrain.tableau("Bassin 1")
    assert df.loc[df["jour"] == date.today(), "o2"].item() == 2.0    # date par défaut = aujourd'hui
    assert store.lire_journal()[0]["action"] == "mesures saisies"


def test_reperes_meme_source_que_alertes():
    """Chaque repère publié pour l'app déclenche bien l'alerte du serveur, juste au-delà du seuil."""
    from bftsim3 import terrain
    for cle, r in terrain.reperes().items():
        if cle == "nh3_libre":
            continue
        if r["bas"] is not None:
            assert terrain.alertes({cle: r["bas"] * 0.99})
            assert not [a for a in terrain.alertes({cle: r["bas"] * 1.01}) if a.startswith(r["libelle"])]
        if r["haut"] is not None:
            assert terrain.alertes({cle: r["haut"] * 1.01})
