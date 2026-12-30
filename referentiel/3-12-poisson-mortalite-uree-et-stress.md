### 3.12 Poisson : mortalité, urée et stress

#### `fish.Z_0` ❌

- **À quoi il sert :** Mortalité de fond d'un poisson de 1 g (part par jour).
- **Valeur dans l'app :** 0,0015 ; plage de l'app : 0,00075 à 0,00225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 2,9/an à 1 g [2,3–3,7], exposant 0,60 [0,45–0,67] (tilapia élevé) ; exposant 0,43 en élevage toutes espèces
- **Référence :** [Lorenzen 2000, mortalité du tilapia selon le poids](http://fisheriessolutions.org/wp-content/uploads/2015/02/Lorenzen_2000_Tilapia.pdf)
- **Articles lus :** 85 à 99 % selon les essais ; extrêmes 68 % (alevins de 3 g) et 100 % ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 11](https://doi.org/10.1155/anu/5868806) ; [article 12](https://doi.org/10.3390/biology13050299))
- **Livre, thèses et article lus :** 36 mesures en étang et en cage, poissons de 0,45 à 330 g : 2,9 par an à 1 g [2,3 ; 3,7], exposant 0,60 [0,45 ; 0,67]. Mortalité en élevage : médiane 0,2 par an, de 0,01 à 1,4 ([article 22](http://fisheriessolutions.org/wp-content/uploads/2015/02/Lorenzen_2000_Tilapia.pdf))
- **Référentiel du projet :** 0,0015 /j ; plage [0,0008 ; 0,0025] /j ; littérature, preuve D. Source : R2 M7 — Cuenco (1985) ; R3 signale qu'il faudrait ~4,6e-6 pour 96 % de survie à 180 j
- **Au minimum (0,00075) :** survie 98 %
- **Au maximum (0,00225) :** survie 94,2 %
- **Place dans le code :** défini `fish.py:218` ; utilisé `fish.py:623`
- **À savoir :** À 1 g, l'app compte 5 fois moins de morts que Lorenzen, 3,5 fois moins à 10 g, 2,3 fois moins à 100 g. Calcul à la main de 10 à 498 g en 180 jours : survie 95 % avec l'app, 87 % avec Lorenzen (croissance supposée régulière). `Z_0` et `b_Z` vont ensemble : ne pas changer l'un sans l'autre. Les mesures de Lorenzen viennent d'étangs et de cages, pas de biofloc ; des essais récents en bacs ont 98 à 100 % de survie sur 42 jours (Maas 2021).

#### `fish.b_Z` ❌

- **À quoi il sert :** Baisse de la mortalité de fond avec le poids.
- **Valeur dans l'app :** 0,42 ; plage de l'app : 0,21 à 0,63 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 2,9/an à 1 g [2,3–3,7], exposant 0,60 [0,45–0,67] (tilapia élevé) ; exposant 0,43 en élevage toutes espèces
- **Référence :** [Lorenzen 2000, mortalité du tilapia selon le poids](http://fisheriessolutions.org/wp-content/uploads/2015/02/Lorenzen_2000_Tilapia.pdf)
- **Articles lus :** 85 à 99 % selon les essais ; extrêmes 68 % (alevins de 3 g) et 100 % ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 11](https://doi.org/10.1155/anu/5868806) ; [article 12](https://doi.org/10.3390/biology13050299))
- **Livre, thèses et article lus :** 36 mesures en étang et en cage, poissons de 0,45 à 330 g : 2,9 par an à 1 g [2,3 ; 3,7], exposant 0,60 [0,45 ; 0,67]. Mortalité en élevage : médiane 0,2 par an, de 0,01 à 1,4 ([article 22](http://fisheriessolutions.org/wp-content/uploads/2015/02/Lorenzen_2000_Tilapia.pdf))
- **Référentiel du projet :** 0,42 ; plage [0,35 ; 0,5] ; littérature, preuve D. Source : R2 M7 — Cuenco (1985)
- **Au minimum (0,21) :** survie 90,4 % ; électricité 5,86 kWh/kg ; marge 1842
- **Au maximum (0,63) :** survie 98,3 %
- **Place dans le code :** défini `fish.py:219` ; utilisé `fish.py:623`
- **À savoir :** À 1 g, l'app compte 5 fois moins de morts que Lorenzen, 3,5 fois moins à 10 g, 2,3 fois moins à 100 g. Calcul à la main de 10 à 498 g en 180 jours : survie 95 % avec l'app, 87 % avec Lorenzen (croissance supposée régulière). `Z_0` et `b_Z` vont ensemble : ne pas changer l'un sans l'autre. Les mesures de Lorenzen viennent d'étangs et de cages, pas de biofloc ; des essais récents en bacs ont 98 à 100 % de survie sur 42 jours (Maas 2021).

#### `fish.Z_o2_max` 🟡

- **À quoi il sert :** Mortalité maximale due au manque d'O2 (1/j).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** la moitié des poissons meurt en 24 h à 1,41 mg/L (résumé de recherche seulement)
- **Référence :** [Manque d’oxygène chez Tilapia nilotica, 1973](https://link.springer.com/article/10.1007/BF00348684)
- **Référentiel consolidé :** 1 /j ; plage [0,5 ; 2], preuve D (Z_max, tableau 8.2)
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:220` ; utilisé `fish.py:627`
- **À savoir :** Le chiffre publié donne un point, pas un maximum : il sert de contrôle pour la forme de la courbe.

#### `fish.Z_anoxie_max` 🟡

- **À quoi il sert :** Mortalité quand il n'y a plus d'oxygène (1/j) : la moitié meurt en 1 h 30 environ.
- **Valeur dans l'app :** 11 ; plage de l'app : 5,5 à 16,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** mort en 1 à 2 h sans accès à l'air (autres tilapias)
- **Référence :** [FAO AC168E, tilapia sans oxygène](https://www.fao.org/4/ac168e/ac168e00.htm) ; [Hypoxie chronique, tilapia du Nil](https://www.sciencedirect.com/science/article/abs/pii/S1095643320301203)
- **Au minimum (5,5) :** aucun effet visible
- **Au maximum (16,5) :** aucun effet visible
- **Place dans le code :** défini `fish.py:225` ; utilisé `fish.py:649`
- **À savoir :** Ordre de grandeur ; rien de chiffré pour le tilapia du Nil.

#### `fish.O2_anoxie` 🟡

- **À quoi il sert :** Oxygène sous lequel la mortalité se compte en heures (mg/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** mort en 1 à 2 h sans accès à l'air (autres tilapias)
- **Référence :** [FAO AC168E, tilapia sans oxygène](https://www.fao.org/4/ac168e/ac168e00.htm) ; [Hypoxie chronique, tilapia du Nil](https://www.sciencedirect.com/science/article/abs/pii/S1095643320301203)
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:226` ; utilisé `fish.py:648`, `649`
- **À savoir :** Ordre de grandeur ; rien de chiffré pour le tilapia du Nil.

#### `fish.Z_tox_max` 🟡

- **À quoi il sert :** Mortalité maximale due aux toxiques (1/j).
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** NH₃ libre : la moitié meurt en 96 h entre 1,4 et 2,8 mg/L, soit 0,17 /j (calcul fait ici) (résumé de recherche seulement)
- **Référence :** [Thèse, université du Michigan, ammoniac chez le tilapia du Nil](https://d.lib.msu.edu/etd/28868/FULL_TEXT/view)
- **Référentiel consolidé :** 1 /j ; plage [0,5 ; 2], preuve D (Z_max, tableau 8.2). **L'app est en dessous de cette plage**
- **Au minimum (0,075) :** aucun effet visible
- **Au maximum (0,225) :** aucun effet visible
- **Place dans le code :** défini `fish.py:227` ; utilisé `fish.py:631`, `637`, `641`
- **À savoir :** À 2 mg/L, l'app compte 0,11 /j : un peu trop douce. Compte seulement en cas d'accident.

#### `fish.probiotic_uia_protection` 🟡

- **À quoi il sert :** Part de la mortalité due à l'ammoniac évitée avec probiotique à pleine dose.
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0 à 1 (curseur du tableau de bord)
- **Plage publiée :** baisses de mortalité de 30 à 75 % sous épreuve, dont 0,5 est le milieu ; **aucun des 26 essais lus n'a utilisé l'ammoniac comme épreuve** (pathogène ou produit chimique), et trois essais qui ont mesuré l'azote dans un vrai élevage ne trouvent aucun effet
- **Référence :** [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, ammonium et nitrite plus bas en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (0) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `fish.py:235` ; utilisé `fish.py:636`, `engine.py:1069`
- **À savoir :** Vingt-six essais sur tilapia reçus le 30 décembre 2026 ; voir `CATALOGUE_ETUDES_PROBIOTIQUES.md`. Trois d'entre eux mesurent l'azote de l'eau : S011 (biofiltre de RAS ensemencé de *Bacillus*) ne trouve aucune différence sur TAN, NH₃, NO₂ ni NO₃ ; S020 (biofloc) non plus après test de Tukey ; S017 non plus sur nitrite, nitrate et ammonium. **La valeur 0,65 n'est donc pas soutenue par les essais en élevage** ; elle vient d'un choc d'ammoniac en aquarium. Son statut passe de ✅ à preuve partielle.

#### `fish.probiotic_stress_protection` 🟡

- **À quoi il sert :** Part du stress (O₂, NH₃, nitrite) évitée avec probiotique à pleine dose.
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0 à 1 (curseur du tableau de bord)
- **Plage publiée :** effets positifs mais variables
- **Référence :** [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, survie après infection](https://doi.org/10.3390/ani11123514) ; [Padeniya et al. 2023, Streptococcus iniae en biofloc](https://doi.org/10.1111/jfd.13833)
- **Au minimum (0) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `fish.py:244` ; utilisé `fish.py:414`
- **À savoir :** Les deux essais portent sur la survie après une infection, pas sur le stress ordinaire : la valeur reste prudente. Vingt-six essais sur tilapia reçus le 30 décembre 2026 ; voir `CATALOGUE_ETUDES_PROBIOTIQUES.md` : c'est l'effet le mieux établi des 26. Après une attaque ou un toxique, la mortalité baisse de 30 à 75 % (S007, malathion : 26,7 % contre 53,3 % ; S003 : survie 61,7 à 75 % contre 45 % ; S005 : mortalité 20 % contre 80 % ; S019 : 33 à 47 % contre 66,7 % ; S023 : survie 70 % contre 20 %). **Mais sans attaque, aucun essai ne montre de meilleure survie** (S004, S010, S021, S024). La valeur 0,30 est donc le bas de la fourchette publiée, ce qui convient tant qu'elle s'applique au stress ordinaire ; 0,50 serait soutenu pour une période de maladie.  Voir REFERENCES.md, sources 11 à 20.

#### `fish.Z_temp_max` ✅

- **À quoi il sert :** Mortalité en cas de choc thermique, hors de T_min–T_max (1/j).
- **Valeur dans l'app :** 0,25 ; plage de l'app : −4,75 à 5,25 (exploratoire ±5 °C (non validée))
- **Plage publiée :** à 12 °C, la moitié des juvéniles meurt en 3,14 jours, soit 0,22 /j (calcul fait ici) (résumé de recherche seulement)
- **Référence :** [Liu et al. 2022, froid mortel chez le tilapia du Nil](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9495169/)
- **Référentiel consolidé :** 1 /j ; plage [0,5 ; 2], preuve D (Z_max, tableau 8.2). **L'app est en dessous de cette plage**, mais sa formule est différente
- **Au minimum (−4,75) :** aucun effet visible
- **Au maximum (5,25) :** aucun effet visible
- **Place dans le code :** défini `fish.py:245` ; utilisé `fish.py:642`, `644`, `646`
- **À savoir :** L'app compte 0,25 /j à 12 °C : presque le même chiffre. La plage affichée par l'app (−4,75 à 5,25) n'a pas de sens : c'est une erreur de catalogue, une part par jour n'est pas une température.

#### `fish.UIA_crit_mort` 🟡

- **À quoi il sert :** Ammoniac libre mortel (mg N/L).
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h : 0,7 à 1,5 mg/L (0,98 le plus cité)
- **Référence :** [Evans et al., NH₃ aigu (LC50)](https://digitalcommons.unl.edu/cgi/viewcontent.cgi?article=1536&context=usdaarsfacpub)
- **Référentiel du projet (`UIA_seuil`) :** 0,25 g N/m3 ; plage [0,15 ; 0,35] g N/m3 ; littérature, preuve B. Source : R2 M7 (Benli 2008) — seuil de mortalité ammoniac libre
- **Au minimum (0,075) :** aucun effet visible
- **Au maximum (0,225) :** aucun effet visible
- **Place dans le code :** défini `fish.py:246` ; utilisé `fish.py:630`, `631`
- **À savoir :** Le modèle fait commencer la mortalité bien avant la LC50 : choix prudent, peu de morts à ce seuil.

#### `fish.NO2_crit_mort` ✅

- **À quoi il sert :** Nitrite mortel (mg N/L).
- **Valeur dans l'app :** 10 ; plage de l'app : 5 à 15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h : 8 mg N/L (91 g), 81 (4 g) ; 16 dans un autre essai
- **Référence :** [Atwood et al. 2001, nitrite, taille et chlorure](https://www.researchgate.net/publication/232847781_Toxicity_of_Nitrite_to_Nile_Tilapia_Effect_of_Fish_Size_and_Environmental_Chloride) ; [SRAC 462, nitrite en étang](http://agrilife.org/fisheries/files/2013/09/SRAC-Publication-No.-0462-%E2%80%93-Nitrite-in-Fish-Ponds.pdf)
- **Référentiel du projet (`NO2_seuil`) :** 2 g N/m3 ; plage [1 ; 3] g N/m3 ; hypothèse, preuve D. Source : R2 M7 (Atwood 2001)
- **Au minimum (5) :** aucun effet visible
- **Au maximum (15) :** aucun effet visible
- **Place dans le code :** défini `fish.py:247` ; utilisé `fish.py:635`

#### `fish.H2S_crit_mort` ✅

- **À quoi il sert :** H2S libre mortel (mg S/L).
- **Valeur dans l'app :** 0,03 ; plage de l'app : 0,015 à 0,045 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h : 0,02 à 0,05 mg/L (poissons d'eau douce) ; tilapia ≈ 0,4 mg/L en 2 h
- **Référence :** [H₂S en aquaculture, Global Seafood Alliance](https://www.globalseafood.org/advocate/hydrogen-sulfide-toxic-but-manageable/) ; [H₂S, tilapia et milkfish, Philippines](https://link.springer.com/article/10.1023/A:1003420312764)
- **Référentiel du projet (`H2S_seuil`) :** 0,005 g S/m3 ; plage [0,001 ; 0,05] g S/m3 ; littérature, preuve B. Source : seuil de toxicite sublétale H2S libre pour le tilapia (Boyd 2015) — H2S libre (fraction non dissociée), pas le sulfure total
- **Au minimum (0,015) :** aucun effet visible
- **Au maximum (0,045) :** aucun effet visible
- **Place dans le code :** défini `fish.py:248` ; utilisé `fish.py:640`, `641`

#### `fish.f_uree_basal` 🟡

- **À quoi il sert :** Part de l'azote excrété en urée (normale).
- **Valeur dans l'app :** 0,12 ; plage de l'app : 0,06 à 0,18 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** urée 34 % de l'azote en eau très alcaline ; × 3 à 5 en excès d'ammoniac
- **Référence :** [Excrétion de l'azote et urée, tilapia d'eau douce](https://www.journals.uchicago.edu/doi/abs/10.1086/physzool.66.6.30163745) ; [Tilapia du Nil en eau alcaline](https://www.researchgate.net/publication/338350567_Transcriptome_changes_for_Nile_tilapia_Oreochromis_niloticus_in_response_to_alkalinity_stress)
- **Livre, thèses et article lus :** urée = 5 à 15 % de l'azote rejeté (article 18)
- **Référentiel du projet :** 0,12 fraction N_diss ; plage [0,1 ; 0,15] fraction N_diss ; littérature, preuve B. Source : R2 M3 éq. 3,4 — Timmons & Ebeling (2010) ; le tableau M3 donne 0,10
- **Au minimum (0,06) :** aucun effet visible
- **Au maximum (0,18) :** aucun effet visible
- **Place dans le code :** défini `fish.py:249` ; utilisé `fish.py:682`
- **À savoir :** Le sens est confirmé ; la valeur normale 12 % n'a pas été trouvée.

#### `fish.f_uree_max` 🟡

- **À quoi il sert :** Part supplémentaire en urée sous stress ammoniac.
- **Valeur dans l'app :** 0,23 ; plage de l'app : 0,115 à 0,345 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** urée 34 % de l'azote en eau très alcaline ; × 3 à 5 en excès d'ammoniac
- **Référence :** [Excrétion de l'azote et urée, tilapia d'eau douce](https://www.journals.uchicago.edu/doi/abs/10.1086/physzool.66.6.30163745) ; [Tilapia du Nil en eau alcaline](https://www.researchgate.net/publication/338350567_Transcriptome_changes_for_Nile_tilapia_Oreochromis_niloticus_in_response_to_alkalinity_stress)
- **Référentiel du projet :** 0,23 fraction N_diss ; plage [0,15 ; 0,3] fraction N_diss ; littérature, preuve B. Source : R2 M3 éq. 3,4 — activation du cycle ornithine-urée sous stress UIA
- **Au minimum (0,115) :** aucun effet visible
- **Au maximum (0,345) :** aucun effet visible
- **Place dans le code :** défini `fish.py:250` ; utilisé `fish.py:682`
- **À savoir :** Le sens est confirmé ; la valeur normale 12 % n'a pas été trouvée.

#### `fish.UIA_50` 🟡

- **À quoi il sert :** Ammoniac libre qui donne la moitié du surplus d'urée.
- **Valeur dans l'app :** 1,45 ; plage de l'app : 0,725 à 2,175 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** urée 34 % de l'azote en eau très alcaline ; × 3 à 5 en excès d'ammoniac
- **Référence :** [Excrétion de l'azote et urée, tilapia d'eau douce](https://www.journals.uchicago.edu/doi/abs/10.1086/physzool.66.6.30163745) ; [Tilapia du Nil en eau alcaline](https://www.researchgate.net/publication/338350567_Transcriptome_changes_for_Nile_tilapia_Oreochromis_niloticus_in_response_to_alkalinity_stress)
- **Référentiel du projet :** 1,45 g N/m3 ; plage [1,1 ; 2] g N/m3 ; littérature, preuve A. Source : R2 M7 (El-Shafai 2004) — CL50 ammoniac libre
- **Au minimum (0,725) :** aucun effet visible
- **Au maximum (2,175) :** aucun effet visible
- **Place dans le code :** défini `fish.py:251` ; utilisé `fish.py:682`
- **À savoir :** Le sens est confirmé ; la valeur normale 12 % n'a pas été trouvée.
