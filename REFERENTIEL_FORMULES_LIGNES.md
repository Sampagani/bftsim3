# Lignes de calcul du code, une par une

Annexe de `REFERENTIEL_FORMULES.md`. Ce fichier est **extrait automatiquement** du code Python de BFTSim : 1535 lignes de calcul dans 40 fichiers. Le code est copié tel quel.

- **Ligne** : numéro dans le fichier, au 28 décembre 2026.
- **N°** : numéro de la formule expliquée dans `REFERENTIEL_FORMULES.md`. « gestion » = texte, date, compteur ou affichage.
- Est comptée comme « ligne de calcul » toute ligne avec une opération (+, −, ×, ÷, puissance) ou une fonction comme min, max, somme, exponentielle. Des lignes de texte peuvent donc apparaître.
- Les lignes très longues sont coupées à 600 signes, avec « … » à la fin.
- Les calculs en TypeScript (téléphone, sites) sont dans la partie 4 de `REFERENTIEL_FORMULES.md`.

| Fichier | Lignes de calcul |
|---|---|
| [`chemistry.py`](#chemistrypy) | 97 |
| [`states.py`](#statespy) | 13 |
| [`biology.py`](#biologypy) | 95 |
| [`env.py`](#envpy) | 57 |
| [`fish.py`](#fishpy) | 271 |
| [`engine.py`](#enginepy) | 244 |
| [`solver.py`](#solverpy) | 29 |
| [`advisor.py`](#advisorpy) | 67 |
| [`economics.py`](#economicspy) | 25 |
| [`scenario.py`](#scenariopy) | 12 |
| [`calib.py`](#calibpy) | 20 |
| [`calage.py`](#calagepy) | 44 |
| [`simulations.py`](#simulationspy) | 22 |
| [`comparaison.py`](#comparaisonpy) | 13 |
| [`etudes.py`](#etudespy) | 13 |
| [`fiches.py`](#fichespy) | 5 |
| [`systemes.py`](#systemespy) | 27 |
| [`strategie.py`](#strategiepy) | 60 |
| [`ferme.py`](#fermepy) | 97 |
| [`terrain.py`](#terrainpy) | 17 |
| [`sondes.py`](#sondespy) | 12 |
| [`suivi.py`](#suivipy) | 14 |
| [`aliments.py`](#alimentspy) | 6 |
| [`catalogue.py`](#cataloguepy) | 7 |
| [`calculatrices.py`](#calculatricespy) | 18 |
| [`dashboard_advanced.py`](#dashboard_advancedpy) | 188 |
| [`admin.py`](#adminpy) | 10 |
| [`api.py`](#apipy) | 3 |
| [`api_dashboard.py`](#api_dashboardpy) | 2 |
| [`app.py`](#apppy) | 1 |
| [`comptes.py`](#comptespy) | 3 |
| [`guide.py`](#guidepy) | 6 |
| [`jobs.py`](#jobspy) | 7 |
| [`journal_mobile.py`](#journal_mobilepy) | 11 |
| [`libelles.py`](#libellespy) | 1 |
| [`limite.py`](#limitepy) | 3 |
| [`recherche.py`](#recherchepy) | 4 |
| [`reglages_web.py`](#reglages_webpy) | 1 |
| [`resultats.py`](#resultatspy) | 8 |
| [`scenarios_exemples.py`](#scenarios_exemplespy) | 2 |

## chemistry.py

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 14 | A1 | `_LN10: float = math.log(10.0)` |

**`seawater_density_kg_L`**

| Ligne | N° | Code |
|---|---|---|
| 38 | A2 | `s = max(0.0, float(sal_ppt))` |
| 39 | A2 | `rho0 = (999.842594 + 6.793952e-2 * t - 9.095290e-3 * t**2 + 1.001685e-4 * t**3 - 1.120083e-6 * t**4 + 6.536332e-9 * t**5)` |
| 42 | A2 | `return rho0 * 1e-3` |
| 43 | A2 | `a = 8.24493e-1 - 4.0899e-3 * t + 7.6438e-5 * t**2 - 8.2467e-7 * t**3 + 5.3875e-9 * t**4` |
| 44 | A2 | `b = -5.72466e-3 + 1.0227e-4 * t - 1.6546e-6 * t**2` |
| 46 | A2 | `return (rho0 + a * s + b * (s ** 1.5) + c * (s * s)) * 1e-3` |

**`carbonate_k`**

| Ligne | N° | Code |
|---|---|---|
| 52 | A3 | `tk = float(t_c) + 273.15` |
| 53 | A3 | `s = max(0.0, float(sal_ppt))` |
| 54 | A3 | `pk1 = 3404.71 / tk + 0.032786 * tk - 14.8435` |
| 55 | A3 | `pk2 = 2902.39 / tk + 0.02379 * tk - 6.4980` |
| 56 | A3 | `pkw = 4470.99 / tk - 6.0875 + 0.01706 * tk` |
| 58 | A3 | `r = math.sqrt(s)` |
| 59 | A3 | `ln_tk = math.log(tk)` |
| 60 | A3 | `pk1 += (13.4051 * r + 0.03185 * s - 5.218e-5 * s * s + (-531.095 * r - 5.7789 * s) / tk - 2.0663 * r * ln_tk)` |
| 62 | A3 | `pk2 += (21.5724 * r + 0.1212 * s - 3.714e-4 * s * s + (-798.292 * r - 18.951 * s) / tk - 3.403 * r * ln_tk)` |
| 64 | A3 | `dln = (-5.977 + 118.67 / tk + 1.0495 * ln_tk) * r - 0.01615 * s` |
| 65 | A3 | `pkw -= dln / _LN10` |
| 66 | A3 | `return 10.0 ** (-pk1), 10.0 ** (-pk2), 10.0 ** (-pkw)` |

**`phosphate_k`**

| Ligne | N° | Code |
|---|---|---|
| 72 | A4 | `tk = float(t_c) + 273.15` |
| 73 | A4 | `s = max(0.0, float(sal_ppt))` |
| 74 | A4 | `r = math.sqrt(s)` |
| 75 | A4 | `ln_tk = math.log(tk)` |
| 76 | A4 | `k1p = math.exp(-4576.752 / tk + 115.525 - 18.453 * ln_tk + (-106.736 / tk + 0.69171) * r + (-0.65643 / tk - 0.01844) * s)` |
| 78 | A4 | `k2p = math.exp(-8814.715 / tk + 172.0883 - 27.927 * ln_tk + (-160.340 / tk + 1.3566) * r + (0.37335 / tk - 0.05778) * s)` |
| 80 | A4 | `k3p = math.exp(-3070.75 / tk - 18.141 + (17.27039 / tk + 2.81197) * r + (-44.99486 / tk - 0.09984) * s)` |

**`borate_kb`**

| Ligne | N° | Code |
|---|---|---|
| 88 | A5 | `tk = float(t_c) + 273.15` |
| 89 | A5 | `s = max(0.0, float(sal_ppt))` |
| 90 | A5 | `r = math.sqrt(s)` |
| 91 | A5 | `ln_kb = ((-8966.9 - 2890.53 * r - 77.942 * s + 1.728 * s * r - 0.0996 * s * s) / tk + 148.0248 + 137.1942 * r + 1.62142 * s + (-24.4344 - 25.085 * r - 0.2474 * s) * math.log(tk) + 0.053105 * r * tk)` |
| 94 | A5 | `return math.exp(ln_kb)` |

**`_solve_newton_core`**

| Ligne | N° | Code |
|---|---|---|
| 106 | A6 | `alk = alk_eq_m3 * 1e-3` |
| 107 | A6 | `dic = dic_gC_m3 / (MOLAR_MASS_C * 1000.0)` |
| 110 | A6 | `po4_mol = po4_gP_m3 / MOLAR_MASS_P * 1e-3 if po4_gP_m3 > 0.0 else 0.0` |
| 113 | A6 | `ap, bp, cp = kp1, kp1 * kp2, kp1 * kp2 * kp3` |
| 119 | A6 | `tb = _BORON_MOL_KG_35 * (sal_ppt / 35.0) * rho` |
| 126 | A7 | `k12 = k1 * k2` |
| 128 | A7 | `h = math.exp(-_LN10 * ph)` |
| 129 | A7 | `h2 = h * h` |
| 130 | A7 | `den = h2 + k1 * h + k12` |
| 131 | A7 | `f = dic * (k1 * h + 2.0 * k12) / den + kw / h - h - alk` |
| 132 | A7 | `df_dh_neg = dic * (k1 * h2 + 4.0 * k12 * h + k1 * k12) / (den * den) + kw / h2 + 1.0` |
| 135 | A7 | `h3 = h2 * h` |
| 136 | A7 | `den_p = h3 + ap * h2 + bp * h + cp` |
| 137 | A7 | `f += po4_mol * (ap * h2 + 2.0 * bp * h + 3.0 * cp) / den_p` |
| 138 | A7 | `df_dh_neg += po4_mol * (ap * h2 * h2 + 4.0 * bp * h3 + (9.0 * cp + ap * bp) * h2 + 4.0 * ap * cp * h + bp * cp) / (den_p * den_p)` |
| 141 | A7 | `hk = h + kb` |
| 142 | A7 | `f += tb * kb / hk` |
| 143 | A7 | `df_dh_neg += tb * kb / (hk * hk)` |
| 145 | A7 | `df_dph = _LN10 * h * df_dh_neg` |
| 147 | A7 | `if df_dph > 0.0 and abs(f) / df_dph < 1e-13:` |
| 154 | A7 | `cand = ph - f / df_dph if df_dph > 1e-30 else 0.5 * (lo + hi)` |
| 156 | A7 | `if abs(cand - ph) < 1e-12:` |
| 161 | A7 | `ph = 0.5 * (lo + hi)` |
| 162 | A7 | `if hi - lo < 1e-12:` |
| 168 | A8 | `h = math.exp(-_LN10 * ph)` |
| 169 | A8 | `den = 1.0 + k1 / h + k12 / (h * h)` |
| 170 | A8 | `co2_mol_l = dic / den` |
| 171 | A8 | `return Carbonate( ph=ph, co2_free_gC_m3=co2_mol_l * 1000.0 * MOLAR_MASS_C, hco3_mol_m3=dic * (k1 / h) / den * 1000.0, co3_mol_m3=dic * (k12 / (h * h)) / den * 1000.0, )` |

**`speciate_newton`**

| Ligne | N° | Code |
|---|---|---|
| 201 | A9 | `alk = max(0.0, float(alk_eq_m3))` |
| 202 | A9 | `dic = max(0.0, float(dic_gC_m3))` |
| 204 | A9 | `sal = max(0.0, float(sal_ppt))` |
| 205 | A9 | `po4 = max(0.0, float(po4_gP_m3))` |

**`alk_titree`**

| Ligne | N° | Code |
|---|---|---|
| 220 | A10 | `return float(alk_model_eq_m3) - max(0.0, float(po4_gP_m3)) / MOLAR_MASS_P` |

**`alk_modele`**

| Ligne | N° | Code |
|---|---|---|
| 225 | A10 | `return float(alk_titree_eq_m3) + max(0.0, float(po4_gP_m3)) / MOLAR_MASS_P` |

**`pka_nh4`**

| Ligne | N° | Code |
|---|---|---|
| 230 | A11 | `pka = 0.09018 + 2729.92 / (t_c + 273.15)` |
| 231 | A11 | `s = max(0.0, sal_ppt)` |
| 234 | A11 | `ionic = 19.9273 * s / (1000.0 - 1.005109 * s)` |
| 235 | A11 | `return pka + (0.1552 - 0.0003142 * t_c) * ionic` |

**`pka_hno2`**

| Ligne | N° | Code |
|---|---|---|
| 240 | A12 | `pka = 2300.0 / ((t_c + 273.15) * _LN10)` |
| 241 | A12 | `s = max(0.0, sal_ppt)` |
| 242 | A12 | `return pka - 0.27 * (s / 35.0) if s > 0.0 else pka` |

**`pka_h2s`**

| Ligne | N° | Code |
|---|---|---|
| 248 | A13 | `s = max(0.0, float(sal_ppt))` |
| 249 | A13 | `return 7.04 - 0.012 * (float(t_c) - 25.0) - 0.15 * (s / 35.0)` |

**`_pwv_atm`**

| Ligne | N° | Code |
|---|---|---|
| 253 | A14 | `return math.exp(11.8571 - 3840.70 / tk - 216961.0 / (tk * tk))` |

**`o2_sat_bk`**

| Ligne | N° | Code |
|---|---|---|
| 259 | A15 | `tk = t_c + 273.15` |
| 260 | A15 | `ln_c0 = (-139.34411 + 1.575701e5 / tk - 6.642308e7 / tk**2 + 1.243800e10 / tk**3 - 8.621949e11 / tk**4)` |
| 262 | A15 | `s = max(0.0, sal_ppt)` |
| 263 | A15 | `ln_fs = -s * (0.017674 - 10.754 / tk + 2140.7 / tk**2)` |
| 265 | A15 | `p_atm = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)` |
| 266 | A15 | `theta = 0.000975 - 1.426e-5 * t_c + 6.436e-8 * t_c**2` |
| 267 | A15 | `f_p = ((p_atm - p_wv) / (1.0 - p_wv)) * ((1.0 - theta * p_atm) / (1.0 - theta))` |
| 268 | A15 | `return math.exp(ln_c0 + ln_fs) * f_p` |

**`co2_sat_weiss`**

| Ligne | N° | Code |
|---|---|---|
| 275 | A16 | `tk = t_c + 273.15` |
| 276 | A16 | `t100 = tk / 100.0` |
| 277 | A16 | `s = max(0.0, sal_ppt)` |
| 278 | A16 | `ln_k0 = (-58.0931 + 90.5069 / t100 + 22.2940 * math.log(t100) + s * (0.027766 - 0.025888 * t100 + 0.0050578 * t100**2))` |
| 281 | A16 | `p_atm = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)` |
| 282 | A16 | `p_co2_atm = (co2_ppm * 1e-6) * (p_atm - p_wv)` |
| 283 | A16 | `return math.exp(ln_k0) * p_co2_atm * 1000.0 * MOLAR_MASS_C` |

**`n2_sat_he`**

| Ligne | N° | Code |
|---|---|---|
| 289 | A17 | `tk = t_c + 273.15` |
| 290 | A17 | `ts = math.log((298.15 - t_c) / tk)` |
| 291 | A17 | `s = max(0.0, sal_ppt)` |
| 292 | A17 | `ln_c = (6.42931 + 2.92704 * ts + 4.32531 * ts**2 + 4.69149 * ts**3 + s * (-7.44129e-3 - 8.02566e-3 * ts - 1.46775e-2 * ts**2))` |
| 295 | A17 | `p = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)` |
| 296 | A17 | `f_p = (p - p_wv) / (1.0 - p_wv)` |
| 298 | A17 | `return math.exp(ln_c) * rho * (MOLAR_MASS_N2 / 1000.0) * f_p` |

## states.py

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 13 | B1 | `UREA_C_PER_N: float = 12.011 / 28.02` |
| 87 | B2 | `_set_comp(S.TAN,      N=1.0, charge=1.0 / 14.0)` |
| 88 | B2 | `_set_comp(S.NO2,      N=1.0, COD=-48.0 / 14.0, charge=-1.0 / 14.0)` |
| 89 | B2 | `_set_comp(S.NO3,      N=1.0, COD=-64.0 / 14.0, charge=-1.0 / 14.0)` |
| 101 | B2 | `_set_comp(S.N2,       N=1.0, COD=-24.0 / 14.0)` |
| 105 | B2 | `_set_comp(S.SO4,      S=1.0, COD=0.0, charge=-2.0 / 32.065)` |
| 106 | B2 | `_set_comp(S.H2S,      S=1.0, COD=64.0 / 32.065, charge=0.0)` |

**`compile_reaction`**

| Ligne | N° | Code |
|---|---|---|
| 143 | B3 | `res = float(COMP[ei, :] @ nu)` |
| 144 | B3 | `nu[int(st)] -= res / c` |
| 146 | B3 | `residuals = np.zeros(len(ELEMENTS), dtype=float) if external else (COMP @ nu)` |

**`tss_gMS_m3`**

| Ligne | N° | Code |
|---|---|---|
| 176 | B4 | `cod = sum([x for x in (float(v[i]) for i in _PART_IDX) if x > 0.0])` |
| 179 | B4 | `return conv_vss * cod + (xm if xm > 0.0 else 0.0)` |
| 180 | B4 | `return conv_ms * cod` |

## biology.py

**`BioParams`**

| Ligne | N° | Code |
|---|---|---|
| 138 | C2 | `tau_dose: float = 1.0 / 24.0` |
| 150 | C2 | `conv_COD_VSS: float = 1.0 / 1.42` |

**`pression_altitude_kpa`**

| Ligne | N° | Code |
|---|---|---|
| 157 | C1 | `return 101.325 * (1.0 - 2.25577e-5 * float(altitude_m)) ** 5.25588` |

**`carbon_ratio_assimilation_totale`**

| Ligne | N° | Code |
|---|---|---|
| 166 | C3 | `return 1.0 / (p.Y_H_mel * ((1.0 - p.f_EPS) * n_xh + p.f_EPS * n_eps))` |

**`_monod`**

| Ligne | N° | Code |
|---|---|---|
| 170 | C4 | `return c / (k + c) if c > 0.0 else 0.0` |

**`BioSystem.__init__`**

| Ligne | N° | Code |
|---|---|---|
| 188 | C5 | `ph_opt = 0.5 * (p.pH_lo_nit + p.pH_hi_nit)` |
| 189 | C5 | `self._norm_ph = 1.0 / (1.0 + 10.0 ** (p.pH_lo_nit - ph_opt) + 10.0 ** (ph_opt - p.pH_hi_nit))` |
| 196 | C6 | `specs: list[tuple[str, CompiledReaction]] = [ ("het_growth_ss", compile_reaction( "het_growth_ss", {S.SS: -1.0 / p.Y_H, S.XH: 1.0 - p.f_EPS, S.XEPS: p.f_EPS}, closes_bio, (S.SS, S.TAN, S.O2, S.PO4, S.ALK))), ("het_growth_mel", compile_reaction( "het_growth_mel", {S.SMEL: -1.0 / p.Y_H_mel, S.XH: 1.0 - p.f_EPS, S.XEPS: p.f_EPS}, closes_bio, (S.SMEL, S.TAN, S.O2, S.PO4, S.ALK))), ("het_decay_min", compile_reaction( "het_decay_min", {S.XH: -1.0}, closes_bio, (S.XH, S.O2))), ("het_decay_xs", compile_reaction( "het_decay_xs", {S.XH: -1.0, S.XS: 1.0}, closes_bio, (S.XH,))), ("het_decay_xi", compile_r …` |

**`BioSystem.set_fish_tan_load`**

| Ligne | N° | Code |
|---|---|---|
| 283 | C7 | `self._tan_load_macro = max(0.0, float(tan_load_gN_m3_d))` |

**`BioSystem.carbon_pulse`**

| Ligne | N° | Code |
|---|---|---|
| 288 | C8 | `o2 = max(0.0, float(y[S.O2]))` |
| 289 | C8 | `f_o2_c = min(1.0, max(0.0, (o2 - p.DO_min_carbone) / p.ramp_o2_carbone)) if p.DO_min_carbone > 0.0 else 1.0` |
| 290 | C8 | `cod = p.carbon_ratio * max(0.0, float(tan_load_gN_m3_d)) * interval_d * f_o2_c` |

**`BioSystem.rates`**

| Ligne | N° | Code |
|---|---|---|
| 305 | C9 | `tan = max(0.0, v[S.TAN])` |
| 306 | C9 | `no2 = max(0.0, v[S.NO2])` |
| 307 | C9 | `no3 = max(0.0, v[S.NO3])` |
| 308 | C9 | `o2 = max(0.0, v[S.O2])` |
| 309 | C9 | `alk = max(0.0, v[S.ALK])` |
| 310 | C9 | `dic = max(0.0, v[S.DIC])` |
| 311 | C9 | `ss = max(0.0, v[S.SS])` |
| 312 | C9 | `smel = max(0.0, v[S.SMEL])` |
| 313 | C9 | `xh = max(0.0, v[S.XH])` |
| 314 | C9 | `xs = max(0.0, v[S.XS])` |
| 315 | C9 | `xeps = max(0.0, v[S.XEPS])` |
| 316 | C9 | `xalg = max(0.0, v[S.XALG])` |
| 317 | C9 | `xaob = max(0.0, v[S.XAOB])` |
| 318 | C9 | `xnob = max(0.0, v[S.XNOB])` |
| 319 | C9 | `n2 = max(0.0, v[S.N2])` |
| 320 | C9 | `urea = max(0.0, v[S.UREA])` |
| 321 | C9 | `po4 = max(0.0, v[S.PO4])` |
| 322 | C9 | `sal_ppt = max(0.0, v[S.SAL]) * 1e-3` |
| 323 | C9 | `depth = max(0.05, v[S.DEPTH])` |
| 325 | C9 | `par = max(0.0, v[S.PAR])` |
| 329 | C10 | `f_nh3 = 1.0 / (1.0 + 10.0 ** (pka_nh4(tc, sal_ppt) - ph))` |
| 330 | C10 | `fa = tan * f_nh3` |
| 331 | C10 | `fna = no2 / (1.0 + (10.0 ** (-pka_hno2(tc, sal_ppt))) * (10.0 ** ph))` |
| 338 | C11 | `v_t = ((tc - p.T_min_bact) / (p.T_opt_bact - p.T_min_bact) if tc < p.T_opt_bact else (p.T_max_bact - tc) / (p.T_max_bact - p.T_opt_bact))` |
| 340 | C11 | `ft_h = (v_t ** p.b_T_bact) * math.exp(p.b_T_bact * (1.0 - v_t))` |
| 342 | C12 | `f_prob = 1.0 + p.k_probiotic * math.log10(p.probiotic_cfu_ml / max(1.0, p.probiotic_ref_cfu))` |
| 345 | C12 | `f_prob_nit = (1.0 + p.k_probiotic_nit * math.log10(p.probiotic_cfu_ml / max(1.0, p.probiotic_ref_cfu)) if p.probiotic_cfu_ml > p.probiotic_ref_cfu else 1.0)` |
| 348 | C13 | `den_s = p.K_S + ss + smel` |
| 349 | C13 | `lim_h = (ft_h * f_prob * p.mu_max_H * _monod(tan, p.K_NH4_H) * _monod(o2, p.K_O2_H) * _monod(po4, p.K_PO4_het) * xh)` |
| 351 | C13 | `r_het_ss = lim_h * (ss / den_s) if (ss > 0.0 and alk > 0.0) else 0.0` |
| 352 | C13 | `r_het_mel = lim_h * (smel / den_s) if (smel > 0.0 and alk > 0.0) else 0.0` |
| 353 | C14 | `r_het_dec = ft_h * p.b_H * xh` |
| 354 | C14 | `f_ox = min(1.0, o2 / p.ramp_o2_dmin)` |
| 355 | C14 | `r_het_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_het_dec * f_ox if xh > 0.0 else 0.0` |
| 356 | C14 | `r_het_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_het_dec if xh > 0.0 else 0.0` |
| 357 | C14 | `r_het_dxi = p.f_XI * r_het_dec if xh > 0.0 else 0.0` |
| 358 | C14 | `r_eps_dmin = ft_h * p.b_EPS * xeps * f_ox if xeps > 0.0 else 0.0` |
| 359 | C15 | `r_hyd = ft_h * p.k_H * (xs / (p.K_X * xh + xs)) * xh if (xs > 0.0 and xh > 0.0) else 0.0` |
| 360 | C16 | `xf = max(0.0, v[S.XF])` |
| 361 | C16 | `r_hyd_xf = (ft_h * p.k_H_XF * (xf / (p.K_X * xh + xf)) * xh * _monod(tan, p.K_NH4_H) * _monod(po4, p.K_PO4_het) if (xf > 0.0 and xh > 0.0 and tan > 0.0 and po4 > 0.0 and alk > 0.0) else 0.0)` |
| 364 | C17 | `r_urea = ft_h * p.k_urea * urea if urea > 0.0 else 0.0` |
| 365 | C18 | `r_denit = (ft_h * p.q_den * _monod(no3, p.K_NO3) * (p.K_O2_den / (p.K_O2_den + o2)) * _monod(ss, p.K_S) * _monod(po4, p.K_PO4_het) * xh) if (no3 > 0.0 and xh > 0.0 and ss > 0.0) else 0.0` |
| 369 | C19 | `ft_n = p.theta_nit ** (tc - p.T_ref_nit)` |
| 370 | C19 | `ft_n_nob = p.theta_nit_NOB ** (tc - p.T_ref_nit)` |
| 371 | C19 | `f_nit_hi = (1.0 if tc <= p.T_opt_nit_hi else (max(0.0, (p.T_max_nit - tc) / (p.T_max_nit - p.T_opt_nit_hi)) ** 2))` |
| 373 | C19 | `f_alg_hi = (1.0 if tc <= p.T_opt_alg_hi else (max(0.0, (p.T_max_alg - tc) / (p.T_max_alg - p.T_opt_alg_hi)) ** 2))` |
| 375 | C20 | `f_ph_nit = min(1.0, (1.0 / (1.0 + 10.0 ** (p.pH_lo_nit - ph) + 10.0 ** (ph - p.pH_hi_nit))) / self._norm_ph)` |
| 376 | C21 | `r_aob = (p.mu_max_AOB * f_prob_nit * ft_n * f_nit_hi * f_ph_nit / (1.0 + (fa / p.K_I_FA_AOB) ** p.n_hill_fa) * _monod(tan, p.K_NH4_AOB) * _monod(o2, p.K_O2_AOB) * _monod(alk, p.K_ALK) * _monod(po4, p.K_PO4_nit) * xaob) if (tan > 0.0 and o2 > 0.0 and xaob > 0.0 and po4 > 0.0 and alk > 0.0 and dic > 0.0 and f_nit_hi > 0.0) else 0.0` |
| 379 | C22 | `r_nob = (p.mu_max_NOB * f_prob_nit * ft_n_nob * f_nit_hi * f_ph_nit / ((1.0 + fa / p.K_I_FA_NOB) * (1.0 + fna / p.K_I_FNA)) * _monod(no2, p.K_NO2_NOB) * _monod(o2, p.K_O2_NOB) * _monod(po4, p.K_PO4_nit) * xnob) if (no2 > 0.0 and o2 > 0.0 and xnob > 0.0 and po4 > 0.0 and dic > 0.0 and f_nit_hi > 0.0) else 0.0` |
| 383 | C23 | `r_aob_dec = ft_n * p.b_AOB * xaob` |
| 384 | C23 | `r_aob_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_aob_dec * f_ox if xaob > 0.0 else 0.0` |
| 385 | C23 | `r_aob_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_aob_dec if xaob > 0.0 else 0.0` |
| 386 | C23 | `r_aob_dxi = p.f_XI * r_aob_dec if xaob > 0.0 else 0.0` |
| 387 | C23 | `r_nob_dec = ft_n_nob * p.b_NOB * xnob` |
| 388 | C23 | `r_nob_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_nob_dec * f_ox if xnob > 0.0 else 0.0` |
| 389 | C23 | `r_nob_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_nob_dec if xnob > 0.0 else 0.0` |
| 390 | C23 | `r_nob_dxi = p.f_XI * r_nob_dec if xnob > 0.0 else 0.0` |
| 393 | C24 | `n_tot = tan + no3` |
| 395 | C24 | `tau = (p.k_light_bg + p.k_light_tss * tss) * depth` |
| 396 | C24 | `par_eff = par * (-math.expm1(-tau) / tau) if tau > 1e-6 else par` |
| 397 | C24 | `mu_alg = (p.mu_max_ALG * f_alg_hi * _monod(n_tot, p.K_N_ALG) * _monod(carb.co2_free_gC_m3, p.K_CO2_ALG) * _monod(par_eff, p.K_I_ALG) * (p.Q_10_ALG ** ((tc - 20.0) / 10.0)) * _monod(po4, p.K_PO4_alg) * xalg)` |
| 400 | C24 | `r_alg_nh4 = mu_alg * (tan / n_tot) if (tan > 0.0 and alk > 0.0) else 0.0` |
| 401 | C24 | `r_alg_no3 = mu_alg * (no3 / n_tot) if no3 > 0.0 else 0.0` |
| 404 | C25 | `r_alg_dmin = (1.0 - p.f_lysis_XS) * p.b_ALG * xalg * f_ox if xalg > 0.0 else 0.0` |
| 405 | C25 | `r_alg_dxs = p.f_lysis_XS * p.b_ALG * xalg if xalg > 0.0 else 0.0` |
| 408 | C26 | `aer_mult = max(0.0, v[S.AER_MULT])` |
| 409 | C26 | `kla_boost = 1.0 + p.kla_boost_max * max(0.0, 1.0 - o2 / p.DO_cible) if p.DO_cible > 0.0 else 1.0` |
| 410 | C26 | `alpha_eff = p.alpha_aer * math.exp(-p.alpha_tss_k * tss)` |
| 411 | C26 | `kla = 24.0 * p.k_La_20 * (p.theta_aer ** (tc - 20.0)) * alpha_eff * kla_boost * aer_mult` |
| 414 | C27 | `r_otr = kla * max(0.0, o2_sat - o2)` |
| 415 | C27 | `r_o2_deg = kla * max(0.0, o2 - o2_sat) if o2 > 0.0 else 0.0` |
| 418 | C28 | `kla_co2 = p.f_CO2_O2 * kla` |
| 419 | C28 | `r_co2_str = kla_co2 * max(0.0, carb.co2_free_gC_m3 - co2_sat) if dic > 0.0 else 0.0` |
| 420 | C28 | `r_co2_abs = kla_co2 * max(0.0, co2_sat - carb.co2_free_gC_m3)` |
| 423 | C29 | `r_n2_deg = p.f_N2_O2 * kla * max(0.0, n2 - n2_sat) if n2 > 0.0 else 0.0` |
| 424 | C30 | `r_nh3_vol = ((p.k_NH3_20 / depth) * (p.theta_NH3 ** (tc - 20.0)) * fa if (tan > 0.0 and alk > 0.0) else 0.0)` |
| 427 | C31 | `r_alk_dose = max(0.0, p.pH_cible - ph) * p.gain_alk_ph / p.tau_dose` |
| 428 | C32 | `f_o2_c = min(1.0, max(0.0, (o2 - p.DO_min_carbone) / p.ramp_o2_carbone)) if p.DO_min_carbone > 0.0 else 1.0` |
| 429 | C32 | `r_carb_dose = p.carbon_ratio * self._tan_load_macro * f_o2_c` |
| 433 | C32 | `r_carb_dose_xs = r_carb_dose * self._route_xs` |
| 434 | C32 | `r_carb_dose *= 1.0 - self._route_xs` |

**`BioSystem.rhs`**

| Ligne | N° | Code |
|---|---|---|
| 447 | C33 | `return self.nu_T @ self.rates(y)` |

**`BioSystem.external_flux`**

| Ligne | N° | Code |
|---|---|---|
| 450 | C33 | `return self.nu_ext_T @ rho[self.ext_mask]` |

## env.py

**`EnvParams`**

| Ligne | N° | Code |
|---|---|---|
| 63 | D1 | `conv_COD_VSS: float = 1.0 / 1.42` |

**`EnvSystem.rates`**

| Ligne | N° | Code |
|---|---|---|
| 132 | D2 | `depth = max(0.05, v[S.DEPTH])` |
| 134 | D2 | `o2 = max(0.0, v[S.O2])` |
| 135 | D2 | `no3 = max(0.0, v[S.NO3])` |
| 136 | D2 | `alk = max(0.0, v[S.ALK])` |
| 137 | D2 | `dic = max(0.0, v[S.DIC])` |
| 138 | D2 | `xs = max(0.0, v[S.XS])` |
| 139 | D2 | `xh = max(0.0, v[S.XH])` |
| 140 | D2 | `xalg = max(0.0, v[S.XALG])` |
| 141 | D2 | `xi = max(0.0, v[S.XI])` |
| 142 | D2 | `xmin = max(0.0, v[S.XMIN])` |
| 143 | D2 | `xsed = max(0.0, v[S.XSED])` |
| 144 | D2 | `xsed_min = max(0.0, v[S.XSED_MIN])` |
| 145 | D2 | `so4 = max(0.0, v[S.SO4])` |
| 146 | D2 | `h2s = max(0.0, v[S.H2S])` |
| 147 | D2 | `sal_ppt = max(0.0, v[S.SAL]) * 1e-3` |
| 151 | D2 | `alpha_eff = p.alpha_aer * math.exp(-p.alpha_tss_k * tss)` |
| 152 | D2 | `kla_h = p.k_La_20 * (p.theta_aer ** (tc - 20.0)) * alpha_eff * max(0.0, v[S.AER_MULT])` |
| 153 | D2 | `kla_d = 24.0 * kla_h` |
| 155 | D2 | `kla_d = max(0.0, kla_effective_d)` |
| 156 | D2 | `kla_h = kla_d / 24.0` |
| 161 | D3 | `dens_boost = 1.0 + p.beta_min * (xmin / max(1e-6, tss)) if tss > 0.0 else 1.0` |
| 162 | D3 | `v_eff = p.v_settle_m_d * dens_boost` |
| 164 | D3 | `r_set_xs = (v_eff / depth) * xs` |
| 166 | D3 | `r_set_min = (p.r_settle_min * v_eff / depth) * xmin` |
| 168 | D4 | `fac_res = p.k_resusp * (kla_h / p.k_La_crit - 1.0)` |
| 169 | D4 | `r_res_xs = fac_res * xsed` |
| 170 | D4 | `r_res_min = fac_res * xsed_min` |
| 172 | D5 | `ft_s = p.theta_sed ** (tc - p.T_ref_sed)` |
| 174 | D5 | `load_sed = xsed * depth` |
| 175 | D5 | `f_aer = min(1.0, p.L_aer_gCOD_m2 / load_sed) if (p.L_aer_gCOD_m2 > 0.0 and load_sed > 0.0) else 1.0` |
| 176 | D5 | `xsed_aer = xsed * f_aer` |
| 177 | D5 | `xsed_anox = max(0.0, xsed - xsed_aer)` |
| 179 | D5 | `r_sod = p.k_sed_min * ft_s * (o2 / (p.K_O2_sed + o2)) * xsed_aer` |
| 180 | D5 | `anox_pool = xsed_anox + xsed_aer * (p.K_O2_sed / (p.K_O2_sed + o2))` |
| 182 | D6 | `r_sden = p.f_sed_denit * p.k_sed_denit * ft_s * (no3 / (p.K_NO3_sed + no3)) * anox_pool` |
| 184 | D7 | `f_no3_blk = p.K_NO3_sed / (p.K_NO3_sed + no3)` |
| 185 | D7 | `r_sferm = p.k_sed_ferm * ft_s * f_no3_blk * anox_pool` |
| 187 | D8 | `f_no3_blk = p.K_NO3_sed / (p.K_NO3_sed + no3)` |
| 188 | D8 | `r_so4 = (32.065 / 64.0) * p.k_sed_so4 * ft_s * f_no3_blk * (so4 / (p.K_SO4_sed + so4)) * anox_pool` |
| 192 | D9 | `r_h2s_ox = p.k_h2s_ox * (o2 / (p.K_O2_h2s + o2)) * h2s` |
| 194 | D9 | `f_h2s = 1.0 / (1.0 + 10.0 ** (ph - pka_h2s(tc, sal_ppt)))` |
| 195 | D9 | `r_h2s_vol = p.f_H2S_O2 * kla_d * f_h2s * h2s` |
| 201 | D10 | `cap = p.k_clar_d * p.eta_trap` |
| 202 | D10 | `r_th, r_ts, r_ta, r_ti = cap * xh, cap * xs, cap * xalg, cap * xi` |
| 203 | D10 | `r_tm = cap * xmin if p.xmin_on else 0.0` |
| 204 | D10 | `cxh, cxs, cxa, cxi, cxm = (max(0.0, v[s]) for s in (S.CXH, S.CXS, S.CXALG, S.CXI, S.CXMIN))` |
| 205 | D10 | `r_rh, r_rs, r_ra, r_ri, r_rm = p.k_ras_d * cxh, p.k_ras_d * cxs, p.k_ras_d * cxa, p.k_ras_d * cxi, p.k_ras_d * cxm` |
| 207 | D10 | `r_cden = p.q_clar_den * (no3 / (p.K_NO3_clar + no3)) * (cxs / (p.K_S_clar + cxs)) * cxh` |
| 208 | D10 | `r_ch_xs = (1.0 - p.f_XI_clar) * p.b_clar * cxh` |
| 209 | D10 | `r_ch_xi = p.f_XI_clar * p.b_clar * cxh` |
| 210 | D10 | `r_ca_xs = (1.0 - p.f_XI_clar) * p.b_clar * cxa` |
| 211 | D10 | `r_ca_xi = p.f_XI_clar * p.b_clar * cxa if v[S.PO4] > 0.0 else 0.0` |
| 213 | D11 | `ev = max(0.0, p.evap_rate_d)` |
| 214 | D11 | `r_ev = ( ev * p.makeup_sal, ev * p.makeup_cl, ev * p.makeup_alk, ev * p.makeup_no3, ev * p.makeup_dic, ev * p.makeup_o2, ev * p.makeup_po4, )` |

**`EnvSystem.rhs`**

| Ligne | N° | Code |
|---|---|---|
| 230 | D12 | `return self.nu_T @ self.rates(y, kla_effective_d)` |

**`EnvSystem.external_flux`**

| Ligne | N° | Code |
|---|---|---|
| 233 | D12 | `return self.nu_ext_T @ rho[self.ext_mask]` |

## fish.py

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 37 | E1 | `ALK_PER_N = 1.0 / 14.0` |

**`_log_interp`**

| Ligne | N° | Code |
|---|---|---|
| 41 | E3 | `w = max(1e-3, float(w))` |
| 46 | E3 | `f = (math.log(w) - math.log(w0)) / (math.log(w1) - math.log(w0))` |
| 47 | E3 | `return v0 + f * (v1 - v0)` |

**`_meal_mult`**

| Ligne | N° | Code |
|---|---|---|
| 55 | E4 | `dt_h = max(1e-9, dt_macro_d * 24.0)` |
| 56 | E4 | `tot_dur = len(meal_hours) * meal_dur_h` |
| 60 | E4 | `a = max(hr, mh + shift)` |
| 61 | E4 | `b = min(hr + dt_h, mh + shift + meal_dur_h)` |
| 63 | E4 | `overlap += b - a` |
| 64 | E4 | `return (overlap / dt_h) * (24.0 / tot_dur)` |

**`FeedSpec.proteine_a_l_echelle`**

| Ligne | N° | Code |
|---|---|---|
| 102 | E5 | `cp = min(self.cp * k, self.cp + carb)` |
| 103 | E5 | `autre = replace(self, cp=cp, carb=carb + self.cp - cp)` |
| 104 | E5 | `return replace(autre, DE=self.DE + autre.de_calc_kj_g() - self.de_calc_kj_g())` |

**`FeedSpec.ge_kj_g`**

| Ligne | N° | Code |
|---|---|---|
| 107 | E6 | `return 23.6 * self.cp + 39.5 * self.fat + 17.2 * self.carb_g_g()` |

**`FeedSpec.de_calc_kj_g`**

| Ligne | N° | Code |
|---|---|---|
| 110 | E7 | `return (23.6 * self.ADC_P * self.cp + 39.5 * self.ADC_Fat * self.fat + 17.2 * self.ADC_Carb * self.carb_g_g())` |

**`FeedSpec.dcp_g_g`**

| Ligne | N° | Code |
|---|---|---|
| 114 | E7 | `return self.ADC_P * self.cp` |

**`FeedSpec.dfat_g_g`**

| Ligne | N° | Code |
|---|---|---|
| 117 | E7 | `return self.ADC_Fat * self.fat` |

**`FeedSpec.dcarb_g_g`**

| Ligne | N° | Code |
|---|---|---|
| 120 | E8 | `return self.ADC_Carb * self.carb_g_g()` |

**`FeedSpec.ne_kj_g`**

| Ligne | N° | Code |
|---|---|---|
| 124 | E8 | `starch = p.starch_frac_nfe * nfe` |
| 125 | E8 | `return (p.ne_cp * self.dcp_g_g() + p.ne_fat * self.dfat_g_g() + p.ne_starch * p.ADC_Starch * starch + p.ne_nsp * p.ADC_NSP * (nfe - starch))` |

**`nfe_by_difference`**

| Ligne | N° | Code |
|---|---|---|
| 131 | E9 | `return max(0.0, 1.0 - cp - fat - ash - fiber - moisture)` |

**`FishParams`**

| Ligne | N° | Code |
|---|---|---|
| 287 | E2 | `conv_COD_VSS: float = 1.0 / 1.42` |

**`CohortsL0._f_do`**

| Ligne | N° | Code |
|---|---|---|
| 364 | E10 | `num = (do - p.DO_crit) / (p.K_DO + do - p.DO_crit)` |
| 365 | E10 | `den = (p.DO_ref - p.DO_crit) / (p.K_DO + p.DO_ref - p.DO_crit)` |
| 366 | E10 | `return min(1.0, num / den) if den > 0.0 else 0.0` |

**`CohortsL0._f_T`**

| Ligne | N° | Code |
|---|---|---|
| 373 | E11 | `v = (tc - p.T_min) / (p.T_opt - p.T_min)` |
| 376 | E11 | `v = (p.T_max - tc) / (p.T_max - p.T_opt)` |
| 378 | E11 | `return (v ** b) * math.exp(b * (1.0 - v))` |

**`CohortsL0._fluxes`**

| Ligne | N° | Code |
|---|---|---|
| 383 | E12 | `o2 = max(0.0, v[S.O2])` |
| 384 | E12 | `no2 = max(0.0, v[S.NO2])` |
| 385 | E12 | `h2s = max(0.0, v[S.H2S])` |
| 388 | E12 | `sal_gm3 = max(0.0, v[S.SAL])` |
| 389 | E12 | `sal_ppt = sal_gm3 * 1e-3` |
| 390 | E13 | `cl_eff = max(0.0, v[S.CL]) if v[S.CL] > 0.0 else p.cl_from_sal_frac * sal_gm3` |
| 391 | E13 | `cl_prot = (1.0 + cl_eff / p.K_CL_NO2) if p.K_CL_NO2 > 0.0 else 1.0` |
| 395 | E14 | `f_nh3 = 1.0 / (1.0 + 10.0 ** (pka_nh4(tc, sal_ppt) - carb.ph))` |
| 396 | E14 | `uia = max(0.0, v[S.TAN]) * f_nh3` |
| 397 | E14 | `f_h2s_free = 1.0 / (1.0 + 10.0 ** (carb.ph - pka_h2s(tc, sal_ppt)))` |
| 398 | E14 | `h2s_free = h2s * f_h2s_free` |
| 400 | E15 | `xh, xs = max(0.0, v[S.XH]), max(0.0, v[S.XS])` |
| 401 | E15 | `xalg, xeps = max(0.0, v[S.XALG]), max(0.0, v[S.XEPS])` |
| 402 | E15 | `pool_cod = xh + xs + xalg + xeps` |
| 404 | E15 | `xmin = max(0.0, v[S.XMIN]) if p.xmin_on else 0.0` |
| 405 | E15 | `tss_org = pool_cod * conv_org` |
| 406 | E15 | `tss_tot = tss_org + xmin` |
| 407 | E15 | `frac_org = tss_org / tss_tot if tss_tot > 0.0 else 0.0` |
| 410 | E16 | `f_uia = 1.0 / (1.0 + (uia / p.K_I_UIA) ** p.n_hill_tox)` |
| 411 | E16 | `k_no2_eff = p.K_I_NO2 * cl_prot` |
| 412 | E16 | `f_no2 = 1.0 / (1.0 + (no2 / k_no2_eff) ** p.n_hill_tox) if k_no2_eff > 0.0 else 1.0` |
| 413 | E16 | `f_h2s = 1.0 / (1.0 + (h2s_free / p.K_I_H2S) ** p.n_hill_tox) if p.K_I_H2S > 0.0 else 1.0` |
| 414 | E17 | `prot_stress = min(1.0, max(0.0, p.probiotic_stress_protection * self.probiotic_eff))` |
| 416 | E17 | `f_do = 1.0 - (1.0 - f_do) * (1.0 - prot_stress)` |
| 417 | E17 | `f_uia = 1.0 - (1.0 - f_uia) * (1.0 - prot_stress)` |
| 418 | E17 | `f_no2 = 1.0 - (1.0 - f_no2) * (1.0 - prot_stress)` |
| 419 | E18 | `f_tss_app = (1.0 / (1.0 + ((tss_tot - p.TSS_gill_crit) / p.TSS_gill_scale) ** p.n_hill_tox) if (tss_tot > p.TSS_gill_crit and p.TSS_gill_scale > 0.0) else 1.0)` |
| 422 | E19 | `B = self.N * self.W` |
| 423 | E19 | `dens_kg_m3 = B / (1000.0 * max(1e-9, self.V))` |
| 424 | E19 | `f_dens = 1.0 / (1.0 + (dens_kg_m3 / p.DENS_50) ** p.DENS_n) if p.DENS_50 > 0.0 else 1.0` |
| 438 | E20 | `r_phys = self.N * p.a_F * (self.W ** p.b_F) * f_t * f_do * f_uia * f_no2 * f_h2s * f_tss_app` |
| 439 | E20 | `appetite = r_phys * f_dens` |
| 441 | E21 | `ration_table = _log_interp(_RATE_TABLE, self.W) * B * p.feed_frac` |
| 442 | E21 | `cp = _log_interp(_CP_TABLE, self.W) * p.cp_scale` |
| 444 | E21 | `ration_table = p.ration_const * B * p.feed_frac` |
| 445 | E21 | `cp = p.cp_const * p.cp_scale` |
| 447 | E21 | `ration_table *= f_t` |
| 451 | E21 | `ration_table = max(0.0, float(self.ration_imposee_g_d))` |
| 472 | E22 | `gain_dig = max(0.0, p.probiotic_adc_gain * self.probiotic_eff)` |
| 474 | E22 | `k_dig = 1.0 + gain_dig` |
| 475 | E22 | `adc_p_pellet = min(0.97, adc_p_pellet * k_dig)` |
| 476 | E22 | `adc_fat = min(0.97, adc_fat * k_dig)` |
| 477 | E22 | `adc_carb = min(0.97, adc_carb * k_dig)` |
| 478 | E22 | `adc_dm_feed = min(0.97, adc_dm_feed * k_dig)` |
| 479 | E22 | `de_sp *= k_dig` |
| 481 | E22 | `de_sp = (23.6 * adc_p_pellet * cp + 39.5 * adc_fat * fat_feed + 17.2 * adc_carb * carb_feed)` |
| 484 | E23 | `f_waste_eff = min(0.25, p.f_waste + p.f_waste_dens * (1.0 - f_dens))` |
| 485 | E24 | `k_gut_t = p.k_gut_d * p.q10_gut ** ((tc - p.t_ref_gut) / 10.0)` |
| 486 | E24 | `k_gut_eff = min(k_gut_t, 0.9 / max(1e-9, dt_macro))` |
| 492 | E25 | `ration = ration_table * mm` |
| 493 | E25 | `gut_cap_rate = max(0.0, self.N * p.R_stom_max * self.W - self.gut_feed_g) / max(1e-9, dt_macro)` |
| 495 | E25 | `ration = min(ration, min(appetite * mm, gut_cap_rate) / (1.0 - f_waste_eff))` |
| 496 | E25 | `eaten = (min(appetite * mm, ration * (1.0 - f_waste_eff), gut_cap_rate) if o2 > p.DO_crit else 0.0)` |
| 500 | E25 | `uneaten = max(0.0, ration - eaten)` |
| 501 | E25 | `dig = k_gut_eff * self.gut_feed_g` |
| 502 | E25 | `n_dig = k_gut_eff * self.gut_n_g` |
| 503 | E25 | `n_in_meal = eaten * (cp / 6.25)` |
| 508 | E25 | `ration = min(ration_table, appetite / (1.0 - f_waste_eff)) if o2 > p.DO_crit else 0.0` |
| 509 | E25 | `eaten = min(appetite, ration * (1.0 - f_waste_eff)) if o2 > p.DO_crit else 0.0` |
| 510 | E25 | `uneaten = max(0.0, ration - eaten)` |
| 512 | E25 | `n_dig = eaten * (cp / 6.25)` |
| 518 | E26 | `fh, fs, falg, feps = xh / pool_cod, xs / pool_cod, xalg / pool_cod, xeps / pool_cod` |
| 521 | E26 | `edib *= xalg / (xalg + p.K_refuge_ALG)` |
| 522 | E26 | `falg = falg * edib` |
| 523 | E26 | `w = fh + fs + falg + feps` |
| 526 | E26 | `fh, fs, falg, feps = fh / w, fs / w, falg / w, feps / w` |
| 527 | E26 | `adc_dm_floc = fh * p.ADC_DM_H + fs * p.ADC_DM_S + falg * p.ADC_DM_ALG + feps * p.ADC_DM_EPS` |
| 528 | E26 | `adc_e_floc = fh * p.ADC_E_H + fs * p.ADC_E_S + falg * p.ADC_E_ALG + feps * p.ADC_E_EPS` |
| 530 | E27 | `es_um = p.a_ES * (self.W ** p.b_ES)` |
| 531 | E27 | `eta_filt = 1.0 / (1.0 + math.exp(-p.k_sieving * (p.d_floc_um - es_um)))` |
| 532 | E27 | `eta_vis = p.eta_max_vis * math.exp(-self.W / p.W_vis)` |
| 533 | E27 | `eta_capt = min(1.0, p.eta_mucus + (1.0 - p.eta_mucus) * eta_filt + eta_vis)` |
| 535 | E28 | `deficit = max(0.0, 1.0 - dig / r_phys) if r_phys > 1e-9 else 0.0` |
| 536 | E28 | `v_filt_m3_d = 0.024 * p.V_filt_max * (self.W ** p.b_pump) * (1.0 + p.k_comp_grazing * deficit)` |
| 537 | E28 | `term_filt = v_filt_m3_d * tss_tot * eta_capt * f_tss_app` |
| 538 | E29 | `term_stom = max( 0.0, p.R_stom_max * self.W - self.gut_feed_g / max(1e-9, self.N) ) * k_gut_eff` |
| 541 | E29 | `ref_daily = ration_table / max(1e-9, self.N)` |
| 542 | E29 | `term_cap = (p.f_floc_diet_max * ref_daily * f_tss_app) if p.f_floc_diet_max > 0.0 else float("inf")` |
| 543 | E29 | `i_floc_ms = min(term_filt, term_stom, term_cap)` |
| 544 | E30 | `cod_avail = pool_cod * self.V` |
| 545 | E30 | `cod_desired = i_floc_ms * frac_org * self.N / conv_org` |
| 546 | E30 | `r_g_max = min(1.0, 0.5 / max(1e-9, dt_macro))` |
| 547 | E30 | `cod_grazed = min(cod_desired, r_g_max * cod_avail)` |
| 548 | E30 | `r_g = cod_grazed / cod_avail` |
| 558 | E31 | `n_grazed = cod_grazed * (I_N_XH * fh + I_N_XS * fs + I_N_XALG * falg + I_N_XEPS * feps)` |
| 559 | E31 | `p_grazed = cod_grazed * (I_P_XH * fh + I_P_XS * fs + I_P_XALG * falg + I_P_XEPS * feps)` |
| 560 | E31 | `cod_fec_floc = cod_grazed * (1.0 - adc_dm_floc)` |
| 561 | E31 | `n_fec_floc = I_N_XS * cod_fec_floc` |
| 562 | E31 | `p_fec_floc = I_P_XS * cod_fec_floc` |
| 563 | E31 | `grazed_ms = cod_grazed * conv_org` |
| 565 | E32 | `DE_pellet = dig * de_sp` |
| 566 | E32 | `DE_floc = grazed_ms * p.GE_floc * adc_e_floc` |
| 567 | E32 | `DE = DE_pellet + DE_floc` |
| 569 | E33 | `starch_feed = p.starch_frac_nfe * carb_feed` |
| 570 | E33 | `nsp_feed = carb_feed - starch_feed` |
| 571 | E33 | `ne_pellet = (p.ne_cp * dig * adc_p_pellet * cp + p.ne_fat * dig * adc_fat * fat_feed + p.ne_starch * dig * p.ADC_Starch * starch_feed + p.ne_nsp * dig * p.ADC_NSP * nsp_feed)` |
| 575 | E33 | `ne_floc = DE_floc * p.k_g` |
| 576 | E33 | `f_fhp_t = p.q10_fhp ** ((tc - p.t_ref_fhp) / 10.0)` |
| 577 | E33 | `e_maint = (self.N * (p.fhp_ref / (1000.0 ** p.b_e)) * (self.W ** p.b_e) * f_fhp_t * (1.0 + p.c_pump_maint * deficit))` |
| 579 | E33 | `e_maint_ref = e_maint / f_fhp_t` |
| 580 | E33 | `dE_net = ne_pellet + ne_floc - e_maint` |
| 582 | E34 | `f_maint_t = p.q10_maint ** ((tc - p.t_ref_maint) / 10.0)` |
| 584 | E34 | `e_maint = self.N * p.a_E * (self.W ** p.b_e) * f_maint_ft * f_maint_t * (1.0 + p.c_pump_maint * deficit)` |
| 585 | E34 | `e_maint_ref = e_maint / f_maint_t` |
| 586 | E34 | `dE_net = DE - e_maint` |
| 587 | E35 | `ed_body = p.a_ED + p.b_ED * self.W` |
| 588 | E35 | `ed_inc = p.ed_inc_const if p.ed_inc_const > 0.0 else p.a_ED + 2.0 * p.b_ED * self.W` |
| 593 | E36 | `dw_energy = (k_energy * max(0.0, dE_net)) / (max(1e-9, self.N) * ed_inc)` |
| 595 | E36 | `dw_energy = dE_net / (max(1e-9, self.N) * ed_inc * 0.85)` |
| 597 | E37 | `DP_pellet = 6.25 * n_dig * adc_p_pellet` |
| 599 | E37 | `dp_floc_raw = 6.25 * p.f_prot_floc * cod_grazed * ( p.ADC_P_H * I_N_XH * fh + p.ADC_P_S * I_N_XS * fs + p.ADC_P_ALG * I_N_XALG * falg + p.ADC_P_EPS * I_N_XEPS * feps )` |
| 603 | E37 | `DP_floc = min(dp_floc_raw, 6.25 * max(0.0, n_grazed - n_fec_floc))` |
| 606 | E37 | `DP = DP_pellet + DP_floc` |
| 607 | E38 | `p_maint = self.N * p.a_P * (self.W ** p.b_p)` |
| 608 | E38 | `dP_net = DP - p_maint` |
| 610 | E38 | `dP = p.k_p * max(0.0, dP_net)` |
| 611 | E38 | `dw_protein = dP / (max(1e-9, self.N) * p.PD_fish)` |
| 614 | E38 | `dw_protein = dP_net / (max(1e-9, self.N) * p.PD_fish)` |
| 617 | E39 | `dw = min(dw_energy, dw_protein)` |
| 619 | E39 | `dw = max(dw, -0.5 * self.W)` |
| 620 | E39 | `growth = self.N * dw` |
| 623 | E40 | `z_base = p.Z_0 * (self.W ** (-p.b_Z))` |
| 627 | E41 | `z_o2 = p.Z_o2_max * ((p.DO_crit - o2) / p.DO_crit) ** 2` |
| 628 | E41 | `z_stress += z_o2 * (1.0 - prot_stress)` |
| 629 | E41 | `z_uia_avoided += z_o2 * prot_stress` |
| 631 | E42 | `z_uia = p.Z_tox_max * ((uia - p.UIA_crit_mort) / (p.UIA_crit_mort + uia)) ** 2` |
| 632 | E42 | `evite = z_uia * min(1.0, max(0.0, p.probiotic_uia_protection * self.probiotic_eff))` |
| 633 | E42 | `z_uia_avoided += evite` |
| 634 | E42 | `z_stress += z_uia - evite` |
| 635 | E43 | `no2_crit_eff = p.NO2_crit_mort * cl_prot` |
| 637 | E43 | `z_no2 = p.Z_tox_max * ((no2 - no2_crit_eff) / (no2_crit_eff + no2)) ** 2` |
| 638 | E43 | `z_stress += z_no2 * (1.0 - prot_stress)` |
| 639 | E43 | `z_uia_avoided += z_no2 * prot_stress` |
| 641 | E44 | `z_stress += p.Z_tox_max * ((h2s_free - p.H2S_crit_mort) / (p.H2S_crit_mort + h2s_free)) ** 2` |
| 644 | E45 | `z_stress += p.Z_temp_max * min(4.0, ((tc - p.T_max) / 4.0) ** 2)` |
| 646 | E45 | `z_stress += p.Z_temp_max * min(4.0, ((p.T_min - tc) / 4.0) ** 2)` |
| 647 | E46 | `Z = min(1.0, z_base + z_stress)` |
| 649 | E46 | `Z += p.Z_anoxie_max * (1.0 - o2 / p.O2_anoxie)` |
| 650 | E46 | `dead_mass = Z * self.N * self.W` |
| 652 | E47 | `feces = dig * (1.0 - adc_dm_feed)` |
| 653 | E47 | `ash = (eaten + uneaten) * f_ash_c if p.xmin_on else 0.0` |
| 654 | E47 | `cod_fec = feces * p.beta_COD_feces` |
| 655 | E47 | `cod_dig = dig * p.beta_COD_feed` |
| 656 | E47 | `cod_eaten = eaten * p.beta_COD_feed` |
| 657 | E47 | `cod_uneaten = uneaten * p.beta_COD_feed` |
| 662 | E48 | `n_fec_true = n_dig * (1.0 - adc_p_pellet)` |
| 663 | E48 | `p_fec_true = dig * p_feed_c * (1.0 - p.ADC_phos)` |
| 664 | E48 | `cod_fec_xs = max(0.0, min(cod_fec, n_fec_true / I_N_XS, p_fec_true / I_P_XS))` |
| 665 | E48 | `cod_fec_xf = cod_fec - cod_fec_xs` |
| 666 | E48 | `n_fec_leach = n_fec_true - I_N_XS * cod_fec_xs` |
| 667 | E48 | `p_fec_leach = p_fec_true - I_P_XS * cod_fec_xs` |
| 669 | E48 | `n_un_true = uneaten * (cp / 6.25)` |
| 670 | E48 | `p_un_true = uneaten * p_feed_c` |
| 671 | E48 | `cod_un_xs = max(0.0, min(cod_uneaten, n_un_true / I_N_XS, p_un_true / I_P_XS))` |
| 672 | E48 | `cod_un_xf = cod_uneaten - cod_un_xs` |
| 673 | E48 | `n_un_leach = n_un_true - I_N_XS * cod_un_xs` |
| 674 | E48 | `p_un_leach = p_un_true - I_P_XS * cod_un_xs` |
| 676 | E49 | `n_ret = (p.PD_fish * growth) / 6.25 if (can_catab and growth < 0.0) else ( max(0.0, min(dP, p.PD_fish * growth)) / 6.25)` |
| 678 | E49 | `n_dead = dead_mass * p.PD_fish / 6.25` |
| 679 | E49 | `tan_raw = n_dig + n_grazed - n_fec - n_fec_floc - n_ret` |
| 680 | E49 | `p_n_diss = max(0.0, tan_raw)` |
| 681 | E49 | `catab_n = max(0.0, -tan_raw)` |
| 682 | E49 | `f_uree = p.f_uree_basal + p.f_uree_max * uia / (p.UIA_50 + uia)` |
| 683 | E49 | `urea_n = f_uree * p_n_diss` |
| 684 | E49 | `tan = (1.0 - f_uree) * p_n_diss + n_fec_leach + n_un_leach` |
| 686 | E50 | `p_dig = dig * p_feed_c` |
| 687 | E50 | `p_eaten = eaten * p_feed_c` |
| 691 | E50 | `p_ret = p.P_body * growth` |
| 693 | E50 | `p_abs = max(0.0, p_dig + p_grazed - p_fec - p_fec_floc)` |
| 694 | E50 | `p_ret = min(max(0.0, p.P_body * growth), p_abs)` |
| 695 | E50 | `p_dead = p.P_body * dead_mass` |
| 696 | E50 | `p_raw = p_dig + p_grazed - p_fec - p_fec_floc - p_ret` |
| 697 | E50 | `p_diss = max(0.0, p_raw) + p_fec_leach + p_un_leach` |
| 698 | E50 | `catab_p = max(0.0, -p_raw)` |
| 700 | E51 | `cod_body = growth * ed_inc / p.Q_ox` |
| 701 | E51 | `cod_dead = dead_mass * ed_body / p.Q_ox` |
| 702 | E51 | `w_de = DE_floc / DE if DE > 0.0 else 0.0` |
| 703 | E51 | `cod_body_floc = cod_body * w_de` |
| 704 | E51 | `cod_body_pellet = cod_body - cod_body_floc` |
| 705 | E51 | `cod_resp_floc = max(0.0, cod_grazed - cod_body_floc - cod_fec_floc)` |
| 706 | E51 | `r_o2 = max(0.0, cod_dig - cod_body_pellet - cod_fec)` |
| 707 | E51 | `r_o2_cap = 0.5 * o2 * self.V / max(1e-9, dt_macro)` |
| 708 | E51 | `if r_o2 + cod_resp_floc > r_o2_cap and o2 < 0.5:` |
| 709 | E51 | `scale_o2 = r_o2_cap / max(1e-12, r_o2 + cod_resp_floc)` |
| 710 | E51 | `r_o2 *= scale_o2` |
| 711 | E51 | `cod_resp_floc *= scale_o2` |
| 712 | E51 | `cod_residual = (cod_dig - cod_body_pellet - cod_fec - r_o2 + cod_grazed - cod_body_floc - cod_fec_floc - cod_resp_floc)` |
| 715 | E52 | `c_dig = dig * f_c_c` |
| 716 | E52 | `c_eaten = eaten * f_c_c` |
| 717 | E52 | `c_uneaten = C_COD_ORG * cod_uneaten` |
| 718 | E52 | `c_grazed = C_COD_ORG * cod_grazed` |
| 719 | E52 | `c_body = C_COD_ORG * cod_body` |
| 720 | E52 | `c_fec = C_COD_ORG * cod_fec` |
| 721 | E52 | `c_fec_floc = C_COD_ORG * cod_fec_floc` |
| 722 | E52 | `c_dead = C_COD_ORG * cod_dead` |
| 723 | E52 | `co2_c = r_o2 * p.RQ * MOLAR_MASS_C / 32.00` |
| 724 | E52 | `co2_c_floc = C_COD_ORG * cod_resp_floc` |
| 725 | E52 | `c_urea = UREA_C_PER_N * urea_n` |
| 726 | E52 | `c_residual = c_dig + c_grazed - c_body - c_fec - c_fec_floc - co2_c - co2_c_floc - c_urea` |

**`CohortsL0.exchange`**

| Ligne | N° | Code |
|---|---|---|
| 763 | E53 | `rates[S.TAN] = f["tan"] / V` |
| 764 | E53 | `rates[S.UREA] = f["urea_n"] / V` |
| 767 | E53 | `alk_p_eq = f["p_diss"] * self.p.P_excr_alk_eq_mol / MOLAR_MASS_P` |
| 768 | E53 | `rates[S.ALK] = (f["tan"] * ALK_PER_N + alk_p_eq) / V` |
| 769 | E53 | `rates[S.O2] = -(f["r_o2"] + f["cod_resp_floc"]) / V` |
| 770 | E53 | `cg = f["cod_grazed"] / V` |
| 771 | E53 | `rates[S.XS] = (f["cod_fec_xs"] + f["cod_un_xs"] + f["cod_fec_floc"]) / V - cg * f["f_xs"]` |
| 772 | E53 | `rates[S.XF] = (f["cod_fec_xf"] + f["cod_un_xf"]) / V` |
| 773 | E53 | `rates[S.XH] = -cg * f["f_xh"]` |
| 774 | E53 | `rates[S.XALG] = -cg * f["f_xalg"]` |
| 775 | E53 | `rates[S.XEPS] = -cg * f["f_xeps"]` |
| 776 | E53 | `rates[S.XMIN] = f["ash"] / V` |
| 777 | E53 | `rates[S.DIC] = (f["co2_c"] + f["co2_c_floc"]) / V` |
| 778 | E53 | `rates[S.PO4] = f["p_diss"] / V` |
| 780 | E53 | `fish_body = np.array([ f["n_ret"] - f["n_dead"] - f["catab_n"] + (f["n_in_meal"] - f["n_dig"]), f["c_body"] - f["c_dead"] + (f["c_eaten"] - f["c_dig"]), f["cod_body"] - f["cod_dead"] + (f["cod_eaten"] - f["cod_dig"]), f["p_ret"] - f["p_dead"] - f["catab_p"] + (f["p_eaten"] - f["p_dig"]), 0.0, 0.0, ], dtype=float)` |
| 788 | E53 | `feed_ext = np.array([ f["n_in_meal"] + f["n_uneaten"], f["c_eaten"] + f["c_uneaten"], f["cod_eaten"] + f["cod_uneaten"], f["p_eaten"] + f["p_uneaten"], 0.0, -alk_p_eq, ], dtype=float)` |
| 798 | E53 | `return FishExchange( rates=rates, fish_body=fish_body, solids=solids, feed_ext=feed_ext, closure=closure, tan_load_gN_m3_d=(f["tan"] + f["urea_n"]) / V, limiting_nutrient=str(f["limiting"]), )` |

**`CohortsL0.advance`**

| Ligne | N° | Code |
|---|---|---|
| 809 | E54 | `self.gut_feed_g = max(0.0, self.gut_feed_g + (f["eaten"] - f["dig"]) * dt_eff)` |
| 810 | E54 | `self.gut_n_g = max(0.0, self.gut_n_g + (f["n_in_meal"] - f["n_dig"]) * dt_eff)` |
| 811 | E54 | `self.W = max(0.0, self.W + f["dw"] * dt_eff)` |
| 812 | E54 | `self.N = max(0.0, self.N * (1.0 - f["Z"] * dt_eff))` |
| 813 | E54 | `self.n_excr_g += (f["tan"] + f["urea_n"]) * dt_eff` |
| 814 | E54 | `self._w08_days += self.N * (self.W ** p.b_e) * dt_eff` |
| 815 | E54 | `self.maint_kj += f["e_maint"] * dt_eff` |
| 816 | E54 | `self.maint_ref_kj += f["e_maint_ref"] * dt_eff` |
| 817 | E54 | `self.feed_eaten_g += f["eaten"] * dt_eff` |
| 818 | E54 | `self.feed_ration_g += f["ration"] * dt_eff` |
| 821 | E54 | `self.eaten_by_feed[name] = self.eaten_by_feed.get(name, 0.0) + f["eaten"] * dt_eff` |
| 822 | E54 | `self.ration_by_feed[name] = self.ration_by_feed.get(name, 0.0) + f["ration"] * dt_eff` |
| 824 | E54 | `k_p = max(1e-9, p.k_p)` |
| 825 | E54 | `self._plateau_D += f["dw_energy"] * n_prev * p.PD_fish / k_p * dt_eff` |
| 826 | E54 | `self._plateau_floc += f["DP_floc"] * dt_eff` |
| 827 | E54 | `self._plateau_maint += f["p_maint"] * dt_eff` |
| 829 | E54 | `self._plateau_q += f["DP_pellet"] / self.cp_last * dt_eff` |
| 830 | E54 | `self._cp_q += f["eaten"] * self.cp_last * dt_eff` |
| 831 | E54 | `self._eaten_q += f["eaten"] * dt_eff` |
| 832 | E54 | `self.grazed_ms_g += f["grazed_ms"] * dt_eff` |
| 833 | E54 | `self.de_pellet_kj += f["de_pellet"] * dt_eff` |
| 834 | E54 | `self.de_floc_kj += f["de_floc"] * dt_eff` |
| 835 | E54 | `self.dead_g += f["dead_mass"] * dt_eff` |
| 836 | E54 | `self.probiotic_saved += f.get("z_uia_avoided", 0.0) * n_prev * dt_eff` |

**`CohortsL0.cp_plateau_mean`**

| Ligne | N° | Code |
|---|---|---|
| 842 | E55 | `cp_p = (self._plateau_D - self._plateau_floc + self._plateau_maint) / self._plateau_q` |
| 843 | E55 | `return min(1.0, max(0.0, cp_p))` |

**`CohortsL0.cp_feed_mean`**

| Ligne | N° | Code |
|---|---|---|
| 849 | E55 | `return self._cp_q / self._eaten_q` |

## engine.py

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 26 | F1 | `_MOLAR_NA_OVER_CL: float = 22.98977 / 35.453` |

**`_apply_purge`**

| Ligne | N° | Code |
|---|---|---|
| 73 | F2 | `if tss <= tss_cible * (1.0 + 1e-12):` |
| 79 | F2 | `tss_alg = max(0.0, tss - tss_gMS_m3(y_sans_alg, conv_vss, conv_ms, xmin_on))` |
| 80 | F2 | `v_purge = volume * (tss - tss_cible) / (c_conc * (tss - tss_alg) + tss_alg)` |

**`_purge_volume`**

| Ligne | N° | Code |
|---|---|---|
| 97 | F3 | `v_purge = min(max(0.0, v_purge), volume)` |
| 101 | F3 | `frac = v_purge / volume` |
| 109 | F3 | `y2[i] = max(0.0, float(y[i]) * (1.0 - min(1.0, frac * c_conc)))` |
| 111 | F3 | `y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))` |
| 113 | F3 | `purged_ms_kg = max(0.0, (tss - tss_after) * volume / 1000.0)` |
| 114 | F3 | `return y2, COMP @ ((y2 - y) * volume), v_purge, purged_ms_kg` |

**`_apply_exchange`**

| Ligne | N° | Code |
|---|---|---|
| 124 | F4 | `m_no3 = max(0.0, float(makeup.get(S.NO3, 0.0)))` |
| 132 | F4 | `frac = (no3 - no3_cible) / (no3 - m_no3)` |

**`_dilution`**

| Ligne | N° | Code |
|---|---|---|
| 143 | F5 | `frac = min(1.0, max(0.0, frac))` |
| 150 | F5 | `y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))` |
| 151 | F5 | `return y2, COMP @ ((y2 - y) * volume), frac * volume` |

**`_apply_sludge_drain`**

| Ligne | N° | Code |
|---|---|---|
| 166 | F6 | `depth = max(0.05, float(y[S.DEPTH]))` |
| 172 | F6 | `load_cod_m2 = xsed * depth` |
| 173 | F6 | `if load_cod_m2 > target_gCOD_m2 * (1.0 + 1e-12):` |
| 174 | F6 | `frac_cod = (load_cod_m2 - target_gCOD_m2) / load_cod_m2` |
| 178 | F6 | `load_ms_m2 = (conv_org * xsed + xsed_min) * depth` |
| 179 | F6 | `if load_ms_m2 > target_ms_gMS_m2 * (1.0 + 1e-12) and load_ms_m2 > 0.0:` |
| 180 | F6 | `frac_ms = (load_ms_m2 - target_ms_gMS_m2) / load_ms_m2` |
| 183 | F6 | `frac_rem = min(1.0, max(frac_cod, frac_ms))` |

**`_curage_volume`**

| Ligne | N° | Code |
|---|---|---|
| 202 | F6 | `ms_sed_g = (conv_org * float(y[S.XSED]) + float(y[S.XSED_MIN])) * volume` |
| 203 | F6 | `v = min(max(0.0, v_boue_m3), volume)` |
| 206 | F6 | `frac_rem = min(1.0, v * sludge_conc_gMS_m3 / ms_sed_g)` |

**`_retirer_sediment`**

| Ligne | N° | Code |
|---|---|---|
| 228 | F6 | `y2[S.XSED] = max(0.0, xsed * (1.0 - frac_rem))` |
| 229 | F6 | `y2[S.XSED_MIN] = max(0.0, xsed_min * (1.0 - frac_rem))` |
| 230 | F6 | `cod_rem_g = (xsed - float(y2[S.XSED])) * volume` |
| 231 | F6 | `min_rem_g = (xsed_min - float(y2[S.XSED_MIN])) * volume` |
| 232 | F6 | `ms_rem_g = conv_org * cod_rem_g + min_rem_g` |
| 236 | F6 | `v_drain = min(volume, v_eau)` |
| 238 | F6 | `v_drain = min(volume, ms_rem_g / sludge_conc_gMS_m3)` |
| 240 | F6 | `frac = v_drain / volume` |
| 244 | F6 | `y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))` |
| 246 | F6 | `tss_lost_g = max( 0.0, tss_gMS_m3(y, conv_vss, conv_ms, xmin_on) - tss_gMS_m3(y2, conv_vss, conv_ms, xmin_on), ) * volume` |
| 250 | F6 | `drained_ms_kg = (ms_rem_g + tss_lost_g) / 1000.0` |
| 251 | F6 | `return y2, COMP @ ((y2 - y) * volume), v_drain, drained_ms_kg` |

**`run_v2`**

| Ligne | N° | Code |
|---|---|---|
| 346 | F7 | `dt_split = dt_max_min / 1440.0` |
| 347 | F7 | `record_d = record_min / 1440.0` |
| 348 | F7 | `n_records = int(round(duration_d / record_d))` |
| 349 | F7 | `if abs(n_records * record_d - duration_d) > 1e-9:` |
| 351 | F7 | `n_split_per_rec = max(1, math.ceil(record_d / dt_split - 1e-12))` |
| 352 | F7 | `dt_macro = record_d / n_split_per_rec` |
| 407 | F8 | `defaults = { S.TAN: 0.5, S.NO2: 0.1, S.NO3: 5.0, S.O2: 6.0, S.ALK: 4.0, S.DIC: 48.0, S.XH: 425.0, S.XS: 110.0, S.XALG: 35.0, S.XAOB: 10.0, S.XNOB: 10.0, S.XEPS: 140.0, S.PO4: 1.0, S.SO4: 20.0 * (32.065 / 96.06), S.DFLOC: 200.0, S.DEPTH: depth_m, S.HOUR: 6.0, S.TEMP: t_c, S.TAIR: t_c - 2.0, S.WIND: 1.0, S.AER_MULT: 1.0, }` |
| 421 | F8 | `org0 = conv0 * sum(max(0.0, float(y[int(s)])) for s in (S.XH, S.XS, S.XALG, S.XEPS))` |
| 423 | F8 | `y[int(S.XH)] = float(y[int(S.XH)]) + (floc_seed_target - org0) / max(1e-9, conv0)` |
| 424 | F8 | `seed0_ms_kg = (floc_seed_target - org0) * volume_m3 / 1000.0` |

**`run_v2._du_jour`**

| Ligne | N° | Code |
|---|---|---|
| 430 | F9 | `j = int(math.floor(t_days + 1e-9))` |

**`run_v2._with_env`**

| Ligne | N° | Code |
|---|---|---|
| 439 | F9 | `tc_base = t_c if t_jour is None else min(t_max_c, max(t_min_c, t_jour))` |
| 440 | F9 | `hr = (_HEURE_DEPART + t_days * 24.0) % 24.0` |
| 441 | F9 | `phase = (hr - sunrise_h) % 24.0` |
| 445 | F9 | `tc_now = tc_base - 0.5 * temp_amp_c * math.cos(2.0 * math.pi * phase / 24.0)` |
| 446 | F9 | `out[S.TEMP] = min(t_max_c, max(t_min_c, tc_now))` |
| 447 | F9 | `out[S.TAIR] = out[S.TEMP] - 2.0 + 3.0 * math.sin(2.0 * math.pi * max(0.0, phase) / 24.0)` |
| 451 | F9 | `s_wave = math.sin(math.pi * phase / day_length_h)` |
| 452 | F9 | `out[S.PAR] = par_max * s_wave` |
| 453 | F9 | `out[S.SOLAR] = solar_max * s_wave` |
| 460 | F9 | `mult = min(mult, m)` |

**`run_v2`**

| Ligne | N° | Code |
|---|---|---|
| 466 | F10 | `inv0 = COMP @ (y0 * volume_m3)` |
| 470 | F10 | `frac = max(0.0, 1.0 - purge_tss_cible / max(1e-9, tss0)) / purge_c_conc` |
| 501 | F10 | `action_log.append({"t_d": float(s_d), "kind": "outage", "end_d": float(min(e_d, duration_d)), "aer_mult": float(m)})` |
| 514 | F10 | `next_carbon = ((carbon_heure_h - _HEURE_DEPART) % 24.0) / 24.0` |

**`run_v2._kla_eff_d`**

| Ligne | N° | Code |
|---|---|---|
| 522 | F11 | `o2 = max(0.0, float(vec[S.O2]))` |
| 525 | F11 | `kla_boost = 1.0 + bp.kla_boost_max * max(0.0, 1.0 - o2 / bp.DO_cible) if bp.DO_cible > 0.0 else 1.0` |
| 526 | F11 | `return (24.0 * bp.k_La_20 * (bp.theta_aer ** (tc_now - 20.0)) * bp.alpha_aer * math.exp(-bp.alpha_tss_k * tss) * kla_boost * max(0.0, float(vec[S.AER_MULT])))` |

**`run_v2._aeration_kw`**

| Ligne | N° | Code |
|---|---|---|
| 535 | F12 | `mult = max(0.0, float(vec[S.AER_MULT]))` |
| 538 | F12 | `o2 = max(0.0, float(vec[S.O2]))` |
| 539 | F12 | `kla_boost = 1.0 + bp.kla_boost_max * max(0.0, 1.0 - o2 / bp.DO_cible) if bp.DO_cible > 0.0 else 1.0` |
| 540 | F12 | `sotr_kg_h = bp.k_La_20 * kla_boost * mult * 9.09 * volume_m3 * 1e-3` |
| 541 | F12 | `return sotr_kg_h / max(1e-6, sae_kgO2_kWh)` |

**`run_v2._gas_flux`**

| Ligne | N° | Code |
|---|---|---|
| 547 | F13 | `c_o2 = bio.nu_T[i_o2] * rb` |
| 548 | F13 | `c_dic = bio.nu_T[i_dic] * rb` |
| 553 | F13 | `c_o2 = np.concatenate((c_o2, env.nu_T[i_o2] * re, [ex[i_o2]]))` |
| 554 | F13 | `c_dic = np.concatenate((c_dic, env.nu_T[i_dic] * re, [ex[i_dic]]))` |

**`run_v2.observe`**

| Ligne | N° | Code |
|---|---|---|
| 571 | F14 | `eb = bio.external_flux(rb_b) + env.external_flux(re_b)` |
| 572 | F14 | `ep_ = bio.external_flux(rb_p) + env.external_flux(re_p)` |
| 573 | F14 | `aer_acc += COMP @ (0.5 * dt * (eb + ep_) * volume_m3)` |
| 574 | F14 | `alk_dose_eq += 0.5 * dt * (float(rb_b[idx_alk_dose]) + float(rb_p[idx_alk_dose])) * volume_m3` |
| 575 | F14 | `carb_dose_g += 0.5 * dt * (float(rb_b[idx_carb_dose]) + float(rb_p[idx_carb_dose]) + float(rb_b[idx_carb_dose_xs]) + float(rb_p[idx_carb_dose_xs])) * volume_m3` |
| 577 | F14 | `kwh_aer += 0.5 * (_aeration_kw(yb) + _aeration_kw(yp)) * dt * 24.0` |
| 578 | F14 | `lost = 0.5 * ((ex_vec - _clip(yb)) + (ex_vec - _clip(yp)))` |
| 579 | F14 | `clip_acc += COMP @ (lost * dt * volume_m3)` |

**`run_v2._rhs`**

| Ligne | N° | Code |
|---|---|---|
| 582 | F14 | `return bio.rhs(yy) + env.rhs(yy, _kla_eff_d(yy)) + _clip(yy)` |

**`run_v2`**

| Ligne | N° | Code |
|---|---|---|
| 610 | F15 | `kg_tampon_par_eq = (_MOLAR_NAHCO3 if bp.C_per_eq > 0.0 else 37.046) / 1000.0` |

**`run_v2._quantite`**

| Ligne | N° | Code |
|---|---|---|
| 625 | F15 | `return max(0.0, v) if math.isfinite(v) else 0.0` |

**`run_v2._rejouer_jour`**

| Ligne | N° | Code |
|---|---|---|
| 635 | F15 | `cod = kg * 1000.0 * src_j.g_cod_per_g` |
| 637 | F15 | `dvec[int(S.XS if src_j.route == "XS" else S.SMEL)] = cod / volume_m3` |
| 638 | F15 | `yy = yy + dvec` |
| 639 | F15 | `ext_acc += COMP @ (dvec * volume_m3)` |
| 640 | F15 | `carb_pulse_g += cod` |
| 641 | F15 | `action_log.append({"t_d": t_d, "kind": "carbon", "amount_gCOD": cod, "source": src_j.key, "amount_product_g": kg * 1000.0, "rejeu": 1.0})` |
| 646 | F15 | `eq = kg * 1000.0 / _MOLAR_NAHCO3` |
| 648 | F15 | `dvec[int(S.ALK)] = eq / volume_m3` |
| 649 | F15 | `dvec[int(S.DIC)] = eq * bp.C_per_eq / volume_m3` |
| 650 | F15 | `yy = yy + dvec` |
| 651 | F15 | `ext_acc += COMP @ (dvec * volume_m3)` |
| 652 | F15 | `alk_dose_eq += eq` |
| 659 | F15 | `ext_acc += d_el` |
| 660 | F15 | `water_used_m3 += v_w` |
| 661 | F15 | `purged_water_m3 += v_w` |
| 662 | F15 | `purged_ms_kg += p_ms` |
| 663 | F15 | `n_purges += 1` |
| 668 | F15 | `yy, d_el, v_w = _dilution(yy, volume_m3, m3 / volume_m3, mk)` |
| 670 | F15 | `ext_acc += d_el` |
| 671 | F15 | `water_used_m3 += v_w` |
| 672 | F15 | `exchanged_water_m3 += v_w` |
| 673 | F15 | `n_exch += 1` |
| 678 | F15 | `d_nacl_g_m3 = kg * 1000.0 / volume_m3` |
| 679 | F15 | `cl_now = float(yy[S.CL]) if float(yy[S.CL]) > 0.0 else 0.55 * max(0.0, float(yy[S.SAL]))` |
| 681 | F15 | `yy[S.CL] = cl_now + d_nacl_g_m3 / (1.0 + _MOLAR_NA_OVER_CL)` |
| 682 | F15 | `yy[S.SAL] = float(yy[S.SAL]) + d_nacl_g_m3` |
| 683 | F15 | `salt_added_kg += kg` |
| 688 | F15 | `dvec[int(S.PO4)] = g_p / volume_m3` |
| 689 | F15 | `yy = yy + dvec` |
| 690 | F15 | `ext_acc += COMP @ (dvec * volume_m3)` |
| 691 | F15 | `po4_added_gP += g_p` |
| 698 | F15 | `ext_acc += d_el` |
| 699 | F15 | `water_used_m3 += v_w` |
| 700 | F15 | `drained_ms_kg += d_ms` |
| 701 | F15 | `n_drains += 1` |

**`run_v2`**

| Ligne | N° | Code |
|---|---|---|
| 714 | F16 | `t_sub = step_idx * dt_macro` |
| 715 | F16 | `step_idx += 1` |
| 718 | F16 | `j_now = int(math.floor(t_sub + 1e-9))` |
| 732 | F16 | `if bp.probiotic_interval_d > 0.0 and t_sub + 1e-12 >= next_probiotic:` |
| 738 | F16 | `next_probiotic += bp.probiotic_interval_d` |
| 742 | F16 | `exces = max(0.0, bp.probiotic_cfu_ml - bp.probiotic_ref_cfu)` |
| 743 | F16 | `bp.probiotic_cfu_ml = bp.probiotic_ref_cfu + exces * 0.5 ** ( dt_macro / max(1e-9, bp.probiotic_half_life_d))` |
| 747 | F16 | `span = math.log10(max(bp.probiotic_full_cfu_ml, 10.0 * bp.probiotic_ref_cfu) / max(1.0, bp.probiotic_ref_cfu))` |
| 749 | F16 | `fish.probiotic_eff = min(1.0, max(0.0, math.log10( max(bp.probiotic_cfu_ml, 1.0) / max(1.0, bp.probiotic_ref_cfu)) / span))` |
| 754 | F17 | `fish.ration_imposee_g_d = None if r_jour is None else 1000.0 * max(0.0, r_jour)` |
| 757 | F17 | `load = fex.tan_load_gN_m3_d * advice["carbon_scale"]` |
| 768 | F18 | `net_o2 = float(bio.rhs(y)[S.O2] + env.rhs(y, _kla_eff_d(y))[S.O2] + ex_vec[S.O2])` |
| 771 | F18 | `dt_safe = 0.5 * o2_now / (-net_o2)` |
| 772 | F18 | `n_sub = int(min(96, max(1, math.ceil(dt_macro / max(dt_safe, 1e-9)))))` |
| 773 | F18 | `dt_sub = dt_macro / n_sub` |

**`run_v2.fallback`**

| Ligne | N° | Code |
|---|---|---|
| 780 | F19 | `dydt = (bio.nu_T @ rb) + (env.nu_T @ re) + eff_ex` |
| 781 | F19 | `cons = np.maximum(0.0, -dydt)` |
| 784 | F19 | `if u > 0.0 and u * dtt > yy[i]:` |
| 785 | F19 | `alpha = min(alpha, yy[i] / (u * dtt))` |
| 786 | F19 | `alpha = max(0.0, min(1.0, alpha))` |
| 787 | F19 | `eflux = bio.external_flux(rb) + env.external_flux(re)` |
| 788 | F19 | `aer_acc += COMP @ (alpha * dtt * eflux * volume_m3)` |
| 789 | F19 | `clip_acc += COMP @ (alpha * dtt * (ex_vec - eff_ex) * volume_m3)` |
| 790 | F19 | `alk_dose_eq += alpha * dtt * float(rb[idx_alk_dose]) * volume_m3` |
| 791 | F19 | `carb_dose_g += alpha * dtt * (float(rb[idx_carb_dose]) + float(rb[idx_carb_dose_xs])) * volume_m3` |
| 793 | F19 | `kwh_aer += _aeration_kw(yy) * alpha * dtt * 24.0` |
| 794 | F19 | `return np.maximum(yy + alpha * dtt * dydt, 0.0), alpha` |

**`run_v2`**

| Ligne | N° | Code |
|---|---|---|
| 798 | F20 | `y = _with_env(y, t_sub + _sub * dt_sub)` |
| 805 | F20 | `bio.set_fish_tan_load(fex.tan_load_gN_m3_d * advice["carbon_scale"])` |
| 809 | F20 | `nan_count += 1` |
| 812 | F20 | `dt_eff = dt_sub * solver.last_frac` |
| 814 | F20 | `water_used_m3 += ep.evap_rate_d * volume_m3 * dt_eff` |
| 818 | F20 | `tan_load_acc += fex.tan_load_gN_m3_d * advice["carbon_scale"] * dt_eff` |
| 819 | F20 | `pools_acc += (fex.fish_body + fex.solids) * dt_eff` |
| 820 | F20 | `ext_acc += fex.feed_ext * dt_eff` |
| 821 | F20 | `closure_acc += fex.closure * dt_eff` |
| 827 | F21 | `t_next = step_idx * dt_macro` |
| 828 | F21 | `if not continu_carbone and not rejeu_carbone and t_next + 1e-12 >= next_carbon:` |
| 832 | F21 | `dvec, cod = bio.carbon_pulse( y, tan_mesure * advice["carbon_scale"], 1.0)` |
| 838 | F21 | `y = y + dvec` |
| 839 | F21 | `ext_acc += COMP @ (dvec * volume_m3)` |
| 840 | F21 | `carb_pulse_g += cod * volume_m3` |
| 842 | F21 | `action_log.append({ "t_d": t_next, "kind": "carbon", "amount_gCOD": cod * volume_m3, "source": src.key, "amount_product_g": cod * volume_m3 / src.g_cod_per_g, "mode": carbon_mode, "tan_mg_l": tan_mesure, })` |
| 848 | F21 | `next_carbon += pas_carbone_d` |
| 850 | F22 | `if purge_tss_cible is not None and t_next + 1e-12 >= next_purge:` |
| 856 | F22 | `ext_acc += d_el` |
| 857 | F22 | `water_used_m3 += v_w` |
| 858 | F22 | `purged_water_m3 += v_w` |
| 859 | F22 | `purged_ms_kg += p_ms` |
| 860 | F22 | `n_purges += 1` |
| 862 | F22 | `next_purge += purge_interval_d` |
| 864 | F22 | `if exchange_no3_cible is not None and t_next + 1e-12 >= next_exch:` |
| 867 | F22 | `ext_acc += d_el` |
| 868 | F22 | `water_used_m3 += v_w` |
| 869 | F22 | `exchanged_water_m3 += v_w` |
| 870 | F22 | `n_exch += 1` |
| 872 | F22 | `next_exch += exchange_interval_d` |
| 874 | F22 | `if drain_enabled and t_next + 1e-12 >= next_drain:` |
| 881 | F22 | `ext_acc += d_el` |
| 882 | F22 | `water_used_m3 += v_w` |
| 883 | F22 | `drained_ms_kg += d_ms` |
| 884 | F22 | `n_drains += 1` |
| 886 | F22 | `next_drain += sludge_interval_d` |
| 889 | F23 | `cl_target = salt_no2_cible_ratio * float(y[S.NO2])` |
| 890 | F23 | `cl_now = float(y[S.CL]) if float(y[S.CL]) > 0.0 else 0.55 * max(0.0, float(y[S.SAL]))` |
| 892 | F23 | `d_cl = cl_target - cl_now` |
| 893 | F23 | `d_nacl_g_m3 = d_cl * (1.0 + _MOLAR_NA_OVER_CL)` |
| 896 | F23 | `y[S.CL] = cl_now + d_cl` |
| 897 | F23 | `y[S.SAL] = float(y[S.SAL]) + d_nacl_g_m3` |
| 898 | F23 | `nacl_kg = d_nacl_g_m3 * volume_m3 / 1000.0` |
| 899 | F23 | `salt_added_kg += nacl_kg` |
| 903 | F24 | `d_po4 = max(0.0, po4_dose_target - float(y[S.PO4]))` |
| 907 | F24 | `y = y + dvec_p` |
| 908 | F24 | `ext_acc += COMP @ (dvec_p * volume_m3)` |
| 909 | F24 | `dp_g = d_po4 * volume_m3` |
| 910 | F24 | `po4_added_gP += dp_g` |
| 914 | F25 | `alk_now = _CACO3_PAR_EQ * alk_titree(float(y[S.ALK]), float(y[S.PO4]))` |
| 916 | F25 | `eq_m3 = (alk_min_cible + alk_dose_pas - alk_now) / _CACO3_PAR_EQ` |
| 919 | F25 | `dvec_a[S.DIC] = eq_m3 * bp.C_per_eq` |
| 920 | F25 | `y = y + dvec_a` |
| 921 | F25 | `ext_acc += COMP @ (dvec_a * volume_m3)` |
| 922 | F25 | `alk_dose_eq += eq_m3 * volume_m3` |
| 923 | F25 | `alk_note_eq += eq_m3 * volume_m3` |
| 924 | F25 | `action_log.append({"t_d": t_next, "kind": "bicarbonate", "mode": "alk_min", "amount_kg": eq_m3 * volume_m3 * kg_tampon_par_eq})` |
| 928 | F25 | `if t_next >= prochain_jour_alk - 1e-9:` |
| 929 | F25 | `prochain_jour_alk += 1.0` |
| 930 | F25 | `kg_ph = (alk_dose_eq - alk_note_eq) * kg_tampon_par_eq` |
| 937 | F26 | `org_ms = conv_org * sum( max(0.0, float(y[int(s)])) for s in (S.XH, S.XS, S.XALG, S.XEPS) )` |
| 941 | F26 | `d_cod = (floc_seed_target - org_ms) / max(1e-9, conv_org)` |
| 944 | F26 | `y = y + dvec` |
| 945 | F26 | `ext_acc += COMP @ (dvec * volume_m3)` |
| 946 | F26 | `floc_added_ms_kg += (floc_seed_target - org_ms) * volume_m3 / 1000.0` |
| 947 | F26 | `n_floc_added += 1` |
| 948 | F26 | `action_log.append({ "t_d": t_next, "kind": "floc_seed", "amount_ms": (floc_seed_target - org_ms) * volume_m3 / 1000.0, "floc_ms_before": org_ms, })` |
| 955 | F27 | `min_y = np.minimum(min_y, y)` |
| 956 | F27 | `water_change = COMP @ ((y - y0) * volume_m3)` |
| 957 | F27 | `res_vec = water_change + pools_acc + closure_acc - aer_acc - ext_acc + clip_acc` |
| 958 | F27 | `floor = np.maximum(np.maximum(np.abs(inv0), np.abs(aer_acc) + np.abs(ext_acc)), 1.0)` |
| 959 | F27 | `drift_max = np.maximum(drift_max, np.abs(res_vec) / floor)` |
| 964 | F27 | `carb_rec = carb_dose_g - carb_rec0` |
| 966 | F27 | `action_log.append({ "t_d": rec * record_d, "kind": "carbon", "amount_gCOD": carb_rec, "source": src.key, "amount_product_g": carb_rec / src.g_cod_per_g, })` |
| 971 | F28 | `ts.append(rec * record_d)` |
| 985 | F28 | `ph_arr = np.array([ speciate_newton(yk[S.ALK], yk[S.DIC], yk[S.TEMP], sal_ppt=yk[S.SAL] * 1e-3, po4_gP_m3=yk[S.PO4], borate=True).ph for yk in y_arr ])` |
| 990 | F28 | `water_change = COMP @ ((y - y0) * volume_m3)` |
| 991 | F28 | `final_res = water_change + pools_acc + closure_acc - aer_acc - ext_acc + clip_acc` |
| 995 | F29 | `bio_kg = fish.N * fish.W / 1000.0` |
| 996 | F29 | `gain_kg = (fish.N * fish.W - fish.N0 * fish.W0) / 1000.0` |
| 997 | F29 | `dead_kg = fish.dead_g / 1000.0` |
| 998 | F29 | `bio_gain_kg = gain_kg + dead_kg` |
| 999 | F29 | `feed_kg = fish.feed_eaten_g / 1000.0` |
| 1000 | F29 | `ration_kg = fish.feed_ration_g / 1000.0` |
| 1014 | F30 | `ge_kj = 23.6 * cp_p + 39.5 * fat_p + 17.2 * carb_p` |
| 1015 | F30 | `de_calc_kj = (23.6 * fp.ADC_P_pellet * cp_p + 39.5 * fp.ADC_Fat_pellet * fat_p + 17.2 * fp.ADC_Carb_pellet * carb_p)` |
| 1018 | F30 | `starch_p = fp.starch_frac_nfe * carb_p` |
| 1019 | F30 | `ne_kj = (fp.ne_cp * fp.ADC_P_pellet * cp_p + fp.ne_fat * fp.ADC_Fat_pellet * fat_p + fp.ne_starch * fp.ADC_Starch * starch_p + fp.ne_nsp * fp.ADC_NSP * (carb_p - starch_p))` |
| 1026 | F30 | `dp_de = 1000.0 * fish.cp_last * adc_p_eff / max(1e-9, de_eff)` |
| 1027 | F30 | `ed_inc_fin = fp.ed_inc_const if fp.ed_inc_const > 0.0 else fp.a_ED + 2.0 * fp.b_ED * fish.W` |
| 1028 | F30 | `ed_gain_kj = 23.6 * fp.PD_fish + 39.5 * fp.PL_fish` |
| 1029 | F31 | `fish_stats = { "n_fish": fish.N, "w_mean_g": fish.W, "biomass_kg": bio_kg, "survival_pct": 100.0 * fish.N / fish.N0, "feed_kg": feed_kg, "feed_nominal_kg": ration_kg, "grazed_ms_kg": fish.grazed_ms_g / 1000.0, "de_pellet_mj": fish.de_pellet_kj / 1000.0, "de_floc_mj": fish.de_floc_kj / 1000.0, "dead_kg": dead_kg, "fcr_bio": feed_kg / bio_gain_kg if bio_gain_kg > 1e-9 else float("nan"), "fcr_eaten": feed_kg / gain_kg if gain_kg > 1e-9 else float("nan"), "fcr_nominal": ration_kg / gain_kg if gain_kg > 1e-9 else float("nan"), "cp_feed_pct": 100.0 * fish.cp_last, "cp_feed_mean_pct": 100.0 * fish.cp …` |
| 1070 | F32 | `inputs: dict[str, float \| str] = { "smel_g": max(0.0, carb_dose_g + carb_pulse_g), "carbon_product_g": max(0.0, carb_dose_g + carb_pulse_g) / src.g_cod_per_g, "carbon_source": src.key, "alk_eq": max(0.0, alk_dose_eq), "kwh_aer": kwh_aer, "water_m3": water_used_m3, "purged_water_m3": purged_water_m3, "exchanged_water_m3": exchanged_water_m3, "purged_ms_kg": purged_ms_kg, "drained_ms_kg": drained_ms_kg, "salt_added_kg": salt_added_kg, "po4_added_gP": po4_added_gP, "floc_added_ms_kg": floc_added_ms_kg, "n_floc_added": float(n_floc_added), }` |
| 1088 | F32 | `inputs[f"feed_kg::{name}"] = g / 1000.0` |
| 1090 | F32 | `inputs[f"feed_eaten_kg::{name}"] = g / 1000.0` |
| 1091 | F32 | `return RunResult( t=np.asarray(ts, dtype=float), y=y_arr, ph=ph_arr, w_mean_ts=np.asarray(w_ts, dtype=float) if w_ts is not None else None, min_y=min_y, nan_count=nan_count, drift_max={e: float(drift_max[i]) for i, e in enumerate(ELEMENTS)}, final_residual={e: float(final_res[i]) for i, e in enumerate(ELEMENTS)}, solver_stats=dict(solver.stats), fish_stats=fish_stats, diagnostic=diag, n_purges=n_purges, n_exchanges=n_exch, n_drains=n_drains, elapsed_s=time.perf_counter() - t0_wall, inputs_used=inputs, closure_residual={e: float(closure_acc[i]) for i, e in enumerate(ELEMENTS)}, action_log=tuple …` |

## solver.py

**`heun_step`**

| Ligne | N° | Code |
|---|---|---|
| 17 | G1 | `y_p = y + dt * k1` |
| 19 | G1 | `y_new = y + 0.5 * dt * (k1 + k2)` |
| 20 | G1 | `err = 0.5 * dt * (k2 - k1)` |

**`rk4_step`**

| Ligne | N° | Code |
|---|---|---|
| 27 | G2 | `k2 = np.asarray(rhs(y + 0.5 * dt * k1), dtype=float)` |
| 28 | G2 | `k3 = np.asarray(rhs(y + 0.5 * dt * k2), dtype=float)` |
| 29 | G2 | `k4 = np.asarray(rhs(y + dt * k3), dtype=float)` |
| 30 | G2 | `return y + dt * (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0` |

**`fixed_dt_integrate`**

| Ligne | N° | Code |
|---|---|---|
| 35 | G2 | `n = int(round(t_end / dt))` |

**`AdaptiveRK2.__init__`**

| Ligne | N° | Code |
|---|---|---|
| 65 | G3 | `self.dt = max(self.dt_min, self.dt_max * 0.25)` |

**`AdaptiveRK2.advance`**

| Ligne | N° | Code |
|---|---|---|
| 83 | G3 | `while dt_total - t > 1e-12:` |
| 84 | G3 | `rem = dt_total - t` |
| 89 | G3 | `y_p = y + dt * k1` |
| 91 | G3 | `y_new = y + 0.5 * dt * (k1 + k2)` |
| 92 | G3 | `err = 0.5 * dt * (k2 - k1)` |
| 94 | G3 | `scale = self.atol + self.rtol * np.maximum(np.abs(y), np.abs(y_new))` |
| 95 | G3 | `en = float(np.max(np.abs(err) / scale))` |
| 96 | G3 | `ok = ( math.isfinite(en) and en <= 1.0 and bool(np.all(np.isfinite(y_new))) and float(np.min(y_new)) >= -POS_FLOOR )` |
| 103 | G3 | `y_clean = np.maximum(y_new, 0.0)` |
| 107 | G3 | `t += dt` |
| 108 | G3 | `self.stats["accepted"] += 1` |
| 111 | G3 | `fac = 2.0 if en <= 1e-30 else min(2.0, max(0.2, 0.9 * (en ** -0.5)))` |
| 112 | G3 | `self.dt = max(self.dt_min, min(self.dt_max, dt * fac))` |
| 114 | G3 | `self.stats["rejected"] += 1` |
| 115 | G3 | `self.dt = dt * 0.5` |
| 118 | G3 | `lost += (1.0 - frac) * rem` |
| 120 | G3 | `self.stats["fallback"] += 1` |
| 122 | G3 | `self.dt = max(self.dt_min * 16.0, self.dt_max * 0.25)` |
| 124 | G3 | `self.stats["fallback_lost_d"] += lost` |
| 125 | G3 | `self.last_frac = max(0.0, min(1.0, 1.0 - lost / dt_total))` |

## advisor.py

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 18 | H1 | `_CO2_C_TO_MG_L = MOLAR_MASS_CO2 / MOLAR_MASS_C` |

**`AdaptivePilot.step_advice`**

| Ligne | N° | Code |
|---|---|---|
| 145 | H2 | `o2 = max(0.0, v[S.O2])` |
| 146 | H2 | `no2 = max(0.0, v[S.NO2])` |
| 147 | H2 | `po4 = max(0.0, v[S.PO4])` |
| 148 | H2 | `alk = max(0.0, v[S.ALK])` |
| 149 | H2 | `h2s_tot = max(0.0, v[S.H2S])` |
| 151 | H2 | `sal = max(0.0, v[S.SAL]) * 1e-3` |
| 154 | H2 | `uia = max(0.0, v[S.TAN]) / (1.0 + 10.0 ** (pka_nh4(tc, sal) - carb.ph))` |
| 155 | H2 | `h2s_free = h2s_tot / (1.0 + 10.0 ** (carb.ph - pka_h2s(tc, sal)))` |
| 156 | H2 | `co2_mg_l = max(0.0, carb.co2_free_gC_m3) * _CO2_C_TO_MG_L` |
| 159 | H2 | `self.min_o2 = min(self.min_o2, o2)` |
| 160 | H2 | `self.max_uia = max(self.max_uia, uia)` |
| 161 | H2 | `self.max_no2 = max(self.max_no2, no2)` |
| 162 | H2 | `self.max_h2s = max(self.max_h2s, h2s_tot)` |
| 163 | H2 | `self.max_h2s_free = max(self.max_h2s_free, h2s_free)` |
| 164 | H2 | `self.min_po4 = min(self.min_po4, po4)` |
| 166 | H2 | `self.min_alk = min(self.min_alk, alk_titree(alk, po4))` |
| 167 | H2 | `self.max_co2_mg_l = max(self.max_co2_mg_l, co2_mg_l)` |
| 168 | H2 | `self.max_tss = max(self.max_tss, tss)` |
| 169 | H2 | `self.min_ph = min(self.min_ph, carb.ph)` |
| 170 | H2 | `self.max_ph = max(self.max_ph, carb.ph)` |
| 171 | H2 | `self.min_temp = min(self.min_temp, tc)` |
| 172 | H2 | `self.max_temp = max(self.max_temp, tc)` |
| 175 | H2 | `self.outage_steps += 1` |
| 179 | H2 | `cl_eff = v[S.CL] if v[S.CL] > 0.0 else 0.55 * max(0.0, v[S.SAL])` |
| 180 | H2 | `self.min_cl_no2_ratio = min(self.min_cl_no2_ratio, cl_eff / no2)` |
| 182 | H2 | `org_cod = max(0.0, float(y[S.XH] + y[S.XALG] + y[S.XEPS] + y[S.XS]))` |
| 184 | H2 | `self.max_alg_share = max(self.max_alg_share, max(0.0, v[S.XALG]) / org_cod)` |
| 190 | H2 | `bio_kg_m3 = (fish.N * fish.W) / (1000.0 * max(1e-9, volume))` |
| 199 | H3 | `half = max(1e-9, 0.5 * cfg.o2_hypoxia)` |
| 200 | H3 | `stress_cut = min(stress_cut, max(0.0, (o2 - half) / half))` |
| 202 | H3 | `stress_cut = min(stress_cut, max(cfg.uia_cut_floor, 1.0 - (uia - cfg.uia_alert) / cfg.uia_cut_slope))` |
| 204 | H3 | `stress_cut = min(stress_cut, max(0.3, 1.0 - (no2 - cfg.no2_cut_thresh) / 10.0))` |
| 206 | H3 | `stress_cut = min(stress_cut, 0.3)` |
| 207 | H3 | `if tss > (mes_max := max(cfg.tss_gill_alert, 1.2 * cfg.tss_cible)):` |
| 208 | H3 | `stress_cut = min(stress_cut, max(0.5, 1.0 - (tss - mes_max) / 300.0))` |
| 210 | H3 | `floc_rich = (y[S.XH] + y[S.XALG] + y[S.XEPS]) * self.bio_p.conv_COD_VSS` |
| 214 | H3 | `nominal = max(cfg.feed_frac_min, cfg.feed_frac_base - bonus_graz)` |
| 215 | H3 | `feed_frac = nominal * stress_cut` |
| 221 | H4 | `debut = cfg.carbon_tss_cutoff * max(1.0, cfg.tss_cible)` |
| 222 | H4 | `fin = max(debut + 1.0, mes_max)` |
| 228 | H4 | `carbon_scale = (fin - tss) / (fin - debut)` |
| 231 | H5 | `ff_boost = cfg.ff_boost * min(1.0, bio_kg_m3 / cfg.bio_ref_kg_m3)` |
| 232 | H5 | `do_cible = cfg.target_do + ff_boost` |
| 234 | H5 | `do_cible = max(do_cible, cfg.target_do + cfg.do_margin_ff)` |

**`AdaptivePilot._track_limits`**

| Ligne | N° | Code |
|---|---|---|
| 241 | H6 | `dens_lim = (bio_kg_m3 / max(1e-6, fish.p.DENS_50)) ** fish.p.DENS_n` |
| 243 | H6 | `self.limit_counts["do"] += 1` |
| 245 | H6 | `self.limit_counts["uia"] += 1` |
| 247 | H6 | `self.limit_counts["density"] += 1` |
| 251 | H6 | `self.limit_counts[lim] += 1` |
| 255 | H6 | `self.limit_counts["protein" if dw_p <= dw_e else "energy"] += 1` |

**`AdaptivePilot.summarize`**

| Ligne | N° | Code |
|---|---|---|
| 263 | H7 | `n_tot = sum(self.limit_counts.values())` |
| 264 | H7 | `tot = max(1, n_tot)` |
| 265 | H7 | `shares = {k: 100.0 * v / tot for k, v in self.limit_counts.items()}` |
| 266 | H7 | `dom = max(shares, key=shares.get) if n_tot > 0 else "indéterminé"` |
| 279 | H7 | `msg += f" avec ratio Cl-/NO2- insuffisant ({self.min_cl_no2_ratio:.1f} < {cfg.cl_no2_min_ratio:.0f}) : ajouter NaCl."` |
| 281 | H7 | `msg += " : vérifier NOB, O2 (> 4 mg/L) et ne pas sur-purger."` |
| 289 | H7 | `recs.append(f"Alcalinité titrée basse ({self.min_alk:.2f} meq/L = {50.04 * self.min_alk:.0f} mg CaCO3/L < {cfg.alk_min_alert:.1f}) : tamponner au NaHCO3/CaCO3.")` |
| 292 | H7 | `elif np.isfinite(self.min_ph) and (self.max_ph - self.min_ph) > cfg.ph_swing_alert:` |
| 293 | H7 | `recs.append(f"Amplitude pH élevée ({self.max_ph - self.min_ph:.2f} unités) : renforcer KH et surveiller bloom algal.")` |
| 304 | H7 | `recs.append(f"Dominance algale ({100*self.max_alg_share:.0f}% du floc) : risque chute O2 nocturne, ombrager ou ajuster C:N.")` |
| 306 | H7 | `depth_fin = max(0.05, float(final_y[S.DEPTH]))` |
| 308 | H7 | `bed_cod_m2 = float(final_y[S.XSED]) * depth_fin` |
| 309 | H7 | `bed_ms_m2 = (conv_org * float(final_y[S.XSED]) + float(final_y[S.XSED_MIN])) * depth_fin` |
| 316 | H7 | `recs.append( f"Envasement total élevé ({bed_ms_m2:.0f} > {cfg.bed_load_ms_alert:.0f} g MS/m2, " f"dont minéral {float(final_y[S.XSED_MIN]) * depth_fin:.0f} g/m2) : " "activer sludge_target_ms_gMS_m2." )` |
| 328 | H7 | `if cp_p > 0.0 and cp_f + 1.0 < cp_p:` |
| 333 | H7 | `elif cp_p > 0.0 and cp_f > cp_p + 3.0:` |

## economics.py

**`compute_economics`**

| Ligne | N° | Code |
|---|---|---|
| 54 | I1 | `carbon_kg = float(u.get("carbon_product_g", 0.0)) / 1000.0` |
| 62 | I1 | `alk_kg = float(u.get("alk_eq", 0.0)) * (0.084007 if cfg.bio.C_per_eq > 0.0 else 0.037046)` |
| 66 | I1 | `phosphore_kg = float(u.get("po4_added_gP", 0.0)) / 1000.0` |
| 71 | I1 | `dur_j = float(res.t[-1] - res.t[0]) if len(res.t) > 0 else float(cfg.duration_d)` |
| 72 | I1 | `n_apports = math.ceil(dur_j / max(1e-9, float(eco.probiotic_interval_j)) - 1e-9) if prob_on else 0` |
| 73 | I1 | `probiotic_kg = n_apports * float(eco.probiotic_g_m3) * float(cfg.volume_m3) / 1000.0` |
| 76 | I2 | `revenue = harvest_kg * eco.fish_per_kg` |
| 77 | I2 | `costs: dict[str, float] = { "feed": feed_kg * eco.feed_per_kg, "carbon": carbon_kg * carbon_price, "alk": alk_kg * eco.alk_per_kg, "electricity": kwh_aer * eco.kwh, "water": water_m3 * eco.water_per_m3, }` |
| 85 | I2 | `costs["probiotic"] = probiotic_kg * float(eco.probiotic_per_kg)` |
| 87 | I2 | `costs["salt"] = salt_kg * float(getattr(eco, "salt_per_kg", salt_per_kg))` |
| 89 | I2 | `costs["phosphorus"] = phosphore_kg * float(eco.phosphorus_per_kg)` |
| 91 | I2 | `costs["fingerlings"] = float(cfg.n_fish) * float(fingerling_price)` |
| 94 | I2 | `costs["fixed_labor"] = dur * float(fixed_cost_per_d)` |
| 100 | I2 | `costs[f"feed:{name}"] = kg * prices.get(name, eco.feed_per_kg)` |
| 102 | I2 | `costs["feed"] = sum(v for k, v in costs.items() if k.startswith("feed:"))` |
| 103 | I2 | `total_cost = sum(v for k, v in costs.items() if not k.startswith("feed:"))` |
| 104 | I3 | `return { "inputs": { "feed_kg": feed_kg, "feed_by_product": feed_lines, "carbon_kg": carbon_kg, "molasses_kg": carbon_kg, "carbon_source": src_key, "carbon_unit_price": carbon_price, "alk_kg": alk_kg, "salt_kg": salt_kg, "phosphorus_kg": phosphore_kg, "probiotic_kg": probiotic_kg, "probiotic_used": bool(prob_on), "probiotic_unit_price": float(eco.probiotic_per_kg), "electricity_kwh": kwh_aer, "water_m3": water_m3, "purged_ms_kg": float(u.get("purged_ms_kg", 0.0)), "drained_ms_kg": float(u.get("drained_ms_kg", 0.0)), }, "costs": costs, "total_cost": total_cost, "revenue": revenue, "net_margin": …` |

**`optimize_management`**

| Ligne | N° | Code |
|---|---|---|
| 221 | I4 | `x_start = np.clip(x_start, lo, hi)` |

**`optimize_management._eval`**

| Ligne | N° | Code |
|---|---|---|
| 230 | I4 | `key = (round(float(vec[0]), 6), round(float(vec[1]), 6), round(float(vec[2]), 6))` |
| 249 | I4 | `dens = float(res.fish_stats.get("biomass_kg", 0.0)) / max(1e-6, cfg.volume_m3)` |
| 250 | I4 | `depassements = [(dens - max_density_kg_m3) / max(1e-9, max_density_kg_m3)]` |
| 253 | I4 | `depassements += [ (min_o2_limit - dg.min_o2_mg_L) / max(1e-9, min_o2_limit), (dg.max_uia_mgN_L - max_uia_limit) / max(1e-9, max_uia_limit), (dg.max_no2_mgN_L - max_no2_limit) / max(1e-9, max_no2_limit), (dg.max_h2s_free_mgS_L - max_h2s_limit) / max(1e-9, max_h2s_limit)]` |
| 258 | I4 | `penalty = sum(1.0 + x for x in depassements if x > 0.0)` |
| 260 | I4 | `poids = 10.0 * max(1e-9, abs(eco["revenue"]) + abs(eco["total_cost"]))` |
| 261 | I4 | `out = (-eco["net_margin"] + poids * penalty, res, eco)` |

## scenario.py

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 21 | J1 | `ALK_FIELD_KEYS: Mapping[str, float] = { "water.alk_titree": 1.0, "water.alk_mg_caco3": 1.0 / 50.04, }` |

**`_map_state_dict`**

| Ligne | N° | Code |
|---|---|---|
| 187 | J1 | `ta_field = _pos_finite(v, f"{label}.{k}", allow_zero=True) * ALK_FIELD_KEYS[k]` |
| 196 | J2 | `warnings.append( f"{label}.{k}={val} est interprete en g/m3 (= {val*1e-3:.3f} ppt). " "Multiplier par 1000 si la valeur est en ppt." )` |

**`resolve_under`**

| Ligne | N° | Code |
|---|---|---|
| 245 | J2 | `resolved = (root.resolve() / p).resolve()` |

**`load_scenario_v2`**

| Ligne | N° | Code |
|---|---|---|
| 258 | J2 | `duration_min = _pos_finite(raw.get("duration_d", 180.0), "duration_d") * 1440.0` |
| 259 | J2 | `rec_def = max(60.0, dt_max_def)` |
| 260 | J2 | `if duration_min < rec_def or abs(round(duration_min / rec_def) * rec_def - duration_min) > 1e-6:` |
| 281 | J2 | `_record_d = cfg.record_min / 1440.0` |
| 282 | J2 | `_n_rec = cfg.duration_d / _record_d` |
| 283 | J2 | `if abs(round(_n_rec) - _n_rec) > 1e-9:` |
| 365 | J2 | `if abs(t_init - t_cfg) > 0.1:` |
| 503 | J2 | `if cfg.pilot.enabled and abs(cfg.fish.feed_frac - cfg.pilot.feed_frac_base) > 1e-9:` |

## calib.py

**`co2_mg_l`**

| Ligne | N° | Code |
|---|---|---|
| 29 | K1 | `carb = speciate_newton(y[S.ALK], y[S.DIC], y[S.TEMP], sal_ppt=max(0.0, y[S.SAL]) * 1e-3, po4_gP_m3=y[S.PO4], borate=True)` |
| 31 | K1 | `return carb.co2_free_gC_m3 * 44.0095 / 12.011` |

**`_interp_strict`**

| Ligne | N° | Code |
|---|---|---|
| 35 | K2 | `if t_obs < ts[0] - 1e-9 or t_obs > ts[-1] + 1e-9:` |
| 42 | K2 | `w = (t_obs - ts[i - 1]) / (ts[i] - ts[i - 1])` |
| 43 | K2 | `return float((1.0 - w) * ys[i - 1] + w * ys[i])` |

**`evaluate_observations`**

| Ligne | N° | Code |
|---|---|---|
| 63 | K3 | `unknown = set(row) - known` |
| 82 | K3 | `mod_v = n if k == "n_fish" else n * _interp_strict(res.t, res.w_mean_ts, t_obs) / 1000.0` |
| 96 | K3 | `err = mod_v - obs_v` |
| 97 | K3 | `sq_err.setdefault(k, []).append(err * err)` |
| 99 | K3 | `_agg = (lambda v: float(np.median(v))) if robust else (lambda v: float(np.mean(v)))` |
| 100 | K3 | `rmse = {k: math.sqrt(_agg(v)) for k, v in sq_err.items()}` |
| 102 | K3 | `cost = float(np.mean([_agg(v) / (_DEFAULT_SCALES.get(k, 1.0) ** 2) for k, v in sq_err.items()]))` |

**`hooke_jeeves_bounded`**

| Ligne | N° | Code |
|---|---|---|
| 117 | K4 | `span = hi_a - lo_a` |
| 118 | K4 | `step = 0.10 * span` |
| 119 | K4 | `x = np.clip(np.asarray(x0, dtype=float), lo_a, hi_a)` |

**`hooke_jeeves_bounded._eval_track`**

| Ligne | N° | Code |
|---|---|---|
| 127 | K4 | `n_eval += 1` |

**`hooke_jeeves_bounded._explore`**

| Ligne | N° | Code |
|---|---|---|
| 141 | K4 | `cand[i] = min(hi_a[i], max(lo_a[i], cur[i] + sign * step[i]))` |

**`hooke_jeeves_bounded`**

| Ligne | N° | Code |
|---|---|---|
| 154 | K4 | `pat = np.clip(2.0 * x_new - x, lo_a, hi_a)` |
| 166 | K4 | `step *= 0.5` |
| 167 | K4 | `if np.all(step <= 1e-6 * span):` |

## calage.py

**`conversion_imhoff`**

| Ligne | N° | Code |
|---|---|---|
| 102 | K5 | `r = (paires["tss"] / paires["imhoff"]).astype(float)` |
| 103 | K5 | `cv = float(r.std(ddof=1) / r.mean()) if r.mean() > 0 else float("inf")` |

**`donnees_bassin`**

| Ligne | N° | Code |
|---|---|---|
| 132 | K6 | `df = df.assign(j=[(j - debut).days for j in df["jour"]])` |
| 134 | K6 | `duree = int(df["j"].max()) + 1` |
| 135 | K6 | `aliment = [float("nan")] * duree` |
| 136 | K6 | `temp = [float("nan")] * duree` |
| 145 | K6 | `serie = [0.0] * duree` |
| 161 | K6 | `o["tss"] = float(r["imhoff"]) * imhoff["rapport"]` |
| 162 | K6 | `imhoff["jours_convertis"] += 1` |
| 165 | K6 | `return { "bassin": bassin, "mise_en_eau": debut.isoformat(), "duree_d": max(duree, 2), "volume_m3": info.get("volume_m3"), "n_poissons": info.get("n_poissons"), "w0_g": w0, "aliment_kg_j": aliment, "temp_c": temp, "observations": obs, "jours_aliment": sum(1 for a in aliment if a == a), "actions": actions, "imhoff": imhoff, }` |

**`proposition`**

| Ligne | N° | Code |
|---|---|---|
| 187 | K6 | `jours = int(max((o["t_d"] for o in obs), default=0))` |
| 188 | K6 | `criteres = [ {"cle": "pesees", "libelle": "Pesées", "a": sum(1 for o in obs if "w_mean_g" in o and o["t_d"] > 0), "faut": s["pesees"]}, {"cle": "azote", "libelle": "Mesures TAN ou nitrite", "a": sum(1 for o in obs if "tan" in o or "no2" in o), "faut": s["azote"]}, {"cle": "jours", "libelle": "Jours suivis", "a": jours, "faut": s["jours"]}, {"cle": "aliment", "libelle": "Jours avec l'aliment noté", "a": aliment, "faut": math.ceil(s["part_aliment"] * max(duree, 1))}, ]` |

**`_serie_jour`**

| Ligne | N° | Code |
|---|---|---|
| 259 | K7 | `ppd = max(1, int(round(1.0 / float(res.t[1] - res.t[0]))))` |
| 262 | K7 | `i = min(len(res.t) - 1, int(round(j * ppd)))` |
| 276 | K7 | `out.append(n if cle == "n_fish" else n * w / 1000.0)` |

**`caler`**

| Ligne | N° | Code |
|---|---|---|
| 306 | K8 | `total = 2 + max_eval * len(blocs) + 2 * len(blocs)` |

**`caler.avance`**

| Ligne | N° | Code |
|---|---|---|
| 310 | K8 | `fait[0] += 1` |
| 311 | K8 | `rapport(min(0.99, fait[0] / total), msg)` |

**`caler`**

| Ligne | N° | Code |
|---|---|---|
| 328 | K8 | `x0 = np.clip([etudes.valeur_base(p, c) for c in cles], lo, hi)` |
| 339 | K8 | `largeur = hi - lo` |
| 340 | K8 | `etapes.append({ "bloc": nom, "ignore": False, "n_eval": int(out["n_eval"]), "n_obs": sum(len(o) - 1 for o in obs_b), "rmse_avant": out.get("rmse_x0") or {}, "rmse_apres": out.get("rmse_fit") or {}, "params": [{"cle": c, "avant": float(a), "apres": v, "bas": float(l), "haut": float(h), "a_la_borne": bool(min(v - l, h - v) < 0.02 * w)} for c, a, v, l, h, w in zip(cles, x0, x_fit, lo, hi, largeur)], })` |
| 348 | K8 | `rapport(min(0.99, (total - 1) / total), "Simulation avec les valeurs calées")` |
| 351 | K8 | `resultat = { "bassin": donnees.get("bassin"), "empreinte": empreinte(donnees), "duree_d": donnees["duree_d"], "n_mesures": sum(len(o) - 1 for o in obs), "jours_aliment": donnees.get("jours_aliment", 0), "actions_rejouees": sorted(donnees.get("actions") or {}), "etapes": etapes, "valeurs": valeurs, "rmse_avant": rmse_avant, "rmse_apres": _rmse(res1, cfg1, obs), "observations": obs, "courbes_avant": courbes_avant, "courbes_apres": _courbes(res1, cfg1, obs, donnees["duree_d"]), }` |

**`retrouves`**

| Ligne | N° | Code |
|---|---|---|
| 376 | K8 | `ecart = (valeurs[cle] - vrai) / (hi - lo)` |

**`jumeau`**

| Ligne | N° | Code |
|---|---|---|
| 413 | K9 | `ppd = max(1, int(round(1.0 / float(res.t[1] - res.t[0]))))` |

**`jumeau.bruite`**

| Ligne | N° | Code |
|---|---|---|
| 419 | K9 | `return max(0.0, v + rng.normal(0.0, a + r * abs(v)))` |

**`jumeau`**

| Ligne | N° | Code |
|---|---|---|
| 421 | K9 | `ration = np.asarray(res.ration_ts, dtype=float) / 1000.0` |
| 424 | K9 | `i = j * ppd` |
| 425 | K9 | `jour = j % 7` |
| 427 | K9 | `ligne["aliment"] = round(float(ration[min(len(ration) - 1, i + ppd)] - ration[i]) * (1.0 + erreur_aliment) * (1.0 + (rng.normal(0, 0.02) if bruit else 0.0)), 1)` |
| 430 | K9 | `ligne["temp"] = round(bruite("temp", float(res.y[i, int(S.TEMP)])), 1)` |
| 431 | K9 | `ligne["o2"] = round(bruite("o2", float(res.y[i, int(S.O2)])), 1)` |
| 432 | K9 | `ligne["ph"] = round(bruite("ph", float(res.ph[i])), 2)` |
| 434 | K9 | `ligne["tan"] = round(bruite("tan", float(res.y[i, int(S.TAN)])), 2)` |
| 435 | K9 | `ligne["no2"] = round(bruite("no2", float(res.y[i, int(S.NO2)])), 2)` |
| 437 | K9 | `ligne["no3"] = round(bruite("no3", float(res.y[i, int(S.NO3)])), 0)` |
| 438 | K9 | `ligne["po4"] = round(bruite("po4", float(res.y[i, int(S.PO4)])), 2)` |
| 440 | K9 | `alk = 50.04 * alk_titree(float(res.y[i, int(S.ALK)]), float(res.y[i, int(S.PO4)]))` |
| 441 | K9 | `ligne["alk"] = round(bruite("alk", alk), 0)` |
| 444 | K9 | `ligne["tss"] = round(bruite("tss", float(tss)), -1)` |
| 445 | K9 | `if j % int(pr["pesee_j"]) == 0:` |
| 446 | K9 | `ligne["poids_moyen"] = round(bruite("poids_moyen", float(res.w_mean_ts[i])), 1)` |

**`enregistrer_jumeau`**

| Ligne | N° | Code |
|---|---|---|
| 469 | K9 | `terrain.enregistrer(bassin, debut + timedelta(days=int(ligne["j"])), vals, par=par, source="jumeau", remarque=(f"Expérience jumelle — valeurs cachées : {vrais}" if ligne["j"] == 0 else ""), path=path)` |

**`borne_relative`**

| Ligne | N° | Code |
|---|---|---|
| 483 | K10 | `return (valeur - lo) / (hi - lo) if hi > lo else math.nan` |

## simulations.py

**`parametres`**

| Ligne | N° | Code |
|---|---|---|
| 116 | K11 | `modifs["n_fish"] = float(modifs.get("n_fish", 1.0)) * float(regl["densite"])` |
| 118 | K11 | `modifs["duration"] = int(round(regl["duration"]))` |

**`titre`**

| Ligne | N° | Code |
|---|---|---|
| 132 | K11 | `if "densite" in regl and abs(regl["densite"] - 1.0) > 1e-9:` |

**`series_journalieres`**

| Ligne | N° | Code |
|---|---|---|
| 158 | K11 | `jour = np.floor(frame["t"].to_numpy(dtype=float) + 1e-9).astype(int)` |
| 161 | K11 | `n = np.bincount(jour - jour.min()) if len(jour) else np.array([])` |
| 162 | K11 | `if len(n) >= 2 and n[-1] < 0.5 * np.median(n):` |
| 171 | K11 | `out[cle] = [[int(j), round(float(v), 4)] for j, v in s.items() if math.isfinite(float(v))]` |

**`executer`**

| Ligne | N° | Code |
|---|---|---|
| 184 | K11 | `return {"indicateurs": ind, "monnaie": cmp.monnaie_de(data) or "", "series": series_journalieres(data["frame"]), "tracabilite": dict(job.get("tracabilite") or {}), "duree_calcul_s": round(float(data["meta"].get("elapsed_s") or 0.0), 1)}` |

**`moyennes_bassins`**

| Ligne | N° | Code |
|---|---|---|
| 296 | K12 | `out[alias] = sum(vals) / len(vals) if vals else None` |

**`analyse.groupe`**

| Ligne | N° | Code |
|---|---|---|
| 308 | K12 | `m = sum(x) / n if n else None` |
| 309 | K12 | `sd = (math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1)) if n >= 2 and m is not None else None)` |

**`analyse`**

| Ligne | N° | Code |
|---|---|---|
| 317 | K13 | `diff = gx["moyenne"] - gt["moyenne"]` |
| 320 | K13 | `out["difference_pct"] = 100.0 * diff / abs(gt["moyenne"])` |
| 322 | K13 | `vt, vx = gt["ecart_type"] ** 2 / gt["n"], gx["ecart_type"] ** 2 / gx["n"]` |
| 323 | K13 | `se_ = math.sqrt(vt + vx)` |
| 325 | K13 | `ddl = (vt + vx) ** 2 / (vt ** 2 / (gt["n"] - 1) + vx ** 2 / (gx["n"] - 1))` |
| 327 | K13 | `out["ic95"] = [diff - q * se_, diff + q * se_]` |
| 328 | K13 | `out["p"] = float(2 * stats.t.sf(abs(diff / se_), ddl))` |

**`references`**

| Ligne | N° | Code |
|---|---|---|
| 394 | K14 | `r = len(ligne) - len(ligne.lstrip())` |
| 399 | K14 | `apports[-1] += " " + s` |
| 402 | K14 | `retrait = 10 ** 6 if apports else -1` |
| 409 | K14 | `out.append({"id": f"r{len(out) + 1}", "section": section, "sous_section": sous, "titre": titre.strip().rstrip("."), "precision": reste.replace("*", ""), "apports": [a.replace("**", "").replace("*", "") for a in apports], "lien": liens[0] if liens else None, "a_verifier": "à vérifier" in " ".join(lignes)})` |

## comparaison.py

**`indicateurs`**

| Ligne | N° | Code |
|---|---|---|
| 110 | K15 | `return { "w_final": _f(s.get("w_mean_g")), "biomasse": _f(s.get("biomass_kg")), "fcr_dist": _f(s.get("fcr_nominal")), "fcr": _f(s.get("fcr_eaten")), "survie": _f(s.get("survival_pct")), "aliment": _f(s.get("feed_nominal_kg", s.get("feed_kg"))), "marge": _f(eco.get("net_margin")), "cout_kg": _f(eco.get("cost_per_kg_fish")), "kwh_kg": _f(eco.get("kwh_per_kg_fish")), "o2_min": _min(frame, "o2"), "nh3_max": _max(frame, "nh3"), "no2_max": _max(frame, "no2"), "no3_final": _f(frame["no3"].iloc[-1]) if "no3" in frame else float("nan"), "tss_moy": _f(frame["tss"].mean()) if "tss" in frame else float("n …` |

**`tableau_indicateurs`**

| Ligne | N° | Code |
|---|---|---|
| 150 | K15 | `ligne[f"écart {nom} (%)"] = (100.0 * (v - ref) / abs(ref) if math.isfinite(v) and math.isfinite(ref) and abs(ref) > 1e-12 else float("nan"))` |
| 155 | K15 | `return df[["indicateur"] + noms + [c for c in df.columns if c.startswith("écart ")]]` |

**`meilleur`**

| Ligne | N° | Code |
|---|---|---|
| 170 | K15 | `vals = [(round(ind.get(cle, float("nan")), chiffres), nom) for nom, ind in resultats]` |
| 174 | K15 | `best = max(v for v, _ in vals) if sens > 0 else min(v for v, _ in vals)` |
| 178 | K15 | `ecart = min(abs(best - v) for v, n in vals if n != gagnants[0])` |
| 179 | K15 | `if ecart > ECART_MIN_PCT / 100.0 * max(abs(v) for v, _ in vals):` |

**`_composition_lisible`**

| Ligne | N° | Code |
|---|---|---|
| 288 | K16 | `parts.append(f"{lib} {v * facteur:.3g}{' ' + u if u else ''}")` |

**`moyenne_journaliere`**

| Ligne | N° | Code |
|---|---|---|
| 399 | K16 | `g = pd.DataFrame({"j": np.floor(t + 1e-9), "y": y}).groupby("j")["y"].agg(["mean", "size"])` |
| 402 | K16 | `g = g[g["size"] >= 0.5 * g["size"].median()]` |
| 403 | K16 | `return g.index.to_numpy() + 0.5, g["mean"].to_numpy()` |

**`spec_superposee`**

| Ligne | N° | Code |
|---|---|---|
| 414 | K16 | `pas = max(1, len(t) // points_max)` |
| 415 | K16 | `data = [[round(float(a), 4), None if not math.isfinite(b) else round(float(b), 6)] for a, b in zip(t[::pas], y[::pas])]` |

## etudes.py

**`sensibilite`**

| Ligne | N° | Code |
|---|---|---|
| 135 | K17 | `n_runs = 1 + 2 * len(variables)` |
| 143 | K17 | `fait = 1 + 2 * i + j` |
| 144 | K17 | `rapport(fait / n_runs, f"{v['cle']} = {res[borne]:g} ({fait + 1}/{n_runs})")` |

**`tornade`**

| Ligne | N° | Code |
|---|---|---|
| 164 | K17 | `ecart = max(abs(bas - ref) if math.isfinite(bas) else 0.0, abs(haut - ref) if math.isfinite(haut) else 0.0)` |
| 166 | K17 | `out.append({"cle": v["cle"], "bas": v["bas"], "haut": v["haut"], "defaut": v["defaut"], "valeur_bas": bas, "valeur_haut": haut, "delta_bas": bas - ref, "delta_haut": haut - ref, "amplitude": ecart, "echec": bool(v.get("erreur_bas") or v.get("erreur_haut"))})` |

**`departs_par_defaut`**

| Ligne | N° | Code |
|---|---|---|
| 181 | K18 | `return [list(map(float, x_scenario))] + autres[: max(0, n - 1)]` |

**`optimisation`**

| Ligne | N° | Code |
|---|---|---|
| 198 | K18 | `total = max_eval * len(departs) + 2` |

**`optimisation.prog`**

| Ligne | N° | Code |
|---|---|---|
| 203 | K18 | `rapport(min(0.99, (faits + n) / total), f"Départ {k + 1}/{len(departs)}, évaluation {n} : marge " f"{point['net_margin']:.0f}" + (" (contraintes dépassées)" if point["penalty"] > 0 else ""))` |

**`optimisation`**

| Ligne | N° | Code |
|---|---|---|
| 210 | K18 | `faits += len(opt["history"])` |
| 211 | K18 | `cle = (round(opt["feed_frac"], 6), round(opt["target_do"], 6), round(opt["tss_cible"], 6))` |
| 220 | K18 | `meilleur = min(range(len(resultats)), key=lambda i: (resultats[i]["penalty"], -resultats[i]["net_margin"]))` |
| 230 | K18 | `rapport(min(0.99, (faits + 1) / total), "Évaluation du scénario d'origine")` |
| 232 | K18 | `rapport(min(0.99, (faits + 2) / total), "Évaluation de l'optimum")` |

## fiches.py

**`empreinte_modele`**

| Ligne | N° | Code |
|---|---|---|
| 119 | K19 | `h.update((racine / nom).read_bytes())` |

**`lister`**

| Ligne | N° | Code |
|---|---|---|
| 186 | K19 | `q += " WHERE statut != 'retire'"` |

**`exporter_yaml`**

| Ligne | N° | Code |
|---|---|---|
| 265 | K19 | `sections.setdefault(groupe, {})[nom] = round(float(v), 6)` |
| 272 | K19 | `return entete + yaml.safe_dump(sections, allow_unicode=True, sort_keys=True)` |

**`_reussi`**

| Ligne | N° | Code |
|---|---|---|
| 288 | K19 | `return all(rmse_fiche[k] <= (1.0 + TOLERANCE_CONTROLE) * reference.get(k, math.inf) for k in cles)` |

## systemes.py

**`Reference.fcr`**

| Ligne | N° | Code |
|---|---|---|
| 344 | L1 | `return self.aliment_kg / max(1e-9, self.biomasse_finale_kg - self.biomasse_initiale_kg)` |

**`reference`**

| Ligne | N° | Code |
|---|---|---|
| 355 | L2 | `eau = (vol + float(ins.get("water_m3", 0.0)))` |
| 356 | L2 | `return Reference( volume_m3=vol, duree_j=float(t[-1] - t[0]), poids_initial_g=float(w[0]), poids_final_g=float(w[-1]), biomasse_initiale_kg=float(bio[0]), biomasse_finale_kg=float(bio[-1]), aliment_kg=float(aliment), kwh=float(ins.get("kwh_aer", 0.0)), eau_m3=eau, survie=float(n[-1] / max(1e-9, n[0])), melasse_kg=float(ins["carbon_product_g"]) / 1000.0 if "carbon_product_g" in ins else None, bicarbonate_kg=float(ins["alk_eq"]) * 0.084007 if "alk_eq" in ins else None)` |

**`Resultat.par_kg`**

| Ligne | N° | Code |
|---|---|---|
| 380 | L2 | `return x / max(1e-9, self.densite_kg_m3)` |

**`_ras`**

| Ligne | N° | Code |
|---|---|---|
| 390 | L3 | `poissons = dens / (ref.poids_final_g / 1000.0) / surv` |
| 391 | L3 | `gain = dens - poissons * ref.poids_initial_g / 1000.0` |
| 392 | L3 | `aliment = gain * fcr` |
| 394 | L3 | `aliment_j = aliment / max(1e-9, ref.duree_j)` |
| 395 | L3 | `q_m3_s = h["debit_l_min_par_kg_j"] * aliment_j / 1000.0 / 60.0` |
| 396 | L3 | `kw_pompe = G * q_m3_s * h["hauteur_pompe_m"] / h["rendement_pompe"]` |
| 397 | L3 | `kwh_pompe = kw_pompe * 24.0 * ref.duree_j` |
| 399 | L3 | `kwh_o2 = aliment * h["o2_par_kg_aliment"] / h["kg_o2_par_kwh"] if aere else 0.0` |
| 400 | L3 | `eau = 1.0 + h["eau_neuve_ras"] * ref.duree_j` |
| 401 | L3 | `return Resultat(dens, poissons, surv, aliment, kwh_pompe + kwh_o2, eau, details={"kwh_pompage": kwh_pompe, "kwh_oxygene": kwh_o2, "fcr": fcr, "renouvellements_h": q_m3_s * 3600.0})` |

**`_etang`**

| Ligne | N° | Code |
|---|---|---|
| 410 | L4 | `dens = rdt * 1000.0 / (M3_PAR_HA * prof)` |
| 411 | L4 | `poissons = dens / (ref.poids_final_g / 1000.0) / surv` |
| 412 | L4 | `gain = dens - poissons * ref.poids_initial_g / 1000.0` |
| 413 | L4 | `aliment = gain * fcr` |
| 415 | L4 | `pertes_m_j = (h["evaporation_mm_j"] + h["infiltration_mm_j"]) / 1000.0` |
| 416 | L4 | `eau = 1.0 + (pertes_m_j / prof + h["renouvellement_etang"]) * ref.duree_j` |
| 417 | L4 | `kwh_pompage = eau * G * h["hauteur_pompage_etang_m"] / h["rendement_pompe"] / 3600.0` |
| 420 | L4 | `kwh_aer = h["aerateur_kw_ha"] / (M3_PAR_HA * prof) * h["aerateur_h_j"] * ref.duree_j` |
| 421 | L4 | `return Resultat(dens, poissons, surv, aliment, kwh_pompage + kwh_aer, eau, rendement_t_ha=rdt, details={"kwh_pompage": kwh_pompage, "kwh_aerateurs": kwh_aer, "fcr": fcr})` |

**`_biofloc`**

| Ligne | N° | Code |
|---|---|---|
| 426 | L5 | `v = max(1e-9, ref.volume_m3)` |
| 427 | L5 | `return Resultat(ref.biomasse_finale_kg / v, ref.biomasse_initiale_kg / (ref.poids_initial_g / 1000.0) / v, ref.survie, ref.aliment_kg / v, ref.kwh / v, ref.eau_m3 / v, details={"fcr": ref.fcr})` |

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 447 | L5 | `LIGNES = ( ("Indice de conversion utilisé (kg d'aliment/kg produit)", lambda r, p: r.details["fcr"], 2), ("Densité à la récolte (kg/m³)", lambda r, p: r.densite_kg_m3, 1), ("Rendement (t/ha)", lambda r, p: r.rendement_t_ha, 1), ("Survie (%)", lambda r, p: 100.0 * r.survie, 0), ("Poissons mis en charge (par m³)", lambda r, p: r.poissons_m3, 1), ("Aliment par kg de poisson (kg/kg)", lambda r, p: r.par_kg(r.aliment_kg_m3), 2), ("Électricité par kg de poisson (kWh/kg)", lambda r, p: r.par_kg(r.kwh_m3), 2), ("Eau par kg de poisson (m³/kg)", lambda r, p: r.par_kg(r.eau_m3_m3), 2), ("Volume d'eau d'é …` |

**`tableau`**

| Ligne | N° | Code |
|---|---|---|
| 480 | L5 | `out[lib][s] = (vals[1], min(vals), max(vals))` |

## strategie.py

**`completer`**

| Ligne | N° | Code |
|---|---|---|
| 298 | M1 | `g["invest"] = max(0.0, _f(f.get("invest"), g["invest"]))` |
| 300 | M1 | `g["duree_ans"] = max(1.0, _f(f.get("duree_ans"), g["duree_ans"]))` |
| 301 | M1 | `g["t_par_ouvrier"] = max(0.1, _f(f.get("t_par_ouvrier"), g["t_par_ouvrier"]))` |
| 310 | M1 | `g["prix"] = {s: max(0.0, _f(prix.get(s), g["prix"][s])) for s in SYSTEMES}` |

**`_invest`**

| Ligne | N° | Code |
|---|---|---|
| 336 | M1 | `return {"nom": str(x.get("nom") or "").strip(), "unite": x.get("unite") if x.get("unite") in UNITES_INVEST else "kg_an", "duree_ans": max(0.0, _f(x.get("duree_ans"))), "montant": {s: max(0.0, _f(m.get(s))) for s in SYSTEMES}, "statut": x.get("statut") if x.get("statut") in STATUTS else "hypothèse", "source": str(x.get("source") or "")}` |

**`_intrant`**

| Ligne | N° | Code |
|---|---|---|
| 348 | M1 | `return {"nom": str(x.get("nom") or "").strip(), "unite": str(x.get("unite") or ""), "prix": max(0.0, f(x.get("prix"))), "base": x.get("base") if x.get("base") in BASES else "par_kg_poisson", "q": {s: max(0.0, f(q.get(s))) for s in SYSTEMES}, "statut": x.get("statut") if x.get("statut") in STATUTS else "hypothèse", "source": str(x.get("source") or ""), "auto": x.get("auto") if x.get("auto") in ("melasse", "bicarbonate") else ""}` |

**`par_kg`**

| Ligne | N° | Code |
|---|---|---|
| 409 | M2 | `d = max(1e-9, r.densite_kg_m3)` |
| 410 | M2 | `out[s] = {"aliment": r.aliment_kg_m3 / d, "kwh": r.kwh_m3 / d, "eau": r.eau_m3_m3 / d, "kg_m3_cycle": d, "survie": r.survie, "fcr": float(r.details.get("fcr", 0.0)), "rdt_t_ha": r.rendement_t_ha or 0.0}` |

**`cycles_effectifs`**

| Ligne | N° | Code |
|---|---|---|
| 418 | M3 | `vide = max(0.0, float(reg["parametres"].get("jours_vide", 0.0)))` |
| 419 | M3 | `plafond = 365.0 / max(1.0, ref.duree_j + vide)` |
| 420 | M3 | `return max(0.1, min(float(reg["cycles"].get(s, 1.0)), plafond))` |

**`annuite`**

| Ligne | N° | Code |
|---|---|---|
| 425 | M4 | `n, r = max(1.0, float(duree_ans)), max(0.0, float(taux_pct)) / 100.0` |
| 426 | M4 | `return 1.0 / n if r <= 0 else r / (1.0 - (1.0 + r) ** -n)` |

**`capacite_kg_an`**

| Ligne | N° | Code |
|---|---|---|
| 435 | M5 | `m3 = unites[s]["kg_m3_cycle"] * cyc` |
| 436 | M5 | `return {"m3": m3, "ha": m3 * prof * 10_000, "kg_an": 1.0}` |

**`_par_kg_an`**

| Ligne | N° | Code |
|---|---|---|
| 441 | M5 | `return montant if unite == "kg_an" else montant / max(1e-9, cap.get(unite, 1.0))` |

**`couts_par_kg`**

| Ligne | N° | Code |
|---|---|---|
| 453 | M6 | `poids_kg = max(1e-6, ref.poids_final_g / 1000.0)` |
| 456 | M6 | `sim = {k: (None if v is None else v / max(1e-9, ref.aliment_kg)) for k, v in (("melasse", ref.melasse_kg), ("bicarbonate", ref.bicarbonate_kg))}` |
| 458 | M6 | `taux = max(0.0, float(p["taux_interet_pct"])) / 100.0` |
| 466 | M6 | `calc = {"aliment": u["aliment"], "kwh": u["kwh"], "eau": u["eau"], "alevins": 1.0 / poids_kg / max(0.05, u["survie"])}` |
| 470 | M6 | `postes[nom] = calc[cle] * prix` |
| 480 | M6 | `par_kg = {"par_kg_aliment": q * u["aliment"], "par_kg_poisson": q, "par_m3_cycle": q / max(1e-9, u["kg_m3_cycle"]), "par_ha_cycle": q / max(1e-9, u["kg_m3_cycle"] * (prof if s in ETANGS else 1.0) * 10_000), }[x["base"]]` |
| 484 | M6 | `postes[x["nom"]] = postes.get(x["nom"], 0.0) + par_kg * float(x["prix"])` |
| 489 | M6 | `postes["Investissement (remboursement et intérêts)"] = inv_kg * annuite( p["taux_interet_pct"], f["duree_ans"])` |
| 491 | M6 | `postes["Entretien"] = inv_kg * p["entretien_pct"] / 100.0` |
| 497 | M6 | `autres_kg += m` |
| 499 | M6 | `postes[x["nom"]] = postes.get(x["nom"], 0.0) + m * ( annuite(p["taux_interet_pct"], x["duree_ans"]) + p["entretien_pct"] / 100.0 if amorti else taux)` |
| 501 | M6 | `cout_ouvrier = p["salaire_mensuel_da"] * 12 * (1 + p["charges_sociales_pct"] / 100.0)` |
| 502 | M6 | `postes["Main-d'œuvre"] = cout_ouvrier / max(1.0, float(f["t_par_ouvrier"]) * 1000.0)` |
| 503 | M6 | `out[s] = {"postes": postes, "quantites": qtes, "sources_q": sources_q, "invest_kg_an": inv_kg + autres_kg, "invest_base_kg_an": inv_kg, "cycles": cyc, "capacite_t_ha_an": cap["ha"] / 1000.0 if s in ETANGS else 0.0, "total": sum(postes.values())}` |

**`a_renseigner`**

| Ligne | N° | Code |
|---|---|---|
| 513 | M7 | `return ([x["nom"] for x in reg["intrants"] if x["statut"] == "à renseigner"] + [x["nom"] for x in reg.get("autres_invest") or [] if x["statut"] == "à renseigner"])` |

**`besoins`**

| Ligne | N° | Code |
|---|---|---|
| 530 | M7 | `total = sum(max(0.0, float(v)) for v in mix.values()) or 1.0` |
| 531 | M7 | `poids_kg = max(1e-6, ref.poids_final_g / 1000.0)` |
| 535 | M7 | `part = max(0.0, float(mix.get(s, 0.0))) / total` |
| 538 | M7 | `kg, u = tonnes * 1000.0 * part, unites[s]` |
| 539 | M7 | `vol = kg / u["kg_m3_cycle"] / cycles_effectifs(s, reg, ref)` |
| 540 | M7 | `ligne = {"tonnes": kg / 1000, "aliment_t": kg * u["aliment"] / 1000, "gwh": kg * u["kwh"] / 1e6, "eau_mm3": kg * u["eau"] / 1e6, "alevins_m": kg / poids_kg / max(0.05, u["survie"]) / 1e6}` |
| 544 | M7 | `ligne["fois_scenario"] = kg / max(1e-9, ref.biomasse_finale_kg)` |
| 545 | M7 | `ligne["bassins_scenario"] = ligne["fois_scenario"] / cycles_effectifs(s, reg, ref)` |
| 547 | M7 | `ligne["surface_ha"] = vol / (prof * 10_000)` |
| 553 | M7 | `t[c] += x` |
| 554 | M7 | `kg_tot = max(1e-9, tonnes * 1000)` |
| 555 | M7 | `t["usines"] = t["aliment_t"] / max(1.0, float(p["capacite_usine_t"]))` |
| 561 | M7 | `kg = ligne["tonnes"] * 1000` |
| 563 | M7 | `ligne["investissement_mda"] = kg * cpk[s]["invest_kg_an"] / 1e9` |
| 564 | M7 | `t["investissement_mda"] += ligne["investissement_mda"]` |
| 566 | M7 | `postes[nom] = postes.get(nom, 0.0) + kg * da_kg / 1e9` |
| 573 | M7 | `t["cout_total_mda"] = sum(postes.values())` |
| 574 | M7 | `t["ventes_mda"] = kg_tot * p["prix_vente_da_kg"] / 1e9` |
| 575 | M7 | `t["prime_mda"] = kg_tot * p["prime_da_kg"] / 1e9` |
| 576 | M7 | `t["cout_kg"] = t["cout_total_mda"] * 1e9 / kg_tot` |
| 577 | M7 | `t["reste_kg"] = p["prix_vente_da_kg"] - t["cout_kg"]` |
| 578 | M7 | `t["reste_prime_kg"] = t["reste_kg"] + p["prime_da_kg"]` |

**`trajectoire`**

| Ligne | N° | Code |
|---|---|---|
| 585 | M8 | `a0 = min(int(p.get("annee_actuelle", p["annee_court"] - 1)), int(p["annee_court"]) - 1)` |
| 591 | M8 | `out.append((a, t1 + (t2 - t1) * (a - a1) / max(1, a2 - a1)))` |

**`fourchette_aliment`**

| Ligne | N° | Code |
|---|---|---|
| 603 | M8 | `total = sum(max(0.0, float(v)) for v in mix.values()) or 1.0` |
| 606 | M8 | `part = max(0.0, float(mix.get(s, 0.0))) / total` |
| 611 | M8 | `a, b = min(f), max(f)` |
| 612 | M8 | `lo += tonnes * part * a` |
| 613 | M8 | `hi += tonnes * part * b` |

## ferme.py

**`regler_fermes_utilisateur`**

| Ligne | N° | Code |
|---|---|---|
| 183 | N1 | `inconnues = sorted(set(map(int, ferme_ids)) - connues)` |

**`bassins_des_fermes`**

| Ligne | N° | Code |
|---|---|---|
| 227 | N1 | `marques = ",".join("?" * len(ids))` |

**`forme_code`**

| Ligne | N° | Code |
|---|---|---|
| 315 | N1 | `return "-".join(brut[i:i + 6] for i in range(0, 24, 6))` |

**`acces`**

| Ligne | N° | Code |
|---|---|---|
| 340 | N1 | `q += " WHERE a.ferme_id = ?"` |

**`schema_fiche`**

| Ligne | N° | Code |
|---|---|---|
| 537 | N2 | `r["defaut"] = (round(float(v) / c.facteur, 6) if c.type in ("nombre", "entier") else bool(v) if c.type == "booleen" else v)` |

**`valider_fiche`**

| Ligne | N° | Code |
|---|---|---|
| 592 | N2 | `if abs(x - round(x)) > 1e-9:` |
| 594 | N2 | `x = int(round(x))` |

**`params_depuis_fiche`**

| Ligne | N° | Code |
|---|---|---|
| 640 | N3 | `dv[c.dv] = round(float(v) * c.facteur, 10) if c.type in ("nombre", "entier") else v` |
| 648 | N3 | `dv["f_price"] = float(dv["f_price"]) * (1.0 - float(fiche.get("invendable_pct") or 0.0) / 100.0)` |

**`_reglages_de_ferme`**

| Ligne | N° | Code |
|---|---|---|
| 672 | N4 | `alk = float(fiche.get("alcalinite_eau", 100.0)) / 50.0` |
| 674 | N4 | `perte = float(fiche.get("pertes_depart_pct") or 0.0) / 100.0` |
| 676 | N4 | `top["n_fish"] = round(float(top["n_fish"]) * (1.0 - perte))` |
| 677 | N4 | `params["eco_opts"]["fingerling_price"] /= 1.0 - perte` |
| 679 | N4 | `alk0 = max(ALCALINITE_MIN_PLAN / 50.0, alk)` |
| 680 | N4 | `top["init"] = {**EAU_NEUVE, "ALK": alk0, "DIC": 12.0 * alk0, "NO3": no3}` |
| 683 | N4 | `top["makeup"] = {"ALK": alk, "O2": 7.0, "DIC": 5.0 * alk, "NO3": no3, "SO4": 0.0}` |
| 686 | N4 | `sec.setdefault("env", {}).update( evap_rate_d=evap / 1000.0 / float(top["depth_m"]), makeup_alk=alk, makeup_dic=5.0 * alk, makeup_no3=no3, makeup_o2=7.0)` |

**`autonomie_min`**

| Ligne | N° | Code |
|---|---|---|
| 711 | N5 | `return float(np.min(np.maximum(0.0, o2[m] - O2_PANNE) / conso[m]) * 1440.0)` |

**`_duree_texte`**

| Ligne | N° | Code |
|---|---|---|
| 716 | N5 | `return f"environ {max(5, int(5 * round(minutes / 5.0)))} minutes"` |
| 717 | N5 | `return f"environ {minutes / 60.0:.0f} heures"` |

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 727 | N6 | `VITESSE_MAX = (813.8 ** (1 / 3) - 79.2 ** (1 / 3)) / 168.0` |
| 728 | N6 | `VITESSE_FLOC = (678.0 ** (1 / 3) - 73.6 ** (1 / 3)) / 168.0` |

**`controle_croissance`**

| Ligne | N° | Code |
|---|---|---|
| 739 | N6 | `i = int(np.argmax(w >= POIDS_ESSAIS_G))` |
| 740 | N6 | `jours = float(t[-1] - t[i])` |
| 743 | N6 | `x = float(w[i]) ** (1 / 3)` |
| 744 | N6 | `maxi, floc = ((x + v * jours) ** 3 for v in (VITESSE_MAX, VITESSE_FLOC))` |
| 745 | N6 | `return {"poids": float(w[-1]), "maxi": maxi, "floc": floc, "gain": float(w[-1] - w[i]) / jours, "trop": bool(w[-1] > maxi)}` |

**`texte_croissance`**

| Ligne | N° | Code |
|---|---|---|
| 750 | N6 | `return (f"{c['poids']:.0f} g à la fin, c'est plus que les meilleurs essais publiés que nous avons " f"trouvés. À leur rythme, ce bassin finirait entre {round(c['floc'], -1):.0f} et " f"{round(c['maxi'], -1):.0f} g. La récolte et la marge prévues sont donc trop belles elles aussi.")` |

**`avertissements_plan`**

| Ligne | N° | Code |
|---|---|---|
| 767 | N7 | `debut, fin = autonomie_min(data, 0, min(7, duree)), autonomie_min(data, duree - 7, duree)` |
| 770 | N7 | `if debut is not None and debut > 1.5 * fin:` |
| 771 | N7 | `t += f" ({_duree_texte(debut)} au début)"` |
| 800 | N7 | `dens = float(contenu["series"]["biomasse"][-1] or 0.0) / max(1e-9, float(fiche.get("volume_m3") or 0.0))` |
| 818 | N7 | `oublis = ([] if fixes > 0.0 else ["la main-d'œuvre et les charges fixes (0 dans la fiche)"]) + ( [] if float(fiche.get("prix_probiotique") or 0.0) > 0.0 else ["le probiotique (prix 0)"])` |

**`eco_avec_probiotique`**

| Ligne | N° | Code |
|---|---|---|
| 831 | N8 | `kg = (math.ceil(duree / rythme_probiotique(fiche)) * PROBIOTIQUE_G_M3 * volume_m3 / 1000.0)` |
| 835 | N8 | `eco["costs"] = {**eco["costs"], "probiotic": kg * prix}` |
| 836 | N8 | `eco["total_cost"] += kg * prix` |
| 837 | N8 | `eco["net_margin"] -= kg * prix` |

**`_completer_plan`**

| Ligne | N° | Code |
|---|---|---|
| 846 | N8 | `vif = 1.0 - float(fiche.get("pertes_depart_pct") or 0.0) / 100.0` |
| 849 | N8 | `contenu["series"]["survie"] = [None if x is None else round(x * vif, 3) for x in s]` |
| 854 | N8 | `autres = float(eco["total_cost"]) - a` |
| 856 | N8 | `res["marges"] = {nom: _num(r * rec * pv - a * al - autres, 0) for nom, rec, al, pv in CAS_MARGE}` |

**`creer_bassin`**

| Ligne | N° | Code |
|---|---|---|
| 884 | N9 | `bassin, n = f"{base}-{n}", n + 1` |

**`jour_du_cycle`**

| Ligne | N° | Code |
|---|---|---|
| 987 | N9 | `return ((aujourd_hui or aujourdhui()) - debut).days` |

**`rappel_probiotique`**

| Ligne | N° | Code |
|---|---|---|
| 1024 | N9 | `return j >= 0 and j % max(1, int(tous_les)) == 0` |

**`chute_du_floc`**

| Ligne | N° | Code |
|---|---|---|
| 1031 | N10 | `avant = [par_jour[k][cle] for k in range(j - 7, j) if cle in par_jour.get(k, {})]` |
| 1034 | N10 | `haut = max(avant)` |
| 1035 | N10 | `if haut > 0 and v < CHUTE_FLOC * haut:` |

**`prelevements`**

| Ligne | N° | Code |
|---|---|---|
| 1045 | N11 | `s = j % 7` |
| 1048 | N11 | `cles += ["tan", "no2"]` |
| 1050 | N11 | `cles += ["no3", "po4"]` |
| 1052 | N11 | `cles += ["tss", "imhoff"]` |
| 1054 | N11 | `cles += ["alk"]` |
| 1055 | N11 | `if j % int(PROTOCOLE["pesee_j"]) == 0:` |
| 1056 | N11 | `cles += ["poids_moyen", "n_peses"]` |
| 1057 | N11 | `cles += list(PROTOCOLE["si_fait"])` |

**`_num`**

| Ligne | N° | Code |
|---|---|---|
| 1092 | N12 | `return round(x, nd) if math.isfinite(x) else None` |

**`construire_plan`**

| Ligne | N° | Code |
|---|---|---|
| 1102 | N12 | `if int((data.get("meta") or {}).get("nan") or 0) > 0 or fin < duree - 0.5:` |
| 1105 | N12 | `idx = [int(min(n - 1, np.searchsorted(t, j - 1e-9))) for j in range(duree + 1)]` |
| 1108 | N12 | `matin = [int(min(n - 1, np.searchsorted(t, j + HEURE_MESURE_H / 24.0 - 1e-9))) for j in range(duree + 1)]` |
| 1112 | N12 | `series: dict[str, list[float \| None]] = {"j": list(range(duree + 1))}` |
| 1116 | N12 | `series[cle] = [_num(np.min(v[idx[j]:max(idx[j] + 1, idx[min(j + 1, duree)])])) for j in range(duree)] + [None]` |
| 1122 | N12 | `series["aliment_kg"] = [_num(feed[idx[j + 1]] - feed[idx[j]]) for j in range(duree)] + [None]` |
| 1126 | N12 | `heures = np.arange(duree * 24, dtype=float) / 24.0` |
| 1127 | N12 | `o2_h = np.interp(heures, t, o2)` |
| 1128 | N12 | `o2_horaire = [[_num(o2_h[j * 24 + h], 2) for h in range(24)] for j in range(duree)]` |
| 1132 | N12 | `j = int(math.floor(float(a["t_d"]) + 1e-9))` |
| 1134 | N12 | `j = duree - 1` |
| 1140 | N12 | `d["carbone_kg"] = d.get("carbone_kg", 0.0) + float(a.get("amount_product_g", 0.0)) / 1000` |
| 1142 | N12 | `d["purge_m3"] = d.get("purge_m3", 0.0) + float(a.get("amount_m3", 0.0))` |
| 1143 | N12 | `d["purge_boues_kg"] = d.get("purge_boues_kg", 0.0) + float(a.get("amount_kg_ms", 0.0))` |
| 1145 | N12 | `d["echange_m3"] = d.get("echange_m3", 0.0) + float(a.get("amount_m3", 0.0))` |
| 1147 | N12 | `d["curage_m3"] = d.get("curage_m3", 0.0) + float(a.get("amount_m3", 0.0))` |
| 1148 | N12 | `d["curage_boues_kg"] = d.get("curage_boues_kg", 0.0) + float(a.get("amount_kg_ms", 0.0))` |
| 1150 | N12 | `d["sel_kg"] = d.get("sel_kg", 0.0) + float(a.get("amount_kg", 0.0))` |
| 1152 | N12 | `d["phosphore_g"] = d.get("phosphore_g", 0.0) + float(a.get("amount_gP", 0.0))` |
| 1154 | N12 | `d["bicarbonate_kg"] = d.get("bicarbonate_kg", 0.0) + float(a.get("amount_kg", 0.0))` |
| 1159 | N12 | `reste, seuil = 0.0, DOSE_BICARBONATE_MIN_G_M3 * volume_m3 / 1000.0` |
| 1161 | N12 | `kg = par_jour[j].pop("bicarbonate_kg", 0.0) + reste` |
| 1170 | N12 | `c: dict[str, Any] = { "j": j, "aliment_kg": round(alim, 2), "repas": len(repas), "heures_repas": [f"{int(h):02d}:{int(round((h % 1) * 60)):02d}" for h in repas], "aliment_par_repas_kg": round(alim / max(1, len(repas)), 2), }` |
| 1176 | N12 | `c[k] = round(v, 3)` |
| 1182 | N12 | `resume = { "poids_final_g": series["poids_moyen"][-1], "biomasse_finale_kg": series["biomasse"][-1], "survie_pct": series["survie"][-1], "aliment_total_kg": _num(feed[idx[-1]] - feed[idx[0]], 1), "fcr": _num(np.asarray(data["fcr_dist"], dtype=float)[idx[-1]], 3), "marge": _num(eco.get("net_margin", float("nan")), 0), "libelle_marge": eco.get("margin_label", ""), "monnaie": str((data.get("meta") or {}).get("monnaie") or ""), }` |

**`_garder_resultat`**

| Ligne | N° | Code |
|---|---|---|
| 1292 | N13 | `sid, nouveau = resultats.enregistrer(data, cfgp, params, nom=nom, par=AUTEUR_BASSIN + bassin, path=path)` |

**`resultat_du_bassin`**

| Ligne | N° | Code |
|---|---|---|
| 1321 | N13 | `return None if p is None else resultats.chercher(p["params"], path, par=AUTEUR_BASSIN + bassin)` |

**`contenu_plan`**

| Ligne | N° | Code |
|---|---|---|
| 1420 | N13 | `c["curage_m3"] = round(float(c["curage_boues_kg"]) / BOUE_KG_MS_M3, 3)` |

**`taches`**

| Ligne | N° | Code |
|---|---|---|
| 1545 | N14 | `ajouter(f"apport-{cle}", "midi", "apport", titre, POURQUOI[cle], quantite=round(q, 3), unite=unite, cles=[mesure])` |

**`_floc_recent`**

| Ligne | N° | Code |
|---|---|---|
| 1576 | N14 | `k = (r["jour"] - debut).days` |
| 1577 | N14 | `if j - 7 <= k <= j:` |

**`rappels_du_jour`**

| Ligne | N° | Code |
|---|---|---|
| 1590 | N15 | `j = (jour - debut).days` |

**`reperes_bassin`**

| Ligne | N° | Code |
|---|---|---|
| 1612 | N15 | `morts = max(MORTS_ALERTE_MIN, math.ceil(MORTS_ALERTE_PCT_J / 100.0 * float(fiche.get("n_poissons") or 0.0)))` |
| 1615 | N15 | `mes = max(float(general["haut"]), MES_ALERTE_FACTEUR * float(fiche.get("mes_cible") or 0.0))` |
| 1616 | N15 | `return { "tss": {**general, "haut": round(mes)}, "morts": {"libelle": "Morts", "unite": "poissons", "bas": None, "haut": morts, "texte": "mortalité anormale pour un jour", "source": "repère de ferme : 0,5 % du stock par jour"}, }` |

**`journee`**

| Ligne | N° | Code |
|---|---|---|
| 1643 | N16 | `jour = debut + timedelta(days=j)` |
| 1689 | N16 | `return {"j": j, "date": jour.isoformat(), "duree_d": duree, "hors_cycle": not (0 <= j < duree), "plan": None if ref is None else {k: ref[k] for k in ("id", "statut", "message", "version")}, "consignes": consignes, "prelevements": prelevements(j, tous_les) if 0 <= j < duree else [], "taches": taches(j, consignes, tous_les) if 0 <= j < duree else [], "o2_horaire": (contenu.get("o2_horaire") or [[]] * duree)[j] if contenu and 0 <= j < duree else [], "prevu": prevu, "saisi": saisi, "alertes": alertes, "actions_alerte": actions_alerte, "rappels": rappels, "reperes": du_bassin}` |

**`comparaison`**

| Ligne | N° | Code |
|---|---|---|
| 1711 | N16 | `j = (r["jour"] - debut).days` |

**`enregistrer_journee`**

| Ligne | N° | Code |
|---|---|---|
| 1733 | N16 | `if not (0 <= j <= duree + 30):` |
| 1736 | N16 | `jour = debut + timedelta(days=j)` |
| 1737 | N16 | `if jour > aujourdhui() + timedelta(days=1):` |

## terrain.py

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 45 | O1 | `MESURES: tuple[Mesure, ...] = ( Mesure("temp", "Température", "°C", 5.0, 45.0, "Eau", 0.1, "temp"), Mesure("o2", "Oxygène dissous", "mg/L", 0.0, 25.0, "Eau", 0.1, "o2", aide="Mesure du matin avant aération renforcée = la plus basse de la journée."), Mesure("ph", "pH", "", 3.0, 11.0, "Eau", 0.01, "ph"), Mesure("tan", "Azote ammoniacal total (TAN)", "mg N/L", 0.0, 100.0, "Azote", 0.01, "tan", aide="NH₄⁺ + NH₃ exprimé en azote. Un résultat en mg NH₄⁺/L se divise par 1,29."), Mesure("no2", "Nitrite", "mg N/L", 0.0, 100.0, "Azote", 0.01, "no2", aide="En azote. Un résultat en mg NO₂⁻/L se divise par …` |
| 113 | O1 | `REPERES = { "o2": ("<", 3.0, "hypoxie (seuil du pilote)"), "no2": (">", 2.0, "nitrite chronique (seuil du pilote)"), "tss": (">", 550.0, "approche du colmatage des branchies (seuil prudent de terrain)"), "imhoff": (">", 50.0, "floc trop chargé : purger (audit terrain)"), "alk": ("<", 1.6 * MG_CACO3_PAR_EQ, "alcalinité basse : tamponner (seuil du pilote)"), "po4": ("<", 0.05, "phosphore limitant (seuil du pilote)"), "co2": (">", 20.0, "CO₂ élevé : gêne respiratoire, renforcez l'aération ou le dégazage"), "nh3_libre": (">", 0.08, "NH₃ libre toxique (seuil du pilote)"), "no3": (">", 300.0, "nitra …` |

**`nh3_libre`**

| Ligne | N° | Code |
|---|---|---|
| 206 | O2 | `return tan / (1.0 + 10.0 ** (pka_nh4(temp) - ph))` |

**`sauts`**

| Ligne | N° | Code |
|---|---|---|
| 247 | O3 | `jours = [k for k in avant if j - recul <= k < j and avant[k].get(cle) is not None]` |
| 250 | O3 | `p = float(avant[max(jours)][cle])` |
| 253 | O3 | `etrange = max(v, p) >= mini and (v > f * p or p > f * v)` |
| 255 | O3 | `etrange = abs(v - p) > float(regle[1:])` |
| 257 | O3 | `etrange = v < p * (1.0 + float(regle[:-1]) / 100.0)` |
| 260 | O3 | `out.append(f"{m.libelle} : {v:g} contre {p:g} au jour {max(jours)}")` |

**`note_le`**

| Ligne | N° | Code |
|---|---|---|
| 298 | O4 | `age = max(0.0, float(age_s)) if age_s is not None and math.isfinite(float(age_s)) else 0.0` |
| 299 | O4 | `return (datetime.now(timezone.utc) - timedelta(seconds=min(age, 400 * 86400.0)) ).isoformat(timespec="seconds")` |

**`tableau`**

| Ligne | N° | Code |
|---|---|---|
| 363 | O4 | `q += " WHERE bassin = ?"` |

**`observations_calage`**

| Ligne | N° | Code |
|---|---|---|
| 395 | O4 | `t_d = float((r["jour"] - debut).days)` |
| 401 | O4 | `obs[m.cle_calage] = float(r[m.cle]) * m.facteur_calage` |

**`lire_fichier`**

| Ligne | N° | Code |
|---|---|---|
| 458 | O4 | `lignes = [i + 2 for i in df.index[df["jour"].isna()]]` |

**`importer`**

| Ligne | N° | Code |
|---|---|---|
| 478 | O4 | `erreurs.append(f"ligne {i + 2} : {exc}")` |
| 484 | O4 | `n = sum(enregistrer(b, j, v, par=par, source="import", remarque=rem, path=path) for b, j, v, rem in lots)` |

## sondes.py

**`_ligne_entete`**

| Ligne | N° | Code |
|---|---|---|
| 101 | O5 | `a_temps = any(n in _TEMPS + _DATE + _HEURE or any(t in n for t in _TEMPS) for n in noms)` |

**`lire`**

| Ligne | N° | Code |
|---|---|---|
| 120 | O5 | `brut = brut0.iloc[i + 1:].copy()` |
| 127 | O5 | `sep = max((";", "\t", ","), key=tete.count)` |
| 141 | O5 | `brut_temps = brut[col_date].astype(str).str.strip() + " " + brut[col_heure].astype(str)` |
| 149 | O5 | `mauvaises = [int(k) + i + 2 for k in np.flatnonzero(horo.isna().to_numpy())[:5]]` |
| 174 | O6 | `v = (v - 32.0) * 5.0 / 9.0` |
| 187 | O7 | `out["o2"] = [p / 100.0 * o2_sat_bk(round(float(t), 1), 0.0 if pd.isna(s) else float(s), P_ATM_KPA) if pd.notna(p) and pd.notna(t) else np.nan for p, t, s in zip(out["o2"], out["temp"], sal)]` |

**`resumer`**

| Ligne | N° | Code |
|---|---|---|
| 232 | O8 | `pas = min(pas_med[b], 3600.0)` |
| 233 | O8 | `couverture = min(1.0, len(g) * pas / 86400.0)` |
| 234 | O8 | `r: dict[str, Any] = {"bassin": b, "jour": j, "releves": len(g), "pas_min": round(pas_med[b] / 60.0, 1), "couverture": round(couverture, 3)}` |
| 246 | O8 | `r["valeurs"] = ({k: round(v, 2) for k, v in (("o2", r["o2_min"]), ("temp", r["temp_moy"]), ("ph", r["ph_moy"]), ("salinite", r["salinite_moy"])) if not math.isnan(v)} if r["complet"] else {})` |

**`importer`**

| Ligne | N° | Code |
|---|---|---|
| 294 | O8 | `gardees += [(r.bassin, r.jour, k) for k in r.valeurs if k in deja]` |

## suivi.py

**`messages`**

| Ligne | N° | Code |
|---|---|---|
| 87 | O9 | `q += " AND statut != 'fait'"` |

**`_protocole`**

| Ligne | N° | Code |
|---|---|---|
| 140 | O9 | `demandees += len(voulues)` |
| 141 | O9 | `faites += len(voulues & mesures.get(j, set()))` |

**`etat_bassin`**

| Ligne | N° | Code |
|---|---|---|
| 152 | O9 | `j_cur = (auj - debut).days` |
| 161 | O9 | `j = (r["jour"] - debut).days` |
| 185 | O9 | `attente = j_cur - (derniere if derniere is not None else -1)` |
| 199 | O9 | `e = reel / prevu - 1.0` |
| 201 | O9 | `oranges.append(f"poids pesé j{j} : {reel:.0f} g contre {prevu:.0f} g prévu " f"({100 * e:+.0f} %)")` |
| 210 | O9 | `e = v / c - 1.0` |
| 215 | O9 | `suite += 1` |
| 218 | O9 | `oranges.append(f"aliment noté à {100 * pire:+.0f} % de la consigne, {suite} jours " "de suite")` |
| 226 | O9 | `taux = faites / demandees` |
| 228 | O9 | `oranges.append(f"protocole suivi à {100 * taux:.0f} % sur 7 jours " f"({faites} mesures sur {demandees})")` |
| 250 | O9 | `return {"bassin": b["bassin"], "nom": b["nom"], "ferme": b.get("ferme", ""), "ferme_id": b["ferme_id"], "j": j_cur, "duree": duree, "niveau": niveau, "raisons": rouges + oranges, "infos": infos, "derniere_saisie": None if derniere is None else (debut + timedelta(days=derniere) ).isoformat(), "derniere_saisie_j": derniere, "taux_protocole": taux, "jours_saisis": len(jours_saisis)}` |

## aliments.py

**`_egal`**

| Ligne | N° | Code |
|---|---|---|
| 74 | P1 | `return abs(float(x) - float(y)) < 1e-9` |

**`compositions_changees.egal`**

| Ligne | N° | Code |
|---|---|---|
| 81 | P1 | `return (x is None and y is None) or ( x is not None and y is not None and abs(float(x) - float(y)) < 1e-4)` |

**`energie_digestible`**

| Ligne | N° | Code |
|---|---|---|
| 95 | P2 | `return 23.6 * 0.88 * a["cp"] + 39.5 * 0.90 * a["fat"] + 17.2 * 0.73 * nfe` |

**`controler`**

| Ligne | N° | Code |
|---|---|---|
| 113 | P3 | `total = sum(float(a[k]) for k in COMPOSANTS)` |
| 114 | P3 | `if total > 1.0 + 1e-9:` |
| 115 | P3 | `out.append(f"{nom} : protéine, lipides, cendres, fibres et humidité dépassent " f"100 % ({100 * total:.0f} %)")` |

## catalogue.py

**`_plage_exploratoire`**

| Ligne | N° | Code |
|---|---|---|
| 62 | P4 | `return val - 5.0, val + 5.0, "exploratoire ±5 °C (non validée)"` |
| 64 | P4 | `return val - 0.5, val + 0.5, "exploratoire ±0,5 pH (non validée)"` |
| 67 | P4 | `lo, hi = val * 0.5, val * 1.5` |
| 69 | P4 | `hi = min(hi, 1.0)` |

**`parametres`**

| Ligne | N° | Code |
|---|---|---|
| 603 | P5 | `effet += f" ; {sens[4]}"` |

**`entrees`**

| Ligne | N° | Code |
|---|---|---|
| 747 | P5 | `y0 = run_v2(duration_d=1.0 / 24.0, record_min=60.0, n_fish=0).y[0]` |

**`_export`**

| Ligne | N° | Code |
|---|---|---|
| 807 | P5 | `print(f"{nom:12s} : {len(lignes):4d} lignes -> {d / f'catalogue_{nom}.csv'}")` |

## calculatrices.py

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 20 | Q1 | `NA_SUR_CL = 22.98977 / 35.453` |

**`sel_salinite`**

| Ligne | N° | Code |
|---|---|---|
| 35 | Q2 | `return round(max(0.0, visee_g_l - actuelle_g_l) * max(0.0, volume_m3), 3)` |

**`sel_nitrite`**

| Ligne | N° | Code |
|---|---|---|
| 42 | Q3 | `cl_vise = r * max(0.0, no2_mg_n_l)` |
| 43 | Q3 | `cl = CL_PAR_SAL * max(0.0, salinite_g_l) * 1000.0` |
| 44 | Q3 | `d_cl = max(0.0, cl_vise - cl)` |
| 45 | Q3 | `kg = d_cl * (1.0 + NA_SUR_CL) * max(0.0, volume_m3) / 1000.0` |
| 46 | Q3 | `return {"ratio": r, "cl_vise_mg_l": round(cl_vise, 3), "cl_mg_l": round(cl, 3), "sel_kg": round(kg, 3)}` |

**`ration`**

| Ligne | N° | Code |
|---|---|---|
| 51 | Q4 | `repas = int(min(5, max(2, repas)))` |
| 53 | Q4 | `biomasse = max(0.0, nombre) * max(0.0, poids_g) / 1000.0` |
| 54 | Q4 | `kg = taux * biomasse * max(0.0, part_table)` |
| 55 | Q4 | `return {"taux_pct": round(taux * 100.0, 4), "biomasse_kg": round(biomasse, 3), "ration_kg": round(kg, 3), "par_repas_kg": round(kg / repas, 3), "heures": list(_MEAL_SCHEDULES[repas])}` |

**`carbone`**

| Ligne | N° | Code |
|---|---|---|
| 68 | Q5 | `n_rejete = max(0.0, aliment_kg) * max(0.0, proteine_pct) / 100.0 / PROTEINE_PAR_N * PART_N_REJETEE` |
| 71 | Q5 | `f_o2 = min(1.0, max(0.0, (o2_mg_l - p.DO_min_carbone) / p.ramp_o2_carbone))` |
| 72 | Q5 | `kg = p.carbon_ratio * n_rejete / src.g_cod_per_g * f_o2` |
| 73 | Q5 | `return {"n_rejete_kg": round(n_rejete, 4), "ratio_dco_n": p.carbon_ratio, "dco_par_g": src.g_cod_per_g, "part_o2": round(f_o2, 4), "produit_kg": round(kg, 3)}` |

**`purge`**

| Ligne | N° | Code |
|---|---|---|
| 88 | Q6 | `v = max(0.0, volume_m3) * (mes_mg_l - mes_cible) / (CONCENTRATION_PURGE * mes_mg_l)` |
| 89 | Q6 | `return {"purger": bool(trop_mes or trop_imhoff), "volume_m3": round(v, 3), "raison": "mes" if trop_mes else ("imhoff" if trop_imhoff else "")}` |

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 108 | Q7 | `print(cible, math.fsum(len(v) for v in cas_reference().values()), "cas")` |

## dashboard_advanced.py

**`_find_default_yaml`**

| Ligne | N° | Code |
|---|---|---|
| 82 | R1 | `if (base / name).is_file():` |
| 83 | R1 | `return str((base / name).resolve())` |

**`save_scenario`**

| Ligne | N° | Code |
|---|---|---|
| 146 | R1 | `path = folder / f"{_slug(name)}.yaml"` |

**`scenario_description`**

| Ligne | N° | Code |
|---|---|---|
| 157 | R1 | `raw = yaml.safe_load((folder / f"{_slug(name)}.yaml").read_text(encoding="utf-8"))` |

**`load_scenario`**

| Ligne | N° | Code |
|---|---|---|
| 165 | R1 | `raw = yaml.safe_load((folder / f"{_slug(name)}.yaml").read_text(encoding="utf-8"))` |

**`_clamp`**

| Ligne | N° | Code |
|---|---|---|
| 226 | R1 | `return float(min(hi, max(lo, float(val))))` |

**`_simulate`**

| Ligne | N° | Code |
|---|---|---|
| 248 | R2 | `sal = y[:, int(S.SAL)] * 1e-3` |
| 251 | R2 | `uia = states["TAN"] / (1.0 + 10.0 ** (pka - res.ph))` |
| 253 | R2 | `h2s_free = states["H2S"] / (1.0 + 10.0 ** (res.ph - pka_s))` |
| 261 | R3 | `tn = states["TAN"] + states["NO2"] + states["NO3"] + states["N2"] + states["UREA"]` |
| 263 | R4 | `xsed_ms_m2 = (conv_org * states["XSED"] + states["XSED_MIN"]) * y[:, int(S.DEPTH)]` |
| 267 | R5 | `feed_cum = np.asarray(res.feed_ts, dtype=float) / 1000.0 if res.feed_ts is not None else None` |
| 268 | R5 | `ration_cum = (np.asarray(res.ration_ts, dtype=float) / 1000.0 if res.ration_ts is not None else None)` |
| 272 | R5 | `biomass = n * w / 1000.0` |
| 273 | R5 | `gain = biomass - biomass[0]` |
| 279 | R5 | `dt = np.diff(t, prepend=t[0] - (t[1] - t[0] if len(t) > 1 else 1.0))` |
| 280 | R5 | `feed_rate = np.diff(feed_cum, prepend=feed_cum[0]) / np.maximum(dt, 1e-9)` |
| 281 | R5 | `density = biomass / max(1e-9, cfg.volume_m3)` |
| 282 | R5 | `survival = 100.0 * n / max(1e-9, n[0])` |
| 284 | R5 | `frame = pd.DataFrame({ "t": t, "ph": np.asarray(res.ph, dtype=float), "temp": temp, "o2": states["O2"], "o2sat": o2sat, "tan": states["TAN"], "no2": states["NO2"], "no3": states["NO3"], "nh3": uia, "tn": tn, "alk": states["ALK"], "dic": states["DIC"], "alk_titree": states["ALK"] - states["PO4"] / MOLAR_MASS_P, "alk_caco3": 50.04 * (states["ALK"] - states["PO4"] / MOLAR_MASS_P), "co2": co2free, "co2sat": co2sat, "po4": states["PO4"], "sal": sal, "cl": states["CL"], "tss": tss, "h2s_free": h2s_free, "xsed_ms_m2": xsed_ms_m2, })` |
| 297 | R5 | `frame["o2pct"] = 100.0 * frame["o2"] / np.maximum(1e-9, o2sat)` |
| 315 | R5 | `data = { "t": t, "frame": frame, "ph": frame["ph"], "w": w, "n": n, "biomass": biomass, "feed_kg": feed_cum, "fcr": fcr, "feed_rate": feed_rate, "ration_kg": ration_cum, "fcr_dist": fcr_dist, "density": density, "tss": tss, "uia": uia, "h2s_free": h2s_free, "xsed_ms_m2": xsed_ms_m2, "o2sat": o2sat, "co2sat": co2sat, "co2free": co2free, "tn": tn, "states": states, "stats": dict(res.fish_stats), "eco": eco, "inputs": dict(res.inputs_used), "diag": None if res.diagnostic is None else { "dominant": res.diagnostic.dominant_limit, "shares": dict(res.diagnostic.limit_shares_pct), "min_o2": res.diagno …` |

**`_bilans`**

| Ligne | N° | Code |
|---|---|---|
| 400 | R6 | `gain = float(d["biomass"][-1] - d["biomass"][0])` |
| 402 | R6 | `conv = (bio.get("conv_COD_VSS", 1.0 / 1.42) if bio.get("xmin_on", True) else bio.get("conv_COD_MS", 0.873))` |

**`_bilans.org`**

| Ligne | N° | Code |
|---|---|---|
| 407 | R6 | `return conv * sum(float(st_[s.name][i]) for s in PARTICULATE_COD)` |

**`_bilans`**

| Ligne | N° | Code |
|---|---|---|
| 409 | R6 | `floc_net = (org(-1) - org(0)) * vol / 1000.0` |
| 412 | R6 | `n_purges = sum(1 for a in d.get("actions") or () if a.get("kind") == "purge")` |
| 414 | R6 | `drained_m3 = sum(float(a.get("amount_m3") or 0.0) for a in d.get("actions") or () if a.get("kind") == "sludge_drain")` |
| 419 | R6 | `if de_p is not None and de_f is not None and (de_p + de_f) > 1e-9:` |
| 420 | R6 | `share = de_f / (de_p + de_f)` |
| 421 | R6 | `return { "Aliment distribué (kg)": s.get("feed_nominal_kg"), "Aliment ingéré (kg)": s.get("feed_kg"), "Floc produit (kg MS, approx.)": (None if grazed is None else grazed + floc_net + purged + drained), "Floc ingéré (kg MS)": grazed, "Floc purgé (kg MS)": purged, "Boues curées (kg MS)": drained, "Variation du stock de floc (kg MS)": floc_net, "Croissance attribuée au floc (kg)": (None if gain is None or share is None else gain * share), "Part du floc dans l'énergie digestible (%)": (None if share is None else 100.0 * share), "Source carbonée — produit (kg)": ins.get("carbon_product_g", 0.0) /  …` |

**`_couleurs`**

| Ligne | N° | Code |
|---|---|---|
| 481 | R7 | `i = int(hashlib.sha256(cle.encode("utf-8")).hexdigest(), 16) % len(COULEURS)` |
| 482 | R7 | `return [COULEURS[i], *COULEURS[:i], *COULEURS[i + 1:]]` |

**`_degrade`**

| Ligne | N° | Code |
|---|---|---|
| 488 | R7 | `r, g, b = (int(couleur[i:i + 2], 16) for i in (1, 3, 5))` |

**`_line`**

| Ligne | N° | Code |
|---|---|---|
| 511 | R7 | `trace["areaStyle"] = {"color": _degrade(palette[k % len(palette)], 0.35 if area else 0.18)}` |
| 530 | R7 | `areas += [[{"xAxis": x0, "itemStyle": {"color": "rgba(100,116,139,0.18)"}, "label": {"formatter": text, "position": "insideTop", "fontSize": 11}}, {"xAxis": x1}] for x0, x1, text in windows]` |

**`_bars`**

| Ligne | N° | Code |
|---|---|---|
| 568 | R7 | `category["axisLabel"] = {"interval": 0, "fontSize": 11, "width": 300 // len(df), "overflow": "break"}` |
| 592 | R7 | `option["visualMap"] = { "type": "continuous", "min": bas, "max": haut if haut > bas else bas + 1, "dimension": val, "calculable": True, "orient": "vertical", "right": 0, "top": "middle", "itemHeight": 120, "text": ["élevé", "faible"], "textStyle": {"fontSize": 11}, "inRange": {"color": list(CHALEUR)}, "seriesIndex": 0, }` |

**`_spark`**

| Ligne | N° | Code |
|---|---|---|
| 640 | R7 | `return a[:: max(1, a.size // points)]` |

**`_widget_defaults`**

| Ligne | N° | Code |
|---|---|---|
| 667 | R7 | `return { "duration": min(dur_choices, key=lambda x: abs(x - base.duration_d)), "n_fish": _clamp(base.n_fish, 100.0, 20000.0), "w0": _clamp(base.w0_g, 1.0, 200.0), "volume": _clamp(base.volume_m3, 1.0, 2000.0), "depth": _clamp(base.depth_m, 0.3, 4.0), "t_c": _clamp(base.t_c, 23.0, 32.0), "temp_amp": _clamp(eng.get("temp_amp_c") or 0.0, 0.0, 6.0), "ration": round(_clamp(base.pilot.feed_frac_base if base.pilot.enabled else base.fish.feed_frac, 0.60, 1.00), 2), "do": _clamp(base.pilot.target_do, 3.0, 7.0), "purge_on": base.purge_tss_cible is not None, "tss": int(_clamp(base.purge_tss_cible or base …` |

**`_pannes_a_corriger`**

| Ligne | N° | Code |
|---|---|---|
| 773 | R7 | `elif float(r.fin_j) <= max(0.0, float(r.debut_j)):` |

**`_valeurs_exactes`**

| Ligne | N° | Code |
|---|---|---|
| 827 | R7 | `propres = {prefixe + f.name: getattr(a, f.name) for prefixe, a, b in groupes for f in fields(a) if differe(getattr(a, f.name), getattr(b, f.name)) and not (prefixe == "top." and f.name in _RACINE_SANS_EXACT)}` |
| 839 | R7 | `bouges \|= {c for c, x in lus.items() if x != autre.get(c)}` |
| 842 | R7 | `bouges \|= set(couple)` |

**`_params_curseurs`**

| Ligne | N° | Code |
|---|---|---|
| 855 | R7 | `return { "yaml": yaml_path, "top": { "duration_d": float(v["duration"]), "n_fish": float(v["n_fish"]), "w0_g": float(v["w0"]), "volume_m3": float(v["volume"]), "depth_m": float(v["depth"]), "t_c": float(v["t_c"]), "purge_tss_cible": float(v["tss"]) if v["purge_on"] else None, "purge_c_conc": float(v["c_conc"]), "purge_interval_d": float(v["interval"]), "exchange_no3_cible": float(v["exch_no3"]) if v["exch_on"] else None, "exchange_interval_d": float(v["exch_int"]), "sludge_target_gCOD_m2": float(drain_cod) if (v["drain_on"] and drain_cod is not None) else None, "sludge_target_ms_gMS_m2": float …` |

**`_catalogue_aliments`**

| Ligne | N° | Code |
|---|---|---|
| 1021 | R7 | `return {a["nom"]: a for a in miens + [a for a in aliments.depuis_moteur(base.fish.feeds)[1] if a["nom"] not in noms]}` |

**`_aliments_vers_tableau`**

| Ligne | N° | Code |
|---|---|---|
| 1031 | R7 | `ligne[lib] = (None if x is None else round(100.0 * float(x), 3)) if pct else x` |

**`_energie_calculee`**

| Ligne | N° | Code |
|---|---|---|
| 1040 | R7 | `return round(aliments.energie_digestible({**a, "DE": None}), 2)` |

**`_egal_2`**

| Ligne | N° | Code |
|---|---|---|
| 1046 | R7 | `return y is not None and abs(float(x) - y) < 0.006` |

**`_tableau_vers_aliments`**

| Ligne | N° | Code |
|---|---|---|
| 1062 | R7 | `a[cle] = float(x) / 100.0 if pct else float(x)` |

**`_dialogue_aliments`**

| Ligne | N° | Code |
|---|---|---|
| 1092 | R7 | `st.warning("Vous changez la composition de " + ", ".join(f"« {n} »" for n in changes) + ". Ces scénarios l'utilisent et donneront d'autres chiffres à leur prochain " "calcul : " + ", ".join(touches) + ". Pour un essai, ajoutez plutôt une " "ligne avec un nouveau nom.", icon=":material/warning:")` |
| 1100 | R7 | `erreurs += [f"« {n} » apparaît deux fois" for n in sorted(set(noms)) if noms.count(n) > 1]` |

**`_dialogue_programme`**

| Ligne | N° | Code |
|---|---|---|
| 1145 | R8 | `erreurs += aliments.controler_programme(nouveau, noms)` |

**`_tableau_prix`**

| Ligne | N° | Code |
|---|---|---|
| 1169 | R8 | `lignes.append(f"\| *+ {len(PRIX) - len(_PRIX_RESUME)} autres* \| \|")` |

**`_dialogue_mes_prix`**

| Ligne | N° | Code |
|---|---|---|
| 1192 | R8 | `prix[cle] = cols[i % 3].number_input( f"{lib} ({unite})", 0.0, maxi, float(min(dv[cle], maxi)), pas, format="%.2f" if pas < 1 else "%.0f")` |

**`_tableau_programme`**

| Ligne | N° | Code |
|---|---|---|
| 1230 | R8 | `if t["aliment"] not in aliments.NOMS_EXEMPLES and abs(a["prix"] - prix_defaut) > 1e-9:` |
| 1231 | R8 | `texte += f" · {_prix_lisible(a['prix'])}{nb + monnaie if monnaie else ''}/kg"` |

**`_sidebar`**

| Ligne | N° | Code |
|---|---|---|
| 1350 | R8 | `if (not any(t["aliment"] == aliments.DEFAUT for t in dv["programme"]) and any(abs(float(catalogue[t["aliment"]]["prix"]) - dv["fee_price"]) > 1e-9 for t in dv["programme"] if t["aliment"] in catalogue)):` |
| 1504 | R8 | `v["ed_inc"] = st.select_slider( "Énergie du gain (kJ/g)", [0.0] + [round(6.0 + 0.1 * i, 1) for i in range(9)], dv["ed_inc"], format_func=lambda x: "ancienne droite (sans source)" if x == 0 else f"{x:.1f}", help='Énergie stockée par gramme de poisson gagné (ed_inc_const). ' 'Plage de la ' "littérature : 6,0 (Xie et al. 1997) à 6,8 (Lupatsch et al. 2010) ; " "défaut 6,5. Le contrôle interne du modèle (composition corporelle) " "attend 6,28. « Ancienne droite » = a_ED + 2·b_ED·W, sans source, qui " "monte à 10,6 kJ/g en fin de cycle.")` |
| 1681 | R8 | `st.caption(f"≈ {v['duration'] * PRECISIONS[v['precision']][2]:.0f} s estimées pour " f"{v['duration']} j (précision {v['precision'].lower()}).")` |

**`_recap_prix`**

| Ligne | N° | Code |
|---|---|---|
| 1757 | R8 | `exemples = ([x["Intrant"] for x in prix if x["exemple"]] + sorted({x["Aliment"] for x in tranches if x["exemple"] and x["Aliment"] != aliments.DEFAUT}))` |

**`_dialogue_prix`**

| Ligne | N° | Code |
|---|---|---|
| 1795 | R8 | `c1.dataframe(_tableau(r["prix"], "Prix"), hide_index=True, width="stretch", height=35 * (len(r["prix"]) + 1) + 3)` |

**`_executer_lancement`**

| Ligne | N° | Code |
|---|---|---|
| 1834 | R8 | `st.session_state["_lancement_n"] = st.session_state.get("_lancement_n", 0) + 1` |
| 1840 | R8 | `existed = (SCENARIO_DIR / f"{_slug(save_name)}.yaml").is_file()` |

**`_bilans_block`**

| Ligne | N° | Code |
|---|---|---|
| 1981 | R8 | `part = f" · {100.0 * purge_m3 / vol:.0f} % du bassin" if vol > 0 else ""` |

**`_croissance_trop_belle`**

| Ligne | N° | Code |
|---|---|---|
| 2061 | R8 | `st.warning((f"« {nom} » : " if nom else "") + ferme.texte_croissance(c), icon=":material/trending_up:")` |

**`_besoin_oxygene`**

| Ligne | N° | Code |
|---|---|---|
| 2133 | R9 | `conso = np.asarray(g["o2_cons"], dtype=float) * vol / 24000.0` |
| 2134 | R9 | `prod = np.asarray(g["o2_prod"], dtype=float) * vol / 24000.0` |
| 2136 | R9 | `marge = np.asarray(frame["o2sat"], dtype=float) - o2_garde` |
| 2139 | R9 | `part = (b("alpha_aer") * np.exp(-b("alpha_tss_k") * np.asarray(frame["tss"], dtype=float)) * b("theta_aer") ** (temp - 20.0) * marge / _O2_SAT_STANDARD)` |
| 2141 | R9 | `sotr = np.maximum(0.0, conso - prod) / part` |
| 2142 | R9 | `i, k = int(np.argmax(conso)), int(np.argmax(sotr))` |
| 2144 | R9 | `base = b("k_La_20") * _O2_SAT_STANDARD * vol / 1000.0` |
| 2145 | R9 | `return {"conso_max": float(conso[i]), "jour": float(d["t"][i]), "conso_moy": float(conso.mean()), "sotr": float(sotr[k]), "kw": float(sotr[k]) / sae, "sae": sae, "k_la": float(sotr[k]) * 1000.0 / (_O2_SAT_STANDARD * vol), "sotr_base": base, "kw_base": base / sae}` |

**`_oxygen`**

| Ligne | N° | Code |
|---|---|---|
| 2234 | R10 | `_metric("O₂ moyen", _fmt(float(np.mean(frame["o2"])), "", 2))` |

**`_water`**

| Ligne | N° | Code |
|---|---|---|
| 2258 | R10 | `co2_alerte = PilotConfig.co2_free_alert_mg_l * 12.011 / 44.009` |

**`_actions`**

| Ligne | N° | Code |
|---|---|---|
| 2391 | R10 | `dfp = pd.DataFrame({"t": d["t"], "ration": pil["feed_frac"], "o2": pil["do_cible"], "carbone": 100.0 * pil["carbon_scale"]})` |

**`_sans_pilote`**

| Ligne | N° | Code |
|---|---|---|
| 2434 | R10 | `lignes = [ ("Poids final (g)", s1.get("w_mean_g"), s2.get("w_mean_g"), 1), ("Survie (%)", s1.get("survival_pct"), s2.get("survival_pct"), 1), ("FCR distribué", s1.get("fcr_nominal"), s2.get("fcr_nominal"), 3), ("FCR ingéré", s1.get("fcr_eaten"), s2.get("fcr_eaten"), 3), ("Aliment ingéré (kg)", s1.get("feed_kg"), s2.get("feed_kg"), 0), ("O₂ minimum (mg/L)", (d.get("diag") or {}).get("min_o2"), (d2.get("diag") or {}).get("min_o2"), 2), ("NH₃ libre maximum (mg N/L)", (d.get("diag") or {}).get("max_uia"), (d2.get("diag") or {}).get("max_uia"), 3), ("MES maximum (g/m³)", float(np.nanmax(d["tss"])), …` |

**`_audit`**

| Ligne | N° | Code |
|---|---|---|
| 2512 | R10 | `drift = pd.DataFrame({"Élément": list(d["drift"]), "Drift": [max(float(v), 1e-18) for v in d["drift"].values()]})` |
| 2558 | R10 | `_bar_chart(table, "Poste", "Coût", f"Postes de coût ({libelle_monnaie(d['meta'].get('monnaie'))})", horizontal=True, height=60 + 30 * len(costs), fmt="%,.0f", alt="Coût du cycle par poste")` |

**`_probiotic_panel`**

| Ligne | N° | Code |
|---|---|---|
| 2575 | R10 | `entretenu = (not doses and len(niveaux) > 0 and np.isfinite(niveaux[0]) and niveaux[0] > BioParams().probiotic_ref_cfu * 1.0001 and float(np.nanmin(niveaux)) == float(np.nanmax(niveaux)))` |
| 2586 | R10 | `_metric("Protection NH₃", _fmt(100.0 * float(s.get("probiotic_uia_protection") or 0.0), " %", 0), help="Baisse de la mortalité due au NH₃ libre")` |
| 2611 | R10 | `_metric("Protection NH₃", _fmt(100.0 * float(s.get("probiotic_uia_protection") or 0.0), " %", 0), help="À pleine dose ; baisse avec le niveau dans l'eau")` |

**`_md_bytes`**

| Ligne | N° | Code |
|---|---|---|
| 2769 | R10 | `lines = ["# BFTSim v2 — synthèse de run", "", f"- Durée : {d['meta']['duration_d']:.0f} j " f"({d['meta']['n_ts']} points, {d['meta']['elapsed_s']:.2f} s de calcul)", f"- Config : volume {cfgp.get('volume_m3')} m³, " f"{cfgp.get('n_fish'):.0f} poissons, poids initial {cfgp.get('w0_g')} g, " f"{cfgp.get('t_c')} °C", f"- Purge TSS : {cfgp.get('purge_tss_cible')} g MS/m³ " f"tous les {cfgp.get('purge_interval_d')} j", f"- Curage sédiment : COD={cfgp.get('sludge_target_gCOD_m2')} g COD/m², " f"MS={cfgp.get('sludge_target_ms_gMS_m2')} g MS/m² " f"tous les {cfgp.get('sludge_interval_d')} j", "", "## …` |
| 2814 | R10 | `lines += ["", "## Avertissements", ""] + [f"- {w}" for w in d["warnings"]]` |
| 2816 | R10 | `lines += ["", "## Recommandations du pilote", ""] + \ [f"- {r}" for r in diag["recs"]]` |

**`_catalogue_page`**

| Ligne | N° | Code |
|---|---|---|
| 3006 | R10 | `eff = pd.DataFrame([ {"parametre": k, "bas": v[0], "haut": v[1], "poids_bas_g": v[2], "poids_haut_g": v[3], "ecart_g": abs(v[3] - v[2]), "remarque": v[4]} for k, v in cat.SENSIBILITE.items()]).sort_values("ecart_g", ascending=False)` |

**`main`**

| Ligne | N° | Code |
|---|---|---|
| 3133 | R10 | `pages: dict[str, list[Any]] = { "Bassin": [ st.Page(_simulation_page, title="Simulation", icon=":material/water_drop:", default=True), st.Page(_saisie_page, title="Saisie terrain", icon=":material/edit_note:"), st.Page(_resultats_page, title="Résultats enregistrés", icon=":material/folder_open:"), st.Page(_journal_eco_page, title="Journal économique", icon=":material/receipt_long:"), st.Page(_mesures_page, title="Mesures", icon=":material/monitoring:"), st.Page(_terrain_page, title="Check-list terrain", icon=":material/checklist:"), ], "Recherche": ([ st.Page(_comparer_page, title="Comparer de …` |

**`_resultats_page`**

| Ligne | N° | Code |
|---|---|---|
| 3381 | R10 | `st.caption("Chaque simulation lancée depuis la page Simulation est enregistrée avec tous ses " "résultats (une seule fois si les réglages sont identiques). Cochez un résultat " "pour le rouvrir sans recalcul, ou 2 à 4 pour les comparer." + (f" {len(liste)} résultat(s), {sims.taille_totale() / 1e6:.1f} Mo." if tous else " Vous voyez vos propres résultats et ceux des bassins de vos fermes.") + " Les bassins créés dans l'app y sont aussi, dès que leur plan est calculé.")` |
| 3388 | R10 | `restants = {n: b for n, b in _bassins_calcules(email, droits).items() if ferme.AUTEUR_BASSIN + b not in faits}` |

**`_params_compares`**

| Ligne | N° | Code |
|---|---|---|
| 3536 | R10 | `demandes = [(n, n, None, None) for n in choix] + [ (v["nom"], v["base"], v["cle"], v["valeur"]) for v in variantes]` |

**`_comparer_page`**

| Ligne | N° | Code |
|---|---|---|
| 3573 | R10 | `noms = ([DEFAULT_SCENARIO] + [n for n in list_scenarios() if not _is_default_name(n)] + list(bassins))` |
| 3596 | R10 | `elif len(choix) + len(variantes) >= _MAX_COMPARES:` |
| 3633 | R10 | `total = len(choix) + len(variantes)` |
| 3671 | R10 | `gardes = {nom: None if nom in variantes_ else _resultat_garde( params, ferme.AUTEUR_BASSIN + de_bassins[nom] if nom in de_bassins else email, "toutes_fermes" in droits and nom not in de_bassins) for nom, params in demande}` |
| 3680 | R10 | `secondes = sum(float(p["top"]["duration_d"]) for _, p in manquants) * PRECISIONS[ precision if meme_prec else "Standard"][2]` |

**`_afficher_comparaison`**

| Ligne | N° | Code |
|---|---|---|
| 3758 | R10 | `if max(durees) - min(durees) > 0.5:` |
| 3776 | R10 | `st.dataframe(entrees, hide_index=True, width="stretch", column_config={"entrée": st.column_config.TextColumn("Entrée", pinned=True)}, height=36 * (len(entrees) + 1) + 4)` |
| 3794 | R10 | `st.dataframe(df, hide_index=True, width="stretch", column_config=config, height=36 * (len(df) + 1) + 4)` |
| 3807 | R10 | `cols = [st.container()] * 2` |

**`_duree_txt`**

| Ligne | N° | Code |
|---|---|---|
| 3850 | R10 | `return f"{secondes / 60:.0f} min"` |
| 3851 | R10 | `return f"{secondes / 3600:.1f} h"` |

**`_sensibilite_page`**

| Ligne | N° | Code |
|---|---|---|
| 3962 | R10 | `n_runs = 1 + 2 * len(retenus)` |
| 3963 | R10 | `estim = n_runs * duree * PRECISIONS[precision][2]` |
| 3994 | R10 | `spec = { **ANIMATION, "color": [cmp.PALETTE[0], cmp.PALETTE[1]], "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}, "valueFormatter": "%+,.3g"}, "legend": {"top": 0}, "grid": {"left": 12, "right": 24, "top": 30, "bottom": 10, "containLabel": True}, "xAxis": {"type": "value", "name": "écart à la référence", "nameLocation": "middle", "nameGap": 26}, "yAxis": {"type": "category", "data": noms, "axisLabel": {"fontSize": 11}}, "series": [ {"name": "paramètre au bas", "type": "bar", "barGap": "10%", "barWidth": "38%", "data": [None if not math.isfinite(x["delta_bas"]) else round(x["de …` |
| 4013 | R10 | `st.echarts_chart(spec, height=max(260, 34 * len(lignes) + 80), alt=f"Tornade de sensibilité sur {_LIB_IND[ind]}")` |

**`_limites_proches`**

| Ligne | N° | Code |
|---|---|---|
| 4033 | R10 | `return [f"{nom} {ind[k]:.2f} pour une limite de {lim[c]:g}" for nom, k, c, sens in (("O₂ minimum", "o2_min", "min_o2_limit", 1), ("NH₃ libre", "nh3_max", "max_uia_limit", -1), ("nitrite", "no2_max", "max_no2_limit", -1)) if lim.get(c) and ind.get(k) is not None and sens * (ind[k] - lim[c]) > -0.05 * lim[c] and abs(ind[k] - lim[c]) < 0.05 * lim[c]]` |

**`_optimisation_page`**

| Ligne | N° | Code |
|---|---|---|
| 4074 | R10 | `estim = (max_eval * n_dep + 2) * duree * PRECISIONS[precision][2]` |
| 4075 | R10 | `st.caption(f"Au plus {max_eval * n_dep + 2} simulations de {duree} j, " f"≈ {_duree_txt(estim)} au maximum (moins si la recherche converge avant).")` |
| 4096 | R10 | `c1.metric("Ration", f"{best['feed_frac']:.3f}", f"{best['feed_frac'] - dep0[0]:+.3f}", delta_color="off")` |
| 4098 | R10 | `c2.metric("O₂ visé (mg/L)", f"{best['target_do']:.2f}", f"{best['target_do'] - dep0[1]:+.2f}", delta_color="off")` |
| 4100 | R10 | `c3.metric("MES cible (mg/L)", f"{best['tss_cible']:.0f}", f"{best['tss_cible'] - dep0[2]:+.0f}", delta_color="off")` |
| 4102 | R11 | `gain = r["ind_opt"]["marge"] - r["ind_base"]["marge"]` |
| 4108 | R11 | `non_conv = [i + 1 for i, d in enumerate(r["departs"]) if d["n_eval"] >= d["max_eval"]]` |
| 4114 | R11 | `en_borne = [f"{noms_b[k]} ({best[k]:g}, borne {'basse' if abs(best[k] - lo) < 1e-6 else 'haute'})" for k, (lo, hi) in etudes.BORNES_OPT.items() if abs(best[k] - lo) < 1e-6 or abs(best[k] - hi) < 1e-6]` |
| 4139 | R11 | `dep = pd.DataFrame([{"départ": i + 1, "ration départ": d["x0"][0], "O₂ départ": d["x0"][1], "MES départ": d["x0"][2], "ration trouvée": d["feed_frac"], "O₂ trouvé": d["target_do"], "MES trouvée": d["tss_cible"], "marge": d["net_margin"], "limites respectées": not (d["penalty"] and d["penalty"] > 0), "évaluations": d["n_eval"]} for i, d in enumerate(r["departs"])])` |
| 4150 | R11 | `if len(marges) > 1 and max(marges) - min(marges) > 0.02 * abs(max(marges)):` |
| 4156 | R11 | `series.append({"name": f"départ {i + 1}", "type": "line", "showSymbol": True, "symbolSize": 5, "data": [[k + 1, round(h["net_margin"], 2)] for k, h in enumerate(d["history"])]})` |

**`_estimation`**

| Ligne | N° | Code |
|---|---|---|
| 4230 | R11 | `n = 2 + len(blocs) * (max_eval + 2)` |
| 4231 | R11 | `return (f"≈ {n} simulations de {duree_d:.0f} j, " f"{_duree_txt(n * duree_d * PRECISIONS[precision][2])} de calcul au plus")` |

**`_calage_page`**

| Ligne | N° | Code |
|---|---|---|
| 4324 | R11 | `n_mes = sum(len(o) - 1 for o in don["observations"])` |
| 4325 | R11 | `n_pes = sum(1 for o in don["observations"] if "w_mean_g" in o)` |
| 4341 | R11 | `if don["jours_aliment"] < 0.8 * don["duree_d"]:` |
| 4451 | R11 | `jm = calage.jumeau(params, vrais, duree_d=int(duree), protocole=proto, graine=int(graine), erreur_aliment=err / 100.0)` |

**`_resultat_calage`**

| Ligne | N° | Code |
|---|---|---|
| 4487 | R11 | `ok = sum(1 for x in r["retrouves"] if x["retrouve"])` |
| 4492 | R11 | `st.dataframe(pd.DataFrame([{ "paramètre": x["cle"], "valeur cachée": x["vrai"], "valeur calée": x["cale"], "écart (% de la plage)": 100.0 * x["ecart_plage"], "retrouvé": x["retrouve"]} for x in r["retrouves"]]), hide_index=True, width="stretch", column_config={c: st.column_config.NumberColumn(format="%.3g") for c in ("valeur cachée", "valeur calée", "écart (% de la plage)")})` |
| 4527 | R11 | `err = pd.DataFrame([{"mesure": calage.OBS_LIBELLES.get(k, k), "erreur avant": av.get(k), "erreur après": ap.get(k), "variation (%)": (100.0 * (ap[k] - av[k]) / av[k] if k in ap and av.get(k) else None)} for k in sorted(av)])` |
| 4548 | R11 | `series = [ {"name": "modèle avant", "type": "line", "showSymbol": False, "lineStyle": {"type": "dashed"}, "data": [[j, round(v, 4)] for j, v in zip(jours, r["courbes_avant"][k])]}, {"name": "modèle calé", "type": "line", "showSymbol": False, "data": [[j, round(v, 4)] for j, v in zip(jours, r["courbes_apres"][k])]}, {"name": "mesures", "type": "scatter", "symbolSize": 7, "data": mes}, ]` |

**`_choix_fiche`**

| Ligne | N° | Code |
|---|---|---|
| 4734 | R11 | `txt += " · pas encore validée sur un autre cycle"` |
| 4736 | R11 | `txt += f" · {etat['texte']}"` |

**`_calculs_page`**

| Ligne | N° | Code |
|---|---|---|
| 4751 | R11 | `st.caption(("Tous les calculs" if admin else "Vos calculs") + " : un à la fois, dans l'ordre d'arrivée" + (f" ({os.environ.get('BFTSIM_PARALLELES', '1')} en parallèle)." if os.environ.get("BFTSIM_PARALLELES", "1") != "1" else ".") + " Fermer la page n'arrête pas un calcul.")` |

**`_calculs_page._liste`**

| Ligne | N° | Code |
|---|---|---|
| 4796 | R11 | `s = (datetime.fromisoformat(fin) - datetime.fromisoformat(j["debut"])).total_seconds()` |
| 4798 | R11 | `duree = f" · durée {_duree_txt(max(0.0, s))}"` |

**`_choix_bassin`**

| Ligne | N° | Code |
|---|---|---|
| 4895 | R12 | `options = noms + ([_NOUVEAU_BASSIN] if nouveau else [])` |

**`_saisie_page`**

| Ligne | N° | Code |
|---|---|---|
| 4951 | R12 | `valeurs[m.cle] = cols[i % 2].number_input( _libelle(m), min_value=m.mini, max_value=m.maxi, step=m.pas, value=None if v0 is None or pd.isna(v0) else float(v0), format="%.2f" if m.pas < 0.1 else ("%.1f" if m.pas < 1 else "%.0f"), help=m.aide or None)` |
| 4980 | R12 | `deja = {int((r["jour"] - jour).days): { m.cle: float(r[m.cle]) for m in terrain.MESURES if m.cle in r and r[m.cle] == r[m.cle]} for _, r in terrain.tableau(bassin).iterrows()}` |
| 4985 | R12 | `x = re.sub(r" au jour (-?\d+)$", lambda k: " le " + ( jour + timedelta(days=int(k[1]))).strftime("%d/%m"), x)` |

**`_releves_24h`**

| Ligne | N° | Code |
|---|---|---|
| 5145 | R12 | `rel = sondes.releves(bassin, datetime.combine(jour, datetime.min.time()), datetime.combine(jour + timedelta(days=1), datetime.min.time()))` |
| 5147 | R12 | `rel["t"] = (rel["horodatage"].dt.hour + rel["horodatage"].dt.minute / 60.0)` |
| 5151 | R12 | `k = (jour - debut).days` |
| 5155 | R12 | `sel = (t >= k) & (t <= k + 1 + 1e-9)` |
| 5157 | R12 | `modele = pd.DataFrame({"t": (t[sel] - k) * 24.0, **{c: np.asarray(d["frame"][c], dtype=float)[sel] for c in ("o2", "temp", "ph") if c in d["frame"]}})` |
| 5162 | R12 | `cols = [st.container()] * 3` |

**`_mesures_page`**

| Ligne | N° | Code |
|---|---|---|
| 5246 | R12 | `df.insert(2, "t", [(j - ref).days for j in df["jour"]])` |
| 5253 | R12 | `st.metric("Jour du cycle", (date.today() - debut).days)` |
| 5257 | R12 | `choix = st.multiselect( "Grandeurs à tracer", [m.cle for m in present] + ( ["nh3_libre"] if "nh3_libre" in df.columns and df["nh3_libre"].notna().any() else []), default=[c for c in ("o2", "tan", "no2", "poids_moyen") if c in df.columns], format_func=lambda c: _libelle(terrain.PAR_CLE[c]) if c in terrain.PAR_CLE else "NH₃ libre (mg N/L)")` |
| 5263 | R12 | `cols = [st.container()] * 2` |

**`_systemes_page.cellule`**

| Ligne | N° | Code |
|---|---|---|
| 5425 | R13 | `return f(c_) if abs(hi - lo) < 1e-9 else f"{f(c_)}  ({f(lo)} à {f(hi)})"` |

**`_sn_cartes`**

| Ligne | N° | Code |
|---|---|---|
| 5520 | R13 | `jauge = (f'<div class="sn-jauge"><i style="width:{max(2, min(100, part * 100)):.0f}%"></i></div>' if part >= 0 else "")` |
| 5522 | R13 | `morceaux.append(f'<div class="sn-carte" style="animation-delay:{i * 0.07:.2f}s">' f'<div class="sn-lib">{_h.escape(lib)}</div><div class="sn-val">{_h.escape(val)}</div>' f'<div class="sn-det">{_h.escape(det)}</div>{jauge}</div>')` |
| 5525 | R13 | `st.html(_SN_CSS + '<div class="sn-grille">' + "".join(morceaux) + "</div>")` |

**`_strategie_page`**

| Ligne | N° | Code |
|---|---|---|
| 5566 | R13 | `st.html(_SN_CSS + '<div class="sn-hero"><span class="sn-tag"><span class="sn-live"></span>Administrateur</span>' '<span class="sn-tag">Algérie · eau douce</span><span class="sn-tag">' + maj + '</span>' '<h1>Stratégie nationale de pisciculture</h1>' '<p>Du bassin au pays : combien d\'aliment, d\'alevins, d\'électricité, d\'eau et de dinars ' 'pour atteindre les objectifs. Tout se modifie dans l\'onglet « Modifier les données » ' 'et se recalcule aussitôt.</p>' + _SN_VAGUES + "</div>")` |
| 5614 | R13 | `dfp = st.data_editor(dfp, key=f"sn_par{v}", hide_index=True, width="stretch", height=(len(dfp) + 1) * 35 + 3, column_order=["Paramètre", "Valeur", "Unité", "Source"], disabled=["Paramètre", "Unité", "Source"], column_config={"Valeur": st.column_config.NumberColumn(min_value=0.0, format="%.2f")})` |
| 5754 | R13 | `reg = strategie.completer({ **reg, "prix_calcules": {r["cle"]: {"prix": {x: _nombre(r.get(strategie.NOMS[x])) for x in strategie.SYSTEMES}, "statut": _texte(r.get("Statut")) or "hypothèse", "source": _texte(r.get("Source"))} for r in dpc.to_dict("records")}, "intrants": [{"nom": _texte(r.get("Intrant")), "unite": _texte(r.get("Unité")), "prix": _nombre(r.get("Prix (DA par unité)")), "base": inv_base.get(r.get("Quantité donnée"), "par_kg_poisson"), "q": {x: _nombre(r.get(strategie.NOMS[x])) for x in strategie.SYSTEMES}, "statut": _texte(r.get("Statut")) or "hypothèse", "source": _texte(r.get("S …` |
| 5787 | R13 | `st.session_state.update(sn_base=reg, sn_quand=datetime.now().isoformat(), sn_par=email, sn_v=v + 1)` |
| 5793 | R13 | `st.session_state["sn_v"] = v + 1` |
| 5797 | R13 | `st.session_state.update(sn_base=strategie.defaut(), sn_quand="", sn_par="", sn_v=v + 1)` |
| 5810 | R13 | `ajout_c = max(0.0, p["objectif_court_t"] - p["production_actuelle_t"])` |
| 5811 | R13 | `ajout_l = max(0.0, p["objectif_long_t"] - p["production_actuelle_t"])` |
| 5820 | R13 | `choix = st.segmented_control("Stratégie affichée", noms_mix, default=noms_mix[min(1, len(noms_mix) - 1)], key="sn_vue") or noms_mix[0]` |
| 5825 | R13 | `mx = {c: max(x[c] for x in res.values()) or 1 for c in ("aliment_t", "gwh", "eau_mm3", "surface_ha", "volume_m3", "alevins_m")}` |
| 5831 | R13 | `_sn_cartes([ ("Production à ajouter", f"{_fr(ajout)} t/an", f"de {_fr(p['production_actuelle_t'])} à {_fr(p['objectif_long_t' if horizon == an_l else 'objectif_court_t'])} t", -1), ("Aliment", f"{_fr(r['aliment_t'])} t/an", f"soit {_fr(r['usines'], 1)} usines de " f"{_fr(p['capacite_usine_t'])} t", r["aliment_t"] / mx["aliment_t"]), ("Alevins", f"{_fr(r['alevins_m'], 1)} millions/an", "poissons à mettre en bassin", r["alevins_m"] / mx["alevins_m"]), ("Électricité", f"{_fr(r['gwh'], 1)} GWh/an", f"{_fr(r['cout_elec_mda'], 2)} milliard de DA", r["gwh"] / mx["gwh"]), ("Eau", f"{_fr(r['eau_mm3'],  …` |
| 5861 | R13 | `st.echarts_chart({ **ANIMATION, "animationDuration": 2200, "tooltip": {"trigger": "axis", "valueFormatter": "%,.0f t"}, "grid": {"left": 12, "right": 24, "top": 24, "bottom": 8, "containLabel": True}, "xAxis": {"type": "category", "data": [str(a) for a, _ in traj], "boundaryGap": False}, "yAxis": {"type": "value"}, "series": [{"type": "line", "name": "Production visée", "smooth": True, "data": [round(t) for _, t in traj], "symbolSize": 9, "lineStyle": {"width": 4, "color": COULEURS[0]}, "itemStyle": {"color": COULEURS[2]}, "areaStyle": _degrade(COULEURS[0], 0.35), "markPoint": {"data": [{"type …` |
| 5875 | R13 | `part = pd.DataFrame([{"Système": strategie.NOMS[s], "t": round(x["tonnes"])} for s, x in r["par_systeme"].items()])` |
| 5888 | R13 | `cout = pd.DataFrame( [{"Poste": "Ventes", "Milliards de DA": round(r["ventes_mda"], 2)}, {"Poste": "Prime de l'État", "Milliards de DA": round(r["prime_mda"], 2)}, {"Poste": "Total des coûts", "Milliards de DA": round(r["cout_total_mda"], 2)}] + [{"Poste": k, "Milliards de DA": round(x, 2)} for k, x in sorted(r["couts_mda"].items(), key=lambda kv: -kv[1]) if x > 0])` |
| 5910 | R13 | `_sn_cartes([(strategie.NOMS[x], f"{_fr(cpk[x]['total'])} DA/kg", f"vente {_fr(p['prix_vente_da_kg'])} DA/kg : reste {_fr(p['prix_vente_da_kg'] - cpk[x]['total'])} DA", min(1.0, cpk[x]["total"] / max(1.0, p["prix_vente_da_kg"]))) for x in strategie.SYSTEMES])` |
| 5913 | R13 | `_bar_chart(pd.DataFrame({"Système": [strategie.NOMS[x] for x in strategie.SYSTEMES], "DA par kg": [round(cpk[x]["total"]) for x in strategie.SYSTEMES]}), "Système", "DA par kg", "Coût complet d'un kg de tilapia récolté", caption="Sur les cartes, la jauge montre la part du prix de vente absorbée par les coûts.", horizontal=True, fmt="%,.0f")` |
| 5922 | R13 | `_bar_chart(pd.DataFrame({"Poste": [k for k, _ in postes], "DA par kg": [round(x, 1) for _, x in postes]}), "Poste", "DA par kg", f"{strategie.NOMS[sys_vu]} : coût de chaque poste par kg récolté", horizontal=True, fmt="%,.1f")` |
| 5941 | R13 | `ecart = c["invest_base_kg_an"] / rz["da_kg_an"]` |
| 5957 | R13 | `st.dataframe(pd.DataFrame([{ "Poste": k, "Quantité par kg": (_fr(c["quantites"][k][0], 3) + " " + c["quantites"][k][1]) if k in c["quantites"] else "", "Prix": "" if src.get(k, ("", "", None))[2] is None else f"{_fr(src[k][2], 2)} DA", "DA par kg": round(x, 1), "Part": f"{x / max(1e-9, c['total']):.0%}", "Statut": src.get(k, ("", "", None))[0], "Source": src.get(k, ("", "", None))[1]} for k, x in postes] + [{"Poste": "Total", "Quantité par kg": "", "Prix": "", "DA par kg": round(c["total"], 1), "Part": "100%", "Statut": "", "Source": ""}]), hide_index=True, width="stretch")` |
| 5968 | R13 | `st.dataframe(pd.DataFrame({"Poste": tous + ["Total"], **{ strategie.NOMS[x]: [round(cpk[x]["postes"].get(k, 0.0), 1) for k in tous] + [round(cpk[x]["total"], 1)] for x in strategie.SYSTEMES}}), hide_index=True, width="stretch")` |
| 5985 | R13 | `_bar_chart(pd.DataFrame({"Stratégie": noms_mix, metr: [round(res[m][cle], n) for m in noms_mix]}), "Stratégie", metr, f"{metr}, en {an_l}", horizontal=True, fmt="%,.1f")` |
| 5995 | R13 | `st.dataframe(pd.DataFrame([{ "Système": strategie.NOMS[s], "Indice de conversion": round(u[s]["fcr"], 2), "Aliment kg/kg": round(u[s]["aliment"], 2), "kWh/kg": round(u[s]["kwh"], 2), "Eau m³/kg": round(u[s]["eau"], 2), "kg/m³ par cycle": round(u[s]["kg_m3_cycle"], 2), "Survie": f"{u[s]['survie']:.0%}"} for s in strategie.SYSTEMES]), hide_index=True, width="stretch")` |
| 6004 | R13 | `st.markdown(f"- **{_h.escape(m)}** : de {_fr(lo)} à {_fr(hi)} t/an, soit " f"{_fr(lo / p['capacite_usine_t'], 1)} à {_fr(hi / p['capacite_usine_t'], 1)} usines")` |
| 6009 | R13 | `etapes = "".join( f'<div class="sn-etape" style="animation-delay:{i * 0.12:.2f}s"><span class="sn-quand">' f'{_h.escape(e["quand"])}</span><b>{_h.escape(e["phase"])}</b><div>{_h.escape(e["actions"])}</div>' f'<div class="sn-ind">Indicateur : {_h.escape(e["indicateur"])}</div></div>' for i, e in enumerate(reg["feuille"]))` |
| 6022 | R13 | `cartes = "".join( f'<a href="{_h.escape(s["lien"])}" target="_blank" rel="noopener" style="animation-delay:{i * 0.05:.2f}s">' f'<b>{_h.escape(s["sujet"])}</b><div>{_h.escape(s["info"])}</div><small>{_h.escape(s["lien"])}</small></a>' for i, s in enumerate(reg["sources"]) if s["lien"].startswith(("http://", "https://")))` |
| 6030 | R13 | `lignes_src = ([{"Poste": strategie.POSTES_CALCULES[k][0], "Statut": x["statut"], "Source": x["source"]} for k, x in reg["prix_calcules"].items()] + [{"Poste": x["nom"], "Statut": x["statut"], "Source": x["source"]} for x in reg["intrants"]] + [{"Poste": f"Investissement et main-d'œuvre : {strategie.NOMS[k]}", "Statut": x["statut"], "Source": x["source"]} for k, x in reg["fixes"].items()] + [{"Poste": x["nom"], "Statut": x["statut"], "Source": x["source"]} for x in reg["autres_invest"]] + [{"Poste": lib, "Statut": "hypothèse" if "ypothèse" in src else "source", "Source": src} for k, (lib, _, _, …` |
| 6042 | R13 | `n_h = sum(1 for x in lignes_src if x["Statut"] != "source")` |

**`_fiche_bassin`**

| Ligne | N° | Code |
|---|---|---|
| 6213 | R14 | `st.dataframe(pd.DataFrame(lignes), hide_index=True, width="stretch", height=35 * (len(lignes) + 1) + 3, column_config={ "Groupe": st.column_config.TextColumn(width="small"), "Valeur": st.column_config.TextColumn(width="large")})` |

**`_suivi_page`**

| Ligne | N° | Code |
|---|---|---|
| 6225 | R14 | `st.caption(f"Rouge : une mesure d'aujourd'hui ou d'hier dépasse un seuil d'alerte. Orange : " f"plus de {suivi.JOURS_SANS_SAISIE} jours sans saisie, pesée à plus de " f"±{100 * suivi.ECART_POIDS:.0f} % du plan, aliment à plus de " f"±{100 * suivi.ECART_ALIMENT:.0f} % de la consigne {suivi.JOURS_ECART_ALIMENT} " f"jours de suite, protocole suivi à moins de " f"{100 * suivi.TAUX_PROTOCOLE_MIN:.0f} % sur 7 jours, ou plan en échec.")` |
| 6240 | R14 | `st.metric(_NIVEAU[niv][0], sum(e["niveau"] == niv for e in etats), border=True)` |
| 6241 | R14 | `st.metric("Réponses d'éleveurs à lire", sum(e["messages"]["reponses"] for e in etats), border=True)` |
| 6259 | R14 | `st.caption(f"protocole 7 j : {100 * e['taux_protocole']:.0f} %")` |

**`_dialogue_prix_plan._exemple`**

| Ligne | N° | Code |
|---|---|---|
| 6410 | R14 | `return x is None or (d is not None and abs(float(x) - float(d)) < 1e-9)` |

**`_maintenance_page`**

| Ligne | N° | Code |
|---|---|---|
| 6568 | R14 | `st.metric("Base", f"{e['taille_octets'] / 1e6:.2f} Mo", border=True)` |
| 6620 | R14 | `` st.error(f"Dernière sauvegarde de nuit il y a {der['age_h'] / 24:.1f} jours " f"(`{der['fichier']}`) : la sauvegarde automatique ne fonctionne plus. Voir " "`/var/log/bftsim-sauvegarde.log` sur le serveur.", icon=":material/error:") `` |
| 6662 | R14 | `st.success(f"{avant / 1e6:.2f} Mo → {apres / 1e6:.2f} Mo", icon=":material/check:")` |

**`_selftest`**

| Ligne | N° | Code |
|---|---|---|
| 6745 | R14 | `print(f"selftest OK : {len(t)} points, {len(frame.columns)} colonnes, " f"drains={data['meta']['drains']}, elapsed={data['meta']['elapsed_s']:.3f}s, " f"CSV {len(csv_b) / 1024:.1f} Ko")` |

## admin.py

Sauvegardes et maintenance.

**`derniere_sauvegarde`**

| Ligne | N° | Code |
|---|---|---|
| 62 | gestion | `return {"fichier": f.name, "le": le.isoformat(timespec="minutes"), "age_h": (datetime.now(timezone.utc) - le).total_seconds() / 3600.0, "taille_octets": f.stat().st_size, "nombre": len(archives)}` |

**`archive_octets`**

| Ligne | N° | Code |
|---|---|---|
| 152 | gestion | `copie = Path(tmp) / _NOM_DB` |

**`sauvegarder`**

| Ligne | N° | Code |
|---|---|---|
| 173 | gestion | `cible = dossier / f"{PREFIXE}{_horodatage()}.zip"` |

**`restaurer`**

| Ligne | N° | Code |
|---|---|---|
| 203 | gestion | `nouvelle = Path(tmp) / _NOM_DB` |
| 212 | gestion | `src_scn = Path(tmp) / _DOSSIER_SCN` |
| 218 | gestion | `(scn / f.name).write_bytes(f.read_bytes())` |

**`purger_calculs`**

| Ligne | N° | Code |
|---|---|---|
| 231 | gestion | `limite = (datetime.now(timezone.utc) - timedelta(days=jours)).isoformat(timespec="seconds")` |
| 233 | gestion | `cur = con.execute( f"DELETE FROM calculs WHERE statut IN ({','.join('?' * len(STATUTS_FINIS))}) " "AND COALESCE(fin, cree_le) < ?", (*STATUTS_FINIS, limite))` |

**`_executer`**

| Ligne | N° | Code |
|---|---|---|
| 278 | gestion | `print(f"Base        : {e['base']} ({e['taille_octets'] / 1e6:.2f} Mo)" + ("" if e["base_existe"] else " — absente"))` |
| 300 | gestion | `print(f"{avant / 1e6:.2f} Mo → {apres / 1e6:.2f} Mo")` |

## api.py

Réponses du serveur.

**`_debit_et_journal`**

| Ligne | N° | Code |
|---|---|---|
| 67 | gestion | `reponse = JSONResponse({"detail": "trop de demandes : attendez une minute"}, status_code=429, headers={"Retry-After": str(int(attente + 0.999))})` |
| 71 | gestion | `limite.journal.info("%s %s %s %.0fms %s", request.method, chemin, reponse.status_code, (time.monotonic() - debut) * 1000, cle)` |

**`recherche_analyse`**

| Ligne | N° | Code |
|---|---|---|
| 519 | gestion | `moy = simulations.moyennes_bassins(d, variable, bt + bx, j_debut, j_fin)` |

## api_dashboard.py

Tableaux envoyés au site.

**`garder_aliments`**

| Ligne | N° | Code |
|---|---|---|
| 457 | gestion | `erreurs += [f"« {n} » apparaît deux fois" for n in sorted(set(noms)) if noms.count(n) > 1]` |

**`_tableau`**

| Ligne | N° | Code |
|---|---|---|
| 664 | gestion | `plus[f"{g}.{c}"] = facteur * np.asarray(y, dtype=float)` |

## app.py

Ligne de commande.

**`_run_cli`**

| Ligne | N° | Code |
|---|---|---|
| 52 | gestion | `print(f"Drift max       : {max(res.drift_max.values()):.2e}")` |

## comptes.py

Connexion.

**`_demande`**

| Ligne | N° | Code |
|---|---|---|
| 91 | gestion | `req = urllib.request.Request(_url() + chemin, data=donnees, method=methode, headers=tetes)` |

**`utilisateur`**

| Ligne | N° | Code |
|---|---|---|
| 119 | gestion | `if trouve and maintenant - trouve[0] < _CACHE_S:` |

**`comptes`**

| Ligne | N° | Code |
|---|---|---|
| 180 | gestion | `q += " WHERE c.ferme_id = ?"` |

## guide.py

Mise en page du guide.

**`en_html`**

| Ligne | N° | Code |
|---|---|---|
| 45 | gestion | `i += 1` |
| 53 | gestion | `i += 1` |
| 59 | gestion | `i += 1` |
| 70 | gestion | `items[-1] += " " + lignes[i].strip()` |
| 73 | gestion | `i += 1` |
| 82 | gestion | `i += 1` |

## jobs.py

File d’attente des calculs.

**`lister`**

| Ligne | N° | Code |
|---|---|---|
| 122 | gestion | `q += f" AND {col} = ?"` |
| 124 | gestion | `q += " ORDER BY id DESC LIMIT ?"` |

**`executer.rapport`**

| Ligne | N° | Code |
|---|---|---|
| 158 | gestion | `if fraction >= 1.0 or now - dernier[0] > 0.5:` |
| 160 | gestion | `_maj(id_, path, progression=float(min(1.0, max(0.0, fraction))), message=message)` |

**`_age_min`**

| Ligne | N° | Code |
|---|---|---|
| 182 | gestion | `return (datetime.now(timezone.utc) - d).total_seconds() / 60.0` |

**`_fin_erreurs`**

| Ligne | N° | Code |
|---|---|---|
| 227 | gestion | `sortie.seek(max(0, sortie.tell() - n))` |

**`travailleur`**

| Ligne | N° | Code |
|---|---|---|
| 241 | gestion | `if job and proc.poll() is None and _age_min(job["debut"]) > 60 * DUREE_MAX_H:` |

## journal_mobile.py

Journal du téléphone.

**`_date_du_jour`**

| Ligne | N° | Code |
|---|---|---|
| 82 | gestion | `if not (0 <= j <= duree + JOURS_APRES_CYCLE):` |
| 84 | gestion | `jour = date.fromisoformat(b["fiche"]["mise_en_eau"]) + timedelta(days=j)` |
| 85 | gestion | `if jour > aujourdhui() + timedelta(days=1):` |

**`recevoir`**

| Ligne | N° | Code |
|---|---|---|
| 177 | gestion | `doublons += 1` |
| 185 | gestion | `doublons += 1` |

**`entrees`**

| Ligne | N° | Code |
|---|---|---|
| 215 | gestion | `q += " AND type = ?"` |
| 216 | gestion | `args += (type_,)` |
| 218 | gestion | `q += " AND ferme_id = ?"` |
| 219 | gestion | `args += (ferme_id,)` |
| 221 | gestion | `q += " AND jour = ?"` |
| 222 | gestion | `args += (jour,)` |

## libelles.py

Textes.

**`actions_fr`**

| Ligne | N° | Code |
|---|---|---|
| 57 | gestion | `ordre = [c for c in COLONNES_ACTIONS if c in df] + [c for c in df if c not in COLONNES_ACTIONS]` |

## limite.py

Limite de demandes par minute.

**`limite_par_minute`**

| Ligne | N° | Code |
|---|---|---|
| 24 | gestion | `return max(0, int(os.environ.get("BFTSIM_LIMITE_MINUTE", "240")))` |

**`Fenetre.accepter`**

| Ligne | N° | Code |
|---|---|---|
| 50 | gestion | `while q and q[0] <= t - 60:` |
| 53 | gestion | `return max(1.0, 60 - (t - q[0]))` |

## recherche.py

Export pour la recherche.

**`_nombre`**

| Ligne | N° | Code |
|---|---|---|
| 173 | gestion | `return int(x) if x.is_integer() else round(x, 4)` |

**`_taches_par_jour`**

| Ligne | N° | Code |
|---|---|---|
| 206 | gestion | `d[nom] = d.get(nom, 0) + 1` |

**`donnees`**

| Ligne | N° | Code |
|---|---|---|
| 229 | gestion | `j = (r["jour"] - debut).days` |
| 235 | gestion | `jours.setdefault(j, {"j": j, "date": date.fromordinal(debut.toordinal() + j).isoformat(), "mesures": {}})["taches"] = t` |

## reglages_web.py

Liste des réglages du site.

**En dehors des fonctions**

| Ligne | N° | Code |
|---|---|---|
| 51 | gestion | `SECTIONS: tuple[Section, ...] = ( Section("bassin", "Bassin et poissons", ("duration", "n_fish", "volume", "t_c"), ( Champ("duration", "Durée", "jours", "choix", "Nombre de jours d'élevage simulés, de la mise en charge à la récolte.", choix=_paires(10, 30, 60, 90, 120, 150, 180)), Champ("n_fish", "Poissons", "alevins", "nombre", "Nombre d'alevins mis dans le bassin au départ.", mini=100.0, maxi=20000.0, pas=100.0), Champ("w0", "Poids initial", "g", "nombre", "Poids moyen d'un alevin le jour de la mise en charge.", mini=1.0, maxi=200.0, pas=1.0), Champ("volume", "Volume", "m³", "nombre", "Volum …` |

## resultats.py

Résultats gardés.

**`_emballer`**

| Ligne | N° | Code |
|---|---|---|
| 79 | gestion | `cols.append([str(c), len(tableaux) - 1])` |
| 83 | gestion | `return {"__se__": len(tableaux) - 1, "nom": None if obj.name is None else str(obj.name)}` |
| 88 | gestion | `return {"__nd__": len(tableaux) - 1}` |

**`cle`**

| Ligne | N° | Code |
|---|---|---|
| 149 | gestion | `txt = json.dumps(_plain(params), sort_keys=True, default=str) + "\|" + empreinte` |
| 151 | gestion | `txt += "\|" + par` |

**`chercher.lire_id`**

| Ligne | N° | Code |
|---|---|---|
| 164 | gestion | `r = con.execute(f"SELECT MAX(id) AS id FROM simulations WHERE cle IN " f"({', '.join('?' * len(cles))})", cles).fetchone()` |

**`enregistrer`**

| Ligne | N° | Code |
|---|---|---|
| 191 | gestion | `sid = con.execute( "INSERT INTO simulations (nom, cle, cree_le, cree_par, duree_d, empreinte_modele, " "version_code, indicateurs, params, taille, tableaux, reste) " "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (" ".join(nom.split())[:120] or "Simulation", k, _maintenant(), par, float(data["meta"]["duration_d"]), empreinte, admin.version_code(), json.dumps(_plain(ind), allow_nan=True), json.dumps(_plain(params), default=str), len(tab) + len(reste), tab, reste)).lastrowid` |

**`lister`**

| Ligne | N° | Code |
|---|---|---|
| 229 | gestion | `q += " WHERE cree_par = ?"` |

## scenarios_exemples.py

Scénarios d’exemple.

**`_curseurs`**

| Ligne | N° | Code |
|---|---|---|
| 120 | gestion | `v["n_fish"] = float(base_v["n_fish"]) * float(val)` |

**`ecrire`**

| Ligne | N° | Code |
|---|---|---|
| 143 | gestion | `chemin = dossier / f"{dash._slug(ex.nom)}.yaml"` |
