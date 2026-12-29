"""Économie de cycle exacte (kWh, intrants, marge) et optimiseur de conduite."""

from __future__ import annotations

import math

from dataclasses import replace
from collections.abc import Callable, Mapping, Sequence
from typing import Any

import numpy as np

from bftsim3.calib import hooke_jeeves_bounded
from bftsim3.engine import RunResult, run_v2
from bftsim3.scenario import EcoParams, ScenarioConfig

# Prix indicatifs relatifs si non précisés sur EcoParams (la mélasse garde eco.molasses_per_kg).
_DEFAULT_CARBON_PRICES: dict[str, float] = {
    "molasses": 0.45,
    "wheat_flour": 0.55,
    "wheat_bran": 0.32,
    "rice_bran": 0.35,
}


# Monnaies proposées à l'utilisateur. Aucune conversion : l'application n'a pas de taux de change.
MONNAIES: dict[str, str] = {
    "DZD": "Dinar algérien (DZD)",
    "TND": "Dinar tunisien (TND)",
    "EUR": "Euro (EUR)",
    "USD": "Dollar (USD)",
}


def libelle_monnaie(code: str | None) -> str:
    """Code affiché après un montant ; « monnaie non précisée » pour un ancien résultat."""
    return code if code in MONNAIES else "monnaie non précisée"


def compute_economics(
    res: RunResult,
    cfg: ScenarioConfig,
    *,
    fingerling_price: float = 0.0,
    fixed_cost_per_d: float = 0.0,
    salt_per_kg: float = 0.20,
    premier_remplissage: bool = True,
) -> dict[str, Any]:
    """Calcule kWh soufflante, intrants exacts, chiffre d'affaires et marge nette.

    ``premier_remplissage`` : compter l'eau qui remplit le bassin au départ (faux quand le cycle
    commence dans l'eau d'un bassin déjà en marche)."""
    eco: EcoParams = cfg.eco
    u = res.inputs_used

    feed_kg = float(res.fish_stats.get("feed_nominal_kg", 0.0))
    src_key = str(u.get("carbon_source", cfg.bio.carbon_source))
    carbon_kg = float(u.get("carbon_product_g", 0.0)) / 1000.0
    if src_key == "molasses":
        carbon_price = float(eco.molasses_per_kg)
    else:
        carbon_price = float(getattr(
            eco, f"{src_key}_per_kg", _DEFAULT_CARBON_PRICES.get(src_key, eco.molasses_per_kg)
        ))

    alk_kg = float(u.get("alk_eq", 0.0)) * (0.084007 if cfg.bio.C_per_eq > 0.0 else 0.037046)
    kwh_aer = float(u.get("kwh_aer", 0.0))
    water_m3 = float(u.get("water_m3", 0.0))
    # À part de ``water_m3`` (eau ajoutée pendant le cycle), déjà additionné au volume ailleurs.
    fill_m3 = float(cfg.volume_m3) if premier_remplissage else 0.0
    salt_kg = float(u.get("salt_added_kg", 0.0))
    phosphore_kg = float(u.get("po4_added_gP", 0.0)) / 1000.0

    # Probiotique : produit apporté tous les probiotic_interval_j jours, au volume du bassin.
    bio = cfg.bio
    prob_on = bio.probiotic_interval_d > 0.0 or bio.probiotic_cfu_ml > bio.probiotic_ref_cfu
    dur_j = float(res.t[-1] - res.t[0]) if len(res.t) > 0 else float(cfg.duration_d)
    n_apports = math.ceil(dur_j / max(1e-9, float(eco.probiotic_interval_j)) - 1e-9) if prob_on else 0
    probiotic_kg = n_apports * float(eco.probiotic_g_m3) * float(cfg.volume_m3) / 1000.0

    harvest_kg = float(res.fish_stats.get("biomass_kg", 0.0))
    revenue = harvest_kg * eco.fish_per_kg
    costs: dict[str, float] = {
        "feed": feed_kg * eco.feed_per_kg,
        "carbon": carbon_kg * carbon_price,
        "alk": alk_kg * eco.alk_per_kg,
        "electricity": kwh_aer * eco.kwh,
        "water": water_m3 * eco.water_per_m3,
    }
    if fill_m3 > 0.0:
        costs["water_fill"] = fill_m3 * eco.water_per_m3
    if probiotic_kg > 0.0:
        costs["probiotic"] = probiotic_kg * float(eco.probiotic_per_kg)
    if salt_kg > 0.0:
        costs["salt"] = salt_kg * float(getattr(eco, "salt_per_kg", salt_per_kg))
    if phosphore_kg > 0.0:
        costs["phosphorus"] = phosphore_kg * float(eco.phosphorus_per_kg)
    if fingerling_price > 0.0 and cfg.n_fish > 0.0:
        costs["fingerlings"] = float(cfg.n_fish) * float(fingerling_price)
    if fixed_cost_per_d > 0.0:
        dur = float(res.t[-1]) if len(res.t) > 0 else float(cfg.duration_d)
        costs["fixed_labor"] = dur * float(fixed_cost_per_d)

    # Aliment acheté produit par produit : « feed » devient la somme des lignes.
    feed_lines = {k.split("::", 1)[1]: float(v) for k, v in u.items() if k.startswith("feed_kg::")}
    prices = {f.name: f.price_per_kg for f in cfg.fish.feeds}
    for name, kg in feed_lines.items():
        costs[f"feed:{name}"] = kg * prices.get(name, eco.feed_per_kg)
    if feed_lines:
        costs["feed"] = sum(v for k, v in costs.items() if k.startswith("feed:"))
    total_cost = sum(v for k, v in costs.items() if not k.startswith("feed:"))
    return {
        "inputs": {
            "feed_kg": feed_kg,
            "feed_by_product": feed_lines,
            "carbon_kg": carbon_kg,
            "molasses_kg": carbon_kg,  # alias de transition (ancien nom)
            "carbon_source": src_key,
            "carbon_unit_price": carbon_price,
            "alk_kg": alk_kg,
            "salt_kg": salt_kg,
            "phosphorus_kg": phosphore_kg,
            "probiotic_kg": probiotic_kg,
            "probiotic_used": bool(prob_on),
            "probiotic_unit_price": float(eco.probiotic_per_kg),
            "electricity_kwh": kwh_aer,
            "water_m3": water_m3,
            "fill_m3": fill_m3,
            "purged_ms_kg": float(u.get("purged_ms_kg", 0.0)),
            "drained_ms_kg": float(u.get("drained_ms_kg", 0.0)),
        },
        "costs": costs,
        "total_cost": total_cost,
        "revenue": revenue,
        # Clé conservée pour compatibilité ; ce n'est une vraie marge nette que si les alevins
        # et les frais fixes sont comptés (costs_complete). Afficher margin_label.
        "net_margin": revenue - total_cost,
        "costs_complete": "fingerlings" in costs and "fixed_labor" in costs,
        "margin_label": ("Marge nette" if ("fingerlings" in costs and "fixed_labor" in costs)
                         else "Marge sur coûts variables"),
        "kwh_per_kg_fish": kwh_aer / max(1e-6, harvest_kg),
        "cost_per_kg_fish": total_cost / max(1e-6, harvest_kg),
    }


