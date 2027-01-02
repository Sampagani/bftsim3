"""Moteur unifié v2 : biologie + environnement + pilote adaptatif + compteurs exacts."""

from __future__ import annotations

import math
import time
import warnings
from dataclasses import dataclass, field, replace
from typing import Mapping, Sequence

import numpy as np

from bftsim3.advisor import AdaptivePilot, CycleDiagnostic, FarmCheckInput, PilotConfig
from bftsim3.biology import BioParams, BioSystem, carbon_source
from bftsim3.chemistry import alk_titree, dic_depuis_alcalinite, speciate_newton
from bftsim3.env import EnvParams, EnvSystem
from bftsim3.fish import CohortsL0, FishParams, nfe_by_difference
from bftsim3.solver import AdaptiveRK2
from bftsim3.states import (
    CLARIFIER_STATES, COMP, ELEMENTS, ENV_STATES, INTENSIVE_STATES,
    PARTICULATE_COD, SEDIMENT_STATES, S, tss_gMS_m3,
)

_EXEMPT_STATES: frozenset[int] = ENV_STATES | SEDIMENT_STATES | CLARIFIER_STATES | INTENSIVE_STATES
_PART_PURGE_STATES: frozenset[int] = {int(st) for st in PARTICULATE_COD if st != S.XALG} | {int(S.XMIN)}
_MOLAR_NA_OVER_CL: float = 22.98977 / 35.453
_CACO3_PAR_EQ: float = 50.04             # mg CaCO3/L par éq/m³ d'alcalinité
_MOLAR_NAHCO3: float = 84.007            # g/mol : 1 éq d'alcalinité et 1 mol de C par mole
# Eau neuve ajoutée au bassin quand rien n'est donné ; le carbone (DIC) suit l'alcalinité.
_EAU_NEUVE: dict[S, float] = {S.ALK: 2.0, S.O2: 7.0, S.NO3: 0.5, S.SO4: 0.0}

# Eau d'appoint de l'évaporation : champ ``env.makeup_<nom>`` -> état.
_EAU_APPOINT: dict[str, S] = {
    "sal": S.SAL, "cl": S.CL, "alk": S.ALK, "no3": S.NO3, "dic": S.DIC, "o2": S.O2,
    "po4": S.PO4, "tan": S.TAN, "no2": S.NO2, "so4": S.SO4}


def eau_ajoutee(makeup: Mapping[S, float] | None) -> dict[S, float]:
    """Composition complète de l'eau neuve : ce qui manque dans ``makeup`` prend la valeur par
    défaut, au lieu de compter pour zéro. Sans carbone donné, il est déduit de l'alcalinité."""
    mk = {**_EAU_NEUVE, **{S(k): float(x) for k, x in (makeup or {}).items()}}
    if S.DIC not in mk:
        mk[S.DIC] = dic_depuis_alcalinite(mk[S.ALK], po4_gP_m3=mk.get(S.PO4, 0.0))
    return mk


@dataclass(frozen=True)
class RunResult:
    t: np.ndarray
    y: np.ndarray
    ph: np.ndarray
    w_mean_ts: np.ndarray | None
    min_y: np.ndarray
    nan_count: int
    drift_max: Mapping[str, float]
    final_residual: Mapping[str, float]
    solver_stats: Mapping[str, int | float]
    fish_stats: Mapping[str, float]
    diagnostic: CycleDiagnostic | None
    n_purges: int
    n_exchanges: int
    n_drains: int
    elapsed_s: float
    inputs_used: Mapping[str, float | str] = field(default_factory=dict)
    closure_residual: Mapping[str, float] = field(default_factory=dict)
    action_log: tuple[dict[str, float | str], ...] = ()
    mass_injected: Mapping[str, float] = field(default_factory=dict)
    n_ts: np.ndarray | None = None       # effectif au pas de sortie
    feed_ts: np.ndarray | None = None    # aliment ingéré cumulé (g) au pas de sortie
    gas_flux: Mapping[str, np.ndarray] | None = None  # O2/DIC : prod, cons, transfert (g/m³/j)
    probiotic_ts: np.ndarray | None = None  # probiotique dans l'eau (UFC/mL) au pas de sortie
    # Consignes du pilote au pas de sortie : feed_frac (ration), do_cible (O2 visé), carbon_scale (0-1)
    pilot_ts: Mapping[str, np.ndarray] | None = None
    clipped_fish_flux: Mapping[str, float] = field(default_factory=dict)  # flux poisson écrêté au plancher
    ration_ts: np.ndarray | None = None  # aliment distribué cumulé (g) au pas de sortie


def _apply_purge(
    y: np.ndarray,
    volume: float,
    tss_cible: float,
    c_conc: float,
    conv_vss: float,
    conv_ms: float,
    xmin_on: bool,
    makeup: Mapping[S, float],
) -> tuple[np.ndarray, np.ndarray | None, float, float]:
    tss = tss_gMS_m3(y, conv_vss, conv_ms, xmin_on)
    if tss <= tss_cible * (1.0 + 1e-12):
        return y, None, 0.0, 0.0
    # Volume purgé : le floc décanté sort concentré ×c_conc, les algues (en suspension) sortent
    # à la concentration du bassin. TSS_après = TSS_c·(1 − f·c) + TSS_alg·(1 − f) = cible.
    y_sans_alg = y.copy()
    y_sans_alg[int(S.XALG)] = 0.0
    tss_alg = max(0.0, tss - tss_gMS_m3(y_sans_alg, conv_vss, conv_ms, xmin_on))
    v_purge = volume * (tss - tss_cible) / (c_conc * (tss - tss_alg) + tss_alg)
    if v_purge <= 0.0:
        return y, None, 0.0, 0.0
    return _purge_volume(y, volume, v_purge, c_conc, conv_vss, conv_ms, xmin_on, makeup)


def _purge_volume(
    y: np.ndarray,
    volume: float,
    v_purge: float,
    c_conc: float,
    conv_vss: float,
    conv_ms: float,
    xmin_on: bool,
    makeup: Mapping[S, float],
) -> tuple[np.ndarray, np.ndarray | None, float, float]:
    """Purge d'un volume donné (m³) : le floc décanté sort concentré ×c_conc."""
    v_purge = min(max(0.0, v_purge), volume)
    if v_purge <= 0.0:
        return y, None, 0.0, 0.0
    tss = tss_gMS_m3(y, conv_vss, conv_ms, xmin_on)
    frac = v_purge / volume
    y2 = y.copy()
    # Les algues restent en suspension : elles quittent avec l'eau (facteur frac), pas
    # concentrées ×c_conc comme le floc décanté. Sinon la purge les lave à ~5× le débit.
    for i in range(S.N_STATES):
        if i in _EXEMPT_STATES:
            continue
        if i in _PART_PURGE_STATES:
            y2[i] = max(0.0, float(y[i]) * (1.0 - min(1.0, frac * c_conc)))
        else:
            y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))
    tss_after = tss_gMS_m3(y2, conv_vss, conv_ms, xmin_on)
    purged_ms_kg = max(0.0, (tss - tss_after) * volume / 1000.0)
    return y2, COMP @ ((y2 - y) * volume), v_purge, purged_ms_kg


def _apply_exchange(
    y: np.ndarray,
    volume: float,
    no3_cible: float,
    makeup: Mapping[S, float],
) -> tuple[np.ndarray, np.ndarray | None, float]:
    no3 = float(y[S.NO3])
    m_no3 = max(0.0, float(makeup.get(S.NO3, 0.0)))
    if no3 <= no3_cible or no3 <= m_no3:
        return y, None, 0.0
    if no3_cible < m_no3:
        raise ValueError(
            f"nitrate visé ({no3_cible:g} mg N/L) inatteignable : l'eau neuve en contient déjà "
            f"{m_no3:g} mg N/L"
        )
    # Dilution vers le makeup : frac = (no3 - cible)/(no3 - makeup) tombe exactement sur la cible.
    frac = (no3 - no3_cible) / (no3 - m_no3)
    return _dilution(y, volume, frac, makeup)


