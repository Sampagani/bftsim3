### 3.10 Poisson : énergie, protéines et croissance

Ce que devient l'aliment digéré : entretien, puis chair.

#### `fish.Q_ox` 📐

- **À quoi il sert :** Énergie par g d'O2 consommé (kJ/g).
- **Valeur dans l'app :** 13,56 ; plage de l'app : 6,78 à 20,34 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 13,56 kJ/g O₂ : valeur classique de l'oxycalorimétrie
- **Référentiel du projet :** 13,56 kJ/g O2 ; plage [13 ; 14] kJ/g O2 ; littérature, preuve A. Source : R2 M1 — Brett & Groves (1979)
- **Au minimum (6,78) :** poids final 495 g (−0,63 %) ; O₂ minimum 5,6 mg/L
- **Au maximum (20,34) :** O₂ minimum 4,4 mg/L
- **Place dans le code :** défini `fish.py:164` ; utilisé `fish.py:730`, `731`
- **À savoir :** Valeur connue des manuels ; aucun article ouvert pendant cette recherche ne la confirme.

#### `fish.RQ` ✅

- **À quoi il sert :** Quotient respiratoire (CO2 produit / O2 consommé).
- **Valeur dans l'app :** 0,83 ; plage de l'app : 0,415 à 1,245 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,85 supposé en RAS ; proche de 1,0 mesuré chez T. mossambica bien oxygéné
- **Référence :** [Modèle de RAS (RQ supposé 0,85)](https://doi.org/10.3390/su18084104) ; [Quotient respiratoire de Tilapia mossambica](https://link.springer.com/article/10.1007/BF00347950)
- **Référentiel du projet :** 0,83 mol CO2/mol O2 ; plage [0,8 ; 0,87] mol CO2/mol O2 ; littérature, preuve A. Source : R2 M3 — Brett & Groves (1979) ; RQ proteines, aliment 36% PB
- **Au minimum (0,415) :** aucun effet visible
- **Au maximum (1,245) :** aucun effet visible
- **Place dans le code :** défini `fish.py:165` ; utilisé `fish.py:753`

#### `fish.a_E` ✅

- **À quoi il sert :** Énergie d'entretien : ce que le poisson brûle sans grossir (kJ par g^0,8 et par jour).
- **Valeur dans l'app :** **0,28** ; plage de l'app : 0,22 à 0,35 (littérature). Avant la correction du 28 décembre 2026 : 0,20, plage 0,1 à 0,3
- **Plage publiée :** 54,7 à 64,1 kJ/kg⁰·⁸/j (trois études) ; 55,5 ; 79,1 (étude 2021) ; 51 à 24 °C et 83 à 32 °C, soit environ 65 à 28 °C (résumé de recherche seulement)
- **Référence :** [Aquaculture 533 (2021), énergie d'entretien](https://edepot.wur.nl/537365) ; [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions) ; [Température et énergie chez le tilapia du Nil, Wageningen](https://edepot.wur.nl/634101)
- **Livre, thèses et article lus :** 75,0 à 86,3 kJ/kg⁰·⁸/j selon l'aliment, moyenne 79,1, soit 0,30 à 0,34 dans l'unité de l'app ; autres études citées : 54,7 à 64,1, et jusqu'à 103 avec beaucoup de fibres. Mesuré sur l'énergie métabolisable, l'app compte sur l'énergie digestible ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226)) ; 56 à 89 kJ/kg⁰·⁸/j, moyenne **71**, sur 8 essais de tilapia entre 26,9 et 28,3 °C, soit 0,22 à 0,35 dans l'unité de l'app, moyenne **0,28** ([article 23](https://doi.org/10.1017/S0007114518000259)) ; 96 avec de l'amidon et 110 avec des fibres, à 28 °C (thèse 24). Ces deux sources comptent en énergie digestible, comme l'app : la comparaison est directe
- **Référentiel du projet :** 0,24 kJ/g^b_e/j ; plage [0,18 ; 0,24] kJ/g^b_e/j ; littérature, preuve D. Source : R2 M1 — Van Trung (2011) ; maintenance energetique (valeur source, pas de calibrage)
- **Au minimum (0,1) :** poids final 538 g (+7,9 %) ; FCR 1,13 ; électricité 5,15 kWh/kg ; marge 2548
- **Au maximum (0,3) :** poids final 413 g (−17 %) ; FCR 1,29 ; électricité 6,67 kWh/kg ; marge 1142
- **Essai à 0,221 :** poids final 484 g (−2,9 %) ; marge 1938. Avec carbone quotidien : poids final 632 g (−2,8 %) ; marge 2520
- **Essai à 0,255 :** poids final 457 g (−8,4 %) ; FCR 1,23 ; électricité 6,04 kWh/kg ; marge 1629. Avec carbone quotidien : poids final 599 g (−7,8 %) ; FCR 1,08 ; électricité 4,75 kWh/kg ; marge 2140
- **Essai à 0,315 :** poids final 397 g (−20 %) ; FCR 1,32 ; électricité 6,94 kWh/kg ; marge 967. Avec carbone quotidien : poids final 533 g (−18 %) ; FCR 1,14 ; nitrite max 0,722 ; nitrate final 188 ; électricité 5,32 kWh/kg ; marge 1392
- **Place dans le code :** défini `fish.py:166` ; utilisé `fish.py:614`, `engine.py:1054`
- **À savoir :** corrigé de 0,20 (50 kJ/kg⁰·⁸/j, sous presque toutes les mesures) à **0,28 (70 kJ/kg⁰·⁸/j)**, tout près de la moyenne de 71 de l'article 23. Les essais ci-dessus sont comparés à l'ancienne valeur 0,20. Une recherche donne aussi 25,9 kJ/kg⁰·⁸/j à 28 °C pour un modèle factoriel du tilapia, bien plus bas que tout le reste : non confirmé, article non lu.

#### `fish.b_e` ✅

- **À quoi il sert :** Besoin d'entretien : exposant du poids.
- **Valeur dans l'app :** 0,8 ; plage de l'app : 0,4 à 1,2 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,79 à 0,80
- **Référence :** [Aquaculture 533 (2021), énergie d'entretien](https://edepot.wur.nl/537365) ; [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions)
- **Référentiel du projet :** 0,8 ; plage [0,75 ; 0,85] ; littérature, preuve B. Source : R2 M1 — Van Trung (2011)
- **Au minimum (0,4) :** poids final 539 g (+8,2 %) ; FCR 1,13 ; électricité 5,13 kWh/kg ; marge 2561
- **Au maximum (1,2) :** poids final 27,3 g (−95 %) ; survie 93 % ; FCR 8,48 ; O₂ minimum 6 mg/L ; nitrate final 423 ; MES moyennes 156 ; bicarbonate 236 kg ; électricité 104 kWh/kg ; eau 2,21 m³ ; marge −2103
- **Place dans le code :** défini `fish.py:167` ; utilisé `fish.py:607`, `614`, `844`, `engine.py:1051` et 2 autres lignes

#### `fish.c_pump_maint` 🟡

- **À quoi il sert :** Surcoût d'entretien quand le poisson filtre beaucoup.
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** chez un autre poisson filtreur (menhaden), filtrer et digérer prennent 59 % de l'énergie dépensée (résumé de recherche seulement)
- **Référence :** [Coût de la filtration chez un poisson filtreur (menhaden)](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1980/784/durbin.pdf)
- **Référentiel consolidé :** 0,10 ; plage [0,05 ; 0,25], preuve C. Source : Cuenco 1985 (coût d'activité f_act, sens voisin)
- **Au minimum (0,05) :** poids final 503 g (+0,84 %)
- **Au maximum (0,15) :** poids final 494 g (−0,86 %)
- **Place dans le code :** défini `fish.py:168` ; utilisé `fish.py:608`, `614`
- **À savoir :** Espèce de mer qui nage sans arrêt : pas comparable directement. Le sens est le même : filtrer coûte de l'énergie.

#### `fish.a_P` ✅

- **À quoi il sert :** Perte de protéines d'entretien : coefficient.
- **Valeur dans l'app :** 0,00485 ; plage de l'app : 0,002425 à 0,007275 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,49 à 0,98 g/kg⁰·⁷/j
- **Référence :** [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions) ; [Israeli J. Aquaculture, besoins du tilapia](https://ija.scholasticahq.com/article/20354.pdf)
- **Référentiel du projet :** 0,00485 g/g^b_p/j ; plage [0,004 ; 0,006] g/g^b_p/j ; littérature, preuve D. Source : R2 M1 — Van Trung (2011) ; maintenance protéique
- **Au minimum (0,002425) :** poids final 555 g (+11 %) ; FCR 1,11 ; électricité 4,98 kWh/kg ; marge 2759
- **Au maximum (0,007275) :** poids final 434 g (−13 %) ; FCR 1,26 ; électricité 6,36 kWh/kg ; marge 1364
- **Place dans le code :** défini `fish.py:169` ; utilisé `fish.py:637`
- **À savoir :** 0,00485 par g⁰·⁷ = 0,61 g/kg⁰·⁷/j.

#### `fish.b_p` ✅

- **À quoi il sert :** Perte de protéines d'entretien : exposant du poids.
- **Valeur dans l'app :** 0,7 ; plage de l'app : 0,35 à 1,05 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,69 à 0,70
- **Référence :** [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions) ; [Israeli J. Aquaculture, besoins du tilapia](https://ija.scholasticahq.com/article/20354.pdf)
- **Référentiel du projet :** 0,7 ; plage [0,65 ; 0,75] ; littérature, preuve B. Source : R2 M1 — Van Trung (2011)
- **Au minimum (0,35) :** poids final 585 g (+17 %) ; FCR 1,08 ; électricité 4,72 kWh/kg ; marge 3126
- **Au maximum (1,05) :** poids final 104 g (−79 %) ; survie 94,8 % ; FCR 3,12 ; O₂ minimum 5,8 mg/L ; MES moyennes 188 ; bicarbonate 412 kg ; électricité 26,6 kWh/kg ; marge −2041
- **Place dans le code :** défini `fish.py:170` ; utilisé `fish.py:637`

#### `fish.k_g` ✅

- **À quoi il sert :** Efficacité de l'énergie pour la croissance.
- **Valeur dans l'app :** 0,64 ; plage de l'app : 0,32 à 0,96 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,61 à 0,68
- **Référence :** [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions) ; [Modèle nutritionnel, énergie et protéines du tilapia](https://www.researchgate.net/publication/251502754_Development_of_a_nutritional_model_to_define_the_energy_and_protein_requirements_of_tilapia_Oreochromis_niloticus)
- **Livre, thèses et article lus :** 0,645 avec de l'amidon, 0,584 avec des fibres, à 28 °C (thèse 24) : 0,64 est confirmé
- **Référentiel du projet :** 0,64 fraction ; plage [0,55 ; 0,7] fraction ; littérature, preuve B. Source : R2 M1 — Van Trung (2011) ; rendement DE->gain (valeur source, pas de calibrage)
- **Au minimum (0,32) :** poids final 193 g (−61 %) ; survie 94,8 % ; FCR 1,76 ; O₂ minimum 5,1 mg/L ; nitrate final 622 ; MES moyennes 190 ; bicarbonate 376 kg ; électricité 14,4 kWh/kg ; marge −871
- **Au maximum (0,96) :** poids final 519 g (+4,2 %) ; marge 2308
- **Place dans le code :** défini `fish.py:171` ; utilisé `fish.py:605`, `621`

#### `fish.k_p` 🟡

- **À quoi il sert :** Efficacité de la protéine digérée pour la croissance.
- **Valeur dans l'app :** 0,54 ; plage de l'app : 0,27 à 0,81 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,35 ; 0,47 ; 0,52 (0,33 à 0,80 selon le rapport protéine/énergie)
- **Référence :** [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions) ; [Israeli J. Aquaculture, besoins du tilapia](https://ija.scholasticahq.com/article/20354.pdf) ; [Modèle nutritionnel, énergie et protéines du tilapia](https://www.researchgate.net/publication/251502754_Development_of_a_nutritional_model_to_define_the_energy_and_protein_requirements_of_tilapia_Oreochromis_niloticus)
- **Livre, thèses et article lus :** 0,50 et 0,53 sans enzymes, 0,60 et 0,61 avec, calculé ici avec l'entretien de l'app (`a_P`). Azote gardé / azote digéré, entretien compris : 41 à 49 % ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226)) ; efficacité de la protéine de 0,53 quand l'aliment a 16,6 g de protéine par MJ, puis baisse en ligne droite jusqu'à 0,32 à 27,4 g/MJ (thèse 24). 0,54 est donc près du maximum
- **Référentiel du projet :** 0,47 fraction ; plage [0,4 ; 0,55] fraction ; littérature, preuve B. Source : R2 M1 — Van Trung (2011) ; rendement DP→gain
- **Référentiel consolidé :** 0,47 ; plage [0,40 ; 0,55], preuve B (tableau 1.3), mais **0,53 en biofloc** (§ 2.3 ter)
- **Au minimum (0,27) :** poids final 158 g (−68 %) ; survie 94,7 % ; FCR 2,03 ; O₂ minimum 5,1 mg/L ; nitrate final 624 ; MES moyennes 187 ; bicarbonate 376 kg ; électricité 17,5 kWh/kg ; marge −1256
- **Au maximum (0,81) :** poids final 664 g (+33 %) ; FCR 1,03 ; nitrate final 652 ; MES moyennes 279 ; électricité 4,18 kWh/kg ; eau 24,9 m³ ; marge 3986
- **Essai à 0,35 :** poids final 246 g (−51 %) ; survie 95,3 % ; FCR 1,64 ; O₂ minimum 4,9 mg/L ; MES moyennes 203 ; bicarbonate 425 kg ; électricité 11,2 kWh/kg ; marge −519. Avec carbone quotidien : poids final 347 g (−47 %) ; survie 95,6 % ; FCR 1,36 ; nitrate final 236 ; bicarbonate 214 kg ; électricité 8,07 kWh/kg ; eau 100 m³ ; marge −427
- **Essai à 0,47 :** poids final 400 g (−20 %) ; FCR 1,3 ; électricité 6,89 kWh/kg ; marge 1030. Avec carbone quotidien : poids final 549 g (−16 %) ; FCR 1,11 ; nitrate final 194 ; électricité 5,17 kWh/kg ; marge 1642
- **Essai à 0,52 :** poids final 471 g (−5,5 %) ; électricité 5,86 kWh/kg ; marge 1797. Avec carbone quotidien : poids final 624 g (−4 %) ; marge 2445
- **Place dans le code :** défini `fish.py:172` ; utilisé `fish.py:640`, `854`
- **À savoir :** 0,54 est au-dessus des trois valeurs centrales : le poisson transforme trop bien la protéine.

#### `fish.a_ED` ✅

- **À quoi il sert :** Énergie contenue dans le poisson, valeur de base (kJ/g). Sert au poisson mort et, si `ed_inc_const` = 0, à la croissance.
- **Valeur dans l'app :** 5,37 ; plage de l'app : 2,685 à 8,055 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** de 5,4 à 10 kJ/g quand le poids monte, de 0,01 à 1470 g ; poissons maigres : 4,1 à 5,3 (résumé de recherche seulement)
- **Référence :** [Composition du tilapia du Nil élevé en eau recyclée](https://www.researchgate.net/publication/375641831_Growth_Performance_and_Biochemical_Composition_of_Nile_Tilapia_Oreochromis_niloticus_Reared_in_Membrane_Bioreactor_Treated_Wastewater) ; [Van Trung et al. 2011, modèle nutritionnel du tilapia](https://www.researchgate.net/publication/251502754_Development_of_a_nutritional_model_to_define_the_energy_and_protein_requirements_of_tilapia_Oreochromis_niloticus)
- **Référentiel du projet :** 5,37 kJ/g ; plage [4,8 ; 5,8] kJ/g ; littérature, preuve B. Source : R2 M1 — Van Trung (2011) ; densité énergétique corporelle
- **Au minimum (2,685) :** aucun effet visible
- **Au maximum (8,055) :** aucun effet visible
- **Place dans le code :** défini `fish.py:173` ; utilisé `fish.py:617`, `618`, `engine.py:1027`
- **À savoir :** 5,37 est la valeur publiée pour les plus petits poissons.

#### `fish.b_ED` 🟡

- **À quoi il sert :** Énergie contenue dans le poisson, hausse avec le poids. Même usage que `a_ED`.
- **Valeur dans l'app :** 0,0055 ; plage de l'app : 0,00275 à 0,00825 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** de 5,4 à 10 kJ/g entre 0,01 et 1470 g (résumé de recherche seulement)
- **Référence :** [Van Trung et al. 2011, modèle nutritionnel du tilapia](https://www.researchgate.net/publication/251502754_Development_of_a_nutritional_model_to_define_the_energy_and_protein_requirements_of_tilapia_Oreochromis_niloticus)
- **Référentiel du projet :** 0,0055 kJ/g^2 ; plage [0,004 ; 0,007] kJ/g^2 ; littérature, preuve B. Source : R2 M1 — Van Trung (2011)
- **Au minimum (0,00275) :** aucun effet visible
- **Au maximum (0,00825) :** aucun effet visible
- **Place dans le code :** défini `fish.py:174` ; utilisé `fish.py:617`, `618`, `engine.py:1027`
- **À savoir :** L'app donne 8,1 kJ/g à 500 g, dans la plage, mais 13,5 à 1470 g, au-dessus. Correct pour une récolte jusqu'à environ 800 g.

#### `fish.PD_fish` ✅

- **À quoi il sert :** Part de protéines dans le poisson.
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,138 + 0,000037 × poids (g) ; 0,149–0,163 ; 0,167
- **Référence :** [Composition du tilapia en cages selon le poids](https://www.researchgate.net/publication/276156794_Length-weight_relationship_and_prediction_equations_of_body_composition_for_growing-finishing_cage-farmed_Nile_tilapia) ; [Israeli J. Aquaculture, besoins du tilapia](https://ija.scholasticahq.com/article/20354.pdf)
- **Articles lus :** 50 à 55 % de protéines dans la matière sèche, 67 à 73 % d'eau, soit environ 15 à 18 % du poids frais (calcul fait ici) ([article 11](https://doi.org/10.1155/anu/5868806))
- **Livre, thèses et article lus :** 15,1 à 15,3 % de protéines dans le poisson frais ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Référentiel du projet :** 0,16 g protéine/g ; plage [0,15 ; 0,18] g protéine/g ; littérature, preuve B. Source : R2 M1 — Lupatsch (2010) ; teneur protéines poids vif
- **Référentiel consolidé :** 0,16 ; plage [0,15 ; 0,18], preuve B (tableau 1.3), mais **0,15 en biofloc** (§ 2.3 ter)
- **Au minimum (0,0745) :** poids final 664 g (+33 %) ; FCR 1,03 ; nitrate final 993 ; MES moyennes 284 ; bicarbonate 709 kg ; électricité 4,2 kWh/kg ; eau 26,2 m³ ; marge 3779
- **Au maximum (0,2235) :** poids final 257 g (−48 %) ; survie 95,3 % ; FCR 1,61 ; O₂ minimum 4,9 mg/L ; nitrate final 545 ; MES moyennes 203 ; bicarbonate 334 kg ; électricité 10,7 kWh/kg ; marge −339
- **Essai à 0,167 :** poids final 417 g (−16 %) ; FCR 1,28 ; nitrate final 681 ; électricité 6,61 kWh/kg ; marge 1239. Avec carbone quotidien : poids final 564 g (−13 %) ; FCR 1,1 ; bicarbonate 172 kg ; électricité 5,03 kWh/kg ; marge 1903
- **Place dans le code :** défini `fish.py:175` ; utilisé `fish.py:641`, `644`, `706`, `707` et 2 autres lignes
- **À savoir :** 0,15 est la valeur conseillée en biofloc ; 0,149 avant le 1er janvier 2027 ; effets ci-dessus mesurés avant. Nawwab 1987 : 0,166 à 0,187 ; Wageningen 2025 : 0,149 à 0,154 (`REFERENCES.md` n° 51). Une valeur basse fait grossir plus vite avec la même protéine.

#### `fish.PL_fish` ✅

- **À quoi il sert :** Part de lipides dans le poisson.
- **Valeur dans l'app :** 0,07 ; plage de l'app : 0,035 à 0,105 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,006 à 0,024 (chair) ; 0,093 + 0,000057 × poids (corps entier) ; 0,049 à 0,072 (corps entier, Wageningen 2025, lu)
- **Référence :** [Composition du tilapia en cages selon le poids](https://www.researchgate.net/publication/276156794_Length-weight_relationship_and_prediction_equations_of_body_composition_for_growing-finishing_cage-farmed_Nile_tilapia)
- **Au minimum (0,035) :** aucun effet visible
- **Au maximum (0,105) :** aucun effet visible
- **Place dans le code :** défini `fish.py:176` ; utilisé `engine.py:1028`

#### `fish.P_body` 🟡

- **À quoi il sert :** Phosphore du poisson (g P/g).
- **Valeur dans l'app :** 0,0045 ; plage de l'app : 0,00225 à 0,00675 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,0039 à 0,0096
- **Référence :** [Composition du tilapia, Sakon Nakhon](https://www.researchgate.net/publication/373573869_Analysis_of_the_Nile_Tilapia_fish's_Oreochromis_niloticus_L_proximate_composition_in_Sakon_Nakhon_province_Thailand_The_proximate_composition_of_Nile_Tilapia_fish_Oreochromis_niloticus_L)
- **Référentiel du projet :** 0,0045 g P/g ; plage [0,003 ; 0,0065] g P/g ; littérature, preuve B. Source : NRC (2011) — teneur en phosphore corporel du tilapia (4,0–5,0 g P/kg poids vif) — poids vif (comme PD_fish/N_body) ; vivant (p_ret) et transfert conservatif fish.body->solids (p_dead)
- **Au minimum (0,00225) :** aucun effet visible
- **Au maximum (0,00675) :** aucun effet visible
- **Place dans le code :** défini `fish.py:178` ; utilisé `fish.py:721`, `724`, `725`
- **À savoir :** 0,0045 est dans le bas de la plage.

#### `fish.q10_maint` ✅

- **À quoi il sert :** Effet de la température sur l'entretien (Q10).
- **Valeur dans l'app :** **1,8** ; plage de l'app : 1,5 à 2,0 (littérature). Avant la correction du 28 décembre 2026 : 1 (aucun effet)
- **Plage publiée :** 1,84 (entretien plus élevé de 63 % à 32 °C qu'à 24 °C, Q10 calculé ici) ; 1,79 (oxygène au repos, 18 à 38 °C) ; 1,5 à 2,0 (revue du genre, 25 à 35 °C) (résumés de recherche seulement)
- **Référence :** [Température et énergie chez le tilapia du Nil, Aquaculture, Wageningen](https://edepot.wur.nl/634101) ; [Adaptation à la température du tilapia du Nil, J. Thermal Biology 2022](https://doi.org/10.1016/j.jtherbio.2022.103206) ; [Revue du genre Oreochromis, J. Fish Biology 2019](https://onlinelibrary.wiley.com/doi/abs/10.1111/jfb.13945) ; [Consommation d'O₂ à 20 et 26 °C, Hokkaido](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/23635/29%282%29_P100-109.pdf)
- **Livre, thèses et article lus :** mesures à 20 et 26 °C, poisson au repos, Q10 calculé ici : environ 2,4 à 4 g ; 1,9 à 44 g ; 1,1 à 104 g ; aucun effet à 180 g ([article 25](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/23635/29%282%29_P100-109.pdf)). L'effet de la température est donc net chez l'alevin et faible, au repos, chez le gros poisson
- **Au minimum (1,5) :** entretien de 57 kJ/kg⁰·⁸/j à 23 °C et 82 à 32 °C (calcul). Effet sur le poids : pas encore mesuré
- **Au maximum (2,0) :** entretien de 49 kJ/kg⁰·⁸/j à 23 °C et 92 à 32 °C (calcul). Effet sur le poids : pas encore mesuré
- **Place dans le code :** défini `fish.py:194` ; utilisé `fish.py:612`
- **À savoir :** **corrigé de 1 à 1,8.** À 28 °C rien ne change. À 23 °C l'entretien baisse de 25 %, à 32 °C il monte de 27 %. L'article 25 dit le contraire pour les gros poissons (presque aucun effet au-dessus de 100 g), mais il s'arrête à 26 °C.

#### `fish.t_ref_maint` 📐

- **À quoi il sert :** Température de référence de l'entretien (°C).
- **Valeur dans l'app :** 28 ; plage de l'app : 23 à 33 (exploratoire ±5 °C (non validée))
- **Au minimum (23) :** aucun effet visible
- **Au maximum (33) :** aucun effet visible
- **Place dans le code :** défini `fish.py:195` ; utilisé `fish.py:612`

#### `fish.e_maint_ft_on` ⚙️

- **À quoi il sert :** L'entretien suit la courbe de température.
- **Valeur dans l'app :** off
- **Si on le met sur on :** aucun effet visible
- **À savoir :** à laisser sur off. `q10_maint` règle déjà l'effet de la température ; activer les deux le compterait deux fois.
- **Place dans le code :** défini `fish.py:196` ; utilisé `fish.py:613`

#### `fish.ed_inc_const` ✅

- **À quoi il sert :** Énergie nécessaire pour fabriquer 1 g de poisson (kJ/g).
- **Valeur dans l'app :** 6,3 ; plage de l'app : 6 à 6,8 (littérature (Xie et al. 1997 ; Lupatsch et al. 2010))
- **Plage publiée :** 6,7 kJ/g en moyenne ; 6,2 à 6,4 chez Nawwab 1987 (calcul fait ici)
- **Référence :** [Israeli J. Aquaculture, besoins du tilapia](https://ija.scholasticahq.com/article/20354.pdf)
- **Livre, thèses et article lus :** 7,2 à 8,1 kJ gardés par g de croissance (calcul fait ici) : plus que l'app ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (6) :** poids final 506 g (+1,5 %)
- **Au maximum (6,8) :** poids final 492 g (−1,3 %)
- **Place dans le code :** défini `fish.py:200` ; utilisé `fish.py:618`, `engine.py:1027`
- **À savoir :** Plage déjà fixée dans l'app d'après Xie 1997 et Lupatsch 2010.

#### `fish.fhp_ref` ✅

- **À quoi il sert :** Production de chaleur à jeun de référence.
- **Valeur dans l'app :** 41 ; plage de l'app : 20,5 à 61,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 27,6 à 24 °C et 54,4 à 32 °C, soit environ 39 à 28 °C (calcul fait ici) ; 30 dans l'équation d'énergie nette (résumé de recherche seulement)
- **Référence :** [Énergie nette : amidon et fibres, Wageningen](https://research.wur.nl/en/publications/energy-utilisation-efficiencies-of-digestible-starch-and-non-star/) ; [Nutriments et environnement chez le tilapia du Nil, Wageningen](https://research.wur.nl/en/publications/nutritional-value-of-macronutrients-for-nile-tilapia-environment-)
- **Livre, thèses et article lus :** 44 ± 7 kJ/kg⁰·⁸/j d'énergie nette d'entretien ([article 23](https://doi.org/10.1017/S0007114518000259)) : 41 est dans la plage
- **Au minimum (20,5) :** aucun effet visible
- **Au maximum (61,5) :** aucun effet visible
- **Place dans le code :** défini `fish.py:210` ; utilisé `fish.py:607`, `engine.py:1063`
- **À savoir :** L'app utilise 41 à 28 °C : proche de la mesure de Wageningen. Sert seulement en mode énergie nette.

#### `fish.q10_fhp` ✅

- **À quoi il sert :** Effet de la température sur la chaleur à jeun (Q10).
- **Valeur dans l'app :** 1,9 ; plage de l'app : 0,95 à 2,85 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 2,3 (27,6 kJ/kg⁰·⁸/j à 24 °C et 54,4 à 32 °C, Q10 calculé ici) ; 1,5 à 2,6 (O₂) (résumé de recherche seulement)
- **Référence :** [Consommation d'O₂ du tilapia du Nil à 20 et 26 °C, Hokkaido](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/23635/29%282%29_P100-109.pdf) ; [Nutriments et environnement chez le tilapia du Nil, Wageningen](https://research.wur.nl/en/publications/nutritional-value-of-macronutrients-for-nile-tilapia-environment-)
- **Livre, thèses et article lus :** environ 2,4 à 4 g ; 1,9 à 44 g ; 1,1 à 104 g, entre 20 et 26 °C, Q10 calculé ici ([article 25](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/23635/29%282%29_P100-109.pdf))
- **Au minimum (0,95) :** aucun effet visible
- **Au maximum (2,85) :** aucun effet visible
- **Place dans le code :** défini `fish.py:211` ; utilisé `fish.py:606`
- **À savoir :** Sert seulement en mode énergie nette.

#### `fish.t_ref_fhp` 📐

- **À quoi il sert :** Température de référence de la chaleur à jeun (°C).
- **Valeur dans l'app :** 28 ; plage de l'app : 23 à 33 (exploratoire ±5 °C (non validée))
- **Au minimum (23) :** aucun effet visible
- **Au maximum (33) :** aucun effet visible
- **Place dans le code :** défini `fish.py:212` ; utilisé `fish.py:606`

#### `fish.b_pump` ✅

- **À quoi il sert :** Filtration : exposant du poids.
- **Valeur dans l'app :** 0,78 ; plage de l'app : 0,39 à 1,17 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 641 mg C/kg/h à 26 mg C/L, soit environ 25 L/kg/h
- **Référence :** [Bilan d'énergie du tilapia filtrant des algues](https://www.researchgate.net/publication/230088487_Can_fish_survive_by_filter-feeding_on_microparticles_Energy_balance_in_tilapia_grazing_on_algal_suspensions)
- **Référentiel du projet :** 0,78 ; plage [0,72 ; 0,82] ; littérature, preuve C. Source : R2 M2-BIS — allométrie de ventilation
- **Au minimum (0,39) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (1,17) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:273` ; utilisé `fish.py:566`
- **À savoir :** À 100 g le modèle donne 29 L/kg/h : même ordre. (Conversion faite ici.)

#### `fish.a_ES` 🟡

- **À quoi il sert :** Écartement des branchiospines : coefficient (µm).
- **Valeur dans l'app :** 40 (avant : 124)
- **Plage publiée :** écart = 0,035 + 0,000034 × longueur, soit environ 0,04 mm = 40 µm (unités à confirmer)
- **Référence :** [Appareil filtrant du tilapia du Nil](https://www.researchgate.net/publication/229993766_The_development_and_structure_of_pharyngeal_apparatus_associated_with_filter_feeding_in_tilapias_Oreochromis_niloticus)
- **Référentiel du projet :** 124 µm/g^b_ES ; plage [100 ; 150] µm/g^b_ES ; littérature, preuve B. Source : R2 M2-BIS — Ibrahim (2015) ; espacement branchiospinal
- **Au minimum (62) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (186) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:274` ; utilisé `fish.py:560`
- **À savoir :** Avant : 124. Unités de l’étude à confirmer.

#### `fish.fasting_catab_on` ⚙️

- **À quoi il sert :** Le poisson puise dans ses réserves à jeun.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve B. Source : commutateur 0=plancher dw>=0 P0, 1=perte de poids en déficit énergétique/protéique
- **Si on le met sur off :** aucun effet visible (mesuré avant le 1er janvier 2027)
- **Place dans le code :** défini `fish.py:307` ; utilisé `fish.py:622`
- **À savoir :** à jeun, le poisson perd `k_g` × entretien, soit 45 kJ/kg⁰·⁸/j à 28 °C en eau claire, 49 s'il y a du floc à filtrer ; mesuré 25 à 44 (`REFERENCES.md` n° 50). Le poids perdu reste plus rapide que chez Nawwab 1987.
