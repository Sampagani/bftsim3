### 3.8 Poisson : appétit et table de ration

Combien le poisson veut manger, et ce qui lui coupe l'appétit.

#### `fish.a_F` 🟡

- **À quoi il sert :** Appétit maximal : coefficient (ration physiologique = a_F × W^b_F).
- **Valeur dans l'app :** 0,125 ; plage de l'app : 0,0625 à 0,1875 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** appétit de 1,4 × poids(kg)^−0,35 % par jour à 27–29 °C, soit 0,157 × W^0,65 (conversion faite ici) ; mesure plus ancienne : 9,1 % à 10 g et 2,4 % à 200 g (résumé de recherche seulement)
- **Référence :** [FAO, conduite de l'alimentation du tilapia](https://www.fao.org/fishery/docs/CDrom/T583/root/03.pdf) ; [Nawwab 1987, thèse, université de Stirling, prise alimentaire du tilapia du Nil](https://www.storre.stir.ac.uk/handle/1893/31334) ; [Zemach, prise alimentaire et croissance du tilapia du Nil, de la larve à 700 g](https://www.researchgate.net/publication/394520902_Feeding_and_Growth_Parameters_of_the_Tilapia_Oreochromis_Niloticus_in_the_body_weight_range_from_newly_hatched_larvae_about_5_mgrams_to_about_700_grams)
- **Référentiel du projet :** 0,125 g MS/g^bF/j ; plage [0,1 ; 0,15] g MS/g^bF/j ; littérature, preuve B. Source : R2 M2 — Cuenco (1985)
- **Au minimum (0,0625) :** poids final 289 g (−42 %) ; survie 95,5 % ; FCR 1,54 ; O₂ minimum 5,2 mg/L ; nitrate final 567 ; MES moyennes 384 ; bicarbonate 396 kg ; électricité 9,55 kWh/kg ; eau 23,6 m³ ; marge −108
- **Au maximum (0,1875) :** aucun effet visible
- **Place dans le code :** défini `fish.py:144` ; utilisé `fish.py:463`
- **À savoir :** Depuis le 1er janvier 2027, cette courbe joue sous 5 g et au-dessus d'environ 280 g ; entre les deux, voir `fish.a_F_petit`. Effets ci-dessus mesurés avant. La FAO donne une ration (3 à 5 % par jour à 30 g), pas un appétit maximal. `a_F` et `b_F` vont ensemble. **Référence à confirmer :** la formule de Zemach a été vue une seule fois, dans un résumé, et mal imprimée (l'exposant y est lu ici) ; une deuxième recherche ne l'a pas retrouvée.

#### `fish.b_F` 🟡