def run_from_config(cfg: ScenarioConfig, **run_overrides: Any) -> RunResult:
    """Lance run_v2 directement depuis un ScenarioConfig (+ surcharges moteur optionnelles)."""
    kwargs: dict[str, Any] = {
        "duration_d": cfg.duration_d,
        "dt_max_min": cfg.dt_max_min,
        "record_min": cfg.record_min,
        "volume_m3": cfg.volume_m3,
        "depth_m": cfg.depth_m,
        "t_c": cfg.t_c,
        "t_min_c": cfg.t_min_c,
        "t_max_c": cfg.t_max_c,
        "sunrise_h": cfg.sunrise_h,
        "day_length_h": cfg.day_length_h,
        "par_max": cfg.par_max,
        "solar_max": cfg.solar_max,
        "init": cfg.init,
        "bio_params": replace(cfg.bio),
        "env_params": replace(cfg.env),
        "fish_params": replace(cfg.fish),
        "pilot_cfg": replace(cfg.pilot),
        "n_fish": cfg.n_fish,
        "w0_g": cfg.w0_g,
        "purge_tss_cible": cfg.purge_tss_cible,
        "purge_c_conc": cfg.purge_c_conc,
        "purge_interval_d": cfg.purge_interval_d,
        "exchange_no3_cible": cfg.exchange_no3_cible,
        "exchange_interval_d": cfg.exchange_interval_d,
        "sludge_target_gCOD_m2": cfg.sludge_target_gCOD_m2,
        "sludge_target_ms_gMS_m2": cfg.sludge_target_ms_gMS_m2,
        "sludge_interval_d": cfg.sludge_interval_d,
        "sludge_conc_gMS_m3": cfg.sludge_conc_gMS_m3,
        "makeup": cfg.makeup or None,
        "outages": cfg.outages,
        "farm_checks": replace(cfg.farm_checks) if cfg.farm_checks is not None else None,
        "sae_kgO2_kWh": cfg.eco.sae_kgO2_kWh,
        "temp_amp_c": cfg.temp_amp_c,
        "carbon_interval_d": cfg.carbon_interval_d,
        "carbon_mode": cfg.carbon_mode,
        "carbon_heure_h": cfg.carbon_heure_h,
        "carbon_tan_seuil": cfg.carbon_tan_seuil,
        "salt_no2_cible_ratio": cfg.salt_no2_cible_ratio,
        "salt_no2_trigger": cfg.salt_no2_trigger,
        "po4_min_cible": cfg.po4_min_cible,
        "po4_dose_target": cfg.po4_dose_target,
        "alk_min_cible": cfg.alk_min_cible,
        "alk_dose_pas": cfg.alk_dose_pas,
    }
    kwargs.update(run_overrides)
    return run_v2(**kwargs)


