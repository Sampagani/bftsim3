## `engine.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 26 | F1 | `(module)` | `_MOLAR_NA_OVER_CL: float = 22.98977 / 35.453` |
| 89 | F2 | `_apply_purge` | `if tss <= tss_cible * (1.0 + 1e-12):` |
| 95 | F2 | `_apply_purge` | `tss_alg = max(0.0, tss - tss_gMS_m3(y_sans_alg, conv_vss, conv_ms, xmin_on))` |
| 96 | F2 | `_apply_purge` | `v_purge = volume * (tss - tss_cible) / (c_conc * (tss - tss_alg) + tss_alg)` |
| 113 | F3 | `_purge_volume` | `v_purge = min(max(0.0, v_purge), volume)` |
| 117 | F3 | `_purge_volume` | `frac = v_purge / volume` |
| 125 | F3 | `_purge_volume` | `y2[i] = max(0.0, float(y[i]) * (1.0 - min(1.0, frac * c_conc)))` |
| 127 | F6 | `_purge_volume` | `y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))` |
| 129 | F3 | `_purge_volume` | `purged_ms_kg = max(0.0, (tss - tss_after) * volume / 1000.0)` |
| 130 | F3 | `_purge_volume` | `return y2, COMP @ ((y2 - y) * volume), v_purge, purged_ms_kg` |
| 140 | F4 | `_apply_exchange` | `m_no3 = max(0.0, float(makeup.get(S.NO3, 0.0)))` |
| 149 | F4 | `_apply_exchange` | `frac = (no3 - no3_cible) / (no3 - m_no3)` |
| 160 | F5 | `_dilution` | `frac = min(1.0, max(0.0, frac))` |
| 167 | F6 | `_dilution` | `y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))` |
| 168 | F5 | `_dilution` | `return y2, COMP @ ((y2 - y) * volume), frac * volume` |
| 183 | F6 | `_apply_sludge_drain` | `depth = max(0.05, float(y[S.DEPTH]))` |
| 189 | F6 | `_apply_sludge_drain` | `load_cod_m2 = xsed * depth` |
| 190 | F6 | `_apply_sludge_drain` | `if load_cod_m2 > target_gCOD_m2 * (1.0 + 1e-12):` |
| 191 | F6 | `_apply_sludge_drain` | `frac_cod = (load_cod_m2 - target_gCOD_m2) / load_cod_m2` |
| 195 | F6 | `_apply_sludge_drain` | `load_ms_m2 = (conv_org * xsed + xsed_min) * depth` |
| 196 | F6 | `_apply_sludge_drain` | `if load_ms_m2 > target_ms_gMS_m2 * (1.0 + 1e-12) and load_ms_m2 > 0.0:` |
| 197 | F6 | `_apply_sludge_drain` | `frac_ms = (load_ms_m2 - target_ms_gMS_m2) / load_ms_m2` |
| 200 | F6 | `_apply_sludge_drain` | `frac_rem = min(1.0, max(frac_cod, frac_ms))` |
| 219 | F6 | `_curage_volume` | `ms_sed_g = (conv_org * float(y[S.XSED]) + float(y[S.XSED_MIN])) * volume` |
| 220 | F6 | `_curage_volume` | `v = min(max(0.0, v_boue_m3), volume)` |
| 223 | F6 | `_curage_volume` | `frac_rem = min(1.0, v * sludge_conc_gMS_m3 / ms_sed_g)` |
| 245 | F6 | `_retirer_sediment` | `y2[S.XSED] = max(0.0, xsed * (1.0 - frac_rem))` |
| 246 | F6 | `_retirer_sediment` | `y2[S.XSED_MIN] = max(0.0, xsed_min * (1.0 - frac_rem))` |
| 247 | F6 | `_retirer_sediment` | `cod_rem_g = (xsed - float(y2[S.XSED])) * volume` |
| 248 | F6 | `_retirer_sediment` | `min_rem_g = (xsed_min - float(y2[S.XSED_MIN])) * volume` |
| 249 | F6 | `_retirer_sediment` | `ms_rem_g = conv_org * cod_rem_g + min_rem_g` |
| 253 | F6 | `_retirer_sediment` | `v_drain = min(volume, v_eau)` |
| 255 | F6 | `_retirer_sediment` | `v_drain = min(volume, ms_rem_g / sludge_conc_gMS_m3)` |
| 257 | F6 | `_retirer_sediment` | `frac = v_drain / volume` |
| 261 | F6 | `_retirer_sediment` | `y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))` |
| 263 | F6 | `_retirer_sediment` | `tss_lost_g = max( 0.0, tss_gMS_m3(y, conv_vss, conv_ms, xmin_on) - tss_gMS_m3(y2, conv_vss, conv_ms, xmin_on), ) * volume` |
| 267 | F6 | `_retirer_sediment` | `drained_ms_kg = (ms_rem_g + tss_lost_g) / 1000.0` |
| 268 | F6 | `_retirer_sediment` | `return y2, COMP @ ((y2 - y) * volume), v_drain, drained_ms_kg` |
| 366 | F33 | `run_v2` | `morts = sum(max(0.0, float(m)) for m in morts_imposees_j if math.isfinite(m))` |
| 371 | F7 | `run_v2` | `dt_split = dt_max_min / 1440.0` |
| 372 | F7 | `run_v2` | `record_d = record_min / 1440.0` |
| 373 | F7 | `run_v2` | `n_records = int(round(duration_d / record_d))` |
| 374 | F7 | `run_v2` | `if abs(n_records * record_d - duration_d) > 1e-9:` |
| 376 | F7 | `run_v2` | `n_split_per_rec = max(1, math.ceil(record_d / dt_split - 1e-12))` |
| 377 | F7 | `run_v2` | `dt_macro = record_d / n_split_per_rec` |
| 437 | F8 | `run_v2` | `defaults = { S.TAN: 0.5, S.NO2: 0.1, S.NO3: 5.0, S.O2: 6.0, S.ALK: 4.0, S.DIC: 48.0, S.XH: 425.0, S.XS: 110.0, S.XALG: 35.0, S.XAOB: 10.0, S.XNOB: 10.0, S.XEPS: 140.0, S.PO4: 1.0, S.SO4: 20.0 * (32.065 / 96.06), S.DFLOC: 200.0, S.DEPTH: depth_m, S.HOUR: 6.0, S.TEMP: t_c, S.TAIR: t_c - 2.0, S.WIND: 1.0, S.AER_MULT: 1.0, }` |
| 455 | F8 | `run_v2` | `org0 = conv0 * sum(max(0.0, float(y[int(s)])) for s in (S.XH, S.XS, S.XALG, S.XEPS))` |
| 457 | F8 | `run_v2` | `y[int(S.XH)] = float(y[int(S.XH)]) + (floc_seed_target - org0) / max(1e-9, conv0)` |
| 458 | F8 | `run_v2` | `seed0_ms_kg = (floc_seed_target - org0) * volume_m3 / 1000.0` |
| 464 | F9 | `_du_jour` | `j = int(math.floor(t_days + 1e-9))` |
| 473 | F9 | `_with_env` | `tc_base = t_c if t_jour is None else min(t_max_c, max(t_min_c, t_jour))` |
| 474 | F9 | `_with_env` | `hr = (_HEURE_DEPART + t_days * 24.0) % 24.0` |
| 475 | F9 | `_with_env` | `phase = (hr - sunrise_h) % 24.0` |
| 479 | F9 | `_with_env` | `tc_now = tc_base - 0.5 * temp_amp_c * math.cos(2.0 * math.pi * phase / 24.0)` |
| 480 | F9 | `_with_env` | `out[S.TEMP] = min(t_max_c, max(t_min_c, tc_now))` |
| 481 | F9 | `_with_env` | `out[S.TAIR] = out[S.TEMP] - 2.0 + 3.0 * math.sin(2.0 * math.pi * max(0.0, phase) / 24.0)` |
| 485 | F9 | `_with_env` | `s_wave = math.sin(math.pi * phase / day_length_h)` |
| 486 | F9 | `_with_env` | `out[S.PAR] = par_max * s_wave` |
| 487 | F9 | `_with_env` | `out[S.SOLAR] = solar_max * s_wave` |
| 494 | F9 | `_with_env` | `mult = min(mult, m)` |
| 500 | F10 | `run_v2` | `inv0 = COMP @ (y0 * volume_m3)` |
| 504 | F10 | `run_v2` | `frac = max(0.0, 1.0 - purge_tss_cible / max(1e-9, tss0)) / purge_c_conc` |
| 535 | F10 | `run_v2` | `action_log.append({"t_d": float(s_d), "kind": "outage", "end_d": float(min(e_d, duration_d)), "aer_mult": float(m)})` |
| 548 | F13 | `run_v2` | `next_carbon = ((carbon_heure_h - _HEURE_DEPART) % 24.0) / 24.0 # premier passage à cette heure` |
| 556 | F12 | `_kla_eff_d` | `o2 = max(0.0, float(vec[S.O2]))` |
| 559 | F12 | `_kla_eff_d` | `kla_boost = 1.0 + bp.kla_boost_max * max(0.0, 1.0 - o2 / bp.DO_cible) if bp.DO_cible > 0.0 else 1.0` |
| 560 | F11 | `_kla_eff_d` | `return (24.0 * bp.k_La_20 * (bp.theta_aer ** (tc_now - 20.0)) * bp.alpha_aer * math.exp(-bp.alpha_tss_k * tss) * kla_boost * max(0.0, float(vec[S.AER_MULT])))` |
| 569 | F12 | `_aeration_kw` | `mult = max(0.0, float(vec[S.AER_MULT]))` |
| 572 | F12 | `_aeration_kw` | `o2 = max(0.0, float(vec[S.O2]))` |
| 573 | F12 | `_aeration_kw` | `kla_boost = 1.0 + bp.kla_boost_max * max(0.0, 1.0 - o2 / bp.DO_cible) if bp.DO_cible > 0.0 else 1.0` |
| 574 | F12 | `_aeration_kw` | `sotr_kg_h = bp.k_La_20 * kla_boost * mult * 9.09 * volume_m3 * 1e-3` |
| 575 | F12 | `_aeration_kw` | `return sotr_kg_h / max(1e-6, sae_kgO2_kWh)` |
| 581 | F13 | `_gas_flux` | `c_o2 = bio.nu_T[i_o2] * rb` |
| 582 | F13 | `_gas_flux` | `c_dic = bio.nu_T[i_dic] * rb` |
| 587 | F13 | `_gas_flux` | `c_o2 = np.concatenate((c_o2, env.nu_T[i_o2] * re, [ex[i_o2]]))` |
| 588 | F13 | `_gas_flux` | `c_dic = np.concatenate((c_dic, env.nu_T[i_dic] * re, [ex[i_dic]]))` |
| 605 | F14 | `observe` | `eb = bio.external_flux(rb_b) + env.external_flux(re_b)` |
| 606 | F14 | `observe` | `ep_ = bio.external_flux(rb_p) + env.external_flux(re_p)` |
| 607 | F14 | `observe` | `aer_acc += COMP @ (0.5 * dt * (eb + ep_) * volume_m3)` |
| 608 | F14 | `observe` | `alk_dose_eq += 0.5 * dt * (float(rb_b[idx_alk_dose]) + float(rb_p[idx_alk_dose])) * volume_m3` |
| 609 | F14 | `observe` | `carb_dose_g += 0.5 * dt * (float(rb_b[idx_carb_dose]) + float(rb_p[idx_carb_dose]) + float(rb_b[idx_carb_dose_xs]) + float(rb_p[idx_carb_dose_xs])) * volume_m3` |
| 611 | F14 | `observe` | `kwh_aer += 0.5 * (_aeration_kw(yb) + _aeration_kw(yp)) * dt * 24.0` |
| 612 | F14 | `observe` | `lost = 0.5 * ((ex_vec - _clip(yb)) + (ex_vec - _clip(yp)))` |
| 613 | F14 | `observe` | `clip_acc += COMP @ (lost * dt * volume_m3)` |
| 616 | F14 | `_rhs` | `return bio.rhs(yy) + env.rhs(yy, _kla_eff_d(yy)) + _clip(yy)` |
| 644 | F15 | `run_v2` | `kg_tampon_par_eq = (_MOLAR_NAHCO3 if bp.C_per_eq > 0.0 else 37.046) / 1000.0` |
| 658 | F15 | `_quantite` | `return max(0.0, v) if math.isfinite(v) else 0.0` |
| 668 | F15 | `_rejouer_jour` | `cod = kg * 1000.0 * src_j.g_cod_per_g # g DCO dans le bassin` |
| 670 | F15 | `_rejouer_jour` | `dvec[int(S.XS if src_j.route == "XS" else S.SMEL)] = cod / volume_m3` |
| 671 | F15 | `_rejouer_jour` | `yy = yy + dvec` |
| 672 | F26 | `_rejouer_jour` | `ext_acc += COMP @ (dvec * volume_m3)` |
| 673 | F15 | `_rejouer_jour` | `carb_pulse_g += cod` |
| 674 | F15 | `_rejouer_jour` | `action_log.append({"t_d": t_d, "kind": "carbon", "amount_gCOD": cod, "source": src_j.key, "amount_product_g": kg * 1000.0, "rejeu": 1.0})` |
| 679 | F15 | `_rejouer_jour` | `eq = kg * 1000.0 / _MOLAR_NAHCO3` |
| 681 | F15 | `_rejouer_jour` | `dvec[int(S.ALK)] = eq / volume_m3` |
| 682 | F15 | `_rejouer_jour` | `dvec[int(S.DIC)] = eq * bp.C_per_eq / volume_m3` |
| 683 | F15 | `_rejouer_jour` | `yy = yy + dvec` |
| 684 | F26 | `_rejouer_jour` | `ext_acc += COMP @ (dvec * volume_m3)` |
| 685 | F15 | `_rejouer_jour` | `alk_dose_eq += eq` |
| 692 | F22 | `_rejouer_jour` | `ext_acc += d_el` |
| 693 | F22 | `_rejouer_jour` | `water_used_m3 += v_w` |
| 694 | F22 | `_rejouer_jour` | `purged_water_m3 += v_w` |
| 695 | F22 | `_rejouer_jour` | `purged_ms_kg += p_ms` |
| 696 | F22 | `_rejouer_jour` | `n_purges += 1` |
| 701 | F15 | `_rejouer_jour` | `yy, d_el, v_w = _dilution(yy, volume_m3, m3 / volume_m3, mk)` |
| 703 | F22 | `_rejouer_jour` | `ext_acc += d_el` |
| 704 | F22 | `_rejouer_jour` | `water_used_m3 += v_w` |
| 705 | F22 | `_rejouer_jour` | `exchanged_water_m3 += v_w` |
| 706 | F22 | `_rejouer_jour` | `n_exch += 1` |
| 711 | F15 | `_rejouer_jour` | `d_nacl_g_m3 = kg * 1000.0 / volume_m3` |
| 712 | F15 | `_rejouer_jour` | `cl_now = float(yy[S.CL]) if float(yy[S.CL]) > 0.0 else 0.55 * max(0.0, float(yy[S.SAL]))` |
| 714 | F15 | `_rejouer_jour` | `yy[S.CL] = cl_now + d_nacl_g_m3 / (1.0 + _MOLAR_NA_OVER_CL)` |
| 715 | F15 | `_rejouer_jour` | `yy[S.SAL] = float(yy[S.SAL]) + d_nacl_g_m3` |
| 716 | F15 | `_rejouer_jour` | `salt_added_kg += kg` |
| 721 | F15 | `_rejouer_jour` | `dvec[int(S.PO4)] = g_p / volume_m3` |
| 722 | F15 | `_rejouer_jour` | `yy = yy + dvec` |
| 723 | F26 | `_rejouer_jour` | `ext_acc += COMP @ (dvec * volume_m3)` |
| 724 | F15 | `_rejouer_jour` | `po4_added_gP += g_p` |
| 731 | F22 | `_rejouer_jour` | `ext_acc += d_el` |
| 732 | F22 | `_rejouer_jour` | `water_used_m3 += v_w` |
| 733 | F22 | `_rejouer_jour` | `drained_ms_kg += d_ms` |
| 734 | F22 | `_rejouer_jour` | `n_drains += 1` |
| 745 | F16 | `run_v2` | `for rec in range(1, n_records + 1):` |
| 747 | F16 | `run_v2` | `t_sub = step_idx * dt_macro` |
| 748 | F16 | `run_v2` | `step_idx += 1` |
| 751 | F16 | `run_v2` | `j_now = int(math.floor(t_sub + 1e-9))` |
| 765 | F16 | `run_v2` | `if bp.probiotic_interval_d > 0.0 and t_sub + 1e-12 >= next_probiotic:` |
| 771 | F16 | `run_v2` | `next_probiotic += bp.probiotic_interval_d` |
| 775 | F16 | `run_v2` | `exces = max(0.0, bp.probiotic_cfu_ml - bp.probiotic_ref_cfu)` |
| 776 | F16 | `run_v2` | `bp.probiotic_cfu_ml = bp.probiotic_ref_cfu + exces * 0.5 ** ( dt_macro / max(1e-9, bp.probiotic_half_life_d))` |
| 780 | F16 | `run_v2` | `span = math.log10(max(bp.probiotic_full_cfu_ml, 10.0 * bp.probiotic_ref_cfu) / max(1.0, bp.probiotic_ref_cfu))` |
| 782 | F16 | `run_v2` | `fish.probiotic_eff = min(1.0, max(0.0, math.log10( max(bp.probiotic_cfu_ml, 1.0) / max(1.0, bp.probiotic_ref_cfu)) / span))` |
| 787 | F17 | `run_v2` | `fish.ration_imposee_g_d = None if r_jour is None else 1000.0 * max(0.0, r_jour)` |
| 788 | F19 | `run_v2` | `fish.morts_imposees_d = None if morts_imposees_j is None else ( max(0.0, _du_jour(morts_imposees_j, t_sub) or 0.0))` |
| 792 | F17 | `run_v2` | `load = fex.tan_load_gN_m3_d * advice["carbon_scale"]` |
| 803 | F18 | `run_v2` | `net_o2 = float(bio.rhs(y)[S.O2] + env.rhs(y, _kla_eff_d(y))[S.O2] + ex_vec[S.O2])` |
| 806 | F18 | `run_v2` | `dt_safe = 0.5 * o2_now / (-net_o2)` |
| 807 | F18 | `run_v2` | `n_sub = int(min(96, max(1, math.ceil(dt_macro / max(dt_safe, 1e-9)))))` |
| 808 | F18 | `run_v2` | `dt_sub = dt_macro / n_sub` |
| 815 | F19 | `fallback` | `dydt = (bio.nu_T @ rb) + (env.nu_T @ re) + eff_ex` |
| 819 | F19 | `fallback` | `if u > 0.0 and u * dtt > yy[i]:` |
| 820 | F19 | `fallback` | `alpha = min(alpha, yy[i] / (u * dtt))` |
| 821 | F19 | `fallback` | `alpha = max(0.0, min(1.0, alpha))` |
| 822 | F19 | `fallback` | `eflux = bio.external_flux(rb) + env.external_flux(re)` |
| 823 | F19 | `fallback` | `aer_acc += COMP @ (alpha * dtt * eflux * volume_m3)` |
| 824 | F19 | `fallback` | `clip_acc += COMP @ (alpha * dtt * (ex_vec - eff_ex) * volume_m3)` |
| 825 | F19 | `fallback` | `alk_dose_eq += alpha * dtt * float(rb[idx_alk_dose]) * volume_m3` |
| 826 | F19 | `fallback` | `carb_dose_g += alpha * dtt * (float(rb[idx_carb_dose]) + float(rb[idx_carb_dose_xs])) * volume_m3` |
| 828 | F19 | `fallback` | `kwh_aer += _aeration_kw(yy) * alpha * dtt * 24.0` |
| 829 | F19 | `fallback` | `return np.maximum(yy + alpha * dtt * dydt, 0.0), alpha` |
| 833 | F20 | `run_v2` | `y = _with_env(y, t_sub + _sub * dt_sub)` |
| 840 | F20 | `run_v2` | `bio.set_fish_tan_load(fex.tan_load_gN_m3_d * advice["carbon_scale"])` |
| 844 | F20 | `run_v2` | `nan_count += 1` |
| 847 | F20 | `run_v2` | `dt_eff = dt_sub * solver.last_frac` |
| 849 | F20 | `run_v2` | `water_used_m3 += ep.evap_rate_d * volume_m3 * dt_eff` |
| 853 | F20 | `run_v2` | `tan_load_acc += fex.tan_load_gN_m3_d * advice["carbon_scale"] * dt_eff` |
| 854 | F20 | `run_v2` | `pools_acc += (fex.fish_body + fex.solids) * dt_eff` |
| 855 | F20 | `run_v2` | `ext_acc += fex.feed_ext * dt_eff` |
| 856 | F20 | `run_v2` | `closure_acc += fex.closure * dt_eff` |
| 862 | F21 | `run_v2` | `t_next = step_idx * dt_macro` |
| 863 | F21 | `run_v2` | `if not continu_carbone and not rejeu_carbone and t_next + 1e-12 >= next_carbon:` |
| 867 | F21 | `run_v2` | `dvec, cod = bio.carbon_pulse( y, tan_mesure * advice["carbon_scale"], 1.0)` |
| 873 | F26 | `run_v2` | `y = y + dvec` |
| 874 | F26 | `run_v2` | `ext_acc += COMP @ (dvec * volume_m3)` |
| 875 | F21 | `run_v2` | `carb_pulse_g += cod * volume_m3` |
| 877 | F21 | `run_v2` | `action_log.append({ "t_d": t_next, "kind": "carbon", "amount_gCOD": cod * volume_m3, "source": src.key, "amount_product_g": cod * volume_m3 / src.g_cod_per_g, "mode": carbon_mode, "tan_mg_l": tan_mesure, })` |
| 883 | F21 | `run_v2` | `next_carbon += pas_carbone_d` |
| 885 | F22 | `run_v2` | `if purge_tss_cible is not None and t_next + 1e-12 >= next_purge:` |
| 891 | F22 | `run_v2` | `ext_acc += d_el` |
| 892 | F22 | `run_v2` | `water_used_m3 += v_w` |
| 893 | F22 | `run_v2` | `purged_water_m3 += v_w` |
| 894 | F22 | `run_v2` | `purged_ms_kg += p_ms` |
| 895 | F22 | `run_v2` | `n_purges += 1` |
| 897 | F22 | `run_v2` | `next_purge += purge_interval_d` |
| 899 | F22 | `run_v2` | `if exchange_no3_cible is not None and t_next + 1e-12 >= next_exch:` |
| 902 | F22 | `run_v2` | `ext_acc += d_el` |
| 903 | F22 | `run_v2` | `water_used_m3 += v_w` |
| 904 | F22 | `run_v2` | `exchanged_water_m3 += v_w` |
| 905 | F22 | `run_v2` | `n_exch += 1` |
| 907 | F22 | `run_v2` | `next_exch += exchange_interval_d` |
| 909 | F22 | `run_v2` | `if drain_enabled and t_next + 1e-12 >= next_drain:` |
| 916 | F22 | `run_v2` | `ext_acc += d_el` |
| 917 | F22 | `run_v2` | `water_used_m3 += v_w` |
| 918 | F22 | `run_v2` | `drained_ms_kg += d_ms` |
| 919 | F22 | `run_v2` | `n_drains += 1` |
| 921 | F22 | `run_v2` | `next_drain += sludge_interval_d` |
| 924 | F23 | `run_v2` | `cl_target = salt_no2_cible_ratio * float(y[S.NO2])` |
| 925 | F23 | `run_v2` | `cl_now = float(y[S.CL]) if float(y[S.CL]) > 0.0 else 0.55 * max(0.0, float(y[S.SAL]))` |
| 927 | F23 | `run_v2` | `d_cl = cl_target - cl_now` |
| 928 | F23 | `run_v2` | `d_nacl_g_m3 = d_cl * (1.0 + _MOLAR_NA_OVER_CL)` |
| 931 | F23 | `run_v2` | `y[S.CL] = cl_now + d_cl` |
| 932 | F23 | `run_v2` | `y[S.SAL] = float(y[S.SAL]) + d_nacl_g_m3` |
| 933 | F23 | `run_v2` | `nacl_kg = d_nacl_g_m3 * volume_m3 / 1000.0` |
| 934 | F23 | `run_v2` | `salt_added_kg += nacl_kg` |
| 938 | F24 | `run_v2` | `d_po4 = max(0.0, po4_dose_target - float(y[S.PO4]))` |
| 942 | F24 | `run_v2` | `y = y + dvec_p` |
| 943 | F24 | `run_v2` | `ext_acc += COMP @ (dvec_p * volume_m3)` |
| 944 | F24 | `run_v2` | `dp_g = d_po4 * volume_m3` |
| 945 | F24 | `run_v2` | `po4_added_gP += dp_g` |
| 949 | F25 | `run_v2` | `alk_now = _CACO3_PAR_EQ * alk_titree(float(y[S.ALK]), float(y[S.PO4]))` |
| 951 | F25 | `run_v2` | `eq_m3 = (alk_min_cible + alk_dose_pas - alk_now) / _CACO3_PAR_EQ` |
| 954 | F25 | `run_v2` | `dvec_a[S.DIC] = eq_m3 * bp.C_per_eq` |
| 955 | F25 | `run_v2` | `y = y + dvec_a` |
| 956 | F25 | `run_v2` | `ext_acc += COMP @ (dvec_a * volume_m3)` |
| 957 | F25 | `run_v2` | `alk_dose_eq += eq_m3 * volume_m3` |
| 958 | F25 | `run_v2` | `alk_note_eq += eq_m3 * volume_m3` |
| 959 | F25 | `run_v2` | `action_log.append({"t_d": t_next, "kind": "bicarbonate", "mode": "alk_min", "amount_kg": eq_m3 * volume_m3 * kg_tampon_par_eq})` |
| 963 | F25 | `run_v2` | `if t_next >= prochain_jour_alk - 1e-9:` |
| 964 | F25 | `run_v2` | `prochain_jour_alk += 1.0` |
| 965 | F25 | `run_v2` | `kg_ph = (alk_dose_eq - alk_note_eq) * kg_tampon_par_eq` |
| 972 | F26 | `run_v2` | `org_ms = conv_org * sum( max(0.0, float(y[int(s)])) for s in (S.XH, S.XS, S.XALG, S.XEPS) )` |
| 976 | F26 | `run_v2` | `d_cod = (floc_seed_target - org_ms) / max(1e-9, conv_org)` |
| 979 | F26 | `run_v2` | `y = y + dvec` |
| 980 | F26 | `run_v2` | `ext_acc += COMP @ (dvec * volume_m3)` |
| 981 | F26 | `run_v2` | `floc_added_ms_kg += (floc_seed_target - org_ms) * volume_m3 / 1000.0` |
| 982 | F26 | `run_v2` | `n_floc_added += 1` |
| 983 | F26 | `run_v2` | `action_log.append({ "t_d": t_next, "kind": "floc_seed", "amount_ms": (floc_seed_target - org_ms) * volume_m3 / 1000.0, "floc_ms_before": org_ms, })` |
| 991 | F28 | `run_v2` | `water_change = COMP @ ((y - y0) * volume_m3)` |
| 992 | F27 | `run_v2` | `res_vec = water_change + pools_acc + closure_acc - aer_acc - ext_acc + clip_acc` |
| 993 | F27 | `run_v2` | `floor = np.maximum(np.maximum(np.abs(inv0), np.abs(aer_acc) + np.abs(ext_acc)), 1.0)` |
| 994 | F27 | `run_v2` | `drift_max = np.maximum(drift_max, np.abs(res_vec) / floor)` |
| 999 | F27 | `run_v2` | `carb_rec = carb_dose_g - carb_rec0` |
| 1001 | F27 | `run_v2` | `action_log.append({ "t_d": rec * record_d, "kind": "carbon", "amount_gCOD": carb_rec, "source": src.key, "amount_product_g": carb_rec / src.g_cod_per_g, })` |
| 1006 | F28 | `run_v2` | `ts.append(rec * record_d)` |
| 1020 | F28 | `run_v2` | `ph_arr = np.array([ speciate_newton(yk[S.ALK], yk[S.DIC], yk[S.TEMP], sal_ppt=yk[S.SAL] * 1e-3, po4_gP_m3=yk[S.PO4], borate=True).ph for yk in y_arr ])` |
| 1025 | F28 | `run_v2` | `water_change = COMP @ ((y - y0) * volume_m3)` |
| 1026 | F28 | `run_v2` | `final_res = water_change + pools_acc + closure_acc - aer_acc - ext_acc + clip_acc` |
| 1030 | F29 | `run_v2` | `bio_kg = fish.N * fish.W / 1000.0` |
| 1031 | F29 | `run_v2` | `gain_kg = (fish.N * fish.W - fish.N0 * fish.W0) / 1000.0` |
| 1032 | F29 | `run_v2` | `dead_kg = fish.dead_g / 1000.0` |
| 1033 | F29 | `run_v2` | `bio_gain_kg = gain_kg + dead_kg` |
| 1034 | F29 | `run_v2` | `feed_kg = fish.feed_eaten_g / 1000.0` |
| 1035 | F29 | `run_v2` | `ration_kg = fish.feed_ration_g / 1000.0` |
| 1049 | F30 | `run_v2` | `ge_kj = 23.6 * cp_p + 39.5 * fat_p + 17.2 * carb_p` |
| 1050 | F30 | `run_v2` | `de_calc_kj = (23.6 * fp.ADC_P_pellet * cp_p + 39.5 * fp.ADC_Fat_pellet * fat_p + 17.2 * fp.ADC_Carb_pellet * carb_p)` |
| 1053 | F30 | `run_v2` | `starch_p = fp.starch_frac_nfe * carb_p` |
| 1054 | F30 | `run_v2` | `ne_kj = (fp.ne_cp * fp.ADC_P_pellet * cp_p + fp.ne_fat * fp.ADC_Fat_pellet * fat_p + fp.ne_starch * fp.ADC_Starch * starch_p + fp.ne_nsp * fp.ADC_NSP * (carb_p - starch_p))` |
| 1061 | F30 | `run_v2` | `dp_de = 1000.0 * fish.cp_last * adc_p_eff / max(1e-9, de_eff)` |
| 1062 | F30 | `run_v2` | `ed_inc_fin = fp.ed_inc_const if fp.ed_inc_const > 0.0 else fp.a_ED + 2.0 * fp.b_ED * fish.W` |
| 1063 | F30 | `run_v2` | `ed_gain_kj = 23.6 * fp.PD_fish + 39.5 * fp.PL_fish` |
| 1064 | F31 | `run_v2` | `fish_stats = { "n_fish": fish.N, "w_mean_g": fish.W, "biomass_kg": bio_kg, "survival_pct": 100.0 * fish.N / fish.N0, "feed_kg": feed_kg, "feed_nominal_kg": ration_kg, "grazed_ms_kg": fish.grazed_ms_g / 1000.0, "de_pellet_mj": fish.de_pellet_kj / 1000.0, "de_floc_mj": fish.de_floc_kj / 1000.0, "dead_kg": dead_kg, "fcr_bio": feed_kg / bio_gain_kg if bio_gain_kg > 1e-9 else float("nan"), "fcr_eaten": feed_kg / gain_kg if gain_kg > 1e-9 else float("nan"),` |
| 1105 | F32 | `run_v2` | `inputs: dict[str, float \| str] = { "smel_g": max(0.0, carb_dose_g + carb_pulse_g), "carbon_product_g": max(0.0, carb_dose_g + carb_pulse_g) / src.g_cod_per_g, "carbon_source": src.key, "alk_eq": max(0.0, alk_dose_eq), "kwh_aer": kwh_aer, "water_m3": water_used_m3, "purged_water_m3": purged_water_m3, "exchanged_water_m3": exchanged_water_m3, "purged_ms_kg": purged_ms_kg, "drained_ms_kg": drained_ms_kg, "salt_added_kg": salt_added_kg, "po4_added_gP": po4_added_gP,` |
| 1123 | F32 | `run_v2` | `inputs[f"feed_kg::{name}"] = g / 1000.0` |
| 1125 | F32 | `run_v2` | `inputs[f"feed_eaten_kg::{name}"] = g / 1000.0` |
| 1126 | F32 | `run_v2` | `return RunResult( t=np.asarray(ts, dtype=float), y=y_arr, ph=ph_arr, w_mean_ts=np.asarray(w_ts, dtype=float) if w_ts is not None else None, min_y=min_y, nan_count=nan_count, drift_max={e: float(drift_max[i]) for i, e in enumerate(ELEMENTS)}, final_residual={e: float(final_res[i]) for i, e in enumerate(ELEMENTS)}, solver_stats=dict(solver.stats), fish_stats=fish_stats, diagnostic=diag, n_purges=n_purges,` |
