## `scenario.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 21 | J1 | `(module)` | `ALK_FIELD_KEYS: Mapping[str, float] = { "water.alk_titree": 1.0, # meq/L (= eq/m³) "water.alk_mg_caco3": 1.0 / 50.04, # mg CaCO3/L }` |
| 187 | J1 | `_map_state_dict` | `ta_field = _pos_finite(v, f"{label}.{k}", allow_zero=True) * ALK_FIELD_KEYS[k]` |
| 196 | J2 | `_map_state_dict` | `warnings.append( f"{label}.{k}={val} est interprete en g/m3 (= {val*1e-3:.3f} ppt). " "Multiplier par 1000 si la valeur est en ppt." )` |
| 245 | J2 | `resolve_under` | `resolved = (root.resolve() / p).resolve()` |
| 258 | J2 | `load_scenario_v2` | `duration_min = _pos_finite(raw.get("duration_d", 180.0), "duration_d") * 1440.0` |
| 259 | J2 | `load_scenario_v2` | `rec_def = max(60.0, dt_max_def)` |
| 260 | J2 | `load_scenario_v2` | `if duration_min < rec_def or abs(round(duration_min / rec_def) * rec_def - duration_min) > 1e-6:` |
| 281 | J2 | `load_scenario_v2` | `_record_d = cfg.record_min / 1440.0` |
| 282 | J2 | `load_scenario_v2` | `_n_rec = cfg.duration_d / _record_d` |
| 283 | J2 | `load_scenario_v2` | `if abs(round(_n_rec) - _n_rec) > 1e-9:` |
| 365 | J2 | `load_scenario_v2` | `if abs(t_init - t_cfg) > 0.1:` |
| 503 | J2 | `load_scenario_v2` | `if cfg.pilot.enabled and abs(cfg.fish.feed_frac - cfg.pilot.feed_frac_base) > 1e-9:` |
