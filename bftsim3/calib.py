"""Calibration rapide Hooke–Jeeves en mémoire (corrige span, greedy break, poids et I/O)."""

from __future__ import annotations

import math
from typing import Callable, Mapping

import numpy as np

from bftsim3.chemistry import alk_titree, speciate_newton
from bftsim3.engine import RunResult
from bftsim3.states import S, tss_gMS_m3

_DEFAULT_SCALES: Mapping[str, float] = {
    "o2": 1.0, "tan": 0.5, "no2": 1.0, "no3": 20.0,
    "ph": 0.3, "w_mean_g": 20.0, "tss": 50.0, "temp": 1.0,
    "sal": 500.0, "co2": 5.0, "n_fish": 100.0, "biomasse_kg": 20.0,
}

_OBS_TO_STATE: Mapping[str, S] = {
    "o2": S.O2, "tan": S.TAN, "no2": S.NO2, "no3": S.NO3,
    "alk": S.ALK, "po4": S.PO4, "temp": S.TEMP, "h2s": S.H2S, "sal": S.SAL,
}
_OBS_CALCULEES = {"t_d", "ph", "tss", "w_mean_g", "co2", "n_fish", "biomasse_kg"}


def co2_mg_l(y: np.ndarray) -> float:
    """CO₂ libre (mg CO₂/L) d'un état du bassin."""
    carb = speciate_newton(y[S.ALK], y[S.DIC], y[S.TEMP], sal_ppt=max(0.0, y[S.SAL]) * 1e-3,
                           po4_gP_m3=y[S.PO4], borate=True)
    return carb.co2_free_gC_m3 * 44.0095 / 12.011


def _interp_strict(ts: np.ndarray, ys: np.ndarray, t_obs: float) -> float:
    if t_obs < ts[0] - 1e-9 or t_obs > ts[-1] + 1e-9:
        raise ValueError(f"Observation t={t_obs} hors simulation [{ts[0]}, {ts[-1]}]")
    if t_obs <= ts[0]:
        return float(ys[0])
    if t_obs >= ts[-1]:
        return float(ys[-1])
    i = int(np.searchsorted(ts, t_obs))
    w = (t_obs - ts[i - 1]) / (ts[i] - ts[i - 1])
    return float((1.0 - w) * ys[i - 1] + w * ys[i])


def evaluate_observations(
    res: RunResult,
    obs_rows: list[dict[str, float]],
    conv_vss: float = 1.0 / 1.42,
    conv_ms: float = 0.873,
    xmin_on: bool = True,
    robust: bool = False,
) -> tuple[float, dict[str, float]]:
    """Calcule un coût équilibré (moyenne des MSE normalisés par observable) + RMSE."""
    if not obs_rows:
        raise ValueError("obs_rows vide")
    if res.nan_count > 0:
        return 1e12, {}

    sq_err: dict[str, list[float]] = {}
    known = set(_OBS_TO_STATE) | _OBS_CALCULEES
    for row in obs_rows:
        unknown = set(row) - known
        if unknown:
            raise ValueError(f"Colonnes d'observation inconnues : {sorted(unknown)}")
        t_obs = float(row["t_d"])
        for k, obs_v in row.items():
            if k == "t_d":
                continue
            if not math.isfinite(obs_v):
                raise ValueError(f"Observation non finie pour {k} à t={t_obs}")
            if k == "ph":
                mod_v = _interp_strict(res.t, res.ph, t_obs)
            elif k == "w_mean_g":
                if res.w_mean_ts is None:
                    raise ValueError("Observation w_mean_g sans population poisson")
                mod_v = _interp_strict(res.t, res.w_mean_ts, t_obs)
            elif k in ("n_fish", "biomasse_kg"):
                if res.n_ts is None or res.w_mean_ts is None:
                    raise ValueError(f"Observation {k} sans population poisson")
                n = _interp_strict(res.t, res.n_ts, t_obs)
                mod_v = n if k == "n_fish" else n * _interp_strict(res.t, res.w_mean_ts, t_obs) / 1000.0
            elif k == "co2":
                st = np.array([_interp_strict(res.t, res.y[:, i], t_obs) for i in range(S.N_STATES)])
                mod_v = co2_mg_l(st)
            elif k == "alk":
                # Alcalinité de terrain = titrée : on compare à ALK modèle - P total (cf. point 7)
                alk_m = _interp_strict(res.t, res.y[:, int(S.ALK)], t_obs)
                po4_m = _interp_strict(res.t, res.y[:, int(S.PO4)], t_obs)
                mod_v = alk_titree(alk_m, po4_m)
            elif k == "tss":
                st = np.array([_interp_strict(res.t, res.y[:, i], t_obs) for i in range(S.N_STATES)])
                mod_v = tss_gMS_m3(st, conv_vss, conv_ms, xmin_on)
            else:
                mod_v = _interp_strict(res.t, res.y[:, int(_OBS_TO_STATE[k])], t_obs)
            err = mod_v - obs_v
            sq_err.setdefault(k, []).append(err * err)

    _agg = (lambda v: float(np.median(v))) if robust else (lambda v: float(np.mean(v)))
    rmse = {k: math.sqrt(_agg(v)) for k, v in sq_err.items()}
    # Pondération équitable : chaque observable pèse autant indépendamment de sa fréquence
    cost = float(np.mean([_agg(v) / (_DEFAULT_SCALES.get(k, 1.0) ** 2) for k, v in sq_err.items()]))
    return cost, rmse


