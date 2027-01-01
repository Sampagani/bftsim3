"""Appétit, énergie et protéine du poisson (Nawwab 1987 ; REFERENCES.md n° 51)."""
import numpy as np
import pytest

from bftsim3.fish import CohortsL0, FishParams, appetit_max
from bftsim3.states import S


def _appetit_pct(w, **reglages):
    """Plus grand appétit sans repas ni densité, en % du poids par jour, à la température idéale."""
    p = FishParams(discrete_meals_on=False, DENS_50=0.0, feed_plan_on=False, ration_const=10.0,
                   **reglages)
    f = CohortsL0(p, 1, w, 1000.0)
    y = np.zeros(S.N_STATES)
    y[[S.O2, S.TEMP, S.ALK, S.DIC, S.HOUR]] = 8.0, p.T_opt, 2.0, 24.0, 12.0
    return 100.0 * f._fluxes(y, 1.0 / 96.0)["eaten"] / w


@pytest.mark.parametrize("w, attendu", [(10.5, 8.82), (200.0, 2.395)])
def test_appetit_de_nawwab(w, attendu):
    assert _appetit_pct(w) == pytest.approx(attendu, rel=0.01)


def test_appetit_sous_le_plus_petit_poids_mesure():
    """Sous 5 g : ancienne courbe. De 5 à 10,5 g : raccord sans saut."""
    p, avant = FishParams(), FishParams(a_F_petit=0.0)
    for w in (0.66, 2.0, 5.0):
        assert appetit_max(p, w) == pytest.approx(appetit_max(avant, w))
    assert appetit_max(avant, 8.0) < appetit_max(p, 8.0) < 0.25 * 8.0 ** 0.557
    for w in (5.0, 10.5):
        assert appetit_max(p, w - 1e-6) == pytest.approx(appetit_max(p, w + 1e-6), rel=1e-5)
    poids = np.linspace(0.5, 400.0, 2000)
    assert np.all(np.diff([appetit_max(p, w) for w in poids]) > 0.0)      # plus gros, mange plus


def test_appetit_du_gros_poisson_inchange():
    assert _appetit_pct(430.0) == pytest.approx(_appetit_pct(430.0, a_F_petit=0.0))
    assert _appetit_pct(10.0, a_F_petit=0.0) == pytest.approx(5.98, rel=0.01)


def test_energie_du_gain_et_composition_d_accord():
    p = FishParams()
    assert p.PD_fish == 0.15 and p.ed_inc_const == 6.3
    assert 23.6 * p.PD_fish + 39.5 * p.PL_fish == pytest.approx(p.ed_inc_const, rel=0.005)
