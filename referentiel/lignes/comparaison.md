## `comparaison.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 111 | K15 | `indicateurs` | `return { "w_final": _f(s.get("w_mean_g")), "biomasse": _f(s.get("biomass_kg")), "fcr_dist": _f(s.get("fcr_nominal")), "fcr": _f(s.get("fcr_eaten")), "survie": _f(s.get("survival_pct")), # Distribué (ration), pas mangé ; anciens résultats sans ce total : l'aliment mangé. "aliment": _f(s.get("feed_nominal_kg", s.get("feed_kg"))), "marge": _f(eco.get("net_margin")), "cout_kg": _f(eco.get("cost_per_kg_fish")), "kwh_kg": _f(eco.get("kwh_per_kg_fish")), "o2_min": _min(frame, "o2"), "nh3_max": _max(frame, "nh3"),` |
| 151 | K15 | `tableau_indicateurs` | `ligne[f"écart {nom} (%)"] = (100.0 * (v - ref) / abs(ref) if math.isfinite(v) and math.isfinite(ref) and abs(ref) > 1e-12 else float("nan"))` |
| 171 | K15 | `meilleur` | `vals = [(round(ind.get(cle, float("nan")), chiffres), nom) for nom, ind in resultats]` |
| 175 | K15 | `meilleur` | `best = max(v for v, _ in vals) if sens > 0 else min(v for v, _ in vals)` |
| 179 | K15 | `meilleur` | `ecart = min(abs(best - v) for v, n in vals if n != gagnants[0])` |
| 180 | K15 | `meilleur` | `if ecart > ECART_MIN_PCT / 100.0 * max(abs(v) for v, _ in vals):` |
| 291 | K16 | `_composition_lisible` | `parts.append(f"{lib} {v * facteur:.3g}{' ' + u if u else ''}")` |
| 411 | K16 | `moyenne_journaliere` | `g = pd.DataFrame({"j": np.floor(t + 1e-9), "y": y}).groupby("j")["y"].agg(["mean", "size"])` |
| 414 | K16 | `moyenne_journaliere` | `g = g[g["size"] >= 0.5 * g["size"].median()]` |
| 415 | K16 | `moyenne_journaliere` | `return g.index.to_numpy() + 0.5, g["mean"].to_numpy()` |
| 426 | K16 | `spec_superposee` | `pas = max(1, len(t) // points_max)` |
| 427 | K16 | `spec_superposee` | `data = [[round(float(a), 4), None if not math.isfinite(b) else round(float(b), 6)] for a, b in zip(t[::pas], y[::pas])]` |
