"""Import des fichiers de sonde : lecture, résumé par jour, import, courbes sur 24 h."""

from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import pytest

from bftsim3 import sondes, terrain
from bftsim3.chemistry import o2_sat_bk


def _fichier_ysi(jours=7, pas_min=10, bassin=None, debut="2027-03-01"):
    t = pd.date_range(f"{debut} 00:00", periods=jours * 1440 // pas_min, freq=f"{pas_min}min")
    minutes = t.hour * 60 + t.minute
    o2 = 6.0 + 2.0 * np.cos((minutes - 15 * 60) / 1440 * 2 * np.pi)  # min à 03:00, max à 15:00
    tete = ["Logger: X-123", "Site info,ferme test", ""]
    cols = "Timestamp,ODO mg/L,Temp °C,pH" + (",Tank" if bassin else "")
    corps = [f"{a:%Y-%m-%d %H:%M},{b:.3f},28.0,{7.2 + 0.1 * (a.hour > 12):.2f}"
             + (f",{bassin}" if bassin else "") for a, b in zip(t, o2)]
    return "\n".join(tete + [cols] + corps).encode()


def test_lecture_et_resume_par_jour():
    lu = sondes.lire("ysi.csv", _fichier_ysi(jours=2), "B1")
    rel = lu["releves"]
    assert len(rel) == 288 and set(rel["bassin"]) == {"B1"}
    res = sondes.resumer(rel)
    assert list(res["jour"]) == [date(2027, 3, 1), date(2027, 3, 2)]
    assert (res["couverture"] == 1.0).all() and res["complet"].all()
    assert res["o2_min"].iloc[0] == pytest.approx(4.0, abs=1e-3)
    assert res["o2_heure_min"].iloc[0] == "03:00"
    assert res["valeurs"].iloc[0] == pytest.approx(
        {"o2": 4.0, "temp": 28.0, "ph": round(res["ph_moy"].iloc[0], 2)}, abs=1e-9)


def test_unites_converties_et_format_francais():
    texte = ("Date;Heure;OD (% sat);Température (°F);Bassin\n"
             "01/03/2027;06:00;80,0;82,4;B2\n01/03/2027;06:10;100;82,4;B2\n")
    lu = sondes.lire("hanna.csv", texte.encode())
    rel = lu["releves"]
    assert rel["temp"].iloc[0] == pytest.approx(28.0)
    assert rel["o2"].iloc[0] == pytest.approx(0.8 * o2_sat_bk(28.0, 0.0, 93.76), rel=1e-6)
    assert len(lu["conversions"]) == 2
    with pytest.raises(ValueError, match="température"):
        sondes.lire("x.csv", b"Timestamp,DO %sat\n2027-03-01 06:00,80\n", "B")
    with pytest.raises(ValueError, match="heure"):
        sondes.lire("x.csv", b"Date,O2\n2027-03-01,6\n", "B")      # un relevé par jour : non


def test_import_valeur_du_jour_sans_doublon_et_saisie_gardee(db):
    terrain.enregistrer("B1", date(2027, 3, 2), {"o2": 5.5}, par="ali")   # saisie à la main
    lu = sondes.lire("ysi.csv", _fichier_ysi(jours=7) + b"\n2027-03-08 06:00,4.5,28,7.3", "B1")
    r = sondes.importer(lu["releves"], par="chef", fichier="ysi.csv")
    assert not r["erreurs"] and r["releves"] == (7 * 144 + 1) * 3
    assert r["incomplets"] == [("B1", date(2027, 3, 8))]          # un seul relevé ce jour-là
    assert r["gardees"] == [("B1", date(2027, 3, 2), "o2")]
    df = terrain.tableau("B1").set_index("jour")
    assert len(df) == 7
    assert df.loc[date(2027, 3, 1), "o2"] == pytest.approx(4.0, abs=1e-3)   # minimum du jour
    assert df.loc[date(2027, 3, 2), "o2"] == 5.5                            # main gardée
    assert df.loc[date(2027, 3, 3), "temp"] == pytest.approx(28.0)

    sondes.importer(lu["releves"], par="chef")                  # réimport : rien en double
    assert len(sondes.releves("B1")) == 7 * 144 + 1
    assert len(terrain.tableau("B1")) == 7
    assert sondes.jours_avec_releves("B1")[-1] == date(2027, 3, 8)


def test_valeur_impossible_rien_n_est_ecrit(db):
    lu = sondes.lire("x.csv", b"Timestamp,ODO mg/L\n2027-03-01 06:00,6\n2027-03-01 06:10,60\n",
                     "B1")
    r = sondes.importer(lu["releves"], par="chef")
    assert r["erreurs"] and "Oxygène" in r["erreurs"][0]
    assert sondes.releves("B1").empty and terrain.tableau("B1").empty


def test_courbes_24h_avec_simulation(db):
    from streamlit.testing.v1 import AppTest

    import bftsim3.dashboard_advanced as d
    from bftsim3 import resultats as sims

    terrain.regler_bassin("B1", mise_en_eau=date(2027, 3, 1))
    sondes.importer(sondes.lire("ysi.csv", _fichier_ysi(jours=2), "B1")["releves"], par="chef")
    base = d._base_config(d.DEFAULT_YAML)
    dv = d._widget_defaults(base, None)
    dv.update(duration=3, precision="Rapide")
    params = d._build_params(dv, d.DEFAULT_YAML, base)
    data, cfgp = d._simulate(params, params["yaml"])
    sid, _ = sims.enregistrer(data, cfgp, params, nom="essai", par="chef")

    def page():
        from datetime import date

        import streamlit as st

        import bftsim3.dashboard_advanced as dash
        st.session_state["_acces"] = ("chef", "admin")
        dash._releves_24h("B1", date(2027, 3, 1), "chef", ("comparer",))

    at = AppTest.from_function(page, default_timeout=60)
    at.run()
    assert not at.exception, at.exception
    sel = next(s for s in at.selectbox if s.label == "Comparer à une simulation enregistrée")
    sel.set_value(next(r for r in sims.lister() if r["id"] == sid)).run()
    assert not at.exception, at.exception
