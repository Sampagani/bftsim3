### 3.11 Poisson : floc mangé

**C'est la partie la moins sûre du modèle**, et celle qui explique les poids trop élevés.

#### `fish.V_filt_max` ✅

- **À quoi il sert :** Eau filtrée par un poisson de 1 g (L/h) ; multipliée par le poids à la puissance `b_pump`.
- **Valeur dans l'app :** 0,08 ; plage de l'app : 0,06 à 0,1 (étude de sensibilité)
- **Plage publiée :** 641 mg C/kg/h à 26 mg C/L, soit environ 25 L/kg/h
- **Référence :** [Bilan d'énergie du tilapia filtrant des algues](https://www.researchgate.net/publication/230088487_Can_fish_survive_by_filter-feeding_on_microparticles_Energy_balance_in_tilapia_grazing_on_algal_suspensions)
- **Livre, thèses et article lus :** un tilapia de 9,6 g, seul dans 2 L brassés et sans granulés, a mangé tout le floc (0,20 à 0,58 g/L) au 2e jour. Calcul fait ici : il a filtré au moins 1 L par jour, plutôt 2,5 à 3. L'app permet 11 L par jour pour ce poids, le référentiel consolidé 0,23 : **la valeur par jour du référentiel est trop petite** (article 18)
- **Référentiel du projet :** 0,08 L/g^b_pump/j ; plage [0,02 ; 0,08] L/g^b_pump/j ; hypothèse, preuve D. Source : R2 M2-BIS, règle d'or de calibration (I_floc/I_pellet≈0,18)
- **Référentiel consolidé :** 0,04 L/**jour** ; plage [0,02 ; 0,08], preuve D. Le code compte par **heure** (voir 2.7)
- **Au minimum (0,06) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,1) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:272` ; utilisé `fish.py:566`
- **À savoir :** À 100 g le modèle donne 29 L/kg/h : même ordre. (Conversion faite ici.)

#### `fish.b_ES` 🟡

- **À quoi il sert :** Écartement des branchiospines : exposant du poids.
- **Valeur dans l'app :** 0 (avant : 0,2)
- **Plage publiée :** écart = 0,035 + 0,000034 × longueur, soit environ 0,04 mm = 40 µm (unités à confirmer)
- **Référence :** [Appareil filtrant du tilapia du Nil](https://www.researchgate.net/publication/229993766_The_development_and_structure_of_pharyngeal_apparatus_associated_with_filter_feeding_in_tilapias_Oreochromis_niloticus)
- **Référentiel du projet :** 0,2 ; plage [0,15 ; 0,25] ; littérature, preuve B. Source : R2 M2-BIS — exposant ontogénétique
- **Au minimum (0,1) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,3) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:275` ; utilisé `fish.py:560`
- **À savoir :** Avant : 0,2. Unités de l’étude à confirmer.

#### `fish.k_sieving` ⬜

- **À quoi il sert :** Netteté du tamisage du floc par les branchies.
- **Valeur dans l'app :** 0,035 ; plage de l'app : 0,0175 à 0,0525 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Retenue des particules sans branchiospines](https://www.sciencedirect.com/science/article/abs/pii/S0944200613000834)
- **Livre, thèses et article lus :** le tilapia de 1 à 10 g environ mange toutes les tailles, même sous 48 µm (article 18)
- **Référentiel du projet :** 0,035 1/µm ; plage [0,02 ; 0,05] 1/µm ; littérature, preuve D. Source : R2 M2-BIS — raideur de sélectivité du tamis
- **Au minimum (0,0175) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,0525) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:276` ; utilisé `fish.py:561`
- **À savoir :** Le tilapia retient des particules dès 11–25 µm même sans branchiospines ; aucun coefficient publié trouvé.

#### `fish.d_floc_um` ✅

- **À quoi il sert :** Taille des flocs (µm).
- **Valeur dans l'app :** 74 (avant : 400)
- **Plage publiée :** 74 µm en moyenne (119 µm pour les flocs > 100 µm)
- **Référence :** [Taille des flocs et valeur nutritive](https://www.researchgate.net/publication/260215902_The_size_of_biofloc_determines_the_nutritional_composition_and_the_nitrogen_recovery_by_aquaculture_animals)
- **Articles lus :** les flocs peuvent atteindre 1000 µm (revue) : c'est un maximum, pas une moyenne ([article 15](https://doi.org/10.3390/ani14101489))
- **Livre, thèses et article lus :** 73,8 ± 54,3 µm en moyenne (18) ; 100 à 3000 µm (17) (article 18 ; article 17)
- **Référentiel du projet (`d_floc`) :** 200 µm ; plage [50 ; 600] µm ; littérature, preuve B. Source : R2 M2-BIS — Ekasari (2014) ; diamètre moyen des flocs
- **Au minimum (200) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (600) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Essai à 119 :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Essai à 74 :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:277` ; utilisé `fish.py:561`
- **À savoir :** Avant : 400. Changé avec `fish.a_ES`.

#### `fish.eta_mucus` ⬜

- **À quoi il sert :** Capture du floc par le mucus.
- **Valeur dans l'app :** 0,28 ; plage de l'app : 0,14 à 0,42 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Retenue des particules sans branchiospines](https://www.sciencedirect.com/science/article/abs/pii/S0944200613000834)
- **Référentiel du projet :** 0,28 ; plage [0,2 ; 0,35] ; littérature, preuve B. Source : R2 M2-BIS (texte) — piégeage muco-ciliaire basal
- **Au minimum (0,14) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,42) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:278` ; utilisé `fish.py:563`
- **À savoir :** Le tilapia retient des particules dès 11–25 µm même sans branchiospines ; aucun coefficient publié trouvé.

#### `fish.eta_max_vis` ⬜

- **À quoi il sert :** Capture visuelle maximale du floc (petits poissons).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Retenue des particules sans branchiospines](https://www.sciencedirect.com/science/article/abs/pii/S0944200613000834)
- **Référentiel du projet :** 0,5 ; plage [0,3 ; 0,7] ; littérature, preuve D. Source : R2 M2-BIS — prédation visuelle juvénile
- **Au minimum (0,25) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,75) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:279` ; utilisé `fish.py:562`
- **À savoir :** Le tilapia retient des particules dès 11–25 µm même sans branchiospines ; aucun coefficient publié trouvé.

#### `fish.W_vis` 🟡

- **À quoi il sert :** Poids au-delà duquel la capture visuelle disparaît (g).
- **Valeur dans l'app :** 25 (avant : 100)
- **Plage publiée :** changement vers 60 mm de long, soit quelques grammes ; l’adulte ne chasse plus à vue (résumé de recherche seulement)
- **Référence :** [Retenue des particules sans branchiospines](https://www.sciencedirect.com/science/article/abs/pii/S0944200613000834) ; [Northcott 1988, thèse, université de Stirling, filtration chez le tilapia](https://www.storre.stir.ac.uk/bitstream/1893/31144/1/Northcott%20-Thesis.pdf.pdf) ; [Capture du zooplancton par le tilapia du Nil, Zoologia 2015](https://doaj.org/article/adbf8b2361fa43f2913dc8032519a7c4)
- **Référentiel du projet :** 100 g ; plage [80 ; 120] g ; littérature, preuve D. Source : R2 M2-BIS — atténuation de la prédation visuelle avec la taille
- **Au minimum (50) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (150) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:280` ; utilisé `fish.py:562`
- **À savoir :** Avant : 100. Les études donnent une longueur ou un stade, pas ce poids : 25 g vient de la taille adulte de la FAO.

#### `fish.f_floc_diet_max` 🟡

- **À quoi il sert :** Floc mangé au maximum, en part de la ration complète de la table ce jour-là (0,24 = 24 %). Depuis le 2 janvier 2027, donner moins d'aliment ne réduit plus cette limite (`REFERENCES.md` n° 53).
- **Valeur dans l'app :** 0,24 ; plage de l'app : 0,15 à 0,6 (littérature (référentiel du projet 0,15 à 0,21 ; azote 15 sur tilapia))
- **Plage publiée :** 0,24 à 0,34 (azote 15) ou 0,40 à 0,56 (baisse du floc), calcul fait ici sur le résumé d'Avnimelech 2007 (résumé de recherche seulement). Part de l'azote ou de la protéine du poisson venue du floc : 25 à 50 %, jusqu'à 70 % dans un essai. **Ce n'est pas la même unité que ce réglage** (floc mangé / ration)
- **Référence :** [Avnimelech 2007, floc mangé par le tilapia](https://www.researchgate.net/publication/248341155_Feeding_with_microbial_floc_by_tilapia_in_minimal_discharge_bioflocs_technology_ponds) ; [Azote 15 et part du floc](https://www.globalseafood.org/advocate/nitrogen-isotope-evaluating-protein-uptake-biofloc-systems/) ; [Avnimelech 2007, page du résumé](https://www.sciencedirect.com/science/article/abs/pii/S0044848606008933)
- **Articles lus :** jusqu'à 20 % d'aliment économisé (revue). Un essai ne montre aucun gain de poids avec mélasse par rapport au bac sans mélasse à eau renouvelée (315 et 276 g contre 317 g) ([article 16](https://doi.org/10.1155/2024/7496572) ; [article 1](https://doi.org/10.1590/0001-3765202620250607))
- **Livre, thèses et article lus :** protéine nette tirée du floc = 25 à 50 % de celle d'un aliment classique ; dans des fermes, aliment réduit de 20 %. Attention : la première mesure porte sur la protéine, la limite de l'app sur la ration. Azote 15 naturel (20) : 48 % de l'azote du poisson viendrait du floc en étang, 70 % en bacs ; résultats préliminaires, sans correction de l'enrichissement propre au poisson (article 17 ; [article 20](https://www.globalseafood.org/advocate/nitrogen-isotope-evaluating-protein-uptake-biofloc-systems/)) ; 20 à 30 % de la **croissance** du tilapia et de la crevette vient de la protéine du floc (guide 29). Ce n'est pas la même mesure que la part de la ration
- **Référentiel du projet (`f_floc_pellet`) :** 0,18 g MS/g MS ; plage [0,15 ; 0,21] g MS/g MS ; littérature, preuve B. Source : R2 §3,4 (règle d'or Avnimelech 2007, δ15N) — cible de validation I_floc/I_pellet (0,15–0,21) ; la filtration M2-BIS est pilotée par V_filt, pas par cette fraction constante
- **Au minimum (0,3) :** poids final 476 g (−4,5 %) ; MES moyennes 269 ; marge 1875. Avec carbone quotidien : poids final 573 g (−12 %) ; FCR 1,09 ; carbone 2274 kg ; électricité 4,92 kWh/kg ; marge 2091
- **Au maximum (0,6) :** poids final 524 g (+5,2 %) ; MES moyennes 210 ; marge 2365. Avec carbone quotidien : poids final 789 g (+21 %) ; FCR 1 ; nitrite max 0,788 ; carbone 3361 kg ; électricité 3,73 kWh/kg ; marge 3805
- **Essai à 0,1 :** poids final 393 g (−21 %) ; FCR 1,29 ; nitrate final 586 ; MES moyennes 399 ; bicarbonate 417 kg ; électricité 7,01 kWh/kg ; eau 26,1 m³ ; marge 1039. Avec carbone quotidien : poids final 406 g (−38 %) ; survie 95,8 % ; FCR 1,27 ; O₂ minimum 4,6 mg/L ; nitrite max 0,381 ; nitrate final 158 ; carbone 1473 kg ; électricité 6,83 kWh/kg ; marge 650
- **Essai à 0,2 :** poids final 443 g (−11 %) ; FCR 1,23 ; MES moyennes 317 ; électricité 6,23 kWh/kg ; marge 1539. Avec carbone quotidien : poids final 492 g (−24 %) ; FCR 1,16 ; nitrite max 0,444 ; nitrate final 187 ; carbone 1883 kg ; électricité 5,68 kWh/kg ; marge 1392
- **Place dans le code :** défini `fish.py:282` ; utilisé `fish.py:572`
- **Changé le 2 janvier 2027 :** 0,18 → 0,24, bas de la mesure à l'azote 15, avec la protéine du floc corrigée (`fish.prot_floc_max`, `REFERENCES.md` n° 54). Effet dans « Chercheur 7 » : 0,15 → FCR 1,213 ; 0,24 → 1,150 ; 0,34 → 1,107 ; 0,60 → 1,053.
- **Changé le 1er janvier 2027 :** 0,40 → 0,18. Écart moyen avec 7 essais publiés : 20 → 15 % ; 4 essais biofloc sur 5 s'améliorent, l'article 2 empire (−9 → −16 %). Le 0,18 est une cible de floc mangé, l'app s'en sert comme maximum. Sa source reste à vérifier : le résumé d'Avnimelech 2007 donne plutôt 0,24 à 0,56. Les effets ci-dessus ont été mesurés avec 0,40 comme valeur de départ. Détails : partie 2.11 et `REFERENCES.md` n° 52.
- **À savoir :** 0,40 était le double de la cible du référentiel du projet. Avec un aliment à 23–30 % de protéines, 0,40 donne environ 21 à 26 % de l'azote digéré venu du floc, et 0,18 environ 11 à 14 % (calcul fait ici). Les essais publiés rejoués (partie 2.2) vont vers 0,18. Mettre 0 veut dire « sans limite ». **Résumé d'Avnimelech 2007** : tilapia de 107 g, 6,2 g de floc sec mangé par kg de poisson et par jour (azote 15), ou 10,3 g (baisse du floc dans l'eau). La première mesure vaut environ 25 % de la protéine d'un aliment normal, soit une ration de 18 à 26 g/kg avec un aliment à 25–35 % de protéines : d'où les plages ci-dessus. Aucune ne descend à 0,18. À 107 g, l'app plafonnait le floc à 9,6 g par kg de poisson et par jour avec 0,40 : près du haut de l'intervalle 6,2 à 10,3. Avec 0,18, le plafond est d'environ 4,3 g : sous cet intervalle. C'est ce plafond qui limite le broutage dès que les MES dépassent environ 20 mg/L ; ni la filtration ni l'estomac ne le limitent, sauf l'estomac juste après les repas sous environ 0,5 g (calcul à la main).

#### `fish.edibilite_ALG` ⬜

- **À quoi il sert :** Part des algues consommable.
- **Valeur dans l'app :** 0,7 ; plage de l'app : 0,35 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Tilapia et carpe argentée devant les algues vertes et bleues](https://www.researchgate.net/publication/273133851_Selective_feeding_of_Nile_tilapia_and_silver_carp_on_green_algae_and_cyanobacteria_in_aquaculture) ; [Algues mangées par la larve de tilapia](https://www.sciencedirect.com/science/article/abs/pii/S0044848604002595)
- **Au minimum (0,35) :** poids final 506 g (+1,6 %). Avec carbone quotidien : poids final 654 g (+0,54 %)
- **Au maximum (1) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:283` ; utilisé `fish.py:549`
- **À savoir :** Indice seulement (résumé de recherche) : le tilapia retient mieux les grosses algues ; une larve prend au plus 20 % des Chlorella présentes. Aucun chiffre publié ne donne directement ce réglage.

#### `fish.K_refuge_ALG` ⬜

- **À quoi il sert :** Concentration d'algues sous laquelle elles échappent au broutage.
- **Valeur dans l'app :** 10 ; plage de l'app : 5 à 15 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Tilapia et carpe argentée devant les algues vertes et bleues](https://www.researchgate.net/publication/273133851_Selective_feeding_of_Nile_tilapia_and_silver_carp_on_green_algae_and_cyanobacteria_in_aquaculture) ; [Algues mangées par la larve de tilapia](https://www.sciencedirect.com/science/article/abs/pii/S0044848604002595)
- **Au minimum (5) :** aucun effet visible
- **Au maximum (15) :** aucun effet visible
- **Place dans le code :** défini `fish.py:284` ; utilisé `fish.py:550`, `551`
- **À savoir :** Indice seulement (résumé de recherche) : le tilapia retient mieux les grosses algues ; une larve prend au plus 20 % des Chlorella présentes. Aucun chiffre publié ne donne directement ce réglage.

#### `fish.k_comp_grazing` ⬜

- **À quoi il sert :** Broutage compensatoire quand la ration est réduite.
- **Valeur dans l'app :** 3 ; plage de l'app : 1,5 à 4,5 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 3 ; plage [0 ; 6] ; hypothèse, preuve B. Source : R2 §3,4 (restriction) ; Santos Lima (2022) ; Egypt. J. Aquat. Biol. Fish. 27(3):69–85 (2023)
- **Au minimum (1,5) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (4,5) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:285` ; utilisé `fish.py:566`

#### `fish.GE_floc` 🟡

- **À quoi il sert :** Énergie brute du floc (kJ/g).
- **Valeur dans l'app :** 20,2 ; plage de l'app : 10,1 à 30,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 15,4 kJ/g avec 15 % de cendres, soit 18,1 kJ/g de matière organique
- **Référence :** [Composition du biofloc en élevage de tilapia](https://www.researchgate.net/publication/330100413_Microeukaryote_community_and_the_nutritional_composition_of_the_biofloc_during_Nile_tilapia_culture_in_water-reusing_biofloc_systems)
- **Articles lus :** composition du floc : protéines 30 %, lipides 5 à 17 %, cendres 35 % ; ailleurs lipides 3 à 7 %, cendres 17 à 25 % ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x))
- **Livre, thèses et article lus :** floc : protéines 25 %, lipides 7,2 % (6,0 à 7,5 % selon la taille) (article 18)
- **Référentiel du projet :** 20,2 kJ/g MS ; plage [18 ; 22] kJ/g MS ; littérature, preuve A. Source : R2 M2-BIS — Al-Souti (2025) ; énergie brute du floc
- **Au minimum (10,1) :** poids final 464 g (−7 %) ; électricité 5,95 kWh/kg ; marge 1756. Avec carbone quotidien : poids final 580 g (−11 %) ; FCR 1,08 ; électricité 4,9 kWh/kg ; marge 1998
- **Au maximum (30,3) :** poids final 523 g (+4,9 %) ; marge 2358. Avec carbone quotidien : poids final 696 g (+7,1 %) ; électricité 4,11 kWh/kg ; marge 3249
- **Essai à 18,1 :** poids final 492 g (−1,3 %). Avec carbone quotidien : poids final 637 g (−1,9 %)
- **Place dans le code :** défini `fish.py:286` ; utilisé `fish.py:596`
- **À savoir :** 20,2 est environ 11 % trop haut.

#### `fish.f_prot_floc` ✅

- **À quoi il sert :** Part de protéines du floc assimilable.
- **Valeur dans l'app :** 0,9 ; plage de l'app : 0,45 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,80 (hypothèse pour des bactéries de rumen) ; 0,83 à 0,93 calculé ici à partir de 7,4 à 17,4 % de l’azote dans les acides nucléiques (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Protéine vraie des bactéries (nutrition des ruminants)](https://www.uky.edu/Ag/AnimalSciences/instruction/asc684/PDF/JDS75_2618.pdf) ; [Acides nucléiques dans des aliments à base de bactéries](https://link.springer.com/content/pdf/10.1186/1751-0147-49-33.pdf)
- **Articles lus :** floc à 22–34 % de protéines selon le milieu ; 29,9 à 30,3 % en grossissement ; 26 à 45 % chez l'alevin ([article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 6](https://doi.org/10.22092/ISFJ.2021.124698))
- **Livre, thèses et article lus :** floc à 25 % de protéines, 17,2 % sous 48 µm, 23,4 % de 48 à 100 µm, 27,8 % au-dessus de 100 µm (18) ; 25 à 30 % en ferme de tilapia (17). Cela donne la teneur, pas la part assimilable (article 18 ; article 17)
- **Au minimum (0,45) :** poids final 422 g (−15 %) ; FCR 1,26 ; électricité 6,53 kWh/kg ; marge 1284. Avec carbone quotidien : poids final 517 g (−20 %) ; FCR 1,14 ; nitrate final 201 ; électricité 5,48 kWh/kg ; marge 1283
- **Au maximum (1) :** poids final 513 g (+2,9 %) ; marge 2265. Avec carbone quotidien : poids final 670 g (+3,2 %) ; marge 2960
- **Place dans le code :** défini `fish.py:287` ; utilisé `fish.py:629`
- **À savoir :** 0,9 est dans la plage. Aucune mesure trouvée sur du biofloc.

#### `fish.prot_floc_max` ✅

- **À quoi il sert :** Protéines du floc mangé, au maximum (g par g de matière sèche, à 35 % de cendres). Les bactéries du modèle sont pures et en ont trop ; 0 = pas de limite.
- **Valeur dans l'app :** 0,34 ; plage de l'app : 0,22 à 0,34 (littérature (protéines mesurées dans le floc, REFERENCES.md n° 54))
- **Plage publiée :** 0,22 à 0,34 selon le milieu ; 0,30 en grossissement
- **Référence :** [Article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x)
- **Place dans le code :** défini `fish.py:291` ; utilisé `fish.py:647`
- **À savoir :** ajouté le 2 janvier 2027 (`REFERENCES.md` n° 54). 0,34 est le haut de la plage, choix du projet. Réglable par le chercheur et l'administrateur. Effet dans « Chercheur 7 » : 0,22 → FCR 1,183 et 471 g ; 0,34 → 1,150 et 508 g.

#### `fish.ADC_DM_H` 🟡

- **À quoi il sert :** Part de la matière sèche des bactéries vivantes (X_H) que le poisson digère. Le coefficient (ADC) est une fraction : 0,6 veut dire que 60 g sur 100 g mangés sont digérés, 40 g partent dans les fèces. Chaque composant du floc a le sien (`ADC_DM_S`, `ADC_DM_ALG`, `ADC_DM_EPS`).
- **Valeur dans l'app :** 0,6 ; plage de l'app : 0,3 à 0,9 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** valeurs voisines : 0,37 pour des détritus avec leurs bactéries ; 0,43 cité pour Tilapia nilotica (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Bowen 1979, tilapia mangeur de détritus, lac Sibaya](https://agris.fao.org/search/en/records/65dfe93e6eef00c2cea3564f)
- **Référentiel du projet (`ADC_DM_floc`) :** 0,42 fraction ; plage [0,3 ; 0,58] fraction ; littérature, preuve B. Source : R2 M2-BIS (Luo 2014b) — digestibilité de la matière sèche du biofloc
- **Au minimum (0,3) :** poids final 520 g (+4,2 %) ; MES moyennes 267 ; marge 2355. Avec carbone quotidien : nitrate final 150 ; carbone 2357 kg ; marge 2902
- **Au maximum (0,9) :** poids final 481 g (−3,6 %) ; MES moyennes 221 ; marge 1892. Avec carbone quotidien : nitrate final 196 ; carbone 2952 kg ; marge 2553
- **Place dans le code :** défini `fish.py:292` ; utilisé `fish.py:565`, `590`
- **Choix documenté :** 0,6 est **gardé**, c'est une hypothèse. Il ne vaut que pour les bactéries ; le 0,42 du référentiel vaut pour tout le floc. Des bactéries vivantes se digèrent sans doute mieux que des détritus (0,37), mais aucune mesure trouvée ne donne ce chiffre de 0,6.
- **Effet :** ce coefficient règle les fèces venues du floc, donc les MES et l'azote rejeté. L'énergie et la protéine tirées du floc ont leurs propres coefficients (`fish.ADC_E_H`, `fish.ADC_P_H`). Le baisser **augmente** un peu le poids (voir « Au minimum » et « Au maximum », mesurés avant les corrections de fin décembre 2026). L'effet de 0,42 n'a pas été mesuré.

#### `fish.ADC_DM_ALG` 🟡

- **À quoi il sert :** Digestibilité de la matière des algues.
- **Valeur dans l'app :** 0,55 ; plage de l'app : 0,275 à 0,825 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** algues vertes digérées à 45 %, cyanobactéries à 76 % (Dempster, cité par un autre article) (résumé de recherche seulement)
- **Référence :** [Tilapia et carpe argentée devant les algues vertes et bleues](https://www.researchgate.net/publication/273133851_Selective_feeding_of_Nile_tilapia_and_silver_carp_on_green_algae_and_cyanobacteria_in_aquaculture)
- **Référentiel du projet :** 0,55 fraction ; plage [0,3 ; 0,8] fraction ; hypothèse, preuve C. Source : digestibilité matière sèche des microalgues X_ALG
- **Au minimum (0,275) :** aucun effet visible
- **Au maximum (0,825) :** aucun effet visible
- **Place dans le code :** défini `fish.py:293` ; utilisé `fish.py:557`
- **À savoir :** La nature exacte de la mesure (matière, énergie ou carbone) reste à vérifier dans l'article d'origine.

#### `fish.ADC_DM_S` 🟡

- **À quoi il sert :** Digestibilité de la matière du substrat.
- **Valeur dans l'app :** 0,25 ; plage de l'app : 0,125 à 0,375 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** matière organique de détritus : 0,37 (juvéniles) ; 0,33 pour le régime naturel au lac Langeno (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Bowen 1979, tilapia mangeur de détritus, lac Sibaya](https://agris.fao.org/search/en/records/65dfe93e6eef00c2cea3564f) ; [Régime et digestion d’Oreochromis niloticus, lac Langeno](https://link.springer.com/article/10.1023/A:1003807318933)
- **Référentiel du projet :** 0,25 fraction ; plage [0,1 ; 0,5] fraction ; hypothèse, preuve D. Source : digestibilité matière sèche des détritus/fèces X_S
- **Au minimum (0,125) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,375) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:294` ; utilisé `fish.py:557`
- **À savoir :** L'app est un peu plus basse. Détritus de lac, pas déchets de biofloc.

#### `fish.ADC_DM_EPS` ⬜

- **À quoi il sert :** Digestibilité de la matière des EPS.
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0,15 à 0,45 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Glucides chez le tilapia, méta-analyse de Maas 2020](https://edepot.wur.nl/514544)
- **Au minimum (0,15) :** poids final 502 g (+0,66 %). Avec carbone quotidien : aucun effet visible
- **Au maximum (0,45) :** poids final 495 g (−0,64 %). Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:295` ; utilisé `fish.py:557`
- **À savoir :** Rien de mesuré sur les EPS. Valeur voisine : le tilapia digère 26,4 % des fibres en moyenne (résumé de recherche), et l'app met 0,30 (matière) et 0,25 (énergie).

#### `fish.ADC_E_H` 🟡

- **À quoi il sert :** Digestibilité de l'énergie des bactéries.
- **Valeur dans l'app :** 0,55 ; plage de l'app : 0,275 à 0,825 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** valeur voisine : 0,42 pour l’énergie de détritus avec leurs bactéries (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Bowen 1979, tilapia mangeur de détritus, lac Sibaya](https://agris.fao.org/search/en/records/65dfe93e6eef00c2cea3564f)
- **Référentiel du projet (`ADC_E_floc`) :** 0,45 fraction ; plage [0,3 ; 0,6] fraction ; hypothèse, preuve D. Source : hypothèse L0 (pas de valeur R2 explicite)
- **Au minimum (0,275) :** poids final 472 g (−5,3 %) ; électricité 5,85 kWh/kg ; marge 1836. Avec carbone quotidien : poids final 594 g (−8,7 %) ; électricité 4,79 kWh/kg ; marge 2132
- **Au maximum (0,825) :** poids final 519 g (+4,1 %) ; marge 2314. Avec carbone quotidien : poids final 690 g (+6,2 %) ; électricité 4,14 kWh/kg ; marge 3179
- **Place dans le code :** défini `fish.py:296` ; utilisé `fish.py:558`, `583`
- **À savoir :** 0,55 est au-dessus de cette valeur voisine. **Paramètre important** (−5 à +6 % sur le poids) : aucun coefficient mesuré sur du floc.

#### `fish.ADC_E_ALG` 🟡

- **À quoi il sert :** Digestibilité de l'énergie des algues.
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** algues vertes digérées à 45 %, cyanobactéries à 76 % (Dempster, cité par un autre article) (résumé de recherche seulement)
- **Référence :** [Tilapia et carpe argentée devant les algues vertes et bleues](https://www.researchgate.net/publication/273133851_Selective_feeding_of_Nile_tilapia_and_silver_carp_on_green_algae_and_cyanobacteria_in_aquaculture)
- **Référentiel du projet :** 0,5 fraction ; plage [0,25 ; 0,7] fraction ; hypothèse, preuve C. Source : digestibilité énergétique de X_ALG
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:297` ; utilisé `fish.py:558`
- **À savoir :** La nature exacte de la mesure (matière, énergie ou carbone) reste à vérifier dans l'article d'origine.

#### `fish.ADC_E_S` 🟡

- **À quoi il sert :** Digestibilité de l'énergie du substrat.
- **Valeur dans l'app :** 0,22 ; plage de l'app : 0,11 à 0,33 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** énergie de détritus : 0,42 (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Bowen 1979, tilapia mangeur de détritus, lac Sibaya](https://agris.fao.org/search/en/records/65dfe93e6eef00c2cea3564f)
- **Référentiel du projet :** 0,22 fraction ; plage [0,05 ; 0,45] fraction ; hypothèse, preuve D. Source : digestibilité énergétique des détritus X_S
- **Au minimum (0,11) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,33) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:298` ; utilisé `fish.py:558`
- **À savoir :** L'app est 2 fois plus basse. Détritus de lac, pas déchets de biofloc.

#### `fish.ADC_E_EPS` ⬜

- **À quoi il sert :** Digestibilité de l'énergie des EPS.
- **Valeur dans l'app :** 0,25 ; plage de l'app : 0,125 à 0,375 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Glucides chez le tilapia, méta-analyse de Maas 2020](https://edepot.wur.nl/514544)
- **Au minimum (0,125) :** poids final 495 g (−0,73 %). Avec carbone quotidien : poids final 643 g (−1,1 %)
- **Au maximum (0,375) :** poids final 502 g (+0,7 %). Avec carbone quotidien : poids final 657 g (+1,1 %)
- **Place dans le code :** défini `fish.py:299` ; utilisé `fish.py:558`
- **À savoir :** Rien de mesuré sur les EPS. Valeur voisine : le tilapia digère 26,4 % des fibres en moyenne (résumé de recherche), et l'app met 0,30 (matière) et 0,25 (énergie).

#### `fish.ADC_P_H` 🟡

- **À quoi il sert :** Digestibilité des protéines des bactéries.
- **Valeur dans l'app :** 0,7 ; plage de l'app : 0,35 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** plus de 0,90 pour des bactéries chez la crevette ; 0,855 pour un champignon chez le tilapia du Nil (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Protéine de bactéries chez la crevette à pattes blanches](https://www.sciencedirect.com/science/article/abs/pii/S0377840122003479) ; [Protéine de champignon (Paecilomyces variotii) chez le tilapia du Nil](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6032277)
- **Livre, thèses et article lus :** azote du floc gardé par le tilapia en 4 jours : 32 % (floc entier), 29 % (48–100 µm), 66 % (> 100 µm). La valeur de 245 % sous 48 µm est impossible, l'auteure le dit. La part digérée est au moins égale à la part gardée (article 18)
- **Référentiel du projet (`ADC_P_floc`) :** 0,5 fraction ; plage [0,32 ; 0,72] fraction ; hypothèse, preuve B. Source : R2 M2-BIS (médiane ADC_P,floc 0,32–0,72)
- **Au minimum (0,35) :** poids final 435 g (−13 %) ; FCR 1,25 ; électricité 6,34 kWh/kg ; marge 1409. Avec carbone quotidien : poids final 534 g (−18 %) ; FCR 1,12 ; nitrate final 197 ; électricité 5,31 kWh/kg ; marge 1454
- **Au maximum (1) :** poids final 531 g (+6,5 %) ; FCR 1,14 ; électricité 5,21 kWh/kg ; marge 2472. Avec carbone quotidien : poids final 694 g (+6,7 %) ; électricité 4,12 kWh/kg ; marge 3218
- **Place dans le code :** défini `fish.py:300` ; utilisé `fish.py:630`
- **À savoir :** L'app est plus prudente. Ces farines sont séchées et pures ; aucune mesure trouvée sur du floc vivant. **Paramètre important** (−13 % et −18 % sur le poids).

#### `fish.ADC_P_ALG` 🟡

- **À quoi il sert :** Digestibilité des protéines des algues.
- **Valeur dans l'app :** 0,65 ; plage de l'app : 0,325 à 0,975 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,905 pour la farine de Chlorella chez le tilapia (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Farine de Chlorella sorokiniana chez le tilapia](https://revistas.usp.br/sa/en/article/view/142944)
- **Référentiel du projet :** 0,65 fraction ; plage [0,35 ; 0,85] fraction ; hypothèse, preuve C. Source : digestibilité protéique des microalgues X_ALG
- **Au minimum (0,325) :** poids final 496 g (−0,52 %)
- **Au maximum (0,975) :** aucun effet visible
- **Place dans le code :** défini `fish.py:301` ; utilisé `fish.py:631`
- **À savoir :** L'app est plus basse. Une algue vivante a une paroi dure : la farine séchée se digère mieux.

#### `fish.ADC_P_S` 🟡

- **À quoi il sert :** Digestibilité des protéines du substrat.
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0,15 à 0,45 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** protéines de détritus : 0,46 ; régime naturel au lac Langeno : 0,41 (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Bowen 1979, tilapia mangeur de détritus, lac Sibaya](https://agris.fao.org/search/en/records/65dfe93e6eef00c2cea3564f) ; [Régime et digestion d’Oreochromis niloticus, lac Langeno](https://link.springer.com/article/10.1023/A:1003807318933)
- **Référentiel du projet :** 0,3 fraction ; plage [0,1 ; 0,6] fraction ; hypothèse, preuve D. Source : digestibilité protéique des détritus X_S
- **Au minimum (0,15) :** poids final 496 g (−0,54 %). Avec carbone quotidien : aucun effet visible
- **Au maximum (0,45) :** poids final 501 g (+0,54 %). Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:302` ; utilisé `fish.py:630`
- **À savoir :** L'app est un peu plus basse.

#### `fish.ADC_P_EPS` ⬜

- **À quoi il sert :** Digestibilité des protéines des EPS.
- **Valeur dans l'app :** 0,35 ; plage de l'app : 0,175 à 0,525 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp)
- **Au minimum (0,175) :** poids final 494 g (−0,87 %). Avec carbone quotidien : poids final 643 g (−1,1 %)
- **Au maximum (0,525) :** poids final 503 g (+0,86 %). Avec carbone quotidien : poids final 657 g (+1 %)
- **Place dans le code :** défini `fish.py:303` ; utilisé `fish.py:631`
- **À savoir :** Un essai montre seulement que la matière sèche du floc se digère moins bien que l'aliment. **Aucun coefficient chiffré trouvé** pour le floc : c'est le plus gros trou du modèle.

#### `fish.conv_COD_VSS` 📐

- **À quoi il sert :** Conversion DCO → matière volatile.
- **Valeur dans l'app :** 0,704225 ; plage de l'app : 0,3521 à 1,056 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1/1,42 g/g : biomasse C₅H₇O₂N
- **Référentiel du projet :** 0,7042 g MS/g COD ; plage [0,65 ; 0,75] g MS/g COD ; littérature, preuve C. Source : matière volatile 1/1,42 (Ash=0) ; cendres explicites dans water.x_min — utilisé seulement si xmin_on=1
- **Au minimum (0,3521) :** poids final 486 g (−2,6 %) ; marge 1921
- **Au maximum (1,056) :** MES moyennes 266
- **Place dans le code :** défini `fish.py:304` ; utilisé `fish.py:428`, `engine.py:378`, `385`, `420` et 7 autres lignes
- **À savoir :** Valeur classique du traitement des eaux.

#### `fish.conv_COD_MS` ✅

- **À quoi il sert :** Conversion DCO → matière sèche.
- **Valeur dans l'app :** 0,873 ; plage de l'app : 0,4365 à 1,31 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,42 à 1,48 g DCO par g de matière volatile (résumé de recherche seulement)
- **Référence :** [DCO par gramme de matière volatile, boues activées](https://open.uct.ac.za/items/c7d52357-6969-4c3f-bb65-fc3e7f4f2016)
- **Référentiel du projet :** 0,873 g MS/g COD ; plage [0,85 ; 0,9] g MS/g COD ; littérature, preuve C. Source : R2 M5 : 1/[1,42(1-Ash_floc)] — conversion COD -> TSS pour alpha_tss_k
- **Au minimum (0,4365) :** aucun effet visible
- **Au maximum (1,31) :** aucun effet visible
- **Place dans le code :** défini `fish.py:305` ; utilisé `fish.py:428`, `engine.py:379`, `386`, `420` et 7 autres lignes
- **À savoir :** 0,873 = 1/1,42 divisé par 0,81 : cela suppose 19 % de cendres dans le floc. Sert seulement si xmin_on = off.

#### `fish.xmin_on` ⚙️

- **À quoi il sert :** Compter la matière minérale dans les MES.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve B. Source : commutateur TSS VSS+X_min (ADR-0039)
- **Si on le met sur off :** valeur refusée par l'app (xmin_on incohérent entre BioParams (True) et FishParams (0.0)
- **Place dans le code :** défini `fish.py:306` ; utilisé `fish.py:428`, `429`, `683`, `engine.py:379` et 11 autres lignes
