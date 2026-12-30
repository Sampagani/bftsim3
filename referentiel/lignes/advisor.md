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
