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
