### 3.3 Bactéries du floc (hétérotrophes)

Elles mangent le carbone et fabriquent le floc.

#### `bio.mu_max_H` ✅

- **À quoi il sert :** Croissance maximale des bactéries du floc (1/j).
- **Valeur dans l'app :** 4,8 ; plage de l'app : 3,6 à 6 (étude de sensibilité)
- **Plage publiée :** 3,0 à 6,0 /j
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters)
- **Référentiel du projet :** 3,4 /j ; plage [3,4 ; 6,5] /j ; littérature, preuve D. Source : R2 M5 — Henze (2000) ; BFT = 4,80
- **Au minimum (3,6) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (6) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `biology.py:64` ; utilisé `biology.py:349`

#### `bio.K_S` ✅

- **À quoi il sert :** Affinité des hétérotrophes pour le substrat (g DCO/m³).
- **Valeur dans l'app :** 8 ; plage de l'app : 4 à 12 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 5 à 225 g DCO/m³ ; 20 par défaut dans ASM1
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters)
- **Référentiel du projet :** 8 g COD/m3 ; plage [2 ; 15] g COD/m3 ; littérature, preuve D. Source : R2 M5 — calibré BFT
- **Au minimum (4) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (12) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `biology.py:65` ; utilisé `biology.py:348`, `366`
- **À savoir :** 8 est dans le bas : bactéries très efficaces.

#### `bio.K_O2_H` 🟡

