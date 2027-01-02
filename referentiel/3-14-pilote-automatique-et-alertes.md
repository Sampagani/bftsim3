### 3.14 Pilote automatique et alertes

Ce que le pilote surveille et corrige.

#### `pilot.enabled` ⚙️

- **À quoi il sert :** Pilote automatique actif.
- **Valeur dans l'app :** on
- **Si on le met sur off :** O₂ minimum 4,4 mg/L
- **Place dans le code :** défini `advisor.py:23` ; utilisé `advisor.py:193`, `engine.py:726`, `728`

#### `pilot.target_do` ⚙️

- **À quoi il sert :** Oxygène visé par le pilote (mg/L).
- **Valeur dans l'app :** 5 ; plage de l'app : 3 à 7 (curseur du tableau de bord)
- **Plage publiée :** > 5 mg/L conseillé
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tran-Duy, appétit et O₂ (Wageningen)](https://research.wur.nl/en/publications/feed-intake-growth-and-metabolism-of-nile-tilapia-oreochromis-nil/)
- **Articles lus :** plus de 5 mg/L (revue) ; essais réussis à 5,0 et 6,1–7,4 ([article 15](https://doi.org/10.3390/ani14101489) ; [article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x))
- **Au minimum (3) :** O₂ minimum 3,7 mg/L
- **Au maximum (7) :** poids final 495 g (−0,71 %) ; O₂ minimum 5,2 mg/L ; électricité 6,3 kWh/kg ; marge 1864
- **Place dans le code :** défini `advisor.py:25` ; utilisé `advisor.py:232`, `234`

#### `pilot.do_margin_ff` ⚙️

- **À quoi il sert :** Marge d'O2 ajoutée en cas de H2S ou de CO2 élevé (mg/L).
- **Valeur dans l'app :** 0,8 ; plage de l'app : 0,4 à 1,2 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,4) :** aucun effet visible
- **Au maximum (1,2) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:26` ; utilisé `advisor.py:234`

#### `pilot.tss_cible` ✅

- **À quoi il sert :** MES visées par le pilote (mg/L).
- **Valeur dans l'app :** 400 (avant : 500)
- **Plage publiée :** 300–500 mg/L (tilapia) ; 200–400 (Avnimelech)
- **Référence :** [Hargreaves 2013, SRAC 4503 (biofloc)](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf) ; [Revue « Water quality in biofloc technology »](https://www.scribd.com/document/789084162/Water-quality-in-biofloc-technology-BFT-an-applied-review-for-an-evolving-aquaculture)
- **Articles lus :** 356 à 468 mg/L et 409 à 473 mg/L dans deux essais ; 249 à 650 en nurserie (600 voulu au plus) ; revues : 240 à 350, ou souvent moins de 500 ([article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 15](https://doi.org/10.3390/ani14101489) ; [article 16](https://doi.org/10.1155/2024/7496572))
- **Livre, thèses et article lus :** objectif 200 à 500 mg/L (sandre) ([article 19](https://dumas.ccsd.cnrs.fr/dumas-05899695)) ; 200 à 500 mg/L suffisent, rester sous 1 000 (guide 29)
- **Référentiel du projet (`TSS_cible`) :** 500 g MS/m3 ; plage [250 ; 600] g MS/m3 ; littérature, preuve B. Source : R2 M6 (Gaona 2017) — seuil de soutirage ; au-delà seulement, jamais en continu
- **Au minimum (250) :** (mesuré avec l'ancien modèle) NH₃ max 0,15 ; nitrite max 0,426 ; nitrate final 561 ; MES moyennes 204 ; eau 91,4 m³
- **Au maximum (650) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Place dans le code :** défini `advisor.py:28` ; utilisé `advisor.py:221`
- **À savoir :** Suit la cible de purge. Avant : 550 dans le scénario par défaut.

#### `pilot.carbon_tss_cutoff` ⚙️

- **À quoi il sert :** Le carbone baisse au-delà de cette part de tss_cible.
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,5) :** aucun effet visible
- **Au maximum (1,5) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:29` ; utilisé `advisor.py:221`

#### `pilot.smart_feed_on` ⚙️

- **À quoi il sert :** Le pilote coupe la ration en cas de stress.
- **Valeur dans l'app :** on
- **Si on le met sur off :** aucun effet visible
- **Place dans le code :** défini `advisor.py:31` ; utilisé `advisor.py:212`

#### `pilot.feed_frac_base` ⚙️

- **À quoi il sert :** Ration de base du pilote (part de la table).
- **Valeur dans l'app :** 0,82 ; plage de l'app : 0,75 à 1 (curseur du tableau de bord)
- **Plage publiée :** ration réduite de 20 à 25 % tolérée en biofloc ; au-delà de 20–30 % la croissance baisse
- **Vérifié le 2 janvier 2027** (résumés seulement) : 15 % de moins chez l'alevin et 25 % chez le juvénile sans perte ; un essai de 3 à 30 g trouve 4,3 à 6,1 % du poids par jour. Un autre essai, un jour sans aliment par semaine, perd en croissance. Rien trouvé au-dessus de 150 g. Détails : `REFERENCES.md` n° 53
- **Référence :** [Bambi Langa 2026, ration réduite en biofloc](https://onlinelibrary.wiley.com/doi/full/10.1155/are/6748659)
- **Articles lus :** 2,0 à 1,3 % du poids par jour de 72 à 315 g ; 3 à 2 % de 11 à 33 g ; 12,7 % (0,5–5 g), 6,8 % (5–10 g), 5,95 % (10–20 g) ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Au minimum (0,6) :** poids final 291 g (−42 %) ; survie 95,5 % ; O₂ minimum 5,4 mg/L ; nitrate final 509 ; MES moyennes 192 ; bicarbonate 303 kg ; électricité 9,48 kWh/kg ; marge 556
- **Au maximum (1) :** poids final 690 g (+38 %) ; FCR 1,29 ; O₂ minimum 4,1 mg/L ; nitrite max 0,321 ; nitrate final 589 ; MES moyennes 362 ; bicarbonate 659 kg ; électricité 4,17 kWh/kg ; eau 82,5 m³ ; marge 2869
- **Place dans le code :** défini `advisor.py:32` ; utilisé `advisor.py:194`, `211`, `214`
- **À savoir :** La valeur 0,82 (−18 %) est dans la zone tolérée.

#### `pilot.feed_frac_min` ⚙️

- **À quoi il sert :** Ration minimale du pilote.
- **Valeur dans l'app :** 0,65 ; plage de l'app : 0,4 à 0,8 (curseur du tableau de bord)
- **Au minimum (0,4) :** aucun effet visible
- **Au maximum (0,8) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:33` ; utilisé `advisor.py:214`

#### `pilot.fcr_target_max` ⚙️

- **À quoi il sert :** FCR au-delà duquel le diagnostic alerte.
- **Valeur dans l'app :** 1,3 ; plage de l'app : 1,1 à 1,6 (curseur du tableau de bord)
- **Plage publiée :** essais UVI : 1,7 à 1,9 ; biofloc 0,9 à 1,4
- **Au minimum (1,1) :** aucun effet visible
- **Au maximum (1,6) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:34` ; utilisé `advisor.py:322`, `324`

#### `pilot.o2_hypoxia` ✅

- **À quoi il sert :** Oxygène sous lequel le pilote coupe la ration (mg/L).
- **Valeur dans l'app :** 3 ; plage de l'app : 1,5 à 5 (curseur du tableau de bord)
- **Plage publiée :** sous 3 mg/L l'appétit et la croissance baissent
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tran-Duy, appétit et O₂ (Wageningen)](https://research.wur.nl/en/publications/feed-intake-growth-and-metabolism-of-nile-tilapia-oreochromis-nil/)
- **Au minimum (1,5) :** aucun effet visible
- **Au maximum (5) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:36` ; utilisé `advisor.py:198`, `199`, `242`, `270`

#### `pilot.uia_alert` ✅

- **À quoi il sert :** Ammoniac libre qui fait couper la ration (mg N/L).
- **Valeur dans l'app :** 0,08 ; plage de l'app : 0,02 à 0,3 (curseur du tableau de bord)
- **Plage publiée :** rester sous 0,07 à 0,10 mg N/L
- **Référence :** [El-Shafai et al. 2004, NH₃ chronique](https://ui.adsabs.harvard.edu/abs/2004Aquac.232..117E/abstract)
- **Au minimum (0,02) :** aucun effet visible
- **Au maximum (0,3) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:37` ; utilisé `advisor.py:201`, `202`, `244`

#### `pilot.dens_limit_frac` ⚙️

- **À quoi il sert :** Seuil de limitation par la densité dans le diagnostic.
- **Valeur dans l'app :** 0,35 ; plage de l'app : 0,175 à 0,525 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,175) :** aucun effet visible
- **Au maximum (0,525) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:38` ; utilisé `advisor.py:246`

#### `pilot.floc_rich_threshold` ⚙️

- **À quoi il sert :** Floc au-delà duquel la ration est réduite (g/m³).
- **Valeur dans l'app :** 250 ; plage de l'app : 125 à 375 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (125) :** aucun effet visible
- **Au maximum (375) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:39` ; utilisé `advisor.py:213`

#### `pilot.uia_cut_floor` ⚙️

- **À quoi il sert :** Ration minimale gardée quand l'ammoniac libre est haut (part).
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0,15 à 0,45 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,15) :** aucun effet visible
- **Au maximum (0,45) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:41` ; utilisé `advisor.py:202`

#### `pilot.uia_cut_slope` ⚙️

- **À quoi il sert :** Hausse d'ammoniac libre qui fait passer la ration de 100 % à 0 (mg N/L).
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,075) :** aucun effet visible
- **Au maximum (0,225) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:42` ; utilisé `advisor.py:202`

#### `pilot.graz_bonus` ⚙️

- **À quoi il sert :** Baisse de ration quand le floc est riche ; 0 = désactivé.
- **Valeur dans l'app :** 0
- **Place dans le code :** défini `advisor.py:43` ; utilisé `advisor.py:213`

#### `pilot.ff_boost` ⚙️

- **À quoi il sert :** Oxygène ajouté à la consigne quand la biomasse est forte (mg/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:45` ; utilisé `advisor.py:231`

#### `pilot.bio_ref_kg_m3` ⚙️

- **À quoi il sert :** Biomasse à laquelle ce supplément d'oxygène est complet (kg/m³).
- **Valeur dans l'app :** 25 ; plage de l'app : 12,5 à 37,5 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** réglage du pilote : choix de conduite, aucune référence scientifique nécessaire
- **Au minimum (12,5) :** aucun effet visible
- **Au maximum (37,5) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:46` ; utilisé `advisor.py:231`

#### `pilot.uia_alert_diag` ✅

- **À quoi il sert :** Ammoniac libre d'alerte du diagnostic (mg N/L).
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** rester sous 0,07 à 0,10 mg N/L
- **Référence :** [El-Shafai et al. 2004, NH₃ chronique](https://ui.adsabs.harvard.edu/abs/2004Aquac.232..117E/abstract)
- **Au minimum (0,05) :** aucun effet visible
- **Au maximum (0,15) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:47` ; utilisé `advisor.py:274`

#### `pilot.no3_alert` 🟡

- **À quoi il sert :** Nitrate d'alerte du diagnostic (mg N/L).
- **Valeur dans l'app :** 100 ; plage de l'app : 50 à 150 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** aucun effet jusqu'à 500 mg N/L
- **Référence :** [Monsees et al. 2017, nitrate](https://thefishsite.com/articles/chronic-exposure-to-high-nitrate-concentration-reduces-growth-and-affects-health-of-juvenile-nile-tilapia-in-ras)
- **Au minimum (50) :** aucun effet visible
- **Au maximum (150) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:48` ; utilisé `advisor.py:283`
- **À savoir :** 100 est très prudent ; l'alerte terrain est à 300.

#### `pilot.bed_load_alert` ⚙️

- **À quoi il sert :** Boue organique du fond qui déclenche l'alerte (g DCO/m²).
- **Valeur dans l'app :** 60 ; plage de l'app : 30 à 90 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (30) :** aucun effet visible
- **Au maximum (90) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:49` ; utilisé `advisor.py:310`, `312`

#### `pilot.bed_load_ms_alert` ⚙️

- **À quoi il sert :** Boue totale du fond qui déclenche l'alerte (g/m²).
- **Valeur dans l'app :** 200 ; plage de l'app : 100 à 300 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (100) :** aucun effet visible
- **Au maximum (300) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:50` ; utilisé `advisor.py:315`, `317`

#### `pilot.no2_alert` 🟡

- **À quoi il sert :** Nitrite d'alerte (mg N/L).
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h de 8 mg N/L (poisson de 91 g)
- **Référence :** [Atwood et al. 2001, nitrite, taille et chlorure](https://www.researchgate.net/publication/232847781_Toxicity_of_Nitrite_to_Nile_Tilapia_Effect_of_Fish_Size_and_Environmental_Chloride)
- **Livre, thèses et article lus :** objectif moins de 1 mg/L (sandre) ([article 19](https://dumas.ccsd.cnrs.fr/dumas-05899695))
- **Au minimum (1) :** aucun effet visible
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:52` ; utilisé `advisor.py:178`, `276`
- **À savoir :** Pas de seuil chronique publié trouvé.

#### `pilot.no2_cut_thresh` 🟡

- **À quoi il sert :** Nitrite qui coupe la ration (mg N/L).
- **Valeur dans l'app :** 5 ; plage de l'app : 2,5 à 7,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h de 8 mg N/L (poisson de 91 g)
- **Référence :** [Atwood et al. 2001, nitrite, taille et chlorure](https://www.researchgate.net/publication/232847781_Toxicity_of_Nitrite_to_Nile_Tilapia_Effect_of_Fish_Size_and_Environmental_Chloride)
- **Au minimum (2,5) :** aucun effet visible
- **Au maximum (7,5) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:53` ; utilisé `advisor.py:203`, `204`
- **À savoir :** Pas de seuil chronique publié trouvé.

#### `pilot.cl_no2_min_ratio` 🟡

- **À quoi il sert :** Rapport chlorure/nitrite sous lequel on alerte.
- **Valeur dans l'app :** 6 ; plage de l'app : 3 à 9 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** au moins 9 à 10 pour 1 (silure) ; 50–150 dans des cas de tilapia
- **Référence :** [SRAC 462, nitrite en étang](http://agrilife.org/fisheries/files/2013/09/SRAC-Publication-No.-0462-%E2%80%93-Nitrite-in-Fish-Ponds.pdf) ; [Trois cas d'empoisonnement au nitrite en RAS](https://actavet.vfu.cz/media/pdf/avb_2005074010129.pdf)
- **Livre, thèses et article lus :** chlorure 10 à 20 fois plus haut que le nitrite pour protéger (article 17)
- **Au minimum (3) :** aucun effet visible
- **Au maximum (9) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:54` ; utilisé `advisor.py:278`, `279`, `calculatrices.py:41`
- **À savoir :** Le seuil d'alerte 6 est sous la recommandation de 10. Vérifier si le rapport est en NO₂ ou en N.

#### `pilot.h2s_free_alert` 🟡

- **À quoi il sert :** H₂S libre d'alerte (mg S/L).
- **Valeur dans l'app :** 0,015 ; plage de l'app : 0,0075 à 0,0225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** limite de long terme 0,002 mg/L ; LC50 0,02–0,05
- **Référence :** [H₂S en aquaculture, Global Seafood Alliance](https://www.globalseafood.org/advocate/hydrogen-sulfide-toxic-but-manageable/)
- **Au minimum (0,0075) :** aucun effet visible
- **Au maximum (0,0225) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:55` ; utilisé `advisor.py:205`, `233`, `285`
- **À savoir :** 0,015 est proche de la LC50 basse : alerte tardive.

#### `pilot.po4_min_alert` ⚙️

- **À quoi il sert :** Phosphate minimum (mg P/L).
- **Valeur dans l'app :** 0,05 ; plage de l'app : 0,025 à 0,075 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,025) :** aucun effet visible
- **Au maximum (0,075) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:56` ; utilisé `advisor.py:296`

#### `pilot.alk_min_alert` 🟡

- **À quoi il sert :** Alcalinité minimum d'alerte (meq/L ; 1,6 = 80 mg CaCO₃/L).
- **Valeur dans l'app :** 1,6 ; plage de l'app : 0,8 à 2,4 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 100 à 250 mg CaCO₃/L
- **Référence :** [SRAC 282, tilapia en bacs](https://aquaculture.mgcafe.uky.edu/sites/aquaculture.ca.uky.edu/files/srac_282_tank_culture_of_tilapia.pdf)
- **Articles lus :** 100 à 150 mg CaCO₃/L (revue) ; plus de 150 dans un essai ; essais réussis aussi à 60–80 et vers 50 ([article 16](https://doi.org/10.1155/2024/7496572) ; [article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 2](https://doi.org/10.1155/are/6748659))
- **Livre, thèses et article lus :** garder au-dessus de 50–100 mg CaCO₃/L (17) ; objectif plus de 100, conseillé 100–150 (19) (article 17 ; [article 19](https://dumas.ccsd.cnrs.fr/dumas-05899695))
- **Au minimum (0,8) :** aucun effet visible
- **Au maximum (2,4) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:57` ; utilisé `advisor.py:288`, `289`
- **À savoir :** L'alerte du pilote (1,6 meq/L = 80 mg/L) est sous le minimum conseillé de 100.

#### `pilot.co2_free_alert_mg_l` ✅

- **À quoi il sert :** CO₂ libre d'alerte (mg/L).
- **Valeur dans l'app :** 20 ; plage de l'app : 10 à 30 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** moins de 20–25 mg/L (prudent) ; 60 toléré par le tilapia
- **Référence :** [CO₂ en RAS, Aquacultural Engineering 2012](https://archimer.ifremer.fr/doc/00072/18324/16001.pdf) ; [CO₂ en aquaculture (fournisseur)](https://aquaculturefrance.com/en/blog/carbon-dioxide-in-aquaculture-the-silent-killer-b144.html)
- **Au minimum (10) :** aucun effet visible
- **Au maximum (30) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:58` ; utilisé `advisor.py:233`, `294`, `295`

#### `pilot.tss_gill_alert` ✅

- **À quoi il sert :** MES qui font couper la ration et le carbone (mg/L).
- **Valeur dans l'app :** 500 (avant : 700)
- **Plage publiée :** 300–500 mg/L conseillés
- **Référence :** [Hargreaves 2013, SRAC 4503 (biofloc)](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf) ; [Revue « Water quality in biofloc technology »](https://www.scribd.com/document/789084162/Water-quality-in-biofloc-technology-BFT-an-applied-review-for-an-evolving-aquaculture)
- **Articles lus :** 356 à 468 mg/L et 409 à 473 mg/L dans deux essais ; 249 à 650 en nurserie (600 voulu au plus) ; revues : 240 à 350, ou souvent moins de 500 ([article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 15](https://doi.org/10.3390/ani14101489) ; [article 16](https://doi.org/10.1155/2024/7496572))
- **Livre, thèses et article lus :** objectif 200 à 500 mg/L (sandre) ([article 19](https://dumas.ccsd.cnrs.fr/dumas-05899695))
- **Au minimum (350) :** (mesuré avec l'ancien modèle) poids final 490 g (−1,7 %)
- **Au maximum (1050) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Place dans le code :** défini `advisor.py:59` ; utilisé `advisor.py:207`, `208`, `222`, `301` et 1 autre ligne
- **À savoir :** Avant : 700. Le pilote n'agit qu'à 1,2 × la MES cible au moins, pour ne pas couper la ration en continu.

#### `pilot.ph_min_alert` ✅

- **À quoi il sert :** PH minimal d'alerte.
- **Valeur dans l'app :** 6,5 ; plage de l'app : 6 à 7 (exploratoire ±0,5 pH (non validée))
- **Plage publiée :** 6 à 9
- **Référence :** [SRAC 282, tilapia en bacs](https://aquaculture.mgcafe.uky.edu/sites/aquaculture.ca.uky.edu/files/srac_282_tank_culture_of_tilapia.pdf)
- **Au minimum (6) :** aucun effet visible
- **Au maximum (7) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:61` ; utilisé `advisor.py:290`, `291`

#### `pilot.ph_max_alert` ✅

- **À quoi il sert :** PH maximal d'alerte.
- **Valeur dans l'app :** 8,5 ; plage de l'app : 8 à 9 (exploratoire ±0,5 pH (non validée))
- **Plage publiée :** 6 à 9
- **Référence :** [SRAC 282, tilapia en bacs](https://aquaculture.mgcafe.uky.edu/sites/aquaculture.ca.uky.edu/files/srac_282_tank_culture_of_tilapia.pdf)
- **Au minimum (8) :** aucun effet visible
- **Au maximum (9) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:62` ; utilisé `advisor.py:290`, `291`

#### `pilot.ph_swing_alert` ⚙️

- **À quoi il sert :** Variation de pH d'alerte.
- **Valeur dans l'app :** 0,6 ; plage de l'app : 0,1 à 1,1 (exploratoire ±0,5 pH (non validée))
- **Au minimum (0,1) :** aucun effet visible
- **Au maximum (1,1) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:63` ; utilisé `advisor.py:292`

#### `pilot.temp_min_alert` ✅

- **À quoi il sert :** Température minimale d'alerte (°C).
- **Valeur dans l'app :** 23 ; plage de l'app : 18 à 28 (exploratoire ±5 °C (non validée))
- **Plage publiée :** croissance réduite à 22 et à 34 °C
- **Référence :** [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Au minimum (18) :** aucun effet visible
- **Au maximum (28) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:64` ; utilisé `advisor.py:298`

#### `pilot.temp_max_alert` ✅

- **À quoi il sert :** Température maximale d'alerte (°C).
- **Valeur dans l'app :** 31,5 ; plage de l'app : 26,5 à 36,5 (exploratoire ±5 °C (non validée))
- **Plage publiée :** croissance réduite à 22 et à 34 °C
- **Référence :** [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Au minimum (26,5) :** aucun effet visible
- **Au maximum (36,5) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:65` ; utilisé `advisor.py:298`

#### `pilot.algae_share_alert` ⚙️

- **À quoi il sert :** Part d'algues dans le floc qui déclenche l'alerte.
- **Valeur dans l'app :** 0,45 ; plage de l'app : 0,225 à 0,675 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,225) :** aucun effet visible
- **Au maximum (0,675) :** aucun effet visible
- **Place dans le code :** défini `advisor.py:66` ; utilisé `advisor.py:303`
