"""Chimie carbonate (Newton sécurisé + warm-start + cache), équilibres acido-basiques et gaz."""

from __future__ import annotations

import math
import threading
from dataclasses import dataclass
from functools import lru_cache

MOLAR_MASS_C: float = 12.011
MOLAR_MASS_CO2: float = 44.01
MOLAR_MASS_P: float = 30.973762
MOLAR_MASS_N2: float = 28.0134
_LN10: float = math.log(10.0)
_P_STD_KPA: float = 101.325
_BORON_MOL_KG_35: float = 432.6e-6  # Lee et al. (2010)

# Dernier pH convergé pour warm-start, isolé par thread (accélère la convergence sans changer la racine unique).
_TLS = threading.local()


def _last_ph() -> float:
    return getattr(_TLS, "ph", 7.5)


@dataclass(frozen=True)
class Carbonate:
    ph: float
    co2_free_gC_m3: float
    hco3_mol_m3: float
    co3_mol_m3: float


@lru_cache(maxsize=512)
def seawater_density_kg_L(t_c: float, sal_ppt: float = 0.0) -> float:
    """Masse volumique EOS-80 (Millero & Poisson 1981), en kg/L."""
    t = float(t_c)
    s = max(0.0, float(sal_ppt))
    rho0 = (999.842594 + 6.793952e-2 * t - 9.095290e-3 * t**2
            + 1.001685e-4 * t**3 - 1.120083e-6 * t**4 + 6.536332e-9 * t**5)
    if s <= 0.0:
        return rho0 * 1e-3
    a = 8.24493e-1 - 4.0899e-3 * t + 7.6438e-5 * t**2 - 8.2467e-7 * t**3 + 5.3875e-9 * t**4
    b = -5.72466e-3 + 1.0227e-4 * t - 1.6546e-6 * t**2
    c = 4.8314e-4
    return (rho0 + a * s + b * (s ** 1.5) + c * (s * s)) * 1e-3


@lru_cache(maxsize=512)
def carbonate_k(t_c: float, sal_ppt: float = 0.0) -> tuple[float, float, float]:
    """(K1, K2, KW) en mol/L — R2 (S=0) + décalage Millero (2010, 1995)."""
    tk = float(t_c) + 273.15
    s = max(0.0, float(sal_ppt))
    pk1 = 3404.71 / tk + 0.032786 * tk - 14.8435
    pk2 = 2902.39 / tk + 0.02379 * tk - 6.4980
    pkw = 4470.99 / tk - 6.0875 + 0.01706 * tk
    if s > 0.0:
        r = math.sqrt(s)
        ln_tk = math.log(tk)
        pk1 += (13.4051 * r + 0.03185 * s - 5.218e-5 * s * s
                + (-531.095 * r - 5.7789 * s) / tk - 2.0663 * r * ln_tk)
        pk2 += (21.5724 * r + 0.1212 * s - 3.714e-4 * s * s
                + (-798.292 * r - 18.951 * s) / tk - 3.403 * r * ln_tk)
        dln = (-5.977 + 118.67 / tk + 1.0495 * ln_tk) * r - 0.01615 * s
        pkw -= dln / _LN10
    return 10.0 ** (-pk1), 10.0 ** (-pk2), 10.0 ** (-pkw)


@lru_cache(maxsize=512)
def phosphate_k(t_c: float, sal_ppt: float = 0.0) -> tuple[float, float, float]:
    """(K1P, K2P, K3P) de H3PO4 — Dickson et al. (2007)."""
    tk = float(t_c) + 273.15
    s = max(0.0, float(sal_ppt))
    r = math.sqrt(s)
    ln_tk = math.log(tk)
    k1p = math.exp(-4576.752 / tk + 115.525 - 18.453 * ln_tk
                   + (-106.736 / tk + 0.69171) * r + (-0.65643 / tk - 0.01844) * s)
    k2p = math.exp(-8814.715 / tk + 172.0883 - 27.927 * ln_tk
                   + (-160.340 / tk + 1.3566) * r + (0.37335 / tk - 0.05778) * s)
    k3p = math.exp(-3070.75 / tk - 18.141
                   + (17.27039 / tk + 2.81197) * r + (-44.99486 / tk - 0.09984) * s)
    return k1p, k2p, k3p


