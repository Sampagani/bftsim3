## `calib.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 29 | K1 | `co2_mg_l` | `carb = speciate_newton(y[S.ALK], y[S.DIC], y[S.TEMP], sal_ppt=max(0.0, y[S.SAL]) * 1e-3, po4_gP_m3=y[S.PO4], borate=True)` |
| 31 | K1 | `co2_mg_l` | `return carb.co2_free_gC_m3 * 44.0095 / 12.011` |
| 35 | K2 | `_interp_strict` | `if t_obs < ts[0] - 1e-9 or t_obs > ts[-1] + 1e-9:` |
| 42 | K2 | `_interp_strict` | `w = (t_obs - ts[i - 1]) / (ts[i] - ts[i - 1])` |
| 43 | K2 | `_interp_strict` | `return float((1.0 - w) * ys[i - 1] + w * ys[i])` |
| 46 | K20 | `evaluate_observations` | `def evaluate_observations( res: RunResult, obs_rows: list[dict[str, float]], conv_vss: float = 1.0 / 1.42, conv_ms: float = 0.873, xmin_on: bool = True, robust: bool = False, ) -> tuple[float, dict[str, float]]:` |
| 63 | K3 | `evaluate_observations` | `unknown = set(row) - known` |
| 82 | K3 | `evaluate_observations` | `mod_v = n if k == "n_fish" else n * _interp_strict(res.t, res.w_mean_ts, t_obs) / 1000.0` |
| 96 | K3 | `evaluate_observations` | `err = mod_v - obs_v` |
| 97 | K3 | `evaluate_observations` | `sq_err.setdefault(k, []).append(err * err)` |
| 100 | K3 | `evaluate_observations` | `rmse = {k: math.sqrt(_agg(v)) for k, v in sq_err.items()}` |
| 102 | K3 | `evaluate_observations` | `cost = float(np.mean([_agg(v) / (_DEFAULT_SCALES.get(k, 1.0) ** 2) for k, v in sq_err.items()]))` |
| 117 | K4 | `hooke_jeeves_bounded` | `span = hi_a - lo_a` |
| 118 | K4 | `hooke_jeeves_bounded` | `step = 0.10 * span` |
| 127 | K4 | `_eval_track` | `n_eval += 1` |
| 141 | K4 | `_explore` | `cand[i] = min(hi_a[i], max(lo_a[i], cur[i] + sign * step[i]))` |
| 154 | K4 | `hooke_jeeves_bounded` | `pat = np.clip(2.0 * x_new - x, lo_a, hi_a)` |
| 166 | K4 | `hooke_jeeves_bounded` | `step *= 0.5` |
| 167 | K4 | `hooke_jeeves_bounded` | `if np.all(step <= 1e-6 * span):` |