def optimize_management(
    cfg: ScenarioConfig,
    *,
    max_eval: int = 30,
    min_o2_limit: float = 3.5,
    max_uia_limit: float = 0.08,
    max_no2_limit: float = 2.0,
    max_h2s_limit: float | None = None,
    max_density_kg_m3: float = 35.0,
    x0: Sequence[float] | None = None,
    engine_opts: Mapping[str, Any] | None = None,
    eco_opts: Mapping[str, Any] | None = None,
    progress: Callable[[int, dict[str, float]], None] | None = None,
) -> dict[str, Any]:
    """Optimise (feed_frac, target_do, purge_tss_cible) sous contraintes sanitaires strictes.

    ``x0`` : point de départ (ration, O₂ visé, MES cible) ; par défaut les réglages de ``cfg``.
    ``engine_opts`` / ``eco_opts`` : options passées à chaque run et au calcul économique, pour
    que l'optimum soit évalué comme le scénario d'origine. ``progress(n, point)`` est appelé
    après chaque nouvelle simulation. Le résultat contient ``history`` : toutes les évaluations.

    ``penalty`` ne dépend pas de la monnaie : 1 par limite dépassée, plus le dépassement relatif.
    La recherche la pèse par le chiffre d'affaires et les coûts, donc aucun gain de marge ne
    compense une limite dépassée, que les prix soient en dinars ou en euros.
    """
    if max_h2s_limit is None:
        max_h2s_limit = cfg.pilot.h2s_free_alert
    base_tss = cfg.purge_tss_cible if cfg.purge_tss_cible is not None else cfg.pilot.tss_cible
    base_ff = cfg.pilot.feed_frac_base if cfg.pilot.enabled else cfg.fish.feed_frac
    lo = np.array([0.65, 3.5, 250.0], dtype=float)
    hi = np.array([1.00, 6.0, 650.0], dtype=float)
    x_start = np.array([base_ff, cfg.pilot.target_do, base_tss] if x0 is None else x0,
                       dtype=float)
    x_start = np.clip(x_start, lo, hi)
    run_kw = dict(engine_opts or {})
    eco_kw = dict(eco_opts or {})
    cache: dict[tuple[float, float, float], tuple[float, RunResult, dict]] = {}
    history: list[dict[str, float]] = []
    poids = 0.0             # argent en jeu, fixé par la première évaluation

    def _eval(vec: np.ndarray) -> tuple[float, RunResult, dict]:
        nonlocal poids
        key = (round(float(vec[0]), 6), round(float(vec[1]), 6), round(float(vec[2]), 6))
        if key in cache:
            return cache[key]
        purge_tgt = None if cfg.purge_tss_cible is None else float(vec[2])
        c2 = replace(
            cfg,
            bio=replace(cfg.bio, DO_cible=float(vec[1])),
            fish=replace(cfg.fish, feed_frac=float(vec[0])),
            pilot=replace(
                cfg.pilot,
                enabled=True,
                feed_frac_base=float(vec[0]),
                target_do=float(vec[1]),
                tss_cible=float(vec[2]),
            ),
            purge_tss_cible=purge_tgt,
        )
        res = run_from_config(c2, **run_kw)
        eco = compute_economics(res, c2, **eco_kw)
        dens = float(res.fish_stats.get("biomass_kg", 0.0)) / max(1e-6, cfg.volume_m3)
        depassements = [(dens - max_density_kg_m3) / max(1e-9, max_density_kg_m3)]
        if res.diagnostic is not None:
            dg = res.diagnostic
            depassements += [
                (min_o2_limit - dg.min_o2_mg_L) / max(1e-9, min_o2_limit),
                (dg.max_uia_mgN_L - max_uia_limit) / max(1e-9, max_uia_limit),
                (dg.max_no2_mgN_L - max_no2_limit) / max(1e-9, max_no2_limit),
                (dg.max_h2s_free_mgS_L - max_h2s_limit) / max(1e-9, max_h2s_limit)]
        penalty = sum(1.0 + x for x in depassements if x > 0.0)
        if poids == 0.0:
            poids = 10.0 * max(1e-9, abs(eco["revenue"]) + abs(eco["total_cost"]))
        out = (-eco["net_margin"] + poids * penalty, res, eco)
        cache[key] = out
        point = {"feed_frac": key[0], "target_do": key[1], "tss_cible": key[2],
                 "net_margin": float(eco["net_margin"]), "penalty": float(penalty),
                 "w_mean_g": float(res.fish_stats.get("w_mean_g", float("nan")))}
        history.append(point)
        if progress is not None:
            progress(len(history), point)
        return out

    x_opt, _, n_eval = hooke_jeeves_bounded(lambda v: _eval(v)[0], x_start, lo, hi,
                                            max_eval=max_eval)
    _, res_opt, eco_opt = _eval(x_opt)
    return {
        "feed_frac": float(x_opt[0]),
        "target_do": float(x_opt[1]),
        "tss_cible": float(x_opt[2]),
        "n_eval": n_eval,
        "result": res_opt,
        "economics": eco_opt,
        "x0": [float(v) for v in x_start],
        "history": history,
    }