@lru_cache(maxsize=512)
def borate_kb(t_c: float, sal_ppt: float = 0.0) -> float:
    """K_B de H3BO3 — Dickson (1990)."""
    tk = float(t_c) + 273.15
    s = max(0.0, float(sal_ppt))
    r = math.sqrt(s)
    ln_kb = ((-8966.9 - 2890.53 * r - 77.942 * s + 1.728 * s * r - 0.0996 * s * s) / tk
             + 148.0248 + 137.1942 * r + 1.62142 * s
             + (-24.4344 - 25.085 * r - 0.2474 * s) * math.log(tk) + 0.053105 * r * tk)
    return math.exp(ln_kb)


def _solve_newton_core(
    alk_eq_m3: float,
    dic_gC_m3: float,
    t_c: float,
    sal_ppt: float,
    po4_gP_m3: float,
    borate: bool,
    ph_init: float,
) -> Carbonate:
    alk = alk_eq_m3 * 1e-3
    dic = dic_gC_m3 / (MOLAR_MASS_C * 1000.0)
    k1, k2, kw = carbonate_k(t_c, sal_ppt)

    po4_mol = po4_gP_m3 / MOLAR_MASS_P * 1e-3 if po4_gP_m3 > 0.0 else 0.0
    if po4_mol > 0.0:
        kp1, kp2, kp3 = phosphate_k(t_c, sal_ppt)
        ap, bp, cp = kp1, kp1 * kp2, kp1 * kp2 * kp3
    else:
        ap = bp = cp = 0.0

    if borate and sal_ppt > 0.0:
        rho = seawater_density_kg_L(t_c, sal_ppt)
        tb = _BORON_MOL_KG_35 * (sal_ppt / 35.0) * rho
        kb = borate_kb(t_c, sal_ppt)
    else:
        tb = kb = 0.0

    lo, hi = 0.0, 16.0
    ph = ph_init if (0.1 < ph_init < 15.9) else 7.5
    k12 = k1 * k2
    for _ in range(24):
        h = math.exp(-_LN10 * ph)
        h2 = h * h
        den = h2 + k1 * h + k12
        f = dic * (k1 * h + 2.0 * k12) / den + kw / h - h - alk
        df_dh_neg = dic * (k1 * h2 + 4.0 * k12 * h + k1 * k12) / (den * den) + kw / h2 + 1.0

        if po4_mol > 0.0:
            h3 = h2 * h
            den_p = h3 + ap * h2 + bp * h + cp
            f += po4_mol * (ap * h2 + 2.0 * bp * h + 3.0 * cp) / den_p
            df_dh_neg += po4_mol * (ap * h2 * h2 + 4.0 * bp * h3 + (9.0 * cp + ap * bp) * h2
                                    + 4.0 * ap * cp * h + bp * cp) / (den_p * den_p)
        if tb > 0.0:
            hk = h + kb
            f += tb * kb / hk
            df_dh_neg += tb * kb / (hk * hk)

        df_dph = _LN10 * h * df_dh_neg
        # Sortie en espace-pH : garantit la précision même à faible alcalinité
        if df_dph > 0.0 and abs(f) / df_dph < 1e-13:
            break
        if f < 0.0:
            lo = ph
        else:
            hi = ph

        cand = ph - f / df_dph if df_dph > 1e-30 else 0.5 * (lo + hi)
        if lo < cand < hi:
            if abs(cand - ph) < 1e-12:
                ph = cand
                break
            ph = cand
        else:
            ph = 0.5 * (lo + hi)
            if hi - lo < 1e-12:
                break

    if 0.1 < ph < 15.9:
        _TLS.ph = ph

    h = math.exp(-_LN10 * ph)
    den = 1.0 + k1 / h + k12 / (h * h)
    co2_mol_l = dic / den
    return Carbonate(
        ph=ph,
        co2_free_gC_m3=co2_mol_l * 1000.0 * MOLAR_MASS_C,
        hco3_mol_m3=dic * (k1 / h) / den * 1000.0,
        co3_mol_m3=dic * (k12 / (h * h)) / den * 1000.0,
    )


