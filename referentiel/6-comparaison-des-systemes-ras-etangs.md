## 6. Comparaison des systèmes (RAS, étangs)

Ces 21 valeurs servent seulement à la page de comparaison des systèmes, pas à la simulation du
bassin. Chacune a trois niveaux : **bas** (le cas le plus favorable), **central** (ce que l'app
utilise) et **haut** (le moins favorable). Elles sont passées en fiches le 30 décembre 2026 ; elles
étaient jusque-là dans un tableau, avec leurs sources mais sans statut de preuve. Cinq d'entre
elles n'ont aucune source et portent maintenant ❌.

#### `systemes.dens_ras_aere` ✅

- **À quoi il sert :** Combien de kilos de poisson un mètre cube de RAS aéré porte à la récolte.
- **Valeur dans l'app :** 37 (bas 32, haut 46) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 32 à 46
- **Référence :** Gullian-Klanian et Arámburu-Adame 2013 (37,1 à 46,4 kg/m³) ; Kim et al. 2020 (environ 32 kg/m³ à 894 g).
- **Au minimum (32) :** moins de poisson par m³, plus de bassins à construire
- **Au maximum (46) :** plus de poisson par m³, eau plus difficile à tenir
- **Place dans le code :** défini `systemes.py:35` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.dens_ras_non_aere` ⬜

- **À quoi il sert :** Combien de kilos un mètre cube de RAS sans aération porte à la récolte.
- **Valeur dans l'app :** 15 (bas 10, haut 20) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** **aucune** : aucun RAS sans aération n'a été trouvé dans la littérature
- **Référence :** Hypothèse : aucun RAS sans aération n'a été trouvé dans la littérature.
- **Au minimum (10) :** RAS très peu chargé
- **Au maximum (20) :** densité que rien ne vient confirmer
- **Place dans le code :** défini `systemes.py:36` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.rdt_etang_aere` ✅

