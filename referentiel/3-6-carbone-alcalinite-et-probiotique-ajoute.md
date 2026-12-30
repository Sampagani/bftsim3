### 3.6 Carbone, alcalinité et probiotique ajoutés

#### `bio.probiotic_cfu_ml` 🟡

- **À quoi il sert :** Probiotique initial dans l'eau (UFC/mL).
- **Valeur dans l'app :** 1 million ; plage de l'app : 500000 à 1,5 million (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (500000) :** aucun effet visible
- **Au maximum (1,5 million) :** aucun effet visible
- **Place dans le code :** défini `biology.py:72` ; utilisé `biology.py:341`, `342`, `345`, `347`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée.

#### `bio.probiotic_ref_cfu` 🟡

- **À quoi il sert :** Niveau de référence du probiotique (UFC/mL).
- **Valeur dans l'app :** 1 million ; plage de l'app : 500000 à 1,5 million (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (500000) :** poids final 501 g (+0,55 %)
- **Au maximum (1,5 million) :** aucun effet visible
- **Place dans le code :** défini `biology.py:73` ; utilisé `biology.py:341`, `342`, `346`, `347`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée.

#### `bio.k_probiotic` 🟡

- **À quoi il sert :** Gain de croissance bactérienne dû au probiotique.
- **Valeur dans l'app :** 0,12 ; plage de l'app : 0,06 à 0,18 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.003)
- **Au minimum (0,06) :** aucun effet visible
- **Au maximum (0,18) :** aucun effet visible
- **Place dans le code :** défini `biology.py:74` ; utilisé `biology.py:351`
- **À savoir :** L'effet est réel mais variable, et la durée de vie dans l'eau n'a pas été trouvée. Depuis le 30 décembre 2026, l'écart de dose qui entre dans ce calcul est plafonné par `bio.probiotic_log_max` : quatre essais à plusieurs doses sur cinq montrent un optimum puis une baisse.

#### `bio.probiotic_log_max` ✅

- **À quoi il sert :** L'écart de dose au-dessus du fond, en facteurs 10, au-delà duquel une dose plus forte n'apporte plus rien.
- **Valeur dans l'app :** 2 (soit 10⁸ UFC/mL pour un fond de 10⁶, la pleine dose de l'app)
- **Plage publiée :** optimum entre 10⁶ et 10⁹ UFC/mL selon l'essai
- **Référence :** S001 (0,2 g/kg mieux que 0,3), S006 (10⁹ mieux que 10¹⁰ et 10¹¹), S016 (effet à 10⁸, plus rien à 10⁹), S003 (poids meilleur à 10⁶) — un seul essai, S013, monte encore à 10¹⁰ ; voir `CATALOGUE_ETUDES_PROBIOTIQUES.md`
- **Au minimum (1) :** l'effet du probiotique est atteint dès 10⁷ UFC/mL et ne bouge plus
- **Au maximum (4) :** on revient au comportement d'avant, où une dose de 10¹⁰ promet encore plus
- **Place dans le code :** défini `biology.py:78` ; utilisé `biology.py:349`
- **À savoir :** À la dose par défaut de l'app, ce plafond ne change rien. Il empêche seulement de promettre un gain imaginaire quand on pousse la dose dans la plage exploratoire.

#### `bio.probiotic_interval_d` 🟡

- **À quoi il sert :** Intervalle entre doses de probiotique (j) ; 0 = jamais.
- **Valeur dans l'app :** 0
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (3) :** poids final 518 g (+4 %) ; marge 2309
- **Au maximum (15) :** poids final 516 g (+3,5 %) ; marge 2282
- **Place dans le code :** défini `biology.py:84` ; utilisé `engine.py:518`, `732`, `738`, `739`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée.

#### `bio.probiotic_dose_cfu_ml` 🟡

