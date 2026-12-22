"""Comparaison simplifiée biofloc / RAS / étang : rendement, aliment, électricité, eau."""
import numpy as np
import pytest

from bftsim3 import systemes as S


@pytest.fixture()
def ref():
    t = np.linspace(0, 180, 181)
    n = np.linspace(5600, 5400, 181)
    w = np.linspace(10, 650, 181)
    d = {"t": t, "w": w, "n": n, "biomass": w * n / 1000.0, "feed_kg": np.linspace(0, 3600, 181),
         "stats": {"feed_nominal_kg": 3600.0},
         "inputs": {"kwh_aer": 15000.0, "water_m3": 130.0}}
    return S.reference(d, {"volume_m3": 100.0})


def test_reference_reprend_le_biofloc(ref):
    assert ref.eau_m3 == pytest.approx(230.0)          # remplissage + eau ajoutée
    assert ref.fcr == pytest.approx(3600.0 / (3510.0 - 56.0))
    r = S.calculer(ref)["biofloc"]
    assert r.densite_kg_m3 == pytest.approx(35.1)
    assert r.par_kg(r.kwh_m3) == pytest.approx(15000.0 / 3510.0)


def test_ordre_des_systemes_plausible(ref):
    r = S.calculer(ref)
    dens = {k: v.densite_kg_m3 for k, v in r.items()}
    assert dens["ras_aere"] > dens["ras_non_aere"] > dens["etang_aere"] > dens["etang_non_aere"]
    kwh = {k: v.par_kg(v.kwh_m3) for k, v in r.items()}
    assert kwh["etang_non_aere"] < kwh["etang_aere"] < kwh["ras_aere"]
    eau = {k: v.par_kg(v.eau_m3_m3) for k, v in r.items()}
    assert eau["biofloc"] < eau["ras_aere"] < eau["etang_aere"] < eau["etang_non_aere"]
    # Repère publié : 1,3 à 1,7 kWh/kg pour un RAS bien conçu (vendeur) ; on reste du même ordre.
    assert 0.8 < kwh["ras_aere"] < 3.0
    assert r["etang_aere"].rendement_t_ha == 9.6


def test_fourchettes_encadrent_le_central(ref):
    tab = S.tableau(ref)
    for lib, row in tab.items():
        for s, (c, lo, hi) in row.items():
            if c is not None:
                assert lo - 1e-9 <= c <= hi + 1e-9, (lib, s)
    prod = ref.biomasse_finale_kg
    vol = tab["Volume d'eau d'élevage nécessaire (m³)"]["ras_aere"][0]
    assert vol == pytest.approx(prod / 40.0)


def test_toutes_les_hypotheses_ont_un_libelle():
    assert set(S.Hypotheses().__dict__) == set(S.LIBELLES_HYP)
    assert set(S.CONDUITE) == set(S.SYSTEMES) == set(S.NOMS)
