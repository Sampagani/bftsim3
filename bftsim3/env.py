"""Modules environnementaux v2 : sédimentation/H2S, décanteur, évaporation (T_eau fixe)."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from bftsim3.chemistry import pka_h2s, speciate_newton
from bftsim3.states import S, CompiledReaction, compile_reaction, tss_gMS_m3


@dataclass
class EnvParams:
    # Sédimentation & diagenèse benthique
    sedimentation_on: bool = True
    v_settle_m_d: float = 0.25       # chute nette en bassin brassé (floc maintenu en suspension)
    r_settle_min: float = 1.5
    beta_min: float = 0.5
    k_sed_min: float = 0.05
    K_O2_sed: float = 0.50
    theta_sed: float = 1.07
    T_ref_sed: float = 28.0
    L_aer_gCOD_m2: float = 60.0
    k_sed_denit: float = 0.05
    f_sed_denit: float = 0.35         # facteur empirique de la dénitrification benthique (ex-magic number)
    K_NO3_sed: float = 0.50
    k_sed_ferm: float = 0.02
    k_resusp: float = 0.10
    k_La_crit: float = 3.0            # 1/h
    # Cycle du soufre (H2S)
    h2s_dyn_on: bool = True
    k_sed_so4: float = 0.04
    K_SO4_sed: float = 5.0
    k_h2s_ox: float = 10.0
    K_O2_h2s: float = 0.20
    f_H2S_O2: float = 0.85
    # Décanteur couplé (clarifier)
    clarifier_on: bool = False
    k_clar_d: float = 2.0
    eta_trap: float = 0.65
    k_ras_d: float = 0.50
    q_clar_den: float = 0.15
    K_NO3_clar: float = 0.50
    K_S_clar: float = 20.0
    b_clar: float = 0.25
    f_XI_clar: float = 0.20
    # Évaporation & appoint constant (sans thermique)
    evap_rate_d: float = 0.0
    makeup_sal: float = 0.0
    makeup_cl: float = 0.0
    makeup_alk: float = 0.0
    makeup_no3: float = 0.0
    makeup_dic: float = 0.0
    makeup_o2: float = 0.0
    makeup_po4: float = 0.0
    makeup_tan: float = 0.0
    makeup_no2: float = 0.0
    makeup_so4: float = 0.0
    # Partage TSS/aération
    k_La_20: float = 4.5
    theta_aer: float = 1.024
    alpha_aer: float = 0.85
    alpha_tss_k: float = 7.71e-5
    conv_COD_VSS: float = 1.0 / 1.42
    conv_COD_MS: float = 0.873
    xmin_on: bool = True


class EnvSystem:
    """Système environnemental vectorisé, fermé à 1e-12 sur les 6 éléments."""

    def __init__(self, params: EnvParams) -> None:
        self.p = params
        closes_min = {"N": S.TAN, "COD": S.O2, "charge": S.ALK, "C": S.DIC, "P": S.PO4}
        closes_sed_den = {"COD": S.XSED, "N": S.TAN, "C": S.DIC, "charge": S.ALK, "P": S.PO4}
        closes_clar_den = {"COD": S.CXS, "N": S.TAN, "C": S.DIC, "charge": S.ALK, "P": S.PO4}

        specs: list[tuple[str, CompiledReaction]] = [
            # Sédimentation / resuspension
            ("sed_settle_xs", compile_reaction("sed_settle_xs", {S.XS: -1.0, S.XSED: 1.0}, {}, (S.XS,))),
            ("sed_settle_xmin", compile_reaction("sed_settle_xmin", {S.XMIN: -1.0, S.XSED_MIN: 1.0}, {}, (S.XMIN,))),
            ("sed_resusp_xs", compile_reaction("sed_resusp_xs", {S.XSED: -1.0, S.XS: 1.0}, {}, (S.XSED,))),
            ("sed_resusp_xmin", compile_reaction("sed_resusp_xmin", {S.XSED_MIN: -1.0, S.XMIN: 1.0}, {}, (S.XSED_MIN,))),
            # Diagenèse benthique & soufre
            ("sed_sod", compile_reaction("sed_sod", {S.XSED: -1.0}, closes_min, (S.XSED, S.O2))),
            ("sed_denit", compile_reaction("sed_denit", {S.NO3: -1.0, S.N2: 1.0}, closes_sed_den, (S.NO3, S.XSED))),
            ("sed_ferm", compile_reaction("sed_ferm", {S.XSED: -1.0, S.SS: 1.0}, {}, (S.XSED,))),
            ("sed_so4_red", compile_reaction("sed_so4_red", {S.SO4: -1.0, S.H2S: 1.0}, closes_sed_den, (S.SO4, S.XSED))),
            ("h2s_ox", compile_reaction("h2s_ox", {S.H2S: -1.0, S.SO4: 1.0}, {"COD": S.O2, "charge": S.ALK}, (S.H2S, S.O2, S.ALK))),
            ("h2s_vol", compile_reaction("h2s_vol", {S.H2S: -1.0}, {}, (S.H2S,), external=True)),
            # Décanteur couplé
            ("clar_trap_h", compile_reaction("clar_trap_h", {S.XH: -1.0, S.CXH: 1.0}, {}, (S.XH,))),
            ("clar_trap_s", compile_reaction("clar_trap_s", {S.XS: -1.0, S.CXS: 1.0}, {}, (S.XS,))),
            ("clar_trap_alg", compile_reaction("clar_trap_alg", {S.XALG: -1.0, S.CXALG: 1.0}, {}, (S.XALG,))),
            ("clar_trap_i", compile_reaction("clar_trap_i", {S.XI: -1.0, S.CXI: 1.0}, {}, (S.XI,))),
            ("clar_trap_min", compile_reaction("clar_trap_min", {S.XMIN: -1.0, S.CXMIN: 1.0}, {}, (S.XMIN,))),
            ("clar_ras_h", compile_reaction("clar_ras_h", {S.CXH: -1.0, S.XH: 1.0}, {}, (S.CXH,))),
            ("clar_ras_s", compile_reaction("clar_ras_s", {S.CXS: -1.0, S.XS: 1.0}, {}, (S.CXS,))),
            ("clar_ras_alg", compile_reaction("clar_ras_alg", {S.CXALG: -1.0, S.XALG: 1.0}, {}, (S.CXALG,))),
            ("clar_ras_i", compile_reaction("clar_ras_i", {S.CXI: -1.0, S.XI: 1.0}, {}, (S.CXI,))),
            ("clar_ras_min", compile_reaction("clar_ras_min", {S.CXMIN: -1.0, S.XMIN: 1.0}, {}, (S.CXMIN,))),
            ("clar_denit", compile_reaction("clar_denit", {S.NO3: -1.0, S.N2: 1.0}, closes_clar_den, (S.NO3, S.CXS, S.CXH))),
            ("clar_h_dxs", compile_reaction("clar_h_dxs", {S.CXH: -1.0, S.CXS: 1.0}, closes_min, (S.CXH,))),
            ("clar_h_dxi", compile_reaction("clar_h_dxi", {S.CXH: -1.0, S.CXI: 1.0}, {}, (S.CXH,))),
            ("clar_alg_dxs", compile_reaction("clar_alg_dxs", {S.CXALG: -1.0, S.CXS: 1.0}, closes_min, (S.CXALG,))),
            ("clar_alg_dxi", compile_reaction("clar_alg_dxi", {S.CXALG: -1.0, S.CXI: 1.0}, closes_min, (S.CXALG, S.PO4))),
            # Évaporation & appoint constant (externes)
            ("evap_sal", compile_reaction("evap_sal", {S.SAL: 1.0}, {}, (), external=True)),
            ("evap_cl", compile_reaction("evap_cl", {S.CL: 1.0}, {}, (), external=True)),
            ("evap_alk", compile_reaction("evap_alk", {S.ALK: 1.0}, {}, (), external=True)),
            ("evap_no3", compile_reaction("evap_no3", {S.NO3: 1.0}, {}, (), external=True)),
            ("evap_dic", compile_reaction("evap_dic", {S.DIC: 1.0}, {}, (), external=True)),
            ("evap_o2", compile_reaction("evap_o2", {S.O2: 1.0}, {}, (), external=True)),
            ("evap_po4", compile_reaction("evap_po4", {S.PO4: 1.0}, {}, (), external=True)),
            ("evap_tan", compile_reaction("evap_tan", {S.TAN: 1.0}, {}, (), external=True)),
            ("evap_no2", compile_reaction("evap_no2", {S.NO2: 1.0}, {}, (), external=True)),
            ("evap_so4", compile_reaction("evap_so4", {S.SO4: 1.0}, {}, (), external=True)),
        ]
        self.names = tuple(n for n, _ in specs)
        self.compiled = tuple(c for _, c in specs)
        self.nu_T = np.column_stack([c.nu for c in self.compiled])
        self.ext_mask = np.array([c.external for c in self.compiled], dtype=bool)
        self.nu_ext_T = self.nu_T[:, self.ext_mask]
        self._cache: list[tuple[bytes, float | None, np.ndarray]] = []

    def clear_cache(self) -> None:
        self._cache.clear()

    def rates(self, y: np.ndarray, kla_effective_d: float | None = None) -> np.ndarray:
        key = (y.tobytes(), kla_effective_d)
        for yr, kr, rr in self._cache:
            if key[0] == yr and key[1] == kr:
                return rr
        v = y.tolist()
        p = self.p
        depth = max(0.05, v[S.DEPTH])
        tc = v[S.TEMP]
        o2 = max(0.0, v[S.O2])
        no3 = max(0.0, v[S.NO3])
        alk = max(0.0, v[S.ALK])
        dic = max(0.0, v[S.DIC])
        xs = max(0.0, v[S.XS])
        xh = max(0.0, v[S.XH])
        xalg = max(0.0, v[S.XALG])
        xi = max(0.0, v[S.XI])
        xmin = max(0.0, v[S.XMIN])
        xsed = max(0.0, v[S.XSED])
        xsed_min = max(0.0, v[S.XSED_MIN])
        so4 = max(0.0, v[S.SO4])
        h2s = max(0.0, v[S.H2S])
        sal_ppt = max(0.0, v[S.SAL]) * 1e-3

        tss = tss_gMS_m3(v, p.conv_COD_VSS, p.conv_COD_MS, p.xmin_on)
        if kla_effective_d is None:
            alpha_eff = p.alpha_aer * math.exp(-p.alpha_tss_k * tss)
            kla_h = p.k_La_20 * (p.theta_aer ** (tc - 20.0)) * alpha_eff * max(0.0, v[S.AER_MULT])
            kla_d = 24.0 * kla_h
        else:
            kla_d = max(0.0, kla_effective_d)
            kla_h = kla_d / 24.0

        r_set_xs = r_set_min = r_res_xs = r_res_min = 0.0
        r_sod = r_sden = r_sferm = r_so4 = r_h2s_ox = r_h2s_vol = 0.0
        if p.sedimentation_on:
            dens_boost = 1.0 + p.beta_min * (xmin / max(1e-6, tss)) if tss > 0.0 else 1.0
            v_eff = p.v_settle_m_d * dens_boost
            if xs > 0.0:
                r_set_xs = (v_eff / depth) * xs
            if xmin > 0.0 and p.xmin_on:
                r_set_min = (p.r_settle_min * v_eff / depth) * xmin
            if p.k_resusp > 0.0 and kla_h > p.k_La_crit:
                fac_res = p.k_resusp * (kla_h / p.k_La_crit - 1.0)
                r_res_xs = fac_res * xsed
                r_res_min = fac_res * xsed_min

            ft_s = p.theta_sed ** (tc - p.T_ref_sed)
            if xsed > 0.0:
                load_sed = xsed * depth
                f_aer = min(1.0, p.L_aer_gCOD_m2 / load_sed) if (p.L_aer_gCOD_m2 > 0.0 and load_sed > 0.0) else 1.0
                xsed_aer = xsed * f_aer
                xsed_anox = max(0.0, xsed - xsed_aer)
                if o2 > 0.0:
                    r_sod = p.k_sed_min * ft_s * (o2 / (p.K_O2_sed + o2)) * xsed_aer
                anox_pool = xsed_anox + xsed_aer * (p.K_O2_sed / (p.K_O2_sed + o2))
                if no3 > 0.0 and p.k_sed_denit > 0.0:
                    r_sden = p.f_sed_denit * p.k_sed_denit * ft_s * (no3 / (p.K_NO3_sed + no3)) * anox_pool
                if p.k_sed_ferm > 0.0:
                    f_no3_blk = p.K_NO3_sed / (p.K_NO3_sed + no3)
                    r_sferm = p.k_sed_ferm * ft_s * f_no3_blk * anox_pool
                if p.h2s_dyn_on and so4 > 0.0 and p.k_sed_so4 > 0.0:
                    f_no3_blk = p.K_NO3_sed / (p.K_NO3_sed + no3)
                    r_so4 = (32.065 / 64.0) * p.k_sed_so4 * ft_s * f_no3_blk * (so4 / (p.K_SO4_sed + so4)) * anox_pool

        if p.h2s_dyn_on and h2s > 0.0:
            if o2 > 0.0 and alk > 0.0:
                r_h2s_ox = p.k_h2s_ox * (o2 / (p.K_O2_h2s + o2)) * h2s
            ph = speciate_newton(alk, dic, tc, sal_ppt=sal_ppt, po4_gP_m3=v[S.PO4], borate=True).ph
            f_h2s = 1.0 / (1.0 + 10.0 ** (ph - pka_h2s(tc, sal_ppt)))
            r_h2s_vol = p.f_H2S_O2 * kla_d * f_h2s * h2s

        r_th = r_ts = r_ta = r_ti = r_tm = 0.0
        r_rh = r_rs = r_ra = r_ri = r_rm = 0.0
        r_cden = r_ch_xs = r_ch_xi = r_ca_xs = r_ca_xi = 0.0
        if p.clarifier_on:
            cap = p.k_clar_d * p.eta_trap
            r_th, r_ts, r_ta, r_ti = cap * xh, cap * xs, cap * xalg, cap * xi
            r_tm = cap * xmin if p.xmin_on else 0.0
            cxh, cxs, cxa, cxi, cxm = (max(0.0, v[s]) for s in (S.CXH, S.CXS, S.CXALG, S.CXI, S.CXMIN))
            r_rh, r_rs, r_ra, r_ri, r_rm = p.k_ras_d * cxh, p.k_ras_d * cxs, p.k_ras_d * cxa, p.k_ras_d * cxi, p.k_ras_d * cxm
            if no3 > 0.0 and cxs > 0.0 and cxh > 0.0:
                r_cden = p.q_clar_den * (no3 / (p.K_NO3_clar + no3)) * (cxs / (p.K_S_clar + cxs)) * cxh
            r_ch_xs = (1.0 - p.f_XI_clar) * p.b_clar * cxh
            r_ch_xi = p.f_XI_clar * p.b_clar * cxh
            r_ca_xs = (1.0 - p.f_XI_clar) * p.b_clar * cxa
            r_ca_xi = p.f_XI_clar * p.b_clar * cxa if v[S.PO4] > 0.0 else 0.0

        ev = max(0.0, p.evap_rate_d)
        r_ev = (
            ev * p.makeup_sal, ev * p.makeup_cl, ev * p.makeup_alk,
            ev * p.makeup_no3, ev * p.makeup_dic, ev * p.makeup_o2, ev * p.makeup_po4,
            ev * p.makeup_tan, ev * p.makeup_no2, ev * p.makeup_so4,
        )

        out = np.array([
            r_set_xs, r_set_min, r_res_xs, r_res_min,
            r_sod, r_sden, r_sferm, r_so4, r_h2s_ox, r_h2s_vol,
            r_th, r_ts, r_ta, r_ti, r_tm, r_rh, r_rs, r_ra, r_ri, r_rm,
            r_cden, r_ch_xs, r_ch_xi, r_ca_xs, r_ca_xi,
            *r_ev,
        ], dtype=float)
        self._cache = (self._cache + [(key[0], key[1], out)])[-4:]
        return out

    def rhs(self, y: np.ndarray, kla_effective_d: float | None = None) -> np.ndarray:
        return self.nu_T @ self.rates(y, kla_effective_d)

    def external_flux(self, rho: np.ndarray) -> np.ndarray:
        return self.nu_ext_T @ rho[self.ext_mask]


