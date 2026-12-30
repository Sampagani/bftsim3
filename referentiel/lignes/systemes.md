## `systemes.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 344 | L1 | `fcr` | `return self.aliment_kg / max(1e-9, self.biomasse_finale_kg - self.biomasse_initiale_kg)` |
| 355 | L2 | `reference` | `eau = (vol + float(ins.get("water_m3", 0.0)))` |
| 356 | L2 | `reference` | `return Reference( volume_m3=vol, duree_j=float(t[-1] - t[0]), poids_initial_g=float(w[0]), poids_final_g=float(w[-1]), biomasse_initiale_kg=float(bio[0]), biomasse_finale_kg=float(bio[-1]), aliment_kg=float(aliment), kwh=float(ins.get("kwh_aer", 0.0)), eau_m3=eau, survie=float(n[-1] / max(1e-9, n[0])), melasse_kg=float(ins["carbon_product_g"]) / 1000.0 if "carbon_product_g" in ins else None, # Alcalinité dosée (éq) en NaHCO3 : 84,007 g par équivalent. bicarbonate_kg=float(ins["alk_eq"]) * 0.084007 if "alk_eq" in ins else None)` |
| 380 | L2 | `par_kg` | `return x / max(1e-9, self.densite_kg_m3)` |
| 390 | L4 | `_ras` | `poissons = dens / (ref.poids_final_g / 1000.0) / surv` |
| 391 | L4 | `_ras` | `gain = dens - poissons * ref.poids_initial_g / 1000.0` |
| 392 | L3 | `_ras` | `aliment = gain * fcr # kg d'aliment par m³ de bassin` |
| 394 | L3 | `_ras` | `aliment_j = aliment / max(1e-9, ref.duree_j)` |
| 395 | L3 | `_ras` | `q_m3_s = h["debit_l_min_par_kg_j"] * aliment_j / 1000.0 / 60.0` |
| 396 | L3 | `_ras` | `kw_pompe = G * q_m3_s * h["hauteur_pompe_m"] / h["rendement_pompe"]` |
| 397 | L3 | `_ras` | `kwh_pompe = kw_pompe * 24.0 * ref.duree_j` |
| 399 | L3 | `_ras` | `kwh_o2 = aliment * h["o2_par_kg_aliment"] / h["kg_o2_par_kwh"] if aere else 0.0` |
| 400 | L3 | `_ras` | `eau = 1.0 + h["eau_neuve_ras"] * ref.duree_j` |
| 401 | L3 | `_ras` | `return Resultat(dens, poissons, surv, aliment, kwh_pompe + kwh_o2, eau, details={"kwh_pompage": kwh_pompe, "kwh_oxygene": kwh_o2, "fcr": fcr, "renouvellements_h": q_m3_s * 3600.0})` |
| 410 | L4 | `_etang` | `dens = rdt * 1000.0 / (M3_PAR_HA * prof) # kg/m³` |
| 411 | L4 | `_etang` | `poissons = dens / (ref.poids_final_g / 1000.0) / surv` |
| 412 | L4 | `_etang` | `gain = dens - poissons * ref.poids_initial_g / 1000.0` |
| 413 | L4 | `_etang` | `aliment = gain * fcr` |
| 415 | L4 | `_etang` | `pertes_m_j = (h["evaporation_mm_j"] + h["infiltration_mm_j"]) / 1000.0` |
| 416 | L4 | `_etang` | `eau = 1.0 + (pertes_m_j / prof + h["renouvellement_etang"]) * ref.duree_j` |
| 417 | L4 | `_etang` | `kwh_pompage = eau * G * h["hauteur_pompage_etang_m"] / h["rendement_pompe"] / 3600.0` |
| 420 | L4 | `_etang` | `kwh_aer = h["aerateur_kw_ha"] / (M3_PAR_HA * prof) * h["aerateur_h_j"] * ref.duree_j` |
| 421 | L4 | `_etang` | `return Resultat(dens, poissons, surv, aliment, kwh_pompage + kwh_aer, eau, rendement_t_ha=rdt, details={"kwh_pompage": kwh_pompage, "kwh_aerateurs": kwh_aer, "fcr": fcr})` |
| 426 | L5 | `_biofloc` | `v = max(1e-9, ref.volume_m3)` |
| 427 | L5 | `_biofloc` | `return Resultat(ref.biomasse_finale_kg / v, ref.biomasse_initiale_kg / (ref.poids_initial_g / 1000.0) / v, ref.survie, ref.aliment_kg / v, ref.kwh / v, ref.eau_m3 / v, details={"fcr": ref.fcr})` |
| 447 | L5 | `(module)` | `LIGNES = ( ("Indice de conversion utilisé (kg d'aliment/kg produit)", lambda r, p: r.details["fcr"], 2), ("Densité à la récolte (kg/m³)", lambda r, p: r.densite_kg_m3, 1), ("Rendement (t/ha)", lambda r, p: r.rendement_t_ha, 1), ("Survie (%)", lambda r, p: 100.0 * r.survie, 0), ("Poissons mis en charge (par m³)", lambda r, p: r.poissons_m3, 1), ("Aliment par kg de poisson (kg/kg)", lambda r, p: r.par_kg(r.aliment_kg_m3), 2), ("Électricité par kg de poisson (kWh/kg)", lambda r, p: r.par_kg(r.kwh_m3), 2), ("Eau par kg de poisson (m³/kg)", lambda r, p: r.par_kg(r.eau_m3_m3), 2), ("Volume d'eau d'é` |
| 480 | L5 | `tableau` | `out[lib][s] = (vals[1], min(vals), max(vals))` |
