# Lignes de calcul du code, une par une

Annexe de `REFERENTIEL_FORMULES.md`. Ce fichier est **écrit par `outils/lignes_calcul.py`**, qui lit le code sans le lancer.

- 1296 instructions de calcul dans 29 fichiers du moteur.
- 1296 sont rattachées à une formule du référentiel, 0 ne le sont pas encore et portent « à documenter ».
- Est comptée comme instruction de calcul toute instruction qui fait une opération (+, −, ×, ÷, puissance) ou appelle `min`, `max`, `sum`, `abs`, `round` ou `math`. Un `math.isfinite` qui vérifie un nombre, un « + » entre deux textes et un assemblage de listes n'en sont pas.
- Une instruction écrite sur plusieurs lignes compte pour une, au numéro de sa première ligne.

| Fichier | Instructions de calcul | Sans formule |
|---|---|---|
| [`advisor.py`](#advisorpy) | 65 | 0 |
| [`aliments.py`](#alimentspy) | 6 | 0 |
| [`biology.py`](#biologypy) | 93 | 0 |
| [`calage.py`](#calagepy) | 43 | 0 |
| [`calculatrices.py`](#calculatricespy) | 18 | 0 |
| [`calib.py`](#calibpy) | 19 | 0 |
| [`catalogue.py`](#cataloguepy) | 5 | 0 |
| [`chemistry.py`](#chemistrypy) | 109 | 0 |
| [`comparaison.py`](#comparaisonpy) | 12 | 0 |
| [`croissance.py`](#croissancepy) | 3 | 0 |
| [`eaux.py`](#eauxpy) | 22 | 0 |
| [`economics.py`](#economicspy) | 25 | 0 |
| [`engine.py`](#enginepy) | 245 | 0 |
| [`env.py`](#envpy) | 55 | 0 |
| [`etudes.py`](#etudespy) | 13 | 0 |
| [`ferme.py`](#fermepy) | 88 | 0 |
| [`fiches.py`](#fichespy) | 4 | 0 |
| [`fish.py`](#fishpy) | 272 | 0 |
| [`limites.py`](#limitespy) | 1 | 0 |
| [`resultats.py`](#resultatspy) | 6 | 0 |
| [`scenario.py`](#scenariopy) | 12 | 0 |
| [`scenarios_exemples.py`](#scenarios_exemplespy) | 1 | 0 |
| [`simulations.py`](#simulationspy) | 23 | 0 |
| [`solver.py`](#solverpy) | 28 | 0 |
| [`sondes.py`](#sondespy) | 11 | 0 |
| [`states.py`](#statespy) | 13 | 0 |
| [`strategie.py`](#strategiepy) | 60 | 0 |
| [`systemes.py`](#systemespy) | 27 | 0 |
| [`terrain.py`](#terrainpy) | 17 | 0 |

## `advisor.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 18 | H1 | `(module)` | `_CO2_C_TO_MG_L = MOLAR_MASS_CO2 / MOLAR_MASS_C # ~3.664 g CO2 / g C` |
| 145 | H2 | `step_advice` | `o2 = max(0.0, v[S.O2])` |
| 146 | H2 | `step_advice` | `no2 = max(0.0, v[S.NO2])` |
| 147 | H2 | `step_advice` | `po4 = max(0.0, v[S.PO4])` |
| 148 | H2 | `step_advice` | `alk = max(0.0, v[S.ALK])` |
| 149 | H2 | `step_advice` | `h2s_tot = max(0.0, v[S.H2S])` |
| 151 | H2 | `step_advice` | `sal = max(0.0, v[S.SAL]) * 1e-3` |
| 154 | H2 | `step_advice` | `uia = max(0.0, v[S.TAN]) / (1.0 + 10.0 ** (pka_nh4(tc, sal) - carb.ph))` |
| 155 | H2 | `step_advice` | `h2s_free = h2s_tot / (1.0 + 10.0 ** (carb.ph - pka_h2s(tc, sal)))` |
| 156 | H2 | `step_advice` | `co2_mg_l = max(0.0, carb.co2_free_gC_m3) * _CO2_C_TO_MG_L` |
| 159 | H2 | `step_advice` | `self.min_o2 = min(self.min_o2, o2)` |
| 160 | H2 | `step_advice` | `self.max_uia = max(self.max_uia, uia)` |
| 161 | H2 | `step_advice` | `self.max_no2 = max(self.max_no2, no2)` |
| 162 | H2 | `step_advice` | `self.max_h2s = max(self.max_h2s, h2s_tot)` |
| 163 | H2 | `step_advice` | `self.max_h2s_free = max(self.max_h2s_free, h2s_free)` |
| 164 | H2 | `step_advice` | `self.min_po4 = min(self.min_po4, po4)` |
| 166 | H2 | `step_advice` | `self.min_alk = min(self.min_alk, alk_titree(alk, po4))` |
| 167 | H2 | `step_advice` | `self.max_co2_mg_l = max(self.max_co2_mg_l, co2_mg_l)` |
| 168 | H2 | `step_advice` | `self.max_tss = max(self.max_tss, tss)` |
| 169 | H2 | `step_advice` | `self.min_ph = min(self.min_ph, carb.ph)` |
| 170 | H2 | `step_advice` | `self.max_ph = max(self.max_ph, carb.ph)` |
| 171 | H2 | `step_advice` | `self.min_temp = min(self.min_temp, tc)` |
| 172 | H2 | `step_advice` | `self.max_temp = max(self.max_temp, tc)` |
| 175 | H2 | `step_advice` | `self.outage_steps += 1` |
| 179 | H2 | `step_advice` | `cl_eff = v[S.CL] if v[S.CL] > 0.0 else 0.55 * max(0.0, v[S.SAL])` |
| 180 | H2 | `step_advice` | `self.min_cl_no2_ratio = min(self.min_cl_no2_ratio, cl_eff / no2)` |
| 182 | H2 | `step_advice` | `org_cod = max(0.0, float(y[S.XH] + y[S.XALG] + y[S.XEPS] + y[S.XS]))` |
| 184 | H2 | `step_advice` | `self.max_alg_share = max(self.max_alg_share, max(0.0, v[S.XALG]) / org_cod)` |
| 190 | H2 | `step_advice` | `bio_kg_m3 = (fish.N * fish.W) / (1000.0 * max(1e-9, volume))` |
| 199 | H3 | `step_advice` | `half = max(1e-9, 0.5 * cfg.o2_hypoxia)` |
| 200 | H3 | `step_advice` | `stress_cut = min(stress_cut, max(0.0, (o2 - half) / half))` |
| 202 | H3 | `step_advice` | `stress_cut = min(stress_cut, max(cfg.uia_cut_floor, 1.0 - (uia - cfg.uia_alert) / cfg.uia_cut_slope))` |
| 204 | H3 | `step_advice` | `stress_cut = min(stress_cut, max(0.3, 1.0 - (no2 - cfg.no2_cut_thresh) / 10.0))` |
| 206 | H3 | `step_advice` | `stress_cut = min(stress_cut, 0.3)` |
| 207 | H3 | `step_advice` | `if tss > (mes_max := max(cfg.tss_gill_alert, 1.2 * cfg.tss_cible)):` |
| 208 | H3 | `step_advice` | `stress_cut = min(stress_cut, max(0.5, 1.0 - (tss - mes_max) / 300.0))` |
| 210 | H3 | `step_advice` | `floc_rich = (y[S.XH] + y[S.XALG] + y[S.XEPS]) * self.bio_p.conv_COD_VSS` |
| 214 | H3 | `step_advice` | `nominal = max(cfg.feed_frac_min, cfg.feed_frac_base - bonus_graz)` |
| 215 | H3 | `step_advice` | `feed_frac = nominal * stress_cut` |
| 221 | H4 | `step_advice` | `debut = cfg.carbon_tss_cutoff * max(1.0, cfg.tss_cible)` |
| 222 | H4 | `step_advice` | `fin = max(debut + 1.0, mes_max)` |
| 228 | H4 | `step_advice` | `carbon_scale = (fin - tss) / (fin - debut)` |
| 231 | H5 | `step_advice` | `ff_boost = cfg.ff_boost * min(1.0, bio_kg_m3 / cfg.bio_ref_kg_m3)` |
| 232 | H5 | `step_advice` | `do_cible = cfg.target_do + ff_boost` |
| 234 | H5 | `step_advice` | `do_cible = max(do_cible, cfg.target_do + cfg.do_margin_ff)` |
| 241 | H6 | `_track_limits` | `dens_lim = (bio_kg_m3 / max(1e-6, fish.p.DENS_50)) ** fish.p.DENS_n` |
| 243 | H6 | `_track_limits` | `self.limit_counts["do"] += 1` |
| 245 | H6 | `_track_limits` | `self.limit_counts["uia"] += 1` |
| 247 | H6 | `_track_limits` | `self.limit_counts["density"] += 1` |
| 251 | H6 | `_track_limits` | `self.limit_counts[lim] += 1` |
| 255 | H6 | `_track_limits` | `self.limit_counts["protein" if dw_p <= dw_e else "energy"] += 1` |
| 263 | H7 | `summarize` | `n_tot = sum(self.limit_counts.values())` |
| 264 | H7 | `summarize` | `tot = max(1, n_tot)` |
| 265 | H7 | `summarize` | `shares = {k: 100.0 * v / tot for k, v in self.limit_counts.items()}` |
| 266 | H7 | `summarize` | `dom = max(shares, key=shares.get) if n_tot > 0 else "indéterminé"` |
| 289 | H7 | `summarize` | `recs.append(f"Alcalinité titrée basse ({self.min_alk:.2f} meq/L = {50.04 * self.min_alk:.0f} mg CaCO3/L < {cfg.alk_min_alert:.1f}) : tamponner au NaHCO3/CaCO3.")` |
| 292 | H7 | `summarize` | `elif np.isfinite(self.min_ph) and (self.max_ph - self.min_ph) > cfg.ph_swing_alert:` |
| 293 | H7 | `summarize` | `recs.append(f"Amplitude pH élevée ({self.max_ph - self.min_ph:.2f} unités) : renforcer KH et surveiller bloom algal.")` |
| 304 | H7 | `summarize` | `recs.append(f"Dominance algale ({100*self.max_alg_share:.0f}% du floc) : risque chute O2 nocturne, ombrager ou ajuster C:N.")` |
| 306 | H7 | `summarize` | `depth_fin = max(0.05, float(final_y[S.DEPTH]))` |
| 308 | H7 | `summarize` | `bed_cod_m2 = float(final_y[S.XSED]) * depth_fin` |
| 309 | H7 | `summarize` | `bed_ms_m2 = (conv_org * float(final_y[S.XSED]) + float(final_y[S.XSED_MIN])) * depth_fin` |
| 316 | H7 | `summarize` | `recs.append( f"Envasement total élevé ({bed_ms_m2:.0f} > {cfg.bed_load_ms_alert:.0f} g MS/m2, " f"dont minéral {float(final_y[S.XSED_MIN]) * depth_fin:.0f} g/m2) : " "activer sludge_target_ms_gMS_m2." )` |
| 328 | H7 | `summarize` | `if cp_p > 0.0 and cp_f + 1.0 < cp_p:` |
| 333 | H7 | `summarize` | `elif cp_p > 0.0 and cp_f > cp_p + 3.0:` |

## `aliments.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 82 | P1 | `_egal` | `return abs(float(x) - float(y)) < 1e-9` |
| 89 | P1 | `egal` | `return (x is None and y is None) or ( x is not None and y is not None and abs(float(x) - float(y)) < 1e-4)` |
| 103 | P2 | `energie_digestible` | `return 23.6 * 0.88 * a["cp"] + 39.5 * 0.90 * a["fat"] + 17.2 * 0.73 * nfe` |
| 121 | P3 | `controler` | `total = sum(float(a[k]) for k in COMPOSANTS)` |
| 122 | P3 | `controler` | `if total > 1.0 + 1e-9:` |
| 123 | P3 | `controler` | `out.append(f"{nom} : protéine, lipides, cendres, fibres et humidité dépassent " f"100 % ({100 * total:.0f} %)")` |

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

## `calage.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 102 | K5 | `conversion_imhoff` | `r = (paires["tss"] / paires["imhoff"]).astype(float)` |
| 103 | K5 | `conversion_imhoff` | `cv = float(r.std(ddof=1) / r.mean()) if r.mean() > 0 else float("inf")` |
| 132 | K6 | `donnees_bassin` | `df = df.assign(j=[(j - debut).days for j in df["jour"]])` |
| 134 | K6 | `donnees_bassin` | `duree = int(df["j"].max()) + 1` |
| 161 | K6 | `donnees_bassin` | `o["tss"] = float(r["imhoff"]) * imhoff["rapport"]` |
| 162 | K6 | `donnees_bassin` | `imhoff["jours_convertis"] += 1` |
| 165 | K6 | `donnees_bassin` | `return { "bassin": bassin, "mise_en_eau": debut.isoformat(), "duree_d": max(duree, 2), "volume_m3": info.get("volume_m3"), "w0_g": w0, "n_poissons": _poissons_vivants(bassin, info.get("n_poissons"), path), "aliment_kg_j": aliment, "temp_c": temp, "observations": obs, "jours_aliment": sum(1 for a in aliment if a == a), "actions": actions, "imhoff": imhoff, }` |
| 182 | K6 | `_poissons_vivants` | `perte = float(((b or {}).get("fiche") or {}).get("pertes_depart_pct") or 0.0) / 100.0` |
| 183 | K6 | `_poissons_vivants` | `return float(round(float(n) * (1.0 - perte))) if perte > 0.0 else float(n)` |
| 198 | K6 | `proposition` | `jours = int(max((o["t_d"] for o in obs), default=0))` |
| 199 | K6 | `proposition` | `criteres = [ {"cle": "pesees", "libelle": "Pesées", "a": sum(1 for o in obs if "w_mean_g" in o and o["t_d"] > 0), "faut": s["pesees"]}, {"cle": "azote", "libelle": "Mesures TAN ou nitrite", "a": sum(1 for o in obs if "tan" in o or "no2" in o), "faut": s["azote"]}, {"cle": "jours", "libelle": "Jours suivis", "a": jours, "faut": s["jours"]}, {"cle": "aliment", "libelle": "Jours avec l'aliment noté", "a": aliment, "faut": math.ceil(s["part_aliment"] * max(duree, 1))}, ]` |
| 270 | K9 | `_serie_jour` | `ppd = max(1, int(round(1.0 / float(res.t[1] - res.t[0]))))` |
| 273 | K7 | `_serie_jour` | `i = min(len(res.t) - 1, int(round(j * ppd)))` |
| 287 | K7 | `_serie_jour` | `out.append(n if cle == "n_fish" else n * w / 1000.0)` |
| 317 | K8 | `caler` | `total = 2 + max_eval * len(blocs) + 2 * len(blocs)` |
| 321 | K8 | `avance` | `fait[0] += 1` |
| 322 | K8 | `avance` | `rapport(min(0.99, fait[0] / total), msg)` |
| 350 | K8 | `caler` | `largeur = hi - lo` |
| 351 | K8 | `caler` | `etapes.append({ "bloc": nom, "ignore": False, "n_eval": int(out["n_eval"]), "n_obs": sum(len(o) - 1 for o in obs_b), "rmse_avant": out.get("rmse_x0") or {}, "rmse_apres": out.get("rmse_fit") or {}, "params": [{"cle": c, "avant": float(a), "apres": v, "bas": float(l), "haut": float(h), "a_la_borne": bool(min(v - l, h - v) < 0.02 * w)} for c, a, v, l, h, w in zip(cles, x0, x_fit, lo, hi, largeur)], })` |
| 359 | K8 | `caler` | `rapport(min(0.99, (total - 1) / total), "Simulation avec les valeurs calées")` |
| 362 | K8 | `caler` | `resultat = { "bassin": donnees.get("bassin"), "empreinte": empreinte(donnees), "duree_d": donnees["duree_d"], "n_mesures": sum(len(o) - 1 for o in obs), "jours_aliment": donnees.get("jours_aliment", 0), "actions_rejouees": sorted(donnees.get("actions") or {}), "etapes": etapes, "valeurs": valeurs, "rmse_avant": rmse_avant, "rmse_apres": _rmse(res1, cfg1, obs), "observations": obs, "courbes_avant": courbes_avant, "courbes_apres": _courbes(res1, cfg1, obs, donnees["duree_d"]), }` |
| 387 | K8 | `retrouves` | `ecart = (valeurs[cle] - vrai) / (hi - lo)` |
| 388 | K21 | `retrouves` | `out.append({"cle": cle, "vrai": float(vrai), "cale": float(valeurs[cle]), "ecart_plage": float(ecart), "retrouve": abs(ecart) <= tolerance})` |
| 424 | K9 | `jumeau` | `ppd = max(1, int(round(1.0 / float(res.t[1] - res.t[0]))))` |
| 430 | K9 | `bruite` | `return max(0.0, v + rng.normal(0.0, a + r * abs(v)))` |
| 432 | K9 | `jumeau` | `ration = np.asarray(res.ration_ts, dtype=float) / 1000.0` |
| 435 | K9 | `jumeau` | `i = j * ppd` |
| 436 | K9 | `jumeau` | `jour = j % 7` |
| 438 | K9 | `jumeau` | `ligne["aliment"] = round(float(ration[min(len(ration) - 1, i + ppd)] - ration[i]) * (1.0 + erreur_aliment) * (1.0 + (rng.normal(0, 0.02) if bruit else 0.0)), 1)` |
| 441 | K9 | `jumeau` | `ligne["temp"] = round(bruite("temp", float(res.y[i, int(S.TEMP)])), 1)` |
| 442 | K9 | `jumeau` | `ligne["o2"] = round(bruite("o2", float(res.y[i, int(S.O2)])), 1)` |
| 443 | K9 | `jumeau` | `ligne["ph"] = round(bruite("ph", float(res.ph[i])), 2)` |
| 445 | K9 | `jumeau` | `ligne["tan"] = round(bruite("tan", float(res.y[i, int(S.TAN)])), 2)` |
| 446 | K9 | `jumeau` | `ligne["no2"] = round(bruite("no2", float(res.y[i, int(S.NO2)])), 2)` |
| 448 | K9 | `jumeau` | `ligne["no3"] = round(bruite("no3", float(res.y[i, int(S.NO3)])), 0)` |
| 449 | K9 | `jumeau` | `ligne["po4"] = round(bruite("po4", float(res.y[i, int(S.PO4)])), 2)` |
| 451 | K9 | `jumeau` | `alk = 50.04 * alk_titree(float(res.y[i, int(S.ALK)]), float(res.y[i, int(S.PO4)]))` |
| 452 | K9 | `jumeau` | `ligne["alk"] = round(bruite("alk", alk), 0)` |
| 455 | K9 | `jumeau` | `ligne["tss"] = round(bruite("tss", float(tss)), -1)` |
| 456 | K9 | `jumeau` | `if j % int(pr["pesee_j"]) == 0:` |
| 457 | K9 | `jumeau` | `ligne["poids_moyen"] = round(bruite("poids_moyen", float(res.w_mean_ts[i])), 1)` |
| 480 | K9 | `enregistrer_jumeau` | `terrain.enregistrer(bassin, debut + timedelta(days=int(ligne["j"])), vals, par=par, source="jumeau", remarque=(f"Expérience jumelle — valeurs cachées : {vrais}" if ligne["j"] == 0 else ""), path=path)` |
| 494 | K10 | `borne_relative` | `return (valeur - lo) / (hi - lo) if hi > lo else math.nan` |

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

## `catalogue.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 62 | P4 | `_plage_exploratoire` | `return val - 5.0, val + 5.0, "exploratoire ±5 °C (non validée)"` |
| 64 | P4 | `_plage_exploratoire` | `return val - 0.5, val + 0.5, "exploratoire ±0,5 pH (non validée)"` |
| 67 | P4 | `_plage_exploratoire` | `lo, hi = val * 0.5, val * 1.5` |
| 69 | P4 | `_plage_exploratoire` | `hi = min(hi, 1.0)` |
| 749 | P5 | `entrees` | `y0 = run_v2(duration_d=1.0 / 24.0, record_min=60.0, n_fish=0).y[0]` |

## `chemistry.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 14 | A1 | `(module)` | `_LN10: float = math.log(10.0)` |
| 38 | A13 | `seawater_density_kg_L` | `s = max(0.0, float(sal_ppt))` |
| 39 | A2 | `seawater_density_kg_L` | `rho0 = (999.842594 + 6.793952e-2 * t - 9.095290e-3 * t**2 + 1.001685e-4 * t**3 - 1.120083e-6 * t**4 + 6.536332e-9 * t**5)` |
| 42 | A2 | `seawater_density_kg_L` | `return rho0 * 1e-3` |
| 43 | A2 | `seawater_density_kg_L` | `a = 8.24493e-1 - 4.0899e-3 * t + 7.6438e-5 * t**2 - 8.2467e-7 * t**3 + 5.3875e-9 * t**4` |
| 44 | A2 | `seawater_density_kg_L` | `b = -5.72466e-3 + 1.0227e-4 * t - 1.6546e-6 * t**2` |
| 46 | A2 | `seawater_density_kg_L` | `return (rho0 + a * s + b * (s ** 1.5) + c * (s * s)) * 1e-3` |
| 52 | A5 | `carbonate_k` | `tk = float(t_c) + 273.15` |
| 53 | A13 | `carbonate_k` | `s = max(0.0, float(sal_ppt))` |
| 54 | A3 | `carbonate_k` | `pk1 = 3404.71 / tk + 0.032786 * tk - 14.8435` |
| 55 | A3 | `carbonate_k` | `pk2 = 2902.39 / tk + 0.02379 * tk - 6.4980` |
| 56 | A3 | `carbonate_k` | `pkw = 4470.99 / tk - 6.0875 + 0.01706 * tk` |
| 58 | A5 | `carbonate_k` | `r = math.sqrt(s)` |
| 59 | A4 | `carbonate_k` | `ln_tk = math.log(tk)` |
| 60 | A3 | `carbonate_k` | `pk1 += (13.4051 * r + 0.03185 * s - 5.218e-5 * s * s + (-531.095 * r - 5.7789 * s) / tk - 2.0663 * r * ln_tk)` |
| 62 | A3 | `carbonate_k` | `pk2 += (21.5724 * r + 0.1212 * s - 3.714e-4 * s * s + (-798.292 * r - 18.951 * s) / tk - 3.403 * r * ln_tk)` |
| 64 | A3 | `carbonate_k` | `dln = (-5.977 + 118.67 / tk + 1.0495 * ln_tk) * r - 0.01615 * s` |
| 65 | A3 | `carbonate_k` | `pkw -= dln / _LN10` |
| 66 | A3 | `carbonate_k` | `return 10.0 ** (-pk1), 10.0 ** (-pk2), 10.0 ** (-pkw)` |
| 72 | A5 | `phosphate_k` | `tk = float(t_c) + 273.15` |
| 73 | A13 | `phosphate_k` | `s = max(0.0, float(sal_ppt))` |
| 74 | A5 | `phosphate_k` | `r = math.sqrt(s)` |
| 75 | A4 | `phosphate_k` | `ln_tk = math.log(tk)` |
| 76 | A4 | `phosphate_k` | `k1p = math.exp(-4576.752 / tk + 115.525 - 18.453 * ln_tk + (-106.736 / tk + 0.69171) * r + (-0.65643 / tk - 0.01844) * s)` |
| 78 | A4 | `phosphate_k` | `k2p = math.exp(-8814.715 / tk + 172.0883 - 27.927 * ln_tk + (-160.340 / tk + 1.3566) * r + (0.37335 / tk - 0.05778) * s)` |
| 80 | A4 | `phosphate_k` | `k3p = math.exp(-3070.75 / tk - 18.141 + (17.27039 / tk + 2.81197) * r + (-44.99486 / tk - 0.09984) * s)` |
| 88 | A5 | `borate_kb` | `tk = float(t_c) + 273.15` |
| 89 | A13 | `borate_kb` | `s = max(0.0, float(sal_ppt))` |
| 90 | A5 | `borate_kb` | `r = math.sqrt(s)` |
| 91 | A5 | `borate_kb` | `ln_kb = ((-8966.9 - 2890.53 * r - 77.942 * s + 1.728 * s * r - 0.0996 * s * s) / tk + 148.0248 + 137.1942 * r + 1.62142 * s + (-24.4344 - 25.085 * r - 0.2474 * s) * math.log(tk) + 0.053105 * r * tk)` |
| 94 | A5 | `borate_kb` | `return math.exp(ln_kb)` |
| 106 | A6 | `_solve_newton_core` | `alk = alk_eq_m3 * 1e-3` |
| 107 | A6 | `_solve_newton_core` | `dic = dic_gC_m3 / (MOLAR_MASS_C * 1000.0)` |
| 110 | A6 | `_solve_newton_core` | `po4_mol = po4_gP_m3 / MOLAR_MASS_P * 1e-3 if po4_gP_m3 > 0.0 else 0.0` |
| 113 | A6 | `_solve_newton_core` | `ap, bp, cp = kp1, kp1 * kp2, kp1 * kp2 * kp3` |
| 119 | A6 | `_solve_newton_core` | `tb = _BORON_MOL_KG_35 * (sal_ppt / 35.0) * rho` |
| 126 | A7 | `_solve_newton_core` | `k12 = k1 * k2` |
| 128 | A8 | `_solve_newton_core` | `h = math.exp(-_LN10 * ph)` |
| 129 | A7 | `_solve_newton_core` | `h2 = h * h` |
| 130 | A7 | `_solve_newton_core` | `den = h2 + k1 * h + k12` |
| 131 | A7 | `_solve_newton_core` | `f = dic * (k1 * h + 2.0 * k12) / den + kw / h - h - alk` |
| 132 | A7 | `_solve_newton_core` | `df_dh_neg = dic * (k1 * h2 + 4.0 * k12 * h + k1 * k12) / (den * den) + kw / h2 + 1.0` |
| 135 | A7 | `_solve_newton_core` | `h3 = h2 * h` |
| 136 | A7 | `_solve_newton_core` | `den_p = h3 + ap * h2 + bp * h + cp` |
| 137 | A7 | `_solve_newton_core` | `f += po4_mol * (ap * h2 + 2.0 * bp * h + 3.0 * cp) / den_p` |
| 138 | A7 | `_solve_newton_core` | `df_dh_neg += po4_mol * (ap * h2 * h2 + 4.0 * bp * h3 + (9.0 * cp + ap * bp) * h2 + 4.0 * ap * cp * h + bp * cp) / (den_p * den_p)` |
| 141 | A7 | `_solve_newton_core` | `hk = h + kb` |
| 142 | A7 | `_solve_newton_core` | `f += tb * kb / hk` |
| 143 | A7 | `_solve_newton_core` | `df_dh_neg += tb * kb / (hk * hk)` |
| 145 | A7 | `_solve_newton_core` | `df_dph = _LN10 * h * df_dh_neg` |
| 147 | A7 | `_solve_newton_core` | `if df_dph > 0.0 and abs(f) / df_dph < 1e-13:` |
| 154 | A7 | `_solve_newton_core` | `cand = ph - f / df_dph if df_dph > 1e-30 else 0.5 * (lo + hi)` |
| 156 | A7 | `_solve_newton_core` | `if abs(cand - ph) < 1e-12:` |
| 161 | A7 | `_solve_newton_core` | `ph = 0.5 * (lo + hi)` |
| 162 | A7 | `_solve_newton_core` | `if hi - lo < 1e-12:` |
| 168 | A8 | `_solve_newton_core` | `h = math.exp(-_LN10 * ph)` |
| 169 | A8 | `_solve_newton_core` | `den = 1.0 + k1 / h + k12 / (h * h)` |
| 170 | A8 | `_solve_newton_core` | `co2_mol_l = dic / den` |
| 171 | A8 | `_solve_newton_core` | `return Carbonate( ph=ph, co2_free_gC_m3=co2_mol_l * 1000.0 * MOLAR_MASS_C, hco3_mol_m3=dic * (k1 / h) / den * 1000.0, co3_mol_m3=dic * (k12 / (h * h)) / den * 1000.0, )` |
| 201 | A9 | `speciate_newton` | `alk = max(0.0, float(alk_eq_m3))` |
| 202 | A9 | `speciate_newton` | `dic = max(0.0, float(dic_gC_m3))` |
| 204 | A9 | `speciate_newton` | `sal = max(0.0, float(sal_ppt))` |
| 205 | A9 | `speciate_newton` | `po4 = max(0.0, float(po4_gP_m3))` |
| 226 | A9 | `dic_depuis_alcalinite` | `alk = max(0.0, float(alk_eq_m3))` |
| 227 | A9 | `dic_depuis_alcalinite` | `po4 = max(0.0, float(po4_gP_m3))` |
| 229 | A8b | `dic_depuis_alcalinite` | `return C_PAR_EQ_BICARBONATE * max(0.0, alk - po4 / MOLAR_MASS_P)` |
| 230 | A11 | `dic_depuis_alcalinite` | `t, sal = float(t_c), max(0.0, float(sal_ppt))` |
| 231 | A11 | `dic_depuis_alcalinite` | `h = 10.0 ** (-float(ph))` |
| 233 | A11 | `dic_depuis_alcalinite` | `reste = alk * 1e-3 - kw / h + h # alcalinité portée par les carbonates` |
| 236 | A8b | `dic_depuis_alcalinite` | `a, b, c = kp1, kp1 * kp2, kp1 * kp2 * kp3` |
| 237 | A8b | `dic_depuis_alcalinite` | `reste -= (po4 / MOLAR_MASS_P * 1e-3 * (a * h * h + 2.0 * b * h + 3.0 * c) / (h ** 3 + a * h * h + b * h + c))` |
| 240 | A12 | `dic_depuis_alcalinite` | `tb = _BORON_MOL_KG_35 * (sal / 35.0) * seawater_density_kg_L(t, sal)` |
| 242 | A12 | `dic_depuis_alcalinite` | `reste -= tb * kb / (h + kb)` |
| 243 | A8b | `dic_depuis_alcalinite` | `dic = reste * (h * h + k1 * h + k1 * k2) / (k1 * h + 2.0 * k1 * k2)` |
| 244 | A8b | `dic_depuis_alcalinite` | `return max(0.0, dic) * MOLAR_MASS_C * 1000.0` |
| 253 | A10 | `alk_titree` | `return float(alk_model_eq_m3) - max(0.0, float(po4_gP_m3)) / MOLAR_MASS_P` |
| 258 | A10 | `alk_modele` | `return float(alk_titree_eq_m3) + max(0.0, float(po4_gP_m3)) / MOLAR_MASS_P` |
| 263 | A11 | `pka_nh4` | `pka = 0.09018 + 2729.92 / (t_c + 273.15)` |
| 264 | A17 | `pka_nh4` | `s = max(0.0, sal_ppt)` |
| 267 | A11 | `pka_nh4` | `ionic = 19.9273 * s / (1000.0 - 1.005109 * s)` |
| 268 | A11 | `pka_nh4` | `return pka + (0.1552 - 0.0003142 * t_c) * ionic` |
| 273 | A12 | `pka_hno2` | `pka = 2300.0 / ((t_c + 273.15) * _LN10)` |
| 274 | A17 | `pka_hno2` | `s = max(0.0, sal_ppt)` |
| 275 | A12 | `pka_hno2` | `return pka - 0.27 * (s / 35.0) if s > 0.0 else pka` |
| 281 | A13 | `pka_h2s` | `s = max(0.0, float(sal_ppt))` |
| 282 | A13 | `pka_h2s` | `return 7.04 - 0.012 * (float(t_c) - 25.0) - 0.15 * (s / 35.0)` |
| 286 | A14 | `_pwv_atm` | `return math.exp(11.8571 - 3840.70 / tk - 216961.0 / (tk * tk))` |
| 292 | A17 | `o2_sat_bk` | `tk = t_c + 273.15` |
| 293 | A15 | `o2_sat_bk` | `ln_c0 = (-139.34411 + 1.575701e5 / tk - 6.642308e7 / tk**2 + 1.243800e10 / tk**3 - 8.621949e11 / tk**4)` |
| 295 | A17 | `o2_sat_bk` | `s = max(0.0, sal_ppt)` |
| 296 | A15 | `o2_sat_bk` | `ln_fs = -s * (0.017674 - 10.754 / tk + 2140.7 / tk**2)` |
| 298 | A16 | `o2_sat_bk` | `p_atm = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)` |
| 299 | A15 | `o2_sat_bk` | `theta = 0.000975 - 1.426e-5 * t_c + 6.436e-8 * t_c**2` |
| 300 | A15 | `o2_sat_bk` | `f_p = ((p_atm - p_wv) / (1.0 - p_wv)) * ((1.0 - theta * p_atm) / (1.0 - theta))` |
| 301 | A15 | `o2_sat_bk` | `return math.exp(ln_c0 + ln_fs) * f_p` |
| 308 | A17 | `co2_sat_weiss` | `tk = t_c + 273.15` |
| 309 | A16 | `co2_sat_weiss` | `t100 = tk / 100.0` |
| 310 | A17 | `co2_sat_weiss` | `s = max(0.0, sal_ppt)` |
| 311 | A16 | `co2_sat_weiss` | `ln_k0 = (-58.0931 + 90.5069 / t100 + 22.2940 * math.log(t100) + s * (0.027766 - 0.025888 * t100 + 0.0050578 * t100**2))` |
| 314 | A16 | `co2_sat_weiss` | `p_atm = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)` |
| 315 | A16 | `co2_sat_weiss` | `p_co2_atm = (co2_ppm * 1e-6) * (p_atm - p_wv)` |
| 316 | A16 | `co2_sat_weiss` | `return math.exp(ln_k0) * p_co2_atm * 1000.0 * MOLAR_MASS_C` |
| 322 | A17 | `n2_sat_he` | `tk = t_c + 273.15` |
| 323 | A17 | `n2_sat_he` | `ts = math.log((298.15 - t_c) / tk)` |
| 324 | A17 | `n2_sat_he` | `s = max(0.0, sal_ppt)` |
| 325 | A17 | `n2_sat_he` | `ln_c = (6.42931 + 2.92704 * ts + 4.32531 * ts**2 + 4.69149 * ts**3 + s * (-7.44129e-3 - 8.02566e-3 * ts - 1.46775e-2 * ts**2))` |
| 328 | A17 | `n2_sat_he` | `p = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)` |
| 329 | A17 | `n2_sat_he` | `f_p = (p - p_wv) / (1.0 - p_wv)` |
| 331 | A17 | `n2_sat_he` | `return math.exp(ln_c) * rho * (MOLAR_MASS_N2 / 1000.0) * f_p` |

## `comparaison.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 110 | K15 | `indicateurs` | `return { "w_final": _f(s.get("w_mean_g")), "biomasse": _f(s.get("biomass_kg")), "fcr_dist": _f(s.get("fcr_nominal")), "fcr": _f(s.get("fcr_eaten")), "survie": _f(s.get("survival_pct")), # Distribué (ration), pas mangé ; anciens résultats sans ce total : l'aliment mangé. "aliment": _f(s.get("feed_nominal_kg", s.get("feed_kg"))), "marge": _f(eco.get("net_margin")), "cout_kg": _f(eco.get("cost_per_kg_fish")), "kwh_kg": _f(eco.get("kwh_per_kg_fish")), "o2_min": _min(frame, "o2"), "nh3_max": _max(frame, "nh3"),` |
| 150 | K15 | `tableau_indicateurs` | `ligne[f"écart {nom} (%)"] = (100.0 * (v - ref) / abs(ref) if math.isfinite(v) and math.isfinite(ref) and abs(ref) > 1e-12 else float("nan"))` |
| 170 | K15 | `meilleur` | `vals = [(round(ind.get(cle, float("nan")), chiffres), nom) for nom, ind in resultats]` |
| 174 | K15 | `meilleur` | `best = max(v for v, _ in vals) if sens > 0 else min(v for v, _ in vals)` |
| 178 | K15 | `meilleur` | `ecart = min(abs(best - v) for v, n in vals if n != gagnants[0])` |
| 179 | K15 | `meilleur` | `if ecart > ECART_MIN_PCT / 100.0 * max(abs(v) for v, _ in vals):` |
| 288 | K16 | `_composition_lisible` | `parts.append(f"{lib} {v * facteur:.3g}{' ' + u if u else ''}")` |
| 403 | K16 | `moyenne_journaliere` | `g = pd.DataFrame({"j": np.floor(t + 1e-9), "y": y}).groupby("j")["y"].agg(["mean", "size"])` |
| 406 | K16 | `moyenne_journaliere` | `g = g[g["size"] >= 0.5 * g["size"].median()]` |
| 407 | K16 | `moyenne_journaliere` | `return g.index.to_numpy() + 0.5, g["mean"].to_numpy()` |
| 418 | K16 | `spec_superposee` | `pas = max(1, len(t) // points_max)` |
| 419 | K16 | `spec_superposee` | `data = [[round(float(a), 4), None if not math.isfinite(b) else round(float(b), 6)] for a, b in zip(t[::pas], y[::pas])]` |

## `croissance.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 248 | N21 | `valeur_scenario` | `return (etudes.valeur_base(params, "racine.n_fish") / etudes.valeur_base(params, "racine.volume_m3"))` |
| 260 | N21 | `controler` | `elif not (math.isfinite(x) and v.bas - 1e-9 <= x <= v.haut + 1e-9):` |
| 279 | N21 | `changements` | `out["racine.n_fish"] = float(round(x * etudes.valeur_base(params, "racine.volume_m3")))` |

## `eaux.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 33 | W1 | `(module)` | `N_PAR_NH4 = 14.007 / 18.039` |
| 34 | W1 | `(module)` | `N_PAR_NO2 = 14.007 / 46.005` |
| 35 | W1 | `(module)` | `N_PAR_NO3 = 14.007 / 62.004` |
| 36 | W1 | `(module)` | `P_PAR_PO4 = MOLAR_MASS_P / 94.971` |
| 37 | W1 | `(module)` | `S_PAR_SO4 = 32.065 / 96.06` |
| 41 | W2 | `(module)` | `UNITES_ALCALINITE: dict[str, float] = { "mg CaCO₃/L": 1.0, "°f (degré français)": 10.0, "meq/L": MG_CACO3_PAR_EQ, "mg HCO₃/L (bicarbonate)": MG_CACO3_PAR_EQ / 61.017}` |
| 46 | W3 | `(module)` | `_CATIONS = {"calcium": 40.078 / 2, "magnesium": 24.305 / 2, "sodium": 22.990, "potassium": 39.098}` |
| 47 | W3 | `(module)` | `_ANIONS = {"alcalinite": MG_CACO3_PAR_EQ, "chlorure": 35.453, "sulfate": 96.06 / 2, "nitrate": 62.004}` |
| 152 | W11 | `controler` | `if cl is not None and sel is not None and cl > 1000.0 * sel:` |
| 160 | W4 | `alcalinite_mg_caco3` | `return None if valeur is None else round(float(valeur) * UNITES_ALCALINITE[unite], 2)` |
| 168 | W5 | `balance_ionique` | `cations, anions = (sum((v[k] or 0.0) / masse for k, masse in ions.items()) for ions in (_CATIONS, _ANIONS))` |
| 184 | W6 | `avertissements` | `if bilan is not None and sum(bilan) > 0.0:` |
| 186 | W6 | `avertissements` | `ecart = 100.0 * (cations - anions) / (cations + anions)` |
| 187 | W6 | `avertissements` | `faux = (abs(cations - anions) > ECART_IONIQUE_MEQ if anions < 3.0 else abs(ecart) > ECART_IONIQUE_PCT)` |
| 190 | W6 | `avertissements` | `out.append(f"Le bulletin n'est pas équilibré : {_texte(round(cations, 1))} meq/L de " f"charges positives contre {_texte(round(anions, 1))} de négatives (écart " f"{_texte(round(abs(ecart), 1))} %). Vérifiez les unités et la saisie.")` |
| 202 | W7 | `completer` | `v["nitrate"] = float(nitrate_mg_n_l) / N_PAR_NO3` |
| 209 | W8 | `controler_nitrate_vise` | `if x is None or vise_mg_n_l is None or x * N_PAR_NO3 <= float(vise_mg_n_l):` |
| 211 | W8 | `controler_nitrate_vise` | `return (f"L'eau « {(eau or {}).get('nom')} » contient déjà {_texte(round(x * N_PAR_NO3, 1))} mg " f"N/L de nitrate : la renouveler ne peut pas descendre à {_texte(float(vise_mg_n_l))}. " "Montez le « NO₃ cible » ou décochez l'échange d'eau.")` |
| 229 | W9 | `vers_moteur` | `out[etat] = float(v[cle]) * facteur` |
| 231 | W9 | `vers_moteur` | `out["CL"] = CL_PAR_SEL * out["SAL"]` |
| 232 | W10 | `vers_moteur` | `po4, sal_ppt = out.get("PO4", 0.0), out.get("SAL", 0.0) / 1000.0` |
| 233 | W10 | `vers_moteur` | `titree = (ALCALINITE_SUPPOSEE / 50.0 if v["alcalinite"] is None # 2 éq/m³, comme le moteur else v["alcalinite"] / MG_CACO3_PAR_EQ)` |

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

## `env.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 66 | D1 | `(module)` | `conv_COD_VSS: float = 1.0 / 1.42` |
| 138 | D2 | `rates` | `depth = max(0.05, v[S.DEPTH])` |
| 140 | D2 | `rates` | `o2 = max(0.0, v[S.O2])` |
| 141 | D2 | `rates` | `no3 = max(0.0, v[S.NO3])` |
| 142 | D2 | `rates` | `alk = max(0.0, v[S.ALK])` |
| 143 | D2 | `rates` | `dic = max(0.0, v[S.DIC])` |
| 144 | D2 | `rates` | `xs = max(0.0, v[S.XS])` |
| 145 | D2 | `rates` | `xh = max(0.0, v[S.XH])` |
| 146 | D2 | `rates` | `xalg = max(0.0, v[S.XALG])` |
| 147 | D2 | `rates` | `xi = max(0.0, v[S.XI])` |
| 148 | D2 | `rates` | `xmin = max(0.0, v[S.XMIN])` |
| 149 | D2 | `rates` | `xsed = max(0.0, v[S.XSED])` |
| 150 | D2 | `rates` | `xsed_min = max(0.0, v[S.XSED_MIN])` |
| 151 | D2 | `rates` | `so4 = max(0.0, v[S.SO4])` |
| 152 | D2 | `rates` | `h2s = max(0.0, v[S.H2S])` |
| 153 | D2 | `rates` | `sal_ppt = max(0.0, v[S.SAL]) * 1e-3` |
| 157 | D2 | `rates` | `alpha_eff = p.alpha_aer * math.exp(-p.alpha_tss_k * tss)` |
| 158 | D2 | `rates` | `kla_h = p.k_La_20 * (p.theta_aer ** (tc - 20.0)) * alpha_eff * max(0.0, v[S.AER_MULT])` |
| 159 | D2 | `rates` | `kla_d = 24.0 * kla_h` |
| 161 | D2 | `rates` | `kla_d = max(0.0, kla_effective_d)` |
| 162 | D2 | `rates` | `kla_h = kla_d / 24.0` |
| 167 | D3 | `rates` | `dens_boost = 1.0 + p.beta_min * (xmin / max(1e-6, tss)) if tss > 0.0 else 1.0` |
| 168 | D3 | `rates` | `v_eff = p.v_settle_m_d * dens_boost` |
| 170 | D3 | `rates` | `r_set_xs = (v_eff / depth) * xs` |
| 172 | D3 | `rates` | `r_set_min = (p.r_settle_min * v_eff / depth) * xmin` |
| 174 | D4 | `rates` | `fac_res = p.k_resusp * (kla_h / p.k_La_crit - 1.0)` |
| 175 | D4 | `rates` | `r_res_xs = fac_res * xsed` |
| 176 | D4 | `rates` | `r_res_min = fac_res * xsed_min` |
| 178 | D5 | `rates` | `ft_s = p.theta_sed ** (tc - p.T_ref_sed)` |
| 180 | D5 | `rates` | `load_sed = xsed * depth` |
| 181 | D5 | `rates` | `f_aer = min(1.0, p.L_aer_gCOD_m2 / load_sed) if (p.L_aer_gCOD_m2 > 0.0 and load_sed > 0.0) else 1.0` |
| 182 | D5 | `rates` | `xsed_aer = xsed * f_aer` |
| 183 | D5 | `rates` | `xsed_anox = max(0.0, xsed - xsed_aer)` |
| 185 | D5 | `rates` | `r_sod = p.k_sed_min * ft_s * (o2 / (p.K_O2_sed + o2)) * xsed_aer` |
| 186 | D5 | `rates` | `anox_pool = xsed_anox + xsed_aer * (p.K_O2_sed / (p.K_O2_sed + o2))` |
| 188 | D6 | `rates` | `r_sden = p.f_sed_denit * p.k_sed_denit * ft_s * (no3 / (p.K_NO3_sed + no3)) * anox_pool` |
| 190 | D8 | `rates` | `f_no3_blk = p.K_NO3_sed / (p.K_NO3_sed + no3)` |
| 191 | D7 | `rates` | `r_sferm = p.k_sed_ferm * ft_s * f_no3_blk * anox_pool` |
| 193 | D8 | `rates` | `f_no3_blk = p.K_NO3_sed / (p.K_NO3_sed + no3)` |
| 194 | D8 | `rates` | `r_so4 = (32.065 / 64.0) * p.k_sed_so4 * ft_s * f_no3_blk * (so4 / (p.K_SO4_sed + so4)) * anox_pool` |
| 198 | D9 | `rates` | `r_h2s_ox = p.k_h2s_ox * (o2 / (p.K_O2_h2s + o2)) * h2s` |
| 200 | D9 | `rates` | `f_h2s = 1.0 / (1.0 + 10.0 ** (ph - pka_h2s(tc, sal_ppt)))` |
| 201 | D9 | `rates` | `r_h2s_vol = p.f_H2S_O2 * kla_d * f_h2s * h2s` |
| 207 | D10 | `rates` | `cap = p.k_clar_d * p.eta_trap` |
| 208 | D10 | `rates` | `r_th, r_ts, r_ta, r_ti = cap * xh, cap * xs, cap * xalg, cap * xi` |
| 209 | D10 | `rates` | `r_tm = cap * xmin if p.xmin_on else 0.0` |
| 210 | D10 | `rates` | `cxh, cxs, cxa, cxi, cxm = (max(0.0, v[s]) for s in (S.CXH, S.CXS, S.CXALG, S.CXI, S.CXMIN))` |
| 211 | D10 | `rates` | `r_rh, r_rs, r_ra, r_ri, r_rm = p.k_ras_d * cxh, p.k_ras_d * cxs, p.k_ras_d * cxa, p.k_ras_d * cxi, p.k_ras_d * cxm` |
| 213 | D10 | `rates` | `r_cden = p.q_clar_den * (no3 / (p.K_NO3_clar + no3)) * (cxs / (p.K_S_clar + cxs)) * cxh` |
| 214 | D10 | `rates` | `r_ch_xs = (1.0 - p.f_XI_clar) * p.b_clar * cxh` |
| 215 | D10 | `rates` | `r_ch_xi = p.f_XI_clar * p.b_clar * cxh` |
| 216 | D10 | `rates` | `r_ca_xs = (1.0 - p.f_XI_clar) * p.b_clar * cxa` |
| 217 | D10 | `rates` | `r_ca_xi = p.f_XI_clar * p.b_clar * cxa if v[S.PO4] > 0.0 else 0.0` |
| 219 | D11 | `rates` | `ev = max(0.0, p.evap_rate_d)` |
| 220 | D11 | `rates` | `r_ev = ( ev * p.makeup_sal, ev * p.makeup_cl, ev * p.makeup_alk, ev * p.makeup_no3, ev * p.makeup_dic, ev * p.makeup_o2, ev * p.makeup_po4, ev * p.makeup_tan, ev * p.makeup_no2, ev * p.makeup_so4, )` |

## `etudes.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 135 | K17 | `sensibilite` | `n_runs = 1 + 2 * len(variables)` |
| 143 | K17 | `sensibilite` | `fait = 1 + 2 * i + j` |
| 144 | K17 | `sensibilite` | `rapport(fait / n_runs, f"{v['cle']} = {res[borne]:g} ({fait + 1}/{n_runs})")` |
| 164 | K17 | `tornade` | `ecart = max(abs(bas - ref) if math.isfinite(bas) else 0.0, abs(haut - ref) if math.isfinite(haut) else 0.0)` |
| 166 | K17 | `tornade` | `out.append({"cle": v["cle"], "bas": v["bas"], "haut": v["haut"], "defaut": v["defaut"], "valeur_bas": bas, "valeur_haut": haut, "delta_bas": bas - ref, "delta_haut": haut - ref, "amplitude": ecart, "echec": bool(v.get("erreur_bas") or v.get("erreur_haut"))})` |
| 181 | K18 | `departs_par_defaut` | `return [list(map(float, x_scenario))] + autres[: max(0, n - 1)]` |
| 198 | K18 | `optimisation` | `total = max_eval * len(departs) + 2` |
| 203 | K18 | `prog` | `rapport(min(0.99, (faits + n) / total), f"Départ {k + 1}/{len(departs)}, évaluation {n} : marge " f"{point['net_margin']:.0f}" + (" (contraintes dépassées)" if point["penalty"] > 0 else ""))` |
| 210 | K18 | `optimisation` | `faits += len(opt["history"])` |
| 211 | K18 | `optimisation` | `cle = (round(opt["feed_frac"], 6), round(opt["target_do"], 6), round(opt["tss_cible"], 6))` |
| 220 | K18 | `optimisation` | `meilleur = min(range(len(resultats)), # les limites d'abord, la marge ensuite, quelle que soit la monnaie key=lambda i: (resultats[i]["penalty"], -resultats[i]["net_margin"]))` |
| 230 | K18 | `optimisation` | `rapport(min(0.99, (faits + 1) / total), "Évaluation du scénario d'origine")` |
| 232 | K18 | `optimisation` | `rapport(min(0.99, (faits + 2) / total), "Évaluation de l'optimum")` |

## `ferme.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 184 | N1 | `regler_fermes_utilisateur` | `inconnues = sorted(set(map(int, ferme_ids)) - connues)` |
| 316 | N1 | `forme_code` | `return "-".join(brut[i:i + 6] for i in range(0, 24, 6))` |
| 560 | N2 | `schema_fiche` | `r["defaut"] = (round(float(v) / c.facteur, 6) if c.type in ("nombre", "entier") else bool(v) if c.type == "booleen" else v)` |
| 619 | N2 | `valider_fiche` | `if abs(x - round(x)) > 1e-9:` |
| 621 | N2 | `valider_fiche` | `x = int(round(x))` |
| 667 | N3 | `params_depuis_fiche` | `dv[c.dv] = round(float(v) * c.facteur, 10) if c.type in ("nombre", "entier") else v` |
| 675 | N3 | `params_depuis_fiche` | `dv["f_price"] = float(dv["f_price"]) * (1.0 - float(fiche.get("invendable_pct") or 0.0) / 100.0)` |
| 709 | N17 | `_reglages_de_ferme` | `alk = float(fiche.get("alcalinite_eau", 100.0)) / 50.0 # mg CaCO₃/L -> éq/m³` |
| 711 | N4 | `_reglages_de_ferme` | `perte = float(fiche.get("pertes_depart_pct") or 0.0) / 100.0` |
| 713 | N4 | `_reglages_de_ferme` | `top["n_fish"] = round(float(top["n_fish"]) * (1.0 - perte))` |
| 714 | N4 | `_reglages_de_ferme` | `params["eco_opts"]["fingerling_price"] /= 1.0 - perte` |
| 717 | N5 | `_reglages_de_ferme` | `claire = (eaux.vers_moteur(analyse) if analyse else {"ALK": alk, "O2": eaux.O2_EAU_NEUVE, "DIC": C_PAR_EQ_BICARBONATE * alk, "NO3": no3, "SO4": 0.0})` |
| 724 | N18 | `_reglages_de_ferme` | `manque = max(0.0, ALCALINITE_MIN_PLAN / 50.0 - claire["ALK"])` |
| 725 | N18 | `_reglages_de_ferme` | `top["init"] = {**EAU_NEUVE, "ALK": claire["ALK"] + manque, "DIC": claire["DIC"] + C_PAR_EQ_BICARBONATE * manque, "NO3": claire.get("NO3", no3), **mesures}` |
| 735 | N6 | `_reglages_de_ferme` | `sec.setdefault("env", {})["evap_rate_d"] = evap / 1000.0 / float(top["depth_m"])` |
| 758 | N5 | `autonomie_min` | `return float(np.min(np.maximum(0.0, o2[m] - O2_PANNE) / conso[m]) * 1440.0)` |
| 763 | N5 | `_duree_texte` | `return f"environ {max(5, int(5 * round(minutes / 5.0)))} minutes"` |
| 764 | N5 | `_duree_texte` | `return f"environ {minutes / 60.0:.0f} heures"` |
| 774 | N7 | `(module)` | `VITESSE_MAX = (813.8 ** (1 / 3) - 79.2 ** (1 / 3)) / 168.0 # g^(1/3) par jour` |
| 775 | N6 | `(module)` | `VITESSE_FLOC = (678.0 ** (1 / 3) - 73.6 ** (1 / 3)) / 168.0` |
| 787 | N6 | `controle_croissance` | `jours = float(t[-1] - t[i])` |
| 790 | N6 | `controle_croissance` | `x = float(w[i]) ** (1 / 3)` |
| 791 | N6 | `controle_croissance` | `maxi, floc = ((x + v * jours) ** 3 for v in (VITESSE_MAX, VITESSE_FLOC))` |
| 792 | N6 | `controle_croissance` | `return {"poids": float(w[-1]), "maxi": maxi, "floc": floc, "gain": float(w[-1] - w[i]) / jours, "trop": bool(w[-1] > maxi)}` |
| 797 | N6 | `texte_croissance` | `return (f"{c['poids']:.0f} g à la fin, c'est plus que les meilleurs essais publiés que nous avons " f"trouvés. À leur rythme, ce bassin finirait entre {round(c['floc'], -1):.0f} et " f"{round(c['maxi'], -1):.0f} g. La récolte et la marge prévues sont donc trop belles elles aussi.")` |
| 814 | N7 | `avertissements_plan` | `debut, fin = autonomie_min(data, 0, min(7, duree)), autonomie_min(data, duree - 7, duree)` |
| 817 | N7 | `avertissements_plan` | `if debut is not None and debut > 1.5 * fin:` |
| 838 | N8 | `avertissements_plan` | `chaude = limites.texte_eau_chaude(float(fiche.get("temperature_c") or 0.0), float(fiche.get("ration_pct") or 100.0) / 100.0)` |
| 851 | N7 | `avertissements_plan` | `dens = float(contenu["series"]["biomasse"][-1] or 0.0) / max(1e-9, float(fiche.get("volume_m3") or 0.0))` |
| 884 | N8 | `eco_avec_probiotique` | `kg = (math.ceil(duree / rythme_probiotique(fiche)) * PROBIOTIQUE_G_M3 * volume_m3 / 1000.0)` |
| 888 | N8 | `eco_avec_probiotique` | `eco["costs"] = {**eco["costs"], "probiotic": kg * prix}` |
| 889 | N8 | `eco_avec_probiotique` | `eco["total_cost"] += kg * prix` |
| 890 | N8 | `eco_avec_probiotique` | `eco["net_margin"] -= kg * prix` |
| 899 | N8 | `_completer_plan` | `vif = 1.0 - float(fiche.get("pertes_depart_pct") or 0.0) / 100.0` |
| 902 | N8 | `_completer_plan` | `contenu["series"]["survie"] = [None if x is None else round(x * vif, 3) for x in s]` |
| 907 | N8 | `_completer_plan` | `autres = float(eco["total_cost"]) - a` |
| 909 | N8 | `_completer_plan` | `res["marges"] = {nom: _num(r * rec * pv - a * al - autres, 0) for nom, rec, al, pv in CAS_MARGE}` |
| 938 | N9 | `creer_bassin` | `fiche["nitrate_eau"] = round(float(eau["nitrate"]) * eaux.N_PAR_NO3, 2)` |
| 946 | N9 | `creer_bassin` | `bassin, n = f"{base}-{n}", n + 1` |
| 1049 | N9 | `jour_du_cycle` | `return ((aujourd_hui or aujourdhui()) - debut).days` |
| 1086 | N9 | `rappel_probiotique` | `return j >= 0 and j % max(1, int(tous_les)) == 0` |
| 1093 | N10 | `chute_du_floc` | `avant = [par_jour[k][cle] for k in range(j - 7, j) if cle in par_jour.get(k, {})]` |
| 1096 | N10 | `chute_du_floc` | `haut = max(avant)` |
| 1097 | N10 | `chute_du_floc` | `if haut > 0 and v < CHUTE_FLOC * haut:` |
| 1107 | N11 | `prelevements` | `s = j % 7` |
| 1117 | N11 | `prelevements` | `if j % int(PROTOCOLE["pesee_j"]) == 0:` |
| 1119 | N11 | `prelevements` | `cles += list(PROTOCOLE["si_fait"])` |
| 1154 | N12 | `_num` | `return round(x, nd) if math.isfinite(x) else None` |
| 1164 | N12 | `construire_plan` | `if int((data.get("meta") or {}).get("nan") or 0) > 0 or fin < duree - 0.5:` |
| 1167 | N12 | `construire_plan` | `idx = [int(min(n - 1, np.searchsorted(t, j - 1e-9))) for j in range(duree + 1)]` |
| 1170 | N12 | `construire_plan` | `matin = [int(min(n - 1, np.searchsorted( t, j + (HEURE_MESURE_H - _HEURE_DEPART) / 24.0 - 1e-9))) for j in range(duree + 1)]` |
| 1175 | N12 | `construire_plan` | `series: dict[str, list[float \| None]] = {"j": list(range(duree + 1))}` |
| 1179 | N12 | `construire_plan` | `series[cle] = [_num(np.min(v[idx[j]:max(idx[j] + 1, idx[min(j + 1, duree)])])) for j in range(duree)] + [None] # jour de récolte : pas de journée simulée` |
| 1185 | N12 | `construire_plan` | `series["aliment_kg"] = [_num(feed[idx[j + 1]] - feed[idx[j]]) for j in range(duree)] + [None]` |
| 1190 | N19 | `construire_plan` | `heures = (np.arange(duree * 24, dtype=float) - _HEURE_DEPART) / 24.0` |
| 1192 | N19 | `construire_plan` | `o2_horaire = [[None if heures[j * 24 + h] < 0.0 else _num(o2_h[j * 24 + h], 2) for h in range(24)] for j in range(duree)]` |
| 1197 | N12 | `construire_plan` | `j = int(math.floor(float(a["t_d"]) + 1e-9))` |
| 1199 | N12 | `construire_plan` | `j = duree - 1` |
| 1205 | N12 | `construire_plan` | `d["carbone_kg"] = d.get("carbone_kg", 0.0) + float(a.get("amount_product_g", 0.0)) / 1000` |
| 1207 | N12 | `construire_plan` | `d["purge_m3"] = d.get("purge_m3", 0.0) + float(a.get("amount_m3", 0.0))` |
| 1208 | N12 | `construire_plan` | `d["purge_boues_kg"] = d.get("purge_boues_kg", 0.0) + float(a.get("amount_kg_ms", 0.0))` |
| 1210 | N12 | `construire_plan` | `d["echange_m3"] = d.get("echange_m3", 0.0) + float(a.get("amount_m3", 0.0))` |
| 1212 | N12 | `construire_plan` | `d["curage_m3"] = d.get("curage_m3", 0.0) + float(a.get("amount_m3", 0.0))` |
| 1213 | N12 | `construire_plan` | `d["curage_boues_kg"] = d.get("curage_boues_kg", 0.0) + float(a.get("amount_kg_ms", 0.0))` |
| 1215 | N12 | `construire_plan` | `d["sel_kg"] = d.get("sel_kg", 0.0) + float(a.get("amount_kg", 0.0))` |
| 1217 | N12 | `construire_plan` | `d["phosphore_g"] = d.get("phosphore_g", 0.0) + float(a.get("amount_gP", 0.0))` |
| 1219 | N12 | `construire_plan` | `d["bicarbonate_kg"] = d.get("bicarbonate_kg", 0.0) + float(a.get("amount_kg", 0.0))` |
| 1224 | N12 | `construire_plan` | `reste, seuil = 0.0, DOSE_BICARBONATE_MIN_G_M3 * volume_m3 / 1000.0` |
| 1226 | N12 | `construire_plan` | `kg = par_jour[j].pop("bicarbonate_kg", 0.0) + reste` |
| 1235 | N12 | `construire_plan` | `c: dict[str, Any] = { "j": j, "aliment_kg": round(alim, 2), "repas": len(repas), "heures_repas": [f"{int(h):02d}:{int(round((h % 1) * 60)):02d}" for h in repas], "aliment_par_repas_kg": round(alim / max(1, len(repas)), 2), }` |
| 1241 | N12 | `construire_plan` | `c[k] = round(v, 3)` |
| 1247 | N12 | `construire_plan` | `resume = { "poids_final_g": series["poids_moyen"][-1], "biomasse_finale_kg": series["biomasse"][-1], "survie_pct": series["survie"][-1], "aliment_total_kg": _num(feed[idx[-1]] - feed[idx[0]], 1), "fcr": _num(np.asarray(data["fcr_dist"], dtype=float)[idx[-1]], 3), # sur le distribué "marge": _num(eco.get("net_margin", float("nan")), 0), "libelle_marge": eco.get("margin_label", ""), "monnaie": str((data.get("meta") or {}).get("monnaie") or ""), }` |
| 1357 | N13 | `_garder_resultat` | `sid, nouveau = resultats.enregistrer(data, cfgp, params, nom=nom, par=AUTEUR_BASSIN + bassin, path=path)` |
| 1386 | N13 | `resultat_du_bassin` | `return None if p is None else resultats.chercher(p["params"], path, par=AUTEUR_BASSIN + bassin)` |
| 1481 | N20 | `_o2_en_heure_civile` | `return [plat[24 * j:24 * (j + 1)] for j in range(len(o2))]` |
| 1495 | N13 | `contenu_plan` | `c["curage_m3"] = round(float(c["curage_boues_kg"]) / BOUE_KG_MS_M3, 3)` |
| 1622 | N14 | `taches` | `ajouter(f"apport-{cle}", "midi", "apport", titre, POURQUOI[cle], quantite=round(q, 3), unite=unite, cles=[mesure])` |
| 1653 | N14 | `_floc_recent` | `k = (r["jour"] - debut).days` |
| 1654 | N14 | `_floc_recent` | `if j - 7 <= k <= j:` |
| 1667 | N15 | `rappels_du_jour` | `j = (jour - debut).days` |
| 1689 | N15 | `reperes_bassin` | `morts = max(MORTS_ALERTE_MIN, math.ceil(MORTS_ALERTE_PCT_J / 100.0 * float(fiche.get("n_poissons") or 0.0)))` |
| 1692 | N15 | `reperes_bassin` | `mes = max(float(general["haut"]), MES_ALERTE_FACTEUR * float(fiche.get("mes_cible") or 0.0))` |
| 1693 | N15 | `reperes_bassin` | `return { "tss": {**general, "haut": round(mes)}, "morts": {"libelle": "Morts", "unite": "poissons", "bas": None, "haut": morts, "texte": "mortalité anormale pour un jour", "source": "repère de ferme : 0,5 % du stock par jour"}, }` |
| 1720 | N16 | `journee` | `jour = debut + timedelta(days=j)` |
| 1788 | N16 | `comparaison` | `j = (r["jour"] - debut).days` |
| 1810 | N16 | `enregistrer_journee` | `if not (0 <= j <= duree + 30):` |
| 1813 | N16 | `enregistrer_journee` | `jour = debut + timedelta(days=j)` |
| 1814 | N16 | `enregistrer_journee` | `if jour > aujourdhui() + timedelta(days=1):` |

## `fiches.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 120 | K19 | `empreinte_modele` | `h.update((racine / nom).read_bytes())` |
| 266 | K19 | `exporter_yaml` | `sections.setdefault(groupe, {})[nom] = round(float(v), 6)` |
| 273 | K19 | `exporter_yaml` | `return entete + yaml.safe_dump(sections, allow_unicode=True, sort_keys=True)` |
| 289 | K19 | `_reussi` | `return all(rmse_fiche[k] <= (1.0 + TOLERANCE_CONTROLE) * reference.get(k, math.inf) for k in cles)` |

## `fish.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 37 | E1 | `(module)` | `ALK_PER_N = 1.0 / 14.0` |
| 41 | E3 | `_log_interp` | `w = max(1e-3, float(w))` |
| 46 | E3 | `_log_interp` | `f = (math.log(w) - math.log(w0)) / (math.log(w1) - math.log(w0))` |
| 47 | E3 | `_log_interp` | `return v0 + f * (v1 - v0)` |
| 55 | E4 | `_meal_mult` | `dt_h = max(1e-9, dt_macro_d * 24.0)` |
| 56 | E4 | `_meal_mult` | `tot_dur = len(meal_hours) * meal_dur_h` |
| 60 | E4 | `_meal_mult` | `a = max(hr, mh + shift)` |
| 61 | E4 | `_meal_mult` | `b = min(hr + dt_h, mh + shift + meal_dur_h)` |
| 63 | E4 | `_meal_mult` | `overlap += b - a` |
| 64 | E4 | `_meal_mult` | `return (overlap / dt_h) * (24.0 / tot_dur)` |
| 102 | E5 | `proteine_a_l_echelle` | `cp = min(self.cp * k, self.cp + carb) # pas plus de 100 % de matière` |
| 103 | E5 | `proteine_a_l_echelle` | `autre = replace(self, cp=cp, carb=carb + self.cp - cp)` |
| 104 | E5 | `proteine_a_l_echelle` | `return replace(autre, DE=self.DE + autre.de_calc_kj_g() - self.de_calc_kj_g())` |
| 107 | E6 | `ge_kj_g` | `return 23.6 * self.cp + 39.5 * self.fat + 17.2 * self.carb_g_g()` |
| 110 | E7 | `de_calc_kj_g` | `return (23.6 * self.ADC_P * self.cp + 39.5 * self.ADC_Fat * self.fat + 17.2 * self.ADC_Carb * self.carb_g_g())` |
| 114 | E7 | `dcp_g_g` | `return self.ADC_P * self.cp` |
| 117 | E7 | `dfat_g_g` | `return self.ADC_Fat * self.fat` |
| 120 | E8 | `dcarb_g_g` | `return self.ADC_Carb * self.carb_g_g()` |
| 124 | E8 | `ne_kj_g` | `starch = p.starch_frac_nfe * nfe` |
| 125 | E8 | `ne_kj_g` | `return (p.ne_cp * self.dcp_g_g() + p.ne_fat * self.dfat_g_g() + p.ne_starch * p.ADC_Starch * starch + p.ne_nsp * p.ADC_NSP * (nfe - starch))` |
| 131 | E9 | `nfe_by_difference` | `return max(0.0, 1.0 - cp - fat - ash - fiber - moisture)` |
| 287 | E2 | `(module)` | `conv_COD_VSS: float = 1.0 / 1.42` |
| 366 | E10 | `_f_do` | `num = (do - p.DO_crit) / (p.K_DO + do - p.DO_crit)` |
| 367 | E10 | `_f_do` | `den = (p.DO_ref - p.DO_crit) / (p.K_DO + p.DO_ref - p.DO_crit)` |
| 368 | E10 | `_f_do` | `return min(1.0, num / den) if den > 0.0 else 0.0` |
| 375 | E11 | `_f_T` | `v = (tc - p.T_min) / (p.T_opt - p.T_min)` |
| 378 | E11 | `_f_T` | `v = (p.T_max - tc) / (p.T_max - p.T_opt)` |
| 380 | E11 | `_f_T` | `return (v ** b) * math.exp(b * (1.0 - v))` |
| 385 | E12 | `_fluxes` | `o2 = max(0.0, v[S.O2])` |
| 386 | E12 | `_fluxes` | `no2 = max(0.0, v[S.NO2])` |
| 387 | E12 | `_fluxes` | `h2s = max(0.0, v[S.H2S])` |
| 390 | E12 | `_fluxes` | `sal_gm3 = max(0.0, v[S.SAL])` |
| 391 | E12 | `_fluxes` | `sal_ppt = sal_gm3 * 1e-3` |
| 392 | E13 | `_fluxes` | `cl_eff = max(0.0, v[S.CL]) if v[S.CL] > 0.0 else p.cl_from_sal_frac * sal_gm3` |
| 393 | E13 | `_fluxes` | `cl_prot = (1.0 + cl_eff / p.K_CL_NO2) if p.K_CL_NO2 > 0.0 else 1.0` |
| 397 | E14 | `_fluxes` | `f_nh3 = 1.0 / (1.0 + 10.0 ** (pka_nh4(tc, sal_ppt) - carb.ph))` |
| 398 | E14 | `_fluxes` | `uia = max(0.0, v[S.TAN]) * f_nh3` |
| 399 | E14 | `_fluxes` | `f_h2s_free = 1.0 / (1.0 + 10.0 ** (carb.ph - pka_h2s(tc, sal_ppt)))` |
| 400 | E14 | `_fluxes` | `h2s_free = h2s * f_h2s_free` |
| 402 | E15 | `_fluxes` | `xh, xs = max(0.0, v[S.XH]), max(0.0, v[S.XS])` |
| 403 | E15 | `_fluxes` | `xalg, xeps = max(0.0, v[S.XALG]), max(0.0, v[S.XEPS])` |
| 404 | E15 | `_fluxes` | `pool_cod = xh + xs + xalg + xeps` |
| 406 | E15 | `_fluxes` | `xmin = max(0.0, v[S.XMIN]) if p.xmin_on else 0.0` |
| 407 | E15 | `_fluxes` | `tss_org = pool_cod * conv_org` |
| 408 | E15 | `_fluxes` | `tss_tot = tss_org + xmin` |
| 409 | E15 | `_fluxes` | `frac_org = tss_org / tss_tot if tss_tot > 0.0 else 0.0` |
| 412 | E16 | `_fluxes` | `f_uia = 1.0 / (1.0 + (uia / p.K_I_UIA) ** p.n_hill_tox)` |
| 413 | E16 | `_fluxes` | `k_no2_eff = p.K_I_NO2 * cl_prot` |
| 414 | E16 | `_fluxes` | `f_no2 = 1.0 / (1.0 + (no2 / k_no2_eff) ** p.n_hill_tox) if k_no2_eff > 0.0 else 1.0` |
| 415 | E16 | `_fluxes` | `f_h2s = 1.0 / (1.0 + (h2s_free / p.K_I_H2S) ** p.n_hill_tox) if p.K_I_H2S > 0.0 else 1.0` |
| 416 | E17 | `_fluxes` | `prot_stress = min(1.0, max(0.0, p.probiotic_stress_protection * self.probiotic_eff))` |
| 418 | E17 | `_fluxes` | `f_do = 1.0 - (1.0 - f_do) * (1.0 - prot_stress)` |
| 419 | E17 | `_fluxes` | `f_uia = 1.0 - (1.0 - f_uia) * (1.0 - prot_stress)` |
| 420 | E17 | `_fluxes` | `f_no2 = 1.0 - (1.0 - f_no2) * (1.0 - prot_stress)` |
| 421 | E18 | `_fluxes` | `f_tss_app = (1.0 / (1.0 + ((tss_tot - p.TSS_gill_crit) / p.TSS_gill_scale) ** p.n_hill_tox) if (tss_tot > p.TSS_gill_crit and p.TSS_gill_scale > 0.0) else 1.0)` |
| 424 | E19 | `_fluxes` | `B = self.N * self.W` |
| 425 | E19 | `_fluxes` | `dens_kg_m3 = B / (1000.0 * max(1e-9, self.V))` |
| 426 | E19 | `_fluxes` | `f_dens = 1.0 / (1.0 + (dens_kg_m3 / p.DENS_50) ** p.DENS_n) if p.DENS_50 > 0.0 else 1.0` |
| 440 | E20 | `_fluxes` | `r_phys = self.N * p.a_F * (self.W ** p.b_F) * f_t * f_do * f_uia * f_no2 * f_h2s * f_tss_app` |
| 441 | E20 | `_fluxes` | `appetite = r_phys * f_dens` |
| 443 | E21 | `_fluxes` | `ration_table = _log_interp(_RATE_TABLE, self.W) * B * p.feed_frac` |
| 444 | E21 | `_fluxes` | `cp = _log_interp(_CP_TABLE, self.W) * p.cp_scale` |
| 446 | E21 | `_fluxes` | `ration_table = p.ration_const * B * p.feed_frac` |
| 447 | E21 | `_fluxes` | `cp = p.cp_const * p.cp_scale` |
| 449 | E21 | `_fluxes` | `ration_table *= f_t` |
| 453 | E21 | `_fluxes` | `ration_table = max(0.0, float(self.ration_imposee_g_d))` |
| 474 | E22 | `_fluxes` | `gain_dig = max(0.0, p.probiotic_adc_gain * self.probiotic_eff)` |
| 476 | E22 | `_fluxes` | `k_dig = 1.0 + gain_dig` |
| 477 | E22 | `_fluxes` | `adc_p_pellet = min(0.97, adc_p_pellet * k_dig)` |
| 478 | E22 | `_fluxes` | `adc_fat = min(0.97, adc_fat * k_dig)` |
| 479 | E22 | `_fluxes` | `adc_carb = min(0.97, adc_carb * k_dig)` |
| 480 | E22 | `_fluxes` | `adc_dm_feed = min(0.97, adc_dm_feed * k_dig)` |
| 481 | E22 | `_fluxes` | `de_sp *= k_dig` |
| 483 | E22 | `_fluxes` | `de_sp = (23.6 * adc_p_pellet * cp + 39.5 * adc_fat * fat_feed + 17.2 * adc_carb * carb_feed)` |
| 486 | E23 | `_fluxes` | `f_waste_eff = min(0.25, p.f_waste + p.f_waste_dens * (1.0 - f_dens))` |
| 487 | E24 | `_fluxes` | `k_gut_t = p.k_gut_d * p.q10_gut ** ((tc - p.t_ref_gut) / 10.0)` |
| 488 | E24 | `_fluxes` | `k_gut_eff = min(k_gut_t, 0.9 / max(1e-9, dt_macro))` |
| 494 | E25 | `_fluxes` | `ration = ration_table * mm` |
| 495 | E25 | `_fluxes` | `gut_cap_rate = max(0.0, self.N * p.R_stom_max * self.W - self.gut_feed_g) / max(1e-9, dt_macro)` |
| 497 | E25 | `_fluxes` | `ration = min(ration, min(appetite * mm, gut_cap_rate) / (1.0 - f_waste_eff))` |
| 498 | E25 | `_fluxes` | `eaten = (min(appetite * mm, ration * (1.0 - f_waste_eff), gut_cap_rate) if o2 > p.DO_crit else 0.0)` |
| 502 | E25 | `_fluxes` | `uneaten = max(0.0, ration - eaten)` |
| 503 | E25 | `_fluxes` | `dig = k_gut_eff * self.gut_feed_g` |
| 504 | E25 | `_fluxes` | `n_dig = k_gut_eff * self.gut_n_g` |
| 505 | E25 | `_fluxes` | `n_in_meal = eaten * (cp / 6.25)` |
| 510 | E25 | `_fluxes` | `ration = min(ration_table, appetite / (1.0 - f_waste_eff)) if o2 > p.DO_crit else 0.0` |
| 511 | E25 | `_fluxes` | `eaten = min(appetite, ration * (1.0 - f_waste_eff)) if o2 > p.DO_crit else 0.0` |
| 512 | E25 | `_fluxes` | `uneaten = max(0.0, ration - eaten)` |
| 514 | E25 | `_fluxes` | `n_dig = eaten * (cp / 6.25)` |
| 520 | E26 | `_fluxes` | `fh, fs, falg, feps = xh / pool_cod, xs / pool_cod, xalg / pool_cod, xeps / pool_cod` |
| 523 | E26 | `_fluxes` | `edib *= xalg / (xalg + p.K_refuge_ALG)` |
| 524 | E26 | `_fluxes` | `falg = falg * edib` |
| 525 | E26 | `_fluxes` | `w = fh + fs + falg + feps` |
| 528 | E26 | `_fluxes` | `fh, fs, falg, feps = fh / w, fs / w, falg / w, feps / w` |
| 529 | E26 | `_fluxes` | `adc_dm_floc = fh * p.ADC_DM_H + fs * p.ADC_DM_S + falg * p.ADC_DM_ALG + feps * p.ADC_DM_EPS` |
| 530 | E26 | `_fluxes` | `adc_e_floc = fh * p.ADC_E_H + fs * p.ADC_E_S + falg * p.ADC_E_ALG + feps * p.ADC_E_EPS` |
| 532 | E27 | `_fluxes` | `es_um = p.a_ES * (self.W ** p.b_ES)` |
| 533 | E27 | `_fluxes` | `eta_filt = 1.0 / (1.0 + math.exp(-p.k_sieving * (p.d_floc_um - es_um)))` |
| 534 | E27 | `_fluxes` | `eta_vis = p.eta_max_vis * math.exp(-self.W / p.W_vis)` |
| 535 | E27 | `_fluxes` | `eta_capt = min(1.0, p.eta_mucus + (1.0 - p.eta_mucus) * eta_filt + eta_vis)` |
| 537 | E28 | `_fluxes` | `deficit = max(0.0, 1.0 - dig / r_phys) if r_phys > 1e-9 else 0.0` |
| 538 | E28 | `_fluxes` | `v_filt_m3_d = 0.024 * p.V_filt_max * (self.W ** p.b_pump) * (1.0 + p.k_comp_grazing * deficit)` |
| 539 | E28 | `_fluxes` | `term_filt = v_filt_m3_d * tss_tot * eta_capt * f_tss_app` |
| 540 | E29 | `_fluxes` | `term_stom = max( 0.0, p.R_stom_max * self.W - self.gut_feed_g / max(1e-9, self.N) ) * k_gut_eff` |
| 543 | E29 | `_fluxes` | `ref_daily = ration_table / max(1e-9, self.N)` |
| 544 | E29 | `_fluxes` | `term_cap = (p.f_floc_diet_max * ref_daily * f_tss_app) if p.f_floc_diet_max > 0.0 else float("inf")` |
| 545 | E29 | `_fluxes` | `i_floc_ms = min(term_filt, term_stom, term_cap)` |
| 546 | E30 | `_fluxes` | `cod_avail = pool_cod * self.V` |
| 547 | E30 | `_fluxes` | `cod_desired = i_floc_ms * frac_org * self.N / conv_org` |
| 548 | E30 | `_fluxes` | `r_g_max = min(1.0, 0.5 / max(1e-9, dt_macro))` |
| 549 | E30 | `_fluxes` | `cod_grazed = min(cod_desired, r_g_max * cod_avail)` |
| 550 | E30 | `_fluxes` | `r_g = cod_grazed / cod_avail` |
| 560 | E31 | `_fluxes` | `n_grazed = cod_grazed * (I_N_XH * fh + I_N_XS * fs + I_N_XALG * falg + I_N_XEPS * feps)` |
| 561 | E31 | `_fluxes` | `p_grazed = cod_grazed * (I_P_XH * fh + I_P_XS * fs + I_P_XALG * falg + I_P_XEPS * feps)` |
| 562 | E31 | `_fluxes` | `cod_fec_floc = cod_grazed * (1.0 - adc_dm_floc)` |
| 563 | E31 | `_fluxes` | `n_fec_floc = I_N_XS * cod_fec_floc` |
| 564 | E31 | `_fluxes` | `p_fec_floc = I_P_XS * cod_fec_floc` |
| 565 | E31 | `_fluxes` | `grazed_ms = cod_grazed * conv_org` |
| 567 | E32 | `_fluxes` | `DE_pellet = dig * de_sp` |
| 568 | E32 | `_fluxes` | `DE_floc = grazed_ms * p.GE_floc * adc_e_floc` |
| 569 | E32 | `_fluxes` | `DE = DE_pellet + DE_floc` |
| 571 | E33 | `_fluxes` | `starch_feed = p.starch_frac_nfe * carb_feed` |
| 572 | E33 | `_fluxes` | `nsp_feed = carb_feed - starch_feed` |
| 573 | E33 | `_fluxes` | `ne_pellet = (p.ne_cp * dig * adc_p_pellet * cp + p.ne_fat * dig * adc_fat * fat_feed + p.ne_starch * dig * p.ADC_Starch * starch_feed + p.ne_nsp * dig * p.ADC_NSP * nsp_feed)` |
| 577 | E33 | `_fluxes` | `ne_floc = DE_floc * p.k_g` |
| 578 | E33 | `_fluxes` | `f_fhp_t = p.q10_fhp ** ((tc - p.t_ref_fhp) / 10.0)` |
| 579 | E33 | `_fluxes` | `e_maint = (self.N * (p.fhp_ref / (1000.0 ** p.b_e)) * (self.W ** p.b_e) * f_fhp_t * (1.0 + p.c_pump_maint * deficit))` |
| 581 | E33 | `_fluxes` | `e_maint_ref = e_maint / f_fhp_t` |
| 582 | E33 | `_fluxes` | `dE_net = ne_pellet + ne_floc - e_maint` |
| 584 | E34 | `_fluxes` | `f_maint_t = p.q10_maint ** ((tc - p.t_ref_maint) / 10.0)` |
| 586 | E34 | `_fluxes` | `e_maint = self.N * p.a_E * (self.W ** p.b_e) * f_maint_ft * f_maint_t * (1.0 + p.c_pump_maint * deficit)` |
| 587 | E34 | `_fluxes` | `e_maint_ref = e_maint / f_maint_t` |
| 588 | E34 | `_fluxes` | `dE_net = DE - e_maint` |
| 589 | E35 | `_fluxes` | `ed_body = p.a_ED + p.b_ED * self.W` |
| 590 | E35 | `_fluxes` | `ed_inc = p.ed_inc_const if p.ed_inc_const > 0.0 else p.a_ED + 2.0 * p.b_ED * self.W` |
| 595 | E36 | `_fluxes` | `dw_energy = (k_energy * max(0.0, dE_net)) / (max(1e-9, self.N) * ed_inc)` |
| 597 | E36 | `_fluxes` | `dw_energy = dE_net / (max(1e-9, self.N) * ed_inc * 0.85)` |
| 599 | E37 | `_fluxes` | `DP_pellet = 6.25 * n_dig * adc_p_pellet` |
| 601 | E37 | `_fluxes` | `dp_floc_raw = 6.25 * p.f_prot_floc * cod_grazed * ( p.ADC_P_H * I_N_XH * fh + p.ADC_P_S * I_N_XS * fs + p.ADC_P_ALG * I_N_XALG * falg + p.ADC_P_EPS * I_N_XEPS * feps )` |
| 605 | E37 | `_fluxes` | `DP_floc = min(dp_floc_raw, 6.25 * max(0.0, n_grazed - n_fec_floc))` |
| 608 | E37 | `_fluxes` | `DP = DP_pellet + DP_floc` |
| 609 | E38 | `_fluxes` | `p_maint = self.N * p.a_P * (self.W ** p.b_p)` |
| 610 | E38 | `_fluxes` | `dP_net = DP - p_maint` |
| 612 | E38 | `_fluxes` | `dP = p.k_p * max(0.0, dP_net)` |
| 613 | E38 | `_fluxes` | `dw_protein = dP / (max(1e-9, self.N) * p.PD_fish)` |
| 616 | E38 | `_fluxes` | `dw_protein = dP_net / (max(1e-9, self.N) * p.PD_fish)` |
| 619 | E39 | `_fluxes` | `dw = min(dw_energy, dw_protein)` |
| 621 | E39 | `_fluxes` | `dw = max(dw, -0.5 * self.W)` |
| 622 | E39 | `_fluxes` | `growth = self.N * dw` |
| 625 | E40 | `_fluxes` | `z_base = p.Z_0 * (self.W ** (-p.b_Z))` |
| 629 | E41 | `_fluxes` | `z_o2 = p.Z_o2_max * ((p.DO_crit - o2) / p.DO_crit) ** 2` |
| 630 | E41 | `_fluxes` | `z_stress += z_o2 * (1.0 - prot_stress)` |
| 631 | E41 | `_fluxes` | `z_uia_avoided += z_o2 * prot_stress` |
| 633 | E42 | `_fluxes` | `z_uia = p.Z_tox_max * ((uia - p.UIA_crit_mort) / (p.UIA_crit_mort + uia)) ** 2` |
| 634 | E42 | `_fluxes` | `evite = z_uia * min(1.0, max(0.0, p.probiotic_uia_protection * self.probiotic_eff))` |
| 635 | E42 | `_fluxes` | `z_uia_avoided += evite` |
| 636 | E42 | `_fluxes` | `z_stress += z_uia - evite` |
| 637 | E43 | `_fluxes` | `no2_crit_eff = p.NO2_crit_mort * cl_prot` |
| 639 | E43 | `_fluxes` | `z_no2 = p.Z_tox_max * ((no2 - no2_crit_eff) / (no2_crit_eff + no2)) ** 2` |
| 640 | E43 | `_fluxes` | `z_stress += z_no2 * (1.0 - prot_stress)` |
| 641 | E43 | `_fluxes` | `z_uia_avoided += z_no2 * prot_stress` |
| 643 | E44 | `_fluxes` | `z_stress += p.Z_tox_max * ((h2s_free - p.H2S_crit_mort) / (p.H2S_crit_mort + h2s_free)) ** 2` |
| 646 | E45 | `_fluxes` | `z_stress += p.Z_temp_max * min(4.0, ((tc - p.T_max) / 4.0) ** 2)` |
| 648 | E45 | `_fluxes` | `z_stress += p.Z_temp_max * min(4.0, ((p.T_min - tc) / 4.0) ** 2)` |
| 649 | E46 | `_fluxes` | `Z = min(1.0, z_base + z_stress)` |
| 651 | E46 | `_fluxes` | `Z += p.Z_anoxie_max * (1.0 - o2 / p.O2_anoxie)` |
| 653 | E47 | `_fluxes` | `Z = min(max(0.0, self.morts_imposees_d) / max(1e-9, self.N), 1.0 / max(1e-9, dt_macro))` |
| 655 | E46 | `_fluxes` | `dead_mass = Z * self.N * self.W` |
| 657 | E47 | `_fluxes` | `feces = dig * (1.0 - adc_dm_feed)` |
| 658 | E47 | `_fluxes` | `ash = (eaten + uneaten) * f_ash_c if p.xmin_on else 0.0` |
| 659 | E47 | `_fluxes` | `cod_fec = feces * p.beta_COD_feces` |
| 660 | E47 | `_fluxes` | `cod_dig = dig * p.beta_COD_feed` |
| 661 | E47 | `_fluxes` | `cod_eaten = eaten * p.beta_COD_feed` |
| 662 | E47 | `_fluxes` | `cod_uneaten = uneaten * p.beta_COD_feed` |
| 667 | E48 | `_fluxes` | `n_fec_true = n_dig * (1.0 - adc_p_pellet)` |
| 668 | E48 | `_fluxes` | `p_fec_true = dig * p_feed_c * (1.0 - p.ADC_phos)` |
| 669 | E48 | `_fluxes` | `cod_fec_xs = max(0.0, min(cod_fec, n_fec_true / I_N_XS, p_fec_true / I_P_XS))` |
| 670 | E48 | `_fluxes` | `cod_fec_xf = cod_fec - cod_fec_xs` |
| 671 | E48 | `_fluxes` | `n_fec_leach = n_fec_true - I_N_XS * cod_fec_xs` |
| 672 | E48 | `_fluxes` | `p_fec_leach = p_fec_true - I_P_XS * cod_fec_xs` |
| 674 | E48 | `_fluxes` | `n_un_true = uneaten * (cp / 6.25)` |
| 675 | E48 | `_fluxes` | `p_un_true = uneaten * p_feed_c` |
| 676 | E48 | `_fluxes` | `cod_un_xs = max(0.0, min(cod_uneaten, n_un_true / I_N_XS, p_un_true / I_P_XS))` |
| 677 | E48 | `_fluxes` | `cod_un_xf = cod_uneaten - cod_un_xs` |
| 678 | E48 | `_fluxes` | `n_un_leach = n_un_true - I_N_XS * cod_un_xs` |
| 679 | E48 | `_fluxes` | `p_un_leach = p_un_true - I_P_XS * cod_un_xs` |
| 681 | E49 | `_fluxes` | `n_ret = (p.PD_fish * growth) / 6.25 if (can_catab and growth < 0.0) else ( max(0.0, min(dP, p.PD_fish * growth)) / 6.25)` |
| 683 | E49 | `_fluxes` | `n_dead = dead_mass * p.PD_fish / 6.25` |
| 684 | E49 | `_fluxes` | `tan_raw = n_dig + n_grazed - n_fec - n_fec_floc - n_ret` |
| 685 | E49 | `_fluxes` | `p_n_diss = max(0.0, tan_raw)` |
| 686 | E49 | `_fluxes` | `catab_n = max(0.0, -tan_raw)` |
| 687 | E49 | `_fluxes` | `f_uree = p.f_uree_basal + p.f_uree_max * uia / (p.UIA_50 + uia)` |
| 688 | E49 | `_fluxes` | `urea_n = f_uree * p_n_diss` |
| 689 | E49 | `_fluxes` | `tan = (1.0 - f_uree) * p_n_diss + n_fec_leach + n_un_leach` |
| 691 | E50 | `_fluxes` | `p_dig = dig * p_feed_c` |
| 692 | E50 | `_fluxes` | `p_eaten = eaten * p_feed_c` |
| 696 | E50 | `_fluxes` | `p_ret = p.P_body * growth` |
| 698 | E50 | `_fluxes` | `p_abs = max(0.0, p_dig + p_grazed - p_fec - p_fec_floc)` |
| 699 | E50 | `_fluxes` | `p_ret = min(max(0.0, p.P_body * growth), p_abs)` |
| 700 | E50 | `_fluxes` | `p_dead = p.P_body * dead_mass` |
| 701 | E50 | `_fluxes` | `p_raw = p_dig + p_grazed - p_fec - p_fec_floc - p_ret` |
| 702 | E50 | `_fluxes` | `p_diss = max(0.0, p_raw) + p_fec_leach + p_un_leach` |
| 703 | E50 | `_fluxes` | `catab_p = max(0.0, -p_raw)` |
| 705 | E51 | `_fluxes` | `cod_body = growth * ed_inc / p.Q_ox` |
| 706 | E51 | `_fluxes` | `cod_dead = dead_mass * ed_body / p.Q_ox` |
| 707 | E51 | `_fluxes` | `w_de = DE_floc / DE if DE > 0.0 else 0.0` |
| 708 | E51 | `_fluxes` | `cod_body_floc = cod_body * w_de` |
| 709 | E51 | `_fluxes` | `cod_body_pellet = cod_body - cod_body_floc` |
| 710 | E51 | `_fluxes` | `cod_resp_floc = max(0.0, cod_grazed - cod_body_floc - cod_fec_floc)` |
| 711 | E51 | `_fluxes` | `r_o2 = max(0.0, cod_dig - cod_body_pellet - cod_fec)` |
| 712 | E51 | `_fluxes` | `r_o2_cap = 0.5 * o2 * self.V / max(1e-9, dt_macro)` |
| 713 | E51 | `_fluxes` | `if r_o2 + cod_resp_floc > r_o2_cap and o2 < 0.5:` |
| 714 | E51 | `_fluxes` | `scale_o2 = r_o2_cap / max(1e-12, r_o2 + cod_resp_floc)` |
| 715 | E51 | `_fluxes` | `r_o2 *= scale_o2` |
| 716 | E51 | `_fluxes` | `cod_resp_floc *= scale_o2` |
| 717 | E51 | `_fluxes` | `cod_residual = (cod_dig - cod_body_pellet - cod_fec - r_o2 + cod_grazed - cod_body_floc - cod_fec_floc - cod_resp_floc)` |
| 720 | E52 | `_fluxes` | `c_dig = dig * f_c_c` |
| 721 | E52 | `_fluxes` | `c_eaten = eaten * f_c_c` |
| 722 | E52 | `_fluxes` | `c_uneaten = C_COD_ORG * cod_uneaten` |
| 723 | E52 | `_fluxes` | `c_grazed = C_COD_ORG * cod_grazed` |
| 724 | E52 | `_fluxes` | `c_body = C_COD_ORG * cod_body` |
| 725 | E52 | `_fluxes` | `c_fec = C_COD_ORG * cod_fec` |
| 726 | E52 | `_fluxes` | `c_fec_floc = C_COD_ORG * cod_fec_floc` |
| 727 | E52 | `_fluxes` | `c_dead = C_COD_ORG * cod_dead` |
| 728 | E52 | `_fluxes` | `co2_c = r_o2 * p.RQ * MOLAR_MASS_C / 32.00` |
| 729 | E52 | `_fluxes` | `co2_c_floc = C_COD_ORG * cod_resp_floc` |
| 730 | E52 | `_fluxes` | `c_urea = UREA_C_PER_N * urea_n` |
| 731 | E52 | `_fluxes` | `c_residual = c_dig + c_grazed - c_body - c_fec - c_fec_floc - co2_c - co2_c_floc - c_urea` |
| 768 | E53 | `exchange` | `rates[S.TAN] = f["tan"] / V` |
| 769 | E53 | `exchange` | `rates[S.UREA] = f["urea_n"] / V` |
| 772 | E53 | `exchange` | `alk_p_eq = f["p_diss"] * self.p.P_excr_alk_eq_mol / MOLAR_MASS_P # eq/j` |
| 773 | E53 | `exchange` | `rates[S.ALK] = (f["tan"] * ALK_PER_N + alk_p_eq) / V` |
| 774 | E53 | `exchange` | `rates[S.O2] = -(f["r_o2"] + f["cod_resp_floc"]) / V` |
| 775 | E53 | `exchange` | `cg = f["cod_grazed"] / V` |
| 776 | E53 | `exchange` | `rates[S.XS] = (f["cod_fec_xs"] + f["cod_un_xs"] + f["cod_fec_floc"]) / V - cg * f["f_xs"]` |
| 777 | E53 | `exchange` | `rates[S.XF] = (f["cod_fec_xf"] + f["cod_un_xf"]) / V` |
| 778 | E53 | `exchange` | `rates[S.XH] = -cg * f["f_xh"]` |
| 779 | E53 | `exchange` | `rates[S.XALG] = -cg * f["f_xalg"]` |
| 780 | E53 | `exchange` | `rates[S.XEPS] = -cg * f["f_xeps"]` |
| 781 | E53 | `exchange` | `rates[S.XMIN] = f["ash"] / V` |
| 782 | E53 | `exchange` | `rates[S.DIC] = (f["co2_c"] + f["co2_c_floc"]) / V` |
| 783 | E53 | `exchange` | `rates[S.PO4] = f["p_diss"] / V` |
| 785 | E53 | `exchange` | `fish_body = np.array([ f["n_ret"] - f["n_dead"] - f["catab_n"] + (f["n_in_meal"] - f["n_dig"]), f["c_body"] - f["c_dead"] + (f["c_eaten"] - f["c_dig"]), f["cod_body"] - f["cod_dead"] + (f["cod_eaten"] - f["cod_dig"]), f["p_ret"] - f["p_dead"] - f["catab_p"] + (f["p_eaten"] - f["p_dig"]), 0.0, 0.0, ], dtype=float)` |
| 793 | E53 | `exchange` | `feed_ext = np.array([ f["n_in_meal"] + f["n_uneaten"], f["c_eaten"] + f["c_uneaten"], f["cod_eaten"] + f["cod_uneaten"], f["p_eaten"] + f["p_uneaten"], # Cations minéraux de l'aliment (Ca, K, Na...) qui accompagnent le P dissous excrété : # charge apportée = -ALK ajoutée (l'ALK porte la charge -1 dans COMP). 0.0, -alk_p_eq, ], dtype=float)` |
| 803 | E53 | `exchange` | `return FishExchange( rates=rates, fish_body=fish_body, solids=solids, feed_ext=feed_ext, closure=closure, tan_load_gN_m3_d=(f["tan"] + f["urea_n"]) / V, limiting_nutrient=str(f["limiting"]), )` |
| 814 | E54 | `advance` | `self.gut_feed_g = max(0.0, self.gut_feed_g + (f["eaten"] - f["dig"]) * dt_eff)` |
| 815 | E54 | `advance` | `self.gut_n_g = max(0.0, self.gut_n_g + (f["n_in_meal"] - f["n_dig"]) * dt_eff)` |
| 816 | E54 | `advance` | `self.W = max(0.0, self.W + f["dw"] * dt_eff)` |
| 817 | E54 | `advance` | `self.N = max(0.0, self.N * (1.0 - f["Z"] * dt_eff))` |
| 818 | E54 | `advance` | `self.n_excr_g += (f["tan"] + f["urea_n"]) * dt_eff` |
| 819 | E54 | `advance` | `self._w08_days += self.N * (self.W ** p.b_e) * dt_eff` |
| 820 | E54 | `advance` | `self.maint_kj += f["e_maint"] * dt_eff` |
| 821 | E54 | `advance` | `self.maint_ref_kj += f["e_maint_ref"] * dt_eff` |
| 822 | E54 | `advance` | `self.feed_eaten_g += f["eaten"] * dt_eff` |
| 823 | E54 | `advance` | `self.feed_ration_g += f["ration"] * dt_eff` |
| 826 | E54 | `advance` | `self.eaten_by_feed[name] = self.eaten_by_feed.get(name, 0.0) + f["eaten"] * dt_eff` |
| 827 | E54 | `advance` | `self.ration_by_feed[name] = self.ration_by_feed.get(name, 0.0) + f["ration"] * dt_eff` |
| 829 | E54 | `advance` | `k_p = max(1e-9, p.k_p)` |
| 830 | E54 | `advance` | `self._plateau_D += f["dw_energy"] * n_prev * p.PD_fish / k_p * dt_eff` |
| 831 | E54 | `advance` | `self._plateau_floc += f["DP_floc"] * dt_eff` |
| 832 | E54 | `advance` | `self._plateau_maint += f["p_maint"] * dt_eff` |
| 834 | E54 | `advance` | `self._plateau_q += f["DP_pellet"] / self.cp_last * dt_eff` |
| 835 | E54 | `advance` | `self._cp_q += f["eaten"] * self.cp_last * dt_eff` |
| 836 | E54 | `advance` | `self._eaten_q += f["eaten"] * dt_eff` |
| 837 | E54 | `advance` | `self.grazed_ms_g += f["grazed_ms"] * dt_eff` |
| 838 | E54 | `advance` | `self.de_pellet_kj += f["de_pellet"] * dt_eff` |
| 839 | E54 | `advance` | `self.de_floc_kj += f["de_floc"] * dt_eff` |
| 840 | E54 | `advance` | `self.dead_g += f["dead_mass"] * dt_eff` |
| 841 | E54 | `advance` | `self.probiotic_saved += f.get("z_uia_avoided", 0.0) * n_prev * dt_eff` |
| 847 | E55 | `cp_plateau_mean` | `cp_p = (self._plateau_D - self._plateau_floc + self._plateau_maint) / self._plateau_q` |
| 848 | E55 | `cp_plateau_mean` | `return min(1.0, max(0.0, cp_p))` |
| 854 | E55 | `cp_feed_mean` | `return self._cp_q / self._eaten_q` |

## `limites.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 66 | P6 | `texte_eau_chaude` | `if ration is not None and ration < RATION_ESSAYEE - 0.005:` |

## `resultats.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 79 | gestion | `_emballer` | `cols.append([str(c), len(tableaux) - 1])` |
| 83 | gestion | `_emballer` | `return {"__se__": len(tableaux) - 1, "nom": None if obj.name is None else str(obj.name)}` |
| 88 | gestion | `_emballer` | `return {"__nd__": len(tableaux) - 1}` |
| 149 | gestion | `cle` | `txt = json.dumps(_plain(params), sort_keys=True, default=str) + "\|" + empreinte` |
| 151 | gestion | `cle` | `txt += "\|" + par` |
| 191 | gestion | `enregistrer` | `sid = con.execute( "INSERT INTO simulations (nom, cle, cree_le, cree_par, duree_d, empreinte_modele, " "version_code, indicateurs, params, taille, tableaux, reste) " "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (" ".join(nom.split())[:120] or "Simulation", k, _maintenant(), par, float(data["meta"]["duration_d"]), empreinte, admin.version_code(), json.dumps(_plain(ind), allow_nan=True), json.dumps(_plain(params), default=str), len(tab) + len(reste), tab, reste)).lastrowid` |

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

## `scenarios_exemples.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 120 | gestion | `_curseurs` | `v["n_fish"] = float(base_v["n_fish"]) * float(val)` |

## `simulations.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 116 | K11 | `parametres` | `modifs["n_fish"] = float(modifs.get("n_fish", 1.0)) * float(regl["densite"])` |
| 118 | K11 | `parametres` | `modifs["duration"] = int(round(regl["duration"]))` |
| 132 | K11 | `titre` | `if "densite" in regl and abs(regl["densite"] - 1.0) > 1e-9:` |
| 158 | K11 | `series_journalieres` | `jour = np.floor(frame["t"].to_numpy(dtype=float) + 1e-9).astype(int)` |
| 161 | K11 | `series_journalieres` | `n = np.bincount(jour - jour.min()) if len(jour) else np.array([])` |
| 162 | K11 | `series_journalieres` | `if len(n) >= 2 and n[-1] < 0.5 * np.median(n):` |
| 171 | K11 | `series_journalieres` | `out[cle] = [[int(j), round(float(v), 4)] for j, v in s.items() if math.isfinite(float(v))]` |
| 184 | K11 | `executer` | `return {"indicateurs": ind, "monnaie": cmp.monnaie_de(data) or "", "series": series_journalieres(data["frame"]), "tracabilite": dict(job.get("tracabilite") or {}), "duree_calcul_s": round(float(data["meta"].get("elapsed_s") or 0.0), 1)}` |
| 296 | K12 | `moyennes_bassins` | `out[alias] = sum(vals) / len(vals) if vals else None` |
| 308 | K12 | `groupe` | `m = sum(x) / n if n else None` |
| 309 | K12 | `groupe` | `sd = (math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1)) if n >= 2 and m is not None else None)` |
| 317 | K13 | `analyse` | `diff = gx["moyenne"] - gt["moyenne"]` |
| 319 | K13 | `analyse` | `if abs(gt["moyenne"]) > 1e-12:` |
| 320 | K13 | `analyse` | `out["difference_pct"] = 100.0 * diff / abs(gt["moyenne"])` |
| 322 | K13 | `analyse` | `vt, vx = gt["ecart_type"] ** 2 / gt["n"], gx["ecart_type"] ** 2 / gx["n"]` |
| 323 | K13 | `analyse` | `se_ = math.sqrt(vt + vx)` |
| 325 | K13 | `analyse` | `ddl = (vt + vx) ** 2 / (vt ** 2 / (gt["n"] - 1) + vx ** 2 / (gx["n"] - 1))` |
| 327 | K13 | `analyse` | `out["ic95"] = [diff - q * se_, diff + q * se_]` |
| 328 | K13 | `analyse` | `out["p"] = float(2 * stats.t.sf(abs(diff / se_), ddl))` |
| 394 | K14 | `references` | `r = len(ligne) - len(ligne.lstrip())` |
| 399 | K14 | `references` | `apports[-1] += " " + s` |
| 402 | K14 | `references` | `retrait = 10 ** 6 if apports else -1` |
| 409 | K14 | `references` | `out.append({"id": f"r{len(out) + 1}", "section": section, "sous_section": sous, "titre": titre.strip().rstrip("."), "precision": reste.replace("*", ""), "apports": [a.replace("**", "").replace("*", "") for a in apports], "lien": liens[0] if liens else None, "a_verifier": "à vérifier" in " ".join(lignes)})` |

## `solver.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 17 | G3 | `heun_step` | `y_p = y + dt * k1` |
| 19 | G3 | `heun_step` | `y_new = y + 0.5 * dt * (k1 + k2)` |
| 20 | G3 | `heun_step` | `err = 0.5 * dt * (k2 - k1)` |
| 27 | G2 | `rk4_step` | `k2 = np.asarray(rhs(y + 0.5 * dt * k1), dtype=float)` |
| 28 | G2 | `rk4_step` | `k3 = np.asarray(rhs(y + 0.5 * dt * k2), dtype=float)` |
| 29 | G2 | `rk4_step` | `k4 = np.asarray(rhs(y + dt * k3), dtype=float)` |
| 30 | G2 | `rk4_step` | `return y + dt * (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0` |
| 35 | G2 | `fixed_dt_integrate` | `n = int(round(t_end / dt))` |
| 45 | G4 | `__init__` | `def __init__( self, rhs: Rhs, fallback: Callable[[np.ndarray, float], tuple[np.ndarray, float]], *, rtol: float = 1.0e-7, atol: float = 1.0e-11, dt_max_d: float = 5.0 / 1440.0, dt_floor_d: float = 1.0e-9, observer: Callable[[np.ndarray, np.ndarray, float], None] \| None = None, ) -> None:` |
| 65 | G3 | `__init__` | `self.dt = max(self.dt_min, self.dt_max * 0.25)` |
| 83 | G3 | `advance` | `while dt_total - t > 1e-12:` |
| 84 | G3 | `advance` | `rem = dt_total - t` |
| 89 | G3 | `advance` | `y_p = y + dt * k1` |
| 91 | G3 | `advance` | `y_new = y + 0.5 * dt * (k1 + k2)` |
| 92 | G3 | `advance` | `err = 0.5 * dt * (k2 - k1)` |
| 94 | G3 | `advance` | `scale = self.atol + self.rtol * np.maximum(np.abs(y), np.abs(y_new))` |
| 95 | G3 | `advance` | `en = float(np.max(np.abs(err) / scale))` |
| 107 | G3 | `advance` | `t += dt` |
| 108 | G3 | `advance` | `self.stats["accepted"] += 1` |
| 111 | G3 | `advance` | `fac = 2.0 if en <= 1e-30 else min(2.0, max(0.2, 0.9 * (en ** -0.5)))` |
| 112 | G3 | `advance` | `self.dt = max(self.dt_min, min(self.dt_max, dt * fac))` |
| 114 | G3 | `advance` | `self.stats["rejected"] += 1` |
| 115 | G3 | `advance` | `self.dt = dt * 0.5` |
| 118 | G3 | `advance` | `lost += (1.0 - frac) * rem` |
| 120 | G3 | `advance` | `self.stats["fallback"] += 1` |
| 122 | G3 | `advance` | `self.dt = max(self.dt_min * 16.0, self.dt_max * 0.25)` |
| 124 | G3 | `advance` | `self.stats["fallback_lost_d"] += lost` |
| 125 | G3 | `advance` | `self.last_frac = max(0.0, min(1.0, 1.0 - lost / dt_total))` |

## `sondes.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 101 | O5 | `_ligne_entete` | `a_temps = any(n in _TEMPS + _DATE + _HEURE or any(t in n for t in _TEMPS) for n in noms)` |
| 120 | O5 | `lire` | `brut = brut0.iloc[i + 1:].copy()` |
| 127 | O5 | `lire` | `sep = max((";", "\t", ","), key=tete.count)` |
| 141 | O5 | `lire` | `brut_temps = brut[col_date].astype(str).str.strip() + " " + brut[col_heure].astype(str)` |
| 149 | O5 | `lire` | `mauvaises = [int(k) + i + 2 for k in np.flatnonzero(horo.isna().to_numpy())[:5]]` |
| 174 | O6 | `lire` | `v = (v - 32.0) * 5.0 / 9.0` |
| 187 | O7 | `lire` | `out["o2"] = [p / 100.0 * o2_sat_bk(round(float(t), 1), 0.0 if pd.isna(s) else float(s), P_ATM_KPA) if pd.notna(p) and pd.notna(t) else np.nan for p, t, s in zip(out["o2"], out["temp"], sal)]` |
| 232 | O8 | `resumer` | `pas = min(pas_med[b], 3600.0)` |
| 233 | O8 | `resumer` | `couverture = min(1.0, len(g) * pas / 86400.0)` |
| 234 | O8 | `resumer` | `r: dict[str, Any] = {"bassin": b, "jour": j, "releves": len(g), "pas_min": round(pas_med[b] / 60.0, 1), "couverture": round(couverture, 3)}` |
| 246 | O8 | `resumer` | `r["valeurs"] = ({k: round(v, 2) for k, v in (("o2", r["o2_min"]), ("temp", r["temp_moy"]), ("ph", r["ph_moy"]), ("salinite", r["salinite_moy"])) if not math.isnan(v)} if r["complet"] else {})` |

## `states.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 13 | B1 | `(module)` | `UREA_C_PER_N: float = 12.011 / 28.02` |
| 87 | B2 | `(module)` | `_set_comp(S.TAN, N=1.0, charge=1.0 / 14.0)` |
| 88 | B2 | `(module)` | `_set_comp(S.NO2, N=1.0, COD=-48.0 / 14.0, charge=-1.0 / 14.0)` |
| 89 | B2 | `(module)` | `_set_comp(S.NO3, N=1.0, COD=-64.0 / 14.0, charge=-1.0 / 14.0)` |
| 101 | B2 | `(module)` | `_set_comp(S.N2, N=1.0, COD=-24.0 / 14.0)` |
| 105 | B2 | `(module)` | `_set_comp(S.SO4, S=1.0, COD=0.0, charge=-2.0 / 32.065)` |
| 106 | B2 | `(module)` | `_set_comp(S.H2S, S=1.0, COD=64.0 / 32.065, charge=0.0)` |
| 144 | B3 | `compile_reaction` | `nu[int(st)] -= res / c` |
| 148 | B3 | `compile_reaction` | `bad = [(ELEMENTS[i], float(residuals[i])) for i in range(len(ELEMENTS)) if abs(residuals[i]) > CLOSURE_TOL]` |
| 167 | B5 | `tss_gMS_m3` | `def tss_gMS_m3(y, conv_vss: float = 1.0 / 1.42, conv_ms: float = 0.873, xmin_on: bool = True) -> float:` |
| 176 | B4 | `tss_gMS_m3` | `cod = sum([x for x in (float(v[i]) for i in _PART_IDX) if x > 0.0])` |
| 179 | B4 | `tss_gMS_m3` | `return conv_vss * cod + (xm if xm > 0.0 else 0.0)` |
| 180 | B4 | `tss_gMS_m3` | `return conv_ms * cod` |

## `strategie.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 301 | M1 | `completer` | `g["invest"] = max(0.0, _f(f.get("invest"), g["invest"]))` |
| 303 | M1 | `completer` | `g["duree_ans"] = max(1.0, _f(f.get("duree_ans"), g["duree_ans"]))` |
| 304 | M1 | `completer` | `g["t_par_ouvrier"] = max(0.1, _f(f.get("t_par_ouvrier"), g["t_par_ouvrier"]))` |
| 313 | M1 | `completer` | `g["prix"] = {s: max(0.0, _f(prix.get(s), g["prix"][s])) for s in SYSTEMES}` |
| 331 | M1 | `_f` | `return v if v == v and abs(v) != float("inf") else defaut` |
| 339 | M1 | `_invest` | `return {"nom": str(x.get("nom") or "").strip(), "unite": x.get("unite") if x.get("unite") in UNITES_INVEST else "kg_an", "duree_ans": max(0.0, _f(x.get("duree_ans"))), "montant": {s: max(0.0, _f(m.get(s))) for s in SYSTEMES}, "statut": x.get("statut") if x.get("statut") in STATUTS else "hypothèse", "source": str(x.get("source") or "")}` |
| 351 | M1 | `_intrant` | `return {"nom": str(x.get("nom") or "").strip(), "unite": str(x.get("unite") or ""), "prix": max(0.0, f(x.get("prix"))), "base": x.get("base") if x.get("base") in BASES else "par_kg_poisson", "q": {s: max(0.0, f(q.get(s))) for s in SYSTEMES}, "statut": x.get("statut") if x.get("statut") in STATUTS else "hypothèse", "source": str(x.get("source") or ""), "auto": x.get("auto") if x.get("auto") in ("melasse", "bicarbonate") else ""}` |
| 412 | M2 | `par_kg` | `d = max(1e-9, r.densite_kg_m3)` |
| 413 | M2 | `par_kg` | `out[s] = {"aliment": r.aliment_kg_m3 / d, "kwh": r.kwh_m3 / d, "eau": r.eau_m3_m3 / d, "kg_m3_cycle": d, "survie": r.survie, "fcr": float(r.details.get("fcr", 0.0)), "rdt_t_ha": r.rendement_t_ha or 0.0}` |
| 421 | M3 | `cycles_effectifs` | `vide = max(0.0, float(reg["parametres"].get("jours_vide", 0.0)))` |
| 422 | M3 | `cycles_effectifs` | `plafond = 365.0 / max(1.0, ref.duree_j + vide)` |
| 423 | M3 | `cycles_effectifs` | `return max(0.1, min(float(reg["cycles"].get(s, 1.0)), plafond))` |
| 428 | M4 | `annuite` | `n, r = max(1.0, float(duree_ans)), max(0.0, float(taux_pct)) / 100.0` |
| 429 | M4 | `annuite` | `return 1.0 / n if r <= 0 else r / (1.0 - (1.0 + r) ** -n)` |
| 438 | M5 | `capacite_kg_an` | `m3 = unites[s]["kg_m3_cycle"] * cyc` |
| 439 | M5 | `capacite_kg_an` | `return {"m3": m3, "ha": m3 * prof * 10_000, "kg_an": 1.0}` |
| 444 | M5 | `_par_kg_an` | `return montant if unite == "kg_an" else montant / max(1e-9, cap.get(unite, 1.0))` |
| 456 | M7 | `couts_par_kg` | `poids_kg = max(1e-6, ref.poids_final_g / 1000.0)` |
| 459 | M6 | `couts_par_kg` | `sim = {k: (None if v is None else v / max(1e-9, ref.aliment_kg)) for k, v in (("melasse", ref.melasse_kg), ("bicarbonate", ref.bicarbonate_kg))}` |
| 461 | M6 | `couts_par_kg` | `taux = max(0.0, float(p["taux_interet_pct"])) / 100.0` |
| 469 | M6 | `couts_par_kg` | `calc = {"aliment": u["aliment"], "kwh": u["kwh"], "eau": u["eau"], "alevins": 1.0 / poids_kg / max(0.05, u["survie"])}` |
| 473 | M6 | `couts_par_kg` | `postes[nom] = calc[cle] * prix` |
| 483 | M6 | `couts_par_kg` | `par_kg = {"par_kg_aliment": q * u["aliment"], "par_kg_poisson": q, "par_m3_cycle": q / max(1e-9, u["kg_m3_cycle"]), # q par m³ et par cycle "par_ha_cycle": q / max(1e-9, u["kg_m3_cycle"] * (prof if s in ETANGS else 1.0) * 10_000), }[x["base"]]` |
| 487 | M6 | `couts_par_kg` | `postes[x["nom"]] = postes.get(x["nom"], 0.0) + par_kg * float(x["prix"])` |
| 492 | M6 | `couts_par_kg` | `postes["Investissement (remboursement et intérêts)"] = inv_kg * annuite( p["taux_interet_pct"], f["duree_ans"])` |
| 494 | M6 | `couts_par_kg` | `postes["Entretien"] = inv_kg * p["entretien_pct"] / 100.0` |
| 500 | M6 | `couts_par_kg` | `autres_kg += m` |
| 502 | M6 | `couts_par_kg` | `postes[x["nom"]] = postes.get(x["nom"], 0.0) + m * ( annuite(p["taux_interet_pct"], x["duree_ans"]) + p["entretien_pct"] / 100.0 if amorti else taux)` |
| 504 | M6 | `couts_par_kg` | `cout_ouvrier = p["salaire_mensuel_da"] * 12 * (1 + p["charges_sociales_pct"] / 100.0)` |
| 505 | M6 | `couts_par_kg` | `postes["Main-d'œuvre"] = cout_ouvrier / max(1.0, float(f["t_par_ouvrier"]) * 1000.0)` |
| 506 | M6 | `couts_par_kg` | `out[s] = {"postes": postes, "quantites": qtes, "sources_q": sources_q, "invest_kg_an": inv_kg + autres_kg, "invest_base_kg_an": inv_kg, "cycles": cyc, "capacite_t_ha_an": cap["ha"] / 1000.0 if s in ETANGS else 0.0, "total": sum(postes.values())}` |
| 533 | M8 | `besoins` | `total = sum(max(0.0, float(v)) for v in mix.values()) or 1.0` |
| 534 | M7 | `besoins` | `poids_kg = max(1e-6, ref.poids_final_g / 1000.0)` |
| 538 | M8 | `besoins` | `part = max(0.0, float(mix.get(s, 0.0))) / total` |
| 541 | M7 | `besoins` | `kg, u = tonnes * 1000.0 * part, unites[s]` |
| 542 | M7 | `besoins` | `vol = kg / u["kg_m3_cycle"] / cycles_effectifs(s, reg, ref)` |
| 543 | M7 | `besoins` | `ligne = {"tonnes": kg / 1000, "aliment_t": kg * u["aliment"] / 1000, "gwh": kg * u["kwh"] / 1e6, "eau_mm3": kg * u["eau"] / 1e6, "alevins_m": kg / poids_kg / max(0.05, u["survie"]) / 1e6}` |
| 547 | M7 | `besoins` | `ligne["fois_scenario"] = kg / max(1e-9, ref.biomasse_finale_kg)` |
| 548 | M7 | `besoins` | `ligne["bassins_scenario"] = ligne["fois_scenario"] / cycles_effectifs(s, reg, ref)` |
| 550 | M7 | `besoins` | `ligne["surface_ha"] = vol / (prof * 10_000)` |
| 556 | M7 | `besoins` | `t[c] += x` |
| 557 | M7 | `besoins` | `kg_tot = max(1e-9, tonnes * 1000)` |
| 558 | M7 | `besoins` | `t["usines"] = t["aliment_t"] / max(1.0, float(p["capacite_usine_t"]))` |
| 564 | M7 | `besoins` | `kg = ligne["tonnes"] * 1000` |
| 566 | M7 | `besoins` | `ligne["investissement_mda"] = kg * cpk[s]["invest_kg_an"] / 1e9` |
| 567 | M7 | `besoins` | `t["investissement_mda"] += ligne["investissement_mda"]` |
| 569 | M7 | `besoins` | `postes[nom] = postes.get(nom, 0.0) + kg * da_kg / 1e9` |
| 576 | M7 | `besoins` | `t["cout_total_mda"] = sum(postes.values())` |
| 577 | M7 | `besoins` | `t["ventes_mda"] = kg_tot * p["prix_vente_da_kg"] / 1e9` |
| 578 | M7 | `besoins` | `t["prime_mda"] = kg_tot * p["prime_da_kg"] / 1e9` |
| 579 | M7 | `besoins` | `t["cout_kg"] = t["cout_total_mda"] * 1e9 / kg_tot` |
| 580 | M7 | `besoins` | `t["reste_kg"] = p["prix_vente_da_kg"] - t["cout_kg"]` |
| 581 | M7 | `besoins` | `t["reste_prime_kg"] = t["reste_kg"] + p["prime_da_kg"]` |
| 588 | M8 | `trajectoire` | `a0 = min(int(p.get("annee_actuelle", p["annee_court"] - 1)), int(p["annee_court"]) - 1)` |
| 594 | M8 | `trajectoire` | `out.append((a, t1 + (t2 - t1) * (a - a1) / max(1, a2 - a1)))` |
| 606 | M8 | `fourchette_aliment` | `total = sum(max(0.0, float(v)) for v in mix.values()) or 1.0` |
| 609 | M8 | `fourchette_aliment` | `part = max(0.0, float(mix.get(s, 0.0))) / total` |
| 614 | M8 | `fourchette_aliment` | `a, b = min(f), max(f)` |
| 615 | M8 | `fourchette_aliment` | `lo += tonnes * part * a` |
| 616 | M8 | `fourchette_aliment` | `hi += tonnes * part * b` |

## `systemes.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 344 | L1 | `fcr` | `return self.aliment_kg / max(1e-9, self.biomasse_finale_kg - self.biomasse_initiale_kg)` |
| 355 | L2 | `reference` | `eau = (vol + float(ins.get("water_m3", 0.0)))` |
| 356 | L2 | `reference` | `return Reference( volume_m3=vol, duree_j=float(t[-1] - t[0]), poids_initial_g=float(w[0]), poids_final_g=float(w[-1]), biomasse_initiale_kg=float(bio[0]), biomasse_finale_kg=float(bio[-1]), aliment_kg=float(aliment), kwh=float(ins.get("kwh_aer", 0.0)), eau_m3=eau, survie=float(n[-1] / max(1e-9, n[0])), melasse_kg=float(ins["carbon_product_g"]) / 1000.0 if "carbon_product_g" in ins else None, # Alcalinité dosée (éq) en NaHCO3 : 84,007 g par équivalent. bicarbonate_kg=float(ins["alk_eq"]) * 0.084007 if "alk_eq" in ins else None)` |
| 380 | L2 | `par_kg` | `return x / max(1e-9, self.densite_kg_m3)` |
| 390 | L4 | `_ras` | `poissons = dens / (ref.poids_final_g / 1000.0) / surv` |
| 391 | L4 | `_ras` | `gain = dens - poissons * ref.poids_initial_g / 1000.0` |
| 392 | L3 | `_ras` | `aliment = gain * fcr # kg d'aliment par m³ de bassin` |
| 394 | L3 | `_ras` | `aliment_j = aliment / max(1e-9, ref.duree_j)` |
| 395 | L3 | `_ras` | `q_m3_s = h["debit_l_min_par_kg_j"] * aliment_j / 1000.0 / 60.0` |
| 396 | L3 | `_ras` | `kw_pompe = G * q_m3_s * h["hauteur_pompe_m"] / h["rendement_pompe"]` |
| 397 | L3 | `_ras` | `kwh_pompe = kw_pompe * 24.0 * ref.duree_j` |
| 399 | L3 | `_ras` | `kwh_o2 = aliment * h["o2_par_kg_aliment"] / h["kg_o2_par_kwh"] if aere else 0.0` |
| 400 | L3 | `_ras` | `eau = 1.0 + h["eau_neuve_ras"] * ref.duree_j` |
| 401 | L3 | `_ras` | `return Resultat(dens, poissons, surv, aliment, kwh_pompe + kwh_o2, eau, details={"kwh_pompage": kwh_pompe, "kwh_oxygene": kwh_o2, "fcr": fcr, "renouvellements_h": q_m3_s * 3600.0})` |
| 410 | L4 | `_etang` | `dens = rdt * 1000.0 / (M3_PAR_HA * prof) # kg/m³` |
| 411 | L4 | `_etang` | `poissons = dens / (ref.poids_final_g / 1000.0) / surv` |
| 412 | L4 | `_etang` | `gain = dens - poissons * ref.poids_initial_g / 1000.0` |
| 413 | L4 | `_etang` | `aliment = gain * fcr` |
| 415 | L4 | `_etang` | `pertes_m_j = (h["evaporation_mm_j"] + h["infiltration_mm_j"]) / 1000.0` |
| 416 | L4 | `_etang` | `eau = 1.0 + (pertes_m_j / prof + h["renouvellement_etang"]) * ref.duree_j` |
| 417 | L4 | `_etang` | `kwh_pompage = eau * G * h["hauteur_pompage_etang_m"] / h["rendement_pompe"] / 3600.0` |
| 420 | L4 | `_etang` | `kwh_aer = h["aerateur_kw_ha"] / (M3_PAR_HA * prof) * h["aerateur_h_j"] * ref.duree_j` |
| 421 | L4 | `_etang` | `return Resultat(dens, poissons, surv, aliment, kwh_pompage + kwh_aer, eau, rendement_t_ha=rdt, details={"kwh_pompage": kwh_pompage, "kwh_aerateurs": kwh_aer, "fcr": fcr})` |
| 426 | L5 | `_biofloc` | `v = max(1e-9, ref.volume_m3)` |
| 427 | L5 | `_biofloc` | `return Resultat(ref.biomasse_finale_kg / v, ref.biomasse_initiale_kg / (ref.poids_initial_g / 1000.0) / v, ref.survie, ref.aliment_kg / v, ref.kwh / v, ref.eau_m3 / v, details={"fcr": ref.fcr})` |
| 447 | L5 | `(module)` | `LIGNES = ( ("Indice de conversion utilisé (kg d'aliment/kg produit)", lambda r, p: r.details["fcr"], 2), ("Densité à la récolte (kg/m³)", lambda r, p: r.densite_kg_m3, 1), ("Rendement (t/ha)", lambda r, p: r.rendement_t_ha, 1), ("Survie (%)", lambda r, p: 100.0 * r.survie, 0), ("Poissons mis en charge (par m³)", lambda r, p: r.poissons_m3, 1), ("Aliment par kg de poisson (kg/kg)", lambda r, p: r.par_kg(r.aliment_kg_m3), 2), ("Électricité par kg de poisson (kWh/kg)", lambda r, p: r.par_kg(r.kwh_m3), 2), ("Eau par kg de poisson (m³/kg)", lambda r, p: r.par_kg(r.eau_m3_m3), 2), ("Volume d'eau d'é` |
| 480 | L5 | `tableau` | `out[lib][s] = (vals[1], min(vals), max(vals))` |

## `terrain.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 45 | O1 | `(module)` | `MESURES: tuple[Mesure, ...] = ( Mesure("temp", "Température", "°C", 5.0, 45.0, "Eau", 0.1, "temp"), Mesure("o2", "Oxygène dissous", "mg/L", 0.0, 25.0, "Eau", 0.1, "o2", aide="Mesure du matin avant aération renforcée = la plus basse de la journée."), Mesure("ph", "pH", "", 3.0, 11.0, "Eau", 0.01, "ph"), Mesure("tan", "Azote ammoniacal total (TAN)", "mg N/L", 0.0, 100.0, "Azote", 0.01, "tan", aide="NH₄⁺ + NH₃ exprimé en azote. Un résultat en mg NH₄⁺/L se divise par 1,29."), Mesure("no2", "Nitrite", "mg N/L", 0.0, 100.0, "Azote", 0.01, "no2", aide="En azote. Un résultat en mg NO₂⁻/L se divise par` |
| 114 | O1 | `(module)` | `REPERES = { "o2": ("<", 3.0, "hypoxie (seuil du pilote)"), "no2": (">", 2.0, "nitrite chronique (seuil du pilote)"), "tss": (">", 500.0, "branchies gênées et appétit en baisse : purger (haut de la plage conseillée)"), "imhoff": (">", 50.0, "floc trop chargé : purger (audit terrain)"), "alk": ("<", 1.6 * MG_CACO3_PAR_EQ, "alcalinité basse : tamponner (seuil du pilote)"), "po4": ("<", 0.05, "phosphore limitant (seuil du pilote)"), "co2": (">", 20.0, "CO₂ élevé : gêne respiratoire, renforcez l'aération ou le dégazage"), "nh3_libre": (">", 0.08, "NH₃ libre toxique (seuil du pilote)"), # Tilapia du` |
| 208 | O2 | `nh3_libre` | `return tan / (1.0 + 10.0 ** (pka_nh4(temp) - ph))` |
| 249 | O3 | `sauts` | `jours = [k for k in avant if j - recul <= k < j and avant[k].get(cle) is not None]` |
| 252 | O3 | `sauts` | `p = float(avant[max(jours)][cle])` |
| 255 | O3 | `sauts` | `etrange = max(v, p) >= mini and (v > f * p or p > f * v)` |
| 257 | O3 | `sauts` | `etrange = abs(v - p) > float(regle[1:])` |
| 259 | O3 | `sauts` | `etrange = v < p * (1.0 + float(regle[:-1]) / 100.0)` |
| 262 | O3 | `sauts` | `out.append(f"{m.libelle} : {v:g} contre {p:g} au jour {max(jours)}")` |
| 300 | O4 | `note_le` | `age = max(0.0, float(age_s)) if age_s is not None and math.isfinite(float(age_s)) else 0.0` |
| 301 | O4 | `note_le` | `return (datetime.now(timezone.utc) - timedelta(seconds=min(age, 400 * 86400.0)) ).isoformat(timespec="seconds")` |
| 397 | O4 | `observations_calage` | `t_d = float((r["jour"] - debut).days)` |
| 403 | O4 | `observations_calage` | `obs[m.cle_calage] = float(r[m.cle]) * m.facteur_calage` |
| 460 | O4 | `lire_fichier` | `lignes = [i + 2 for i in df.index[df["jour"].isna()]]` |
| 477 | O4 | `importer` | `try:` |
| 480 | O4 | `importer` | `erreurs.append(f"ligne {i + 2} : {exc}")` |
| 486 | O4 | `importer` | `n = sum(enregistrer(b, j, v, par=par, source="import", remarque=rem, path=path) for b, j, v, rem in lots)` |
