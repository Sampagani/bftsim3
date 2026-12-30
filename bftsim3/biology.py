"""Processus biologiques et physico-chimiques vectorisés (avec cycle EPS/biofloc)."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from bftsim3.chemistry import (
    co2_sat_weiss, n2_sat_he, o2_sat_bk, pka_hno2, pka_nh4, speciate_newton,
)
from bftsim3.states import COMP, S, CompiledReaction, compile_reaction, tss_gMS_m3


@dataclass(frozen=True)
class CarbonSource:
    """Source carbonée : pouvoir oxydant (COD) et voie d'entrée dans le modèle."""
    key: str
    label: str
    g_cod_per_g: float
    route: str           # "SMEL" = soluble ; "XS" = particulaire (hydrolyse préalable)
    note: str


CARBON_SOURCES: dict[str, CarbonSource] = {
    "molasses": CarbonSource("molasses", "Mélasse de canne", 0.70, "SMEL",
                             "sucres ~50 % ; soluble, assimilable immédiatement"),
    "wheat_flour": CarbonSource("wheat_flour", "Farine de blé", 1.05, "XS",
                                "amidon ~70 % ; Soliman & Abdel-Tawwab 2022 (doi 10.2478/aoas-2022-0025) : meilleur floc que la mélasse"),
    "wheat_bran": CarbonSource("wheat_bran", "Son de blé", 0.95, "XS",
                               "amidon 15-20 %, fibres ~40 % ; hydrolyse plus lente"),
    "rice_bran": CarbonSource("rice_bran", "Son de riz", 1.15, "XS",
                              "amidon 30-35 %, lipides 15-20 %"),
}


def carbon_source(key: str) -> CarbonSource:
    """Source par clé ; erreur explicite plutôt que repli silencieux sur la mélasse."""
    try:
        return CARBON_SOURCES[key]
    except KeyError:
        raise ValueError(
            f"source de carbone inconnue : {key!r} ; choisir parmi {sorted(CARBON_SOURCES)}"
        ) from None