def _dilution(
    y: np.ndarray,
    volume: float,
    frac: float,
    makeup: Mapping[S, float],
) -> tuple[np.ndarray, np.ndarray | None, float]:
    """Renouvellement d'une fraction ``frac`` du volume par l'eau d'appoint."""
    frac = min(1.0, max(0.0, frac))
    if frac <= 0.0:
        return y, None, 0.0
    y2 = y.copy()
    for i in range(S.N_STATES):
        if i in _EXEMPT_STATES:
            continue
        y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))
    return y2, COMP @ ((y2 - y) * volume), frac * volume


def _apply_sludge_drain(
    y: np.ndarray,
    volume: float,
    target_gCOD_m2: float | None,
    target_ms_gMS_m2: float | None,
    sludge_conc_gMS_m3: float,
    conv_org: float,
    conv_vss: float,
    conv_ms: float,
    xmin_on: bool,
    makeup: Mapping[S, float],
) -> tuple[np.ndarray, np.ndarray | None, float, float]:
    depth = max(0.05, float(y[S.DEPTH]))
    xsed = float(y[S.XSED])
    xsed_min = float(y[S.XSED_MIN])

    frac_cod = 0.0
    if target_gCOD_m2 is not None and xsed > 0.0:
        load_cod_m2 = xsed * depth
        if load_cod_m2 > target_gCOD_m2 * (1.0 + 1e-12):
            frac_cod = (load_cod_m2 - target_gCOD_m2) / load_cod_m2

    frac_ms = 0.0
    if target_ms_gMS_m2 is not None:
        load_ms_m2 = (conv_org * xsed + xsed_min) * depth
        if load_ms_m2 > target_ms_gMS_m2 * (1.0 + 1e-12) and load_ms_m2 > 0.0:
            frac_ms = (load_ms_m2 - target_ms_gMS_m2) / load_ms_m2

    # La pompe/vanne aspire un mélange homogène : la fraction max satisfait les deux bornes
    frac_rem = min(1.0, max(frac_cod, frac_ms))
    if frac_rem <= 0.0:
        return y, None, 0.0, 0.0
    return _retirer_sediment(y, volume, frac_rem, None, sludge_conc_gMS_m3, conv_org,
                             conv_vss, conv_ms, xmin_on, makeup)


def _curage_volume(
    y: np.ndarray,
    volume: float,
    v_boue_m3: float,
    sludge_conc_gMS_m3: float,
    conv_org: float,
    conv_vss: float,
    conv_ms: float,
    xmin_on: bool,
    makeup: Mapping[S, float],
) -> tuple[np.ndarray, np.ndarray | None, float, float]:
    """Curage d'un volume de boue donné (m³), à la concentration ``sludge_conc_gMS_m3``."""
    ms_sed_g = (conv_org * float(y[S.XSED]) + float(y[S.XSED_MIN])) * volume
    v = min(max(0.0, v_boue_m3), volume)
    if v <= 0.0 or ms_sed_g <= 0.0 or sludge_conc_gMS_m3 <= 0.0:
        return y, None, 0.0, 0.0
    frac_rem = min(1.0, v * sludge_conc_gMS_m3 / ms_sed_g)
    return _retirer_sediment(y, volume, frac_rem, v, sludge_conc_gMS_m3, conv_org,
                             conv_vss, conv_ms, xmin_on, makeup)


def _retirer_sediment(
    y: np.ndarray,
    volume: float,
    frac_rem: float,
    v_eau: float | None,
    sludge_conc_gMS_m3: float,
    conv_org: float,
    conv_vss: float,
    conv_ms: float,
    xmin_on: bool,
    makeup: Mapping[S, float],
) -> tuple[np.ndarray, np.ndarray | None, float, float]:
    """Retire la fraction ``frac_rem`` du sédiment ; l'eau sortie avec (``v_eau`` m³, ou
    déduite de la concentration de la boue) est remplacée par l'eau d'appoint."""
    xsed = float(y[S.XSED])
    xsed_min = float(y[S.XSED_MIN])
    y2 = y.copy()
    y2[S.XSED] = max(0.0, xsed * (1.0 - frac_rem))
    y2[S.XSED_MIN] = max(0.0, xsed_min * (1.0 - frac_rem))
    cod_rem_g = (xsed - float(y2[S.XSED])) * volume
    min_rem_g = (xsed_min - float(y2[S.XSED_MIN])) * volume
    ms_rem_g = conv_org * cod_rem_g + min_rem_g

    v_drain = 0.0
    if v_eau is not None:
        v_drain = min(volume, v_eau)
    elif sludge_conc_gMS_m3 > 0.0:
        v_drain = min(volume, ms_rem_g / sludge_conc_gMS_m3)
    if v_drain > 0.0:
        frac = v_drain / volume
        for i in range(S.N_STATES):
            if i in _EXEMPT_STATES:
                continue
            y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))

    tss_lost_g = max(
        0.0,
        tss_gMS_m3(y, conv_vss, conv_ms, xmin_on) - tss_gMS_m3(y2, conv_vss, conv_ms, xmin_on),
    ) * volume
    drained_ms_kg = (ms_rem_g + tss_lost_g) / 1000.0
    return y2, COMP @ ((y2 - y) * volume), v_drain, drained_ms_kg



CARBON_MODES = ("continu", "quotidien", "tan")
_HEURE_DEPART = 6.0     # heure du jour à t = 0 : la simulation commence le matin

