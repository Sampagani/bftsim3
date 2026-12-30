## 9. Résultats et actions calculés

| Résultat | Unité | Sens |
|---|---|---|
| `fish_stats.w_mean_g` | g | Poids moyen final |
| `fish_stats.biomass_kg` | kg | Biomasse finale |
| `fish_stats.survival_pct` | % | Survie |
| `fish_stats.fcr_eaten` | — | FCR sur l'aliment mangé |
| `fish_stats.fcr_nominal` | — | FCR sur l'aliment distribué |
| `fish_stats.fcr_bio` | — | FCR biologique (floc compris) |
| `fish_stats.feed_kg` | kg | Aliment mangé |
| `fish_stats.grazed_ms_kg` | kg MS | Floc brouté |
| `fish_stats.n_excr_mg_kg08_d` | mg N/kg^0,8/j | Azote excrété (TAN + urée) |
| `fish_stats.ed_inc_kj_g` | kJ/g | Énergie du gain (à comparer à 4–8) |
| `diagnostic.max_uia_mgN_L` | mg N/L | NH3 libre maximal (alerte 0,08 ; mortalité 0,15) |
| `diagnostic.max_no2_mgN_L` | mg N/L | Nitrite maximal |
| `diagnostic.min_o2_mg_L` | mg/L | O2 minimal |
| `diagnostic.max_h2s_free_mgS_L` | mg S/L | H2S libre maximal |
| `diagnostic.min_alk_titree_eq_m3` | meq/L | Alcalinité titrée minimale |
| `diagnostic.dominant_limit` | — | Facteur limitant la croissance le plus souvent |
| `diagnostic.recommendations` | texte | Alertes et conseils du modèle |
| `inputs_used.carbon_product_g` | g | Carbone (produit) consommé |
| `inputs_used.alk_eq` | eq | Alcalinité dosée (× 0,084 = kg NaHCO3) |
| `inputs_used.kwh_aer` | kWh | Électricité d'aération (majorant) |
| `inputs_used.water_m3` | m³ | Eau utilisée (purge + échange + curage) |
| `inputs_used.purged_ms_kg` | kg MS | Matière sèche purgée |
| `inputs_used.salt_added_kg` | kg | Sel ajouté |
| `economics.net_margin / margin_label` | monnaie du compte | Marge (nette ou sur coûts variables) |
| `economics.cost_per_kg_fish` | monnaie du compte/kg | Coût par kg de poisson |
| `action_log` | liste | Toutes les actions datées (voir onglet Actions) |
| `pilot_ts` | séries | Décisions du pilote dans le temps |
| `y (états)` | voir Entrées | Les 40 états à chaque pas de sortie |
| `drift_max` | — | Contrôle de validité : doit rester < 1e-10 |

| Action du plan | Quand | Réglage |
|---|---|---|
| Ensemencement en floc | démarrage (7 premiers jours) | `bio.floc_seed_startup_d ; floc_seed_on` |
| Apport de carbone | continu ou quotidien : TAN excrété × carbon_ratio × carbon_scale du pilote ; tan : TAN présent × carbon_ratio × carbon_scale si TAN > seuil | `bio.carbon_ratio, carbon_source, carbon_interval_d, carbon_dosing` |
| Purge des boues | MES > cible, vérifiée tous les interval_d | `purge.overrides.TSS_cible, c_conc, interval_d` |
| Échange d'eau | NO3 > cible | `exchange.NO3_cible, interval_d` |
| Curage du sédiment | charge du fond > cible | `sludge_drain.*` |
| Salage | NO2 > no2_trigger et Cl- < ratio × NO2 | `salt_dosing.*` |
| Apport de phosphore | PO4 < min | `po4_dosing.*` |
| Dose de probiotique | tous les probiotic_interval_d | `bio.probiotic_*` |
| Panne d'aération | dates du scénario | `outages` |
| Bicarbonate | pH < pH_cible (total du jour), ou alcalinité titrée < alk_dosing.min | `bio.pH_cible, gain_alk_ph ; alk_dosing.*` |
| Ration, O2 visé, carbone autorisé | à chaque pas, selon stress et MES | `pilot.*` |