@dataclass
class BioParams:
    # Aération & gaz
    k_La_20: float = 6.0
    theta_aer: float = 1.024
    alpha_aer: float = 0.85
    alpha_tss_k: float = 7.71e-5
    P_atm_kPa: float = 101.325       # niveau de la mer ; altitude du site via `altitude_m` du scénario
    co2_ppm: float = 425.0
    DO_cible: float = 4.5
    kla_boost_max: float = 2.0
    f_CO2_O2: float = 0.88
    f_N2_O2: float = 0.95
    k_NH3_20: float = 0.0566
    theta_NH3: float = 1.1388
    # Hétérotrophes + matrice EPS
    mu_max_H: float = 4.80
    K_S: float = 8.0
    K_O2_H: float = 0.20
    K_NH4_H: float = 0.15
    K_PO4_het: float = 0.01
    Y_H: float = 0.63
    Y_H_mel: float = 0.708
    f_EPS: float = 0.25
    probiotic_cfu_ml: float = 1.0e6
    probiotic_ref_cfu: float = 1.0e6
    k_probiotic: float = 0.12
    # Au-delà de cet écart au fond (en log10), une dose plus forte n'apporte plus rien : quatre
    # essais à plusieurs doses sur cinq montrent un optimum puis une baisse (S001, S003, S006,
    # S016 ; voir CATALOGUE_ETUDES_PROBIOTIQUES.md). 2 log10 = la pleine dose de l'app, 10^8.
    probiotic_log_max: float = 2.0
    # Nitrification : aucun gain. S011, le seul essai qui mesure un consortium de Bacillus sur
    # un biofiltre d'élevage, ne trouve aucune différence sur TAN, NH3, NO2 ni NO3 ; S020
    # (biofloc) et S017 non plus. L'ancienne valeur 0,10 venait d'un essai en milieu liquide.
    # Reste réglable pour explorer une hypothèse, mais le défaut est 0.
    k_probiotic_nit: float = 0.0
    probiotic_interval_d: float = 0.0
    probiotic_dose_cfu_ml: float = 1.0e8
    probiotic_half_life_d: float = 7.0
    # « Pleine dose » des essais publiés : la protection NH3 du poisson (FishParams) est entière
    # à ce niveau dans l'eau, et proportionnelle au log du niveau en dessous.
    probiotic_full_cfu_ml: float = 1.0e8
    floc_seed_startup_d: float = 7.0
    T_min_bact: float = 5.0
    T_opt_bact: float = 30.0
    T_max_bact: float = 42.0
    b_T_bact: float = 4.0
    b_H: float = 0.15
    b_EPS: float = 0.15
    k_H: float = 5.20
    k_H_XF: float = 5.20             # 1/j à 30 °C : hydrolyse de XF, à caler sur les MES. Cellulose avec oxygène : 0,35 à 3,74 /j à 20 °C, soit 0,5 à 5,8 ici (REFERENCES.md n° 29)
    K_X: float = 1.00
    q_den: float = 0.10
    K_NO3: float = 0.50
    K_O2_den: float = 0.20
    k_urea: float = 1.0
    f_XI: float = 0.10
    f_lysis_XS: float = 0.70
    # Nitrification
    mu_max_AOB: float = 0.85
    K_NH4_AOB: float = 0.70
    K_O2_AOB: float = 0.90
    Y_AOB: float = 0.15
    b_AOB: float = 0.08
    mu_max_NOB: float = 0.75
    K_NO2_NOB: float = 0.50
    K_O2_NOB: float = 1.20
    Y_NOB: float = 0.06
    b_NOB: float = 0.07
    K_ALK: float = 0.50
    K_PO4_nit: float = 0.01
    theta_nit: float = 1.08
    theta_nit_NOB: float = 1.06
    T_ref_nit: float = 20.0
    T_opt_nit_hi: float = 34.0       # au-delà de 34 °C, freinage thermique (neutre <= 34 °C)
    T_max_nit: float = 42.0          # arrêt total de nitrification à 42 °C
    K_I_FA_AOB: float = 35.0
    K_I_FA_NOB: float = 0.35
    K_I_FNA: float = 0.030
    pH_lo_nit: float = 6.5
    pH_hi_nit: float = 9.0
    # Algues (Beer-Lambert actif)
    mu_max_ALG: float = 1.50
    K_N_ALG: float = 0.02           # affinité des algues pour l'azote (mg N/L) ; 0,01 à 0,045 : manuel de Cornell, ch. 12
    K_CO2_ALG: float = 0.03         # affinité des algues pour le CO2 (g C/m³) ; Chlorella 2,5 µmol/L : Ji et al. 2017
    K_I_ALG: float = 100.0
    K_PO4_alg: float = 0.02
    Q_10_ALG: float = 2.0
    T_opt_alg_hi: float = 35.0      # au-delà de 35 °C, frein thermique propre aux algues
    T_max_alg: float = 40.0         # arrêt total de la croissance algale à 40 °C
    b_ALG: float = 0.10
    k_light_bg: float = 0.50
    k_light_tss: float = 0.174      # atténuation de la lumière par les MES (m²/g) ; matière organique, QUAL2K : Montana DEQ 2013
    # Contrôle alcalinité & carbone
    pH_cible: float = 7.3
    gain_alk_ph: float = 2.0
    tau_dose: float = 1.0 / 24.0
    C_per_eq: float = 12.011
    # g DCO de carbone / g N de TAN. 16,14 = 1/(0,0875 x Y_H_mel) ignore les EPS (moins riches en N) :
    # l'assimilation complète demanderait ~18,7 (voir carbon_ratio_assimilation_totale). Avec 16,14,
    # ~14 % du TAN est volontairement laissé à la nitrification (choix du calage, non modifié).
    carbon_ratio: float = 16.14
    carbon_source: str = "molasses"
    DO_min_carbone: float = 2.5
    ramp_o2_carbone: float = 0.5
    ramp_o2_dmin: float = 0.01
    n_hill_fa: float = 2.0
    # Solides
    conv_COD_VSS: float = 1.0 / 1.42
    conv_COD_MS: float = 0.873
    xmin_on: bool = True


def pression_altitude_kpa(altitude_m: float) -> float:
    """Pression atmosphérique standard (kPa) à une altitude donnée (atmosphère normalisée OACI)."""
    return 101.325 * (1.0 - 2.25577e-5 * float(altitude_m)) ** 5.25588


def carbon_ratio_assimilation_totale(p: BioParams) -> float:
    """Ratio DCO/N qui ferait assimiler tout le TAN par les hétérotrophes (XH + EPS) sur mélasse."""
    from bftsim3.states import COMP, ELEMENTS
    i_n = ELEMENTS.index("N")
    n_xh = float(COMP[i_n, int(S.XH)])
    n_eps = float(COMP[i_n, int(S.XEPS)])
    return 1.0 / (p.Y_H_mel * ((1.0 - p.f_EPS) * n_xh + p.f_EPS * n_eps))


