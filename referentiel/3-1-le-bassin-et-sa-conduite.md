### 3.1 Le bassin et sa conduite

Ce que vous choisissez ou mesurez chez vous.

#### `racine.duration_d` ⚙️

- **À quoi il sert :** Durée du cycle simulé (jours).
- **Valeur dans l'app :** 180 ; plage de l'app : 90 à 270 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** essais de 24 semaines ; 5 à 8 mois pour 400–500 g
- **Si on raccourcit :** poissons plus petits, moins d'aliment, FCR meilleur
- **Si on allonge :** poissons plus gros, mais FCR moins bon, plus de MES et de nitrate
- **Place dans le code :** défini `scenario.py:97` ; utilisé `engine.py:333`, `348`, `349`, `350` et 2 autres lignes

#### `racine.dt_max_min` ⚙️

- **À quoi il sert :** Pas de calcul maximal (min) ; plus petit = plus précis et plus lent.
- **Valeur dans l'app :** 15 ; plage de l'app : 7,5 à 22,5 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** réglage du calcul (pas de temps) : aucune référence scientifique nécessaire
- **Si on diminue :** calcul plus précis et plus lent
- **Si on augmente :** calcul plus rapide, moins précis. Aucun sens biologique
- **Place dans le code :** défini `scenario.py:98` ; utilisé `engine.py:333`, `346`

#### `racine.record_min` ⚙️

- **À quoi il sert :** Intervalle d'enregistrement des résultats (min).
- **Valeur dans l'app :** 60 ; plage de l'app : 30 à 90 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** réglage du calcul (enregistrement) : aucune référence scientifique nécessaire
- **Si on diminue ou augmente :** courbes plus ou moins détaillées ; aucun effet sur le calcul
- **Place dans le code :** défini `scenario.py:99` ; utilisé `engine.py:333`, `347`, `350`

#### `racine.volume_m3` ⚙️

- **À quoi il sert :** Volume d'eau du bassin (m³).
- **Valeur dans l'app :** 100 ; plage de l'app : 50 à 150 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (50) :** poids final 417 g (−16 %) ; FCR 1,35 ; O₂ minimum 3,8 mg/L ; nitrite max 0,416 ; nitrate final 555 ; MES moyennes 388 ; bicarbonate 423 kg ; électricité 3,64 kWh/kg ; eau 63,9 m³ ; marge 1699
- **Au maximum (150) :** poids final 504 g (+1,1 %) ; O₂ minimum 5,2 mg/L ; nitrate final 530 ; MES moyennes 202 ; électricité 8,14 kWh/kg ; marge 1429
- **Place dans le code :** défini `scenario.py:100` ; utilisé `engine.py:333`, `401`, `424`, `466` et 41 autres lignes

#### `racine.depth_m` ⚙️

- **À quoi il sert :** Profondeur d'eau (m).
- **Valeur dans l'app :** 1,2 ; plage de l'app : 0,6 à 1,8 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,6) :** poids final 513 g (+2,9 %) ; MES moyennes 209 ; marge 2250
- **Au maximum (1,8) :** poids final 488 g (−2,2 %) ; MES moyennes 266 ; marge 1987
- **Place dans le code :** défini `scenario.py:101` ; utilisé `engine.py:333`, `410`, `442`

#### `racine.t_c` ⚙️

- **À quoi il sert :** Température de l'eau (°C).
- **Valeur dans l'app :** 28 ; plage de l'app : 23 à 32 (curseur du tableau de bord)
- **Plage publiée :** 26 à 32 °C, pic vers 30 °C
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Au minimum (23) :** poids final 362 g (−27 %) ; FCR 1,38 ; O₂ minimum 5,3 mg/L ; NH₃ max 0,0268 ; nitrate final 603 ; MES moyennes 361 ; bicarbonate 418 kg ; électricité 7,6 kWh/kg ; marge 621
- **Au maximum (32) :** poids final 413 g (−17 %) ; FCR 1,33 ; NH₃ max 0,0429 ; nitrate final 681 ; MES moyennes 343 ; électricité 6,71 kWh/kg ; marge 1049
- **Place dans le code :** défini `scenario.py:102` ; utilisé `engine.py:339`, `341`, `411`, `439`

#### `racine.t_min_c` ⚙️

