### 3.5 Algues et lumière

#### `bio.mu_max_ALG` ✅

- **À quoi il sert :** Croissance maximale des algues à 20 °C (1/j).
- **Valeur dans l'app :** 1,5 ; plage de l'app : 0,75 à 2,25 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,0 à 2,0 /j ; 1,23 dans un modèle de rivière
- **Référence :** [Cornell, chapitre 12, modèles de qualité de l'eau](https://ecommons.cornell.edu/bitstream/handle/1813/2804/12_chapter12.pdf?sequence=9&isAllowed=y) ; [Modèle de la rivière Aroostook, Maine DEP 2004](https://www.maine.gov/dep/water/monitoring/rivers_and_streams/modelinganddatareports/aroostook/Aroostook%20River%202004%20Modeling%20Report.pdf)
- **Livre, thèses et article lus :** 1,5 /j, de 1,0 à 2,0 (manuel 28)
- **Référentiel du projet :** 1,5 /j ; plage [1 ; 2,5] /j ; littérature, preuve C. Source : R2 M5-BIS — croissance max microalgues ; non calibré
- **Au minimum (0,75) :** poids final 491 g (−1,6 %)
- **Au maximum (2,25) :** poids final 521 g (+4,5 %) ; MES moyennes 264 ; marge 2316
- **Place dans le code :** défini `biology.py:130` ; utilisé `biology.py:397`

#### `bio.K_N_ALG` ✅

- **À quoi il sert :** Affinité des algues pour l'azote (mg N/L).
- **Valeur dans l'app :** 0,02 (avant : 0,5)
- **Plage publiée :** 0,001 à 0,15 mg/L
- **Référence :** [Modèle de la rivière Aroostook, Maine DEP 2004](https://www.maine.gov/dep/water/monitoring/rivers_and_streams/modelinganddatareports/aroostook/Aroostook%20River%202004%20Modeling%20Report.pdf) ; [Calage de la croissance des algues, MDPI 2018](https://mdpi.com/2077-1312/6/4/137/htm)
- **Livre, thèses et article lus :** 0,01 à 0,02 mg N/L ; une autre source du manuel donne 50 à 200 µg NO₃/L, soit 0,01 à 0,045 mg N/L (manuel 28)
- **Référentiel du projet :** 0,5 g N/m3 ; plage [0,1 ; 2] g N/m3 ; littérature, preuve C. Source : R2 M5-BIS — demi-saturation N (TAN + NO3)
- **Au minimum (0,25) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Au maximum (0,75) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Place dans le code :** défini `biology.py:131` ; utilisé `biology.py:397`
- **À savoir :** Avant : 0,5.

#### `bio.K_CO2_ALG` ✅

- **À quoi il sert :** Affinité des algues pour le CO2.
- **Valeur dans l'app :** 0,03 (avant : 0,5)
- **Plage publiée :** 1 à 12,5 µmol/L de CO₂, soit 0,012 à 0,15 g C/m³ (conversion faite ici) ; Chlorella 2,5 et Scenedesmus 2,0 µmol/L (résumé de recherche seulement)
- **Référence :** [Ji et al. 2017, algues et CO₂, tableau 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5853874/table/T2)
- **Référentiel du projet :** 0,5 g C/m3 ; plage [0,2 ; 1] g C/m3 ; littérature, preuve C. Source : R2 M5-BIS — CO2 libre (spéciation Alk+DIC), pas le DIC total
- **Au minimum (0,25) :** (mesuré avec l'ancien modèle) poids final 515 g (+3,4 %) ; marge 2251
- **Au maximum (0,75) :** (mesuré avec l'ancien modèle) poids final 494 g (−0,92 %)
- **Place dans le code :** défini `biology.py:132` ; utilisé `biology.py:397`
- **À savoir :** Avant : 0,5. Changé avec `bio.k_light_tss`.

#### `bio.K_I_ALG` ✅

- **À quoi il sert :** Lumière de saturation des algues.
- **Valeur dans l'app :** 100 ; plage de l'app : 50 à 150 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 125 W/m²
- **Référence :** [Calage de la croissance des algues, MDPI 2018](https://mdpi.com/2077-1312/6/4/137/htm)
- **Référentiel du projet :** 100 µmol/m2/s ; plage [50 ; 200] µmol/m2/s ; littérature, preuve C. Source : R2 M5-BIS — demi-saturation lumineuse
- **Au minimum (50) :** poids final 522 g (+4,7 %) ; MES moyennes 266 ; marge 2332
- **Au maximum (150) :** poids final 493 g (−1 %)
- **Place dans le code :** défini `biology.py:133` ; utilisé `biology.py:398`

#### `bio.K_PO4_alg` ✅

- **À quoi il sert :** Affinité des algues pour le PO4 (mg P/L).
- **Valeur dans l'app :** 0,02 ; plage de l'app : 0,01 à 0,03 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,001 à 0,05 mg/L
- **Référence :** [Modèle de la rivière Aroostook, Maine DEP 2004](https://www.maine.gov/dep/water/monitoring/rivers_and_streams/modelinganddatareports/aroostook/Aroostook%20River%202004%20Modeling%20Report.pdf) ; [Calage de la croissance des algues, MDPI 2018](https://mdpi.com/2077-1312/6/4/137/htm)
- **Livre, thèses et article lus :** 0,001 à 0,005 ou 0,02 à 0,07 mg P/L selon la source citée (manuel 28) : 0,02 est dans la plage
- **Référentiel du projet :** 0,02 g P/m3 ; plage [0 ; 0,5] g P/m3 ; littérature, preuve B. Source : R2 M5-BIS (Chapra 1997 / Eppley) — demi-saturation orthophosphates du phytoplancton/algues BFT — co-limitation Monod PO4/(K_PO4_alg+PO4) sur la photosynthèse algale (TAN et NO3) ; 0 = désactivée
- **Au minimum (0,01) :** aucun effet visible
- **Au maximum (0,03) :** aucun effet visible
- **Place dans le code :** défini `biology.py:134` ; utilisé `biology.py:399`

#### `bio.Q_10_ALG` ✅

- **À quoi il sert :** Effet de la température sur les algues (Q10).
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,88 (Eppley 1972 et Bissinger 2008) ; 2,08 (Goldman et Carpenter 1974) (résumé de recherche seulement)
- **Référence :** [Bissinger et al. 2008, température et croissance du phytoplancton](https://nora.nerc.ac.uk/id/eprint/5372/) ; [Eppley 1972, température et croissance du phytoplancton](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1972/704/eppley.pdf)
- **Référentiel du projet :** 2 ; plage [1,5 ; 2,5] ; littérature, preuve C. Source : R2 M5-BIS — Q10 algues, référence 20 °C
- **Au minimum (1) :** poids final 491 g (−1,4 %)
- **Au maximum (3) :** poids final 513 g (+3 %) ; marge 2246
- **Place dans le code :** défini `biology.py:135` ; utilisé `biology.py:398`
- **À savoir :** 2 est entre les deux valeurs. Mesures sur des algues de mer.

#### `bio.T_opt_alg_hi` 🟡

- **À quoi il sert :** Température au-delà de laquelle les algues freinent (°C).
- **Valeur dans l'app :** 35 ; plage de l'app : 30 à 40 (exploratoire ±5 °C (non validée))
- **Plage publiée :** meilleure température : 20 à 30 °C ; Chlorella vulgaris freinée au-dessus de 30 °C (résumé de recherche seulement)
- **Référence :** [Température, lumière et croissance des algues, revue](https://www.jlakes.org/config/hpkx/news_category/2016-03-22/1-s2.0-S1364032115004839-main.pdf) ; [Conditions de culture de Chlorella vulgaris](https://www.researchgate.net/publication/289881354_Effects_of_Culture_Conditions_on_Growth_and_Biochemical_Profile_of_Chlorella_Vulgaris)
- **Livre, thèses et article lus :** meilleure température : Chlorella 30 ± 4,8 °C, Scenedesmus 29,4 ± 3 °C ; C. vulgaris 28,9 °C, C. sorokiniana 36,7 °C (article 26). 35 °C est dans le haut de la plage
- **Au minimum (30) :** aucun effet visible
- **Au maximum (40) :** valeur refusée par l'app (T_max_alg (40.0) doit être > T_opt_alg_hi (40.0)
- **Place dans le code :** défini `biology.py:136` ; utilisé `biology.py:183`, `184`, `373`, `374`
- **À savoir :** L'app ne freine les algues qu'à partir de 35 °C : trop haut pour les espèces courantes, possible pour Chlorella sorokiniana, qui pousse encore vite à 40 °C.

#### `bio.T_max_alg` ✅

- **À quoi il sert :** Température qui arrête les algues (°C).
- **Valeur dans l'app :** 40 ; plage de l'app : 35 à 45 (exploratoire ±5 °C (non validée))
- **Plage publiée :** 26 à 42 °C selon l'espèce de Chlorella ; 38 à 42 °C pour C. sorokiniana ; 35 à 38 °C pour C. vulgaris (résumé de recherche seulement)
- **Référence :** [Limites hautes de température de 14 Chlorella](https://link.springer.com/article/10.1007/BF02418020) ; [Conditions de culture de Chlorella vulgaris](https://www.researchgate.net/publication/289881354_Effects_of_Culture_Conditions_on_Growth_and_Biochemical_Profile_of_Chlorella_Vulgaris) ; [Étude de cas Chlorella vulgaris, UPM](https://oa.upm.es/89116/1/10360326.pdf)
- **Livre, thèses et article lus :** arrêt de la croissance : Chlorella 41,2 ± 6,1 °C, Scenedesmus 42,1 ± 6,3 °C (article 26) : 40 °C est confirmé
- **Au minimum (35) :** valeur refusée par l'app (T_max_alg (35.0) doit être > T_opt_alg_hi (35.0)
- **Au maximum (45) :** aucun effet visible
- **Place dans le code :** défini `biology.py:137` ; utilisé `biology.py:183`, `184`, `374`
- **À savoir :** 40 °C convient aux algues qui supportent la chaleur.

#### `bio.b_ALG` ✅

- **À quoi il sert :** Mortalité des algues (1/j).
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0 à 0,25 /j (plus 0,05–0,5 de respiration)
- **Référence :** [Modèle de la rivière Aroostook, Maine DEP 2004](https://www.maine.gov/dep/water/monitoring/rivers_and_streams/modelinganddatareports/aroostook/Aroostook%20River%202004%20Modeling%20Report.pdf)
- **Référentiel du projet :** 0,1 /j ; plage [0,05 ; 0,2] /j ; littérature, preuve C. Source : R2 M5-BIS — lyse/minéralisation continue (jour et nuit)
- **Au minimum (0,05) :** poids final 510 g (+2,4 %) ; marge 2208
- **Au maximum (0,15) :** poids final 493 g (−1,1 %)
- **Place dans le code :** défini `biology.py:138` ; utilisé `biology.py:404`, `405`

#### `bio.k_light_bg` 🟡

- **À quoi il sert :** Atténuation de la lumière par l'eau claire (1/m).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 /m (modèle de rivière) (résumé de recherche seulement)
- **Référence :** [QUAL2K, étude de cas en Irak](https://ijce.uoanbar.edu.iq/ijce/article/download/169/169)
- **Référentiel du projet :** 0,5 1/m ; plage [0 ; 3] 1/m ; littérature, preuve B. Source : extinction lumineuse de fond d'une eau claire/colorée (Kirk 1994 ; Chapra 1997) — coefficient de base sans solides ; kd = k_bg + k_TSS·TSS
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `biology.py:139` ; utilisé `biology.py:395`
- **À savoir :** 0,5 est plus sombre. Aucun effet visible de 0,25 à 0,75.

#### `bio.k_light_tss` 🟡

- **À quoi il sert :** Atténuation de la lumière par les MES (m²/g).
- **Valeur dans l'app :** 0,174 (avant : 0,005)
- **Plage publiée :** matière organique morte : 0,008 à 0,174 m²/g (0,174 retenu) ; particules minérales : 0,019 à 0,137 ; Chlorella : environ 0,2 ; particules en mer : 0,05 à 1,5 (résumé de recherche seulement)
- **Référence :** [Atténuation de la lumière par les particules (mer)](https://www.vliz.be/imisdocs/publications/ocrd/229784.pdf) ; [Modèle de culture de Chlorella, lumière](https://arxiv.org/pdf/2108.10009) ; [QUAL2K, rivière Yellowstone, Montana DEQ 2013](https://deq.mt.gov/files/Water/WQPB/Standards/PDF/LowerYellowstoneModel2013/WQPBDMSTECH22FinalCombo.pdf)
- **Référentiel du projet :** 0,005 m2/g MS ; plage [0 ; 0,05] m2/g MS ; hypothèse, preuve C. Source : extinction spécifique des solides en suspension (Kirk 1994 ; Chapra 1997 ; Weiskerger et al. 2018)
- **Au minimum (0,0025) :** (mesuré avec l'ancien modèle) poids final 504 g (+1,1 %)
- **Au maximum (0,0075) :** (mesuré avec l'ancien modèle) poids final 495 g (−0,6 %)
- **Place dans le code :** défini `biology.py:140` ; utilisé `biology.py:395`
- **À savoir :** Avant : 0,005. Valeur de rivière, aucune mesure trouvée sur du biofloc. Changé avec `bio.K_CO2_ALG`.
