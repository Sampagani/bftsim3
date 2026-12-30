### 3.15 Prix et énergie

Ces valeurs ne changent pas les poissons, sauf mention contraire.

#### `eco.fish_per_kg` ⚙️

- **À quoi il sert :** Prix de vente du poisson (/kg).
- **Valeur dans l'app :** 2,8 ; plage de l'app : 0 à 20 (curseur du tableau de bord)
- **Au minimum (0) :** marge −7510 (quantité du scénario : 2682 kg) ; aucun effet sur les poissons
- **Au maximum (20) :** marge +46134 (quantité du scénario : 2682 kg) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:73` ; utilisé `economics.py:76`, `dashboard_advanced.py:699`

#### `eco.feed_per_kg` ⚙️

- **À quoi il sert :** Prix de l'aliment (/kg) si l'aliment n'a pas son propre prix.
- **Valeur dans l'app :** 1,15 ; plage de l'app : 0 à 10 (curseur du tableau de bord)
- **Au minimum (0) :** marge +3539 (quantité du scénario : 3078 kg) ; aucun effet sur les poissons
- **Au maximum (10) :** marge −27237 (quantité du scénario : 3078 kg) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:74` ; utilisé `economics.py:78`, `100`, `dashboard_advanced.py:206`, `700`

#### `eco.molasses_per_kg` ⚙️

- **À quoi il sert :** Prix de la mélasse (/kg).
- **Valeur dans l'app :** 0,45 ; plage de l'app : 0,225 à 0,675 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** change seulement les coûts, en proportion de la quantité utilisée (aucune dans le scénario par défaut) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:75` ; utilisé `economics.py:56`, `59`, `dashboard_advanced.py:703`

#### `eco.wheat_flour_per_kg` ⚙️

- **À quoi il sert :** Prix de la farine de blé (/kg).
- **Valeur dans l'app :** 0,55 ; plage de l'app : 0,275 à 0,825 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** change seulement les coûts, en proportion de la quantité utilisée (aucune dans le scénario par défaut) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:76` ; utilisé `dashboard_advanced.py:704`

#### `eco.wheat_bran_per_kg` ⚙️

- **À quoi il sert :** Prix du son de blé (/kg).
- **Valeur dans l'app :** 0,32 ; plage de l'app : 0,16 à 0,48 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** change seulement les coûts, en proportion de la quantité utilisée (aucune dans le scénario par défaut) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:77` ; utilisé `dashboard_advanced.py:705`

#### `eco.rice_bran_per_kg` ⚙️

- **À quoi il sert :** Prix du son de riz (/kg).
- **Valeur dans l'app :** 0,35 ; plage de l'app : 0,175 à 0,525 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** change seulement les coûts, en proportion de la quantité utilisée (aucune dans le scénario par défaut) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:78` ; utilisé `dashboard_advanced.py:706`

#### `eco.alk_per_kg` ⚙️

- **À quoi il sert :** Prix du NaHCO3 (/kg).
- **Valeur dans l'app :** 0,8 ; plage de l'app : 0,4 à 1,2 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,4) :** marge +189 (quantité du scénario : 473 kg) ; aucun effet sur les poissons
- **Au maximum (1,2) :** marge −189 (quantité du scénario : 473 kg) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:79` ; utilisé `economics.py:80`, `dashboard_advanced.py:707`

#### `eco.kwh` ⚙️

- **À quoi il sert :** Prix de l'électricité (/kWh).
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0 à 1 (curseur du tableau de bord)
- **Au minimum (0) :** marge +1487 (quantité : 14866 kWh) ; aucun effet sur les poissons
- **Au maximum (1) :** marge −13379 (quantité : 14866 kWh) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:80` ; utilisé `economics.py:81`, `dashboard_advanced.py:701`

#### `eco.water_per_m3` ⚙️

- **À quoi il sert :** Prix de l'eau (/m³).
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0 à 5 (curseur du tableau de bord)
- **Au minimum (0) :** marge +4 (quantité du scénario : 13 m³) ; aucun effet sur les poissons
- **Au maximum (5) :** marge −62 (quantité du scénario : 13 m³) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:81` ; utilisé `economics.py:82`, `dashboard_advanced.py:702`

#### `eco.sae_kgO2_kWh` ✅

- **À quoi il sert :** Rendement de l'aérateur (kg O2/kWh).
- **Valeur dans l'app :** 1,6 ; plage de l'app : 0,8 à 2,4 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,5 à 2,0 ; souvent 1 ou moins ; bons modèles 2,7–2,9
- **Référence :** [Boyd 1998, aération des étangs](https://ecowin.org/pdf/documents/Boyd%201998%20pond%20aeration%20systems.pdf) ; [Rendement des aérateurs, Global Seafood Alliance](https://www.globalseafood.org/advocate/efficiency-of-mechanical-aeration/)
- **Au minimum / au maximum :** change seulement les coûts, en proportion de la quantité utilisée (aucune dans le scénario par défaut) ; aucun effet sur les poissons
- **Essai à 0,5 :** électricité 17,7 kWh/kg ; marge −1168
- **Essai à 2,9 :** électricité 3,06 kWh/kg ; marge 2769
- **Place dans le code :** défini `scenario.py:82` ; utilisé `economics.py:171`, `dashboard_advanced.py:689`, `2143`
- **À savoir :** 1,6 est optimiste pour une roue à aubes ordinaire (environ 1).

#### `eco.salt_per_kg` ⚙️

- **À quoi il sert :** Prix du sel (/kg).
- **Valeur dans l'app :** 0,2 ; plage de l'app : 0,1 à 0,3 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** change seulement les coûts, en proportion de la quantité utilisée (aucune dans le scénario par défaut) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:83` ; utilisé `dashboard_advanced.py:708`

#### `eco.phosphorus_per_kg` ⚙️

- **À quoi il sert :** Prix du phosphore ajouté (par kg de P).
- **Valeur dans l'app :** 0
- **Place dans le code :** défini `scenario.py:85` ; utilisé `economics.py:89`, `dashboard_advanced.py:709`

#### `eco.probiotic_per_kg` ⚙️

- **À quoi il sert :** Prix du probiotique (par kg de produit).
- **Valeur dans l'app :** 0
- **Place dans le code :** défini `scenario.py:90` ; utilisé `economics.py:85`, `117`, `dashboard_advanced.py:710`

#### `eco.probiotic_g_m3` ✅

- **À quoi il sert :** Dose de probiotique (g de produit/m³ par apport).
- **Valeur dans l'app :** 3 ; plage de l'app : 1,5 à 4,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 3 g/m³ tous les 3 jours (produit à 10⁹ UFC/g)
- **Référence :** [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016)
- **Au minimum / au maximum :** change seulement les coûts, en proportion de la quantité utilisée (aucune dans le scénario par défaut) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:91` ; utilisé `economics.py:73`, `dashboard_advanced.py:711`

#### `eco.probiotic_interval_j` ✅

- **À quoi il sert :** Probiotique : jours entre deux apports.
- **Valeur dans l'app :** 3 ; plage de l'app : 1,5 à 4,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 3 g/m³ tous les 3 jours (produit à 10⁹ UFC/g)
- **Référence :** [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016)
- **Au minimum / au maximum :** change seulement les coûts, en proportion de la quantité utilisée (aucune dans le scénario par défaut) ; aucun effet sur les poissons
- **Place dans le code :** défini `scenario.py:92` ; utilisé `economics.py:72`, `dashboard_advanced.py:712`
