### 3.2 Aération, gaz et pression

Comment l'oxygène entre et comment le CO₂, l'azote et l'ammoniac sortent.

#### `bio.k_La_20` ⚙️

- **À quoi il sert :** Capacité d'aération à 20 °C (1/h) : vitesse à laquelle l'oxygène entre dans l'eau.
- **Valeur dans l'app :** 6 ; plage de l'app : 1 à 15 (curseur du tableau de bord)
- **Référentiel du projet :** 4,5 /h ; plage [2 ; 10] /h ; littérature, preuve B. Source : R2 M4 — transfert volumique O2 @20°C ; ×24 pour passer en /j
- **Au minimum (1) :** poids final 435 g (−13 %) ; FCR 1,26 ; O₂ minimum 1,3 mg/L ; électricité 1,68 kWh/kg ; marge 2493
- **Au maximum (15) :** poids final 466 g (−6,5 %) ; FCR 1,21 ; O₂ minimum 6 mg/L ; MES moyennes 369 ; électricité 14,7 kWh/kg ; marge −452
- **Place dans le code :** défini `biology.py:51` ; utilisé `biology.py:418`, `engine.py:377`, `384`, `526` et 1 autre ligne
- **À savoir :** Dépend de votre aérateur : à demander au vendeur ou à mesurer.

#### `bio.theta_aer` 📐

- **À quoi il sert :** Correction de l'aération avec la température.
- **Valeur dans l'app :** 1,024
- **Plage publiée :** 1,024 : valeur normalisée du transfert d'oxygène
- **Livre, thèses et article lus :** 1,024, de 1,005 à 1,030 (manuel 28)
- **Référentiel du projet :** 1,024 ; plage [1,015 ; 1,03] ; littérature, preuve B. Source : R2 M4 — ASCE (2007)
- **Au minimum (1,01) :** poids final 502 g (+0,67 %)
- **Au maximum (1,04) :** poids final 494 g (−0,8 %) ; O₂ minimum 4,9 mg/L
- **Place dans le code :** défini `biology.py:52` ; utilisé `biology.py:418`, `engine.py:377`, `384`, `526`
- **À savoir :** Classique ; non relue dans un article ici.

#### `bio.alpha_aer` 🟡