- **À quoi il sert :** Appétit maximal : exposant du poids.
- **Valeur dans l'app :** 0,68 ; plage de l'app : 0,34 à 1,02 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,65 (de la larve à 700 g) ; environ 0,55 dans une mesure plus ancienne (résumé de recherche seulement)
- **Référence :** [FAO, conduite de l'alimentation du tilapia](https://www.fao.org/fishery/docs/CDrom/T583/root/03.pdf) ; [Nawwab 1987, thèse, université de Stirling, prise alimentaire du tilapia du Nil](https://www.storre.stir.ac.uk/handle/1893/31334) ; [Zemach, prise alimentaire et croissance du tilapia du Nil, de la larve à 700 g](https://www.researchgate.net/publication/394520902_Feeding_and_Growth_Parameters_of_the_Tilapia_Oreochromis_Niloticus_in_the_body_weight_range_from_newly_hatched_larvae_about_5_mgrams_to_about_700_grams)
- **Référentiel du projet :** 0,68 ; plage [0,65 ; 0,75] ; littérature, preuve B. Source : R2 M2 — Cuenco (1985)
- **Au minimum (0,34) :** poids final 115 g (−77 %) ; survie 94,6 % ; FCR 2,67 ; O₂ minimum 6 mg/L ; nitrite max 0,168 ; nitrate final 444 ; MES moyennes 406 ; bicarbonate 316 kg ; électricité 24,1 kWh/kg ; eau 27,5 m³ ; marge −1728
- **Au maximum (1,02) :** aucun effet visible
- **Place dans le code :** défini `fish.py:145` ; utilisé `fish.py:463`
- **À savoir :** 0,68 est très proche de 0,65. Voir `fish.a_F`. **Référence à confirmer :** la formule de Zemach a été vue une seule fois, dans un résumé, et mal imprimée (l'exposant y est lu ici) ; une deuxième recherche ne l'a pas retrouvée.

#### `fish.a_F_petit` ✅

- **À quoi il sert :** Appétit maximal du petit poisson : coefficient. De 10,5 à environ 280 g, l'appétit est `a_F_petit` × W^`b_F_petit`. Sous 5 g et au-dessus de 280 g, c'est `a_F` × W^`b_F`. De 5 à 10,5 g, l'app passe peu à peu de l'une à l'autre.
- **Valeur dans l'app :** 0,25 ; 0 = une seule courbe, comme avant
- **Plage publiée :** 0,25 (9,0 % du poids par jour à 10 g, 2,4 % à 200 g), mesuré de 10,5 à 178 g à 27,5 °C
- **Référence :** [Nawwab 1987, thèse, université de Stirling, prise alimentaire du tilapia du Nil](https://www.storre.stir.ac.uk/handle/1893/31334)
- **Place dans le code :** défini et utilisé dans `fish.py`
- **À savoir :** Nawwab n'a rien mesuré sous 10,5 g. D'abord prolongée jusqu'aux alevins, sa courbe donnait 30 % du poids par jour à 0,66 g. Limitée le 1er janvier 2027 ; aucun effet mesuré sur les essais (nurserie toujours à +31 %, voir partie 2.11). Les deux raccords, de 5 à 10,5 g et vers 280 g, sont des choix du projet (`REFERENCES.md` n° 51).

#### `fish.b_F_petit` ✅

- **À quoi il sert :** Appétit maximal du petit poisson : exposant du poids.
- **Valeur dans l'app :** 0,557
- **Plage publiée :** 0,557, soit 1 − 0,443
- **Référence :** [Nawwab 1987, thèse, université de Stirling, prise alimentaire du tilapia du Nil](https://www.storre.stir.ac.uk/handle/1893/31334)
- **Place dans le code :** défini et utilisé dans `fish.py`
- **À savoir :** Va avec `fish.a_F_petit`.

#### `fish.feed_frac` ⚙️

- **À quoi il sert :** Part de la table de ration réellement distribuée ; fixée par le pilote s'il est actif.
- **Valeur dans l'app :** 0,82 ; plage de l'app : 0,75 à 1 (curseur du tableau de bord)
- **Plage publiée :** ration réduite de 20 à 25 % tolérée en biofloc ; au-delà de 20–30 % la croissance baisse
- **Vérifié le 2 janvier 2027** (résumés seulement) : 15 % de moins chez l'alevin et 25 % chez le juvénile sans perte ; un essai de 3 à 30 g trouve 4,3 à 6,1 % du poids par jour. Un autre essai, un jour sans aliment par semaine, perd en croissance. Rien trouvé au-dessus de 150 g. Détails : `REFERENCES.md` n° 53
- **Référence :** [Bambi Langa 2026, ration réduite en biofloc](https://onlinelibrary.wiley.com/doi/full/10.1155/are/6748659)
- **Articles lus :** 2,0 à 1,3 % du poids par jour de 72 à 315 g ; 3 à 2 % de 11 à 33 g ; 12,7 % (0,5–5 g), 6,8 % (5–10 g), 5,95 % (10–20 g) ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Référentiel du projet :** 1 ; plage [0 ; 1,5] ; hypothèse, preuve D. Source : fraction de la ration de table FAO effectivement visee (levier de conduite)
- **Au minimum (0,6) :** poids final 291 g (−42 %) ; survie 95,5 % ; O₂ minimum 5,4 mg/L ; nitrate final 509 ; MES moyennes 192 ; bicarbonate 303 kg ; électricité 9,48 kWh/kg ; marge 556. Avec carbone quotidien : poids final 402 g (−38 %) ; survie 95,7 % ; FCR 1 ; O₂ minimum 4,9 mg/L ; nitrite max 0,421 ; nitrate final 214 ; MES moyennes 445 ; carbone 1881 kg ; bicarbonate 146 kg ; électricité 6,85 kWh/kg ; eau 56,7 m³ ; marge 1157
- **Au maximum (1) :** poids final 690 g (+38 %) ; FCR 1,29 ; O₂ minimum 4,1 mg/L ; nitrite max 0,321 ; nitrate final 589 ; MES moyennes 362 ; bicarbonate 659 kg ; électricité 4,17 kWh/kg ; eau 82,5 m³ ; marge 2869. Avec carbone quotidien : poids final 782 g (+20 %) ; FCR 1,29 ; O₂ minimum 3,9 mg/L ; nitrite max 0,808 ; nitrate final 156 ; MES moyennes 543 ; bicarbonate 304 kg ; électricité 3,83 kWh/kg ; eau 306 m³ ; marge 2576
- **Place dans le code :** défini `fish.py:151` ; utilisé `fish.py:466`, `469`, `engine.py:603`, `727` et 1 autre ligne
- **À savoir :** La valeur 0,82 (−18 %) est dans la zone tolérée.

#### `fish.f_waste` 🟡

- **À quoi il sert :** Part de l'aliment distribué non mangé.
- **Valeur dans l'app :** 0,03 ; plage de l'app : 0,015 à 0,045 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 5 % supposé dans un modèle ; 10 à 30 % dans une revue ; 16 à 20 % en écloserie ; 18 % en cages (résumé de recherche seulement)
- **Référence :** [Rejets d'un élevage en cages](https://www.researchgate.net/publication/369392575_Modeling_of_waste_outputs_in_the_aquatic_environment_from_a_commercial_cage_farm_under_neotropical_climate_conditions) ; [Bilan d'azote et de phosphore d'une écloserie de tilapia](https://www.researchgate.net/publication/340266836_Nitrogen_and_Phosphorus_budget_for_Nile_tilapia_hatchery_Egyptian_Journal_for_Aquaculture)
- **Référentiel du projet :** 0,03 fraction ; plage [0,01 ; 0,05] fraction ; littérature, preuve B. Source : R2 M2 — Timmons & Ebeling (2010)
- **Au minimum (0,015) :** poids final 504 g (+1,2 %)
- **Au maximum (0,045) :** poids final 492 g (−1,3 %)
- **Place dans le code :** défini `fish.py:152` ; utilisé `fish.py:509`
- **À savoir :** 3 % suppose un nourrissage bien suivi en bac. Les mesures publiées en cage et en écloserie sont plus hautes. Si vous voyez des granulés restants, augmentez cette valeur.

#### `fish.f_waste_dens` ⬜

- **À quoi il sert :** Gaspillage supplémentaire à forte densité.
- **Valeur dans l'app :** 0,03 ; plage de l'app : 0,015 à 0,045 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet. Valeur du projet.
- **Au minimum (0,015) :** aucun effet visible
- **Au maximum (0,045) :** aucun effet visible
- **Place dans le code :** défini `fish.py:153` ; utilisé `fish.py:509`

#### `fish.DENS_50` 🟡

- **À quoi il sert :** Densité qui réduit l'appétit de moitié (kg/m³).
- **Valeur dans l'app :** 35 ; plage de l'app : 17,5 à 52,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** biomasse finale maximale observée 13 à 37 kg/m³ en biofloc, jusqu'à 45 selon une revue
- **Référence :** [Dénitrification dans des bassins de décantation tropicaux](https://pmc.ncbi.nlm.nih.gov/articles/PMC3433476/)
- **Articles lus :** 12,9 kg/m³ en nurserie, 15,3 en grossissement et jusqu'à 46,4 kg/m³ atteints ; à 200 poissons/m³ le poids final baisse ([article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x))
- **Livre, thèses et article lus :** 10 à 50 kg/m³ de tilapia en étang biofloc ; environ 20 dans une ferme (article 17)
- **Référentiel du projet :** 16,7 kg/m3 ; plage [10 ; 25] kg/m3 ; hypothèse, preuve C. Source : ARS Stuttgart 2018 (Green et al.) : 155 g a 100 poissons/m2 ~ 20 kg/m3, 81 g a 300/m2 ~ 32 kg/m3
- **Au minimum (17,5) :** poids final 426 g (−15 %) ; FCR 1,34 ; O₂ minimum 4,9 mg/L ; nitrate final 630 ; MES moyennes 303 ; électricité 6,46 kWh/kg ; eau 29,7 m³ ; marge 1105
- **Au maximum (52,5) :** poids final 502 g (+0,66 %)
- **Place dans le code :** défini `fish.py:154` ; utilisé `fish.py:449`, `advisor.py:241`
- **À savoir :** Aucun article ne donne « appétit réduit de moitié à 35 kg/m³ » : ordre de grandeur seulement.

#### `fish.DENS_n` 🟡

- **À quoi il sert :** Forme de l'effet de la densité.
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** biomasse finale maximale observée 13 à 37 kg/m³ en biofloc, jusqu'à 45 selon une revue
- **Référence :** [Dénitrification dans des bassins de décantation tropicaux](https://pmc.ncbi.nlm.nih.gov/articles/PMC3433476/)
- **Référentiel du projet :** 2 ; plage [1 ; 3] ; hypothèse, preuve C. Source : forme de Hill (hypothese de lissage)
- **Au minimum (1) :** poids final 482 g (−3,3 %) ; MES moyennes 260 ; marge 1877
- **Au maximum (3) :** poids final 502 g (+0,63 %)
- **Place dans le code :** défini `fish.py:155` ; utilisé `fish.py:449`, `advisor.py:241`
- **À savoir :** Aucun article ne donne « appétit réduit de moitié à 35 kg/m³ » : ordre de grandeur seulement.

#### `fish.T_min` ✅

- **À quoi il sert :** Température sous laquelle l'appétit s'arrête (°C).
- **Valeur dans l'app :** 16 ; plage de l'app : 11 à 21 (exploratoire ±5 °C (non validée))
- **Plage publiée :** l'appétit s'arrête entre 10 et 20 °C selon les études ; mort vers 10–12 °C
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia) ; [Production d'hiver du tilapia du Nil](https://www.researchgate.net/publication/346918324_Improving_winter_production_of_Nile_tilapia_What_can_be_done)
- **Référentiel du projet :** 16 °C ; plage [14 ; 17] °C ; littérature, preuve B. Source : R2 M1 — Cuenco (1985)
- **Au minimum (11) :** aucun effet visible
- **Au maximum (21) :** aucun effet visible
- **Place dans le code :** défini `fish.py:182` ; utilisé `fish.py:395`, `398`, `675`, `676`

#### `fish.T_opt` ✅

- **À quoi il sert :** Température optimale du tilapia (°C).
- **Valeur dans l'app :** 28,5 ; plage de l'app : 23,5 à 33,5 (exploratoire ±5 °C (non validée))
- **Plage publiée :** 26 à 32 °C, pic vers 30 °C
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Articles lus :** 26 à 30 °C ([article 1](https://doi.org/10.1590/0001-3765202620250607))
- **Référentiel du projet :** 28,5 °C ; plage [27 ; 30] °C ; littérature, preuve B. Source : R2 M1 — Cuenco (1985)
- **Au minimum (23,5) :** poids final 462 g (−7,2 %) ; FCR 1,24 ; MES moyennes 283 ; électricité 5,96 kWh/kg ; marge 1638
- **Au maximum (33,5) :** poids final 460 g (−7,7 %) ; FCR 1,24 ; MES moyennes 285 ; électricité 5,99 kWh/kg ; marge 1614
- **Place dans le code :** défini `fish.py:183` ; utilisé `fish.py:397`, `398`, `401`
- **À savoir :** 28,5 est dans la plage, un peu sous le pic de 30 °C.

#### `fish.T_max` 🟡

- **À quoi il sert :** Température maximale du tilapia (°C).
- **Valeur dans l'app :** 38 ; plage de l'app : 33 à 43 (exploratoire ±5 °C (non validée))
- **Plage publiée :** stress au-delà de 36 °C ; mort vers 42 °C ; croissance déjà réduite à 34 °C
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Référentiel du projet :** 38 °C ; plage [37 ; 39] °C ; littérature, preuve B. Source : R2 M1 — Cuenco (1985)
- **Au minimum (33) :** aucun effet visible
- **Au maximum (43) :** aucun effet visible
- **Place dans le code :** défini `fish.py:184` ; utilisé `fish.py:395`, `401`, `673`, `674`

#### `fish.b_T` 🟡

- **À quoi il sert :** Forme de la courbe de température (côté froid).
- **Valeur dans l'app :** 4 ; plage de l'app : 2 à 6 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** l’appétit s’arrête à 18,5 °C ; meilleure croissance de 25 à 30 °C (résumé de recherche seulement)
- **Référence :** [Azaza et Dhraief 2020, température et appétit du tilapia du Nil](https://www.researchgate.net/publication/343009134_Modeling_the_Effects_of_Water_Temperature_on_Growth_Rates_Gastric_Evacuation_and_the_Return_of_Appetite_in_Juvenile_Nile_Tilapia_Oreochromis_niloticus_L)
- **Référentiel du projet :** 4 ; plage [2 ; 6] ; littérature, preuve D. Source : R2 M1 — Cuenco (1985)
- **Au minimum (2) :** aucun effet visible
- **Au maximum (6) :** aucun effet visible
- **Place dans le code :** défini `fish.py:185` ; utilisé `fish.py:399`
- **À savoir :** L'étude donne des points de la courbe, pas ce nombre. L'app arrête l'appétit à 16 °C.

#### `fish.b_T_high` 🟡

- **À quoi il sert :** Forme de la courbe de température (côté chaud).
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** pas de nombre publié. Croissance à 32 °C égale ou meilleure qu'à 28 °C, plus basse à 34 °C et au-delà
- **Référence :** [Likongwe et al. 1996](https://ecowin.org/pdf/documents/Likongwe%201996%20effect%20of%20water%20temperature%20and%20salinity%20of%20tilapia%20growth.pdf) ; [Workagegn, 24 à 34 °C](https://thefishsite.com/articles/evaluation-of-growth-performance-feed-utilization-efficiency-and-survival-rate-of-juvenile-nile-tilapia-reared-at-different-water-temperature) ; [Wageningen 2023](https://edepot.wur.nl/634101)
- **Référentiel consolidé :** 4 ; plage [2 ; 6], preuve D. Source : Cuenco 1985, même exposant des deux côtés (éq. 1.4). Écarté : il donnait 69 % d'appétit à 32 °C, contraire aux trois essais
- **Place dans le code :** défini `fish.py:186` ; utilisé `fish.py:402`
- **À savoir :** valeur calée, pas publiée : 99 % d'appétit à 30 °C, 91 % à 32 °C, 75 % à 34 °C. Essais faits sur des poissons de moins de 140 g. Sans effet sous 28,5 °C.

#### `fish.ration_ft_on` ⚙️

- **À quoi il sert :** La ration suit la température.
- **Valeur dans l'app :** off
- **Si on le met sur on :** poids final 495 g (−0,69 %)
- **Place dans le code :** défini `fish.py:187` ; utilisé `fish.py:471`

#### `fish.ration_appetit_on` ⚙️

- **À quoi il sert :** On arrête de nourrir quand les poissons ne mangent plus.
- **Valeur dans l'app :** off
- **Si on le met sur on :** aucun effet visible
- **Place dans le code :** défini `fish.py:190` ; utilisé `fish.py:524`

#### `fish.DO_crit` ✅

- **À quoi il sert :** O2 en dessous duquel le poisson cesse de manger et souffre (mg/L).
- **Valeur dans l'app :** 1,2 ; plage de l'app : 0,6 à 1,8 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,7 à 1,6 mg/L : gêne forte puis mort
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/)
- **Référentiel du projet :** 1,2 mg O2/L ; plage [1 ; 1,5] mg O2/L ; littérature, preuve A. Source : R2 M1 — Timmons & Ebeling (2010) ; seuil critique de f_DO
- **Au minimum (0,6) :** aucun effet visible
- **Au maximum (1,8) :** aucun effet visible
- **Place dans le code :** défini `fish.py:219` ; utilisé `fish.py:387`, `389`, `390`, `516` et 6 autres lignes

#### `fish.DO_ref` ✅

- **À quoi il sert :** O2 au-dessus duquel l'appétit est complet (mg/L).
- **Valeur dans l'app :** 5 ; plage de l'app : 2,5 à 7,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 3 mg/L (60–100 g) à 5,5 mg/L (200–270 g) ; > 5 conseillé
- **Référence :** [Tran-Duy, appétit et O₂ (Wageningen)](https://research.wur.nl/en/publications/feed-intake-growth-and-metabolism-of-nile-tilapia-oreochromis-nil/) ; [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/)
- **Référentiel du projet :** 5 mg O2/L ; plage [4,5 ; 6] mg O2/L ; littérature, preuve B. Source : R2 M1 — Cuenco (1985) ; f_DO = 1 à DO_ref
- **Au minimum (2,5) :** aucun effet visible
- **Au maximum (7,5) :** poids final 492 g (−1,3 %)
- **Place dans le code :** défini `fish.py:220` ; utilisé `fish.py:390`
- **À savoir :** L'app met 5 à tous les poids. Les petits poissons ont besoin de moins, les gros d'un peu plus.

#### `fish.K_DO` 🟡

- **À quoi il sert :** Forme de l'effet de l'O2 sur l'appétit.
- **Valeur dans l'app :** 2,5 ; plage de l'app : 1,25 à 3,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** l’appétit ne monte plus au-dessus de 3 mg/L sous 100 g, et de 5,5 mg/L au-dessus de 200 g (résumé de recherche seulement)
- **Référence :** [Oxygène et prise alimentaire du tilapia du Nil, 2012](https://open-science.unesco.org/records/qf7tk-2r933)
- **Référentiel du projet :** 2,5 mg O2/L ; plage [2 ; 3] mg O2/L ; littérature, preuve B. Source : R2 M1 — Cuenco (1985)
- **Au minimum (1,25) :** aucun effet visible
- **Au maximum (3,75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:221` ; utilisé `fish.py:389`, `390`
- **À savoir :** L'étude donne le niveau où l'appétit est complet, pas `K_DO` lui-même : pas comparable directement. Elle montre que le gros poisson a besoin de plus d'oxygène pour bien manger ; l'app ne fait pas cette différence.

#### `fish.K_I_UIA` ✅

- **À quoi il sert :** Inhibition de l'appétit par l'ammoniac libre (mg N/L).
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** aucun effet à 0,068 ; croissance réduite à 0,144 mg N/L
- **Référence :** [El-Shafai et al. 2004, NH₃ chronique](https://ui.adsabs.harvard.edu/abs/2004Aquac.232..117E/abstract)
- **Référentiel du projet :** 0,1 mg N/L ; plage [0,05 ; 0,25] mg N/L ; littérature, preuve D. Source : R2 M1 — Hargreaves (2006) ; Benli (2008) ; inhibition de l'ingestion
- **Au minimum (0,05) :** aucun effet visible
- **Au maximum (0,15) :** aucun effet visible
- **Place dans le code :** défini `fish.py:222` ; utilisé `fish.py:435`
- **À savoir :** Attention : l'étude montre une perte de croissance, pas une baisse nette de l'appétit.

#### `fish.K_I_NO2` ✅

- **À quoi il sert :** Nitrite qui réduit l'appétit de moitié, en eau douce sans sel (mg N/L).
- **Valeur dans l'app :** 8 ; plage de l'app : 4 à 12 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h : 8 mg N/L (91 g), 81 (4 g) ; 16 dans un autre essai
- **Référence :** [Atwood et al. 2001, nitrite, taille et chlorure](https://www.researchgate.net/publication/232847781_Toxicity_of_Nitrite_to_Nile_Tilapia_Effect_of_Fish_Size_and_Environmental_Chloride) ; [SRAC 462, nitrite en étang](http://agrilife.org/fisheries/files/2013/09/SRAC-Publication-No.-0462-%E2%80%93-Nitrite-in-Fish-Ponds.pdf)
- **Au minimum (4) :** aucun effet visible
- **Au maximum (12) :** aucun effet visible
- **Place dans le code :** défini `fish.py:223` ; utilisé `fish.py:436`

#### `fish.K_CL_NO2` 🟡

- **À quoi il sert :** Chlorure qui double la tolérance au nitrite (mg/L).
- **Valeur dans l'app :** 50 ; plage de l'app : 25 à 75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** environ 25 mg/L, calculé pour ce document : la dose mortelle de nitrite passe de 28,2 à 44,7 mg/L quand le chlorure passe de 35 à 70 mg/L (résumé de recherche seulement)
- **Référence :** [Nitrite et chlorure, poisson d'eau douce, Springer](https://link.springer.com/doi/10.1007/s10695-005-5744-2)
- **Au minimum (25) :** aucun effet visible
- **Au maximum (75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:224` ; utilisé `fish.py:416`
- **À savoir :** Espèce non confirmée. Le référentiel consolidé donne κ_Cl = 0,085 L/mg [0,05 ; 0,12], soit 12 mg/L [8 ; 20]. Avec 50, l'app protège moins par le sel.

#### `fish.cl_from_sal_frac` ⚙️

- **À quoi il sert :** Part du chlorure dans la salinité, si le chlorure n'est pas donné.
- **Valeur dans l'app :** 0,55 ; plage de l'app : 0,275 à 0,825 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** composition de l'eau de mer : environ 19,35 g de chlorure pour 35,2 g de sels, soit 0,55. Pour du sel de cuisine pur, ce serait 0,61 (35,45 / 58,44)
- **Au minimum (0,275) :** aucun effet visible
- **Au maximum (0,825) :** aucun effet visible
- **Place dans le code :** défini `fish.py:225` ; utilisé `fish.py:415`

#### `fish.K_I_H2S` ✅

- **À quoi il sert :** H₂S libre qui réduit l'appétit de moitié (mg S/L).
- **Valeur dans l'app :** 0,04 ; plage de l'app : 0,02 à 0,06 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h : 0,02 à 0,05 mg/L (poissons d'eau douce) ; tilapia ≈ 0,4 mg/L en 2 h
- **Référence :** [H₂S en aquaculture, Global Seafood Alliance](https://www.globalseafood.org/advocate/hydrogen-sulfide-toxic-but-manageable/) ; [H₂S, tilapia et milkfish, Philippines](https://link.springer.com/article/10.1023/A:1003420312764)
- **Au minimum (0,02) :** aucun effet visible
- **Au maximum (0,06) :** aucun effet visible
- **Place dans le code :** défini `fish.py:226` ; utilisé `fish.py:438`

#### `fish.TSS_gill_crit` ✅

- **À quoi il sert :** MES au-delà desquelles les branchies sont gênées et l'appétit baisse (mg/L).
- **Valeur dans l'app :** 500 (avant : 600)
- **Plage publiée :** conseillé 200–500 mg/L ; risque pour les branchies dès 220–250 selon Hargreaves cité par une revue ; bons résultats jusqu'à 600 chez l'alevin
- **Référence :** [Hargreaves 2013, SRAC 4503 (biofloc)](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf) ; [Revue « Water quality in biofloc technology »](https://www.scribd.com/document/789084162/Water-quality-in-biofloc-technology-BFT-an-applied-review-for-an-evolving-aquaculture) ; [Alevins de tilapia en biofloc, solides et densité (2025)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12560881/)
- **Articles lus :** 356 à 468 mg/L et 409 à 473 mg/L dans deux essais ; 249 à 650 en nurserie (600 voulu au plus) ; revues : 240 à 350, ou souvent moins de 500 ([article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 15](https://doi.org/10.3390/ani14101489) ; [article 16](https://doi.org/10.1155/2024/7496572))
- **Livre, thèses et article lus :** objectif 200 à 500 mg/L (sandre) ([article 19](https://dumas.ccsd.cnrs.fr/dumas-05899695))
- **Référentiel du projet (`TSS_app_seuil`) :** 500 g MS/m3 ; plage [200 ; 1200] g MS/m3 ; littérature, preuve B. Source : seuil de gêne branchiale réduisant l'ingestion (Gaona 2017 / Schveitzer 2013) — aucune pénalité sous ce seuil
- **Au minimum (300) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Au maximum (900) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Essai à 250 :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : poids final 561 g (−14 %) ; FCR 1,17 ; O₂ minimum 4,7 mg/L ; nitrate final 155 ; carbone 2298 kg ; électricité 5,02 kWh/kg ; marge 1715
- **Place dans le code :** défini `fish.py:227` ; utilisé `fish.py:444`, `445`
- **À savoir :** Avant : 600. 500 est le haut de la plage.

#### `fish.TSS_gill_scale` ⬜

- **À quoi il sert :** Vitesse de la perte d'appétit au-delà de TSS_gill_crit.
- **Valeur dans l'app :** 500 ; plage de l'app : 250 à 750 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet (`K_I_TSS_app`) :** 400 g MS/m3 ; plage [100 ; 1500] g MS/m3 ; hypothèse, preuve D. Source : demi-saturation de l'inhibition d'appétit au-dessus de TSS_app_seuil
- **Au minimum (250) :** aucun effet visible
- **Au maximum (750) :** aucun effet visible
- **Place dans le code :** défini `fish.py:228` ; utilisé `fish.py:444`, `445`
- **À savoir :** classé à tort hors plage : la plage citée était une quantité de MES, pas une pente. Une étude signale moins d'appétit au-dessus de 700 mg/L ([Turk. J. Fish. Aquat. Sci. 22](https://www.trjfas.org/pdf.php?id=14868)).

#### `fish.n_hill_tox` ⬜

- **À quoi il sert :** Forme des effets toxiques.
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel consolidé :** 2 ; plage [1,5 ; 4], preuve D (exposants n_U et n_N, tableau 8.2 ; éq. 1.6)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `fish.py:229` ; utilisé `fish.py:435`, `437`, `438`, `444`

#### `fish.discrete_meals_on` ⚙️

- **À quoi il sert :** Repas à heures fixes, avec un estomac qui se vide.
- **Valeur dans l'app :** on
- **Si on le met sur off :** poids final 532 g (+6,8 %) ; FCR 1,12 ; O₂ minimum 5,6 mg/L ; électricité 5,14 kWh/kg ; marge 2548
- **Place dans le code :** défini `fish.py:264` ; utilisé `fish.py:512`

#### `fish.meals_per_day` ✅

- **À quoi il sert :** Nombre de repas par jour.
- **Valeur dans l'app :** 0 (selon le poids : 6 repas sous 2 g, 5 de 2 à 30 g, 4 de 30 à 175 g, 3 au-delà) ; 2 à 6 impose un nombre fixe
- **Plage publiée :** 6 repas jusqu'à 1 g, 5 de 2 à 15 g, 4 de 30 à 100 g, 3 de 175 à 400 g ; autres tables de la FAO : 8 à 1 repas
- **Référence :** [FAO, table 26b, Orachunwong et al. 2001](https://www.fao.org/fileadmin/user_upload/affris/img/Niletilapia_table/table_26.pdf)
- **À savoir :** entre deux lignes de la table, on garde le nombre de la plus petite. Les études ne sont pas d'accord : Nawwab 1987 retient 2 repas (`REFERENCES.md` n° 49). Effet sur le poids pas encore mesuré.
- **Place dans le code :** défini `fish.py:265` ; utilisé `fish.py:364`, `365`, `513`, `514`

#### `fish.meal_hours` ⚙️

- **À quoi il sert :** Heures des repas.
- **Valeur dans l'app :** () (vide : horaires automatiques selon le nombre de repas)
- **Plage publiée :** aucune heure publiée ; choix du projet
- **Effet :** déplace les baisses d'oxygène dans la journée ; une liste de 2 à 6 heures remplace l'horaire automatique
- **Place dans le code :** défini `fish.py:266` ; utilisé `fish.py:513`, `514`

#### `fish.meal_dur_h` 🟡

- **À quoi il sert :** Durée d'un repas (h).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 35 min avec 4 repas par jour ; 70 min avec 2 repas (résumé de recherche seulement)
- **Référence :** [Fréquence des repas du tilapia du Nil, mémoire NMBU](https://nmbu.brage.unit.no/nmbu-xmlui/handle/11250/227029)
- **Livre, thèses et article lus :** moins de 1 h par repas, 2 repas par jour ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:267` ; utilisé `fish.py:515`
- **À savoir :** L'app utilise 30 min. Satiété atteinte en 10 à 15 min chez [Nawwab 1987, thèse](https://www.storre.stir.ac.uk/handle/1893/31334) (passages lus), poissons d'environ 31 g. Ce n'est pas la même chose : ici, c'est le temps pour distribuer la ration, et il ne change pas la quantité du jour.

#### `fish.k_gut_d` ✅

- **À quoi il sert :** Vitesse de vidange de l'intestin (1/j).
- **Valeur dans l'app :** 4 ; plage de l'app : 2 à 6 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 80 % vidé en 6 à 9 h (soit 4,3 à 6,4/j) ; vidange complète en 7 h à 28 °C ; 50 % en 5,8 h, 75 % en 9,3 h et 90 % en 11,7 h, interpolé ici à 28 °C entre 20 et 35 °C, poissons de 27 g, [Nawwab 1987, thèse](https://www.storre.stir.ac.uk/handle/1893/31334) (passages lus)
- **Référence :** [Vidange de l'estomac et retour de l'appétit](https://www.researchgate.net/publication/44843221_Effect_of_feeding_frequency_on_gastric_evacuation_and_the_return_of_appetite_in_tilapia_Oreochromis_niloticus_L)
- **Au minimum (2) :** poids final 522 g (+4,8 %) ; O₂ minimum 4,9 mg/L ; électricité 5,26 kWh/kg ; marge 2413
- **Au maximum (6) :** poids final 462 g (−7,3 %) ; FCR 1,23 ; O₂ minimum 4,4 mg/L ; électricité 6 kWh/kg ; marge 1651
- **Place dans le code :** défini `fish.py:268` ; utilisé `fish.py:510`
- **À savoir :** L'app vide 50 % en 4,2 h, 75 % en 8,3 h et 90 % en 13,8 h à 28 °C, à tous les poids et pour toutes les tailles de repas. Chez Nawwab, la durée monte avec le poids (puissance 0,28) et avec la taille du repas (puissance 0,48).

#### `fish.q10_gut` ✅

- **À quoi il sert :** Effet de la température sur la digestion (Q10).
- **Valeur dans l'app :** 1,9 ; plage de l'app : 0,95 à 2,85 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,7 (résumé de recherche seulement) ; 1,95 de 20 à 35 °C, [Nawwab 1987, thèse](https://www.storre.stir.ac.uk/handle/1893/31334) (passages lus)
- **Référence :** [Vidange de l'estomac d'un poisson plat, qui cite 1,7 pour le tilapia du Nil](https://www.maxapress.com/article/doi/10.1155/2024/1803613)
- **Au minimum (0,95) :** aucun effet visible
- **Au maximum (2,85) :** aucun effet visible
- **Place dans le code :** défini `fish.py:269` ; utilisé `fish.py:510`
- **À savoir :** L'équation 2.6 du référentiel consolidé (e^0,062T) donne 1,86.

#### `fish.t_ref_gut` 📐

- **À quoi il sert :** Température de référence de la digestion (°C).
- **Valeur dans l'app :** 28 ; plage de l'app : 23 à 33 (exploratoire ±5 °C (non validée))
- **Au minimum (23) :** poids final 471 g (−5,5 %) ; FCR 1,21 ; électricité 5,88 kWh/kg ; marge 1762
- **Au maximum (33) :** poids final 513 g (+3 %) ; marge 2291
- **Place dans le code :** défini `fish.py:270` ; utilisé `fish.py:510`

#### `fish.R_stom_max` ⬜

- **À quoi il sert :** Plafond de remplissage de l'estomac (g d'aliment/g de poisson), pas la capacité mesurée.
- **Valeur dans l'app :** 0,06 ; plage de l'app : 0,03 à 0,09 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** aucune pour ce plafond
- **Comparaison seulement :** [Nawwab 1987, thèse, université de Stirling, prise alimentaire du tilapia du Nil](https://www.storre.stir.ac.uk/handle/1893/31334)
- **Référentiel du projet :** 0,2 g MS/g/j ; plage [0,15 ; 0,25] g MS/g/j ; littérature, preuve B. Source : R2 M2 — Jobling (1995) ; capacité stomacale journalière
- **Au minimum (0,03) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,09) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:281` ; utilisé `fish.py:523`, `569`
- **À savoir :** plafond de sécurité du calcul, pas une valeur de Nawwab. À ne pas confondre avec le plus gros repas mesuré par Nawwab : 0,0127 à 200 g et 0,0196 à 10 g (aliment sec, après 48 h de jeûne ; 72 à 83 % de l'estomac rempli) (passages lus). Avec 0,02, l'essai de nurserie (0,66 g au départ) finit 53 % trop bas ; les six autres essais, à partir de 10 g, ne changent pas entre 0,02 et 0,06. Aucune mesure publiée sous 10 g.

#### `fish.feed_plan_on` ⚙️

- **À quoi il sert :** Ration et protéines suivent la table selon le poids.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 1 ; littérature, preuve B. Source : FAO AFFRIS Nile tilapia Table 25 / 26b (Orachunwong 2001) — 1 = ration selon le poids (30 -> 1,5 %/j) et proteine par stade ; 0 = ration constante (historique)
- **Si on le met sur off :** poids final 519 g (+4,1 %) ; survie 95,3 % ; FCR 1,26 ; O₂ minimum 3,8 mg/L ; nitrite max 0,639 ; nitrate final 396 ; MES moyennes 287 ; eau 93,4 m³ ; marge 1873
- **Place dans le code :** défini `fish.py:308` ; utilisé `fish.py:465`

#### `fish.ration_const` ⚙️

- **À quoi il sert :** Ration fixe si feed_plan_on = off (g/g de poisson/j).
- **Valeur dans l'app :** 0,03 ; plage de l'app : 0,015 à 0,045 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 3–5 %/j à 30 g ; 1,5–2 % au-delà de 250 g
- **Référence :** [FAO, conduite de l'alimentation du tilapia](https://www.fao.org/fishery/docs/CDrom/T583/root/03.pdf)
- **Articles lus :** 2,0 à 1,3 % du poids par jour de 72 à 315 g ; 3 à 2 % de 11 à 33 g ; 12,7 % (0,5–5 g), 6,8 % (5–10 g), 5,95 % (10–20 g) ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Au minimum (0,015) :** aucun effet visible
- **Au maximum (0,045) :** aucun effet visible
- **Place dans le code :** défini `fish.py:309` ; utilisé `fish.py:469`

#### `fish.cp_const` ⚙️

- **À quoi il sert :** Protéines fixes si feed_plan_on = off.
- **Valeur dans l'app :** 0,31 ; plage de l'app : 0,155 à 0,465 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 35 % (20–40 g) ; 25–32 % en grossissement
- **Référence :** [Besoin en protéines selon le poids](https://www.sciencedirect.com/science/article/abs/pii/S0044848609008849)
- **Articles lus :** 40 puis 32 % (72–315 g) ; 30 % (12–260 g) ; 45 % puis 36 % (0,7–19 g) ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Au minimum (0,155) :** aucun effet visible
- **Au maximum (0,465) :** aucun effet visible
- **Place dans le code :** défini `fish.py:310` ; utilisé `fish.py:470`

#### `fish.cp_scale` ⚙️

- **À quoi il sert :** Multiplie les protéines de la table (1 = table).
- **Valeur dans l'app :** 1 ; plage de l'app : 0,85 à 1,15 (curseur du tableau de bord)
- **Plage publiée :** 35 % (20–40 g) ; 25–32 % en grossissement
- **Référence :** [Besoin en protéines selon le poids](https://www.sciencedirect.com/science/article/abs/pii/S0044848609008849)
- **Articles lus :** 40 puis 32 % (72–315 g) ; 30 % (12–260 g) ; 45 % puis 36 % (0,7–19 g) ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Au minimum (0,85) :** poids final 388 g (−22 %) ; FCR 1,33 ; nitrate final 563 ; bicarbonate 351 kg ; électricité 7,11 kWh/kg ; marge 977
- **Au maximum (1,15) :** poids final 595 g (+19 %) ; FCR 1,08 ; nitrate final 941 ; MES moyennes 262 ; bicarbonate 609 kg ; électricité 4,66 kWh/kg ; marge 3085
- **Place dans le code :** défini `fish.py:311` ; utilisé `fish.py:383`, `467`, `470`
