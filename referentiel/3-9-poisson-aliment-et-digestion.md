### 3.9 Poisson : aliment et digestion

#### `fish.beta_COD_feed` 🟡

- **À quoi il sert :** DCO par g d'aliment.
- **Valeur dans l'app :** 1,35 ; plage de l'app : 0,675 à 2,025 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** environ 1 (Nijhof 1994, cité) ; environ 1,2 calculé ici pour 32 % de protéines, 6 % de graisses et 45 % de glucides, avec 1,66, 2,78 et 1,19 g DCO/g (résumé de recherche seulement)
- **Référence :** [Thèse de Wageningen, DCO de l’aliment et des nutriments](https://edepot.wur.nl/311243)
- **Référentiel du projet :** 1,35 g COD/g MS ; plage [1,2 ; 1,5] g COD/g MS ; littérature, preuve B. Source : R2 M3 — Timmons & Ebeling (2010)
- **Au minimum (0,675) :** poids final 484 g (−2,9 %) ; O₂ minimum 6 mg/L ; marge 1942
- **Au maximum (2,025) :** poids final 512 g (+2,7 %) ; O₂ minimum 3,6 mg/L ; MES moyennes 269
- **Place dans le code :** défini `fish.py:155` ; utilisé `fish.py:685`, `686`, `687`
- **À savoir :** 1,35 est un peu haut. Le calcul dépend de l'étiquette de l'aliment : plus de graisse donne plus de DCO.

#### `fish.beta_COD_feces` 🟡

- **À quoi il sert :** DCO par g de fèces.
- **Valeur dans l'app :** 1,15 ; plage de l'app : 0,575 à 1,725 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,4 à 1,8 g DCO/g de matière sèche pour les boues d’élevage recirculé (résumé de recherche seulement)
- **Référence :** [Delaide et al. 2018, boues d’élevage recirculé](https://orbi.uliege.be/bitstream/2268/225286/1/N%c2%b0674%20-%20Delaide%202018.pdf)
- **Référentiel du projet :** 1,15 g COD/g MS ; plage [1 ; 1,3] g COD/g MS ; littérature, preuve B. Source : R2 M3 — Ebeling (2006)
- **Au minimum (0,575) :** poids final 441 g (−12 %) ; FCR 1,26 ; MES moyennes 183 ; électricité 6,27 kWh/kg ; marge 1407
- **Au maximum (1,725) :** poids final 547 g (+9,8 %) ; FCR 1,12 ; MES moyennes 315 ; électricité 5,04 kWh/kg ; marge 2694
- **Place dans le code :** défini `fish.py:156` ; utilisé `fish.py:684`
- **À savoir :** L'app est plus basse, mais ces boues contiennent aussi de l'aliment perdu et des bactéries, pas seulement des fèces. **Paramètre important** (−12 % à +9,8 % sur le poids) : à mesurer sur des fèces.

#### `fish.ADC_DM_feed` ✅

- **À quoi il sert :** Digestibilité de la matière sèche de l'aliment.
- **Valeur dans l'app :** 0,78 ; plage de l'app : 0,39 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** maïs 0,76 ; amidon 0,71 ; sons 0,45
- **Référence :** [Digestibilité, SciELO (maïs, son, amidon)](https://www.scielo.br/j/pab/a/MHfXYzCYQ5xWnsTBSjjf5xf/?format=html&lang=en&ilang=en)
- **Articles lus :** matière sèche digérée à 78,5–82,3 % ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** matière sèche digérée à 67,5–72,3 % (aliment riche en fibres) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Référentiel du projet :** 0,78 fraction ; plage [0,7 ; 0,85] fraction ; littérature, preuve B. Source : R2 M2 — Van Trung (2011)
- **Au minimum (0,39) :** poids final 624 g (+25 %) ; FCR 1,05 ; O₂ minimum 5 mg/L ; nitrite max 0,218 ; nitrate final 324 ; MES moyennes 447 ; bicarbonate 321 kg ; électricité 4,39 kWh/kg ; eau 91,5 m³ ; marge 3643
- **Au maximum (1) :** poids final 374 g (−25 %) ; FCR 1,38 ; MES moyennes 146 ; électricité 7,4 kWh/kg ; marge 629
- **Place dans le code :** défini `fish.py:157` ; utilisé `fish.py:480`
- **À savoir :** 0,78 est plutôt haut pour un aliment riche en sons.

#### `fish.ADC_P_pellet` ✅

- **À quoi il sert :** Digestibilité des protéines de l'aliment.
- **Valeur dans l'app :** 0,88 ; plage de l'app : 0,82 à 0,94 (étude de sensibilité)
- **Plage publiée :** 0,84 à 0,91 (soja 0,87–0,91 ; maïs 0,84)
- **Référence :** [Digestibilité des ingrédients, tilapia du Nil](https://www.sciencedirect.com/science/article/abs/pii/S0044848604007148) ; [Digestibilité, SciELO (sources de protéines)](https://www.scielo.br/j/rbz/a/dkf6DQRy7KYNWWzNMQtn6bd/?format=html&lang=en&ilang=en)
- **Articles lus :** protéine digérée à 88,0–91,6 % (mesures de 85,5 à 92,8) ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** protéine digérée à 89,0–89,7 % ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Référentiel du projet :** 0,88 fraction ; plage [0,85 ; 0,92] fraction ; littérature, preuve B. Source : R2 M2 — Van Trung (2011) ; digestibilité protéique
- **Au minimum (0,82) :** poids final 448 g (−10 %) ; FCR 1,23 ; électricité 6,16 kWh/kg ; marge 1534
- **Au maximum (0,94) :** poids final 546 g (+9,5 %) ; FCR 1,12 ; électricité 5,07 kWh/kg ; marge 2643
- **Place dans le code :** défini `fish.py:158` ; utilisé `fish.py:479`, `engine.py:1015`, `1019`, `1025`

#### `fish.ADC_phos` ✅

- **À quoi il sert :** Part du phosphore de l'aliment que le poisson digère.
- **Valeur dans l'app :** 0,45 (avant : 0,75)
- **Plage publiée :** 0,41 à 0,49 sans phytase ; 0,64 à 0,65 avec phytase
- **Référence :** [Digestibilité, SciELO (sources de protéines)](https://www.scielo.br/j/rbz/a/dkf6DQRy7KYNWWzNMQtn6bd/?format=html&lang=en&ilang=en)
- **Livre, thèses et article lus :** le poisson garde 13 à 64 % du phosphore de l'aliment selon l'espèce (31 % chez le tilapia du Nil). C'est la part gardée, pas la part digérée. phosphore digéré à 41–44 % sans phytase, 64–65 % avec phytase : l'app est au-dessus des deux (21) (article 18 ; [article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,375) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Au maximum (1) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Place dans le code :** défini `fish.py:159` ; utilisé `fish.py:693`
- **À savoir :** Avant : 0,75. Avec un aliment à phytase, mettre 0,65.

#### `fish.P_excr_alk_eq_mol` ⚙️

- **À quoi il sert :** Alcalinité rendue par mole de phosphore excrété ; 0 = le phosphore acidifie l'eau.
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** chimie : 1 mole de H₂PO₄⁻ compte pour 1 équivalent dans le calcul du pH ; ce n'est pas une valeur à caler
- **Au minimum (0,5) :** aucun effet visible
- **Au maximum (1,5) :** aucun effet visible
- **Place dans le code :** défini `fish.py:160` ; utilisé `fish.py:797`

#### `fish.DE_pellet_sp` ✅

- **À quoi il sert :** Énergie digestible de l'aliment (kJ/g).
- **Valeur dans l'app :** 14,2 ; plage de l'app : 7,1 à 21,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 13,4 à 14,2 kJ/g (3,2 et 3,4 kcal/g) pour deux aliments à 33 % de protéines (résumé de recherche seulement)
- **Référence :** [Litaiff et al. 2023, aliments à 33 % de protéines pour juvéniles de tilapia](https://www.scielo.br/j/cab/a/vQTLbDjHWYft9MHv5mswgpK/?lang=en)
- **Livre, thèses et article lus :** 15,0 à 15,8 kJ/g de matière sèche, soit environ 13,7 à 14,5 par g d'aliment (calcul fait ici) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Référentiel du projet :** 14,2 kJ/g MS ; plage [13,5 ; 15] kJ/g MS ; littérature, preuve B. Source : R2 M2 — Van Trung (2011) ; énergie digestible du granulé
- **Au minimum (7,1) :** poids final 140 g (−72 %) ; survie 94,5 % ; FCR 2,13 ; O₂ minimum 5,4 mg/L ; nitrate final 594 ; MES moyennes 182 ; bicarbonate 354 kg ; électricité 19,8 kWh/kg ; marge −1356
- **Au maximum (21,3) :** poids final 535 g (+7,3 %) ; FCR 1,14 ; électricité 5,17 kWh/kg ; marge 2503
- **Place dans le code :** défini `fish.py:162` ; utilisé `fish.py:478`, `engine.py:1023`
- **À savoir :** 14,2 est la valeur du plus riche des deux aliments. Remplacez-la par celle de votre fabricant.

#### `fish.P_feed` 🟡

- **À quoi il sert :** Phosphore de l'aliment (g P/g).
- **Valeur dans l'app :** 0,01 ; plage de l'app : 0,005 à 0,015 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** besoin de l’alevin : 1,10 % de phosphore total (essai de 0,55 à 1,59 %) (résumé de recherche seulement)
- **Référence :** [Ribeiro et al. 2006, phosphore total chez l’alevin de tilapia](https://doaj.org/article/892960e2259a4004b0557a531c6a26a4)
- **Référentiel du projet :** 0,01 g P/g MS ; plage [0,005 ; 0,02] g P/g MS ; littérature, preuve B. Source : NRC (2011) — teneur en phosphore total d'un aliment tilapia standard (~1,0 % MS) — phosphore total ingéré avec le granulé ; le refus suit la composition de water.s_s (I_P_SS)
- **Au minimum (0,005) :** aucun effet visible
- **Au maximum (0,015) :** aucun effet visible
- **Place dans le code :** défini `fish.py:176` ; utilisé `fish.py:481`
- **À savoir :** C'est un besoin, pas la composition d'un aliment du commerce. Lisez l'étiquette de votre aliment.

#### `fish.f_ash_feed` ⚙️

- **À quoi il sert :** Cendres de l'aliment.
- **Valeur dans l'app :** 0,09 ; plage de l'app : 0,045 à 0,135 (exploratoire ×0,5–×1,5 (non validée))
- **Référentiel du projet :** 0,09 g MS min/g MS aliment ; plage [0,05 ; 0,15] g MS min/g MS aliment ; littérature, preuve B. Source : fraction minérale (cendres) du granulé, NRC (2011) — F_ash = (ingéré + refusé)·f_ash_feed vers water.x_min ; non mesurée sur ce bassin
- **Au minimum (0,045) :** poids final 511 g (+2,5 %) ; MES moyennes 205 ; marge 2239
- **Au maximum (0,135) :** poids final 489 g (−1,9 %) ; MES moyennes 270
- **Place dans le code :** défini `fish.py:178` ; utilisé `fish.py:482`, `engine.py:1012`
- **À savoir :** À lire sur l'étiquette du sac.

#### `fish.f_C_feed` ⚙️

- **À quoi il sert :** Carbone de l'aliment (g C/g).
- **Valeur dans l'app :** 0,506 ; plage de l'app : 0,253 à 0,759 (exploratoire ×0,5–×1,5 (non validée))
- **Référentiel du projet :** 0,506 g C/g ; hypothèse, preuve C. Source : calage ADR-0008 : C = 0,375 x beta_COD_feed
- **Au minimum (0,253) :** aucun effet visible
- **Au maximum (0,759) :** aucun effet visible
- **Place dans le code :** défini `fish.py:179` ; utilisé `fish.py:483`
- **À savoir :** À lire sur l'étiquette du sac.

#### `fish.ne_on` ⚙️

- **À quoi il sert :** Calcul en énergie nette au lieu de l'énergie digestible.
- **Valeur dans l'app :** off
- **Si on le met sur on :** poids final 444 g (−11 %) ; FCR 1,24 ; électricité 6,21 kWh/kg ; marge 1502
- **Place dans le code :** défini `fish.py:201` ; utilisé `fish.py:505`, `598`, `621`, `engine.py:1024` et 1 autre ligne

#### `fish.ne_cp` ✅

- **À quoi il sert :** Énergie nette des protéines (kJ/g), mode énergie nette.
- **Valeur dans l'app :** 13,2 ; plage de l'app : 6,6 à 19,8 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** protéine 11,5 à 14,7 ; lipides 32,0 à 35,8 kJ/g
- **Référence :** [Énergie nette : amidon et fibres, Wageningen](https://research.wur.nl/en/publications/energy-utilisation-efficiencies-of-digestible-starch-and-non-star/) ; [Énergie nette selon la température](https://edepot.wur.nl/634101) ; [Schrama et al. 2018, énergie nette](https://www.researchgate.net/publication/323968457_Energy_efficiency_of_digestible_protein_fat_and_carbohydrate_utilisation_for_growth_in_rainbow_trout_and_Nile_tilapia)
- **Livre, thèses et article lus :** 11,5 kJ par g de protéine digestible ([article 23](https://doi.org/10.1017/S0007114518000259)) : l'app met 13,2, un peu au-dessus
- **Au minimum (6,6) :** aucun effet visible
- **Au maximum (19,8) :** aucun effet visible
- **Place dans le code :** défini `fish.py:202` ; utilisé `fish.py:132`, `601`, `engine.py:1019`
- **À savoir :** Valeurs exactes de l'étude de Wageningen (13,2 et 33,5).

#### `fish.ne_fat` ✅

- **À quoi il sert :** Énergie nette des lipides (kJ/g).
- **Valeur dans l'app :** 33,5 ; plage de l'app : 16,75 à 50,25 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** protéine 11,5 à 14,7 ; lipides 32,0 à 35,8 kJ/g
- **Référence :** [Énergie nette : amidon et fibres, Wageningen](https://research.wur.nl/en/publications/energy-utilisation-efficiencies-of-digestible-starch-and-non-star/) ; [Énergie nette selon la température](https://edepot.wur.nl/634101) ; [Schrama et al. 2018, énergie nette](https://www.researchgate.net/publication/323968457_Energy_efficiency_of_digestible_protein_fat_and_carbohydrate_utilisation_for_growth_in_rainbow_trout_and_Nile_tilapia)
- **Livre, thèses et article lus :** 35,8 kJ par g de lipides digestibles ([article 23](https://doi.org/10.1017/S0007114518000259)) : l'app est un peu au-dessous
- **Au minimum (16,75) :** aucun effet visible
- **Au maximum (50,25) :** aucun effet visible
- **Place dans le code :** défini `fish.py:203` ; utilisé `fish.py:132`, `602`, `engine.py:1020`
- **À savoir :** Valeurs exactes de l'étude de Wageningen (13,2 et 33,5).

#### `fish.ne_starch` ✅

- **À quoi il sert :** Énergie nette de l'amidon (kJ/g).
- **Valeur dans l'app :** 12,5 ; plage de l'app : 6,25 à 18,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** glucides 10,6 à 11,3 ; efficacité de l'amidon 73 % (soit 12,6 kJ/g)
- **Référence :** [Énergie nette : amidon et fibres, Wageningen](https://research.wur.nl/en/publications/energy-utilisation-efficiencies-of-digestible-starch-and-non-star/) ; [Schrama et al. 2018, énergie nette](https://www.researchgate.net/publication/323968457_Energy_efficiency_of_digestible_protein_fat_and_carbohydrate_utilisation_for_growth_in_rainbow_trout_and_Nile_tilapia)
- **Livre, thèses et article lus :** 11,3 kJ par g de glucides digestibles, amidon et fibres ensemble ([article 23](https://doi.org/10.1017/S0007114518000259))
- **Au minimum (6,25) :** aucun effet visible
- **Au maximum (18,75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:204` ; utilisé `fish.py:133`, `603`, `engine.py:1021`

#### `fish.ne_nsp` ✅

- **À quoi il sert :** Énergie nette des fibres (kJ/g).
- **Valeur dans l'app :** 0,9 ; plage de l'app : 0,45 à 1,35 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** efficacité des fibres 5 % (soit 0,9 kJ/g)
- **Référence :** [Énergie nette : amidon et fibres, Wageningen](https://research.wur.nl/en/publications/energy-utilisation-efficiencies-of-digestible-starch-and-non-star/)
- **Au minimum (0,45) :** aucun effet visible
- **Au maximum (1,35) :** aucun effet visible
- **Place dans le code :** défini `fish.py:205` ; utilisé `fish.py:134`, `604`, `engine.py:1022`

#### `fish.starch_frac_nfe` 🟡

- **À quoi il sert :** Part d'amidon dans l'extractif non azoté.
- **Valeur dans l'app :** 0,68 ; plage de l'app : 0,34 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,39 à 0,41 dans un aliment riche en fibres (article lu)
- **Livre, thèses et article lus :** amidon et sucres = 39 à 41 % des glucides, dans un aliment choisi très riche en fibres. Un aliment courant en contient plus ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,34) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `fish.py:206` ; utilisé `fish.py:131`, `599`, `engine.py:1018`
- **À savoir :** À calculer avec la composition de votre aliment. Sert seulement en mode énergie nette.

#### `fish.ADC_Starch` ✅

- **À quoi il sert :** Digestibilité de l'amidon.
- **Valeur dans l'app :** 0,962 ; plage de l'app : 0,481 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 98 % (article lu)
- **Livre, thèses et article lus :** amidon digéré à 98,1–98,5 % ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,481) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `fish.py:207` ; utilisé `fish.py:133`, `603`, `engine.py:1021`
- **À savoir :** Sert seulement en mode énergie nette.

#### `fish.ADC_NSP` ✅

- **À quoi il sert :** Digestibilité des fibres.
- **Valeur dans l'app :** 0,243 ; plage de l'app : 0,1215 à 0,3645 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 24,3 % en moyenne sur 95 cas ; 23 à 73 % dans un essai (résumé de recherche seulement)
- **Référence :** [Glucides chez le tilapia, méta-analyse](https://agris.fao.org/search/en/records/64746aec2d3f560f80a86628) ; [Amidon ou fibres chez le tilapia du Nil, Wageningen](https://research.wur.nl/en/publications/the-effect-of-type-of-carbohydrate-starch-vs-nonstarch-polysaccha)
- **Livre, thèses et article lus :** fibres digérées à 27,3–28,6 % ; 33,6–38,4 % avec enzymes ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,1215) :** aucun effet visible
- **Au maximum (0,3645) :** aucun effet visible
- **Place dans le code :** défini `fish.py:208` ; utilisé `fish.py:134`, `604`, `engine.py:1022`
- **À savoir :** Sert seulement en mode énergie nette.

#### `fish.fat_pellet` ⚙️

- **À quoi il sert :** Lipides de l'aliment.
- **Valeur dans l'app :** 0,06 ; plage de l'app : 0,03 à 0,09 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,03) :** aucun effet visible
- **Au maximum (0,09) :** aucun effet visible
- **Place dans le code :** défini `fish.py:212` ; utilisé `fish.py:484`, `engine.py:1009`
- **À savoir :** À lire sur l'étiquette du sac.

#### `fish.carb_pellet` ⚙️

- **À quoi il sert :** Glucides de l'aliment ; négatif = calculés par différence.
- **Valeur dans l'app :** −1 ; plage de l'app : −0,5 à −1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Effet :** négatif = calculés par différence. Plus de glucides : plus d'énergie digestible, mais bien moins efficace que les lipides
- **Place dans le code :** défini `fish.py:213` ; utilisé `fish.py:485`, `engine.py:1009`
- **À savoir :** À lire sur l'étiquette du sac.

#### `fish.fiber_pellet` ⚙️

- **À quoi il sert :** Fibres de l'aliment.
- **Valeur dans l'app :** 0,05 ; plage de l'app : 0,025 à 0,075 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,025) :** aucun effet visible
- **Au maximum (0,075) :** aucun effet visible
- **Place dans le code :** défini `fish.py:214` ; utilisé `fish.py:495`, `engine.py:1013`
- **À savoir :** À lire sur l'étiquette du sac.

#### `fish.moisture_pellet` ⚙️

- **À quoi il sert :** Humidité de l'aliment.
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,05) :** aucun effet visible
- **Au maximum (0,15) :** aucun effet visible
- **Place dans le code :** défini `fish.py:215` ; utilisé `fish.py:496`, `engine.py:1013`
- **À savoir :** À lire sur l'étiquette du sac.

#### `fish.ADC_Fat_pellet` ✅

- **À quoi il sert :** Digestibilité des lipides.
- **Valeur dans l'app :** 0,9 ; plage de l'app : 0,45 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** énergie du maïs digérée à 0,86 ; matière sèche de l'amidon 0,71
- **Référence :** [Digestibilité, SciELO (maïs, son, amidon)](https://www.scielo.br/j/pab/a/MHfXYzCYQ5xWnsTBSjjf5xf/?format=html&lang=en&ilang=en)
- **Articles lus :** lipides digérés à 92,4–93,7 % ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** lipides digérés à 87,1–91,6 % ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,45) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `fish.py:216` ; utilisé `fish.py:486`, `engine.py:1016`, `1020`
- **À savoir :** Comparaison indirecte : pas de coefficient publié trouvé pour un aliment complet.

#### `fish.ADC_Carb_pellet` ✅

- **À quoi il sert :** Digestibilité des glucides.
- **Valeur dans l'app :** 0,73 ; plage de l'app : 0,365 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** énergie du maïs digérée à 0,86 ; matière sèche de l'amidon 0,71
- **Référence :** [Digestibilité, SciELO (maïs, son, amidon)](https://www.scielo.br/j/pab/a/MHfXYzCYQ5xWnsTBSjjf5xf/?format=html&lang=en&ilang=en)
- **Articles lus :** glucides digérés à 72,5 % ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** glucides digérés à 55,9–61,7 % (aliment riche en fibres) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,365) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `fish.py:217` ; utilisé `fish.py:487`, `engine.py:1017`
- **À savoir :** Comparaison indirecte : pas de coefficient publié trouvé pour un aliment complet.

#### `fish.probiotic_adc_gain` 🟡

- **À quoi il sert :** Gain de digestion avec probiotique à pleine dose.
- **Valeur dans l'app :** 0,04 ; plage de l'app : 0 à 0,3 (curseur du tableau de bord)
- **Plage publiée :** effets positifs mais variables
- **Référence :** [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Maas et al. 2021, probiotique et enzymes en eau claire](https://doi.org/10.1016/j.aquaculture.2020.736226) ; [Asha et al. 2024, trois produits du commerce en biofloc](https://doi.org/10.3390/biology13050299)
- **Livre, thèses et article lus :** *Bacillus* : lipides mieux digérés (87,1 → 89,8 %), protéine non (89,1 → 89,0 %) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0) :** aucun effet visible
- **Au maximum (0,3) :** aucun effet visible
- **Place dans le code :** défini `fish.py:250` ; utilisé `fish.py:497`
- **À savoir :** Vingt-six essais sur tilapia reçus le 30 décembre 2026 ; voir `CATALOGUE_ETUDES_PROBIOTIQUES.md`. Sur les 26, **quinze montrent un gain de croissance ou de conversion, et huit n'en montrent aucun** : S010 (trois souches, aucun écart de poids final), S012 (*Cetobacterium* 10⁸ UFC/g, aucun écart), S016 (aucun écart après quatre semaines), S021 (croissance légèrement plus faible que le témoin), S020 (biofloc) et S011 (RAS). Les essais les plus favorables (S013 : conversion 0,7 contre 1,4 ; S003 : poids +9,9 %) sont en bacs d'aquarium ; **les trois essais menés en biofloc ou en RAS ne montrent aucun gain**. Un gain de 4 % reste donc le haut de ce que l'élevage réel soutient, et zéro serait défendable en biofloc. Maas 2021 (lu en entier) : indice de conversion 1,33 → 1,25 en eau claire, croissance +5,5 % ; Asha 2024 : écarts d'indice non significatifs entre trois produits.  Voir REFERENCES.md, sources 11 à 20.