- **À quoi il sert :** Efficacité de l'aération en eau chargée / eau propre.
- **Valeur dans l'app :** 0,85 ; plage de l'app : 0,3 à 1 (curseur du tableau de bord)
- **Plage publiée :** rendement réel 40–60 % du rendement en eau propre (source secondaire) ; environ 1,1 à 1 g/L dans une thèse
- **Référence :** [Boyd 1998, aération des étangs](https://ecowin.org/pdf/documents/Boyd%201998%20pond%20aeration%20systems.pdf)
- **Référentiel du projet :** 0,85 ; plage [0,7 ; 0,95] ; littérature, preuve B. Source : R2 M4 — Timmons & Ebeling (2010)
- **Au minimum (0,3) :** poids final 511 g (+2,5 %) ; O₂ minimum 2,5 mg/L ; MES moyennes 198 ; électricité 6,57 kWh/kg ; marge 1870
- **Au maximum (1) :** poids final 493 g (−1,1 %) ; O₂ minimum 4,9 mg/L
- **Place dans le code :** défini `biology.py:53` ; utilisé `biology.py:417`, `engine.py:377`, `384`, `527`
- **À savoir :** Peu d'accord entre les sources : 0,3 à 1,1.

#### `bio.alpha_tss_k` ✅

- **À quoi il sert :** Perte d'efficacité d'aération par g de MES (m³/g).
- **Valeur dans l'app :** 0,0000771 ; plage de l'app : 0,00003855 à 0,0001157 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** baisse exponentielle avec les solides ; alpha 0,32–0,41 à 10 g/L
- **Référence :** [Transfert d'O₂ en bioréacteur à membrane](https://pubmed.ncbi.nlm.nih.gov/22049761/)
- **Référentiel du projet :** 0 m3/g MS ; plage [0 ; 0,005] m3/g MS ; hypothèse, preuve C. Source : α = α_aer·exp(−k·TSS) : décroissance exponentielle avec les solides (Günder 2001 ; Fröse 2001, via Henkel 2010 ; Krampe & Krauth 2003)
- **Au minimum (0,00003855) :** aucun effet visible
- **Au maximum (0,0001157) :** aucun effet visible
- **Place dans le code :** défini `biology.py:54` ; utilisé `biology.py:417`, `engine.py:378`, `385`, `527`
- **À savoir :** 0,0771 par g/L donne 0,39 à 10 g/L (avec 0,85 au départ) : dans la plage.

#### `bio.P_atm_kPa` 📐

- **À quoi il sert :** Pression de l'air (kPa) ; baisse avec l'altitude.
- **Valeur dans l'app :** 101,325 ; plage de l'app : 80 à 101,3 (physique : niveau de la mer à ~1900 m)
- **Plage publiée :** 101,325 kPa au niveau de la mer ; environ 425 ppm
- **Référentiel du projet :** 93,76 kPa ; plage [70 ; 105] kPa ; littérature, preuve A. Source : R2 M4 (site 650 m = 93,76 kPa ; niveau de la mer = 101,325 kPa) ; facteur de pression Benson & Krause (1984) — pression atmosphérique locale du bassin ; utilisée par la correction de pression B&K, pas par la solubilité de Henry se
- **Au minimum (80) :** poids final 491 g (−1,5 %) ; O₂ minimum 3,7 mg/L ; électricité 6,29 kWh/kg ; marge 1836
- **Au maximum (101,3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:55` ; utilisé `biology.py:420`, `424`, `429`

#### `bio.co2_ppm` 📐

- **À quoi il sert :** CO2 de l'air (ppm).
- **Valeur dans l'app :** 425 ; plage de l'app : 212,5 à 637,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 101,325 kPa au niveau de la mer ; environ 425 ppm
- **Au minimum (212,5) :** poids final 495 g (−0,63 %)
- **Au maximum (637,5) :** poids final 502 g (+0,74 %)
- **Place dans le code :** défini `biology.py:56` ; utilisé `biology.py:424`

#### `bio.DO_cible` ⚙️

- **À quoi il sert :** O2 visé par l'aération (mg/L) ; fixé par le pilote s'il est actif.
- **Valeur dans l'app :** 4,5 ; plage de l'app : 3 à 7 (curseur du tableau de bord)
- **Plage publiée :** > 5 mg/L conseillé
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tran-Duy, appétit et O₂ (Wageningen)](https://research.wur.nl/en/publications/feed-intake-growth-and-metabolism-of-nile-tilapia-oreochromis-nil/)
- **Articles lus :** plus de 5 mg/L (revue) ; essais réussis à 5,0 et 6,1–7,4 ([article 15](https://doi.org/10.3390/ani14101489) ; [article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x))
- **Référentiel du projet :** 0 g O2/m3 ; plage [0 ; 12] g O2/m3 ; hypothèse, preuve D. Source : conduite : consigne d'aeration (0 = action desactivee)
- **Au minimum (3) :** O₂ minimum 3,7 mg/L
- **Au maximum (7) :** poids final 495 g (−0,71 %) ; O₂ minimum 5,2 mg/L ; électricité 6,3 kWh/kg ; marge 1864
- **Place dans le code :** défini `biology.py:57` ; utilisé `biology.py:416`, `engine.py:525`, `539`, `603` et 2 autres lignes

#### `bio.kla_boost_max` ⬜

- **À quoi il sert :** Surplus maximal d'aération quand l'O2 est sous la cible.
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 2 ; plage [0 ; 9] ; hypothèse, preuve D. Source : conduite : marge de brasse disponible (0 = aucune)
- **Au minimum (1) :** O₂ minimum 4,4 mg/L
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:58` ; utilisé `biology.py:416`, `engine.py:525`, `539`

#### `bio.f_CO2_O2` 🟡

- **À quoi il sert :** Dégazage du CO2 relatif à l'O2.
- **Valeur dans l'app :** 0,88 ; plage de l'app : 0,44 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,85 à 0,87
- **Référence :** [Dégazage du CO₂ (note technique, source secondaire)](https://bioprocesstools.com/blog/dissolved-co2-bioreactor-scale-up/)
- **Référentiel du projet :** 0,88 ; littérature, preuve D. Source : R2 M4 — k_La,CO2 / k_La,O2 ; inline dans R2, non repris au tableau M4
- **Au minimum (0,44) :** poids final 506 g (+1,5 %)
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `biology.py:59` ; utilisé `biology.py:425`

#### `bio.f_N2_O2` ✅

- **À quoi il sert :** Dégazage du N2 relatif à l'O2.
- **Valeur dans l'app :** 0,95 ; plage de l'app : 0,475 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,83 mesuré ; 1,05–1,10 calculé
- **Référence :** [Aération, Pêches et Océans Canada](https://waves-vagues.dfo-mpo.gc.ca/Library/451.pdf)
- **Référentiel du projet :** 0,95 ; plage [0,5 ; 1,5] ; littérature, preuve B. Source : ratio des coefficients de transfert liquide kLa(N2)/kLa(O2) = (D_N2/D_O2)^0,5 (deux-films, n=0,5) — 0,95 = (D_N2/D_O2)^0,5 ; rapport de diffusivité liquide, sans calibration
- **Au minimum (0,475) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `biology.py:60` ; utilisé `biology.py:430`

#### `bio.k_NH3_20` 🟡

- **À quoi il sert :** Volatilisation de l'ammoniac à 20 °C.
- **Valeur dans l'app :** 0,0566 ; plage de l'app : 0,0283 à 0,0849 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,0566 vient de Stratton 1969 ; un article de 2010 prévient que ce n’est pas un vrai coefficient de transfert (résumé de recherche seulement)
- **Référence :** [Volatilisation de l'ammoniac, étangs MEDLI](https://science.qld.gov.au/__data/assets/pdf_file/0025/273373/qwmn-medli-pond-chemistry-module.pdf) ; [Camargo Valero et Mara 2010, départ de l’ammoniac dans l’air](https://eprints.whiterose.ac.uk/id/eprint/42803/)
- **Référentiel du projet :** 0,0566 m/d ; plage [0,005 ; 0,5] m/d ; littérature, preuve B. Source : coefficient de transfert liquide de NH3 à 20 °C, K_l = (0,0566/d)·exp(0,13(T−20)) (Stratton 1968/1969) — k_vol = k_NH3_20 / profondeur × theta_NH3^(T−20) ; non calibré pour ce bassin (bulles/brassage)
- **Au minimum (0,0283) :** aucun effet visible
- **Au maximum (0,0849) :** aucun effet visible
- **Place dans le code :** défini `biology.py:61` ; utilisé `biology.py:431`
- **À savoir :** Valeur utilisée hors de son sens d'origine. En biofloc, l'ammoniac parti dans l'air est faible devant la nitrification.

#### `bio.theta_NH3` ⬜

- **À quoi il sert :** Correction de la volatilisation avec la température.
- **Valeur dans l'app :** 1,1388
- **Plage publiée :** aucune trouvée pour ce coefficient
- **Référence :** [Volatilisation de l'ammoniac, étangs MEDLI](https://science.qld.gov.au/__data/assets/pdf_file/0025/273373/qwmn-medli-pond-chemistry-module.pdf) ; [Camargo Valero et Mara 2010, départ de l’ammoniac dans l’air](https://eprints.whiterose.ac.uk/id/eprint/42803/)
- **Référentiel du projet :** 1,1388 ; plage [1 ; 1,3] ; littérature, preuve B. Source : facteur thermique exp(0,13) de la volatilisation NH3 (Stratton 1968/1969) — 1,1388 = exp(0,13) ; neutre à 20 °C
- **Au minimum (1,05) :** aucun effet visible
- **Au maximum (1,2) :** aucun effet visible
- **Place dans le code :** défini `biology.py:62` ; utilisé `biology.py:431`
- **À savoir :** origine non retrouvée. Un article de 2010 prévient que la formule de Stratton (1969), souvent utilisée pour ce calcul, n'est pas un vrai coefficient de transfert (résumé de recherche seulement).
