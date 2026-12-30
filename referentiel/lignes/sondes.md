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
