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