def hooke_jeeves_bounded(
    fun: Callable[[np.ndarray], float],
    x0: np.ndarray,
    lo: np.ndarray,
    hi: np.ndarray,
    max_eval: int = 80,
) -> tuple[np.ndarray, float, int]:
    """Recherche Hooke–Jeeves bornée : suivi global du meilleur point + saut de motif."""
    lo_a, hi_a = np.asarray(lo, dtype=float), np.asarray(hi, dtype=float)
    if np.any(hi_a <= lo_a):
        raise ValueError("Bornes invalides (hi <= lo)")
    span = hi_a - lo_a
    step = 0.10 * span
    x = np.clip(np.asarray(x0, dtype=float), lo_a, hi_a)
    best = fun(x)
    best_x, best_f = x.copy(), best
    n_eval = 1

    def _eval_track(vec: np.ndarray) -> float:
        nonlocal n_eval, best_x, best_f
        val = fun(vec)
        n_eval += 1
        if val < best_f:
            best_x, best_f = vec.copy(), val
        return val

    def _explore(base: np.ndarray, base_val: float) -> tuple[np.ndarray, float]:
        cur, cur_val = base.copy(), base_val
        for i in range(len(cur)):
            if n_eval >= max_eval:
                break
            for sign in (1.0, -1.0):
                if n_eval >= max_eval:
                    break
                cand = cur.copy()
                cand[i] = min(hi_a[i], max(lo_a[i], cur[i] + sign * step[i]))
                if cand[i] == cur[i]:
                    continue
                val = _eval_track(cand)
                if val < cur_val:
                    cur, cur_val = cand, val
                    break
        return cur, cur_val

    while n_eval < max_eval:
        x_new, f_new = _explore(x, best)
        if f_new < best:
            while n_eval < max_eval:
                pat = np.clip(2.0 * x_new - x, lo_a, hi_a)
                if np.allclose(pat, x_new):
                    x, best = x_new, f_new
                    break
                f_pat = _eval_track(pat)
                x_p2, f_p2 = _explore(pat, f_pat) if f_pat < f_new else (x_new, f_new)
                x, best = x_new, f_new
                if f_p2 < best:
                    x_new, f_new = x_p2, f_p2
                else:
                    break
        else:
            step *= 0.5
            if np.all(step <= 1e-6 * span):
                break
    return best_x, best_f, n_eval


def calibrate_v2(
    runner_from_vec: Callable[[np.ndarray], RunResult],
    obs_rows: list[dict[str, float]],
    x0: np.ndarray,
    lo: np.ndarray,
    hi: np.ndarray,
    *,
    max_eval: int = 80,
    eval_kwargs: Mapping[str, float | bool] | None = None,
) -> dict:
    """Calibre un vecteur de paramètres en mémoire sans recharger le disque.

    eval_kwargs : conv_vss / conv_ms / xmin_on / robust transmis à evaluate_observations
    (sinon les TSS observés sont comparés avec les conversions par défaut, même si le
    scénario calibré en utilise d'autres).
    """
    ek = dict(eval_kwargs or {})
    _, rmse_0 = evaluate_observations(runner_from_vec(np.asarray(x0, dtype=float)), obs_rows, **ek)

    def _cost(vec: np.ndarray) -> float:
        res = runner_from_vec(vec)
        c, _ = evaluate_observations(res, obs_rows, **ek)
        return c

    x_fit, best_cost, n_eval = hooke_jeeves_bounded(_cost, x0, lo, hi, max_eval=max_eval)
    _, rmse_fit = evaluate_observations(runner_from_vec(x_fit), obs_rows, **ek)
    return {
        "x0": np.asarray(x0, dtype=float),
        "x_fit": x_fit,
        "cost": best_cost,
        "n_eval": n_eval,
        "rmse_x0": rmse_0,
        "rmse_fit": rmse_fit,
    }



# Énergie du gain (fixe par défaut, 6,5 kJ/g) et plafond du floc. a_ED, b_ED (sans effet quand
# ed_inc_const > 0) et V_filt_max (sans effet mesuré) n'y sont plus.
GROWTH_PARAMS: tuple[str, ...] = ("ed_inc_const", "f_floc_diet_max")


def make_fish_runner(cfg, names: tuple[str, ...] = GROWTH_PARAMS) -> Callable[[np.ndarray], RunResult]:
    """Runner pour calibrate_v2 : vec -> run du scénario `cfg` avec ces champs de FishParams.

    Usage type (point 8, recalage énergie du gain + crédit de floc sur pesées) :
        runner = make_fish_runner(cfg)
        x0 = np.array([getattr(cfg.fish, n) for n in GROWTH_PARAMS])
        calibrate_v2(runner, [{"t_d": 30, "w_mean_g": 112.0}, ...], x0, lo, hi)
    Il faut au moins 4 pesées étalées sur le cycle et l'aliment réellement distribué
    (sinon l'énergie du gain et le crédit de floc se compensent et ne sont pas identifiables ;
    la page Calage ne cale que le plafond du floc).
    """
    from dataclasses import replace

    from bftsim3.economics import run_from_config

    for n in names:
        if not hasattr(cfg.fish, n):
            raise ValueError(f"FishParams n'a pas de champ {n!r}")

    def _run(vec: np.ndarray) -> RunResult:
        fish = replace(cfg.fish, **{n: float(v) for n, v in zip(names, vec)})
        return run_from_config(replace(cfg, fish=fish))

    return _run
