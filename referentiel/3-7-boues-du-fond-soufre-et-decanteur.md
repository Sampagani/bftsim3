### 3.7 Boues du fond, soufre et décanteur

#### `env.sedimentation_on` ⚙️

- **À quoi il sert :** Les particules tombent au fond et s'y décomposent.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve D. Source : commutateur 0=désactivé (bit-identique 2A-b), 1=sédimentation de water.x_s active
- **Si on le met sur off :** poids final 432 g (−13 %) ; FCR 1,27 ; nitrite max 0,192 ; nitrate final 386 ; MES moyennes 473 ; électricité 6,38 kWh/kg ; eau 117 m³ ; marge 1341
- **Place dans le code :** défini `env.py:17` ; utilisé `env.py:160`

#### `env.v_settle_m_d` 🟡

- **À quoi il sert :** Vitesse de chute nette des particules dans un bassin brassé (m/j).
- **Valeur dans l'app :** 0,25 ; plage de l'app : 0,125 à 0,375 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,10–0,11 cm/s, soit environ 95 m/j, en eau calme
- **Référence :** [Vitesse de chute des bioflocs](https://www.researchgate.net/publication/350445601_Settling_velocity_distribution_of_bioflocules_generated_with_different_carbon_sources_during_the_rearing_of_the_river_shrimp_Cryphiops_caementarius_with_biofloc_technology)
- **Référentiel du projet :** 0,5 m/j ; plage [0 ; 3] m/j ; littérature, preuve B. Source : Chapra (1997) / De Schryver et al. (2008) — vitesse nette de sédimentation des détritus organiques/flocs en bassin brassé (plage 0,1–3,0 m/j) — vitesse de chute effective de water.x_s vers le fond (water.x_sed) ; taux = (v_settle_
- **Au minimum (0,125) :** poids final 478 g (−4 %) ; MES moyennes 337 ; marge 1869
- **Au maximum (0,375) :** poids final 507 g (+1,7 %) ; MES moyennes 199
- **Place dans le code :** défini `env.py:18` ; utilisé `env.py:162`
- **À savoir :** Non comparable directement : 0,25 m/j est la chute nette dans un bassin brassé.

#### `env.r_settle_min` 🟡

- **À quoi il sert :** Décantation renforcée de la matière minérale.
- **Valeur dans l'app :** 1,5 ; plage de l'app : 0,75 à 2,25 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,10–0,11 cm/s, soit environ 95 m/j, en eau calme
- **Référence :** [Vitesse de chute des bioflocs](https://www.researchgate.net/publication/350445601_Settling_velocity_distribution_of_bioflocules_generated_with_different_carbon_sources_during_the_rearing_of_the_river_shrimp_Cryphiops_caementarius_with_biofloc_technology)
- **Référentiel du projet :** 1,5 ; plage [1 ; 5] ; hypothèse, preuve C. Source : rapport de vitesse des minéraux (densité ~2,5) aux flocs organiques
- **Au minimum (0,75) :** poids final 477 g (−4,3 %) ; MES moyennes 332 ; marge 1855
- **Au maximum (2,25) :** poids final 509 g (+2,1 %) ; MES moyennes 203 ; marge 2223
- **Place dans le code :** défini `env.py:19` ; utilisé `env.py:166`
- **À savoir :** Non comparable directement : 0,25 m/j est la chute nette dans un bassin brassé.

#### `env.beta_min` 🟡

- **À quoi il sert :** Effet de la part minérale sur la décantation.
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,10–0,11 cm/s, soit environ 95 m/j, en eau calme
- **Référence :** [Vitesse de chute des bioflocs](https://www.researchgate.net/publication/350445601_Settling_velocity_distribution_of_bioflocules_generated_with_different_carbon_sources_during_the_rearing_of_the_river_shrimp_Cryphiops_caementarius_with_biofloc_technology)
- **Référentiel du projet :** 0,5 ; plage [0 ; 5] ; hypothèse, preuve C. Source : accélération de la chute par la charge minérale (densité)
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:20` ; utilisé `env.py:161`
- **À savoir :** Non comparable directement : 0,25 m/j est la chute nette dans un bassin brassé.

#### `env.k_sed_min` 🟡

- **À quoi il sert :** Minéralisation aérobie du sédiment (1/j).
- **Valeur dans l'app :** 0,05 ; plage de l'app : 0,025 à 0,075 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** demande du fond 2,4 à 7,2 g O₂/m²/j ; maximum 3 dans une autre source
- **Référence :** [Avnimelech, sols d'étang](https://www.researchgate.net/publication/222413258_Shrimp_and_fish_pond_soils_Processes_and_management) ; [O₂ des étangs tropicaux (2026)](https://www.tandfonline.com/doi/full/10.1080/02705060.2026.2717833)
- **Livre, thèses et article lus :** oxygène pris par le fond : 1,5 g O₂/m²/j sur boue vieillie (1 à 2), 4 sur boue municipale (2 à 10), 0,5 sur sable (manuel 28). Unité différente de celle de l'app : sert à contrôler le résultat, pas le paramètre
- **Référentiel du projet :** 0 /j ; plage [0 ; 0,5] /j ; hypothèse, preuve B. Source : minéralisation benthique lente (SOD) — Di Toro (2001), Chapra (1997), module SOD WASP/EPA, AED (Hipsey et al.) éq. 4,6-4,8
- **Au minimum (0,025) :** aucun effet visible
- **Au maximum (0,075) :** aucun effet visible
- **Place dans le code :** défini `env.py:21` ; utilisé `env.py:179`
- **À savoir :** 60 g DCO/m² × 0,05/j = 3 g O₂/m²/j : dans la plage.

#### `env.K_O2_sed` 🟡

- **À quoi il sert :** Affinité du sédiment pour l'O2 (mg/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** demande du fond 2,4 à 7,2 g O₂/m²/j ; maximum 3 dans une autre source
- **Référence :** [Avnimelech, sols d'étang](https://www.researchgate.net/publication/222413258_Shrimp_and_fish_pond_soils_Processes_and_management) ; [O₂ des étangs tropicaux (2026)](https://www.tandfonline.com/doi/full/10.1080/02705060.2026.2717833)
- **Référentiel du projet :** 0,5 g O2/m3 ; plage [0,1 ; 2] g O2/m3 ; littérature, preuve B. Source : demi-saturation O2 de la demande benthique (Chapra 1997 ; AED éq. 4,7 ; WASP SOD) — limite la minéralisation en hypoxie (Monod O₂)
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:22` ; utilisé `env.py:179`, `180`
- **À savoir :** 60 g DCO/m² × 0,05/j = 3 g O₂/m²/j : dans la plage.

#### `env.theta_sed` ✅

- **À quoi il sert :** Correction de l'activité du sédiment avec la température.
- **Valeur dans l'app :** 1,07
- **Plage publiée :** 1,065
- **Référence :** [Bilan d'O₂ en étang (thèse)](https://fagr.stafpu.bu.edu.eg/Agricultural%20Engineering/1241/publications/Samir%20Ahmad%20Ali_3.pdf)
- **Référentiel du projet :** 1,07 ; plage [1 ; 1,12] ; littérature, preuve B. Source : coefficient thermique de la dégradation benthique (Chapra 1997 ; EPA Region 4 SOP FSBPROC-507-R6 : θ=1,065) — facteur θ^(T−T_ref), neutre à 28 °C ; 1,07 retenu (marge) vs 1,065 publié
- **Au minimum (1,03) :** aucun effet visible
- **Au maximum (1,12) :** aucun effet visible
- **Place dans le code :** défini `env.py:23` ; utilisé `env.py:172`

#### `env.T_ref_sed` 📐

- **À quoi il sert :** Température de référence du sédiment (°C).
- **Valeur dans l'app :** 28 ; plage de l'app : 23 à 33 (exploratoire ±5 °C (non validée))
- **Plage publiée :** 28 °C : convention du projet
- **Référentiel du projet :** 28 °C ; plage [0 ; 45] °C ; hypothèse, preuve C. Source : température de référence du facteur θ_sed
- **Au minimum (23) :** aucun effet visible
- **Au maximum (33) :** aucun effet visible
- **Place dans le code :** défini `env.py:24` ; utilisé `env.py:172`

#### `env.L_aer_gCOD_m2` 🟡

- **À quoi il sert :** Charge du fond au-delà de laquelle il devient anoxique (g DCO/m²).
- **Valeur dans l'app :** 60 ; plage de l'app : 30 à 90 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** demande du fond 2,4 à 7,2 g O₂/m²/j ; maximum 3 dans une autre source
- **Référence :** [Avnimelech, sols d'étang](https://www.researchgate.net/publication/222413258_Shrimp_and_fish_pond_soils_Processes_and_management) ; [O₂ des étangs tropicaux (2026)](https://www.tandfonline.com/doi/full/10.1080/02705060.2026.2717833)
- **Référentiel du projet :** 0 g COD/m2 ; plage [0 ; 500] g COD/m2 ; hypothèse, preuve C. Source : Di Toro (2001) — charge surfacique caractéristique de pénétration O2 dans le lit (0 = désactivé)
- **Au minimum (30) :** aucun effet visible
- **Au maximum (90) :** aucun effet visible
- **Place dans le code :** défini `env.py:25` ; utilisé `env.py:175`
- **À savoir :** 60 g DCO/m² × 0,05/j = 3 g O₂/m²/j : dans la plage.

#### `env.k_sed_denit` ⬜

- **À quoi il sert :** Dénitrification dans le sédiment (1/j).
- **Valeur dans l'app :** 0,05 ; plage de l'app : 0,025 à 0,075 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 0 /j ; plage [0 ; 0,5] /j ; hypothèse, preuve C. Source : Chapra (1997) / Di Toro (2001) — dénitrification benthique sur water.x_sed (0 = désactivée)
- **Au minimum (0,025) :** aucun effet visible
- **Au maximum (0,075) :** aucun effet visible
- **Place dans le code :** défini `env.py:26` ; utilisé `env.py:181`, `182`

#### `env.f_sed_denit` ⬜

- **À quoi il sert :** Part active de la dénitrification au fond (facteur empirique).
- **Valeur dans l'app :** 0,35 ; plage de l'app : 0,175 à 0,525 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Azote d'un étang tropical semi-intensif](https://www.researchgate.net/publication/230099227_The_Nitrogen_Budget_of_a_Tropical_Semi-Intensive_Freshwater_Fish_Culture_Pond) ; [Dénitrification dans des bassins de décantation tropicaux](https://pmc.ncbi.nlm.nih.gov/articles/PMC3433476/)
- **Au minimum (0,175) :** aucun effet visible
- **Au maximum (0,525) :** aucun effet visible
- **Place dans le code :** défini `env.py:27` ; utilisé `env.py:182`
- **À savoir :** Facteur empirique, sans équivalent publié. Pour contrôler le résultat, pas le réglage : en étang, la dénitrification enlève environ 1 à 2,5 % de l'azote apporté (résumé de recherche).

#### `env.K_NO3_sed` 🟡

- **À quoi il sert :** Affinité du sédiment pour le NO3 (mg N/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 et 0,5 : valeurs connues des modèles ASM
- **Référentiel du projet :** 0,5 g N/m3 ; plage [0,1 ; 5] g N/m3 ; hypothèse, preuve C. Source : demi-saturation NO3 de la dénitrification benthique
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:28` ; utilisé `env.py:182`, `184`, `187`
- **À savoir :** Valeurs des manuels, non retrouvées dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `env.k_sed_ferm` 🟡

- **À quoi il sert :** Fermentation dans le sédiment (1/j).
- **Valeur dans l'app :** 0,02 ; plage de l'app : 0,01 à 0,03 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,11 à 0,15 /j pour des boues d’écloserie sans oxygène (article 27, lu) ; 0,15 /j pour la matière organique d’étangs aérés (résumé de recherche seulement)
- **Référence :** [Matière organique des étangs intensifs, 1995](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........3c105d05e81f4420112cb881e375c74b)
- **Référentiel du projet :** 0 /j ; plage [0 ; 0,5] /j ; hypothèse, preuve D. Source : fermentation/solubilisation anaérobie de water.x_sed vers water.s_s (0 = désactivée)
- **Au minimum (0,01) :** aucun effet visible
- **Au maximum (0,03) :** aucun effet visible
- **Place dans le code :** défini `env.py:29` ; utilisé `env.py:183`, `185`
- **À savoir :** L'app est 5 fois plus lente. Aucun effet visible de 0,01 à 0,03.

#### `env.k_resusp` ⬜

- **À quoi il sert :** Remise en suspension du sédiment (1/j).
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 0 /j ; plage [0 ; 2] /j ; hypothèse, preuve D. Source : Chapra (1997) / Partheniades (1965) — érosion des boues par brassage (0 = désactivée)
- **Au minimum (0,05) :** poids final 505 g (+1,3 %) ; MES moyennes 210
- **Au maximum (0,15) :** poids final 492 g (−1,2 %) ; MES moyennes 267
- **Place dans le code :** défini `env.py:30` ; utilisé `env.py:167`, `168`
- **À savoir :** Dans un étang aéré, 71 à 80 % de ce qui tombe vient du fond remis en suspension ; pas de valeur par jour. [Remise en suspension du sédiment, étangs à poissons et crevettes](https://archimer.ifremer.fr/doc/00000/1224/874.pdf) (résumé de recherche seulement)

#### `env.k_La_crit` ⬜

- **À quoi il sert :** Aération au-delà de laquelle les boues du fond remontent (1/h).
- **Valeur dans l'app :** 3 ; plage de l'app : 1,5 à 4,5 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 3 /h ; plage [0,5 ; 10] /h ; hypothèse, preuve D. Source : seuil critique d'intensité de brassage déclenchant la remise en suspension
- **Au minimum (1,5) :** poids final 478 g (−4,1 %) ; MES moyennes 337 ; marge 1872
- **Au maximum (4,5) :** poids final 507 g (+1,8 %) ; MES moyennes 201
- **Place dans le code :** défini `env.py:31` ; utilisé `env.py:167`, `168`

#### `env.h2s_dyn_on` ⚙️

- **À quoi il sert :** Cycle du soufre (H2S).
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve B. Source : commutateur 0=H2S diagnostic seul, 1=sulfato-réduction benthique + oxydation H2S
- **Si on le met sur off :** aucun effet visible
- **Place dans le code :** défini `env.py:33` ; utilisé `env.py:186`, `190`

#### `env.k_sed_so4` 🟡

- **À quoi il sert :** Sulfato-réduction dans le sédiment (production de H2S).
- **Valeur dans l'app :** 0,04 ; plage de l'app : 0,02 à 0,06 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** matière organique d’étangs aérés : 0,15 /j pour toute la dégradation (résumé de recherche seulement)
- **Référence :** [Matière organique des étangs intensifs, 1995](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........3c105d05e81f4420112cb881e375c74b)
- **Référentiel du projet :** 0,04 /j ; plage [0 ; 0,5] /j ; hypothèse, preuve C. Source : taux spécifique de sulfato-réduction sur x_sed anaérobie (Di Toro 2001)
- **Au minimum (0,02) :** aucun effet visible
- **Au maximum (0,06) :** aucun effet visible
- **Place dans le code :** défini `env.py:34` ; utilisé `env.py:186`, `188`
- **À savoir :** La part due aux sulfates est plus petite que ce total ; 0,04 est possible. Aucune mesure en bassin de biofloc.

#### `env.K_SO4_sed` ✅

- **À quoi il sert :** Affinité pour le sulfate (mg S/L).
- **Valeur dans l'app :** 5 ; plage de l'app : 2,5 à 7,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,083 et 13,8 g S/m³ (2,6 et 430 µmol/L, conversion faite ici) (résumé de recherche seulement)
- **Référence :** [Réduction des sulfates dans un sédiment marin, deux affinités](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_miscellaneous_889428309)
- **Référentiel du projet :** 5 g S/m3 ; plage [0,5 ; 50] g S/m3 ; hypothèse, preuve C. Source : demi-saturation en sulfate de la sulfato-réduction
- **Au minimum (2,5) :** aucun effet visible
- **Au maximum (7,5) :** aucun effet visible
- **Place dans le code :** défini `env.py:35` ; utilisé `env.py:188`
- **À savoir :** Sédiment marin : deux groupes de bactéries, l'un très efficace, l'autre moins. 5 est entre les deux.

#### `env.k_h2s_ox` 🟡

- **À quoi il sert :** Oxydation du H2S par l'O2.
- **Valeur dans l'app :** 10 ; plage de l'app : 5 à 15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,33 /j par la chimie seule (moitié disparue en 50 ± 16 h à 25 °C, eau de mer, conversion faite ici) (résumé de recherche seulement)
- **Référence :** [Saltzman et Cooper, H₂S, citant Millero et al. 1987](https://dx.doi.org/10.2307/1352015)
- **Référentiel du projet :** 10 /j ; plage [0 ; 50] /j ; littérature, preuve B. Source : oxydation chimique et bactérienne de H2S dans la colonne d'eau (Millero 1987) — actif seulement si h2s_dyn_on=1
- **Au minimum (5) :** aucun effet visible
- **Au maximum (15) :** aucun effet visible
- **Place dans le code :** défini `env.py:36` ; utilisé `env.py:192`
- **À savoir :** 10 /j compte aussi les bactéries, bien plus rapides. Aucune mesure trouvée en biofloc. Calcul coupé par défaut.

#### `env.K_O2_h2s` ⬜

- **À quoi il sert :** Affinité de l'oxydation du H2S pour l'O2 (mg/L).
- **Valeur dans l'app :** 0,2 ; plage de l'app : 0,1 à 0,3 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 0,2 g O2/m3 ; plage [0,05 ; 1] g O2/m3 ; hypothèse, preuve C. Source : demi-saturation O2 de l'oxydation des sulfures
- **Au minimum (0,1) :** aucun effet visible
- **Au maximum (0,3) :** aucun effet visible
- **Place dans le code :** défini `env.py:37` ; utilisé `env.py:192`

#### `env.f_H2S_O2` ✅

- **À quoi il sert :** Dégazage du H2S relatif à l'O2.
- **Valeur dans l'app :** 0,85 ; plage de l'app : 0,425 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,86 ± 0,08
- **Référence :** [Transfert air–eau du H₂S](https://www.researchgate.net/publication/8643786_Air-Water_Transfer_of_Hydrogen_Sulfide_An_Approach_for_Application_in_Sewer_Networks)
- **Référentiel du projet :** 0,85 ; plage [0,4 ; 1,4] ; littérature, preuve B. Source : rapport de diffusivité liquide kLa(H2S)/kLa(O2) — approximation (D_H2S/D_O2)^0,5
- **Au minimum (0,425) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `env.py:38` ; utilisé `env.py:195`

#### `env.clarifier_on` ⚙️

- **À quoi il sert :** Décanteur couplé (clarifier).
- **Valeur dans l'app :** off
- **Référentiel du projet :** 0 ; hypothèse, preuve D. Source : commutateur 0=désactivé (bit-identique), 1=décanteur couplé actif
- **Si on le met sur on :** poids final 435 g (−13 %) ; FCR 1,26 ; nitrite max 0,185 ; nitrate final 176 ; bicarbonate 118 kg ; électricité 6,33 kWh/kg ; marge 1661
- **Place dans le code :** défini `env.py:40` ; utilisé `env.py:200`

#### `env.k_clar_d` ✅

- **À quoi il sert :** Débit vers le décanteur (volumes de bassin par jour).
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,27 volume par jour (essai UVI, tilapia, calculé ici) ; 0,6 à 2,9 (bar rayé hybride) (résumé de recherche seulement)
- **Référence :** [Tilapia en biofloc, décanteur, essais UVI](https://core.ac.uk/download/372999248.pdf) ; [Décanteur en biofloc, bar rayé hybride 2022](https://digitalcommons.unl.edu/usdaarsfacpub/2614)
- **Référentiel du projet :** 2 /j ; plage [0 ; 24] /j ; hypothèse, preuve B. Source : taux de renouvellement hydraulique Q_clar / V_tank vers le décanteur
- **Au minimum (1) :** aucun effet visible
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `env.py:41` ; utilisé `env.py:201`
- **À savoir :** 2 est dans la plage. Décanteur coupé par défaut.

#### `env.eta_trap` 🟡

- **À quoi il sert :** Efficacité de capture des MES par le décanteur.
- **Valeur dans l'app :** 0,65 ; plage de l'app : 0,325 à 0,975 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** environ 90 % des solides en 50 minutes
- **Référence :** [Hargreaves 2013, SRAC 4503 (biofloc)](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf)
- **Livre, thèses et article lus :** des décanteurs ont réduit les MES du bassin de 59 % (crevettes). C'est l'effet sur le bassin, pas l'efficacité du décanteur (article 17)
- **Référentiel du projet :** 0,65 ; plage [0 ; 1] ; hypothèse, preuve C. Source : efficacité moyenne de capture particulaire du décanteur
- **Au minimum (0,325) :** aucun effet visible
- **Au maximum (0,975) :** aucun effet visible
- **Place dans le code :** défini `env.py:42` ; utilisé `env.py:201`

#### `env.k_ras_d` ⬜

- **À quoi il sert :** Retour des boues du décanteur vers le bassin (1/j).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 0,5 /j ; plage [0 ; 24] /j ; hypothèse, preuve D. Source : taux de retour des boues activées (RAS) vers le bassin (0 = rétention pure)
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:43` ; utilisé `env.py:205`

#### `env.q_clar_den` 🟡

- **À quoi il sert :** Dénitrification dans le décanteur.
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,008 à 0,035 g N/g DCO par jour avec des eaux usées ; 0,04 à 0,42 avec du méthanol (conversions faites ici) (résumé de recherche seulement)
- **Référence :** [Vitesses de dénitrification, boues activées, Water SA](https://www.scielo.org.za/pdf/wsa/v35n1/a13v35n1.pdf)
- **Référentiel du projet :** 0,15 /j ; plage [0 ; 1] /j ; hypothèse, preuve C. Source : dénitrification anoxique incidente dans le lit de boues du décanteur
- **Au minimum (0,075) :** aucun effet visible
- **Au maximum (0,225) :** aucun effet visible
- **Place dans le code :** défini `env.py:44` ; utilisé `env.py:207`
- **À savoir :** Décanteur coupé par défaut.

#### `env.K_NO3_clar` 🟡

- **À quoi il sert :** Affinité du décanteur pour le NO3 (mg N/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 et 0,5 : valeurs connues des modèles ASM
- **Référentiel du projet :** 0,5 g N/m3 ; plage [0,1 ; 5] g N/m3 ; littérature, preuve C. Source : demi-saturation NO3 dans le décanteur — demi-saturation NO3 dans le décanteur
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:45` ; utilisé `env.py:207`
- **À savoir :** Valeurs des manuels, non retrouvées dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `env.K_S_clar` ✅

- **À quoi il sert :** Affinité du décanteur pour le substrat.
- **Valeur dans l'app :** 20 ; plage de l'app : 10 à 30 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 20 g DCO/m³ ; plage 5 à 225 (résumé de recherche seulement)
- **Référence :** [ASM1, tableau des plages](https://www.scribd.com/document/394700371/asm1-2004-pdf)
- **Référentiel du projet :** 20 g COD/m3 ; plage [1 ; 200] g COD/m3 ; hypothèse, preuve D. Source : demi-saturation en X_S piégé dans le décanteur
- **Au minimum (10) :** aucun effet visible
- **Au maximum (30) :** aucun effet visible
- **Place dans le code :** défini `env.py:46` ; utilisé `env.py:207`
- **À savoir :** Valeur standard d'ASM1. Décanteur coupé par défaut.

#### `env.b_clar` ✅

- **À quoi il sert :** Mortalité de la biomasse dans le décanteur (1/j).
- **Valeur dans l'app :** 0,25 ; plage de l'app : 0,125 à 0,375 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,62 /j à 20 °C et 0,20 à 10 °C ; plage 0,05 à 1,6 (résumé de recherche seulement)
- **Référence :** [ASM1, tableau des plages](https://www.scribd.com/document/394700371/asm1-2004-pdf)
- **Référentiel du projet :** 0,25 /j ; plage [0 ; 1] /j ; hypothèse, preuve C. Source : lyse anoxique/fermentation dans le décanteur (X_H/X_ALG -> X_S + X_I)
- **Au minimum (0,125) :** aucun effet visible
- **Au maximum (0,375) :** aucun effet visible
- **Place dans le code :** défini `env.py:47` ; utilisé `env.py:208`, `209`, `210`, `211`
- **À savoir :** 0,25 est dans la plage. Décanteur coupé par défaut.

#### `env.f_XI_clar` ✅

- **À quoi il sert :** Part inerte formée dans le décanteur.
- **Valeur dans l'app :** 0,2 ; plage de l'app : 0,1 à 0,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,20 (ASM3)
- **Référence :** [Koch et al. 2000, calage d'ASM3 (Suisse)](https://ethz.ch/content/dam/ethz/special-interest/baug/ifu/water-management-dam/documents/education/Lectures/UWM3/koch_et_al_2000.pdf)
- **Référentiel du projet :** 0,2 ; plage [0 ; 0,4] ; littérature, preuve C. Source : fraction inerte de lyse vers clarifier.x_i — fraction inerte de lyse vers clarifier.x_i
- **Au minimum (0,1) :** aucun effet visible
- **Au maximum (0,3) :** aucun effet visible
- **Place dans le code :** défini `env.py:48` ; utilisé `env.py:208`, `209`, `210`, `211`

#### `env.evap_rate_d` ⚙️

- **À quoi il sert :** Évaporation & appoint constant (sans thermique).
- **Valeur dans l'app :** 0
- **Articles lus :** 0,3 % du volume par jour en bac couvert ([article 2](https://doi.org/10.1155/are/6748659))
- **Référentiel du projet :** 0 /j ; plage [0 ; 0,2] /j ; hypothèse, preuve D. Source : taux d'évaporation compensé à volume constant (0 = désactivé)
- **Au minimum (0,002) :** eau 49,1 m³
- **Au maximum (0,01) :** eau 193 m³
- **Place dans le code :** défini `env.py:50` ; utilisé `env.py:213`, `engine.py:813`, `814`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_sal` ⚙️

- **À quoi il sert :** Salinité de l'eau d'appoint (g/m³).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 g/m3 ; plage [0 ; 40000] g/m3 ; hypothèse, preuve D. Source : salinité de l'eau d'appoint compensant l'évaporation
- **Au minimum (500) :** aucun effet visible
- **Au maximum (2000) :** aucun effet visible
- **Place dans le code :** défini `env.py:51` ; utilisé `env.py:215`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_cl` ⚙️

- **À quoi il sert :** Chlorure de l'eau d'appoint (mg/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 g/m3 ; plage [0 ; 25000] g/m3 ; hypothèse, preuve D. Source : concentration en chlorures de l'eau d'appoint
- **Au minimum (50) :** aucun effet visible
- **Au maximum (500) :** aucun effet visible
- **Place dans le code :** défini `env.py:52` ; utilisé `env.py:215`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_alk` ⚙️

- **À quoi il sert :** Alcalinité de l'eau d'appoint (meq/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 eq/m3 ; plage [0 ; 10] eq/m3 ; hypothèse, preuve D. Source : alcalinité de l'eau d'appoint
- **Au minimum (1) :** aucun effet visible
- **Au maximum (6) :** aucun effet visible
- **Place dans le code :** défini `env.py:53` ; utilisé `env.py:215`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_no3` ⚙️

- **À quoi il sert :** NO3 de l'eau d'appoint (mg N/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 g N/m3 ; plage [0 ; 100] g N/m3 ; hypothèse, preuve D. Source : nitrate de l'eau d'appoint
- **Au minimum (5) :** aucun effet visible
- **Au maximum (50) :** aucun effet visible
- **Place dans le code :** défini `env.py:54` ; utilisé `env.py:216`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_dic` ⚙️

- **À quoi il sert :** Carbone inorganique de l'eau d'appoint (g C/m³).
- **Valeur dans l'app :** 0
- **Au minimum (12) :** aucun effet visible
- **Au maximum (72) :** aucun effet visible
- **Place dans le code :** défini `env.py:55` ; utilisé `env.py:216`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_o2` ⚙️

- **À quoi il sert :** O2 de l'eau d'appoint (mg/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 g O2/m3 ; plage [0 ; 20] g O2/m3 ; hypothèse, preuve D. Source : oxygène dissous de l'eau d'appoint
- **Au minimum (4) :** aucun effet visible
- **Au maximum (8) :** aucun effet visible
- **Place dans le code :** défini `env.py:56` ; utilisé `env.py:216`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_po4` ⚙️

- **À quoi il sert :** PO4 de l'eau d'appoint (mg P/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 g P/m3 ; plage [0 ; 50] g P/m3 ; hypothèse, preuve D. Source : orthophosphates de l'eau d'appoint compensant l'évaporation
- **Au minimum (0,1) :** aucun effet visible
- **Au maximum (2) :** aucun effet visible
- **Place dans le code :** défini `env.py:57` ; utilisé `env.py:216`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_tan` ⚙️

- **À quoi il sert :** TAN de l'eau d'appoint (mg N/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** absent : champ ajouté avec « Mon eau »
- **Place dans le code :** défini et utilisé dans `env.py`
- **À savoir :** Analyse de votre eau. Si tous les champs `env.makeup_*` sont à 0, l'eau évaporée est remplacée par la même eau claire que les purges.

#### `env.makeup_no2` ⚙️

- **À quoi il sert :** NO2 de l'eau d'appoint (mg N/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** absent : champ ajouté avec « Mon eau »
- **Place dans le code :** défini et utilisé dans `env.py`
- **À savoir :** Analyse de votre eau. Si tous les champs `env.makeup_*` sont à 0, l'eau évaporée est remplacée par la même eau claire que les purges.

#### `env.makeup_so4` ⚙️

- **À quoi il sert :** Sulfate de l'eau d'appoint (mg S/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** absent : champ ajouté avec « Mon eau »
- **Place dans le code :** défini et utilisé dans `env.py`
- **À savoir :** Analyse de votre eau. Si tous les champs `env.makeup_*` sont à 0, l'eau évaporée est remplacée par la même eau claire que les purges.

#### `env.k_La_20` ⚙️

- **À quoi il sert :** Aération utilisée par le module « fond » seulement s'il tourne seul ; dans une simulation normale, il reçoit l'aération réelle.
- **Valeur dans l'app :** 4,5 ; plage de l'app : 2,25 à 6,75 (exploratoire ×0,5–×1,5 (non validée))
- **Référentiel du projet :** 4,5 /h ; plage [2 ; 10] /h ; littérature, preuve B. Source : R2 M4 — transfert volumique O2 @20°C ; ×24 pour passer en /j
- **Au minimum (2,25) :** aucun effet visible
- **Au maximum (6,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:62` ; utilisé `env.py:152`, `engine.py:377`, `384`, `526` et 1 autre ligne
- **À savoir :** Dépend de votre aérateur : à demander au vendeur ou à mesurer.

#### `env.theta_aer` 📐

- **À quoi il sert :** Correction de l'aération avec la température.
- **Valeur dans l'app :** 1,024
- **Plage publiée :** 1,024 : valeur normalisée du transfert d'oxygène
- **Référentiel du projet :** 1,024 ; plage [1,015 ; 1,03] ; littérature, preuve B. Source : R2 M4 — ASCE (2007)
- **Au minimum (1,012) :** aucun effet visible
- **Au maximum (1,04) :** aucun effet visible
- **Place dans le code :** défini `env.py:63` ; utilisé `env.py:152`, `engine.py:377`, `384`, `526`
- **À savoir :** Classique ; non relue dans un article ici.

#### `env.alpha_aer` 🟡

- **À quoi il sert :** Efficacité de l'aération en eau chargée.
- **Valeur dans l'app :** 0,85 ; plage de l'app : 0,425 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** rendement réel 40–60 % du rendement en eau propre (source secondaire) ; environ 1,1 à 1 g/L dans une thèse
- **Référence :** [Boyd 1998, aération des étangs](https://ecowin.org/pdf/documents/Boyd%201998%20pond%20aeration%20systems.pdf)
- **Référentiel du projet :** 0,85 ; plage [0,7 ; 0,95] ; littérature, preuve B. Source : R2 M4 — Timmons & Ebeling (2010)
- **Au minimum (0,425) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `env.py:64` ; utilisé `env.py:151`, `engine.py:377`, `384`, `527`
- **À savoir :** Peu d'accord entre les sources : 0,3 à 1,1.

#### `env.alpha_tss_k` ✅

- **À quoi il sert :** Perte d'efficacité d'aération par g de MES.
- **Valeur dans l'app :** 0,0000771 ; plage de l'app : 0,00003855 à 0,0001157 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** baisse exponentielle avec les solides ; alpha 0,32–0,41 à 10 g/L
- **Référence :** [Transfert d'O₂ en bioréacteur à membrane](https://pubmed.ncbi.nlm.nih.gov/22049761/)
- **Référentiel du projet :** 0 m3/g MS ; plage [0 ; 0,005] m3/g MS ; hypothèse, preuve C. Source : α = α_aer·exp(−k·TSS) : décroissance exponentielle avec les solides (Günder 2001 ; Fröse 2001, via Henkel 2010 ; Krampe & Krauth 2003)
- **Au minimum (0,00003855) :** aucun effet visible
- **Au maximum (0,0001157) :** aucun effet visible
- **Place dans le code :** défini `env.py:65` ; utilisé `env.py:151`, `engine.py:378`, `385`, `527`
- **À savoir :** 0,0771 par g/L donne 0,39 à 10 g/L (avec 0,85 au départ) : dans la plage.

#### `env.conv_COD_VSS` 📐

- **À quoi il sert :** Conversion DCO → matière volatile.
- **Valeur dans l'app :** 0,704225 ; plage de l'app : 0,3521 à 1,056 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1/1,42 g/g : biomasse C₅H₇O₂N
- **Référentiel du projet :** 0,7042 g MS/g COD ; plage [0,65 ; 0,75] g MS/g COD ; littérature, preuve C. Source : matière volatile 1/1,42 (Ash=0) ; cendres explicites dans water.x_min — utilisé seulement si xmin_on=1
- **Au minimum (0,3521) :** aucun effet visible
- **Au maximum (1,056) :** aucun effet visible
- **Place dans le code :** défini `env.py:66` ; utilisé `env.py:149`, `engine.py:378`, `385`, `420` et 7 autres lignes
- **À savoir :** Valeur classique du traitement des eaux.

#### `env.conv_COD_MS` ✅

- **À quoi il sert :** Conversion DCO → matière sèche.
- **Valeur dans l'app :** 0,873 ; plage de l'app : 0,4365 à 1,31 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,42 à 1,48 g DCO par g de matière volatile (résumé de recherche seulement)
- **Référence :** [DCO par gramme de matière volatile, boues activées](https://open.uct.ac.za/items/c7d52357-6969-4c3f-bb65-fc3e7f4f2016)
- **Référentiel du projet :** 0,873 g MS/g COD ; plage [0,85 ; 0,9] g MS/g COD ; littérature, preuve C. Source : R2 M5 : 1/[1,42(1-Ash_floc)] — conversion COD -> TSS pour alpha_tss_k
- **Au minimum (0,4365) :** aucun effet visible
- **Au maximum (1,31) :** aucun effet visible
- **Place dans le code :** défini `env.py:67` ; utilisé `env.py:149`, `engine.py:379`, `386`, `420` et 7 autres lignes
- **À savoir :** 0,873 = 1/1,42 divisé par 0,81 : cela suppose 19 % de cendres dans le floc. Sert seulement si xmin_on = off.

#### `env.xmin_on` ⚙️

- **À quoi il sert :** Compter la matière minérale dans les MES.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve B. Source : commutateur TSS VSS+X_min (ADR-0039)
- **Si on le met sur off :** aucun effet visible
- **Place dans le code :** défini `env.py:68` ; utilisé `env.py:149`, `165`, `203`, `engine.py:379` et 11 autres lignes
