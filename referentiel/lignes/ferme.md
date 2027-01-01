## `ferme.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 184 | N1 | `regler_fermes_utilisateur` | `inconnues = sorted(set(map(int, ferme_ids)) - connues)` |
| 316 | N1 | `forme_code` | `return "-".join(brut[i:i + 6] for i in range(0, 24, 6))` |
| 566 | N2 | `schema_fiche` | `r["defaut"] = (round(float(v) / c.facteur, 6) if c.type in ("nombre", "entier") else bool(v) if c.type == "booleen" else v)` |
| 625 | N2 | `valider_fiche` | `if abs(x - round(x)) > 1e-9:` |
| 627 | N2 | `valider_fiche` | `x = int(round(x))` |
| 673 | N3 | `params_depuis_fiche` | `dv[c.dv] = round(float(v) * c.facteur, 10) if c.type in ("nombre", "entier") else v` |
| 681 | N3 | `params_depuis_fiche` | `dv["f_price"] = float(dv["f_price"]) * (1.0 - float(fiche.get("invendable_pct") or 0.0) / 100.0)` |
| 718 | N17 | `_reglages_de_ferme` | `alk = float(fiche.get("alcalinite_eau", 100.0)) / 50.0 # mg CaCO₃/L -> éq/m³` |
| 720 | N4 | `_reglages_de_ferme` | `perte = float(fiche.get("pertes_depart_pct") or 0.0) / 100.0` |
| 722 | N4 | `_reglages_de_ferme` | `top["n_fish"] = round(float(top["n_fish"]) * (1.0 - perte))` |
| 723 | N4 | `_reglages_de_ferme` | `params["eco_opts"]["fingerling_price"] /= 1.0 - perte` |
| 726 | N5 | `_reglages_de_ferme` | `claire = (eaux.vers_moteur(analyse) if analyse else {"ALK": alk, "O2": eaux.O2_EAU_NEUVE, "DIC": C_PAR_EQ_BICARBONATE * alk, "NO3": no3, "SO4": 0.0})` |
| 733 | N18 | `_reglages_de_ferme` | `manque = max(0.0, ALCALINITE_MIN_PLAN / 50.0 - claire["ALK"])` |
| 734 | N18 | `_reglages_de_ferme` | `top["init"] = {**EAU_NEUVE, "ALK": claire["ALK"] + manque, "DIC": claire["DIC"] + C_PAR_EQ_BICARBONATE * manque, "NO3": claire.get("NO3", no3), **mesures}` |
| 744 | N6 | `_reglages_de_ferme` | `sec.setdefault("env", {})["evap_rate_d"] = evap / 1000.0 / float(top["depth_m"])` |
| 767 | N5 | `autonomie_min` | `return float(np.min(np.maximum(0.0, o2[m] - O2_PANNE) / conso[m]) * 1440.0)` |
| 772 | N5 | `_duree_texte` | `return f"environ {max(5, int(5 * round(minutes / 5.0)))} minutes"` |
| 773 | N5 | `_duree_texte` | `return f"environ {minutes / 60.0:.0f} heures"` |
| 783 | N7 | `(module)` | `VITESSE_MAX = (813.8 ** (1 / 3) - 79.2 ** (1 / 3)) / 168.0 # g^(1/3) par jour` |
| 784 | N6 | `(module)` | `VITESSE_FLOC = (678.0 ** (1 / 3) - 73.6 ** (1 / 3)) / 168.0` |
| 796 | N6 | `controle_croissance` | `jours = float(t[-1] - t[i])` |
| 799 | N6 | `controle_croissance` | `x = float(w[i]) ** (1 / 3)` |
| 800 | N6 | `controle_croissance` | `maxi, floc = ((x + v * jours) ** 3 for v in (VITESSE_MAX, VITESSE_FLOC))` |
| 801 | N6 | `controle_croissance` | `return {"poids": float(w[-1]), "maxi": maxi, "floc": floc, "gain": float(w[-1] - w[i]) / jours, "trop": bool(w[-1] > maxi)}` |
| 806 | N6 | `texte_croissance` | `return (f"{c['poids']:.0f} g à la fin, c'est plus que les meilleurs essais publiés que nous avons " f"trouvés. À leur rythme, ce bassin finirait entre {round(c['floc'], -1):.0f} et " f"{round(c['maxi'], -1):.0f} g. La récolte et la marge prévues sont donc trop belles elles aussi.")` |
| 823 | N7 | `avertissements_plan` | `debut, fin = autonomie_min(data, 0, min(7, duree)), autonomie_min(data, duree - 7, duree)` |
| 826 | N7 | `avertissements_plan` | `if debut is not None and debut > 1.5 * fin:` |
| 847 | N8 | `avertissements_plan` | `chaude = limites.texte_eau_chaude(float(fiche.get("temperature_c") or 0.0), float(fiche.get("ration_pct") or 100.0) / 100.0)` |
| 860 | N7 | `avertissements_plan` | `dens = float(contenu["series"]["biomasse"][-1] or 0.0) / max(1e-9, float(fiche.get("volume_m3") or 0.0))` |
| 893 | N8 | `eco_avec_probiotique` | `kg = (math.ceil(duree / rythme_probiotique(fiche)) * PROBIOTIQUE_G_M3 * volume_m3 / 1000.0)` |
| 897 | N8 | `eco_avec_probiotique` | `eco["costs"] = {**eco["costs"], "probiotic": kg * prix}` |
| 898 | N8 | `eco_avec_probiotique` | `eco["total_cost"] += kg * prix` |
| 899 | N8 | `eco_avec_probiotique` | `eco["net_margin"] -= kg * prix` |
| 908 | N8 | `_completer_plan` | `vif = 1.0 - float(fiche.get("pertes_depart_pct") or 0.0) / 100.0` |
| 911 | N8 | `_completer_plan` | `contenu["series"]["survie"] = [None if x is None else round(x * vif, 3) for x in s]` |
| 916 | N8 | `_completer_plan` | `autres = float(eco["total_cost"]) - a` |
| 918 | N8 | `_completer_plan` | `res["marges"] = {nom: _num(r * rec * pv - a * al - autres, 0) for nom, rec, al, pv in CAS_MARGE}` |
| 947 | N9 | `creer_bassin` | `fiche["nitrate_eau"] = round(float(eau["nitrate"]) * eaux.N_PAR_NO3, 2)` |
| 955 | N9 | `creer_bassin` | `bassin, n = f"{base}-{n}", n + 1` |
| 1058 | N9 | `jour_du_cycle` | `return ((aujourd_hui or aujourdhui()) - debut).days` |
| 1095 | N9 | `rappel_probiotique` | `return j >= 0 and j % max(1, int(tous_les)) == 0` |
| 1102 | N10 | `chute_du_floc` | `avant = [par_jour[k][cle] for k in range(j - 7, j) if cle in par_jour.get(k, {})]` |
| 1105 | N10 | `chute_du_floc` | `haut = max(avant)` |
| 1106 | N10 | `chute_du_floc` | `if haut > 0 and v < CHUTE_FLOC * haut:` |
| 1116 | N11 | `prelevements` | `s = j % 7` |
| 1126 | N11 | `prelevements` | `if j % int(PROTOCOLE["pesee_j"]) == 0:` |
| 1128 | N11 | `prelevements` | `cles += list(PROTOCOLE["si_fait"])` |
| 1163 | N12 | `_num` | `return round(x, nd) if math.isfinite(x) else None` |
| 1176 | N12 | `construire_plan` | `if int((data.get("meta") or {}).get("nan") or 0) > 0 or fin < duree - 0.5:` |
| 1179 | N12 | `construire_plan` | `idx = [int(min(n - 1, np.searchsorted(t, j - 1e-9))) for j in range(duree + 1)]` |
| 1182 | N12 | `construire_plan` | `matin = [int(min(n - 1, np.searchsorted( t, j + (HEURE_MESURE_H - _HEURE_DEPART) / 24.0 - 1e-9))) for j in range(duree + 1)]` |
| 1187 | N12 | `construire_plan` | `series: dict[str, list[float \| None]] = {"j": list(range(duree + 1))}` |
| 1191 | N12 | `construire_plan` | `series[cle] = [_num(np.min(v[idx[j]:max(idx[j] + 1, idx[min(j + 1, duree)])])) for j in range(duree)] + [None] # jour de récolte : pas de journée simulée` |
| 1197 | N12 | `construire_plan` | `series["aliment_kg"] = [_num(feed[idx[j + 1]] - feed[idx[j]]) for j in range(duree)] + [None]` |
| 1202 | N19 | `construire_plan` | `heures = (np.arange(duree * 24, dtype=float) - _HEURE_DEPART) / 24.0` |
| 1204 | N19 | `construire_plan` | `o2_horaire = [[None if heures[j * 24 + h] < 0.0 else _num(o2_h[j * 24 + h], 2) for h in range(24)] for j in range(duree)]` |
| 1209 | N12 | `construire_plan` | `j = int(math.floor(float(a["t_d"]) + 1e-9))` |
| 1211 | N12 | `construire_plan` | `j = duree - 1` |
| 1217 | N12 | `construire_plan` | `d["carbone_kg"] = d.get("carbone_kg", 0.0) + float(a.get("amount_product_g", 0.0)) / 1000` |
| 1219 | N12 | `construire_plan` | `d["purge_m3"] = d.get("purge_m3", 0.0) + float(a.get("amount_m3", 0.0))` |
| 1220 | N12 | `construire_plan` | `d["purge_boues_kg"] = d.get("purge_boues_kg", 0.0) + float(a.get("amount_kg_ms", 0.0))` |
| 1222 | N12 | `construire_plan` | `d["echange_m3"] = d.get("echange_m3", 0.0) + float(a.get("amount_m3", 0.0))` |
| 1224 | N12 | `construire_plan` | `d["curage_m3"] = d.get("curage_m3", 0.0) + float(a.get("amount_m3", 0.0))` |
| 1225 | N12 | `construire_plan` | `d["curage_boues_kg"] = d.get("curage_boues_kg", 0.0) + float(a.get("amount_kg_ms", 0.0))` |
| 1227 | N12 | `construire_plan` | `d["sel_kg"] = d.get("sel_kg", 0.0) + float(a.get("amount_kg", 0.0))` |
| 1229 | N12 | `construire_plan` | `d["phosphore_g"] = d.get("phosphore_g", 0.0) + float(a.get("amount_gP", 0.0))` |
| 1231 | N12 | `construire_plan` | `d["bicarbonate_kg"] = d.get("bicarbonate_kg", 0.0) + float(a.get("amount_kg", 0.0))` |
| 1236 | N12 | `construire_plan` | `reste, seuil = 0.0, DOSE_BICARBONATE_MIN_G_M3 * volume_m3 / 1000.0` |
| 1238 | N12 | `construire_plan` | `kg = par_jour[j].pop("bicarbonate_kg", 0.0) + reste` |
| 1249 | N12b | `construire_plan` | `c: dict[str, Any] = { "j": j, "aliment_kg": round(alim, 2), "repas": len(heures_j), "heures_repas": [f"{int(h):02d}:{int(round((h % 1) * 60)):02d}" for h in heures_j], "aliment_par_repas_kg": round(alim / max(1, len(heures_j)), 2), }` |
| 1255 | N12 | `construire_plan` | `c[k] = round(v, 3)` |
| 1261 | N12 | `construire_plan` | `resume = { "poids_final_g": series["poids_moyen"][-1], "biomasse_finale_kg": series["biomasse"][-1], "survie_pct": series["survie"][-1], "aliment_total_kg": _num(feed[idx[-1]] - feed[idx[0]], 1), "fcr": _num(np.asarray(data["fcr_dist"], dtype=float)[idx[-1]], 3), # sur le distribué "marge": _num(eco.get("net_margin", float("nan")), 0), "libelle_marge": eco.get("margin_label", ""), "monnaie": str((data.get("meta") or {}).get("monnaie") or ""), }` |
| 1370 | N13 | `_garder_resultat` | `sid, nouveau = resultats.enregistrer(data, cfgp, params, nom=nom, par=AUTEUR_BASSIN + bassin, path=path)` |
| 1399 | N13 | `resultat_du_bassin` | `return None if p is None else resultats.chercher(p["params"], path, par=AUTEUR_BASSIN + bassin)` |
| 1494 | N20 | `_o2_en_heure_civile` | `return [plat[24 * j:24 * (j + 1)] for j in range(len(o2))]` |
| 1508 | N13 | `contenu_plan` | `c["curage_m3"] = round(float(c["curage_boues_kg"]) / BOUE_KG_MS_M3, 3)` |
| 1635 | N14 | `taches` | `ajouter(f"apport-{cle}", "midi", "apport", titre, POURQUOI[cle], quantite=round(q, 3), unite=unite, cles=[mesure])` |
| 1666 | N14 | `_floc_recent` | `k = (r["jour"] - debut).days` |
| 1667 | N14 | `_floc_recent` | `if j - 7 <= k <= j:` |
| 1680 | N15 | `rappels_du_jour` | `j = (jour - debut).days` |
| 1702 | N15 | `reperes_bassin` | `morts = max(MORTS_ALERTE_MIN, math.ceil(MORTS_ALERTE_PCT_J / 100.0 * float(fiche.get("n_poissons") or 0.0)))` |
| 1705 | N15 | `reperes_bassin` | `mes = max(float(general["haut"]), MES_ALERTE_FACTEUR * float(fiche.get("mes_cible") or 0.0))` |
| 1706 | N15 | `reperes_bassin` | `return { "tss": {**general, "haut": round(mes)}, "morts": {"libelle": "Morts", "unite": "poissons", "bas": None, "haut": morts, "texte": "mortalité anormale pour un jour", "source": "repère de ferme : 0,5 % du stock par jour"}, }` |
| 1733 | N16 | `journee` | `jour = debut + timedelta(days=j)` |
| 1801 | N16 | `comparaison` | `j = (r["jour"] - debut).days` |
| 1823 | N16 | `enregistrer_journee` | `if not (0 <= j <= duree + 30):` |
| 1826 | N16 | `enregistrer_journee` | `jour = debut + timedelta(days=j)` |
| 1827 | N16 | `enregistrer_journee` | `if jour > aujourdhui() + timedelta(days=1):` |