- **À quoi il sert :** Ce qu'un hectare d'étang aéré produit en un cycle.
- **Valeur dans l'app :** 15,1 (bas 9,6, haut 20) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 9,6 à 20
- **Référence :** Sultana et al. 2017 (9,6 t/ha en 100 j) ; Roy et al. 2026 (15,1 t/ha en 120 j, aération de surface) ; El-Sayed 2013, FAO (15 à 20 t/ha, étangs intensifs d'Égypte).
- **Au minimum (9,6) :** rendement d'un étang peu chargé
- **Au maximum (20) :** rendement des étangs intensifs d'Égypte
- **Place dans le code :** défini `systemes.py:37` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.rdt_etang_non_aere` ✅

- **À quoi il sert :** Ce qu'un hectare d'étang sans aération produit en un cycle.
- **Valeur dans l'app :** 6,5 (bas 5,8, haut 10,2) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 5,8 à 10,2
- **Référence :** Salger et al. 2020 (5,8 à 6,6 t/ha) ; Sultana et al. 2017 (6,5 t/ha) ; Roy et al. 2026 (10,2 t/ha, 10 poissons/m²).
- **Au minimum (5,8) :** étang peu chargé ou nourri un jour sur deux
- **Au maximum (10,2) :** étang chargé à 10 poissons/m²
- **Place dans le code :** défini `systemes.py:38` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.profondeur_etang` 🟡

- **À quoi il sert :** La hauteur d'eau moyenne de l'étang, qui sert à passer des tonnes par hectare aux kilos par m³.
- **Valeur dans l'app :** 1,2 (bas 1,2, haut 1,2) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 1 à 1,56 m d'eau dans les études citées ; la valeur 1,2 m y est, mais elle a été fixée d'avance
- **Référence :** Sultana et al. 2017 (1 m) ; Roy et al. 2026 (1,56 m) ; Bahnasawy 2003 (1,2 m) — voir `REFERENTIEL_RAS_ETANG.md`. La valeur 1,2 m reste un choix : aucune étude ne la donne comme profondeur de référence.
- **Au minimum (1,2) :** sans objet : la valeur ne varie pas
- **Au maximum (1,2) :** sans objet : la valeur ne varie pas
- **Place dans le code :** défini `systemes.py:39` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.surv_ras_aere` ✅

- **À quoi il sert :** Part des poissons encore vivants à la récolte en RAS aéré.
- **Valeur dans l'app :** 0,92 (bas 0,89, haut 0,96) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 0,89 à 0,96
- **Référence :** Gullian-Klanian 2013 (89,5 à 93,6 %) ; Sri-uam 2016 (91 %) ; Kim 2020 (96 %).
- **Au minimum (0,89) :** un poisson sur dix perdu
- **Au maximum (0,96) :** quatre poissons sur cent perdus
- **Place dans le code :** défini `systemes.py:41` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.surv_ras_non_aere` ⬜

- **À quoi il sert :** Part des poissons encore vivants à la récolte en RAS sans aération.
- **Valeur dans l'app :** 0,92 (bas 0,89, haut 0,96) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** **aucune** pour un RAS sans aération ; les valeurs sont celles du RAS aéré, faute d'essai
- **Référence :** Mêmes valeurs que le RAS aéré (pas d'étude sans aération).
- **Au minimum (0,89) :** un poisson sur dix perdu
- **Au maximum (0,96) :** quatre poissons sur cent perdus
- **Place dans le code :** défini `systemes.py:42` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.surv_etang_aere` ✅

- **À quoi il sert :** Part des poissons encore vivants à la récolte en étang aéré.
- **Valeur dans l'app :** 0,95 (bas 0,91, haut 0,97) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 0,91 à 0,97
- **Référence :** Roy et al. 2026 (90,8 à 96,9 %).
- **Au minimum (0,91) :** neuf poissons sur dix
- **Au maximum (0,97) :** presque tous
- **Place dans le code :** défini `systemes.py:43` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.surv_etang_non_aere` ✅

- **À quoi il sert :** Part des poissons encore vivants à la récolte en étang sans aération.
- **Valeur dans l'app :** 0,92 (bas 0,87, haut 0,98) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 0,87 à 0,98
- **Référence :** Bahnasawy 2003 (87 %) ; Roy 2026 (92,3 %) ; Salger 2020 (97,7 %).
- **Au minimum (0,87) :** treize poissons sur cent perdus
- **Au maximum (0,98) :** deux sur cent perdus
- **Place dans le code :** défini `systemes.py:44` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.debit_l_min_par_kg_j` ✅

- **À quoi il sert :** Combien d'eau le RAS fait tourner par kilo d'aliment donné dans la journée.
- **Valeur dans l'app :** 63 (bas 42, haut 84) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 42 à 84
- **Référence :** SRAC 453 (Malone 2013) : 42 à 84 L/min par kg d'aliment par jour.
- **Au minimum (42) :** pompage deux fois moins cher, eau moins bien tenue
- **Au maximum (84) :** pompage deux fois plus cher
- **Place dans le code :** défini `systemes.py:46` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.hauteur_pompe_m` ✅

- **À quoi il sert :** De combien de mètres la pompe du RAS doit relever l'eau.
- **Valeur dans l'app :** 3 (bas 3, haut 8) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 3 à 8
- **Référence :** SRAC 453 : environ 3 m dans les RAS récents, 8 m dans les anciens.
- **Au minimum (3) :** RAS récent, pompage à plat
- **Au maximum (8) :** RAS ancien, pompage coûteux
- **Place dans le code :** défini `systemes.py:47` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.rendement_pompe` ⬜

- **À quoi il sert :** Part de l'électricité de la pompe qui devient vraiment du débit.
- **Valeur dans l'app :** 0,65 (bas 0,7, haut 0,55) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** **aucune** : rendement courant d'une pompe centrifuge, repris sans source
- **Référence :** Hypothèse (rendement courant d'une pompe centrifuge).
- **Au minimum (0,7) :** pompe efficace, moins de kWh
- **Au maximum (0,55) :** pompe usée, plus de kWh
- **Place dans le code :** défini `systemes.py:48` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.o2_par_kg_aliment` ✅

- **À quoi il sert :** Combien d'oxygène il faut fournir par kilo d'aliment donné.
- **Valeur dans l'app :** 0,5 (bas 0,3, haut 0,75) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 0,3 à 0,75
- **Référence :** SRAC 451 (Masser, Rakocy, Losordo) : 0,3 à 0,75 kg O₂ par kg d'aliment.
- **Au minimum (0,3) :** élevage peu exigeant en oxygène
- **Au maximum (0,75) :** élevage très exigeant
- **Place dans le code :** défini `systemes.py:49` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.kg_o2_par_kwh` ✅

- **À quoi il sert :** Combien d'oxygène un kilowattheure met dans l'eau.
- **Valeur dans l'app :** 1,2 (bas 1,8, haut 0,6) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 1,8 à 0,6
- **Référence :** SRAC 3700 (Tucker 2005) : diffuseurs à 1 m de fond, 1 à 3 lb O₂/ch·h = 0,6 à 1,8 kg O₂/kWh.
- **Au minimum (1,8) :** aération efficace, moins de courant
- **Au maximum (0,6) :** aération médiocre, trois fois plus de courant
- **Place dans le code :** défini `systemes.py:50` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.aerateur_kw_ha` ✅

- **À quoi il sert :** Puissance d'aérateur installée par hectare d'étang.
- **Valeur dans l'app :** 3,7 (bas 1,84, haut 5,5) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 1,84 à 5,5
- **Référence :** SRAC 3700 : 1 à 3 ch par acre couramment = 1,84 à 5,5 kW/ha.
- **Au minimum (1,84) :** un cheval par acre
- **Au maximum (5,5) :** trois chevaux par acre
- **Place dans le code :** défini `systemes.py:52` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.aerateur_h_j` ✅

- **À quoi il sert :** Combien d'heures par jour les aérateurs de l'étang tournent.
- **Valeur dans l'app :** 4,5 (bas 3, haut 9) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 3 à 9
- **Référence :** SRAC 3700 : 500 à 1 000 h par saison, soit 3 à 6 h par jour ; Sultana 2017 : 9 h.
- **Au minimum (3) :** trois heures, surtout avant l'aube
- **Au maximum (9) :** neuf heures, comme dans l'essai de Sultana
- **Place dans le code :** défini `systemes.py:53` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.hauteur_pompage_etang_m` ⬜

- **À quoi il sert :** De combien de mètres on relève l'eau qui entre dans l'étang.
- **Valeur dans l'app :** 5 (bas 3, haut 10) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** **aucune** : dépend du puits ou du canal de la ferme
- **Référence :** Hypothèse (dépend du puits ou du canal).
- **Au minimum (3) :** canal proche, pompage bon marché
- **Au maximum (10) :** puits profond, pompage coûteux
- **Place dans le code :** défini `systemes.py:54` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.eau_neuve_ras` ✅

- **À quoi il sert :** Part du volume du RAS renouvelée chaque jour.
- **Valeur dans l'app :** 0,05 (bas 0,02, haut 0,1) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 0,02 à 0,1
- **Référence :** Gullian-Klanian 2013 : 2,1 % par jour ; SRAC 452 : 5 à 10 % par jour.
- **Au minimum (0,02) :** 2 % par jour, comme chez Gullian-Klanian
- **Au maximum (0,1) :** 10 % par jour, haut de SRAC 452
- **Place dans le code :** défini `systemes.py:56` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.evaporation_mm_j` ✅

- **À quoi il sert :** Hauteur d'eau que l'étang perd par évaporation chaque jour.
- **Valeur dans l'app :** 5 (bas 3, haut 7) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 3 à 7
- **Référence :** FAO (manuel de formation, eau des étangs) : évaporation du bac classe A × 0,75. Mettre la valeur de la station météo locale.
- **Au minimum (3) :** climat doux
- **Au maximum (7) :** plein été
- **Place dans le code :** défini `systemes.py:57` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.infiltration_mm_j` ✅

- **À quoi il sert :** Hauteur d'eau que l'étang perd dans le sol chaque jour.
- **Valeur dans l'app :** 2,5 (bas 1,25, haut 10) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 1,25 à 10
- **Référence :** FAO (même manuel) : argile 1,25 à 10 mm/jour ; limon tassé 2 à 3 mm/jour.
- **Au minimum (1,25) :** fond argileux bien tassé
- **Au maximum (10) :** fond perméable, pertes huit fois plus fortes
- **Place dans le code :** défini `systemes.py:58` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

#### `systemes.renouvellement_etang` ⬜

- **À quoi il sert :** Part du volume de l'étang changée chaque jour.
- **Valeur dans l'app :** 0,01 (bas 0, haut 0,03) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** **aucune** : les études citées ne font qu'un appoint (Bahnasawy 2003)
- **Référence :** Hypothèse : les études citées ne font qu'un appoint (Bahnasawy 2003).
- **Au minimum (0) :** aucun renouvellement, appoint seulement
- **Au maximum (0,03) :** 3 % par jour
- **Place dans le code :** défini `systemes.py:59` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5772`

### Indices de conversion publiés

| Indice | FCR | Plage | Source |
|---|---|---|---|
| RAS, 400 poissons/m³ (Mexique) | 1,27 | 1,27 à 1,27 | [Gullian-Klanian M. et Arámburu-Adame C. 2013. Lat. Am. J. Aquat. Res. 41(1):150-162](https://www.scielo.cl/pdf/lajar/v41n1/art12.pdf) |
| RAS, 500 poissons/m³ (Mexique) | 1,39 | 1,39 à 1,39 | [Gullian-Klanian M. et Arámburu-Adame C. 2013. Lat. Am. J. Aquat. Res. 41(1):150-162](https://www.scielo.cl/pdf/lajar/v41n1/art12.pdf) |
| RAS surchargé, 600 poissons/m³ (Mexique) | 1,78 | 1,78 à 1,78 | [Gullian-Klanian M. et Arámburu-Adame C. 2013. Lat. Am. J. Aquat. Res. 41(1):150-162](https://www.scielo.cl/pdf/lajar/v41n1/art12.pdf) |
| RAS avec plantes, 50 poissons/m³ (Thaïlande) | 1,5 | 1,3 à 1,7 | [Sri-uam P. et al. 2016. Sustainability 8(7):592](https://www.mdpi.com/2071-1050/8/7/592) |
| RAS, alevinage seulement (Mexique) | 1,25 | 1,25 à 1,25 | [Hernández-Barraza C.A. et al. 2016. Lat. Am. J. Aquat. Res. 44(4):869-874](https://www.lajar.cl/index.php/rlajar/article/view/vol44-issue4-fulltext-24) |
| Bassins intensifs, gros poissons 894 g (Mexique) | 2,35 | 2,33 à 2,35 | [Kim P.B., Gullian-Klanian M. et Seijo J.C. 2020. Lat. Am. J. Aquat. Res. 48(1):65-73](https://www.lajar.cl/index.php/rlajar/article/view/vol48-issue1-fulltext-2360) |
| Moyenne des RAS en cycle complet (revue 2025) | 1,8 | 1,36 à 2,35 | [Production Costs and Growth Performance of Tilapia in Intensive Production Systems: A Review. Sustainability 2025, 17(4):1745](https://www.mdpi.com/2071-1050/17/4/1745) |
| Étang aéré la nuit et le matin (Bangladesh) | 1,2 | 1,2 à 1,2 | [Sultana T. et al. 2017. J. Bangladesh Agril. Univ. 15(1):113-122](https://pdfs.semanticscholar.org/66c1/542802e0e027eb9741028493ba1c2b612b42.pdf) |
| Étang, aérateur de surface (Bangladesh) | 1,51 | 1,46 à 1,56 | [Roy et al. 2026. Aquaculture, Fish and Fisheries 6(5), doi 10.1002/aff2.70322](https://dspace.stir.ac.uk/handle/1893/38459) |
| Étang, diffuseurs au fond (Bangladesh) | 1,76 | 1,73 à 1,79 | [Roy et al. 2026. Aquaculture, Fish and Fisheries 6(5), doi 10.1002/aff2.70322](https://dspace.stir.ac.uk/handle/1893/38459) |
| Étang, aération surface + fond (Bangladesh) | 1,41 | 1,39 à 1,43 | [Roy et al. 2026. Aquaculture, Fish and Fisheries 6(5), doi 10.1002/aff2.70322](https://dspace.stir.ac.uk/handle/1893/38459) |
| Étangs intensifs d'Égypte, granulé coulant | 1,35 | 1,2 à 1,5 | [El-Sayed A.-F.M. 2013. Pratiques d'alimentation du tilapia en Égypte, dans FAO Fisheries and Aquaculture Technical Paper 583, p. 101-129](https://www.fao.org/fishery/docs/CDrom/T583/root/04.pdf) |
| Étangs intensifs d'Égypte, aliment extrudé | 1,1 | 1 à 1,2 | [El-Sayed A.-F.M. 2013. Pratiques d'alimentation du tilapia en Égypte, dans FAO Fisheries and Aquaculture Technical Paper 583, p. 101-129](https://www.fao.org/fishery/docs/CDrom/T583/root/04.pdf) |
| Bassins béton aérés, désert égyptien | 1,3 | 1,3 à 1,3 | [Algazzar, Osman et Sadek 2008, cité par Sadek S. 2011, FAO](https://www.fao.org/4/ba0114e/ba0114e08.pdf) |
| Étang sans aération (Bangladesh) | 1,7 | 1,7 à 1,7 | [Sultana T. et al. 2017. J. Bangladesh Agril. Univ. 15(1):113-122](https://pdfs.semanticscholar.org/66c1/542802e0e027eb9741028493ba1c2b612b42.pdf) |
| Étang sans aération, 10 poissons/m² (Bangladesh) | 1,94 | 1,91 à 1,97 | [Roy et al. 2026. Aquaculture, Fish and Fisheries 6(5), doi 10.1002/aff2.70322](https://dspace.stir.ac.uk/handle/1893/38459) |
| Étang fertilisé, demi-ration (Égypte) | 0,82 | 0,82 à 0,82 | [Bahnasawy M.H., Abdel-Baky T.E. et Abd-Allah G.A. 2003. Arch. Pol. Fish. 11(2):277-285](https://fal.infish.com.pl/index.php/FisheriesAndAquaticLife/article/view/130) |
| Étang fertilisé, aliment chaque jour (Bangladesh) | 1,64 | 1,64 à 1,64 | [Salger S.A. et al. 2020. PLOS ONE 15(7):e0236100](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0236100) |
| Étang sans engrais, aliment chaque jour (Bangladesh) | 1,61 | 1,61 à 1,61 | [Salger S.A. et al. 2020. PLOS ONE 15(7):e0236100](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0236100) |
| Étang fertilisé, aliment un jour sur deux (Bangladesh) | 0,93 | 0,93 à 0,93 | [Salger S.A. et al. 2020. PLOS ONE 15(7):e0236100](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0236100) |
| Étangs semi-intensifs d'Égypte, granulé | 1,55 | 1,3 à 1,8 | [El-Sayed A.-F.M. 2013. Pratiques d'alimentation du tilapia en Égypte, dans FAO Fisheries and Aquaculture Technical Paper 583, p. 101-129](https://www.fao.org/fishery/docs/CDrom/T583/root/04.pdf) |
| Étang fumé au fumier de poule (Thaïlande) | 0,6 | 0,6 à 0,6 | [Bhujel R.C. 2013. Pratiques d'alimentation du tilapia en Thaïlande, dans FAO Fisheries and Aquaculture Technical Paper 583](https://www.fao.org/fishery/docs/CDrom/T583/root/06.pdf) |
