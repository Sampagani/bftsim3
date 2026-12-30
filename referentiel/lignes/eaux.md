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