@lru_cache(maxsize=1024)
def _speciate_cached(
    alk_eq_m3: float,
    dic_gC_m3: float,
    t_c: float,
    sal_ppt: float,
    po4_gP_m3: float,
    borate: bool,
) -> Carbonate:
    return _solve_newton_core(alk_eq_m3, dic_gC_m3, t_c, sal_ppt, po4_gP_m3, borate, _last_ph())


def speciate_newton(
    alk_eq_m3: float,
    dic_gC_m3: float,
    t_c: float,
    sal_ppt: float = 0.0,
    po4_gP_m3: float = 0.0,
    borate: bool = True,
    ph_guess: float | None = None,
) -> Carbonate:
    """Spéciation par Newton–Raphson sécurisé sur pH in [0, 16] (avec cache + warm-start)."""
    alk = max(0.0, float(alk_eq_m3))
    dic = max(0.0, float(dic_gC_m3))
    tc = float(t_c)
    sal = max(0.0, float(sal_ppt))
    po4 = max(0.0, float(po4_gP_m3))
    bor = bool(borate)
    if ph_guess is None:
        return _speciate_cached(alk, dic, tc, sal, po4, bor)
    g = float(ph_guess)
    ph_init = g if math.isfinite(g) else _last_ph()
    return _solve_newton_core(alk, dic, tc, sal, po4, bor, ph_init)


# Eau neuve sans pH mesuré : toute l'alcalinité carbonatée est supposée être du bicarbonate, soit
# 1 mole de carbone par équivalent (≈ 12 g C/éq ; pH d'équilibre voisin de 8,3).
C_PAR_EQ_BICARBONATE: float = 12.0


def dic_depuis_alcalinite(alk_eq_m3: float, ph: float | None = None, t_c: float = 25.0,
                          sal_ppt: float = 0.0, po4_gP_m3: float = 0.0,
                          borate: bool = True) -> float:
    """Carbone minéral dissous (g C/m³) d'une eau, d'après son ALK du modèle et son pH.

    C'est l'équation de :func:`speciate_newton` résolue pour le carbone au lieu du pH : le pH
    recalculé avec ce résultat est donc celui donné ici. Sans pH : voir ``C_PAR_EQ_BICARBONATE``."""
    alk = max(0.0, float(alk_eq_m3))
    po4 = max(0.0, float(po4_gP_m3))
    if ph is None:
        return C_PAR_EQ_BICARBONATE * max(0.0, alk - po4 / MOLAR_MASS_P)
    t, sal = float(t_c), max(0.0, float(sal_ppt))
    h = 10.0 ** (-float(ph))
    k1, k2, kw = carbonate_k(t, sal)
    reste = alk * 1e-3 - kw / h + h                    # alcalinité portée par les carbonates
    if po4 > 0.0:
        kp1, kp2, kp3 = phosphate_k(t, sal)
        a, b, c = kp1, kp1 * kp2, kp1 * kp2 * kp3
        reste -= (po4 / MOLAR_MASS_P * 1e-3 * (a * h * h + 2.0 * b * h + 3.0 * c)
                  / (h ** 3 + a * h * h + b * h + c))
    if borate and sal > 0.0:
        tb = _BORON_MOL_KG_35 * (sal / 35.0) * seawater_density_kg_L(t, sal)
        kb = borate_kb(t, sal)
        reste -= tb * kb / (h + kb)
    dic = reste * (h * h + k1 * h + k1 * k2) / (k1 * h + 2.0 * k1 * k2)
    return max(0.0, dic) * MOLAR_MASS_C * 1000.0


def alk_titree(alk_model_eq_m3: float, po4_gP_m3: float) -> float:
    """Alcalinité titrée (TA, eq/m³ = meq/L) à partir de l'ALK du modèle.

    Le solveur compte le phosphate à partir de H3PO4 : ALK_modèle = TA + P_total (mol/m³).
    La titration de terrain (pH 4,5) prend H2PO4- comme référence, d'où TA = ALK - P.
    """
    return float(alk_model_eq_m3) - max(0.0, float(po4_gP_m3)) / MOLAR_MASS_P


def alk_modele(alk_titree_eq_m3: float, po4_gP_m3: float) -> float:
    """Inverse de alk_titree : ALK du modèle à partir d'une alcalinité titrée mesurée."""
    return float(alk_titree_eq_m3) + max(0.0, float(po4_gP_m3)) / MOLAR_MASS_P


