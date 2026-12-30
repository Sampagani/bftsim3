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
