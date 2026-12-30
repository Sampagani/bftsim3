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