- **À quoi il sert :** Affinité des hétérotrophes pour l'O2 (mg/L).
- **Valeur dans l'app :** 0,2 ; plage de l'app : 0,1 à 0,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 et 0,5 : valeurs connues des modèles ASM
- **Référentiel du projet :** 0,2 g O2/m3 ; plage [0,1 ; 0,3] g O2/m3 ; littérature, preuve B. Source : R2 M5 — Henze (2000)
- **Au minimum (0,1) :** aucun effet visible
- **Au maximum (0,3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:66` ; utilisé `biology.py:349`
- **À savoir :** Valeurs des manuels, non retrouvées dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.K_NH4_H` 🟡

- **À quoi il sert :** Affinité des hétérotrophes pour le TAN (mg N/L).
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,01 (compilation Henze)
- **Référence :** [Thèse, Université technique d'Istanbul (valeurs ASM3)](https://polen.itu.edu.tr/server/api/core/bitstreams/6756361b-04f7-4bab-82bb-712f704f2019/content)
- **Référentiel du projet :** 0,15 g N/m3 ; plage [0,05 ; 0,3] g N/m3 ; littérature, preuve B. Source : R2 M5 — Ebeling (2006)
- **Au minimum (0,075) :** aucun effet visible
- **Au maximum (0,225) :** aucun effet visible
- **Place dans le code :** défini `biology.py:67` ; utilisé `biology.py:349`, `362`
- **À savoir :** Lecture incertaine du tableau.

#### `bio.K_PO4_het` 🟡

- **À quoi il sert :** Affinité des hétérotrophes pour le PO4 (mg P/L).
- **Valeur dans l'app :** 0,01 ; plage de l'app : 0,005 à 0,015 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,01 : valeur connue des modèles ASM
- **Référentiel du projet :** 0,01 g P/m3 ; plage [0 ; 0,5] g P/m3 ; littérature, preuve A. Source : Henze et al. (1999) ASM2d — demi-saturation orthophosphates des hétérotrophes (IWA STR n°9) — co-limitation Monod PO4/(K_PO4_het+PO4) sur la croissance aérobie et anoxique ; 0 = désactivée
- **Au minimum (0,005) :** aucun effet visible
- **Au maximum (0,015) :** aucun effet visible
- **Place dans le code :** défini `biology.py:68` ; utilisé `biology.py:350`, `362`, `366`
- **À savoir :** Valeur des manuels, non retrouvée dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.Y_H` ✅

- **À quoi il sert :** Rendement des hétérotrophes sur substrat (g biomasse/g DCO).
- **Valeur dans l'app :** 0,63 ; plage de l'app : 0,315 à 0,945 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,63 (ASM3) ; 0,67 (ASM1)
- **Référence :** [Koch et al. 2000, calage d'ASM3 (Suisse)](https://ethz.ch/content/dam/ethz/special-interest/baug/ifu/water-management-dam/documents/education/Lectures/UWM3/koch_et_al_2000.pdf) ; [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters)
- **Livre, thèses et article lus :** 40 à 60 % du carbone consommé devient bactérie (mesure en carbone, pas en DCO) (article 17)
- **Référentiel du projet :** 0,63 g COD/g COD ; plage [0,5 ; 0,71] g COD/g COD ; littérature, preuve C. Source : R2 M5 (mode ASM3 ; Ebeling = 0,708 pour carbone sans N) — substrat azoté -> ASM3 ; ADR-0007
- **Au minimum (0,315) :** poids final 425 g (−15 %) ; FCR 1,29 ; nitrate final 811 ; MES moyennes 219 ; bicarbonate 529 kg ; électricité 6,5 kWh/kg ; marge 1177. Avec carbone quotidien : poids final 612 g (−5,9 %) ; O₂ minimum 4,1 mg/L ; nitrite max 0,309 ; nitrate final 482 ; MES moyennes 421 ; bicarbonate 383 kg ; électricité 4,73 kWh/kg ; eau 54,1 m³ ; marge 2154
- **Au maximum (0,945) :** poids final 592 g (+19 %) ; FCR 1,08 ; nitrite max 0,209 ; nitrate final 458 ; MES moyennes 388 ; bicarbonate 380 kg ; électricité 4,66 kWh/kg ; eau 49,7 m³ ; marge 3249. Avec carbone quotidien : poids final 622 g (−4,3 %) ; FCR 1,08 ; O₂ minimum 4,8 mg/L ; NH₃ max 0,0993 ; nitrite max 0,351 ; nitrate final 0,0239 ; MES moyennes 542 ; carbone 2284 kg ; bicarbonate 3,12 kg ; eau 299 m³
- **Place dans le code :** défini `biology.py:69` ; utilisé `biology.py:198`

#### `bio.Y_H_mel` 🟡

- **À quoi il sert :** Rendement des hétérotrophes sur mélasse.
- **Valeur dans l'app :** 0,708 ; plage de l'app : 0,354 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,63 à 0,80 (ASM3)
- **Référence :** [Koch et al. 2000, calage d'ASM3 (Suisse)](https://ethz.ch/content/dam/ethz/special-interest/baug/ifu/water-management-dam/documents/education/Lectures/UWM3/koch_et_al_2000.pdf)
- **Référentiel du projet :** 0,708 g COD/g COD ; plage [0,65 ; 0,75] g COD/g COD ; littérature, preuve C. Source : R2 M5 (mode Ebeling, carbone sans N) — Ebeling (2006) ; reproduit 4,71 g O2/g N (ADR-0009)
- **Au minimum (0,354) :** aucun effet visible. Avec carbone quotidien : poids final 602 g (−7,3 %) ; O₂ minimum 3,9 mg/L ; nitrite max 0,245 ; nitrate final 462 ; MES moyennes 417 ; bicarbonate 383 kg ; électricité 4,84 kWh/kg ; eau 53,7 m³ ; marge 2091
- **Au maximum (1) :** aucun effet visible. Avec carbone quotidien : poids final 646 g (−0,6 %) ; O₂ minimum 4,6 mg/L ; NH₃ max 0,0567 ; nitrite max 0,919 ; nitrate final 63,6 ; bicarbonate 29,3 kg ; eau 239 m³
- **Place dans le code :** défini `biology.py:70` ; utilisé `biology.py:166`, `201`

#### `bio.f_EPS` ✅

- **À quoi il sert :** Part de la croissance bactérienne en EPS (exopolymères).
- **Valeur dans l'app :** 0,25 ; plage de l'app : 0,125 à 0,375 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 7–19 % de la matière volatile ; 10–40 % dans une revue
- **Référence :** [EPS des boues activées](https://www.sciencedirect.com/science/article/abs/pii/S0043135421009003) ; [Revue critique sur les EPS](https://www.researchgate.net/publication/317156422_Critical_review_of_EPS_production_synthesis_and_composition_for_sludge_flocculation)
- **Au minimum (0,125) :** poids final 515 g (+3,3 %) ; marge 2295. Avec carbone quotidien : poids final 682 g (+4,9 %) ; nitrite max 0,753 ; nitrate final 116 ; bicarbonate 107 kg ; marge 3058
- **Au maximum (0,375) :** poids final 482 g (−3,4 %) ; marge 1910. Avec carbone quotidien : poids final 616 g (−5,3 %) ; nitrite max 0,448 ; nitrate final 242 ; bicarbonate 268 kg ; électricité 4,63 kWh/kg ; marge 2379
- **Place dans le code :** défini `biology.py:71` ; utilisé `biology.py:166`, `198`, `201`

#### `bio.floc_seed_startup_d` 🟡

- **À quoi il sert :** Durée de l'ensemencement en floc au démarrage (j).
- **Valeur dans l'app :** 7 ; plage de l'app : 3,5 à 10,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** mise en route du floc : environ 30 jours
- **Référence :** [Démarrage du floc](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7241270/)
- **Au minimum (3,5) :** aucun effet visible
- **Au maximum (10,5) :** poids final 507 g (+1,8 %) ; MES moyennes 291
- **Place dans le code :** défini `biology.py:90` ; utilisé `engine.py:936`
- **À savoir :** 7 jours suppose un ensemencement avec un floc déjà mûr.

#### `bio.T_min_bact` 🟡

- **À quoi il sert :** Température minimale des bactéries (°C).
- **Valeur dans l'app :** 5 ; plage de l'app : 0 à 10 (exploratoire ±5 °C (non validée))
- **Plage publiée :** 10 à 45 °C pour les bactéries mésophiles
- **Référence :** [Bactéries mésophiles et température](https://link.springer.com/article/10.1007/s13201-020-1171-x)
- **Au minimum (0) :** aucun effet visible
- **Au maximum (10) :** aucun effet visible
- **Place dans le code :** défini `biology.py:91` ; utilisé `biology.py:335`, `338`

#### `bio.T_opt_bact` ✅

- **À quoi il sert :** Température optimale des bactéries (°C).
- **Valeur dans l'app :** 30 ; plage de l'app : 25 à 35 (exploratoire ±5 °C (non validée))
- **Plage publiée :** optimum 30 à 37 °C ; limite 45 °C
- **Référence :** [Bactéries mésophiles et température](https://link.springer.com/article/10.1007/s13201-020-1171-x)
- **Au minimum (25) :** aucun effet visible
- **Au maximum (35) :** poids final 502 g (+0,78 %)
- **Place dans le code :** défini `biology.py:92` ; utilisé `biology.py:338`, `339`

#### `bio.T_max_bact` ✅

- **À quoi il sert :** Température maximale des bactéries (°C).
- **Valeur dans l'app :** 42 ; plage de l'app : 37 à 47 (exploratoire ±5 °C (non validée))
- **Plage publiée :** optimum 30 à 37 °C ; limite 45 °C
- **Référence :** [Bactéries mésophiles et température](https://link.springer.com/article/10.1007/s13201-020-1171-x)
- **Au minimum (37) :** aucun effet visible
- **Au maximum (47) :** aucun effet visible
- **Place dans le code :** défini `biology.py:93` ; utilisé `biology.py:335`, `339`

#### `bio.b_T_bact` ⬜

- **À quoi il sert :** Forme de la courbe de température des bactéries.
- **Valeur dans l'app :** 4 ; plage de l'app : 2 à 6 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel consolidé :** 4 ; plage [2 ; 6], preuve D. Source : même courbe de température que le poisson (éq. 1.4)
- **Au minimum (2) :** aucun effet visible
- **Au maximum (6) :** aucun effet visible
- **Place dans le code :** défini `biology.py:94` ; utilisé `biology.py:340`

#### `bio.b_H` 🟡

- **À quoi il sert :** Mortalité des hétérotrophes (1/j).
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 à 0,62 /j (ASM1) ; 0,1 à 0,2 (ASM3)
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters) ; [Thèse, Université technique d'Istanbul (valeurs ASM3)](https://polen.itu.edu.tr/server/api/core/bitstreams/6756361b-04f7-4bab-82bb-712f704f2019/content)
- **Référentiel du projet :** 0,35 /j ; plage [0,2 ; 0,5] /j ; littérature, preuve C. Source : R2 M5 — Henze (2000) ×1,72
- **Au minimum (0,075) :** poids final 521 g (+4,5 %) ; marge 2327. Avec carbone quotidien : poids final 676 g (+4 %) ; nitrate final 125 ; bicarbonate 126 kg ; marge 3012
- **Au maximum (0,225) :** poids final 490 g (−1,8 %) ; MES moyennes 294 ; marge 1970. Avec carbone quotidien : poids final 628 g (−3,5 %) ; nitrate final 213 ; bicarbonate 232 kg ; marge 2501
- **Place dans le code :** défini `biology.py:95` ; utilisé `biology.py:353`
- **À savoir :** Conforme à ASM3, bas pour ASM1.

#### `bio.b_EPS` ✅

- **À quoi il sert :** Dégradation des EPS (1/j).
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,12 et 0,17 par jour (deux études citées) (résumé de recherche seulement)
- **Référence :** [Boues activées en digestion, qui cite deux vitesses pour les EPS](https://www.sciencedirect.com/science/article/abs/pii/S0043135416302020) ; [Modèle de boues activées à forte charge](https://www.researchgate.net/publication/314516010_Mathematical_Modeling_of_Carbon_Removal_in_the_High-Rate_Activated_Sludge_System_Model_Presentation_and_Application)
- **Au minimum (0,075) :** poids final 501 g (+0,54 %). Avec carbone quotidien : poids final 642 g (−1,2 %) ; nitrate final 154
- **Au maximum (0,225) :** aucun effet visible. Avec carbone quotidien : poids final 655 g (+0,71 %) ; nitrate final 187
- **Place dans le code :** défini `biology.py:96` ; utilisé `biology.py:358`
- **À savoir :** Bien placé entre les deux valeurs publiées.

#### `bio.k_H` 🟡

- **À quoi il sert :** Hydrolyse de la matière organique particulaire XS (1/j).
- **Valeur dans l'app :** 5,2 ; plage de l'app : 2,6 à 7,8 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 3 /j (ASM1) ; boues d'écloserie 0,11–0,15 /j sans oxygène
- **Référence :** [Hydrolyse des boues d'écloserie (anaérobie)](https://www.researchgate.net/publication/348326367_Biomethane_Potential_of_Sludges_from_a_Brackish_Water_Fish_Hatchery)
- **Livre, thèses et article lus :** décomposition de l'aliment : amidon et protéines environ 0,8 /j ; granulés 0,27 /j avec oxygène, 0,07 sans. Mesure différente de l'hydrolyse seule (article 17)
- **Référentiel du projet :** 5,2 /j ; plage [3 ; 6] /j ; littérature, preuve C. Source : R2 M5 — Henze (2000) ×1,72 ; hydrolyse X_S
- **Au minimum (2,6) :** poids final 493 g (−1 %)
- **Au maximum (7,8) :** aucun effet visible
- **Place dans le code :** défini `biology.py:97` ; utilisé `biology.py:359`
- **À savoir :** Valeur ASM1 connue des manuels. 5,2 est plus rapide : floc nourri plus vite.

#### `bio.k_H_XF` 🟡

- **À quoi il sert :** Vitesse de dégradation de la partie fibreuse des fèces et de l'aliment perdu (1/j).
- **Valeur dans l'app :** 5,2 à 30 °C (4,3 à 23 °C ; 5,1 à 28 °C ; 4,9 à 32 °C) ; plage de l'app : 0,5 à 5,8 (littérature)
- **Plage publiée :** 0,35 à 3,74 /j à 20 °C pour la cellulose avec oxygène, soit **0,5 à 5,8** à 30 °C (conversion faite ici avec la courbe de température de l'app)
- **Référence :** [Elbahrawi 2021, thèse, cellulose et boues activées](https://uwo.scholaris.ca/server/api/core/bitstreams/c661282f-b93c-4eb1-8fd5-23465ffca3ff/content) ; [Ahmed 2020, thèse, dégradation de la cellulose](https://uwo.scholaris.ca/server/api/core/bitstreams/31b5fd4e-d490-4d7e-8e5f-1e6ef2f39344/content) ; [Kim et al. 2022, cellulose des eaux usées](https://pubmed.ncbi.nlm.nih.gov/34461471/) (résumé seulement)
- **Livre, thèses et article lus :** même formule que l'app (Contois, K_X = 1), à 20 °C : cellulose 0,35 à 0,70 quand il y en a peu, 3,0 quand il y en a beaucoup ; boues riches en papier 0,6 à 1,0 (thèse 30). 3,74 ± 0,33, température d'essai à confirmer (thèse 31). Sans oxygène et avec une autre formule : 0,11 à 0,15 (article 27), donc pas comparable
- **Au minimum (1) :** poids final 476 g (−4,6 %) ; FCR 1,21 ; nitrate final 565 ; MES moyennes 371 ; eau 51,6 m³ ; marge 1801
- **Au maximum (10) :** aucun effet visible
- **Place dans le code :** défini `biology.py:98` ; utilisé `biology.py:361`
- **À savoir :** classé à tort « hors plage » dans une version précédente : la comparaison se faisait avec une mesure sans oxygène. 5,2 est dans le haut de la plage ; plusieurs mesures sont entre 0,5 et 1,8. Ces études portent sur la cellulose, pas sur des fèces de tilapia : la valeur est à caler sur des MES pesées.

#### `bio.K_X` ✅

- **À quoi il sert :** Saturation de l'hydrolyse.
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1 dans ASM3 (20 °C) ; 0,03 dans ASM1
- **Référentiel du projet :** 1 g COD/g COD ; plage [0,8 ; 1,2] g COD/g COD ; littérature, preuve C. Source : R2 M5 — ASM3, demi-saturation hydrolyse
- **Au minimum (0,5) :** aucun effet visible
- **Au maximum (1,5) :** aucun effet visible
- **Référence :** [Ahmed 2020, thèse, qui cite ASM3](https://uwo.scholaris.ca/server/api/core/bitstreams/31b5fd4e-d490-4d7e-8e5f-1e6ef2f39344/content) ; [Elbahrawi 2021, thèse, qui utilise 1 pour la cellulose](https://uwo.scholaris.ca/server/api/core/bitstreams/c661282f-b93c-4eb1-8fd5-23465ffca3ff/content)
- **Place dans le code :** défini `biology.py:99` ; utilisé `biology.py:359`, `361`
- **À savoir :** 1 est la valeur d'ASM3, confirmée par les deux thèses.

#### `bio.q_den` 🟡

- **À quoi il sert :** Vitesse de dénitrification dans l'eau.
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,5 à 2,1 mg N/g de matière volatile par heure avec des eaux usées, soit 0,008 à 0,035 g N/g DCO par jour ; 2,5 à 25 avec du méthanol, soit 0,04 à 0,42 (conversions faites ici) (résumé de recherche seulement)
- **Référence :** [Bilan N, P, C du tilapia en biofloc (2025)](https://doi.org/10.3390/su17135670) ; [Vitesses de dénitrification, boues activées, Water SA](https://www.scielo.org.za/pdf/wsa/v35n1/a13v35n1.pdf)
- **Référentiel du projet :** 0,1 /j ; plage [0,05 ; 0,15] /j ; littérature, preuve D. Source : R2 M5 — denitrification anoxique (V5,2)
- **Au minimum (0,05) :** aucun effet visible
- **Au maximum (0,15) :** aucun effet visible
- **Place dans le code :** défini `biology.py:100` ; utilisé `biology.py:365`
- **À savoir :** 0,1 correspond à une eau riche en carbone facile. Aucune vitesse trouvée pour le biofloc.

#### `bio.K_NO3` 🟡

- **À quoi il sert :** Affinité pour le NO3 en dénitrification (mg N/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 et 0,5 : valeurs connues des modèles ASM
- **Référentiel du projet :** 0,5 g N/m3 ; plage [0,3 ; 1] g N/m3 ; littérature, preuve D. Source : R2 M5 — demi-saturation NO3 denitrification
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `biology.py:101` ; utilisé `biology.py:365`
- **À savoir :** Valeurs des manuels, non retrouvées dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.K_O2_den` 🟡

- **À quoi il sert :** Inhibition de la dénitrification par l'O2 (mg/L).
- **Valeur dans l'app :** 0,2 ; plage de l'app : 0,1 à 0,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 et 0,5 : valeurs connues des modèles ASM
- **Référentiel du projet :** 0,2 g O2/m3 ; plage [0,1 ; 0,3] g O2/m3 ; littérature, preuve D. Source : R2 M5 — inhibition par O2 de la denitrification
- **Au minimum (0,1) :** aucun effet visible
- **Au maximum (0,3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:102` ; utilisé `biology.py:365`
- **À savoir :** Valeurs des manuels, non retrouvées dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.k_urea` ⬜

- **À quoi il sert :** Hydrolyse de l'urée en TAN (1/j).
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 1 /j ; plage [0,5 ; 5] /j ; hypothèse, preuve D. Source : aucune — hydrolyse rapide de l'urée (hypothèse L0)
- **Au minimum (0,5) :** aucun effet visible
- **Au maximum (1,5) :** aucun effet visible
- **Place dans le code :** défini `biology.py:103` ; utilisé `biology.py:364`
- **À savoir :** Vitesse mesurée : 5,5 à 80,8 nmol/L par heure, sans la concentration : on ne peut pas en tirer une valeur par jour. [Urée dans un étang d’eau douce très riche](https://int-res.com/abstracts/ame/v13/n3/p303-311) (résumé de recherche seulement)

#### `bio.f_XI` ✅

- **À quoi il sert :** Part inerte de la biomasse morte.
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,08 (ASM1) à 0,20 (ASM3)
- **Référence :** [Koch et al. 2000, calage d'ASM3 (Suisse)](https://ethz.ch/content/dam/ethz/special-interest/baug/ifu/water-management-dam/documents/education/Lectures/UWM3/koch_et_al_2000.pdf)
- **Référentiel du projet :** 0,2 fraction COD ; plage [0,15 ; 0,25] fraction COD ; littérature, preuve C. Source : R2 M5 (ASM3, fraction inerte de lyse) — part de X_H lysée vers X_I ; doit rester égale à f_XI de nitrification_l0
- **Au minimum (0,05) :** poids final 501 g (+0,53 %) ; MES moyennes 205. Avec carbone quotidien : poids final 655 g (+0,73 %) ; nitrate final 194 ; bicarbonate 218 kg
- **Au maximum (0,15) :** MES moyennes 274. Avec carbone quotidien : poids final 646 g (−0,6 %) ; nitrate final 157 ; bicarbonate 171 kg
- **Place dans le code :** défini `biology.py:104` ; utilisé `biology.py:355`, `356`, `357`, `384` et 5 autres lignes

#### `bio.f_lysis_XS` 🟡

- **À quoi il sert :** Part de la biomasse morte qui redevient substrat.
- **Valeur dans l'app :** 0,7 ; plage de l'app : 0,35 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,92 (ASM1 : 8 % de la biomasse morte devient inerte) (résumé de recherche seulement)
- **Référence :** [ASM1, valeurs par défaut (WaterTAP)](https://watertap.readthedocs.io/en/0.6.0/technical_reference/property_models/ASM1.html)
- **Référentiel du projet :** 0 ; plage [0 ; 1] ; hypothèse, preuve A. Source : fraction de la lyse algale non inerte routée vers X_S (ASM3)
- **Au minimum (0,35) :** MES moyennes 267. Avec carbone quotidien : poids final 645 g (−0,84 %) ; nitrate final 215 ; bicarbonate 236 kg
- **Au maximum (1) :** poids final 507 g (+1,7 %). Avec carbone quotidien : poids final 654 g (+0,62 %) ; nitrate final 139 ; bicarbonate 149 kg
- **Place dans le code :** défini `biology.py:105` ; utilisé `biology.py:355`, `356`, `384`, `385` et 4 autres lignes
- **À savoir :** L'app met une part inerte à part (`f_XI`), puis 0,7 du reste : plus bas que ASM1.

#### `bio.ramp_o2_dmin` ⚙️

- **À quoi il sert :** O2 sous lequel l'oxydation ralentit (mg/L).
- **Valeur dans l'app :** 0,01 ; plage de l'app : 0,005 à 0,015 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** réglage du calcul (arrêt en douceur près de zéro O₂) : aucune référence scientifique nécessaire
- **Au minimum (0,005) :** aucun effet visible
- **Au maximum (0,015) :** aucun effet visible
- **Place dans le code :** défini `biology.py:153` ; utilisé `biology.py:354`

#### `bio.conv_COD_VSS` 📐

- **À quoi il sert :** Conversion de la DCO en matière organique sèche (g/g).
- **Valeur dans l'app :** 0,704225 ; plage de l'app : 0,3521 à 1,056 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1/1,42 g/g : biomasse C₅H₇O₂N
- **Référentiel du projet :** 0,7042 g MS/g COD ; plage [0,65 ; 0,75] g MS/g COD ; littérature, preuve C. Source : matière volatile 1/1,42 (Ash=0) ; cendres explicites dans water.x_min — utilisé seulement si xmin_on=1
- **Au minimum (0,3521) :** poids final 510 g (+2,4 %) ; MES moyennes 207
- **Au maximum (1,056) :** poids final 494 g (−0,97 %) ; MES moyennes 301
- **Place dans le code :** défini `biology.py:156` ; utilisé `biology.py:332`, `engine.py:378`, `385`, `420` et 7 autres lignes
- **À savoir :** Valeur classique du traitement des eaux.

#### `bio.conv_COD_MS` ✅

- **À quoi il sert :** Conversion DCO → matière sèche.
- **Valeur dans l'app :** 0,873 ; plage de l'app : 0,4365 à 1,31 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,42 à 1,48 g DCO par g de matière volatile (résumé de recherche seulement)
- **Référence :** [DCO par gramme de matière volatile, boues activées](https://open.uct.ac.za/items/c7d52357-6969-4c3f-bb65-fc3e7f4f2016)
- **Référentiel du projet :** 0,873 g MS/g COD ; plage [0,85 ; 0,9] g MS/g COD ; littérature, preuve C. Source : R2 M5 : 1/[1,42(1-Ash_floc)] — conversion COD -> TSS pour alpha_tss_k
- **Au minimum (0,4365) :** aucun effet visible
- **Au maximum (1,31) :** aucun effet visible
- **Place dans le code :** défini `biology.py:157` ; utilisé `biology.py:332`, `engine.py:379`, `386`, `420` et 7 autres lignes
- **À savoir :** 0,873 = 1/1,42 divisé par 0,81 : cela suppose 19 % de cendres dans le floc. Sert seulement si xmin_on = off.

#### `bio.xmin_on` ⚙️

- **À quoi il sert :** Compter la matière minérale dans les MES.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve B. Source : commutateur TSS VSS+X_min (ADR-0039)
- **Si on le met sur off :** valeur refusée par l'app (xmin_on incohérent entre BioParams (0.0) et FishParams (True)
- **Place dans le code :** défini `biology.py:158` ; utilisé `biology.py:332`, `engine.py:379`, `386`, `389` et 9 autres lignes
