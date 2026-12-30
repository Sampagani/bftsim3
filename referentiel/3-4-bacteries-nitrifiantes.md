### 3.4 Bactéries nitrifiantes

Elles changent l'ammoniac en nitrite, puis en nitrate.

#### `bio.k_probiotic_nit` 🟡

- **À quoi il sert :** Accélération des bactéries nitrifiantes par facteur 10 de probiotique.
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (0,05) :** aucun effet visible
- **Au maximum (0,15) :** aucun effet visible
- **Place dans le code :** défini `biology.py:77` ; utilisé `biology.py:345`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée. Vingt-six essais sur tilapia reçus le 30 décembre 2026 ; voir `CATALOGUE_ETUDES_PROBIOTIQUES.md` : S011 est le seul essai qui ensemence un biofiltre de RAS avec un consortium de *Bacillus* et mesure la nitrification. Il **ne trouve aucune différence** sur TAN, NH₃, NO₂ et NO₃ ; seules l'alcalinité, le pH et les solides dissous changent, et les écarts de croissance restent des tendances (p entre 0,067 et 0,073). Un travail cité par S011 obtient en revanche moins de nitrite avec *Nitrosomonas* et *Nitrobacter*, à 1,5 mg/L : l'effet, s'il existe, viendrait de souches nitrifiantes, pas de *Bacillus*.

#### `bio.mu_max_AOB` ✅

- **À quoi il sert :** Croissance maximale des bactéries qui changent l'ammoniac en nitrite, à 20 °C (1/j).
- **Valeur dans l'app :** 0,85 ; plage de l'app : 0,64 à 1,06 (étude de sensibilité)
- **Plage publiée :** 0,2 à 1,0 (ASM1) ; 0,57 ; 0,24 à 2,1 selon les études
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters) ; [Facteurs de croissance des AOB et NOB](https://pubmed.ncbi.nlm.nih.gov/21345481/)
- **Référentiel du projet :** 0,85 1/d ; plage [0,6 ; 1,1] 1/d ; littérature, preuve B. Source : R2 tableau M5 — Henze (2000) via R2
- **Au minimum (0,64) :** aucun effet visible
- **Au maximum (1,06) :** aucun effet visible
- **Place dans le code :** défini `biology.py:101` ; utilisé `biology.py:376`

#### `bio.K_NH4_AOB` ✅

- **À quoi il sert :** Affinité des AOB pour le TAN (mg N/L).
- **Valeur dans l'app :** 0,7 ; plage de l'app : 0,35 à 1,05 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,75 à 1,0 (ASM1) ; 9,1 en granules
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters) ; [Cinétique AOB/NOB en granules (2009)](https://link.springer.com/article/10.1007/s00253-009-2011-y)
- **Référentiel du projet :** 0,7 g N/m3 ; plage [0,4 ; 1,2] g N/m3 ; littérature, preuve B. Source : R2 tableau M5 — Hargreaves (2006) via R2
- **Au minimum (0,35) :** aucun effet visible
- **Au maximum (1,05) :** aucun effet visible
- **Place dans le code :** défini `biology.py:102` ; utilisé `biology.py:377`

#### `bio.K_O2_AOB` ✅

- **À quoi il sert :** Affinité des AOB pour l'O2 (mg/L).
- **Valeur dans l'app :** 0,9 ; plage de l'app : 0,45 à 1,35 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,4 à 2
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters)
- **Référentiel du projet :** 0,9 g O2/m3 ; plage [0,5 ; 1,5] g O2/m3 ; littérature, preuve B. Source : R2 tableau M5 — Ebeling (2006) via R2
- **Au minimum (0,45) :** aucun effet visible
- **Au maximum (1,35) :** aucun effet visible
- **Place dans le code :** défini `biology.py:103` ; utilisé `biology.py:377`

#### `bio.Y_AOB` 🟡

