## `economics.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 58 | I1 | `compute_economics` | `carbon_kg = float(u.get("carbon_product_g", 0.0)) / 1000.0` |
| 66 | I1 | `compute_economics` | `alk_kg = float(u.get("alk_eq", 0.0)) * (0.084007 if cfg.bio.C_per_eq > 0.0 else 0.037046)` |
| 72 | I1 | `compute_economics` | `phosphore_kg = float(u.get("po4_added_gP", 0.0)) / 1000.0` |
| 77 | I1 | `compute_economics` | `dur_j = float(res.t[-1] - res.t[0]) if len(res.t) > 0 else float(cfg.duration_d)` |
| 78 | I1 | `compute_economics` | `n_apports = math.ceil(dur_j / max(1e-9, float(eco.probiotic_interval_j)) - 1e-9) if prob_on else 0` |
| 79 | I1 | `compute_economics` | `probiotic_kg = n_apports * float(eco.probiotic_g_m3) * float(cfg.volume_m3) / 1000.0` |
| 82 | I2 | `compute_economics` | `revenue = harvest_kg * eco.fish_per_kg` |
| 83 | I2 | `compute_economics` | `costs: dict[str, float] = { "feed": feed_kg * eco.feed_per_kg, "carbon": carbon_kg * carbon_price, "alk": alk_kg * eco.alk_per_kg, "electricity": kwh_aer * eco.kwh, "water": water_m3 * eco.water_per_m3, }` |
| 91 | I2 | `compute_economics` | `costs["water_fill"] = fill_m3 * eco.water_per_m3` |
| 93 | I2 | `compute_economics` | `costs["probiotic"] = probiotic_kg * float(eco.probiotic_per_kg)` |
| 95 | I2 | `compute_economics` | `costs["salt"] = salt_kg * float(getattr(eco, "salt_per_kg", salt_per_kg))` |
| 97 | I2 | `compute_economics` | `costs["phosphorus"] = phosphore_kg * float(eco.phosphorus_per_kg)` |
| 99 | I2 | `compute_economics` | `costs["fingerlings"] = float(cfg.n_fish) * float(fingerling_price)` |
| 102 | I2 | `compute_economics` | `costs["fixed_labor"] = dur * float(fixed_cost_per_d)` |
| 108 | I2 | `compute_economics` | `costs[f"feed:{name}"] = kg * prices.get(name, eco.feed_per_kg)` |
| 110 | I2 | `compute_economics` | `costs["feed"] = sum(v for k, v in costs.items() if k.startswith("feed:"))` |
| 111 | I2 | `compute_economics` | `total_cost = sum(v for k, v in costs.items() if not k.startswith("feed:"))` |
| 112 | I3 | `compute_economics` | `return { "inputs": { "feed_kg": feed_kg, "feed_by_product": feed_lines, "carbon_kg": carbon_kg, "molasses_kg": carbon_kg, # alias de transition (ancien nom) "carbon_source": src_key, "carbon_unit_price": carbon_price, "alk_kg": alk_kg, "salt_kg": salt_kg, "phosphorus_kg": phosphore_kg, "probiotic_kg": probiotic_kg, "probiotic_used": bool(prob_on),` |
| 239 | I4 | `_eval` | `key = (round(float(vec[0]), 6), round(float(vec[1]), 6), round(float(vec[2]), 6))` |
| 258 | I4 | `_eval` | `dens = float(res.fish_stats.get("biomass_kg", 0.0)) / max(1e-6, cfg.volume_m3)` |
| 259 | I4 | `_eval` | `depassements = [(dens - max_density_kg_m3) / max(1e-9, max_density_kg_m3)]` |
| 262 | I4 | `_eval` | `depassements += [ (min_o2_limit - dg.min_o2_mg_L) / max(1e-9, min_o2_limit), (dg.max_uia_mgN_L - max_uia_limit) / max(1e-9, max_uia_limit), (dg.max_no2_mgN_L - max_no2_limit) / max(1e-9, max_no2_limit), (dg.max_h2s_free_mgS_L - max_h2s_limit) / max(1e-9, max_h2s_limit)]` |
| 267 | I4 | `_eval` | `penalty = sum(1.0 + x for x in depassements if x > 0.0)` |
| 269 | I4 | `_eval` | `poids = 10.0 * max(1e-9, abs(eco["revenue"]) + abs(eco["total_cost"]))` |
| 270 | I4 | `_eval` | `out = (-eco["net_margin"] + poids * penalty, res, eco)` |
