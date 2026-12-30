### 3.16 Contrôles de terrain (cases à cocher)

Aucun effet sur la simulation : ces réponses servent aux conseils.

#### `farm_checks.blower_pressure_high` ⚙️

- **À quoi il sert :** Pression du surpresseur trop haute.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:86` ; utilisé `advisor.py:395`

#### `farm_checks.dead_zones_observed` ⚙️

- **À quoi il sert :** Zones mortes visibles dans le bassin.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:87` ; utilisé `advisor.py:395`

#### `farm_checks.generator_ats_ok` ⚙️

- **À quoi il sert :** Groupe électrogène et inverseur fonctionnels.
- **Valeur dans l'app :** on
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:88` ; utilisé `advisor.py:397`

#### `farm_checks.backup_o2_ok` ⚙️

- **À quoi il sert :** O2 de secours disponible.
- **Valeur dans l'app :** on
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:89` ; utilisé `advisor.py:397`

#### `farm_checks.probes_calibrated_ok` ⚙️

- **À quoi il sert :** Sondes pH/O2 étalonnées.
- **Valeur dans l'app :** on
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:90` ; utilisé `advisor.py:399`

#### `farm_checks.raw_water_chlorine_mg_l` ⚙️

- **À quoi il sert :** Chlore dans l'eau brute (mg/L).
- **Valeur dans l'app :** 0
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:91` ; utilisé `advisor.py:401`, `402`

#### `farm_checks.liner_leak_suspected` ⚙️

- **À quoi il sert :** Fuite de la géomembrane suspectée.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:92` ; utilisé `advisor.py:403`

#### `farm_checks.imhoff_ml_l` ⚙️

- **À quoi il sert :** Volume de floc au cône Imhoff (mL/L).
- **Valeur dans l'app :** —
- **Plage publiée :** 25 à 50 mL/L (tilapia)
- **Référence :** [Hargreaves 2013, SRAC 4503 (biofloc)](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf)
- **Livre, thèses et article lus :** pour le poisson : ajouter du carbone sous 5 mL/L ; plus de 25 peut être trop ; jusqu'à 100 observé (article 17) ; 25 à 50 mL/L pour le tilapia (guide 29)
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:94` ; utilisé `advisor.py:406`, `407`

#### `farm_checks.floc_color` ⚙️

- **À quoi il sert :** Couleur du floc : brun, vert ou gris foncé.
- **Valeur dans l'app :** brown
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:95` ; utilisé `advisor.py:408`

#### `farm_checks.rotten_egg_odor` ⚙️

- **À quoi il sert :** Odeur d'œuf pourri (H2S).
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:96` ; utilisé `advisor.py:408`

#### `farm_checks.heavy_white_foam` ⚙️

- **À quoi il sert :** Mousse blanche épaisse.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:97` ; utilisé `advisor.py:410`

#### `farm_checks.filamentous_bulking` ⚙️

- **À quoi il sert :** Bactéries filamenteuses au microscope.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:98` ; utilisé `advisor.py:412`

#### `farm_checks.daily_mortality_pct` ⚙️

- **À quoi il sert :** Mortalité du jour (%).
- **Valeur dans l'app :** 0
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:100` ; utilisé `advisor.py:415`

#### `farm_checks.abnormal_swimming_or_piping` ⚙️

- **À quoi il sert :** Nage anormale ou poissons en surface.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:101` ; utilisé `advisor.py:415`

#### `farm_checks.exophthalmia_or_ulcers` ⚙️

- **À quoi il sert :** Yeux exorbités ou ulcères.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:102` ; utilisé `advisor.py:417`

#### `farm_checks.pale_or_brown_gills` ⚙️

- **À quoi il sert :** Branchies pâles ou brunes.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:103` ; utilisé `advisor.py:419`

#### `farm_checks.parasites_on_smear` ⚙️

- **À quoi il sert :** Parasites au frottis.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:104` ; utilisé `advisor.py:421`

#### `farm_checks.biosecurity_breach` ⚙️

- **À quoi il sert :** Rupture de biosécurité.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:105` ; utilisé `advisor.py:423`

#### `farm_checks.feed_refusal_observed` ⚙️

- **À quoi il sert :** Les poissons refusent l'aliment.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:107` ; utilisé `advisor.py:426`

#### `farm_checks.feed_mold_or_rancid` ⚙️

- **À quoi il sert :** Aliment moisi ou rance.
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:108` ; utilisé `advisor.py:428`

#### `farm_checks.size_cv_pct` ⚙️

- **À quoi il sert :** Hétérogénéité des tailles (CV %).
- **Valeur dans l'app :** —
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:109` ; utilisé `advisor.py:430`, `431`

#### `farm_checks.off_flavor_geosmin` ⚙️

- **À quoi il sert :** Goût de terre (géosmine).
- **Valeur dans l'app :** off
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:110` ; utilisé `advisor.py:432`

#### `farm_checks.extra_notes` ⚙️

- **À quoi il sert :** Notes libres.
- **Valeur dans l'app :** ()
- **Effet :** aucun sur le calcul. Sert à choisir les conseils affichés
- **Place dans le code :** défini `advisor.py:111`
