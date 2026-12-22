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
    # Les études RAS publiées vont de 0,8 à plus de 20 kWh/kg ; sans chauffage on reste bas.
    assert 0.8 < kwh["ras_aere"] < 4.0
    assert r["etang_aere"].rendement_t_ha == 15.1


def test_fourchettes_encadrent_le_central(ref):
    tab = S.tableau(ref)
    for lib, row in tab.items():
        for s, (c, lo, hi) in row.items():
            if c is not None:
                assert lo - 1e-9 <= c <= hi + 1e-9, (lib, s)
    prod = ref.biomasse_finale_kg
    vol = tab["Volume d'eau d'élevage nécessaire (m³)"]["ras_aere"][0]
    assert vol == pytest.approx(prod / 37.0)


def test_toutes_les_hypotheses_ont_un_libelle():
    assert set(S.Hypotheses().__dict__) == set(S.LIBELLES_HYP)
    assert set(S.CONDUITE) == set(S.SYSTEMES) == set(S.NOMS)
    assert set(S.SOURCES_HYP) == set(S.LIBELLES_HYP)


def test_au_moins_cinq_indices_publies_par_systeme():
    ids = [i.id for i in S.INDICES]
    assert len(ids) == len(set(ids))
    for s in S.INDICE_DEFAUT:
        liste = S.indices(s)
        assert len(liste) >= 5, s
        assert S.INDICE_DEFAUT[s] in [i.id for i in liste]
        for i in liste:
            assert i.bas <= i.fcr <= i.haut
            assert 0.4 < i.fcr < 3.0
            assert i.source and i.lien.startswith("https://") and i.conditions and i.choisir


def test_l_indice_choisi_change_l_aliment(ref):
    base = S.calculer(ref)["etang_aere"]
    autre = S.calculer(ref, choix={"etang_aere": "ea_roy_fond"})["etang_aere"]
    assert base.details["fcr"] == 1.51 and autre.details["fcr"] == 1.76
    assert autre.aliment_kg_m3 == pytest.approx(base.aliment_kg_m3 * 1.76 / 1.51)
    # La fourchette suit l'écart publié de l'indice.
    tab = S.tableau(ref, choix={"ras_aere": "ras_revue"})
    assert tab["Indice de conversion utilisé (kg d'aliment/kg produit)"]["ras_aere"] == (1.8, 1.36, 2.35)


def test_pompage_ras_suit_l_aliment(ref):
    r = S.calculer(ref)["ras_aere"]
    # 42 à 84 L/min par kg d'aliment/jour (SRAC 453) : environ un volume de bassin par heure ici.
    assert 0.3 < r.details["renouvellements_h"] < 3.0
