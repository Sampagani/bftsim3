"""Nombre de repas selon le poids (FAO, table 26b ; REFERENCES.md n° 49)."""
import numpy as np
import pytest

from bftsim3.fish import CohortsL0, FishParams, heures_repas, repas_selon_poids
from bftsim3.states import S


@pytest.mark.parametrize("poids, n", [(0.5, 6), (1, 6), (2, 5), (10, 5), (15, 5), (30, 4), (60, 4),
                                      (100, 4), (175, 3), (300, 3), (400, 3), (900, 3)])
def test_table_fao(poids, n):
    assert repas_selon_poids(poids) == n
    assert len(heures_repas(FishParams(), poids)) == n


def test_reglages_fixes():
    assert heures_repas(FishParams(meals_per_day=3), 1.0) == (8.0, 12.5, 17.0)
    assert len(heures_repas(FishParams(meals_per_day=6), 300.0)) == 6
    assert heures_repas(FishParams(meal_hours=(9.0, 15.0)), 1.0) == (9.0, 15.0)
    assert heures_repas(FishParams(meals_per_day=2, meal_hours=(9.0, 15.0)), 1.0) == (9.0, 15.0)
    for refuse in ({"meals_per_day": 1}, {"meals_per_day": 7}, {"meals_per_day": 0.5},
                   {"meals_per_day": 2.5}, {"meal_hours": (8.0,)}):
        with pytest.raises(ValueError):
            CohortsL0(FishParams(**refuse), 100, 10.0, 1.0)


@pytest.mark.parametrize("w0", [1.0, 10.0, 60.0, 300.0])
def test_la_ration_du_jour_est_donnee_en_entier(w0):
    """Le poids passe à une autre tranche à midi : l'horaire du matin reste, rien n'est sauté."""
    f = CohortsL0(FishParams(), 100, w0, 10.0)
    y = np.zeros(S.N_STATES)
    y[[S.O2, S.TEMP, S.ALK, S.DIC]] = 6.0, 28.0, 2.0, 24.0
    pas, servi, creneaux = 0.25, 0.0, set()
    for k in range(96):
        y[S.HOUR] = (6.0 + k * pas) % 24.0
        f.W = w0 if k < 24 else w0 * 1e-9 + 35.0        # midi : autre tranche
        flux = f._fluxes(y, pas / 24.0)
        if flux["ration"] > 0.0:
            creneaux.add(float(y[S.HOUR]))
            servi += pas
    n = repas_selon_poids(w0)
    assert servi == pytest.approx(n * 0.5) and len(creneaux) == 2 * n
    y[S.HOUR] = 6.0
    f._fluxes(y, pas / 24.0)
    assert len(f._repas_du_jour) == repas_selon_poids(35.0)   # nouvel horaire le lendemain à 6 h


def test_repas_choisis_dans_la_fiche_du_bassin():
    """« Repas par jour » de la fiche : selon le poids par défaut, sinon le nombre choisi."""
    from bftsim3 import dashboard_advanced as d
    from bftsim3 import ferme

    base = {"nom": "x", "mise_en_eau": "2026-12-01", "poids_initial_g": 5}

    def repas(**fiche):
        p = ferme.params_depuis_fiche(ferme.valider_fiche({**base, **fiche}), "Rapide")
        return d._apply(d._base_config(p["yaml"]), p).fish

    assert len(heures_repas(repas(), 5.0)) == 5
    assert heures_repas(repas(repas_j="3"), 5.0) == (8.0, 12.5, 17.0)
    with pytest.raises(ValueError, match="Repas par jour"):
        ferme.valider_fiche({**base, "repas_j": "1"})
