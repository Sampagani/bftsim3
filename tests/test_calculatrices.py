import json
from pathlib import Path

import pytest

from bftsim3 import calculatrices as c
from bftsim3.fish import _RATE_TABLE


def test_sel_salinite():
    assert c.sel_salinite(100, 0, 3) == 300
    assert c.sel_salinite(10, 5, 3) == 0


def test_sel_nitrite_comme_le_moteur():
    # Cl visé = 6 × 2 = 12 mg/L ; NaCl = 12 × (1 + 22,99/35,45) g/m³ × 100 m³
    r = c.sel_nitrite(100, 2, 0)
    assert r["ratio"] == 6.0
    assert r["sel_kg"] == pytest.approx(12 * (1 + 22.98977 / 35.453) * 100 / 1000, abs=1e-3)
    assert c.sel_nitrite(100, 2, 0.5)["sel_kg"] == 0  # le chlorure de l'eau suffit


def test_ration_suit_la_table_du_modele():
    for w, taux in _RATE_TABLE:
        r = c.ration(1000, w, 3)
        assert r["taux_pct"] == pytest.approx(taux * 100)
        assert r["ration_kg"] == pytest.approx(taux * w, abs=1e-3)
    assert c.ration(1000, 10, 9)["heures"] == [7.5, 10.25, 13.0, 15.75, 18.5]


def test_carbone_plafonne_par_o2():
    plein = c.carbone(10, 30)
    assert plein["produit_kg"] == pytest.approx(16.14 * 10 * 0.30 / 6.25 * 0.5 / 0.70, abs=1e-3)
    assert c.carbone(10, 30, "molasses", 2.75)["produit_kg"] == pytest.approx(plein["produit_kg"] / 2, abs=1e-3)
    assert c.carbone(10, 30, "molasses", 2.0)["produit_kg"] == 0


def test_purge():
    from bftsim3.scenario import ScenarioConfig
    assert c.MES_CIBLE == ScenarioConfig().purge_tss_cible              # une seule consigne
    assert c.purge(100, 400) == {"purger": False, "volume_m3": 0.0, "raison": ""}
    r = c.purge(100, 700)
    assert r["purger"] and r["volume_m3"] == pytest.approx(100 * 300 / (4.5 * 700), abs=1e-3)
    assert c.purge(100, 380, 60)["raison"] == "imhoff"


def test_cas_de_l_app_a_jour():
    f = Path(__file__).resolve().parents[1] / "app-mobile" / "src" / "lib" / "calculatricesCas.json"
    assert json.loads(f.read_text(encoding="utf-8")) == json.loads(json.dumps(c.cas_reference()))