def _monod(c: float, k: float) -> float:
    return c / (k + c) if c > 0.0 else 0.0


class BioSystem:
    """Assembleur vectorisé sans allocation de dict à l'exécution."""

    def __init__(self, params: BioParams) -> None:
        self.p = params
        p = params
        if p.C_per_eq > 0.0 and p.pH_cible > 8.15:
            raise ValueError(f"pH_cible={p.pH_cible} inatteignable avec NaHCO3 (C_per_eq>0)")
        if p.T_max_nit <= p.T_opt_nit_hi:
            raise ValueError(f"T_max_nit ({p.T_max_nit}) doit être > T_opt_nit_hi ({p.T_opt_nit_hi})")
        if p.T_max_alg <= p.T_opt_alg_hi:
            raise ValueError(f"T_max_alg ({p.T_max_alg}) doit être > T_opt_alg_hi ({p.T_opt_alg_hi})")

        self._src_key = p.carbon_source
        self._route_xs = 1.0 if carbon_source(p.carbon_source).route == "XS" else 0.0
        ph_opt = 0.5 * (p.pH_lo_nit + p.pH_hi_nit)
        self._norm_ph = 1.0 / (1.0 + 10.0 ** (p.pH_lo_nit - ph_opt) + 10.0 ** (ph_opt - p.pH_hi_nit))

        i_n_xb = float(COMP[0, int(S.XH)])
        c_urea = float(COMP[1, int(S.UREA)])
        closes_bio = {"N": S.TAN, "COD": S.O2, "charge": S.ALK, "C": S.DIC, "P": S.PO4}
        closes_den = {"COD": S.SS, "N": S.TAN, "C": S.DIC, "charge": S.ALK, "P": S.PO4}

        specs: list[tuple[str, CompiledReaction]] = [
            ("het_growth_ss", compile_reaction(
                "het_growth_ss", {S.SS: -1.0 / p.Y_H, S.XH: 1.0 - p.f_EPS, S.XEPS: p.f_EPS},
                closes_bio, (S.SS, S.TAN, S.O2, S.PO4, S.ALK))),
            ("het_growth_mel", compile_reaction(
                "het_growth_mel", {S.SMEL: -1.0 / p.Y_H_mel, S.XH: 1.0 - p.f_EPS, S.XEPS: p.f_EPS},
                closes_bio, (S.SMEL, S.TAN, S.O2, S.PO4, S.ALK))),
            ("het_decay_min", compile_reaction(
                "het_decay_min", {S.XH: -1.0}, closes_bio, (S.XH, S.O2))),
            ("het_decay_xs", compile_reaction(
                "het_decay_xs", {S.XH: -1.0, S.XS: 1.0}, closes_bio, (S.XH,))),
            ("het_decay_xi", compile_reaction(
                "het_decay_xi", {S.XH: -1.0, S.XI: 1.0}, {}, (S.XH,))),
            ("eps_decay_min", compile_reaction(
                "eps_decay_min", {S.XEPS: -1.0}, closes_bio, (S.XEPS, S.O2))),
            ("hydrolysis", compile_reaction(
                "hydrolysis", {S.XS: -1.0, S.SS: 1.0}, {}, (S.XS, S.XH))),
            ("hydrolysis_xf", compile_reaction(
                "hydrolysis_xf", {S.XF: -1.0, S.SS: 1.0},
                {"N": S.TAN, "P": S.PO4, "charge": S.ALK}, (S.XF, S.XH, S.TAN, S.PO4, S.ALK))),
            ("urea_hyd", compile_reaction(
                "urea_hyd", {S.UREA: -1.0, S.DIC: c_urea},
                {"N": S.TAN, "charge": S.ALK}, (S.UREA,))),
            ("denit", compile_reaction(
                "denit", {S.NO3: -1.0, S.N2: 1.0}, closes_den, (S.NO3, S.XH, S.SS))),
            ("aob_growth", compile_reaction(
                "aob_growth",
                {S.TAN: -1.0 / p.Y_AOB, S.NO2: 1.0 / p.Y_AOB - i_n_xb, S.XAOB: 1.0},
                {"COD": S.O2, "charge": S.ALK, "C": S.DIC, "P": S.PO4},
                (S.TAN, S.O2, S.XAOB, S.PO4, S.ALK, S.DIC))),
            ("nob_growth", compile_reaction(
                "nob_growth",
                {S.NO2: -1.0 / p.Y_NOB, S.NO3: 1.0 / p.Y_NOB - i_n_xb, S.XNOB: 1.0},
                {"COD": S.O2, "charge": S.ALK, "C": S.DIC, "P": S.PO4},
                (S.NO2, S.O2, S.XNOB, S.PO4, S.DIC))),
            ("aob_decay_min", compile_reaction(
                "aob_decay_min", {S.XAOB: -1.0}, closes_bio, (S.XAOB, S.O2))),
            ("aob_decay_xs", compile_reaction(
                "aob_decay_xs", {S.XAOB: -1.0, S.XS: 1.0}, closes_bio, (S.XAOB,))),
            ("aob_decay_xi", compile_reaction(
                "aob_decay_xi", {S.XAOB: -1.0, S.XI: 1.0}, {}, (S.XAOB,))),
            ("nob_decay_min", compile_reaction(
                "nob_decay_min", {S.XNOB: -1.0}, closes_bio, (S.XNOB, S.O2))),
            ("nob_decay_xs", compile_reaction(
                "nob_decay_xs", {S.XNOB: -1.0, S.XS: 1.0}, closes_bio, (S.XNOB,))),
            ("nob_decay_xi", compile_reaction(
                "nob_decay_xi", {S.XNOB: -1.0, S.XI: 1.0}, {}, (S.XNOB,))),
            ("alg_photo_nh4", compile_reaction(
                "alg_photo_nh4", {S.XALG: 1.0},
                {"N": S.TAN, "COD": S.O2, "C": S.DIC, "charge": S.ALK, "P": S.PO4},
                (S.XALG, S.TAN, S.ALK, S.DIC, S.PO4))),
            ("alg_photo_no3", compile_reaction(
                "alg_photo_no3", {S.XALG: 1.0},
                {"N": S.NO3, "COD": S.O2, "C": S.DIC, "charge": S.ALK, "P": S.PO4},
                (S.XALG, S.NO3, S.DIC, S.PO4))),
            ("alg_decay_min", compile_reaction(
                "alg_decay_min", {S.XALG: -1.0}, closes_bio, (S.XALG, S.O2))),
            ("alg_decay_xs", compile_reaction(
                "alg_decay_xs", {S.XALG: -1.0, S.XS: 1.0}, closes_bio, (S.XALG,))),
            # Processus externes
            ("otr", compile_reaction("otr", {S.O2: 1.0}, {}, (), external=True)),
            ("o2_degas", compile_reaction("o2_degas", {S.O2: -1.0}, {}, (S.O2,), external=True)),
            ("co2_strip", compile_reaction("co2_strip", {S.DIC: -1.0}, {}, (S.DIC,), external=True)),
            ("co2_absorb", compile_reaction("co2_absorb", {S.DIC: 1.0}, {}, (), external=True)),
            ("n2_degas", compile_reaction("n2_degas", {S.N2: -1.0}, {}, (S.N2,), external=True)),
            ("nh3_vol", compile_reaction(
                "nh3_vol", {S.TAN: -1.0, S.ALK: -1.0 / 14.0}, {}, (S.TAN, S.ALK), external=True)),
            ("alk_dose", compile_reaction(
                "alk_dose", {S.ALK: 1.0, S.DIC: p.C_per_eq}, {}, (), external=True)),
            ("carbon_dose", compile_reaction(
                "carbon_dose", {S.SMEL: 1.0}, {}, (), external=True)),
            ("carbon_dose_xs", compile_reaction(
                "carbon_dose_xs", {S.XS: 1.0}, {}, (), external=True)),
        ]

        self.names = tuple(n for n, _ in specs)
        self.compiled = tuple(c for _, c in specs)
        self.nu_T = np.column_stack([c.nu for c in self.compiled])
        self.ext_mask = np.array([c.external for c in self.compiled], dtype=bool)
        self.nu_ext_T = self.nu_T[:, self.ext_mask]
        self._tan_load_macro: float = 0.0
        self._cache: list[tuple[bytes, np.ndarray]] = []

    def clear_cache(self) -> None:
        self._cache.clear()

    def set_fish_tan_load(self, tan_load_gN_m3_d: float) -> None:
        self._tan_load_macro = max(0.0, float(tan_load_gN_m3_d))

    def carbon_pulse(self, y: np.ndarray, tan_load_gN_m3_d: float,
                     interval_d: float) -> tuple[np.ndarray, float]:
        p = self.p
        o2 = max(0.0, float(y[S.O2]))
        f_o2_c = min(1.0, max(0.0, (o2 - p.DO_min_carbone) / p.ramp_o2_carbone)) if p.DO_min_carbone > 0.0 else 1.0
        cod = p.carbon_ratio * max(0.0, float(tan_load_gN_m3_d)) * interval_d * f_o2_c
        dvec = np.zeros(S.N_STATES, dtype=float)
        if p.carbon_source != self._src_key:
            self._src_key = p.carbon_source
            self._route_xs = 1.0 if carbon_source(p.carbon_source).route == "XS" else 0.0
        dvec[int(S.XS if self._route_xs > 0.5 else S.SMEL)] = cod
        return dvec, cod

    def rates(self, y: np.ndarray) -> np.ndarray:
        key = y.tobytes()
        for yr, rr in self._cache:
            if key == yr:
                return rr
        v = y.tolist()
        p = self.p
        tan = max(0.0, v[S.TAN])
        no2 = max(0.0, v[S.NO2])
        no3 = max(0.0, v[S.NO3])
        o2 = max(0.0, v[S.O2])
        alk = max(0.0, v[S.ALK])
        dic = max(0.0, v[S.DIC])
        ss = max(0.0, v[S.SS])
        smel = max(0.0, v[S.SMEL])
        xh = max(0.0, v[S.XH])
        xs = max(0.0, v[S.XS])
        xeps = max(0.0, v[S.XEPS])
        xalg = max(0.0, v[S.XALG])
        xaob = max(0.0, v[S.XAOB])
        xnob = max(0.0, v[S.XNOB])
        n2 = max(0.0, v[S.N2])
        urea = max(0.0, v[S.UREA])
        po4 = max(0.0, v[S.PO4])
        sal_ppt = max(0.0, v[S.SAL]) * 1e-3
        depth = max(0.05, v[S.DEPTH])
        tc = v[S.TEMP]
        par = max(0.0, v[S.PAR])

        carb = speciate_newton(alk, dic, tc, sal_ppt=sal_ppt, po4_gP_m3=po4, borate=True)
        ph = carb.ph
        f_nh3 = 1.0 / (1.0 + 10.0 ** (pka_nh4(tc, sal_ppt) - ph))
        fa = tan * f_nh3
        fna = no2 / (1.0 + (10.0 ** (-pka_hno2(tc, sal_ppt))) * (10.0 ** ph))
        tss = tss_gMS_m3(v, p.conv_COD_VSS, p.conv_COD_MS, p.xmin_on)

        # Hétérotrophes + EPS
        if tc <= p.T_min_bact or tc >= p.T_max_bact:
            ft_h = 0.0
        else:
            v_t = ((tc - p.T_min_bact) / (p.T_opt_bact - p.T_min_bact) if tc < p.T_opt_bact
                   else (p.T_max_bact - tc) / (p.T_max_bact - p.T_opt_bact))
            ft_h = (v_t ** p.b_T_bact) * math.exp(p.b_T_bact * (1.0 - v_t))
        if p.probiotic_cfu_ml > p.probiotic_ref_cfu:
            # Écart au fond en log10, plafonné à l'optimum des essais à plusieurs doses.
            log_prob = min(p.probiotic_log_max,
                           math.log10(p.probiotic_cfu_ml / max(1.0, p.probiotic_ref_cfu)))
            f_prob = 1.0 + p.k_probiotic * log_prob
            f_prob_nit = 1.0 + p.k_probiotic_nit * log_prob
        else:
            f_prob = 1.0
            f_prob_nit = 1.0
        den_s = p.K_S + ss + smel
        lim_h = (ft_h * f_prob * p.mu_max_H * _monod(tan, p.K_NH4_H) * _monod(o2, p.K_O2_H)
                 * _monod(po4, p.K_PO4_het) * xh)
        r_het_ss = lim_h * (ss / den_s) if (ss > 0.0 and alk > 0.0) else 0.0
        r_het_mel = lim_h * (smel / den_s) if (smel > 0.0 and alk > 0.0) else 0.0
        r_het_dec = ft_h * p.b_H * xh
        f_ox = min(1.0, o2 / p.ramp_o2_dmin)
        r_het_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_het_dec * f_ox if xh > 0.0 else 0.0
        r_het_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_het_dec if xh > 0.0 else 0.0
        r_het_dxi = p.f_XI * r_het_dec if xh > 0.0 else 0.0
        r_eps_dmin = ft_h * p.b_EPS * xeps * f_ox if xeps > 0.0 else 0.0
        r_hyd = ft_h * p.k_H * (xs / (p.K_X * xh + xs)) * xh if (xs > 0.0 and xh > 0.0) else 0.0
        xf = max(0.0, v[S.XF])
        r_hyd_xf = (ft_h * p.k_H_XF * (xf / (p.K_X * xh + xf)) * xh
                    * _monod(tan, p.K_NH4_H) * _monod(po4, p.K_PO4_het)
                    if (xf > 0.0 and xh > 0.0 and tan > 0.0 and po4 > 0.0 and alk > 0.0) else 0.0)
        r_urea = ft_h * p.k_urea * urea if urea > 0.0 else 0.0
        r_denit = (ft_h * p.q_den * _monod(no3, p.K_NO3) * (p.K_O2_den / (p.K_O2_den + o2))
                   * _monod(ss, p.K_S) * _monod(po4, p.K_PO4_het) * xh) if (no3 > 0.0 and xh > 0.0 and ss > 0.0) else 0.0

        # Nitrification (frein haute température au-dessus de T_opt_nit_hi)
        ft_n = p.theta_nit ** (tc - p.T_ref_nit)
        ft_n_nob = p.theta_nit_NOB ** (tc - p.T_ref_nit)
        f_nit_hi = (1.0 if tc <= p.T_opt_nit_hi
                    else (max(0.0, (p.T_max_nit - tc) / (p.T_max_nit - p.T_opt_nit_hi)) ** 2))
        f_alg_hi = (1.0 if tc <= p.T_opt_alg_hi
                    else (max(0.0, (p.T_max_alg - tc) / (p.T_max_alg - p.T_opt_alg_hi)) ** 2))
        f_ph_nit = min(1.0, (1.0 / (1.0 + 10.0 ** (p.pH_lo_nit - ph) + 10.0 ** (ph - p.pH_hi_nit))) / self._norm_ph)
        r_aob = (p.mu_max_AOB * f_prob_nit * ft_n * f_nit_hi * f_ph_nit / (1.0 + (fa / p.K_I_FA_AOB) ** p.n_hill_fa)
                 * _monod(tan, p.K_NH4_AOB) * _monod(o2, p.K_O2_AOB) * _monod(alk, p.K_ALK)
                 * _monod(po4, p.K_PO4_nit) * xaob) if (tan > 0.0 and o2 > 0.0 and xaob > 0.0 and po4 > 0.0 and alk > 0.0 and dic > 0.0 and f_nit_hi > 0.0) else 0.0
        r_nob = (p.mu_max_NOB * f_prob_nit * ft_n_nob * f_nit_hi * f_ph_nit / ((1.0 + fa / p.K_I_FA_NOB) * (1.0 + fna / p.K_I_FNA))
                 * _monod(no2, p.K_NO2_NOB) * _monod(o2, p.K_O2_NOB)
                 * _monod(po4, p.K_PO4_nit) * xnob) if (no2 > 0.0 and o2 > 0.0 and xnob > 0.0 and po4 > 0.0 and dic > 0.0 and f_nit_hi > 0.0) else 0.0

        r_aob_dec = ft_n * p.b_AOB * xaob
        r_aob_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_aob_dec * f_ox if xaob > 0.0 else 0.0
        r_aob_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_aob_dec if xaob > 0.0 else 0.0
        r_aob_dxi = p.f_XI * r_aob_dec if xaob > 0.0 else 0.0
        r_nob_dec = ft_n_nob * p.b_NOB * xnob
        r_nob_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_nob_dec * f_ox if xnob > 0.0 else 0.0
        r_nob_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_nob_dec if xnob > 0.0 else 0.0
        r_nob_dxi = p.f_XI * r_nob_dec if xnob > 0.0 else 0.0

        # Algues + Beer-Lambert + frein thermique propre > 35 °C
        n_tot = tan + no3
        if xalg > 0.0 and par > 0.0 and n_tot > 0.0 and dic > 0.0 and po4 > 0.0 and f_alg_hi > 0.0:
            tau = (p.k_light_bg + p.k_light_tss * tss) * depth
            par_eff = par * (-math.expm1(-tau) / tau) if tau > 1e-6 else par
            mu_alg = (p.mu_max_ALG * f_alg_hi * _monod(n_tot, p.K_N_ALG) * _monod(carb.co2_free_gC_m3, p.K_CO2_ALG)
                      * _monod(par_eff, p.K_I_ALG) * (p.Q_10_ALG ** ((tc - 20.0) / 10.0))
                      * _monod(po4, p.K_PO4_alg) * xalg)
            r_alg_nh4 = mu_alg * (tan / n_tot) if (tan > 0.0 and alk > 0.0) else 0.0
            r_alg_no3 = mu_alg * (no3 / n_tot) if no3 > 0.0 else 0.0
        else:
            r_alg_nh4 = r_alg_no3 = 0.0
        r_alg_dmin = (1.0 - p.f_lysis_XS) * p.b_ALG * xalg * f_ox if xalg > 0.0 else 0.0
        r_alg_dxs = p.f_lysis_XS * p.b_ALG * xalg if xalg > 0.0 else 0.0

        # Aération, dégazage, volatilisation NH3, dosages
        aer_mult = max(0.0, v[S.AER_MULT])
        kla_boost = 1.0 + p.kla_boost_max * max(0.0, 1.0 - o2 / p.DO_cible) if p.DO_cible > 0.0 else 1.0
        alpha_eff = p.alpha_aer * math.exp(-p.alpha_tss_k * tss)
        kla = 24.0 * p.k_La_20 * (p.theta_aer ** (tc - 20.0)) * alpha_eff * kla_boost * aer_mult

        o2_sat = o2_sat_bk(tc, sal_ppt, p.P_atm_kPa)
        r_otr = kla * max(0.0, o2_sat - o2)
        r_o2_deg = kla * max(0.0, o2 - o2_sat) if o2 > 0.0 else 0.0

        co2_sat = co2_sat_weiss(tc, sal_ppt, p.P_atm_kPa, p.co2_ppm)
        kla_co2 = p.f_CO2_O2 * kla
        r_co2_str = kla_co2 * max(0.0, carb.co2_free_gC_m3 - co2_sat) if dic > 0.0 else 0.0
        r_co2_abs = kla_co2 * max(0.0, co2_sat - carb.co2_free_gC_m3)

        n2_sat = n2_sat_he(tc, sal_ppt, p.P_atm_kPa)
        r_n2_deg = p.f_N2_O2 * kla * max(0.0, n2 - n2_sat) if n2 > 0.0 else 0.0
        r_nh3_vol = ((p.k_NH3_20 / depth) * (p.theta_NH3 ** (tc - 20.0)) * fa
                     if (tan > 0.0 and alk > 0.0) else 0.0)

        r_alk_dose = max(0.0, p.pH_cible - ph) * p.gain_alk_ph / p.tau_dose
        f_o2_c = min(1.0, max(0.0, (o2 - p.DO_min_carbone) / p.ramp_o2_carbone)) if p.DO_min_carbone > 0.0 else 1.0
        r_carb_dose = p.carbon_ratio * self._tan_load_macro * f_o2_c
        if p.carbon_source != self._src_key:
            self._src_key = p.carbon_source
            self._route_xs = 1.0 if carbon_source(p.carbon_source).route == "XS" else 0.0
        r_carb_dose_xs = r_carb_dose * self._route_xs
        r_carb_dose *= 1.0 - self._route_xs

        out = np.array([
            r_het_ss, r_het_mel, r_het_dmin, r_het_dxs, r_het_dxi, r_eps_dmin, r_hyd, r_hyd_xf, r_urea, r_denit,
            r_aob, r_nob, r_aob_dmin, r_aob_dxs, r_aob_dxi, r_nob_dmin, r_nob_dxs, r_nob_dxi,
            r_alg_nh4, r_alg_no3, r_alg_dmin, r_alg_dxs,
            r_otr, r_o2_deg, r_co2_str, r_co2_abs, r_n2_deg, r_nh3_vol, r_alk_dose, r_carb_dose,
            r_carb_dose_xs,
        ], dtype=float)
        self._cache = (self._cache + [(key, out)])[-4:]
        return out

    def rhs(self, y: np.ndarray) -> np.ndarray:
        return self.nu_T @ self.rates(y)

    def external_flux(self, rho: np.ndarray) -> np.ndarray:
        return self.nu_ext_T @ rho[self.ext_mask]

