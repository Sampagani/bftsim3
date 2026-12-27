"""Alcalinité minimum : dosage de bicarbonate, coût, journal des actions et réglages."""
import pytest

from bftsim3 import comparaison as cmp
from bftsim3 import dashboard_advanced as d
from bftsim3 import libelles
from bftsim3.scenario import load_scenario_v2


def _calcul(**changements):
    base = d._base_config("")
    v = {**d._widget_defaults(base, None), "duration": 30, "precision": "Rapide", **changements}
    p = d._build_params(v, "", base)
    return p, *d._simulate(p, "")


@pytest.fixture(scope="module")
def sans():
    return _calcul()


@pytest.fixture(scope="module")
def avec():
    return _calcul(alk_on=True, alk_min=100.0)


def _bicarbonate(data, mode=None):
    return [a for a in data["actions"] if a["kind"] == "bicarbonate" and mode in (None, a["mode"])]


def test_plancher_tenu_et_sans_reglage_inchange(sans, avec):
    assert sans[1]["frame"]["alk_caco3"].min() < 60 and not _bicarbonate(sans[1], "alk_min")
    assert avec[1]["frame"]["alk_caco3"].min() >= 99.0
    assert _bicarbonate(avec[1], "alk_min")
    assert max(avec[1]["drift"].values()) < 1e-9          # bilans de matière toujours fermés


def test_journal_cout_et_synthese_donnent_le_meme_total(sans, avec):
    for _, data, cfgp in (sans, avec):
        total = sum(a["amount_kg"] for a in _bicarbonate(data))
        eco = data["eco"]
        assert total == pytest.approx(eco["inputs"]["alk_kg"], abs=0.01)
        assert eco["costs"]["alk"] == pytest.approx(total * cfgp["eco"]["alk_per_kg"], abs=0.05)
        assert d._bilans(data, cfgp)["Bicarbonate ajouté (kg)"] == pytest.approx(total, abs=0.01)
        assert cmp.indicateurs(data, cfgp)["bicarbonate"] == pytest.approx(total, abs=0.01)
    modes = set(libelles.actions_detaillees(avec[1]["actions"]).dropna(subset=["mode de dosage"])["mode de dosage"])
    assert libelles.MODES_BICARBONATE["alk_min"] in modes and "alk_min" not in modes


def test_reglage_garde_dans_le_scenario(avec, tmp_path):
    d.save_scenario("essai", avec[0], tmp_path)
    lu = d.load_scenario("essai", tmp_path)
    v = d._widget_defaults(d._apply(d._base_config(""), lu), lu)
    assert v["alk_on"] is True and v["alk_min"] == 100.0
    f = tmp_path / "s.yaml"
    f.write_text("alk_dosing: {enabled: true, min: 120}\n", encoding="utf-8")
    assert load_scenario_v2(f).alk_min_cible == 120.0


def test_sel_compte_dans_la_marge():
    # Nitrite de départ au-dessus de 1 mg N/L : le salage se déclenche.
    from dataclasses import replace

    from bftsim3.economics import compute_economics, run_from_config
    cfg = replace(d._base_config(""), duration_d=2.0, salt_no2_cible_ratio=8.0, salt_no2_trigger=0.0)
    eco = compute_economics(run_from_config(cfg), cfg)
    assert eco["inputs"]["salt_kg"] > 0
    assert eco["costs"]["salt"] == pytest.approx(eco["inputs"]["salt_kg"] * cfg.eco.salt_per_kg)