def run_v2(
    *,
    duration_d: float = 180.0,
    dt_max_min: float = 15.0,
    record_min: float = 60.0,
    volume_m3: float = 100.0,
    depth_m: float = 1.2,
    t_c: float = 28.0,
    t_min_c: float = 23.0,
    t_max_c: float = 32.0,
    temp_amp_c: float = 0.0,         # amplitude diurne (°C) ; 0.0 = T° constante (historique)
    par_max: float = 150.0,
    solar_max: float = 650.0,        # W/m² : ensoleillement maximal (état S.SOLAR)
    sunrise_h: float = 6.0,          # heure civile du lever (S.HOUR reste l'heure civile)
    day_length_h: float = 12.0,
    init: Mapping[S, float] | None = None,
    bio_params: BioParams | None = None,
    env_params: EnvParams | None = None,
    fish_params: FishParams | None = None,
    pilot_cfg: PilotConfig | None = None,
    n_fish: float = 5600.0,            # défaut 5600 -> ~22 kg/m³ à 180 j (403 g avec l'aliment du modèle, survie 96 %)
    w0_g: float = 10.0,                # défaut 10 g ; FCR >= 0.93 pour 10-100 g en 180 j
    purge_tss_cible: float | None = 400.0,
    purge_c_conc: float = 4.5,
    purge_interval_d: float = 1.0,
    exchange_no3_cible: float | None = None,
    exchange_interval_d: float = 7.0,
    sludge_target_gCOD_m2: float | None = None,  # cible organique historique (g COD/m²)
    sludge_target_ms_gMS_m2: float | None = None,  # cible totale organique + minéral (g MS/m²)
    sludge_interval_d: float = 7.0,
    sludge_conc_gMS_m3: float = 20000.0,
    makeup: Mapping[S, float] | None = None,
    outages: tuple[tuple[float, float, float], ...] = (),
    sae_kgO2_kWh: float = 1.60,
    floc_seed_on: bool = True,
    floc_seed_target: float = 500.0,
    floc_seed_threshold: float = 200.0,
    # 1e-4 / 1e-7 : 2,7x plus rapide que l'ancien 1e-5 / 1e-8, écart relatif <= 1,5e-5 sur
    # poids, FCR, survie, O2 min, NO3 et kWh (scénario standard 180 j). Le pas est limité par
    # SMEL (mélasse consommée en ~5 min) : une tolérance plus fine ne fait que multiplier les pas.
    solver_rtol: float = 1.0e-4,
    solver_atol: float = 1.0e-7,
    carbon_interval_d: float = 1.0,
    # Mode d'apport du carbone : « continu » (dosage continu réglé par le pilote, ou en
    # impulsions si carbon_interval_d > 1), « quotidien » (méthode classique d'Avnimelech : un
    # apport par jour à carbon_heure_h, dosé sur le TAN excrété depuis l'apport précédent),
    # « tan » (à la demande : le TAN est contrôlé chaque jour à carbon_heure_h ; s'il dépasse
    # carbon_tan_seuil mg N/L, un apport de carbon_ratio × TAN présent, réduit par le pilote
    # quand les MES montent, comme dans les autres modes).
    carbon_mode: str = "tan",
    carbon_heure_h: float = 13.0,
    carbon_tan_seuil: float = 2.0,
    # Protections fermes réelles (neutres par défaut = rétrocompatibilité exacte)
    salt_no2_cible_ratio: float | None = None,  # ex. 8.0 -> maintient Cl-/NO2- >= 8 via NaCl
    salt_no2_trigger: float = 1.0,              # mg N/L : seuil NO2 déclenchant le salage
    po4_min_cible: float | None = None,         # ex. 0.05 mg P/L : seuil déclenchement apport P
    po4_dose_target: float = 0.30,              # mg P/L : cible de remontée après apport P
    alk_min_cible: float | None = None,         # ex. 100 mg CaCO3/L (titrée) : plancher tenu au NaHCO3
    alk_dose_pas: float = 20.0,                 # mg CaCO3/L au-dessus du plancher après un apport
    farm_checks: FarmCheckInput | None = None,  # observations terrain à auditer dans le diagnostic
    # Rejeu terrain (calage) : une valeur par jour depuis la mise en eau ; NaN = jour non noté.
    ration_imposee_kg_j: Sequence[float] | None = None,  # aliment distribué (kg/j, bassin)
    temp_imposee_c: Sequence[float] | None = None,       # température moyenne du jour (°C)
    # Rejeu des apports et des retraits d'eau notés. Une série donnée remplace l'action
    # automatique correspondante pendant tout le cycle : la quantité du jour j est apportée au
    # début du jour j ; NaN ou 0 = rien ce jour-là.
    carbone_impose_kg_j: Sequence[float] | None = None,      # produit carboné (kg/j)
    bicarbonate_impose_kg_j: Sequence[float] | None = None,  # NaHCO3 (kg/j)
    purge_imposee_m3_j: Sequence[float] | None = None,       # eau purgée avec les boues (m³/j)
    echange_impose_m3_j: Sequence[float] | None = None,      # eau renouvelée (m³/j)
    sel_impose_kg_j: Sequence[float] | None = None,          # NaCl (kg/j)
    phosphore_impose_g_j: Sequence[float] | None = None,     # phosphore (g P/j)
    curage_impose_m3_j: Sequence[float] | None = None,       # boue retirée du fond (m³/j)
    # Poissons morts notés chaque jour : remplacent la mortalité du modèle, répartis sur le jour.
    morts_imposees_j: Sequence[float] | None = None,
) -> RunResult:
    t0_wall = time.perf_counter()
    if duration_d <= 0.0 or dt_max_min <= 0.0 or record_min < dt_max_min or volume_m3 <= 0.0 or depth_m <= 0.0:
        raise ValueError("Paramètres géométriques ou temporels invalides")
    if not (0.0 <= sunrise_h < 24.0) or not (0.0 < day_length_h <= 24.0):
        raise ValueError("sunrise_h doit être dans [0, 24[ et day_length_h dans ]0, 24]")
    if t_min_c >= t_max_c:
        raise ValueError("t_min_c >= t_max_c")
    if not (t_min_c <= t_c <= t_max_c):
        raise ValueError(
            f"t_c={t_c:.1f}°C hors bornes du scénario [{t_min_c}, {t_max_c}] °C"
        )
    if temp_amp_c < 0.0:
        raise ValueError("temp_amp_c doit être >= 0")

    if morts_imposees_j is not None:
        morts = sum(max(0.0, float(m)) for m in morts_imposees_j if math.isfinite(m))
        if n_fish and morts >= n_fish:
            raise ValueError(f"{morts:.0f} poissons morts notés pour {n_fish:.0f} mis en eau : "
                             "vérifiez les morts saisis et le nombre de poissons du bassin")

    dt_split = dt_max_min / 1440.0
    record_d = record_min / 1440.0
    n_records = int(round(duration_d / record_d))
    if abs(n_records * record_d - duration_d) > 1e-9:
        raise ValueError(f"duration_d ({duration_d}) non multiple de record_min ({record_min})")
    n_split_per_rec = max(1, math.ceil(record_d / dt_split - 1e-12))
    dt_macro = record_d / n_split_per_rec

    bp = replace(bio_params) if bio_params is not None else BioParams()
    rejeu_carbone = carbone_impose_kg_j is not None
    if carbon_mode not in CARBON_MODES:
        raise ValueError(f"carbon_mode inconnu : {carbon_mode!r} (attendu : {', '.join(CARBON_MODES)})")
    if not (0.0 <= carbon_heure_h < 24.0) or not (carbon_tan_seuil > 0.0):
        raise ValueError("carbon_heure_h doit être dans [0, 24[ et carbon_tan_seuil > 0")
    continu_carbone = carbon_mode == "continu" and carbon_interval_d <= 1.0
    pas_carbone_d = carbon_interval_d if carbon_mode == "continu" else 1.0
    if bicarbonate_impose_kg_j is not None:
        bp.pH_cible = 0.0                       # dosage automatique de NaHCO3 coupé
        alk_min_cible = None
    if purge_imposee_m3_j is not None:
        purge_tss_cible = None
    if echange_impose_m3_j is not None:
        exchange_no3_cible = None
    if sel_impose_kg_j is not None:
        salt_no2_cible_ratio = None
    if phosphore_impose_g_j is not None:
        po4_min_cible = None
    if curage_impose_m3_j is not None:
        sludge_target_gCOD_m2 = sludge_target_ms_gMS_m2 = None
    if env_params is None:
        ep = EnvParams(
            k_La_20=bp.k_La_20, theta_aer=bp.theta_aer, alpha_aer=bp.alpha_aer,
            alpha_tss_k=bp.alpha_tss_k, conv_COD_VSS=bp.conv_COD_VSS,
            conv_COD_MS=bp.conv_COD_MS, xmin_on=bp.xmin_on,
        )
    else:
        ep = replace(
            env_params,
            k_La_20=bp.k_La_20, theta_aer=bp.theta_aer, alpha_aer=bp.alpha_aer,
            alpha_tss_k=bp.alpha_tss_k, conv_COD_VSS=bp.conv_COD_VSS,
            conv_COD_MS=bp.conv_COD_MS, xmin_on=bp.xmin_on,
        )
    mk = eau_ajoutee(makeup)
    if ep.evap_rate_d > 0.0 and not any(getattr(ep, f"makeup_{nom}") for nom in _EAU_APPOINT):
        # L'eau évaporée est remplacée par la même eau neuve que les purges, sauf eau d'appoint
        # décrite exprès dans ``env``.
        ep = replace(ep, **{f"makeup_{nom}": mk.get(st, 0.0) for nom, st in _EAU_APPOINT.items()})
    fp = replace(fish_params) if fish_params is not None else FishParams()
    if fp.xmin_on != bp.xmin_on:
        raise ValueError(f"xmin_on incohérent entre BioParams ({bp.xmin_on}) et FishParams ({fp.xmin_on})")

    bio = BioSystem(bp)
    env = EnvSystem(ep)
    idx_alk_dose = bio.names.index("alk_dose")
    idx_carb_dose = bio.names.index("carbon_dose")
    idx_carb_dose_xs = bio.names.index("carbon_dose_xs")
    idx_gas = np.array([bio.names.index(n) for n in
                        ("otr", "o2_degas", "co2_strip", "co2_absorb")])
    src = carbon_source(bp.carbon_source)

    fish = CohortsL0(fp, n_fish, w0_g, volume_m3) if n_fish > 0 else None
    # Même défaut que ScenarioConfig (CLI, tableau de bord) : pilote actif.
    pilot = AdaptivePilot(pilot_cfg if pilot_cfg is not None else PilotConfig(), bp)
    pilot.reset()

    y = np.zeros(S.N_STATES, dtype=float)
    defaults = {
        S.TAN: 0.5, S.NO2: 0.1, S.NO3: 5.0, S.O2: 6.0, S.ALK: 4.0, S.DIC: 48.0,
        S.XH: 425.0, S.XS: 110.0, S.XALG: 35.0, S.XAOB: 10.0, S.XNOB: 10.0, S.XEPS: 140.0, S.PO4: 1.0,
        S.SO4: 20.0 * (32.065 / 96.06), S.DFLOC: 200.0, S.DEPTH: depth_m,
        S.HOUR: 6.0, S.TEMP: t_c, S.TAIR: t_c - 2.0, S.WIND: 1.0, S.AER_MULT: 1.0,
    }
    for st, val in defaults.items():
        y[int(st)] = float(val)
    donnes = {S(k): float(x) for k, x in (init or {}).items()}
    for st, val in donnes.items():
        y[int(st)] = val
    if S.ALK in donnes and S.DIC not in donnes:
        # Alcalinité de départ donnée seule : le carbone la suit, sinon le pH de départ est faux.
        y[int(S.DIC)] = dic_depuis_alcalinite(donnes[S.ALK], po4_gP_m3=float(y[int(S.PO4)]))
    seed0_ms_kg = 0.0
    org0_before = 0.0
    if floc_seed_on:
        conv0 = bp.conv_COD_VSS if bp.xmin_on else bp.conv_COD_MS
        org0 = conv0 * sum(max(0.0, float(y[int(s)])) for s in (S.XH, S.XS, S.XALG, S.XEPS))
        if org0 < floc_seed_target:
            y[int(S.XH)] = float(y[int(S.XH)]) + (floc_seed_target - org0) / max(1e-9, conv0)
            seed0_ms_kg = (floc_seed_target - org0) * volume_m3 / 1000.0
            org0_before = org0

    def _du_jour(serie: Sequence[float] | None, t_days: float) -> float | None:
        if serie is None:
            return None
        j = int(math.floor(t_days + 1e-9))
        if j >= len(serie):
            return None
        v = float(serie[j])
        return v if math.isfinite(v) else None

    def _with_env(vec: np.ndarray, t_days: float) -> np.ndarray:
        out = vec.copy()
        t_jour = _du_jour(temp_imposee_c, t_days)
        tc_base = t_c if t_jour is None else min(t_max_c, max(t_min_c, t_jour))
        hr = (_HEURE_DEPART + t_days * 24.0) % 24.0
        phase = (hr - sunrise_h) % 24.0
        out[S.DEPTH] = depth_m
        out[S.HOUR] = hr
        if temp_amp_c > 0.0:
            tc_now = tc_base - 0.5 * temp_amp_c * math.cos(2.0 * math.pi * phase / 24.0)
            out[S.TEMP] = min(t_max_c, max(t_min_c, tc_now))
            out[S.TAIR] = out[S.TEMP] - 2.0 + 3.0 * math.sin(2.0 * math.pi * max(0.0, phase) / 24.0)
        else:
            out[S.TEMP] = tc_base
        if 0.0 < phase < day_length_h:
            s_wave = math.sin(math.pi * phase / day_length_h)
            out[S.PAR] = par_max * s_wave
            out[S.SOLAR] = solar_max * s_wave
        else:
            out[S.PAR] = 0.0
            out[S.SOLAR] = 0.0
        mult = 1.0
        for s_d, e_d, m in outages:
            if s_d <= t_days < e_d:
                mult = min(mult, m)
        out[S.AER_MULT] = mult
        return out

    y = _with_env(y, 0.0)
    y0 = y.copy()
    inv0 = COMP @ (y0 * volume_m3)

    if purge_tss_cible is not None and purge_c_conc > 0.0:
        tss0 = tss_gMS_m3(y0, bp.conv_COD_VSS, bp.conv_COD_MS, bp.xmin_on)
        frac = max(0.0, 1.0 - purge_tss_cible / max(1e-9, tss0)) / purge_c_conc
        if frac >= 1.0:
            warnings.warn(
                f"purge_c_conc={purge_c_conc} : purge non conservatrice à TSS={tss0:.0f} "
                f"(cible={purge_tss_cible}, fraction={frac:.2f}). Augmenter purge_c_conc ou la cible.",
                RuntimeWarning, stacklevel=2,
            )

    ext_acc = np.zeros(len(ELEMENTS), dtype=float)
    pools_acc = np.zeros(len(ELEMENTS), dtype=float)
    closure_acc = np.zeros(len(ELEMENTS), dtype=float)
    aer_acc = np.zeros(len(ELEMENTS), dtype=float)
    clip_acc = np.zeros(len(ELEMENTS), dtype=float)
    ex_vec = np.zeros(S.N_STATES, dtype=float)

    alk_dose_eq = 0.0
    carb_dose_g = 0.0
    carb_pulse_g = 0.0
    kwh_aer = 0.0
    water_used_m3 = 0.0
    purged_water_m3 = 0.0
    exchanged_water_m3 = 0.0
    purged_ms_kg = 0.0
    drained_ms_kg = 0.0
    salt_added_kg = 0.0
    po4_added_gP = 0.0
    floc_added_ms_kg = seed0_ms_kg
    n_floc_added = int(seed0_ms_kg > 0.0)
    action_log: list[dict[str, float | str]] = []
    for s_d, e_d, m in outages:
        if s_d < duration_d:                    # une panne après la récolte n'a pas lieu
            action_log.append({"t_d": float(s_d), "kind": "outage",
                               "end_d": float(min(e_d, duration_d)), "aer_mult": float(m)})
    if seed0_ms_kg > 0.0:
        action_log.append({
            "t_d": 0.0, "kind": "floc_seed",
            "amount_ms": seed0_ms_kg,
            "floc_ms_before": org0_before,
        })
    carb_rec0 = 0.0
    tan_load_acc = 0.0
    if carbon_mode == "continu":
        next_carbon = carbon_interval_d if carbon_interval_d > 1.0 else 0.0
    else:
        next_carbon = ((carbon_heure_h - _HEURE_DEPART) % 24.0) / 24.0   # premier passage à cette heure
    next_probiotic = 0.0
    # Sans programme de doses, le niveau reste constant : « probiotique entretenu » si
    # probiotic_cfu_ml est au-dessus du fond (l'éleveur maintient l'effet tout le cycle).
    if bp.probiotic_interval_d > 0.0:
        bp.probiotic_cfu_ml = bp.probiotic_ref_cfu

    def _kla_eff_d(vec: np.ndarray) -> float:
        o2 = max(0.0, float(vec[S.O2]))
        tc_now = float(vec[S.TEMP])
        tss = tss_gMS_m3(vec, bp.conv_COD_VSS, bp.conv_COD_MS, bp.xmin_on)
        kla_boost = 1.0 + bp.kla_boost_max * max(0.0, 1.0 - o2 / bp.DO_cible) if bp.DO_cible > 0.0 else 1.0
        return (24.0 * bp.k_La_20 * (bp.theta_aer ** (tc_now - 20.0))
                * bp.alpha_aer * math.exp(-bp.alpha_tss_k * tss)
                * kla_boost * max(0.0, float(vec[S.AER_MULT])))

    def _aeration_kw(vec: np.ndarray) -> float:
        """Puissance soufflante en conditions standard (SOTR, 20 °C, eau claire, 9,09 mg/L).

        Majorant volontaire : ignore la température, alpha et l'effet des TSS.
        """
        mult = max(0.0, float(vec[S.AER_MULT]))
        if mult <= 0.0:
            return 0.0
        o2 = max(0.0, float(vec[S.O2]))
        kla_boost = 1.0 + bp.kla_boost_max * max(0.0, 1.0 - o2 / bp.DO_cible) if bp.DO_cible > 0.0 else 1.0
        sotr_kg_h = bp.k_La_20 * kla_boost * mult * 9.09 * volume_m3 * 1e-3
        return sotr_kg_h / max(1e-6, sae_kgO2_kWh)

    def _gas_flux(vec: np.ndarray, ex: np.ndarray) -> dict[str, float]:
        rb = bio.rates(vec)
        re = env.rates(vec, _kla_eff_d(vec))
        i_o2, i_dic = int(S.O2), int(S.DIC)
        c_o2 = bio.nu_T[i_o2] * rb
        c_dic = bio.nu_T[i_dic] * rb
        o2_aer = float(c_o2[idx_gas[:2]].sum())
        dic_gas = float(c_dic[idx_gas[2:]].sum())
        c_o2[idx_gas] = 0.0
        c_dic[idx_gas] = 0.0
        c_o2 = np.concatenate((c_o2, env.nu_T[i_o2] * re, [ex[i_o2]]))
        c_dic = np.concatenate((c_dic, env.nu_T[i_dic] * re, [ex[i_dic]]))
        return {
            "o2_prod": float(c_o2[c_o2 > 0.0].sum()),
            "o2_cons": float(-c_o2[c_o2 < 0.0].sum()),
            "o2_aer": o2_aer,
            "dic_prod": float(c_dic[c_dic > 0.0].sum()),
            "dic_cons": float(-c_dic[c_dic < 0.0].sum()),
            "dic_gas": dic_gas,
        }

    def _clip(yy: np.ndarray) -> np.ndarray:
        return np.where((ex_vec < 0.0) & (yy <= 1e-12), 0.0, ex_vec)

    def observe(yb: np.ndarray, yp: np.ndarray, dt: float) -> None:
        nonlocal aer_acc, alk_dose_eq, carb_dose_g, kwh_aer, clip_acc
        rb_b, rb_p = bio.rates(yb), bio.rates(yp)
        re_b, re_p = env.rates(yb, _kla_eff_d(yb)), env.rates(yp, _kla_eff_d(yp))
        eb = bio.external_flux(rb_b) + env.external_flux(re_b)
        ep_ = bio.external_flux(rb_p) + env.external_flux(re_p)
        aer_acc += COMP @ (0.5 * dt * (eb + ep_) * volume_m3)
        alk_dose_eq += 0.5 * dt * (float(rb_b[idx_alk_dose]) + float(rb_p[idx_alk_dose])) * volume_m3
        carb_dose_g += 0.5 * dt * (float(rb_b[idx_carb_dose]) + float(rb_p[idx_carb_dose])
                                   + float(rb_b[idx_carb_dose_xs]) + float(rb_p[idx_carb_dose_xs])) * volume_m3
        kwh_aer += 0.5 * (_aeration_kw(yb) + _aeration_kw(yp)) * dt * 24.0
        lost = 0.5 * ((ex_vec - _clip(yb)) + (ex_vec - _clip(yp)))
        clip_acc += COMP @ (lost * dt * volume_m3)

    def _rhs(yy: np.ndarray) -> np.ndarray:
        return bio.rhs(yy) + env.rhs(yy, _kla_eff_d(yy)) + _clip(yy)

    solver = AdaptiveRK2(
        _rhs,
        fallback=lambda yy, dt: (yy, 1.0),
        dt_max_d=dt_macro,
        rtol=solver_rtol,
        atol=solver_atol,
        observer=observe,
    )

    ts = [0.0]
    ys = [y.copy()]
    ex0 = fish.exchange(y, dt_macro).rates if fish is not None else np.zeros(S.N_STATES)
    gas_ts = {k: [v] for k, v in _gas_flux(y, ex0).items()}
    w_ts = [fish.W] if fish is not None else None
    n_ts = [fish.N] if fish is not None else None
    feed_ts = [fish.feed_eaten_g] if fish is not None else None
    ration_ts = [fish.feed_ration_g] if fish is not None else None
    prob_ts = [bp.probiotic_cfu_ml]
    # Décisions du pilote au pas de sortie (dernière consigne appliquée)
    last_advice = {"feed_frac": fp.feed_frac, "do_cible": bp.DO_cible, "carbon_scale": 1.0}
    pilot_ts: dict[str, list[float]] = {k: [float(v)] for k, v in last_advice.items()}
    min_y = y.copy()
    nan_count = 0
    drift_max = np.zeros(len(ELEMENTS), dtype=float)
    n_purges = n_exch = n_drains = 0
    # Produit dosé par éq : NaHCO3, ou Ca(OH)2 si le tampon n'apporte pas de carbone (economics).
    kg_tampon_par_eq = (_MOLAR_NAHCO3 if bp.C_per_eq > 0.0 else 37.046) / 1000.0
    alk_note_eq = 0.0                  # part de alk_dose_eq déjà écrite dans le journal
    prochain_jour_alk = 1.0
    next_purge = (purge_interval_d if purge_tss_cible is not None and purge_c_conc > 0.0
                  else float("inf"))
    next_exch = exchange_interval_d if exchange_no3_cible is not None else float("inf")
    drain_enabled = (sludge_target_gCOD_m2 is not None) or (sludge_target_ms_gMS_m2 is not None)
    next_drain = sludge_interval_d if drain_enabled else float("inf")
    conv_org = bp.conv_COD_VSS if bp.xmin_on else bp.conv_COD_MS

    def _quantite(serie: Sequence[float] | None, j: int) -> float:
        if serie is None or j >= len(serie):
            return 0.0
        v = float(serie[j])
        return max(0.0, v) if math.isfinite(v) else 0.0

    def _rejouer_jour(yy: np.ndarray, j: int, t_d: float) -> np.ndarray:
        """Apports et retraits notés du jour j, au début du jour."""
        nonlocal carb_pulse_g, alk_dose_eq, water_used_m3, purged_water_m3, purged_ms_kg
        nonlocal exchanged_water_m3, salt_added_kg, po4_added_gP, ext_acc, n_purges, n_exch
        nonlocal drained_ms_kg, n_drains
        kg = _quantite(carbone_impose_kg_j, j)
        if kg > 0.0:
            src_j = carbon_source(bp.carbon_source)
            cod = kg * 1000.0 * src_j.g_cod_per_g          # g DCO dans le bassin
            dvec = np.zeros(S.N_STATES, dtype=float)
            dvec[int(S.XS if src_j.route == "XS" else S.SMEL)] = cod / volume_m3
            yy = yy + dvec
            ext_acc += COMP @ (dvec * volume_m3)
            carb_pulse_g += cod
            action_log.append({"t_d": t_d, "kind": "carbon", "amount_gCOD": cod,
                               "source": src_j.key, "amount_product_g": kg * 1000.0,
                               "rejeu": 1.0})
        kg = _quantite(bicarbonate_impose_kg_j, j)
        if kg > 0.0:
            eq = kg * 1000.0 / _MOLAR_NAHCO3
            dvec = np.zeros(S.N_STATES, dtype=float)
            dvec[int(S.ALK)] = eq / volume_m3
            dvec[int(S.DIC)] = eq * bp.C_per_eq / volume_m3
            yy = yy + dvec
            ext_acc += COMP @ (dvec * volume_m3)
            alk_dose_eq += eq
            action_log.append({"t_d": t_d, "kind": "bicarbonate", "amount_kg": kg, "rejeu": 1.0})
        m3 = _quantite(purge_imposee_m3_j, j)
        if m3 > 0.0:
            yy, d_el, v_w, p_ms = _purge_volume(yy, volume_m3, m3, purge_c_conc, bp.conv_COD_VSS,
                                                bp.conv_COD_MS, bp.xmin_on, mk)
            if d_el is not None:
                ext_acc += d_el
                water_used_m3 += v_w
                purged_water_m3 += v_w
                purged_ms_kg += p_ms
                n_purges += 1
                action_log.append({"t_d": t_d, "kind": "purge", "amount_m3": v_w,
                                   "amount_kg_ms": p_ms, "rejeu": 1.0})
        m3 = _quantite(echange_impose_m3_j, j)
        if m3 > 0.0:
            yy, d_el, v_w = _dilution(yy, volume_m3, m3 / volume_m3, mk)
            if d_el is not None:
                ext_acc += d_el
                water_used_m3 += v_w
                exchanged_water_m3 += v_w
                n_exch += 1
                action_log.append({"t_d": t_d, "kind": "exchange", "amount_m3": v_w,
                                   "rejeu": 1.0})
        kg = _quantite(sel_impose_kg_j, j)
        if kg > 0.0:
            d_nacl_g_m3 = kg * 1000.0 / volume_m3
            cl_now = float(yy[S.CL]) if float(yy[S.CL]) > 0.0 else 0.55 * max(0.0, float(yy[S.SAL]))
            yy = yy.copy()
            yy[S.CL] = cl_now + d_nacl_g_m3 / (1.0 + _MOLAR_NA_OVER_CL)
            yy[S.SAL] = float(yy[S.SAL]) + d_nacl_g_m3
            salt_added_kg += kg
            action_log.append({"t_d": t_d, "kind": "salt", "amount_kg": kg, "rejeu": 1.0})
        g_p = _quantite(phosphore_impose_g_j, j)
        if g_p > 0.0:
            dvec = np.zeros(S.N_STATES, dtype=float)
            dvec[int(S.PO4)] = g_p / volume_m3
            yy = yy + dvec
            ext_acc += COMP @ (dvec * volume_m3)
            po4_added_gP += g_p
            action_log.append({"t_d": t_d, "kind": "po4_dose", "amount_gP": g_p, "rejeu": 1.0})
        m3 = _quantite(curage_impose_m3_j, j)
        if m3 > 0.0:
            yy, d_el, v_w, d_ms = _curage_volume(yy, volume_m3, m3, sludge_conc_gMS_m3, conv_org,
                                                 bp.conv_COD_VSS, bp.conv_COD_MS, bp.xmin_on, mk)
            if d_el is not None:
                ext_acc += d_el
                water_used_m3 += v_w
                drained_ms_kg += d_ms
                n_drains += 1
                action_log.append({"t_d": t_d, "kind": "sludge_drain", "amount_m3": v_w,
                                   "amount_kg_ms": d_ms, "rejeu": 1.0})
        return yy

    rejeu_apports = any(x is not None for x in (
        carbone_impose_kg_j, bicarbonate_impose_kg_j, purge_imposee_m3_j, echange_impose_m3_j,
        sel_impose_kg_j, phosphore_impose_g_j, curage_impose_m3_j))
    dernier_jour_rejoue = -1

    step_idx = 0
    for rec in range(1, n_records + 1):
        for _ in range(n_split_per_rec):
            t_sub = step_idx * dt_macro
            step_idx += 1
            y = _with_env(y, t_sub)
            if rejeu_apports:
                j_now = int(math.floor(t_sub + 1e-9))
                if j_now > dernier_jour_rejoue:
                    dernier_jour_rejoue = j_now
                    y = _rejouer_jour(y, j_now, t_sub)
            bio.clear_cache()
            env.clear_cache()

            advice = pilot.step_advice(y, fish, volume_m3)
            last_advice = advice if pilot.cfg.enabled else {
                "feed_frac": fp.feed_frac, "do_cible": bp.DO_cible, "carbon_scale": 1.0}
            if pilot.cfg.enabled:
                fp.feed_frac = advice["feed_frac"]
                bp.DO_cible = advice["do_cible"]

            if bp.probiotic_interval_d > 0.0 and t_sub + 1e-12 >= next_probiotic:
                bp.probiotic_cfu_ml = bp.probiotic_dose_cfu_ml
                action_log.append({
                    "t_d": t_sub, "kind": "probiotic",
                    "amount_cfu_ml": bp.probiotic_dose_cfu_ml,
                })
                next_probiotic += bp.probiotic_interval_d
            if bp.probiotic_interval_d > 0.0:
                # Seul l'apport au-dessus du fond décroît : appliquée au total, la demi-vie
                # effaçait en quelques heures une dose faible devant le fond.
                exces = max(0.0, bp.probiotic_cfu_ml - bp.probiotic_ref_cfu)
                bp.probiotic_cfu_ml = bp.probiotic_ref_cfu + exces * 0.5 ** (
                    dt_macro / max(1e-9, bp.probiotic_half_life_d))
            if fish is not None:
                # Efficacité 0..1 : log10 du niveau au-dessus du fond, rapporté à la dose pleine.
                span = math.log10(max(bp.probiotic_full_cfu_ml, 10.0 * bp.probiotic_ref_cfu)
                                  / max(1.0, bp.probiotic_ref_cfu))
                fish.probiotic_eff = min(1.0, max(0.0, math.log10(
                    max(bp.probiotic_cfu_ml, 1.0) / max(1.0, bp.probiotic_ref_cfu)) / span))

            if fish is not None:
                r_jour = _du_jour(ration_imposee_kg_j, t_sub)
                fish.ration_imposee_g_d = None if r_jour is None else 1000.0 * max(0.0, r_jour)
                fish.morts_imposees_d = None if morts_imposees_j is None else (
                    max(0.0, _du_jour(morts_imposees_j, t_sub) or 0.0))
                fex = fish.exchange(y, dt_macro)
                ex_vec = fex.rates
                load = fex.tan_load_gN_m3_d * advice["carbon_scale"]
                bio.set_fish_tan_load(load if continu_carbone and not rejeu_carbone else 0.0)
            else:
                fex = None
                ex_vec = np.zeros(S.N_STATES, dtype=float)
                bio.set_fish_tan_load(0.0)

            n_sub = 1
            if fish is not None:
                o2_now = float(y[S.O2])
                if o2_now > 0.0:
                    net_o2 = float(bio.rhs(y)[S.O2] + env.rhs(y, _kla_eff_d(y))[S.O2]
                                   + ex_vec[S.O2])
                    if net_o2 < -1e-12:
                        dt_safe = 0.5 * o2_now / (-net_o2)
                        n_sub = int(min(96, max(1, math.ceil(dt_macro / max(dt_safe, 1e-9)))))
            dt_sub = dt_macro / n_sub

            def fallback(yy: np.ndarray, dtt: float) -> tuple[np.ndarray, float]:
                nonlocal aer_acc, alk_dose_eq, carb_dose_g, kwh_aer, clip_acc
                rb = bio.rates(yy)
                re = env.rates(yy, _kla_eff_d(yy))
                eff_ex = _clip(yy)
                dydt = (bio.nu_T @ rb) + (env.nu_T @ re) + eff_ex
                cons = np.maximum(0.0, -dydt)
                alpha = 1.0
                for i, u in enumerate(cons):
                    if u > 0.0 and u * dtt > yy[i]:
                        alpha = min(alpha, yy[i] / (u * dtt))
                alpha = max(0.0, min(1.0, alpha))
                eflux = bio.external_flux(rb) + env.external_flux(re)
                aer_acc += COMP @ (alpha * dtt * eflux * volume_m3)
                clip_acc += COMP @ (alpha * dtt * (ex_vec - eff_ex) * volume_m3)
                alk_dose_eq += alpha * dtt * float(rb[idx_alk_dose]) * volume_m3
                carb_dose_g += alpha * dtt * (float(rb[idx_carb_dose])
                                              + float(rb[idx_carb_dose_xs])) * volume_m3
                kwh_aer += _aeration_kw(yy) * alpha * dtt * 24.0
                return np.maximum(yy + alpha * dtt * dydt, 0.0), alpha

            for _sub in range(n_sub):
                if _sub > 0:
                    y = _with_env(y, t_sub + _sub * dt_sub)
                bio.clear_cache()
                env.clear_cache()
                if fish is not None:
                    fex = fish.exchange(y, dt_sub)
                    ex_vec = fex.rates
                    if continu_carbone and not rejeu_carbone:
                        bio.set_fish_tan_load(fex.tan_load_gN_m3_d * advice["carbon_scale"])
                solver.fallback = fallback
                y = solver.advance(y, dt_sub)
                if not np.all(np.isfinite(y)):
                    nan_count += 1
                    break

                dt_eff = dt_sub * solver.last_frac
                if ep.evap_rate_d > 0.0:
                    water_used_m3 += ep.evap_rate_d * volume_m3 * dt_eff

                if fex is not None:
                    if not continu_carbone:
                        tan_load_acc += fex.tan_load_gN_m3_d * advice["carbon_scale"] * dt_eff
                    pools_acc += (fex.fish_body + fex.solids) * dt_eff
                    ext_acc += fex.feed_ext * dt_eff
                    closure_acc += fex.closure * dt_eff
                    fish.advance(dt_eff)

            if nan_count > 0:
                break

            t_next = step_idx * dt_macro
            if not continu_carbone and not rejeu_carbone and t_next + 1e-12 >= next_carbon:
                tan_mesure = float(y[S.TAN])
                if carbon_mode == "tan":
                    if tan_mesure > carbon_tan_seuil:
                        dvec, cod = bio.carbon_pulse(
                            y, tan_mesure * advice["carbon_scale"], 1.0)
                    else:
                        dvec, cod = np.zeros(S.N_STATES, dtype=float), 0.0
                else:
                    dvec, cod = bio.carbon_pulse(y, tan_load_acc, 1.0)
                y = y + dvec
                ext_acc += COMP @ (dvec * volume_m3)
                carb_pulse_g += cod * volume_m3
                if cod > 0.0:
                    action_log.append({
                        "t_d": t_next, "kind": "carbon", "amount_gCOD": cod * volume_m3,
                        "source": src.key, "amount_product_g": cod * volume_m3 / src.g_cod_per_g,
                        "mode": carbon_mode, "tan_mg_l": tan_mesure,
                    })
                tan_load_acc = 0.0
                next_carbon += pas_carbone_d

            if purge_tss_cible is not None and t_next + 1e-12 >= next_purge:
                y, d_el, v_w, p_ms = _apply_purge(
                    y, volume_m3, purge_tss_cible, purge_c_conc,
                    bp.conv_COD_VSS, bp.conv_COD_MS, bp.xmin_on, mk,
                )
                if d_el is not None:
                    ext_acc += d_el
                    water_used_m3 += v_w
                    purged_water_m3 += v_w
                    purged_ms_kg += p_ms
                    n_purges += 1
                    action_log.append({"t_d": t_next, "kind": "purge", "amount_m3": v_w, "amount_kg_ms": p_ms})
                next_purge += purge_interval_d

            if exchange_no3_cible is not None and t_next + 1e-12 >= next_exch:
                y, d_el, v_w = _apply_exchange(y, volume_m3, exchange_no3_cible, mk)
                if d_el is not None:
                    ext_acc += d_el
                    water_used_m3 += v_w
                    exchanged_water_m3 += v_w
                    n_exch += 1
                    action_log.append({"t_d": t_next, "kind": "exchange", "amount_m3": v_w})
                next_exch += exchange_interval_d

            if drain_enabled and t_next + 1e-12 >= next_drain:
                y, d_el, v_w, d_ms = _apply_sludge_drain(
                    y, volume_m3, sludge_target_gCOD_m2, sludge_target_ms_gMS_m2,
                    sludge_conc_gMS_m3, conv_org, bp.conv_COD_VSS, bp.conv_COD_MS,
                    bp.xmin_on, mk,
                )
                if d_el is not None:
                    ext_acc += d_el
                    water_used_m3 += v_w
                    drained_ms_kg += d_ms
                    n_drains += 1
                    action_log.append({"t_d": t_next, "kind": "sludge_drain", "amount_m3": v_w, "amount_kg_ms": d_ms})
                next_drain += sludge_interval_d

            if salt_no2_cible_ratio is not None and float(y[S.NO2]) > salt_no2_trigger:
                cl_target = salt_no2_cible_ratio * float(y[S.NO2])
                cl_now = float(y[S.CL]) if float(y[S.CL]) > 0.0 else 0.55 * max(0.0, float(y[S.SAL]))
                if cl_target > cl_now:
                    d_cl = cl_target - cl_now
                    d_nacl_g_m3 = d_cl * (1.0 + _MOLAR_NA_OVER_CL)
                    # Repart du chlorure effectif (CL, ou 0,55 x SAL si CL n'est pas suivi) :
                    # sinon la part issue de la salinité était perdue au premier salage.
                    y[S.CL] = cl_now + d_cl
                    y[S.SAL] = float(y[S.SAL]) + d_nacl_g_m3
                    nacl_kg = d_nacl_g_m3 * volume_m3 / 1000.0
                    salt_added_kg += nacl_kg
                    action_log.append({"t_d": t_next, "kind": "salt", "amount_kg": nacl_kg})

            if po4_min_cible is not None and float(y[S.PO4]) < po4_min_cible:
                d_po4 = max(0.0, po4_dose_target - float(y[S.PO4]))
                if d_po4 > 0.0:
                    dvec_p = np.zeros(S.N_STATES, dtype=float)
                    dvec_p[S.PO4] = d_po4
                    y = y + dvec_p
                    ext_acc += COMP @ (dvec_p * volume_m3)
                    dp_g = d_po4 * volume_m3
                    po4_added_gP += dp_g
                    action_log.append({"t_d": t_next, "kind": "po4_dose", "amount_gP": dp_g})

            if alk_min_cible is not None:
                alk_now = _CACO3_PAR_EQ * alk_titree(float(y[S.ALK]), float(y[S.PO4]))
                if alk_now < alk_min_cible:
                    eq_m3 = (alk_min_cible + alk_dose_pas - alk_now) / _CACO3_PAR_EQ
                    dvec_a = np.zeros(S.N_STATES, dtype=float)
                    dvec_a[S.ALK] = eq_m3
                    dvec_a[S.DIC] = eq_m3 * bp.C_per_eq
                    y = y + dvec_a
                    ext_acc += COMP @ (dvec_a * volume_m3)
                    alk_dose_eq += eq_m3 * volume_m3
                    alk_note_eq += eq_m3 * volume_m3
                    action_log.append({"t_d": t_next, "kind": "bicarbonate", "mode": "alk_min",
                                       "amount_kg": eq_m3 * volume_m3 * kg_tampon_par_eq})

            # Dosage continu pour le pH : une ligne par jour (total du jour) dans le journal.
            if t_next >= prochain_jour_alk - 1e-9:
                prochain_jour_alk += 1.0
                kg_ph = (alk_dose_eq - alk_note_eq) * kg_tampon_par_eq
                if kg_ph > 1e-3 and bicarbonate_impose_kg_j is None:
                    action_log.append({"t_d": t_sub, "kind": "bicarbonate", "mode": "ph",
                                       "amount_kg": kg_ph})
                    alk_note_eq = alk_dose_eq

            if floc_seed_on and t_next <= bp.floc_seed_startup_d:
                org_ms = conv_org * sum(
                    max(0.0, float(y[int(s)])) for s in (S.XH, S.XS, S.XALG, S.XEPS)
                )
                if org_ms < floc_seed_threshold:
                    d_cod = (floc_seed_target - org_ms) / max(1e-9, conv_org)
                    dvec = np.zeros(S.N_STATES, dtype=float)
                    dvec[S.XH] = d_cod
                    y = y + dvec
                    ext_acc += COMP @ (dvec * volume_m3)
                    floc_added_ms_kg += (floc_seed_target - org_ms) * volume_m3 / 1000.0
                    n_floc_added += 1
                    action_log.append({
                        "t_d": t_next, "kind": "floc_seed",
                        "amount_ms": (floc_seed_target - org_ms) * volume_m3 / 1000.0,
                        "floc_ms_before": org_ms,
                    })

            y = _with_env(y, t_next)
            min_y = np.minimum(min_y, y)
            water_change = COMP @ ((y - y0) * volume_m3)
            res_vec = water_change + pools_acc + closure_acc - aer_acc - ext_acc + clip_acc
            floor = np.maximum(np.maximum(np.abs(inv0), np.abs(aer_acc) + np.abs(ext_acc)), 1.0)
            drift_max = np.maximum(drift_max, np.abs(res_vec) / floor)

        if nan_count > 0:
            break
        if continu_carbone:
            carb_rec = carb_dose_g - carb_rec0
            if carb_rec > 1e-9:
                action_log.append({
                    "t_d": rec * record_d, "kind": "carbon", "amount_gCOD": carb_rec,
                    "source": src.key, "amount_product_g": carb_rec / src.g_cod_per_g,
                })
            carb_rec0 = carb_dose_g
        ts.append(rec * record_d)
        ys.append(y.copy())
        prob_ts.append(bp.probiotic_cfu_ml)
        for k in pilot_ts:
            pilot_ts[k].append(float(last_advice[k]))
        for k, v in _gas_flux(y, ex_vec).items():
            gas_ts[k].append(v)
        if w_ts is not None and fish is not None:
            w_ts.append(fish.W)
            n_ts.append(fish.N)
            feed_ts.append(fish.feed_eaten_g)
            ration_ts.append(fish.feed_ration_g)

    y_arr = np.asarray(ys, dtype=float)
    ph_arr = np.array([
        speciate_newton(yk[S.ALK], yk[S.DIC], yk[S.TEMP],
                        sal_ppt=yk[S.SAL] * 1e-3, po4_gP_m3=yk[S.PO4], borate=True).ph
        for yk in y_arr
    ])
    water_change = COMP @ ((y - y0) * volume_m3)
    final_res = water_change + pools_acc + closure_acc - aer_acc - ext_acc + clip_acc

    fish_stats: dict[str, float] = {}
    if fish is not None:
        bio_kg = fish.N * fish.W / 1000.0
        gain_kg = (fish.N * fish.W - fish.N0 * fish.W0) / 1000.0
        dead_kg = fish.dead_g / 1000.0
        bio_gain_kg = gain_kg + dead_kg
        feed_kg = fish.feed_eaten_g / 1000.0
        ration_kg = fish.feed_ration_g / 1000.0
        fp = fish.p
        feed_last = fish.feed_last
        if feed_last is not None:
            ge_kj = feed_last.ge_kj_g()
            de_calc_kj = feed_last.de_calc_kj_g()
            ne_kj = feed_last.ne_kj_g(fp)
            de_stored = feed_last.DE
        else:
            fat_p, carb_p = fp.fat_pellet, fp.carb_pellet
            cp_p = fish.cp_last
            if carb_p < 0.0:
                carb_p = nfe_by_difference(cp_p, fat_p, fp.f_ash_feed,
                                           fp.fiber_pellet, fp.moisture_pellet)
            ge_kj = 23.6 * cp_p + 39.5 * fat_p + 17.2 * carb_p
            de_calc_kj = (23.6 * fp.ADC_P_pellet * cp_p
                          + 39.5 * fp.ADC_Fat_pellet * fat_p
                          + 17.2 * fp.ADC_Carb_pellet * carb_p)
            starch_p = fp.starch_frac_nfe * carb_p
            ne_kj = (fp.ne_cp * fp.ADC_P_pellet * cp_p
                     + fp.ne_fat * fp.ADC_Fat_pellet * fat_p
                     + fp.ne_starch * fp.ADC_Starch * starch_p
                     + fp.ne_nsp * fp.ADC_NSP * (carb_p - starch_p))
            de_stored = fp.DE_pellet_sp
        de_eff = de_calc_kj if fp.ne_on else de_stored
        adc_p_eff = feed_last.ADC_P if feed_last is not None else fp.ADC_P_pellet
        dp_de = 1000.0 * fish.cp_last * adc_p_eff / max(1e-9, de_eff)
        ed_inc_fin = fp.ed_inc_const if fp.ed_inc_const > 0.0 else fp.a_ED + 2.0 * fp.b_ED * fish.W
        ed_gain_kj = 23.6 * fp.PD_fish + 39.5 * fp.PL_fish
        fish_stats = {
            "n_fish": fish.N,
            "w_mean_g": fish.W,
            "biomass_kg": bio_kg,
            "survival_pct": 100.0 * fish.N / fish.N0,
            "feed_kg": feed_kg,
            "feed_nominal_kg": ration_kg,
            "grazed_ms_kg": fish.grazed_ms_g / 1000.0,
            "de_pellet_mj": fish.de_pellet_kj / 1000.0,
            "de_floc_mj": fish.de_floc_kj / 1000.0,
            "dead_kg": dead_kg,
            "fcr_bio": feed_kg / bio_gain_kg if bio_gain_kg > 1e-9 else float("nan"),
            "fcr_eaten": feed_kg / gain_kg if gain_kg > 1e-9 else float("nan"),
            "fcr_nominal": ration_kg / gain_kg if gain_kg > 1e-9 else float("nan"),
            "cp_feed_pct": 100.0 * fish.cp_last,
            "cp_feed_mean_pct": 100.0 * fish.cp_feed_mean,
            "cp_plateau_pct": 100.0 * fish.cp_plateau_mean,
            "plateau_gap_pct": 100.0 * (fish.cp_plateau_mean - fish.cp_feed_mean),
            "de_mj_kg": de_eff,
            "dp_de_g_mj": dp_de,
            "ed_inc_kj_g": ed_inc_fin,
            "n_excr_mg_kg08_d": (1000.0 * fish.n_excr_g / max(1e-9, fish._w08_days)
                                 * 1000.0 ** fp.b_e),
            "ed_gain_expected_kj_g": ed_gain_kj,
            "ed_inc_gap_pct": 100.0 * (ed_inc_fin / ed_gain_kj - 1.0),
            "maint_kj_kg08_d": (1000.0 ** fp.b_e) * fp.a_E,
            "maint_real_kj_kg08_d": (fish.maint_kj / max(1e-9, fish._w08_days)
                                     * 1000.0 ** fp.b_e),
            # Même entretien ramené à 28 °C, pour le comparer aux repères publiés.
            "maint_ref_kj_kg08_d": (fish.maint_ref_kj / max(1e-9, fish._w08_days)
                                    * 1000.0 ** fp.b_e),
            "ge_mj_kg": ge_kj,
            "de_calc_mj_kg": de_calc_kj,
            "ne_mj_kg": ne_kj,
            "fhp_kj_kg08_d": fp.fhp_ref,
            "ne_on": float(fp.ne_on),
            "probiotic_saved_fish": fish.probiotic_saved,
            "probiotic_uia_protection": fp.probiotic_uia_protection,
        }

    diag = pilot.summarize(fish_stats, y, farm_checks) if fish is not None else None
    inputs: dict[str, float | str] = {
        "smel_g": max(0.0, carb_dose_g + carb_pulse_g),
        "carbon_product_g": max(0.0, carb_dose_g + carb_pulse_g) / src.g_cod_per_g,
        "carbon_source": src.key,
        "alk_eq": max(0.0, alk_dose_eq),
        "kwh_aer": kwh_aer,
        "water_m3": water_used_m3,
        "purged_water_m3": purged_water_m3,
        "exchanged_water_m3": exchanged_water_m3,
        "purged_ms_kg": purged_ms_kg,
        "drained_ms_kg": drained_ms_kg,
        "salt_added_kg": salt_added_kg,
        "po4_added_gP": po4_added_gP,
        "floc_added_ms_kg": floc_added_ms_kg,
        "n_floc_added": float(n_floc_added),
    }
    if fish is not None:
        for name, g in fish.ration_by_feed.items():
            inputs[f"feed_kg::{name}"] = g / 1000.0
        for name, g in fish.eaten_by_feed.items():
            inputs[f"feed_eaten_kg::{name}"] = g / 1000.0
    return RunResult(
        t=np.asarray(ts, dtype=float),
        y=y_arr,
        ph=ph_arr,
        w_mean_ts=np.asarray(w_ts, dtype=float) if w_ts is not None else None,
        min_y=min_y,
        nan_count=nan_count,
        drift_max={e: float(drift_max[i]) for i, e in enumerate(ELEMENTS)},
        final_residual={e: float(final_res[i]) for i, e in enumerate(ELEMENTS)},
        solver_stats=dict(solver.stats),
        fish_stats=fish_stats,
        diagnostic=diag,
        n_purges=n_purges,
        n_exchanges=n_exch,
        n_drains=n_drains,
        elapsed_s=time.perf_counter() - t0_wall,
        inputs_used=inputs,
        closure_residual={e: float(closure_acc[i]) for i, e in enumerate(ELEMENTS)},
        action_log=tuple(action_log),
        mass_injected={e: float(ext_acc[i]) for i, e in enumerate(ELEMENTS)},
        n_ts=np.asarray(n_ts, dtype=float) if n_ts is not None else None,
        feed_ts=np.asarray(feed_ts, dtype=float) if feed_ts is not None else None,
        ration_ts=np.asarray(ration_ts, dtype=float) if ration_ts is not None else None,
        gas_flux={k: np.asarray(v, dtype=float) for k, v in gas_ts.items()},
        probiotic_ts=np.asarray(prob_ts, dtype=float),
        pilot_ts={k: np.asarray(v, dtype=float) for k, v in pilot_ts.items()},
        clipped_fish_flux={e: float(clip_acc[i]) for i, e in enumerate(ELEMENTS)},
    )

