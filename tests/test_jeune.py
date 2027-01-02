"""Poisson à jeun : même droite d'énergie que le poisson nourri (REFERENCES.md n° 50)."""
import numpy as np
import pytest

from bftsim3.fish import CohortsL0, FishParams
from bftsim3.states import S


def _flux(w, gut_g=0.0, floc=0.0, **reglages):
    f = CohortsL0(FishParams(**reglages), 100, w, 10.0)
    f.gut_feed_g, f.gut_n_g = gut_g, gut_g * 0.40 / 6.25
    y = np.zeros(S.N_STATES)
    y[[S.O2, S.TEMP, S.ALK, S.DIC, S.HOUR]] = 6.0, 28.0, 2.0, 24.0, 2.0      # 2 h : aucun repas
    y[S.XH] = floc
    return f._fluxes(y, 1.0 / 96.0), f.p


@pytest.mark.parametrize("w", [13.0, 50.0, 200.0])
def test_perte_a_jeun(w):
    flux, p = _flux(w)
    perdu = -flux["dw_energy"] * p.ed_inc_const / (w / 1000.0) ** 0.8       # kJ/kg^0,8/j
    assert flux["dw"] < 0.0
    assert perdu == pytest.approx(p.k_g * p.a_E * 1000.0 ** 0.8, rel=1e-6)    # eau claire : rien à filtrer
    assert 25.0 < perdu < 54.0                                               # mesuré de 24 à 32 °C


def test_filtrer_le_floc_coute_de_l_energie():
    """Le surcoût c_pump_maint ne compte que s'il y a du floc à filtrer."""
    (clair, p), (floc, _) = _flux(50.0), _flux(50.0, floc=100.0)
    assert floc["e_maint"] == pytest.approx(clair["e_maint"] * (1.0 + p.c_pump_maint), rel=1e-6)


def test_proteine_du_floc_limitee_a_la_mesure():
    """Floc de bactéries pures (65 % et plus de protéines) ramené à 34 % de la matière sèche, à 35 % de cendres."""
    sans, avec = (_flux(100.0, floc=300.0, prot_floc_max=x)[0] for x in (0.0, 0.34))
    brute = 6.25 * 0.0875 * 1.42                         # bactéries seules : g de protéine/g de matière organique
    assert avec["DP_floc"] == pytest.approx(sans["DP_floc"] * 0.34 / 0.65 / brute, rel=1e-6)


def test_moins_d_aliment_ne_reduit_pas_le_floc_permis():
    """Plafond du floc : part de la ration complète de la table, pas de l'aliment donné."""
    plafonds = [_flux(100.0, floc=300.0, feed_frac=x)[0]["term_cap"] for x in (0.75, 0.82, 1.0)]
    assert plafonds[0] > 0.0
    assert plafonds == pytest.approx([plafonds[0]] * 3)


def test_pas_de_saut_a_l_equilibre():
    """La pente ne change pas quand le bilan d'énergie passe de négatif à positif."""
    g = [_flux(50.0, gut, c_pump_maint=0.0)[0]["dw_energy"] for gut in (0.0, 20.0, 40.0, 60.0)]
    assert g[0] < 0.0 < g[3]
    assert np.diff(g) == pytest.approx([g[1] - g[0]] * 3)


def test_sans_catabolisme():
    assert _flux(50.0, fasting_catab_on=False)[0]["dw"] == 0.0
