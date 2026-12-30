## `biology.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 138 | C2 | `(module)` | `tau_dose: float = 1.0 / 24.0` |
| 150 | C2 | `(module)` | `conv_COD_VSS: float = 1.0 / 1.42` |
| 157 | C1 | `pression_altitude_kpa` | `return 101.325 * (1.0 - 2.25577e-5 * float(altitude_m)) ** 5.25588` |
| 166 | C3 | `carbon_ratio_assimilation_totale` | `return 1.0 / (p.Y_H_mel * ((1.0 - p.f_EPS) * n_xh + p.f_EPS * n_eps))` |
| 170 | C4 | `_monod` | `return c / (k + c) if c > 0.0 else 0.0` |
| 188 | C5 | `__init__` | `ph_opt = 0.5 * (p.pH_lo_nit + p.pH_hi_nit)` |
| 189 | C5 | `__init__` | `self._norm_ph = 1.0 / (1.0 + 10.0 ** (p.pH_lo_nit - ph_opt) + 10.0 ** (ph_opt - p.pH_hi_nit))` |
| 196 | C6 | `__init__` | `specs: list[tuple[str, CompiledReaction]] = [ ("het_growth_ss", compile_reaction( "het_growth_ss", {S.SS: -1.0 / p.Y_H, S.XH: 1.0 - p.f_EPS, S.XEPS: p.f_EPS}, closes_bio, (S.SS, S.TAN, S.O2, S.PO4, S.ALK))), ("het_growth_mel", compile_reaction( "het_growth_mel", {S.SMEL: -1.0 / p.Y_H_mel, S.XH: 1.0 - p.f_EPS, S.XEPS: p.f_EPS}, closes_bio, (S.SMEL, S.TAN, S.O2, S.PO4, S.ALK))), ("het_decay_min", compile_reaction( "het_decay_min", {S.XH: -1.0}, closes_bio, (S.XH, S.O2))), ("het_decay_xs", compile_reaction( "het_decay_xs", {S.XH: -1.0, S.XS: 1.0}, closes_bio, (S.XH,))), ("het_decay_xi", compile_r` |
| 283 | C7 | `set_fish_tan_load` | `self._tan_load_macro = max(0.0, float(tan_load_gN_m3_d))` |
| 288 | C8 | `carbon_pulse` | `o2 = max(0.0, float(y[S.O2]))` |
| 289 | C32 | `carbon_pulse` | `f_o2_c = min(1.0, max(0.0, (o2 - p.DO_min_carbone) / p.ramp_o2_carbone)) if p.DO_min_carbone > 0.0 else 1.0` |
| 290 | C8 | `carbon_pulse` | `cod = p.carbon_ratio * max(0.0, float(tan_load_gN_m3_d)) * interval_d * f_o2_c` |
| 305 | C9 | `rates` | `tan = max(0.0, v[S.TAN])` |
| 306 | C9 | `rates` | `no2 = max(0.0, v[S.NO2])` |
| 307 | C9 | `rates` | `no3 = max(0.0, v[S.NO3])` |
| 308 | C9 | `rates` | `o2 = max(0.0, v[S.O2])` |
| 309 | C9 | `rates` | `alk = max(0.0, v[S.ALK])` |
| 310 | C9 | `rates` | `dic = max(0.0, v[S.DIC])` |
| 311 | C9 | `rates` | `ss = max(0.0, v[S.SS])` |
| 312 | C9 | `rates` | `smel = max(0.0, v[S.SMEL])` |
| 313 | C9 | `rates` | `xh = max(0.0, v[S.XH])` |
| 314 | C9 | `rates` | `xs = max(0.0, v[S.XS])` |
| 315 | C9 | `rates` | `xeps = max(0.0, v[S.XEPS])` |
| 316 | C9 | `rates` | `xalg = max(0.0, v[S.XALG])` |
| 317 | C9 | `rates` | `xaob = max(0.0, v[S.XAOB])` |
| 318 | C9 | `rates` | `xnob = max(0.0, v[S.XNOB])` |
| 319 | C9 | `rates` | `n2 = max(0.0, v[S.N2])` |
| 320 | C9 | `rates` | `urea = max(0.0, v[S.UREA])` |
| 321 | C9 | `rates` | `po4 = max(0.0, v[S.PO4])` |
| 322 | C9 | `rates` | `sal_ppt = max(0.0, v[S.SAL]) * 1e-3` |
| 323 | C9 | `rates` | `depth = max(0.05, v[S.DEPTH])` |
| 325 | C9 | `rates` | `par = max(0.0, v[S.PAR])` |
| 329 | C10 | `rates` | `f_nh3 = 1.0 / (1.0 + 10.0 ** (pka_nh4(tc, sal_ppt) - ph))` |
| 330 | C10 | `rates` | `fa = tan * f_nh3` |
| 331 | C10 | `rates` | `fna = no2 / (1.0 + (10.0 ** (-pka_hno2(tc, sal_ppt))) * (10.0 ** ph))` |
| 338 | C11 | `rates` | `v_t = ((tc - p.T_min_bact) / (p.T_opt_bact - p.T_min_bact) if tc < p.T_opt_bact else (p.T_max_bact - tc) / (p.T_max_bact - p.T_opt_bact))` |
| 340 | C11 | `rates` | `ft_h = (v_t ** p.b_T_bact) * math.exp(p.b_T_bact * (1.0 - v_t))` |
| 342 | C12 | `rates` | `f_prob = 1.0 + p.k_probiotic * math.log10(p.probiotic_cfu_ml / max(1.0, p.probiotic_ref_cfu))` |
| 345 | C12 | `rates` | `f_prob_nit = (1.0 + p.k_probiotic_nit * math.log10(p.probiotic_cfu_ml / max(1.0, p.probiotic_ref_cfu)) if p.probiotic_cfu_ml > p.probiotic_ref_cfu else 1.0)` |
| 348 | C13 | `rates` | `den_s = p.K_S + ss + smel` |
| 349 | C13 | `rates` | `lim_h = (ft_h * f_prob * p.mu_max_H * _monod(tan, p.K_NH4_H) * _monod(o2, p.K_O2_H) * _monod(po4, p.K_PO4_het) * xh)` |
| 351 | C13 | `rates` | `r_het_ss = lim_h * (ss / den_s) if (ss > 0.0 and alk > 0.0) else 0.0` |
| 352 | C13 | `rates` | `r_het_mel = lim_h * (smel / den_s) if (smel > 0.0 and alk > 0.0) else 0.0` |
| 353 | C14 | `rates` | `r_het_dec = ft_h * p.b_H * xh` |
| 354 | C14 | `rates` | `f_ox = min(1.0, o2 / p.ramp_o2_dmin)` |
| 355 | C14 | `rates` | `r_het_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_het_dec * f_ox if xh > 0.0 else 0.0` |
| 356 | C14 | `rates` | `r_het_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_het_dec if xh > 0.0 else 0.0` |
| 357 | C14 | `rates` | `r_het_dxi = p.f_XI * r_het_dec if xh > 0.0 else 0.0` |
| 358 | C14 | `rates` | `r_eps_dmin = ft_h * p.b_EPS * xeps * f_ox if xeps > 0.0 else 0.0` |
| 359 | C15 | `rates` | `r_hyd = ft_h * p.k_H * (xs / (p.K_X * xh + xs)) * xh if (xs > 0.0 and xh > 0.0) else 0.0` |
| 360 | C16 | `rates` | `xf = max(0.0, v[S.XF])` |
| 361 | C16 | `rates` | `r_hyd_xf = (ft_h * p.k_H_XF * (xf / (p.K_X * xh + xf)) * xh * _monod(tan, p.K_NH4_H) * _monod(po4, p.K_PO4_het) if (xf > 0.0 and xh > 0.0 and tan > 0.0 and po4 > 0.0 and alk > 0.0) else 0.0)` |
| 364 | C17 | `rates` | `r_urea = ft_h * p.k_urea * urea if urea > 0.0 else 0.0` |
| 365 | C18 | `rates` | `r_denit = (ft_h * p.q_den * _monod(no3, p.K_NO3) * (p.K_O2_den / (p.K_O2_den + o2)) * _monod(ss, p.K_S) * _monod(po4, p.K_PO4_het) * xh) if (no3 > 0.0 and xh > 0.0 and ss > 0.0) else 0.0` |
| 369 | C19 | `rates` | `ft_n = p.theta_nit ** (tc - p.T_ref_nit)` |
| 370 | C19 | `rates` | `ft_n_nob = p.theta_nit_NOB ** (tc - p.T_ref_nit)` |
| 371 | C19 | `rates` | `f_nit_hi = (1.0 if tc <= p.T_opt_nit_hi else (max(0.0, (p.T_max_nit - tc) / (p.T_max_nit - p.T_opt_nit_hi)) ** 2))` |
| 373 | C19 | `rates` | `f_alg_hi = (1.0 if tc <= p.T_opt_alg_hi else (max(0.0, (p.T_max_alg - tc) / (p.T_max_alg - p.T_opt_alg_hi)) ** 2))` |
| 375 | C20 | `rates` | `f_ph_nit = min(1.0, (1.0 / (1.0 + 10.0 ** (p.pH_lo_nit - ph) + 10.0 ** (ph - p.pH_hi_nit))) / self._norm_ph)` |
| 376 | C21 | `rates` | `r_aob = (p.mu_max_AOB * f_prob_nit * ft_n * f_nit_hi * f_ph_nit / (1.0 + (fa / p.K_I_FA_AOB) ** p.n_hill_fa) * _monod(tan, p.K_NH4_AOB) * _monod(o2, p.K_O2_AOB) * _monod(alk, p.K_ALK) * _monod(po4, p.K_PO4_nit) * xaob) if (tan > 0.0 and o2 > 0.0 and xaob > 0.0 and po4 > 0.0 and alk > 0.0 and dic > 0.0 and f_nit_hi > 0.0) else 0.0` |
| 379 | C22 | `rates` | `r_nob = (p.mu_max_NOB * f_prob_nit * ft_n_nob * f_nit_hi * f_ph_nit / ((1.0 + fa / p.K_I_FA_NOB) * (1.0 + fna / p.K_I_FNA)) * _monod(no2, p.K_NO2_NOB) * _monod(o2, p.K_O2_NOB) * _monod(po4, p.K_PO4_nit) * xnob) if (no2 > 0.0 and o2 > 0.0 and xnob > 0.0 and po4 > 0.0 and dic > 0.0 and f_nit_hi > 0.0) else 0.0` |
| 383 | C23 | `rates` | `r_aob_dec = ft_n * p.b_AOB * xaob` |
| 384 | C23 | `rates` | `r_aob_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_aob_dec * f_ox if xaob > 0.0 else 0.0` |
| 385 | C23 | `rates` | `r_aob_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_aob_dec if xaob > 0.0 else 0.0` |
| 386 | C23 | `rates` | `r_aob_dxi = p.f_XI * r_aob_dec if xaob > 0.0 else 0.0` |
| 387 | C23 | `rates` | `r_nob_dec = ft_n_nob * p.b_NOB * xnob` |
| 388 | C23 | `rates` | `r_nob_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_nob_dec * f_ox if xnob > 0.0 else 0.0` |
| 389 | C23 | `rates` | `r_nob_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_nob_dec if xnob > 0.0 else 0.0` |
| 390 | C23 | `rates` | `r_nob_dxi = p.f_XI * r_nob_dec if xnob > 0.0 else 0.0` |
| 393 | C24 | `rates` | `n_tot = tan + no3` |
| 395 | C24 | `rates` | `tau = (p.k_light_bg + p.k_light_tss * tss) * depth` |
| 396 | C24 | `rates` | `par_eff = par * (-math.expm1(-tau) / tau) if tau > 1e-6 else par` |
| 397 | C24 | `rates` | `mu_alg = (p.mu_max_ALG * f_alg_hi * _monod(n_tot, p.K_N_ALG) * _monod(carb.co2_free_gC_m3, p.K_CO2_ALG) * _monod(par_eff, p.K_I_ALG) * (p.Q_10_ALG ** ((tc - 20.0) / 10.0)) * _monod(po4, p.K_PO4_alg) * xalg)` |
| 400 | C24 | `rates` | `r_alg_nh4 = mu_alg * (tan / n_tot) if (tan > 0.0 and alk > 0.0) else 0.0` |
| 401 | C24 | `rates` | `r_alg_no3 = mu_alg * (no3 / n_tot) if no3 > 0.0 else 0.0` |
| 404 | C25 | `rates` | `r_alg_dmin = (1.0 - p.f_lysis_XS) * p.b_ALG * xalg * f_ox if xalg > 0.0 else 0.0` |
| 405 | C25 | `rates` | `r_alg_dxs = p.f_lysis_XS * p.b_ALG * xalg if xalg > 0.0 else 0.0` |
| 408 | C26 | `rates` | `aer_mult = max(0.0, v[S.AER_MULT])` |
| 409 | C26 | `rates` | `kla_boost = 1.0 + p.kla_boost_max * max(0.0, 1.0 - o2 / p.DO_cible) if p.DO_cible > 0.0 else 1.0` |
| 410 | C26 | `rates` | `alpha_eff = p.alpha_aer * math.exp(-p.alpha_tss_k * tss)` |
| 411 | C26 | `rates` | `kla = 24.0 * p.k_La_20 * (p.theta_aer ** (tc - 20.0)) * alpha_eff * kla_boost * aer_mult` |
| 414 | C27 | `rates` | `r_otr = kla * max(0.0, o2_sat - o2)` |
| 415 | C27 | `rates` | `r_o2_deg = kla * max(0.0, o2 - o2_sat) if o2 > 0.0 else 0.0` |
| 418 | C28 | `rates` | `kla_co2 = p.f_CO2_O2 * kla` |
| 419 | C28 | `rates` | `r_co2_str = kla_co2 * max(0.0, carb.co2_free_gC_m3 - co2_sat) if dic > 0.0 else 0.0` |
| 420 | C28 | `rates` | `r_co2_abs = kla_co2 * max(0.0, co2_sat - carb.co2_free_gC_m3)` |
| 423 | C29 | `rates` | `r_n2_deg = p.f_N2_O2 * kla * max(0.0, n2 - n2_sat) if n2 > 0.0 else 0.0` |
| 424 | C30 | `rates` | `r_nh3_vol = ((p.k_NH3_20 / depth) * (p.theta_NH3 ** (tc - 20.0)) * fa if (tan > 0.0 and alk > 0.0) else 0.0)` |
| 427 | C31 | `rates` | `r_alk_dose = max(0.0, p.pH_cible - ph) * p.gain_alk_ph / p.tau_dose` |
| 428 | C32 | `rates` | `f_o2_c = min(1.0, max(0.0, (o2 - p.DO_min_carbone) / p.ramp_o2_carbone)) if p.DO_min_carbone > 0.0 else 1.0` |
| 429 | C32 | `rates` | `r_carb_dose = p.carbon_ratio * self._tan_load_macro * f_o2_c` |
| 433 | C32 | `rates` | `r_carb_dose_xs = r_carb_dose * self._route_xs` |
| 434 | C32 | `rates` | `r_carb_dose *= 1.0 - self._route_xs` |
