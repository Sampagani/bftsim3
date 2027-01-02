### 3.13 Aliments par tranche de poids

À lire sur l'étiquette du sac.

#### `feeds.name` ⚙️

- **À quoi il sert :** Nom de l'aliment.
- **Valeur dans l'app :** exemple
- **Place dans le code :** défini `fish.py:77` ; utilisé `fish.py:374`, `376`, `458`, `economics.py:98`

#### `feeds.cp` ⚙️

- **À quoi il sert :** Protéines (g/g d'aliment).
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0,15 à 0,45 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 45 % (0,5 g) ; 35 % (20–40 g) ; 25–32 % en grossissement
- **Référence :** [Besoin en protéines selon le poids](https://www.sciencedirect.com/science/article/abs/pii/S0044848609008849)
- **Articles lus :** 40 puis 32 % (72–315 g) ; 30 % (12–260 g) ; 45 % puis 36 % (0,7–19 g) ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Au minimum / au maximum :** même rôle que `fish.cp_scale` ; voir sa fiche
- **Place dans le code :** défini `fish.py:78` ; utilisé `fish.py:100`, `109`, `110`, `114` et 4 autres lignes

#### `feeds.DE` ✅

- **À quoi il sert :** Énergie digestible de l'aliment (kJ/g).
- **Valeur dans l'app :** 14,2 ; plage de l'app : 7,1 à 21,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 13,4 à 14,2 kJ/g (3,2 et 3,4 kcal/g) pour deux aliments à 33 % de protéines (résumé de recherche seulement)
- **Référence :** [Litaiff et al. 2023, aliments à 33 % de protéines pour juvéniles de tilapia](https://www.scielo.br/j/cab/a/vQTLbDjHWYft9MHv5mswgpK/?lang=en)
- **Livre, thèses et article lus :** 15,0 à 15,8 kJ/g de matière sèche, soit environ 13,7 à 14,5 par g d'aliment (calcul fait ici) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Référentiel consolidé :** 14,2 kJ/g ; plage [13,5 ; 15], preuve B. Source : Van Trung 2011
- **Au minimum / au maximum :** même rôle que `fish.DE_pellet_sp` ; voir sa fiche
- **Place dans le code :** défini `fish.py:80` ; utilisé `fish.py:111`, `375`, `490`
- **À savoir :** 14,2 est la valeur du plus riche des deux aliments. Remplacez-la par celle de votre fabricant.

#### `feeds.P` 🟡

- **À quoi il sert :** Phosphore (g/g d'aliment).
- **Valeur dans l'app :** 0,01 ; plage de l'app : 0,005 à 0,015 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** besoin de l’alevin : 1,10 % de phosphore total (essai de 0,55 à 1,59 %) (résumé de recherche seulement)
- **Référence :** [Ribeiro et al. 2006, phosphore total chez l’alevin de tilapia](https://doaj.org/article/892960e2259a4004b0557a531c6a26a4)
- **Livre, thèses et article lus :** 0,4 à 2,1 % de phosphore dans les aliments (article 18)
- **Référentiel consolidé :** 0,011 g/g ; plage [0,008 ; 0,015], preuve B. Source : Lupatsch 2010
- **Au minimum / au maximum :** même rôle que `fish.P_feed` ; voir sa fiche
- **Place dans le code :** défini `fish.py:81` ; utilisé `fish.py:491`
- **À savoir :** C'est un besoin, pas la composition d'un aliment du commerce. Lisez l'étiquette de votre aliment.

#### `feeds.f_C` ⚙️

- **À quoi il sert :** Carbone (g C/g).
- **Valeur dans l'app :** 0,506 ; plage de l'app : 0,253 à 0,759 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.f_C_feed` ; voir sa fiche
- **Place dans le code :** défini `fish.py:82` ; utilisé `fish.py:491`
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.f_ash` ⚙️

- **À quoi il sert :** Cendres (g/g).
- **Valeur dans l'app :** 0,09 ; plage de l'app : 0,045 à 0,135 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.f_ash_feed` ; voir sa fiche
- **Place dans le code :** défini `fish.py:83` ; utilisé `fish.py:100`, `491`
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.ADC_DM` ✅

- **À quoi il sert :** Digestibilité de la matière sèche.
- **Valeur dans l'app :** 0,78 ; plage de l'app : 0,39 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** maïs 0,76 ; amidon 0,71 ; sons 0,45
- **Référence :** [Digestibilité, SciELO (maïs, son, amidon)](https://www.scielo.br/j/pab/a/MHfXYzCYQ5xWnsTBSjjf5xf/?format=html&lang=en&ilang=en)
- **Articles lus :** matière sèche digérée à 78,5–82,3 % ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** matière sèche digérée à 67,5–72,3 % (aliment riche en fibres) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum / au maximum :** même rôle que `fish.ADC_DM_feed` ; voir sa fiche
- **Place dans le code :** défini `fish.py:84` ; utilisé `fish.py:490`

#### `feeds.ADC_P` ✅

- **À quoi il sert :** Digestibilité des protéines.
- **Valeur dans l'app :** 0,88 ; plage de l'app : 0,44 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,84 à 0,91 (soja 0,87–0,91 ; maïs 0,84)
- **Référence :** [Digestibilité des ingrédients, tilapia du Nil](https://www.sciencedirect.com/science/article/abs/pii/S0044848604007148) ; [Digestibilité, SciELO (sources de protéines)](https://www.scielo.br/j/rbz/a/dkf6DQRy7KYNWWzNMQtn6bd/?format=html&lang=en&ilang=en)
- **Articles lus :** protéine digérée à 88,0–91,6 % (mesures de 85,5 à 92,8) ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** protéine digérée à 89,0–89,7 % ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum / au maximum :** même rôle que `fish.ADC_P_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:85` ; utilisé `fish.py:117`, `121`, `490`

#### `feeds.price_per_kg` ⚙️

- **À quoi il sert :** Prix (monnaie du compte/kg).
- **Valeur dans l'app :** 1,15 ; plage de l'app : 0,575 à 1,725 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `eco.feed_per_kg` ; voir sa fiche
- **Place dans le code :** défini `fish.py:86` ; utilisé `economics.py:98`

#### `feeds.w_max_g` ⚙️

- **À quoi il sert :** Poids de poisson jusqu'auquel cet aliment est servi (g).
- **Valeur dans l'app :** ∞
- **Place dans le code :** défini `fish.py:87` ; utilisé `fish.py:377`, `379`, `380`, `453`

#### `feeds.fat` ⚙️

- **À quoi il sert :** Lipides (g/g).
- **Valeur dans l'app :** 0,06 ; plage de l'app : 0,03 à 0,09 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.fat_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:88` ; utilisé `fish.py:100`, `114`, `117`, `124` et 1 autre ligne
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.carb` ⚙️

- **À quoi il sert :** Glucides (g/g) ; négatif = calculés par différence.
- **Valeur dans l'app :** −1 ; plage de l'app : −0,5 à −1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.carb_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:89` ; utilisé `fish.py:98`, `99`
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.fiber` ⚙️

- **À quoi il sert :** Fibres (g/g).
- **Valeur dans l'app :** 0,05 ; plage de l'app : 0,025 à 0,075 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.fiber_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:90` ; utilisé `fish.py:100`
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.moisture` ⚙️

- **À quoi il sert :** Humidité (g/g).
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.moisture_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:91` ; utilisé `fish.py:100`
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.ADC_Fat` ✅

- **À quoi il sert :** Digestibilité des lipides.
- **Valeur dans l'app :** 0,9 ; plage de l'app : 0,45 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** énergie du maïs digérée à 0,86 ; matière sèche de l'amidon 0,71
- **Référence :** [Digestibilité, SciELO (maïs, son, amidon)](https://www.scielo.br/j/pab/a/MHfXYzCYQ5xWnsTBSjjf5xf/?format=html&lang=en&ilang=en)
- **Articles lus :** lipides digérés à 92,4–93,7 % ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** lipides digérés à 87,1–91,6 % ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum / au maximum :** même rôle que `fish.ADC_Fat_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:92` ; utilisé `fish.py:117`, `124`, `493`
- **À savoir :** Comparaison indirecte : pas de coefficient publié trouvé pour un aliment complet.

#### `feeds.ADC_Carb` ✅

- **À quoi il sert :** Digestibilité des glucides.
- **Valeur dans l'app :** 0,73 ; plage de l'app : 0,365 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** énergie du maïs digérée à 0,86 ; matière sèche de l'amidon 0,71
- **Référence :** [Digestibilité, SciELO (maïs, son, amidon)](https://www.scielo.br/j/pab/a/MHfXYzCYQ5xWnsTBSjjf5xf/?format=html&lang=en&ilang=en)
- **Articles lus :** glucides digérés à 72,5 % ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** glucides digérés à 55,9–61,7 % (aliment riche en fibres) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum / au maximum :** même rôle que `fish.ADC_Carb_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:93` ; utilisé `fish.py:118`, `127`, `493`
- **À savoir :** Comparaison indirecte : pas de coefficient publié trouvé pour un aliment complet.

#### `feeds.defaut` ⚙️

- **À quoi il sert :** Tranche qui utilise la table de protéines du modèle.
- **Valeur dans l'app :** off
- **Place dans le code :** défini `fish.py:96` ; utilisé `fish.py:106`, `459`
