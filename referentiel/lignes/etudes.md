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