- **À quoi il sert :** Rendement des AOB.
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,21 (granules) ; 0,24 pour les deux étapes
- **Référence :** [Cinétique AOB/NOB en granules (2009)](https://link.springer.com/article/10.1007/s00253-009-2011-y) ; [Koch et al. 2000, calage d'ASM3 (Suisse)](https://ethz.ch/content/dam/ethz/special-interest/baug/ifu/water-management-dam/documents/education/Lectures/UWM3/koch_et_al_2000.pdf)
- **Référentiel du projet :** 0,15 g COD/g N ; plage [0,1 ; 0,2] g COD/g N ; littérature, preuve C. Source : R2 tableau M5 — Henze (2000) via R2 ; sert seulement à dériver r_max en L0
- **Au minimum (0,075) :** aucun effet visible
- **Au maximum (0,225) :** aucun effet visible
- **Place dans le code :** défini `biology.py:104` ; utilisé `biology.py:223`

#### `bio.b_AOB` 🟡

- **À quoi il sert :** Mortalité des AOB (1/j).
- **Valeur dans l'app :** 0,08 ; plage de l'app : 0,04 à 0,12 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,05 à 0,15 (ASM3) ; 0,22 à 0,28 mesuré en aérobie
- **Référence :** [Thèse, Université technique d'Istanbul (valeurs ASM3)](https://polen.itu.edu.tr/server/api/core/bitstreams/6756361b-04f7-4bab-82bb-712f704f2019/content) ; [Mortalité AOB/NOB selon l'aération](https://www.researchgate.net/publication/287348351_Role_of_solids_retention_time_and_alternating_aerobic-anoxic_conditions_in_the_selection_of_nitrifying_biomass_in_activated_sludge_systems)
- **Référentiel du projet :** 0,08 1/d ; plage [0,04 ; 0,12] 1/d ; littérature, preuve B. Source : R2 tableau M5 — Henze (2000) via R2 ; lyse minéralisée (pas de X_I en L0)
- **Au minimum (0,04) :** aucun effet visible
- **Au maximum (0,12) :** aucun effet visible
- **Place dans le code :** défini `biology.py:105` ; utilisé `biology.py:383`

#### `bio.mu_max_NOB` ✅

- **À quoi il sert :** Croissance maximale des bactéries nitratantes NOB (1/j).
- **Valeur dans l'app :** 0,75 ; plage de l'app : 0,375 à 1,125 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,18 à 2,6 /j selon les études
- **Référence :** [Facteurs de croissance des AOB et NOB](https://pubmed.ncbi.nlm.nih.gov/21345481/)
- **Référentiel du projet :** 0,75 1/d ; plage [0,5 ; 0,95] 1/d ; littérature, preuve B. Source : R2 tableau M5 — Henze (2000) via R2
- **Au minimum (0,375) :** nitrite max 0,281
- **Au maximum (1,125) :** aucun effet visible
- **Place dans le code :** défini `biology.py:106` ; utilisé `biology.py:379`

#### `bio.K_NO2_NOB` 🟡

- **À quoi il sert :** Affinité des NOB pour le NO2 (mg N/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 4,85 en granules
- **Référence :** [Cinétique AOB/NOB en granules (2009)](https://link.springer.com/article/10.1007/s00253-009-2011-y)
- **Livre, thèses et article lus :** 1,3 mg N/L à 20 °C et 2,7 à 25 °C : plus haut que l'app (article 17)
- **Référentiel du projet :** 0,5 g N/m3 ; plage [0,25 ; 0,9] g N/m3 ; littérature, preuve B. Source : R2 tableau M5 — Hargreaves (2006) via R2
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** nitrite max 0,173
- **Place dans le code :** défini `biology.py:107` ; utilisé `biology.py:380`
- **À savoir :** En granules la diffusion freine : valeur publiée trop haute pour un floc libre.

#### `bio.K_O2_NOB` ✅

- **À quoi il sert :** Affinité des NOB pour l'O2 (mg/L).
- **Valeur dans l'app :** 1,2 ; plage de l'app : 0,6 à 1,8 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,4 à 2
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters)
- **Référentiel du projet :** 1,2 g O2/m3 ; plage [0,8 ; 2] g O2/m3 ; littérature, preuve B. Source : R2 tableau M5 — Henze (2000) via R2
- **Au minimum (0,6) :** aucun effet visible
- **Au maximum (1,8) :** aucun effet visible
- **Place dans le code :** défini `biology.py:108` ; utilisé `biology.py:380`

#### `bio.Y_NOB` ✅

- **À quoi il sert :** Rendement des NOB.
- **Valeur dans l'app :** 0,06 ; plage de l'app : 0,03 à 0,09 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,05
- **Référence :** [Cinétique AOB/NOB en granules (2009)](https://link.springer.com/article/10.1007/s00253-009-2011-y)
- **Référentiel du projet :** 0,06 g COD/g N ; plage [0,04 ; 0,09] g COD/g N ; littérature, preuve C. Source : R2 tableau M5 — Henze (2000) via R2 ; sert seulement à dériver r_max en L0
- **Au minimum (0,03) :** aucun effet visible
- **Au maximum (0,09) :** aucun effet visible
- **Place dans le code :** défini `biology.py:109` ; utilisé `biology.py:228`

#### `bio.b_NOB` 🟡

- **À quoi il sert :** Mortalité des NOB (1/j).
- **Valeur dans l'app :** 0,07 ; plage de l'app : 0,035 à 0,105 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,05 à 0,15 (ASM3) ; 0,22 à 0,28 mesuré en aérobie
- **Référence :** [Thèse, Université technique d'Istanbul (valeurs ASM3)](https://polen.itu.edu.tr/server/api/core/bitstreams/6756361b-04f7-4bab-82bb-712f704f2019/content) ; [Mortalité AOB/NOB selon l'aération](https://www.researchgate.net/publication/287348351_Role_of_solids_retention_time_and_alternating_aerobic-anoxic_conditions_in_the_selection_of_nitrifying_biomass_in_activated_sludge_systems)
- **Référentiel du projet :** 0,07 1/d ; plage [0,03 ; 0,1] 1/d ; littérature, preuve B. Source : R2 tableau M5 — Henze (2000) via R2 ; lyse minéralisée (pas de X_I en L0)
- **Au minimum (0,035) :** aucun effet visible
- **Au maximum (0,105) :** nitrite max 0,188
- **Place dans le code :** défini `biology.py:110` ; utilisé `biology.py:387`

#### `bio.K_ALK` 🟡

- **À quoi il sert :** Besoin d'alcalinité de la nitrification (meq/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 pour les bactéries du floc ; 0,5 connu pour les nitrifiantes
- **Référence :** [Thèse, Université technique d'Istanbul (valeurs ASM3)](https://polen.itu.edu.tr/server/api/core/bitstreams/6756361b-04f7-4bab-82bb-712f704f2019/content)
- **Référentiel du projet :** 0,5 eq/m3 ; plage [0,3 ; 0,8] eq/m3 ; littérature, preuve B. Source : R2 tableau M5 (K_ALK = 25 g CaCO3/m³ = 0,5 éq/m³) — Timmons & Ebeling (2010) ; stoppe la nitrification quand l'alcalinité s'épuise
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `biology.py:111` ; utilisé `biology.py:377`
- **À savoir :** La valeur 0,5 vient des manuels, non retrouvée dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.K_PO4_nit` 🟡

- **À quoi il sert :** Affinité des nitrifiantes pour le PO4 (mg P/L).
- **Valeur dans l'app :** 0,01 ; plage de l'app : 0,005 à 0,015 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,01 : valeur connue des modèles ASM
- **Référentiel du projet :** 0,01 g P/m3 ; plage [0 ; 0,5] g P/m3 ; littérature, preuve A. Source : Henze et al. (1999) ASM2d — demi-saturation orthophosphates des autotrophes nitrifiants (IWA STR n°9) — co-limitation Monod PO4/(K_PO4_nit+PO4) sur AOB et NOB ; 0 = désactivée
- **Au minimum (0,005) :** aucun effet visible
- **Au maximum (0,015) :** aucun effet visible
- **Place dans le code :** défini `biology.py:112` ; utilisé `biology.py:378`, `381`
- **À savoir :** Valeur des manuels, non retrouvée dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.theta_nit` ✅

- **À quoi il sert :** Correction de la nitrification AOB avec la température.
- **Valeur dans l'app :** 1,08
- **Plage publiée :** 1,079 (RAS, 6–30 °C) ; 1,062 (20–35 °C) ; jusqu'à 1,10
- **Référence :** [Température et nitrification en RAS (DTU)](https://orbit.dtu.dk/en/publications/impact-of-temperature-on-ammonium-and-nitrite-removal-rates-in-ra/) ; [Température et ammoniac libre sur la nitrification](https://www.sciencedirect.com/science/article/abs/pii/S1359511307003054)
- **Référentiel du projet (`theta_aob`) :** 1,08 ; hypothèse, preuve C. Source : coefficient d'Arrhenius nitrification usuel
- **Au minimum (1,062) :** aucun effet visible
- **Au maximum (1,1) :** aucun effet visible
- **Place dans le code :** défini `biology.py:113` ; utilisé `biology.py:369`

#### `bio.theta_nit_NOB` ✅

- **À quoi il sert :** Correction de la nitrification NOB avec la température.
- **Valeur dans l'app :** 1,06
- **Plage publiée :** 1,054 (RAS) ; jusqu'à 1,098
- **Référence :** [Température et nitrification en RAS (DTU)](https://orbit.dtu.dk/en/publications/impact-of-temperature-on-ammonium-and-nitrite-removal-rates-in-ra/)
- **Référentiel du projet (`theta_nob`) :** 1,08 ; hypothèse, preuve C. Source : coefficient d'Arrhenius nitrification usuel
- **Au minimum (1,05) :** aucun effet visible
- **Au maximum (1,1) :** aucun effet visible
- **Place dans le code :** défini `biology.py:114` ; utilisé `biology.py:370`

#### `bio.T_ref_nit` 📐

- **À quoi il sert :** Température de référence de la nitrification (°C).
- **Valeur dans l'app :** 20 ; plage de l'app : 15 à 25 (exploratoire ±5 °C (non validée))
- **Plage publiée :** 20 °C : convention
- **Référentiel du projet (`T_ref_C`) :** 20 °C ; hypothèse, preuve C. Source : référence de la loi d'Arrhenius θ^(T−T_ref)
- **Au minimum (15) :** aucun effet visible
- **Au maximum (25) :** aucun effet visible
- **Place dans le code :** défini `biology.py:115` ; utilisé `biology.py:369`, `370`

#### `bio.T_opt_nit_hi` 🟡

- **À quoi il sert :** Température au-delà de laquelle la nitrification freine (°C).
- **Valeur dans l'app :** 34 ; plage de l'app : 29 à 39 (exploratoire ±5 °C (non validée))
- **Plage publiée :** meilleure nitrification entre 30 et 38 °C selon les sources (résumé de recherche seulement)
- **Référence :** résumés de recherche sur la nitrification en eau chaude ; aucune page précise n'a pu être vérifiée, donc aucun lien n'est donné ici
- **Au minimum (29) :** aucun effet visible
- **Au maximum (39) :** aucun effet visible
- **Place dans le code :** défini `biology.py:116` ; utilisé `biology.py:181`, `182`, `371`, `372`
- **À savoir :** Pages exactes à confirmer, donc pas de lien.

#### `bio.T_max_nit` 🟡

- **À quoi il sert :** Température qui arrête la nitrification (°C).
- **Valeur dans l'app :** 42 ; plage de l'app : 37 à 47 (exploratoire ±5 °C (non validée))
- **Plage publiée :** nitrification très lente au-dessus de 40 °C et sous 5 °C (résumé de recherche seulement)
- **Référence :** [Bactéries nitrifiantes, pH et température (synthèse)](https://taylorandfrancis.com/knowledge/Engineering_and_technology/Biomedical_engineering/Nitrifying_bacteria)
- **Au minimum (37) :** aucun effet visible
- **Au maximum (47) :** aucun effet visible
- **Place dans le code :** défini `biology.py:117` ; utilisé `biology.py:181`, `182`, `372`
- **À savoir :** 42 °C est cohérent. Hors de la plage de travail, 23 à 32 °C.

#### `bio.K_I_FA_AOB` ✅

- **À quoi il sert :** Inhibition des AOB par l'ammoniac libre.
- **Valeur dans l'app :** 35 ; plage de l'app : 17,5 à 52,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 10 à 150 mg/L
- **Référence :** [Anthonisen et al. 1976](https://pubmed.ncbi.nlm.nih.gov/948105/)
- **Référentiel du projet :** 35 g N/m3 ; plage [10 ; 150] g N/m3 ; littérature, preuve B. Source : R2 tableau M5 (Anthonisen 1976) — inhibition NH3 libre sur AOB
- **Au minimum (17,5) :** aucun effet visible
- **Au maximum (52,5) :** aucun effet visible
- **Place dans le code :** défini `biology.py:118` ; utilisé `biology.py:376`

#### `bio.K_I_FA_NOB` ✅

- **À quoi il sert :** Inhibition des NOB par l'ammoniac libre.
- **Valeur dans l'app :** 0,35 ; plage de l'app : 0,175 à 0,525 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 à 1,0 mg/L
- **Référence :** [Anthonisen et al. 1976](https://pubmed.ncbi.nlm.nih.gov/948105/)
- **Référentiel du projet :** 0,35 g N/m3 ; plage [0,1 ; 1] g N/m3 ; littérature, preuve B. Source : R2 tableau M5 (Anthonisen 1976) — inhibition NH3 libre sur NOB
- **Au minimum (0,175) :** aucun effet visible
- **Au maximum (0,525) :** aucun effet visible
- **Place dans le code :** défini `biology.py:119` ; utilisé `biology.py:379`

#### `bio.K_I_FNA` ✅

- **À quoi il sert :** Inhibition par l'acide nitreux libre.
- **Valeur dans l'app :** 0,03 ; plage de l'app : 0,015 à 0,045 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** bactéries à nitrite : effet dès 0,02 mg/L, arrêt entre 0,023 et 0,24 mg/L ; Anthonisen 1976 : 0,22 à 2,8 mg/L (toute la nitrification) (résumé de recherche seulement)
- **Référence :** [Anthonisen et al. 1976](https://pubmed.ncbi.nlm.nih.gov/948105/) ; [Acide nitreux libre et bactéries à nitrite, étude de 2019 qui cite Vadivelu](https://wsws.ijournals.cn/wswxtbcn/article/pdf/tb19081927)
- **Référentiel du projet :** 0,03 g N/m3 ; plage [0,015 ; 0,06] g N/m3 ; littérature, preuve B. Source : R2 tableau M5 (Anthonisen 1976) — inhibition HNO2 libre sur NOB
- **Au minimum (0,015) :** aucun effet visible
- **Au maximum (0,045) :** aucun effet visible
- **Essai à 0,22 :** aucun effet visible
- **Place dans le code :** défini `biology.py:120` ; utilisé `biology.py:379`
- **À savoir :** Classé à tort hors plage : 0,22 à 2,8 vaut pour toute la nitrification. Dans l'app, ce réglage ne freine que les bactéries à nitrite, plus fragiles : 0,03 convient.

#### `bio.pH_lo_nit` 🟡

- **À quoi il sert :** PH sous lequel la nitrification ralentit.
- **Valeur dans l'app :** 6,5 ; plage de l'app : 6 à 7 (exploratoire ±0,5 pH (non validée))
- **Plage publiée :** meilleure activité de 7,8 à 8,9, ou de 7 à 8 selon les sources (résumé de recherche seulement)
- **Référence :** [Bactéries nitrifiantes, pH et température (synthèse)](https://taylorandfrancis.com/knowledge/Engineering_and_technology/Biomedical_engineering/Nitrifying_bacteria)
- **Référentiel du projet :** 6,5 ; plage [5,5 ; 7,5] ; littérature, preuve B. Source : R2 §5,4 — inhibition acide de la nitrification (demi-inhibition) — pH de demi-inhibition acide ; optima publiés AOB 8,2±0,3 / NOB 7,9±0,4 (Park et al. 2007)
- **Au minimum (6) :** aucun effet visible
- **Au maximum (7) :** aucun effet visible
- **Place dans le code :** défini `biology.py:121` ; utilisé `biology.py:188`, `189`, `375`
- **À savoir :** Les sources donnent la zone favorable, pas le début du frein.

#### `bio.pH_hi_nit` 🟡

- **À quoi il sert :** PH au-dessus duquel la nitrification ralentit.
- **Valeur dans l'app :** 9 ; plage de l'app : 8,5 à 9,5 (exploratoire ±0,5 pH (non validée))
- **Plage publiée :** meilleure activité de 7,8 à 8,9, ou de 7 à 8 selon les sources (résumé de recherche seulement)
- **Référence :** [Bactéries nitrifiantes, pH et température (synthèse)](https://taylorandfrancis.com/knowledge/Engineering_and_technology/Biomedical_engineering/Nitrifying_bacteria)
- **Référentiel du projet :** 9 ; plage [8 ; 10] ; littérature, preuve B. Source : R2 §5,4 — inhibition alcaline de la nitrification (demi-inhibition) — pH de demi-inhibition basique ; la cloche est normalisée à 1 au milieu (6,5+9,0)/2 = 7,75
- **Au minimum (8,5) :** aucun effet visible
- **Au maximum (9,5) :** aucun effet visible
- **Place dans le code :** défini `biology.py:122` ; utilisé `biology.py:188`, `189`, `375`
- **À savoir :** Les sources donnent la zone favorable, pas le début du frein.

#### `bio.n_hill_fa` ⬜

- **À quoi il sert :** Forme de l'inhibition par l'ammoniac libre.
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel consolidé :** 2 (exposant de l'éq. 5.6, Anthonisen 1976)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:148` ; utilisé `biology.py:376`