- **À quoi il sert :** Dose de probiotique (UFC/mL).
- **Valeur dans l'app :** 100 millions ; plage de l'app : 50 millions à 150 millions (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (50 millions) :** aucun effet visible
- **Au maximum (150 millions) :** aucun effet visible
- **Place dans le code :** défini `biology.py:85` ; utilisé `engine.py:733`, `736`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée.

#### `bio.probiotic_half_life_d` 🟡

- **À quoi il sert :** Demi-vie du probiotique dans l'eau (j).
- **Valeur dans l'app :** 7 ; plage de l'app : 3,5 à 10,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (3,5) :** aucun effet visible
- **Au maximum (10,5) :** aucun effet visible
- **Place dans le code :** défini `biology.py:86` ; utilisé `engine.py:744`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée.

#### `bio.probiotic_full_cfu_ml` 🟡

- **À quoi il sert :** Dose de probiotique (UFC/mL) à laquelle son effet sur le poisson est complet.
- **Valeur dans l'app :** 100 millions ; plage de l'app : 50 millions à 150 millions (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (50 millions) :** aucun effet visible
- **Au maximum (150 millions) :** aucun effet visible
- **Place dans le code :** défini `biology.py:89` ; utilisé `engine.py:747`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée.

#### `bio.pH_cible` ⚙️

- **À quoi il sert :** PH sous lequel l'app dose du bicarbonate.
- **Valeur dans l'app :** 7,3 ; plage de l'app : 7 à 7,6 (étude de sensibilité)
- **Plage publiée :** 6 à 9 pour le tilapia
- **Référence :** [SRAC 282, tilapia en bacs](https://aquaculture.mgcafe.uky.edu/sites/aquaculture.ca.uky.edu/files/srac_282_tank_culture_of_tilapia.pdf)
- **Référentiel du projet :** 7,3 ; plage [6,5 ; 8,5] ; hypothèse, preuve C. Source : consigne pH du bassin biofloc
- **Au minimum (7) :** aucun effet visible
- **Au maximum (7,6) :** aucun effet visible
- **Place dans le code :** défini `biology.py:142` ; utilisé `biology.py:179`, `180`, `427`, `engine.py:363`

#### `bio.gain_alk_ph` ⚙️

- **À quoi il sert :** Intensité du dosage d'alcalinité.
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Référentiel du projet :** 2 eq/m3 ; plage [0,1 ; 20] eq/m3 ; hypothèse, preuve D. Source : gain proportionnel alcalinité par unité de pH
- **Au minimum (1) :** aucun effet visible
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:143` ; utilisé `biology.py:427`
- **À savoir :** Réglage du doseur, pas une donnée biologique.

#### `bio.tau_dose` ⚙️

- **À quoi il sert :** Temps de réponse du dosage d'alcalinité (j).
- **Valeur dans l'app :** 0,0416667 ; plage de l'app : 0,02083 à 0,0625 (exploratoire ×0,5–×1,5 (non validée))
- **Référentiel du projet :** 0,0416667 j ; hypothèse, preuve C. Source : hypothèse : remplissage du déficit en ~1 h
- **Au minimum (0,02083) :** aucun effet visible
- **Au maximum (0,0625) :** aucun effet visible
- **Place dans le code :** défini `biology.py:144` ; utilisé `biology.py:427`
- **À savoir :** Réglage du doseur, pas une donnée biologique.

#### `bio.C_per_eq` 📐

- **À quoi il sert :** Carbone apporté par eq d'alcalinité (12 = NaHCO3).
- **Valeur dans l'app :** 12,011 ; plage de l'app : 6,005 à 18,02 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 12,011 g C par équivalent de NaHCO₃
- **Référentiel du projet :** 12,011 g C/eq ; hypothèse, preuve A. Source : stœchiométrie NaHCO₃ (1 mol C par équivalent)
- **Au minimum (6,005) :** aucun effet visible
- **Au maximum (18,02) :** aucun effet visible
- **Place dans le code :** défini `biology.py:145` ; utilisé `biology.py:179`, `264`, `engine.py:610`, `649` et 1 autre ligne

#### `bio.carbon_ratio` ⚙️

- **À quoi il sert :** Carbone apporté, en g de DCO par g d'azote ammoniacal. Ce n'est pas le C:N total des livres.
- **Valeur dans l'app :** 16,14 ; plage de l'app : 8 à 25 (curseur du tableau de bord)
- **Plage publiée :** 8,07 g de biomasse et 15,2 g de glucides par g d'azote ; 20 g de produit (REFERENCES.md, source 7)
- **Référence :** [Ebeling et al. 2006 (stœchiométrie)](https://www.aesweb.org/presentations/biofloc/lasvegas2006/Review%20of%20autotrophic%20and%20heterotrophic%20bacterial%20control%20of%20ammonia-nitrogen%20in%20zero-exchange%20production%20systems-%20stoichiometry%20and%20experimental%20verification.pdf)
- **Articles lus :** C/N de 10 à 20. À 20, un essai donne moins de poids (276 g contre 315 g à 10) ; différence non significative ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 8](https://doi.org/10.1051/e3sconf/202451604003))
- **Livre, thèses et article lus :** C/N total de l'aliment : à 6,5 et 15 le TAN monte vers 1 mg/L, à 17,5 il reste vers 0,4, à 20 et plus il est presque nul (crevettes). Ce C/N total n'est pas le réglage de l'app (article 17)
- **Référentiel du projet (`ratio`) :** 16,14 g COD/g N ; plage [15 ; 17] g COD/g N ; littérature, preuve A. Source : R2 M5 (Ebeling 2006 : 15,17 g glucides/g N x 1,063 g COD/g) — g COD de melasse par g TAN-N immobilise
- **Au minimum (8) :** aucun effet visible. Avec carbone quotidien : poids final 604 g (−7,1 %) ; nitrite max 0,238 ; nitrate final 481 ; MES moyennes 409 ; carbone 1273 kg ; bicarbonate 386 kg ; électricité 4,65 kWh/kg ; eau 49,3 m³
- **Au maximum (25) :** aucun effet visible. Avec carbone quotidien : poids final 561 g (−14 %) ; FCR 1,11 ; NH₃ max 0,149 ; nitrite max 1,08 ; nitrate final 27,7 ; carbone 3584 kg ; bicarbonate 2,95 kg ; électricité 5,02 kWh/kg ; eau 256 m³ ; marge 1459
- **Place dans le code :** défini `biology.py:149` ; utilisé `biology.py:290`, `429`

#### `bio.carbon_source` ⚙️

- **À quoi il sert :** Source de carbone.
- **Valeur dans l'app :** molasses
- **Plage publiée :** carbone : mélasse 23–37,5 %, farine de blé 46 %, sons 43 %
- **Référence :** [Guide biofloc crevette, Virginia Tech](https://www.pubs.ext.vt.edu/AREC/arec-314-practical-guide-for-rearing-pacific-white-shrimp-penaeus-vannamei-in-biofloc-systems.html)
- **Articles lus :** la mélasse contient 22 %, 37,5 % ou 40 % de carbone selon l'article : lire l'analyse du produit ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 8](https://doi.org/10.1051/e3sconf/202451604003))
- **Livre, thèses et article lus :** mélasse à 40 % de carbone (17) et 53 % (18) ; amidon et farines environ 50 % (17) (article 17 ; article 18)
- **Place dans le code :** défini `biology.py:150` ; utilisé `biology.py:186`, `187`, `292`, `293` et 4 autres lignes

#### `bio.DO_min_carbone` 🟡

- **À quoi il sert :** O2 sous lequel le carbone est suspendu (mg/L).
- **Valeur dans l'app :** 2,5 ; plage de l'app : 1,25 à 3,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** ne jamais descendre sous 2 mg/L d’oxygène en biofloc (crevette) (résumé de recherche seulement)
- **Référence :** [Oxygène critique en biofloc, crevette](https://www.globalseafood.org/advocate/survival-of-pacific-white-shrimp-juveniles-after-exposure-to-critical-oxygen-levels-in-biofloc-culture/)
- **Référentiel du projet :** 0 g O2/m3 ; plage [0 ; 12] g O2/m3 ; hypothèse, preuve D. Source : conduite : pas de carbone sous hypoxie (0 = desactive)
- **Au minimum (1,25) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (3,75) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `biology.py:151` ; utilisé `biology.py:289`, `428`
- **À savoir :** 2,5 garde une petite marge. Aucune étude ne donne un seuil pour l'arrêt du carbone.

#### `bio.ramp_o2_carbone` ⚙️

- **À quoi il sert :** Progressivité de la reprise du carbone au-dessus de DO_min_carbone.
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** réglage du pilote : passage progressif, aucune référence scientifique nécessaire
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `biology.py:152` ; utilisé `biology.py:289`, `428`
