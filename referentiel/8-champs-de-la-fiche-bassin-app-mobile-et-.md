## 8. Champs de la fiche bassin (app mobile et site)

Ce que l'éleveur saisit. Hors de ces bornes, l'app refuse la valeur.

| Champ | Défaut | Minimum | Maximum | Unité | Paramètre du modèle |
|---|---|---|---|---|---|
| Nom du bassin | — | — | — | — | — |
| Date de mise en charge (jour 0) | aujourd'hui | — | — | — | — |
| Durée du cycle prévue | 180 | 30 | 365 | jours | `racine.duration_d` |
| Volume d'eau | 100 | 1 | 2000 | m³ | `racine.volume_m3` |
| Profondeur d'eau | 1,2 | 0,3 | 4 | m | `racine.depth_m` |
| Nombre de poissons mis en charge | 5600 | 100 | 20000 | poissons | `racine.n_fish` |
| Poids moyen au jour 0 | 10 | 1 | 200 | g | `racine.w0_g` |
| Pertes à la mise en charge | 0 | 0 | 50 | % | — |
| Température moyenne de l'eau attendue | 28 | 23 | 32 | °C | `racine.t_c` |
| Eau du bassin au jour 0 | Floc déjà mûr (eau d'un bassin en marche) | — | — | — | — |
| Alcalinité de l'eau neuve (puits, forage) | 100 | 0 | 600 | mg CaCO₃/L | — |
| Nitrate de l'eau neuve | 0,5 | 0 | 100 | mg N/L | — |
| Évaporation | 0 | 0 | 20 | mm/jour | `env.evap_rate_d` |
| Altitude de la ferme | 0 | 0 | 3000 | m | `bio.P_atm_kPa` |
| Ration (en % de la table d'alimentation) | 82 | 60 | 100 | % | `fish.feed_frac` |
| Repas par jour | selon le poids | 2 | 6 | repas | `fish.meals_per_day` |
| Monnaie des prix | Non précisée | — | — | — | — |
| Prix de l'aliment | 1,15 | 0 | 5000 | par kg | `eco.feed_per_kg` |
| Source de carbone | Mélasse de canne | — | — | — | `bio.carbon_source` |
| Rapport C:N visé | 16,14 | 8 | 25 | g DCO/g N | `bio.carbon_ratio` |
| Quand donner du carbone | Au besoin : si l'ammoniac (TAN) dépasse 2 mg/L | — | — | — | `racine.carbon_mode` |
| Rappel probiotique (réensemencer le floc) | Tous les 7 jours | — | — | — | — |
| MES visées (purge au-delà) | 550 | 300 | 650 | mg/L | `pilot.tss_cible` |
| Oxygène visé | 5 | 3 | 7 | mg/L | `pilot.target_do` |
| Capacité d'aération (k_La à 20 °C) | 6 | 1 | 15 | 1/h | `bio.k_La_20` |
| Rendement de l'aérateur | 1,6 | 0,4 | 4 | kg O₂/kWh | `eco.sae_kgO2_kWh` |
| Prix de vente du poisson | 2,8 | 0 | 10000 | par kg | `eco.fish_per_kg` |
| Poissons invendables | 0 | 0 | 50 | % | — |
| Prix de l'électricité | 0,1 | 0 | 500 | par kWh | `eco.kwh` |
| Prix de l'eau | 0,3 | 0 | 2000 | par m³ | `eco.water_per_m3` |
| Prix d'un alevin | 0 | 0 | 1000 | par poisson | — |
| Prix de la source de carbone | 0,45 | 0 | 2000 | par kg | — |
| Prix du bicarbonate | 0,8 | 0 | 2000 | par kg | `eco.alk_per_kg` |
| Prix du probiotique | 0 | 0 | 100000 | par kg | `eco.probiotic_per_kg` |
| Prix du sel | 0,2 | 0 | 2000 | par kg | `eco.salt_per_kg` |
| Charges fixes et main-d'œuvre | 0 | 0 | 10 millions | par jour | — |
| Renouvellement d'eau quand les nitrates montent | oui | — | — | — | `racine.exchange_no3_cible` |
| Sel contre le nitrite | non | — | — | — | `racine.salt_no2_cible_ratio` |
| Curage des boues du fond | oui | — | — | — | `racine.sludge_target_ms_gMS_m2` |
