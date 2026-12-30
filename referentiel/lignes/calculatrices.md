## `calculatrices.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 20 | Q1 | `(module)` | `NA_SUR_CL = 22.98977 / 35.453` |
| 36 | Q2 | `sel_salinite` | `return round(max(0.0, visee_g_l - actuelle_g_l) * max(0.0, volume_m3), 3)` |
| 43 | Q3 | `sel_nitrite` | `cl_vise = r * max(0.0, no2_mg_n_l)` |
| 44 | Q3 | `sel_nitrite` | `cl = CL_PAR_SAL * max(0.0, salinite_g_l) * 1000.0` |
| 45 | Q3 | `sel_nitrite` | `d_cl = max(0.0, cl_vise - cl)` |
| 46 | Q3 | `sel_nitrite` | `kg = d_cl * (1.0 + NA_SUR_CL) * max(0.0, volume_m3) / 1000.0` |
| 47 | Q3 | `sel_nitrite` | `return {"ratio": r, "cl_vise_mg_l": round(cl_vise, 3), "cl_mg_l": round(cl, 3), "sel_kg": round(kg, 3)}` |
| 52 | Q4 | `ration` | `repas = int(min(5, max(2, repas)))` |
| 54 | Q4 | `ration` | `biomasse = max(0.0, nombre) * max(0.0, poids_g) / 1000.0` |
| 55 | Q4 | `ration` | `kg = taux * biomasse * max(0.0, part_table)` |
| 56 | Q4 | `ration` | `return {"taux_pct": round(taux * 100.0, 4), "biomasse_kg": round(biomasse, 3), "ration_kg": round(kg, 3), "par_repas_kg": round(kg / repas, 3), "heures": list(_MEAL_SCHEDULES[repas])}` |
| 69 | Q5 | `carbone` | `n_rejete = max(0.0, aliment_kg) * max(0.0, proteine_pct) / 100.0 / PROTEINE_PAR_N * PART_N_REJETEE` |
| 72 | Q5 | `carbone` | `f_o2 = min(1.0, max(0.0, (o2_mg_l - p.DO_min_carbone) / p.ramp_o2_carbone))` |
| 73 | Q5 | `carbone` | `kg = p.carbon_ratio * n_rejete / src.g_cod_per_g * f_o2` |
| 74 | Q5 | `carbone` | `return {"n_rejete_kg": round(n_rejete, 4), "ratio_dco_n": p.carbon_ratio, "dco_par_g": src.g_cod_per_g, "part_o2": round(f_o2, 4), "produit_kg": round(kg, 3)}` |
| 89 | Q6 | `purge` | `v = max(0.0, volume_m3) * (mes_mg_l - mes_cible) / (CONCENTRATION_PURGE * mes_mg_l)` |
| 90 | Q6 | `purge` | `return {"purger": bool(trop_mes or trop_imhoff), "volume_m3": round(v, 3), "raison": "mes" if trop_mes else ("imhoff" if trop_imhoff else "")}` |
| 109 | Q7 | `(module)` | `print(cible, math.fsum(len(v) for v in cas_reference().values()), "cas")` |