- **À quoi il sert :** Température minimale admise par l'app (°C). C'est une borne de saisie, pas l'optimum du poisson.
- **Valeur dans l'app :** 23 ; plage de l'app : 18 à 28 (exploratoire ±5 °C (non validée))
- **Plage publiée :** croissance réduite sous 21–22 °C et à 34 °C
- **Référence :** [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Au minimum (18) :** aucun effet visible
- **Au maximum (28) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:103` ; utilisé `engine.py:337`, `338`, `339`, `341` et 2 autres lignes
- **À savoir :** Bornes de sécurité de l'app, gardées à votre demande.

#### `racine.t_max_c` ⚙️

- **À quoi il sert :** Température maximale admise par le scénario (°C).
- **Valeur dans l'app :** 32 ; plage de l'app : 27 à 37 (exploratoire ±5 °C (non validée))
- **Plage publiée :** croissance réduite sous 21–22 °C et à 34 °C
- **Référence :** [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Au minimum (27) :** valeur refusée par l'app (température du bassin hors bornes)
- **Au maximum (37) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:104` ; utilisé `engine.py:337`, `338`, `339`, `341` et 2 autres lignes
- **À savoir :** Bornes de sécurité de l'app, gardées à votre demande.

#### `racine.par_max` ⚙️

- **À quoi il sert :** Lumière maximale pour les algues (PAR, W/m²).
- **Valeur dans l'app :** 150 ; plage de l'app : 75 à 225 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (75) :** poids final 492 g (−1,4 %)
- **Au maximum (225) :** poids final 509 g (+2,1 %)
- **Place dans le code :** défini `scenario.py:105` ; utilisé `engine.py:452`
- **À savoir :** Climat du site.

#### `racine.solar_max` ⚙️

- **À quoi il sert :** Ensoleillement maximal (W/m²).
- **Valeur dans l'app :** 650 ; plage de l'app : 325 à 975 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (325) :** aucun effet visible
- **Au maximum (975) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:106` ; utilisé `engine.py:453`
- **À savoir :** Climat du site.

#### `racine.sunrise_h` ⚙️

- **À quoi il sert :** Heure du lever du jour.
- **Valeur dans l'app :** 6 ; plage de l'app : 3 à 9 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (3) :** aucun effet visible
- **Au maximum (9) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:107` ; utilisé `engine.py:335`, `336`, `441`
- **À savoir :** Climat du site.

#### `racine.day_length_h` ⚙️

- **À quoi il sert :** Durée du jour (h).
- **Valeur dans l'app :** 12 ; plage de l'app : 6 à 18 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (6) :** poids final 490 g (−1,6 %)
- **Au maximum (18) :** poids final 530 g (+6,4 %) ; MES moyennes 276 ; électricité 5,22 kWh/kg ; marge 2402
- **Place dans le code :** défini `scenario.py:108` ; utilisé `engine.py:335`, `336`, `450`, `451`
- **À savoir :** Climat du site.

#### `racine.n_fish` ⚙️

- **À quoi il sert :** Nombre de poissons mis dans le bassin.
- **Valeur dans l'app :** 5600 ; plage de l'app : 4200 à 7000 (étude de sensibilité)
- **Plage publiée :** optimum économique 33 poissons/m³ ; 52/m³ sans renouvellement
- **Référence :** [Dénitrification dans des bassins de décantation tropicaux](https://pmc.ncbi.nlm.nih.gov/articles/PMC3433476/)
- **Articles lus :** 50 poissons/m³ en grossissement ; 50 à 200 testés jusqu'à 250 g ; 200 à 800 en nurserie ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Au minimum (4200) :** poids final 503 g (+0,95 %) ; O₂ minimum 5 mg/L ; nitrate final 585 ; MES moyennes 211 ; bicarbonate 358 kg ; électricité 7,26 kWh/kg ; marge 1254
- **Au maximum (7000) :** poids final 484 g (−2,8 %) ; O₂ minimum 4,3 mg/L ; nitrate final 871 ; MES moyennes 283 ; bicarbonate 585 kg ; électricité 4,65 kWh/kg ; marge 2740
- **Place dans le code :** défini `scenario.py:109` ; utilisé `engine.py:401`, `1030`
- **À savoir :** 5 600 dans 100 m³ = 56/m³ : au-dessus des deux optimums publiés.

#### `racine.w0_g` ⚙️

- **À quoi il sert :** Poids moyen au départ (g).
- **Valeur dans l'app :** 10 ; plage de l'app : 5 à 15 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (5) :** poids final 438 g (−12 %) ; survie 95,5 % ; nitrate final 660 ; bicarbonate 412 kg ; électricité 6,32 kWh/kg ; marge 1681
- **Au maximum (15) :** poids final 542 g (+8,6 %) ; nitrate final 803 ; électricité 5,1 kWh/kg ; marge 2388
- **Place dans le code :** défini `scenario.py:110` ; utilisé `engine.py:401`

#### `racine.purge_tss_cible` ✅

- **À quoi il sert :** MES au-delà desquelles on purge (g MS/m³) ; vide = pas de purge.
- **Valeur dans l'app :** 400 (avant : 550)
- **Plage publiée :** 300–500 mg/L (tilapia) ; 200–400 (Avnimelech)
- **Référence :** [Hargreaves 2013, SRAC 4503 (biofloc)](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf) ; [Revue « Water quality in biofloc technology »](https://www.scribd.com/document/789084162/Water-quality-in-biofloc-technology-BFT-an-applied-review-for-an-evolving-aquaculture)
- **Articles lus :** 356 à 468 mg/L et 409 à 473 mg/L dans deux essais ; 249 à 650 en nurserie (600 voulu au plus) ; revues : 240 à 350, ou souvent moins de 500 ([article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 15](https://doi.org/10.3390/ani14101489) ; [article 16](https://doi.org/10.1155/2024/7496572))
- **Livre, thèses et article lus :** objectif 200 à 500 mg/L (sandre) ([article 19](https://dumas.ccsd.cnrs.fr/dumas-05899695))
- **Au minimum (250) :** (mesuré avec l'ancien modèle) NH₃ max 0,15 ; nitrite max 0,426 ; nitrate final 561 ; MES moyennes 204 ; eau 91,4 m³
- **Au maximum (650) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Place dans le code :** défini `scenario.py:117` ; utilisé `engine.py:366`, `468`, `470`, `474` et 3 autres lignes
- **À savoir :** 400 est au milieu de la plage. Avant : 550.

#### `racine.purge_c_conc` ⚙️

- **À quoi il sert :** Concentration du floc dans l'eau purgée (× celle du bassin).
- **Valeur dans l'app :** 4,5 ; plage de l'app : 1 à 20 (curseur du tableau de bord)
- **Référentiel du projet (`c_conc`) :** 4,5 ; plage [3 ; 8] ; hypothèse, preuve D. Source : R2 M6, facteur d'épaississement du décanteur
- **Au minimum (1) :** aucun effet visible
- **Au maximum (20) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:118` ; utilisé `engine.py:468`, `470`, `473`, `474` et 3 autres lignes

#### `racine.purge_interval_d` ⚙️

- **À quoi il sert :** Fréquence de contrôle de la purge (j).
- **Valeur dans l'app :** 1 ; plage de l'app : 1 à 7 (curseur du tableau de bord)
- **Référentiel du projet (`interval_d`) :** 1 j ; plage [0,25 ; 7] j ; hypothèse, preuve D. Source : gestion demo (pas de valeur R2)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (7) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:119` ; utilisé `engine.py:613`, `862`

#### `racine.exchange_no3_cible` ⚙️

- **À quoi il sert :** NO3 au-delà duquel on renouvelle l'eau (mg N/L) ; vide = pas d'échange.
- **Valeur dans l'app :** —
- **Plage publiée :** ne pas dépasser 500 mg N/L
- **Référence :** [Monsees et al. 2017, nitrate](https://thefishsite.com/articles/chronic-exposure-to-high-nitrate-concentration-reduces-growth-and-affects-health-of-juvenile-nile-tilapia-in-ras)
- **Articles lus :** nitrate de 94 à 203 mg/L (nurserie) et de 437 à 469 mg/L (essai de 9 semaines) sans perte notable ([article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 2](https://doi.org/10.1155/are/6748659))
- **Au minimum (100) :** poids final 491 g (−1,4 %) ; nitrite max 0,211 ; nitrate final 136 ; MES moyennes 174 ; bicarbonate 399 kg ; eau 476 m³ ; marge 1935
- **Au maximum (500) :** nitrate final 534 ; eau 52,2 m³
- **Place dans le code :** défini `scenario.py:120` ; utilisé `engine.py:368`, `615`, `864`, `865`

#### `racine.exchange_interval_d` ⚙️

- **À quoi il sert :** Fréquence de contrôle de l'échange d'eau (j).
- **Valeur dans l'app :** 7 ; plage de l'app : 1 à 14 (curseur du tableau de bord)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (14) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:121` ; utilisé `engine.py:615`, `872`

#### `racine.sludge_target_gCOD_m2` ⚙️

- **À quoi il sert :** Ancienne cible de curage, en matière organique du fond (g DCO/m²) ; vide = pas de curage sur ce critère.
- **Valeur dans l'app :** —
- **Au minimum (30) :** aucun effet visible
- **Au maximum (120) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:122` ; utilisé `engine.py:374`, `616`, `876`

#### `racine.sludge_target_ms_gMS_m2` ⚙️

- **À quoi il sert :** Boue du fond, matière sèche totale, au-delà de laquelle on cure (g/m²).
- **Valeur dans l'app :** 200 ; plage de l'app : 100 à 300 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (100) :** poids final 504 g (+1,2 %) ; MES moyennes 214
- **Au maximum (300) :** poids final 494 g (−0,93 %) ; MES moyennes 262
- **Place dans le code :** défini `scenario.py:125` ; utilisé `engine.py:374`, `616`, `876`

#### `racine.sludge_interval_d` ⚙️

- **À quoi il sert :** Fréquence de contrôle du curage (j).
- **Valeur dans l'app :** 1 ; plage de l'app : 1 à 14 (curseur du tableau de bord)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (14) :** poids final 491 g (−1,4 %) ; MES moyennes 275
- **Place dans le code :** défini `scenario.py:126` ; utilisé `engine.py:617`, `886`

#### `racine.sludge_conc_gMS_m3` ✅

- **À quoi il sert :** Concentration des boues retirées au curage (g MS/m³).
- **Valeur dans l'app :** 20000 ; plage de l'app : 10000 à 30000 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** eau de lavage 1 000 à 20 000 ; boue épaissie 30 000 à 100 000 (résumé de recherche seulement)
- **Référence :** [Bonnes pratiques en aquaculture recirculée](https://www.researchgate.net/publication/229953454_Better_Management_Practices_for_Recirculating_Aquaculture_Systems) ; [Boues d'aquaculture et marais filtrants](https://www.researchgate.net/publication/222317468_Aquaculture_Sludge_Removal_and_Stabilization_within_Created_Wetlands)
- **Au minimum (10000) :** eau 26,1 m³
- **Au maximum (30000) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:127` ; utilisé `engine.py:186`, `204`, `206`, `207` et 4 autres lignes
- **À savoir :** 20 000 g/m³ = 2 % de matière sèche. Cela correspond à une boue peu épaissie. Une boue bien décantée est plus concentrée, donc on perd moins d'eau. Facile à mesurer dans votre bassin.

#### `racine.temp_amp_c` ⚙️

- **À quoi il sert :** Écart de température entre le jour et la nuit (°C).
- **Valeur dans l'app :** 0 ; plage de l'app : 0 à 6 (curseur du tableau de bord)
- **Au minimum (0) :** aucun effet visible
- **Au maximum (6) :** poids final 478 g (−4,2 %) ; FCR 1,21 ; marge 1822
- **Place dans le code :** défini `scenario.py:132` ; utilisé `engine.py:343`, `344`, `444`, `445`
- **À savoir :** Climat du site.

#### `racine.carbon_interval_d` ⚙️

- **À quoi il sert :** Nombre de jours entre deux apports de carbone (1 ou moins : dosage normal).
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** après le repas de midi (REFERENCES.md, source 4)
- **Au minimum (0,5) :** aucun effet visible
- **Au maximum (1,5) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:133` ; utilisé `engine.py:360`, `361`, `512`

#### `racine.carbon_mode` ⚙️

- **À quoi il sert :** Moment où l'on donne le carbone : `continu`, `quotidien` ou `tan` (au besoin).
- **Valeur dans l'app :** tan
- **Plage publiée :** carbone facultatif en bassin mûr
- **Référence :** [Hargreaves 2013, SRAC 4503 (biofloc)](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf)
- **Place dans le code :** défini `scenario.py:137` ; utilisé `engine.py:356`, `357`, `360`, `361` et 3 autres lignes

#### `racine.carbon_heure_h` ⚙️

- **À quoi il sert :** Heure de l'apport ou du contrôle.
- **Valeur dans l'app :** 13 ; plage de l'app : 6,5 à 19,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** après le repas de midi (REFERENCES.md, source 4)
- **Au minimum (6,5) :** aucun effet visible
- **Au maximum (19,5) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:138` ; utilisé `engine.py:358`, `359`, `514`

#### `racine.carbon_tan_seuil` ⚙️

- **À quoi il sert :** TAN au-delà duquel on donne du carbone, en mode `tan` (mg N/L).
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 2 mg/L utilisé dans une étude (REFERENCES.md, source 6)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:139` ; utilisé `engine.py:358`, `359`, `831`

#### `racine.salt_no2_cible_ratio` 🟡

- **À quoi il sert :** Rapport chlorure/nitrite tenu par le salage automatique ; vide = pas de sel.
- **Valeur dans l'app :** —
- **Plage publiée :** au moins 9 à 10 pour 1 (silure) ; 50–150 dans des cas de tilapia
- **Référence :** [SRAC 462, nitrite en étang](http://agrilife.org/fisheries/files/2013/09/SRAC-Publication-No.-0462-%E2%80%93-Nitrite-in-Fish-Ponds.pdf) ; [Trois cas d'empoisonnement au nitrite en RAS](https://actavet.vfu.cz/media/pdf/avb_2005074010129.pdf)
- **Livre, thèses et article lus :** chlorure 10 à 20 fois plus haut que le nitrite pour protéger (article 17)
- **Au minimum (6) :** aucun effet visible
- **Au maximum (15) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:140` ; utilisé `engine.py:370`, `888`, `889`
- **À savoir :** Le seuil d'alerte 6 est sous la recommandation de 10. Vérifier si le rapport est en NO₂ ou en N.

#### `racine.salt_no2_trigger` ⚙️

- **À quoi il sert :** Nitrite qui déclenche le salage (mg N/L).
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,5) :** aucun effet visible
- **Au maximum (1,5) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:141` ; utilisé `engine.py:888`

#### `racine.po4_min_cible` ⚙️

- **À quoi il sert :** Phosphate sous lequel on ajoute du phosphore (mg P/L) ; vide = pas d'apport.
- **Valeur dans l'app :** —
- **Au minimum (0,05) :** aucun effet visible
- **Au maximum (0,5) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:142` ; utilisé `engine.py:372`, `902`

#### `racine.po4_dose_target` ⚙️

- **À quoi il sert :** Phosphate visé après l'apport (mg P/L).
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0,15 à 0,45 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,15) :** aucun effet visible
- **Au maximum (0,45) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:143` ; utilisé `engine.py:903`

#### `racine.alk_min_cible` 🟡

- **À quoi il sert :** Alcalinité minimum tenue au bicarbonate (mg CaCO₃/L) ; vide = pas de minimum.
- **Valeur dans l'app :** —
- **Plage publiée :** 100 à 250 mg CaCO₃/L
- **Référence :** [SRAC 282, tilapia en bacs](https://aquaculture.mgcafe.uky.edu/sites/aquaculture.ca.uky.edu/files/srac_282_tank_culture_of_tilapia.pdf)
- **Articles lus :** 100 à 150 mg CaCO₃/L (revue) ; plus de 150 dans un essai ; essais réussis aussi à 60–80 et vers 50 ([article 16](https://doi.org/10.1155/2024/7496572) ; [article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 2](https://doi.org/10.1155/are/6748659))
- **Livre, thèses et article lus :** garder au-dessus de 50–100 mg CaCO₃/L (17) ; objectif plus de 100, conseillé 100–150 (19) (article 17 ; [article 19](https://dumas.ccsd.cnrs.fr/dumas-05899695))
- **Au minimum (60) :** aucun effet visible
- **Au maximum (150) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:144` ; utilisé `engine.py:364`, `913`, `915`, `916`
- **À savoir :** L'alerte du pilote (1,6 meq/L = 80 mg/L) est sous le minimum conseillé de 100.

#### `racine.alk_dose_pas` ⚙️

- **À quoi il sert :** De combien on dépasse le minimum d'alcalinité à chaque apport (mg CaCO₃/L).
- **Valeur dans l'app :** 20 ; plage de l'app : 10 à 30 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (10) :** aucun effet visible
- **Au maximum (30) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:145` ; utilisé `engine.py:916`