@lru_cache(maxsize=512)
def pka_nh4(t_c: float, sal_ppt: float = 0.0) -> float:
    pka = 0.09018 + 2729.92 / (t_c + 273.15)
    s = max(0.0, sal_ppt)
    if s <= 0.0:
        return pka
    ionic = 19.9273 * s / (1000.0 - 1.005109 * s)
    return pka + (0.1552 - 0.0003142 * t_c) * ionic


@lru_cache(maxsize=512)
def pka_hno2(t_c: float, sal_ppt: float = 0.0) -> float:
    pka = 2300.0 / ((t_c + 273.15) * _LN10)
    s = max(0.0, sal_ppt)
    return pka - 0.27 * (s / 35.0) if s > 0.0 else pka


@lru_cache(maxsize=512)
def pka_h2s(t_c: float, sal_ppt: float = 0.0) -> float:
    """pKa1(H2S / HS-) — Millero et al. (1988), source unique centralisée."""
    s = max(0.0, float(sal_ppt))
    return 7.04 - 0.012 * (float(t_c) - 25.0) - 0.15 * (s / 35.0)


def _pwv_atm(tk: float) -> float:
    return math.exp(11.8571 - 3840.70 / tk - 216961.0 / (tk * tk))


@lru_cache(maxsize=512)
def o2_sat_bk(t_c: float, sal_ppt: float = 0.0, p_atm_kpa: float = 93.76) -> float:
    """Saturation O2 (g/m³) Benson & Krause (1984) sans double comptage beta_sal."""
    tk = t_c + 273.15
    ln_c0 = (-139.34411 + 1.575701e5 / tk - 6.642308e7 / tk**2
             + 1.243800e10 / tk**3 - 8.621949e11 / tk**4)
    s = max(0.0, sal_ppt)
    ln_fs = -s * (0.017674 - 10.754 / tk + 2140.7 / tk**2)
    p_wv = _pwv_atm(tk)
    p_atm = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)
    theta = 0.000975 - 1.426e-5 * t_c + 6.436e-8 * t_c**2
    f_p = ((p_atm - p_wv) / (1.0 - p_wv)) * ((1.0 - theta * p_atm) / (1.0 - theta))
    return math.exp(ln_c0 + ln_fs) * f_p


@lru_cache(maxsize=512)
def co2_sat_weiss(t_c: float, sal_ppt: float = 0.0, p_atm_kpa: float = 93.76,
                  co2_ppm: float = 425.0) -> float:
    """CO2* dissous à l'équilibre atmosphérique (g C/m³) avec correction P_wv(T)."""
    tk = t_c + 273.15
    t100 = tk / 100.0
    s = max(0.0, sal_ppt)
    ln_k0 = (-58.0931 + 90.5069 / t100 + 22.2940 * math.log(t100)
             + s * (0.027766 - 0.025888 * t100 + 0.0050578 * t100**2))
    p_wv = _pwv_atm(tk)
    p_atm = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)
    p_co2_atm = (co2_ppm * 1e-6) * (p_atm - p_wv)
    return math.exp(ln_k0) * p_co2_atm * 1000.0 * MOLAR_MASS_C


@lru_cache(maxsize=512)
def n2_sat_he(t_c: float, sal_ppt: float = 0.0, p_atm_kpa: float = 93.76) -> float:
    """Solubilité N2 (g N/m³) Hamme & Emerson (2004) avec densité eau de mer."""
    tk = t_c + 273.15
    ts = math.log((298.15 - t_c) / tk)
    s = max(0.0, sal_ppt)
    ln_c = (6.42931 + 2.92704 * ts + 4.32531 * ts**2 + 4.69149 * ts**3
            + s * (-7.44129e-3 - 8.02566e-3 * ts - 1.46775e-2 * ts**2))
    p_wv = _pwv_atm(tk)
    p = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)
    f_p = (p - p_wv) / (1.0 - p_wv)
    rho = seawater_density_kg_L(t_c, s)
    return math.exp(ln_c) * rho * (MOLAR_MASS_N2 / 1000.0) * f_p

