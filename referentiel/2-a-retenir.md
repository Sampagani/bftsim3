## 2. À retenir

### 2.1 Valeurs hors de la plage publiée

| Paramètre | Valeur de l'app | Plage publiée | Effet le plus fort sur le poids |
|---|---|---|---|
| `fish.Z_0` | 0,0015 | 2,9/an à 1 g [2,3–3,7], exposant 0,60 [0,45–0,67] (tilapia élevé) ; exposant 0,43 en élevage toutes espèces | 0,1 % |
| `fish.b_Z` | 0,42 | 2,9/an à 1 g [2,3–3,7], exposant 0,60 [0,45–0,67] (tilapia élevé) ; exposant 0,43 en élevage toutes espèces | 0,3 % |

### 2.2 Essais publiés rejoués dans l'app

C'est le contrôle le plus important de ce document. Cinq essais en biofloc des articles lus ont été rejoués avec **la quantité d'aliment réellement donnée par les auteurs**. Le poids final doit donc tomber près du poids mesuré.

| Essai | Poids mesuré | App actuelle | Sans floc mangé | Floc 18 % + `k_p` 0,47 | + entretien 0,24 + protéines 16 % |
|---|---|---|---|---|---|
| Art. 1, mélasse C/N 10 : 71 g, 107 j, 50/m³ | 315 g | 407 g (+29 %) | 314 g (0 %) | 335 g (+7 %) | 313 g (−1 %) |
| Art. 4, eau douce : 10,5 g, 180 j, 50/m³ | 251 g | 340 g (+35 %) | 229 g (−9 %) | 256 g (+2 %) | 234 g (−7 %) |
| Art. 11, essai A : 71 g, 109 j, 32/m³ | 253 g | 299 g (+18 %) | 265 g (+5 %) | 269 g (+6 %) | 250 g (−1 %) |
| Art. 5, nurserie : 0,66 g, 44 j, 200/m³ | 18,7 g | 24,4 g (+31 %) | 16,6 g (−11 %) | 18,5 g (−1 %) | 16,7 g (−11 %) |
| Art. 2, biofloc : 11,4 g, 63 j, 538/m³ | 33,4 g | 33,4 g (0 %) | 28,3 g (−15 %) | 30,6 g (−8 %) | 28,2 g (−15 %) |
| **Écart moyen** | | **23 %** | **8 %** | **5 %** | **7 %** |

Les deux dernières colonnes utilisent des valeurs du **référentiel du projet**. Elles n'ont pas été ajustées sur ces essais. Le référentiel consolidé donne toutefois aussi `k_p` = 0,53 pour le biofloc : voir la partie 2.7.

**Ce qu'on en tire**

- L'app actuelle fait grossir trop vite dans 4 essais sur 5. Le poisson y mange 0,19 à 0,34 g de floc par g d'aliment. Le référentiel du projet vise **0,15 à 0,21** et cite Avnimelech 2007. Mais le résumé de cet article donne plutôt 0,24 à 0,56 (calcul dans la fiche `fish.f_floc_diet_max`) : la source du 0,18 reste à vérifier.
- La limite `fish.f_floc_diet_max` = 0,40 est donc la première valeur à vérifier : les essais de croissance vont vers 0,18, mais Avnimelech 2007 encadre 0,40. Les autres mesures à l'azote 15 vont dans l'autre sens : 48 % de l'azote du poisson viendrait du floc, 70 % en bacs (article 20). Mais cette méthode est fragile : elle suppose que le poisson n'enrichit pas lui-même son azote 15. Dans le même article, la crevette (7,30) dépasse de loin son aliment (0,59) et le floc (1,30), ce que cette supposition ne permet pas. Ces pourcentages sont donc peut-être trop hauts.
- Attention : mettre `fish.f_floc_diet_max` à **0 veut dire « sans limite »** dans le code, pas « aucun floc mangé ».
- `fish.V_filt_max` est en litres par **jour** dans le référentiel du projet, mais le code le compte par **heure**. Le diviser par 24 change le poids de 0 à 8 % (0 à 1 % dans 4 essais sur 5). Vérification faite, **le code a raison** : il est proche de la mesure publiée (environ 25 L/kg/h), et 1,5 L par jour ne suffirait pas à un poisson de 100 g pour respirer.

**Essais en eau claire**, où le floc ne doit pas compter :

| Essai | Poids mesuré | App, sans floc mangé | Commentaire |
|---|---|---|---|
| Art. 1, sans mélasse, eau renouvelée | 317 g | 324 g (+2 %) | Bon accord |
| Art. 2, eau courante | 63 g | 47,5 g (−25 %) | L'app donne moins. L'aliment par bac est supposé (total de l'article divisé par 3 bacs) |
| Art. 13, raceway d'étang, 171 j | 820 g | 405 g (−51 %) | Ration de l'app, 28 °C constants. Avec la ration de l'article, le calcul s'emballe (ammoniac) : l'eau courante d'un raceway n'est pas représentée. **Pas un test valable** |

L'article 13 montre qu'un tilapia peut passer de 30 à 820 g en 171 jours, soit 4,6 g/jour. Un poids de 800 g n'est donc pas impossible. Mais c'était en raceway d'étang, pas en biofloc. En biofloc, les essais de grossissement lus finissent entre 184 et 317 g, avec 1,5 à 2,3 g/jour à partir de 72 g.

**Seconde cause de poids élevé : la ration.** Laissée libre, l'app donne 1,5 à 2,4 fois plus d'aliment que les auteurs des trois essais de grossissement. Les auteurs nourrissaient peu (2,0 à 1,3 % du poids par jour dans l'article 1). Un poids prévu élevé vient donc aussi d'une ration généreuse, ce qui est un choix d'élevage.

**Limites de ce contrôle.** Volume ramené à 100 m³ à densité égale ; température moyenne constante (27 °C supposés pour l'article 4) ; aliment total = FCR publié × gain publié, réparti selon le poids ; protéine moyenne de l'aliment ; digestibilités de l'app. Un écart de 10 % est normal.

### 2.3 Écarts avec le référentiel du projet

182 paramètres du code ont un équivalent dans le référentiel du projet. 23 ont une valeur différente (interrupteurs et valeurs « 0 = désactivé » mis à part). Les autres paramètres de ce référentiel n'existent plus dans le code, ou portent un autre nom.

| Paramètre | Code | Référentiel | Plage du référentiel | Le code est | Preuve |
|---|---|---|---|---|---|
| `fish.DENS_50` | 35 | 16,7 kg/m3 | [10 ; 25] kg/m3 | ❌ hors plage | C |
| `fish.f_floc_diet_max` | 0,24 (0,18 puis 0,4 avant) | 0,18 g MS/g MS (`f_floc_pellet`) | [0,15 ; 0,21] g MS/g MS | au-dessus : azote 15, 0,24 à 0,34 (`REFERENCES.md` n° 54) | B |
| `bio.b_H` | 0,15 | 0,35 /j | [0,2 ; 0,5] /j | ❌ hors plage | C |
| `fish.ADC_DM_H` | 0,6 | 0,42 fraction (`ADC_DM_floc`, tout le floc) | [0,3 ; 0,58] fraction | ❌ hors plage, **choix documenté** (bactéries vivantes, fiche 3.11) | B |
| `bio.f_XI` | 0,1 | 0,2 fraction COD | [0,15 ; 0,25] fraction COD | ❌ hors plage | C |
| `fish.NO2_crit_mort` | 10 | 2 g N/m3 (`NO2_seuil`) | [1 ; 3] g N/m3 | ❌ hors plage | D |
| `fish.R_stom_max` | 0,06 | 0,2 g MS/g/j | [0,15 ; 0,25] g MS/g/j | ❌ hors plage | B |
| `fish.k_p` | 0,54 | 0,47 fraction | [0,4 ; 0,55] fraction | dans la plage | B |
| `fish.PD_fish` | 0,15 (0,149 avant) | 0,16 g protéine/g, mais 0,15 en biofloc | [0,15 ; 0,18] g protéine/g | dans la plage | B |
| `fish.feed_frac` | 0,82 | 1 | [0 ; 1,5] | dans la plage | D |
| `fish.a_E` | 0,28 (0,2 avant) | 0,24 kJ/g^b_e/j | [0,18 ; 0,24] kJ/g^b_e/j | au-dessus, choix appuyé sur l'article 23 | D |
| `bio.k_La_20` | 6 | 4,5 /h | [2 ; 10] /h | dans la plage | B |
| `fish.ADC_P_H` | 0,7 | 0,5 fraction (`ADC_P_floc`) | [0,32 ; 0,72] fraction | dans la plage | B |
| `fish.ADC_E_H` | 0,55 | 0,45 fraction (`ADC_E_floc`) | [0,3 ; 0,6] fraction | dans la plage | D |
| `env.v_settle_m_d` | 0,25 | 0,5 m/j | [0 ; 3] m/j | dans la plage | B |
| `bio.P_atm_kPa` | 101,3 | 93,76 kPa | [70 ; 105] kPa | dans la plage | A |
| `bio.mu_max_H` | 4,8 | 3,4 /j | [3,4 ; 6,5] /j | dans la plage | D |
| `fish.TSS_gill_crit` | 600 | 500 g MS/m3 (`TSS_app_seuil`) | [200 ; 1200] g MS/m3 | dans la plage | B |
| `bio.theta_nit_NOB` | 1,06 | 1,08 (`theta_nob`) | — | dans la plage | C |
| `fish.H2S_crit_mort` | 0,03 | 0,005 g S/m3 (`H2S_seuil`) | [0,001 ; 0,05] g S/m3 | dans la plage | B |
| `fish.TSS_gill_scale` | 500 | 400 g MS/m3 (`K_I_TSS_app`) | [100 ; 1500] g MS/m3 | dans la plage | D |
| `fish.UIA_crit_mort` | 0,15 | 0,25 g N/m3 (`UIA_seuil`) | [0,15 ; 0,35] g N/m3 | dans la plage | B |
| `fish.d_floc_um` | 400 | 200 µm (`d_floc`) | [50 ; 600] µm | dans la plage | B |

Une valeur différente n'est pas forcément une erreur : certaines ont été changées exprès depuis, avec une nouvelle source (voir `REFERENCES.md`). `fish.R_stom_max` n'a pas le même sens : plafond de remplissage de l'estomac à un instant dans le code, capacité par jour dans le référentiel.

### 2.4 Que se passe-t-il avec les valeurs publiées ?

Essais faits pour ce document. **Rien n'est changé dans l'app.**

| Valeur essayée | Poids, scénario par défaut | Poids, carbone quotidien |
|---|---|---|
| *Témoin* | 498 g | 650 g |
| Floc de 119 µm au lieu de 400 | 498 g (0 %) | 650 g (0 %) |
| Floc de 74 µm | 498 g (0 %) | 650 g (0 %) |
| Efficacité de la protéine 0,47 au lieu de 0,54 | 400 g (−20 %) | 549 g (−16 %) |
| Efficacité de la protéine 0,35 | 246 g (−51 %) | 347 g (−47 %) |
| Entretien 55,5 kJ/kg⁰·⁸/j au lieu de 50 | 484 g (−3 %) | 632 g (−3 %) |
| Entretien 64,1 | 457 g (−8 %) | 599 g (−8 %) |
| Entretien 79,1 | 397 g (−20 %) | 533 g (−18 %) |
| Énergie du floc 18,1 kJ/g au lieu de 20,2 | 492 g (−1 %) | 637 g (−2 %) |
| Protéines du poisson 16,7 % au lieu de 14,9 % | 417 g (−16 %) | 564 g (−13 %) |
| Gêne des branchies dès 250 mg/L de MES au lieu de 600 | 498 g (0 %) | 561 g (−14 %) |
| Floc mangé : 20 % de la ration au plus | 443 g (−11 %) | 492 g (−24 %) |
| Floc mangé : 10 % au plus | 393 g (−21 %) | 406 g (−38 %) |
| Mortalité publiée du tilapia (Lorenzen) | 500 g (0 %), survie 90,5 % | 661 g (+2 %), survie 91,2 % |
| Ensemble : k_p 0,47, entretien 59,5, protéines 16 %, floc 119 µm | 341 g (−32 %) | 477 g (−27 %) |
| **Référentiel du projet, 2 valeurs** : floc 18 %, k_p 0,47 | 346 g (−31 %) | 382 g (−41 %) |
| **Référentiel du projet, 4 valeurs** : les mêmes, entretien 0,24, protéines 16 % | 293 g (−41 %) | 324 g (−50 %) |

Ce que montre ce tableau :

- La **taille du floc** ne change rien, même divisée par 4 : c'est la limite « part du floc mangé » qui décide, pas la capture par les branchies.
- Les deux réglages qui comptent le plus sont la **part du floc mangé** et l'**efficacité de la protéine** (`k_p`).
- La mortalité publiée (Lorenzen) baisse la survie d'environ 5 points sans changer le poids.
- Ces poids sont calculés avec la ration de l'app. Ils disent combien le résultat bouge, pas quelle valeur est la bonne. Pour cela, voir 2.2.

### 2.5 Les 30 paramètres qui changent le plus le poids

| Paramètre | Au minimum | Au maximum | Référence |
|---|---|---|---|
| `fish.b_e` | 0,4 → 539 g | 1,2 → 27,3 g | ✅ dans la plage publiée |
| `fish.b_p` | 0,35 → 585 g | 1,05 → 104 g | ✅ dans la plage publiée |
| `fish.b_F` | 0,34 → 115 g | 1,02 → 498 g | 🟡 proche, ou preuve partielle |
| `fish.DE_pellet_sp` | 7,1 → 140 g | 21,3 → 535 g | ✅ dans la plage publiée |
| `fish.k_p` | 0,27 → 158 g | 0,81 → 664 g | 🟡 proche, ou preuve partielle |
| `fish.k_g` | 0,32 → 193 g | 0,96 → 519 g | ✅ dans la plage publiée |
| `fish.PD_fish` | 0,0745 → 664 g | 0,2235 → 257 g | ✅ dans la plage publiée |
| `fish.a_F` | 0,0625 → 289 g | 0,1875 → 500 g | 🟡 proche, ou preuve partielle |
| `fish.feed_frac` | 0,6 → 291 g | 1 → 690 g | ⚙️ réglage, saisie ou choix |
| `pilot.feed_frac_base` | 0,6 → 291 g | 1 → 690 g | ⚙️ réglage, saisie ou choix |
| `racine.t_c` | 23 → 362 g | 32 → 413 g | ⚙️ réglage, saisie ou choix |
| `fish.ADC_DM_feed` | 0,39 → 624 g | 1 → 374 g | ✅ dans la plage publiée |
| `fish.cp_scale` | 0,85 → 388 g | 1,15 → 595 g | ⚙️ réglage, saisie ou choix |
| `bio.Y_H` | 0,315 → 425 g | 0,945 → 592 g | ✅ dans la plage publiée |
| `fish.a_E` | 0,1 → 538 g | 0,3 → 413 g | ✅ dans la plage publiée |
| `racine.volume_m3` | 50 → 417 g | 150 → 504 g | ⚙️ réglage, saisie ou choix |
| `fish.f_prot_floc` | 0,45 → 422 g | 1 → 513 g | ✅ dans la plage publiée |
| `fish.DENS_50` | 17,5 → 426 g | 52,5 → 502 g | 🟡 proche, ou preuve partielle |
| `fish.a_P` | 0,002425 → 555 g | 0,007275 → 434 g | ✅ dans la plage publiée |
| `bio.k_La_20` | 1 → 435 g | 15 → 466 g | ⚙️ réglage, saisie ou choix |
| `fish.ADC_P_H` | 0,35 → 435 g | 1 → 531 g | 🟡 proche, ou preuve partielle |
| `racine.w0_g` | 5 → 438 g | 15 → 542 g | ⚙️ réglage, saisie ou choix |
| `fish.beta_COD_feces` | 0,575 → 441 g | 1,725 → 547 g | 🟡 proche, ou preuve partielle |
| `fish.ADC_P_pellet` | 0,82 → 448 g | 0,94 → 546 g | ✅ dans la plage publiée |
| `fish.T_opt` | 23,5 → 462 g | 33,5 → 460 g | ✅ dans la plage publiée |
| `fish.k_gut_d` | 2 → 522 g | 6 → 462 g | ✅ dans la plage publiée |
| `fish.GE_floc` | 10,1 → 464 g | 30,3 → 523 g | 🟡 proche, ou preuve partielle |
| `racine.day_length_h` | 6 → 490 g | 18 → 530 g | ⚙️ réglage, saisie ou choix |
| `fish.t_ref_gut` | 23 → 471 g | 33 → 513 g | 📐 constante ou convention |
| `fish.ADC_E_H` | 0,275 → 472 g | 0,825 → 519 g | 🟡 proche, ou preuve partielle |

### 2.6 Paramètres importants sans référence

Ils changent le poids d'au moins 2 % et aucune plage publiée n'a été trouvée : `env.k_La_crit`. Les autres paramètres importants ont maintenant au moins une référence, parfois partielle (🟡) : lisez leur fiche.

À l'inverse, 223 paramètres sur 307 essayés changent le poids de moins de 0,5 % dans ce scénario.

### 2.7 Formules du code comparées au référentiel consolidé

Le référentiel consolidé du projet (formules, version 5.3) a été lu en entier et comparé au code. **Rien n'est changé dans l'app.** Ce référentiel prévient lui-même que ses trois sources sont des productions assistées par IA, et que sa bibliographie n'a pas été ouverte article par article (sa partie F). Ses valeurs servent donc de repère, pas de preuve.

**Formules identiques ou presque**

| Formule | Code | Référentiel |
|---|---|---|
| Oxygène à saturation, 28 °C, niveau de la mer | 7,83 mg/L | 7,83 mg/L |
| Oxygène à saturation, 28 °C, 93,76 kPa | 7,22 mg/L | 7,22 mg/L |
| Ammoniac toxique (pKa selon la température) | même équation | éq. 4.1 |
| Carbonates et pH | mêmes constantes, plus la correction de sel | éq. 4.3 |
| Alcalinité prise par la nitrification | 7,10 g CaCO₃/g N | 7,05 |
| Alcalinité prise par les hétérotrophes | 3,57 g CaCO₃/g N | 3,57 |
| Oxygène pris par la nitrification | 4,29 g O₂/g N (3,23 + 1,06) | 4,18 |
| Dose de carbone | 16,14 g DCO/g N | 15,17 g de glucides/g N, soit environ 16,2 g DCO |
| Alcalinité rendue par la dénitrification | 3,98 g CaCO₃/g N | 3,57 (sans l'ammoniac libéré) |
| Appétit : poids, température, O₂, NH₃ | mêmes équations | éq. 1.4 à 1.6 et 2.1 |
| Entretien et gain (énergie, protéine) | mêmes équations, exposant fixe 0,80 | éq. 1.7 |
| Azote excrété et part d'urée | mêmes équations | éq. 3.1 à 3.4 |
| Capture du floc (mucus, tamis, vue) | mêmes équations | éq. 2B.1 et 2B.2 |
| Inhibition des nitrifiantes (FA, FNA) | mêmes équations | éq. 5.6 |

**Formules différentes**

| Sujet | Code | Référentiel | Conséquence |
|---|---|---|---|
| Eau filtrée par le poisson | `V_filt_max` compté par **heure**, valeur 0,08, plus un supplément si la ration baisse | par **jour**, valeur 0,04 | Le code filtre 48 fois plus : 70 L/jour au lieu de 1,5 pour un poisson de 100 g. Le floc mangé n'est alors arrêté que par la limite `f_floc_diet_max` |
| Limite du floc mangé | 18 % de la ration (40 % avant le 1er janvier 2027) | pas de limite dans la formule ; résultat attendu 0,15 à 0,21 | Voir les essais ci-dessous |
| Efficacité de la protéine | fixe, 0,54 | 0,47 (tableau 1.3) ou **0,53** en biofloc (§ 2.3 ter) ; baisse quand la ration monte (éq. 2.5) | Le référentiel donne deux valeurs |
| Énergie du gain | fixe, 6,3 kJ/g | 5,37 + 0,0055 × poids | Choix sourcé du code (voir `REFERENCES.md`) |
| Digestibilité du floc | fixe pour chaque composant | dépend de l'acidité de l'estomac (éq. 2B.5) | Non testé |
| Ration en biofloc | 2 % par jour à 250 g (× 0,82) | table « BFT » : 2,8 % à 250 g (§ 2.3 bis) | La table du référentiel nourrirait encore plus que l'app, déjà au-dessus des auteurs |
| Mort par manque d'O₂ | 10 % par jour à 0,65 mg/L ; très forte sous 0,5 | 50 % par jour à 0,65 mg/L | Code plus doux entre 0,5 et 1,1, plus dur en dessous |
| Mort par NH₃ | commence à 0,15 mg/L, plafond 15 % par jour | commence à 0,25, plafond 100 % par jour | À 1,45 mg/L : 10 % par jour dans le code, 50 % dans le référentiel |
| Mort par nitrite | commence à 10 mg/L sans sel, 26 avec 80 mg/L de chlorure | commence à 2 sans sel, 15,6 avec 80 mg/L de chlorure | Le code alerte plus tard |
| Mort par excès de MES | absente (le code baisse seulement l'appétit) | commence à 750 mg/L | Le code peut être trop optimiste si l'eau est très chargée |
| Température mortelle | sous 16 et au-dessus de 38 °C | sous 11 et au-dessus de 41 °C | Sans effet dans la plage de l'app (23 à 32 °C) |
| Croissance des bactéries | produit des limites (azote × carbone × O₂) | la plus forte des deux limites, azote ou carbone (éq. 5.2) | Non testé |
| CO₂ du poisson | quotient fixe 0,83 | selon glucides, protéines et lipides | Faible |
| Probiotique, digestion | +4 % à pleine dose | 0 par défaut, 1 à 3 % au plus | Compte seulement si le probiotique est donné |

**Une mesure pour départager l'eau filtrée.** Dans la thèse d'Ekasari (article 18), un tilapia de 9,6 g seul dans 2 L a mangé tout le floc au 2e jour. Il faut pour cela filtrer au moins 1 L par jour. Le code en permet 11, le référentiel 0,23. La formule par jour du référentiel ne peut donc pas être reprise telle quelle. L'essai ne prouve pas la valeur exacte du code : poisson à jeun depuis 24 h, en eau de mer, sans granulés, sur 4 jours.

**L'efficacité de la protéine, vérifiée sur Maas 2021 (article 21).** Calcul à la main avec les formules du code, app non lancée. Entrées : protéine digérée mesurée dans l'essai, poisson de 60 à 63 g (poids moyen).

| Aliment | Croissance mesurée | Formule protéine du code, `k_p` 0,54 | `k_p` qui correspond à l'essai |
|---|---|---|---|
| Témoin | 1,27 g/j | 1,41 | 0,50 |
| Probiotique | 1,34 | 1,40 | 0,53 |
| Enzymes | 1,52 | 1,40 | 0,61 |
| Enzymes et probiotique | 1,52 | 1,38 | 0,60 |

`k_p` = 0,54 est donc plausible en eau claire, avec un écart de −9 à +11 % sur la croissance. L'essai ne donne pas de raison de descendre à 0,47. L'énergie d'entretien mesurée (0,30 à 0,34) est au-dessus de l'app (0,20), mais ici c'est la protéine qui limite la croissance dans les formules, pas l'énergie.

**Modules du référentiel absents du code :** zooplancton, photopériode, dureté de l'eau et calcaire sur les diffuseurs, fer, lésions des branchies, maladies, reproduction des femelles, acides aminés, Comammox. Le référentiel conseille lui-même d'attendre la validation sur des fermes pilotes avant d'utiliser la plupart d'entre eux (annexe E).

**Une critique du référentiel à ne pas suivre.** Il dit que `Z_0` = 0,0015 donne 76 % de survie à 180 jours. C'est vrai pour un poisson qui resterait à 1 g. Le code et l'équation 7.1 baissent cette mortalité quand le poids monte : à poids constant, la survie serait de 90 % à 10 g et 95 % à 50 g.

**Essais avec les différentes formules**

Six essais en biofloc : les cinq de la partie 2.2, plus Rocha 2022 (2,48 g, 60 jours), donné dans le référentiel et jamais utilisé avant pour ce choix. Poids en grammes.

| Essai | Mesuré | App actuelle | Biofloc du réf. (`k_p` 0,53, protéines 15 %) | Floc 18 % | Floc 18 % + `k_p` 0,47 | Filtration du réf. | Filtration + floc 18 % + `k_p` 0,47 |
|---|---|---|---|---|---|---|---|
| Art. 1, mélasse C/N 10 | 315 | 407 | 405 | 361 | 335 | 387 | 335 |
| Art. 4, eau douce | 251 | 340 | 335 | 287 | 256 | 297 | 255 |
| Art. 11, essai A | 253 | 299 | 297 | 288 | 269 | 285 | 265 |
| Art. 5, nurserie | 18,7 | 24,4 | 23,9 | 21,8 | 18,5 | 19,6 | 16,1 |
| Art. 2, biofloc | 33,4 | 33,4 | 33,4 | 30,7 | 30,6 | 36,7 | 30,6 |
| **Rocha 2022, biofloc** | 41,2 | 63,4 | 62,8 | 53,4 | 46,5 | 49,5 | 42,0 |
| **Écart moyen** | | **28 %** | **27 %** | **16 %** | **6 %** | **15 %** | **6 %** |

Essais en eau claire, sans floc mangé :

| Essai | Mesuré | `k_p` 0,54 (app) | `k_p` 0,47 |
|---|---|---|---|
| Art. 1, eau renouvelée | 317 | 324 (+2 %) | 298 (−6 %) |
| **Rocha 2022, biofiltre** | 39,4 | 42,8 (+9 %) | 35,4 (−10 %) |
| Art. 2, eau courante | 63,4 | 47,5 (−25 %) | 46,3 (−27 %) |

**Ce qu'on en tire**

- **La limite du floc mangé est l'erreur la mieux prouvée.** La passer de 40 à 18 % améliore cinq essais en biofloc sur six ; seul l'article 2 devient moins bon. Elle ne change rien en eau claire.
- **`k_p` est moins sûr.** 0,47 améliore les essais en biofloc, mais pas ceux en eau claire. Et le référentiel écrit 0,47 dans un tableau et 0,53 dans un autre.
- **`V_filt_max` ne doit pas être « corrigé »** : c'est la valeur par jour du référentiel qui est trop petite, pas celle du code. À 100 g, le code donne 29 L/kg/h et la mesure publiée environ 25 (voir la fiche).
- Les réglages « biofloc » du référentiel (§ 2.3 ter) sont presque ceux de l'app. Ils gardent donc le même défaut.

**Essai non utilisable.** Luo 2014 (24 à 135 g, 87 jours, 333/m³) était à 22 °C ; l'app commence à 23 °C. Rejoué à 23 °C, le calcul s'emballe : le poisson refuse l'aliment, l'ammoniac monte et presque tout meurt, alors que les auteurs ont eu 100 % de survie. L'app ne sait donc pas représenter une densité aussi forte (45 kg/m³) avec cet aliment.

Pour Rocha 2022, la survie est supposée de 100 % car le référentiel ne la donne pas, et les poids mesurés varient beaucoup d'un poisson à l'autre (±14 g). Les chiffres viennent du référentiel, pas de l'article d'origine.

### 2.8 Ce que les PDF du 28 décembre 2026 apportent

14 fichiers reçus : 10 lisibles, 4 sont des pages d'erreur enregistrées en `.pdf`. Deux de ces quatre (Maas 2021 et les boues d'écloserie) existent aussi en bonne version dans le lot. Les deux autres restent illisibles : Köprücü 2005 (digestibilité) et un modèle de boues activées avec EPS.

| Paramètre | App | Chiffre lu | Conclusion |
|---|---|---|---|
| `fish.a_E` | 0,20, puis **0,28** | 0,22 à 0,35, moyenne 0,28 (23) ; 0,38 et 0,44 (24) | Était trop bas : **corrigé** |
| `fish.k_g` | 0,64 | 0,645 (24) | Confirmé |
| `fish.k_p` | 0,54 | 0,53 au mieux, 0,32 avec beaucoup de protéine (24) | Près du maximum |
| `fish.fhp_ref` | 41 | 44 ± 7 (23) | Confirmé |
| `fish.q10_maint` | 1, puis **1,8** | 1,1 à 2,4 selon la taille (25) ; 1,79 et 1,84 (recherche web) | **Corrigé** |
| `bio.k_H_XF` | 5,2 | 0,11 à 0,15 sans oxygène (27), pas comparable ; 0,5 à 5,8 avec oxygène (30, 31) | Dans le haut de la plage |
| `bio.K_N_ALG` | 0,5 | 0,01 à 0,045 (28) | Trop haut, sans effet ici |
| `bio.T_max_alg` | 40 | 41 ± 6 (26) | Confirmé |
| `bio.T_opt_alg_hi` | 35 | 30 ± 5 (26) | Un peu haut |
| `bio.theta_aer`, `bio.mu_max_ALG`, `bio.K_PO4_alg` | 1,024 ; 1,5 ; 0,02 | mêmes ordres de grandeur (28) | Confirmés |

**Deux valeurs ont été corrigées dans l'app : `fish.a_E` (0,20 → 0,28) et `fish.q10_maint` (1 → 1,8).** À 28 °C, seule la première change le résultat. Tous les poids cités dans ce document, essais publiés compris, ont été calculés avant, avec 0,20. Avec 0,28, le scénario par défaut passe de 498 à 433 g et l'écart moyen sur les sept essais publiés de 20 à 17 % (tableau dans `README.md`). Les formules elles-mêmes sont dans `REFERENTIEL_FORMULES.md`.

### 2.9 Ce qui suit la température du bassin (23 à 32 °C)

L'app recalcule chaque vitesse à la température du moment. « 28 °C = 100 » permet de comparer.

| Calcul | Réglage | À 23 °C | À 28 °C | À 32 °C | Référence |
|---|---|---|---|---|---|
| Entretien du poisson | `fish.q10_maint` = 1,8 | 75 | 100 | 127 | Wageningen et J. Thermal Biology 2022 (web 91 et 107) |
| Appétit du poisson | `fish.T_min` 16, `T_opt` 28,5, `T_max` 38, `b_T` 4, `b_T_high` 1 | 57 | 100 | 91 | Revue 2025 et étude tunisienne (web 40 et 41) ; côté chaud calé sur trois essais (`REFERENCES.md` n° 31) ; côté froid sans référence publiée |
| Vidange de l'estomac | `fish.q10_gut` = 1,9 | 73 | 100 | 129 | 1,7 publié (web 85) : proche |
| Bactéries du floc et déchets (`k_H`, `k_H_XF`…) | `bio.T_min_bact` 5, `T_opt_bact` 30, `T_max_bact` 42, `b_T_bact` 4 | 83 | 100 | 95 | Bactéries mésophiles, optimum 30 à 37 °C (fiche `bio.T_opt_bact`) ; forme de la courbe sans référence publiée |
| Ammoniac → nitrite | `bio.theta_nit` = 1,08 | 68 | 100 | 136 | 1,079 mesuré en RAS (fiche `bio.theta_nit`) |
| Nitrite → nitrate | `bio.theta_nit_NOB` = 1,06 | 75 | 100 | 126 | 1,054 mesuré en RAS (fiche `bio.theta_nit_NOB`) |
| Algues | `bio.Q_10_ALG` = 2 | 71 | 100 | 132 | 1,88 et 2,08 (fiche `bio.Q_10_ALG`) |
| Aération | `bio.theta_aer` = 1,024 | 89 | 100 | 110 | 1,005 à 1,030 (article 28) |
| Boues du fond | `env.theta_sed` = 1,07 | 71 | 100 | 131 | 1,065 (web 75) |
| Départ du NH₃ dans l'air | `bio.theta_NH3` = 1,1388 | 52 | 100 | 168 | Stratton 1968, cité par le référentiel du projet, non relu |
| Oxygène, CO₂ et azote dissous, NH₃ libre, pH | formules physiques | — | — | — | Benson et Krause, Weiss, Hamme et Emerson, Emerson (`REFERENTIEL_FORMULES.md`, partie A) |

**Ce qui ne suit pas la température.** La recherche d'une référence reste à faire pour ces calculs ; ils ne changent pas avant :

| Calcul | Réglage | Ce qu'on sait |
|---|---|---|
| Ration de la table | `fish.ration_ft_on` = off | C'est un choix de conduite. L'appétit, lui, suit la température |
| Entretien en protéine | `fish.a_P` | Référence à chercher |
| Mortalité de fond | `fish.Z_0`, `fish.b_Z` | Mortalité par stress seulement sous 16 °C et au-dessus de 38 °C |
| Eau filtrée par le poisson | `fish.V_filt_max` | Référence à chercher |
| Mort des algues | `bio.b_ALG` | Référence à chercher |
| Oxydation du H₂S | `env.k_h2s_ox` | Référence à chercher ; calcul coupé par défaut |
| Bactéries du décanteur | `env.b_clar`, `env.q_clar_den` | Référence à chercher ; décanteur coupé par défaut |

### 2.10 Valeurs corrigées le 28 décembre 2026

Ces valeurs sont dans le code. Contrôle du 29 décembre (`outils/controle_croissance.py`, sur PC) : écart moyen avec 7 essais publiés 18 %, comme avant ; scénario par défaut 433 → 430 g à 28 °C, 270 → 312 g à 32 °C. Les effets écrits dans les fiches et dans les autres tableaux de la partie 2 datent d'avant ces corrections.

| Paramètre | Avant | Maintenant | Pourquoi |
|---|---|---|---|
| `racine.purge_tss_cible` et `pilot.tss_cible` | 550 | 400 | 200 à 500 mg/L conseillés (article 29) ; essais publiés entre 356 et 473 |
| `fish.TSS_gill_crit` | 600 | 500 | haut de la plage conseillée |
| `pilot.tss_gill_alert` | 700 | 500 | haut de la plage conseillée. À baisser avec la purge, sinon la ration est coupée sans arrêt |
| `bio.k_light_tss` | 0,005 | 0,174 | valeur retenue pour la matière organique dans QUAL2K (Montana DEQ) |
| `bio.K_CO2_ALG` | 0,5 | 0,03 | Chlorella 2,5 µmol/L (Ji et al. 2017). À changer avec la ligne au-dessus |
| `bio.K_N_ALG` | 0,5 | 0,02 | 0,01 à 0,045 (article 28) |
| `fish.ADC_phos` | 0,75 | 0,45 | 0,41 à 0,49 sans phytase (0,65 avec phytase) |
| `fish.R_stom_max` | 0,06 | **garder 0,06** | 0,02 essayé : l'essai de nurserie finit 53 % trop bas (contrôle du 29 décembre) |
| `fish.d_floc_um` | 400 | 74 | moyenne mesurée par Ekasari 2014 |
| `fish.a_ES` et `fish.b_ES` | 124 et 0,2 | 40 et 0 | écart publié d'environ 40 µm, presque fixe ; unités à confirmer. À changer avec `d_floc_um` |
| `fish.b_T_high` (29 décembre) | 4 | 1 | à 32 °C le tilapia grossit au moins autant qu'à 28 °C (`REFERENCES.md` n° 31) |
| `fish.W_vis` | 100 | 25 | l'adulte ne chasse plus à vue ; la FAO appelle adulte un poisson de plus de 25 g |
| `fish.Z_0` et `fish.b_Z` | 0,0015 et 0,42 | **garder** | les mesures de Lorenzen viennent d'étangs et de cages ; en biofloc, la survie publiée est de 85 à 99 %, et l'app donne 95 % |

### 2.11 Valeurs changées fin décembre 2026 et le 1er janvier 2027

Ces changements sont dans le code, sur la branche `claude/repas-par-poids`. Les effets des trois premiers tableaux sont des calculs à la main ; les mesures sont à la fin de cette partie. Les effets écrits dans les fiches et dans les autres tableaux de la partie 2 datent d'avant.

**Paramètres changés**

| Paramètre | Rôle | Avant | Maintenant | Référence | Effet attendu |
|---|---|---|---|---|---|
| `fish.PD_fish` | Protéine dans le poisson | 0,149 | 0,15 | Référentiel du projet en biofloc : 0,15 ; Wageningen 2025 : 0,149 à 0,154 ; article 21 : 0,151 à 0,153. Nawwab 1987 donne plus : 0,166 à 0,187 | Gain par jour −0,7 % quand la protéine limite : presque rien. 0,16 a été essayé puis abandonné : gain −6,9 % |
| `fish.ed_inc_const` | Énergie pour 1 g de poisson (kJ/g) | 6,5 | 6,3 | Nawwab 1987 : 6,2 à 6,4 (calcul fait ici) ; plage 6,0 à 6,8 | Gain par jour +3,2 % quand l'énergie limite ; rien quand c'est la protéine |
| `fish.a_F_petit` | Appétit du petit poisson : coefficient | n'existait pas | 0,25 | Nawwab 1987, mesuré de 10,5 à 178 g | Inchangé sous 5 g, raccord de 5 à 10,5 g. Appétit maximal 5,9 → 8,8 % du poids par jour à 10,5 g, 2,9 → 3,3 % à 100 g, 2,3 → 2,4 % à 200 g, inchangé au-dessus d'environ 280 g. Peu d'effet sur le poids attendu : la ration donnée est plus basse (4,0 % à 10 g) |
| `fish.b_F_petit` | Appétit du petit poisson : exposant | n'existait pas | 0,557 | Nawwab 1987 | Va avec `fish.a_F_petit` |
| `fish.f_floc_diet_max` | Floc mangé au maximum (part de la ration complète) | 0,40 | 0,18 | Référentiel du projet : 0,15 à 0,21. Le résumé d'Avnimelech 2007 donne plutôt 0,24 à 0,56 | Mesuré : écart moyen avec 7 essais 20 → 15 % ; scénario par défaut, aliment du modèle : 448 → 383 g à 28 °C, 395 → 306 g à 23 °C, 361 → 314 g à 32 °C |
| `fish.meals_per_day` | Repas par jour | 3 | 0 = selon le poids : 6 sous 2 g, 5 jusqu'à 30 g, 4 jusqu'à 175 g, puis 3 | FAO, table 26b (Orachunwong et al. 2001) | La ration du jour ne change pas, elle est répartie en plus de repas. Effet sur le poids inconnu |
| `fish.meal_hours` | Heures des repas | 8 h, 12 h 30, 17 h | vide = automatique ; premier repas à 7 h 30 avec 5 ou 6 repas | Aucune : choix du projet | Déplace les baisses d'oxygène dans la journée |

**Formules changées**

| Formule | Avant | Maintenant | Référence | Effet attendu |
|---|---|---|---|---|
| Poisson à jeun (E36) | manque d'énergie ÷ 0,85 (sans source) | manque d'énergie × `fish.k_g`, comme le poisson nourri | Wageningen 2023 et 2025, Lupatsch, étude de 1989, Nawwab 1987 : 25 à 44 kJ/kg⁰·⁸/j vers 28 °C | Énergie perdue 83 → 45 kJ/kg⁰·⁸/j en eau claire (91 → 49 s'il y a du floc à filtrer, sans compter le floc mangé). Perte à 13 g en eau claire : 0,39 → 0,22 g/j ; Nawwab mesure 0,05. Ne joue que si l'aliment manque |
| Appétit (E20) | `a_F` × W^`b_F` | `a_F_petit` × W^`b_F_petit` de 10,5 à environ 280 g, `a_F` × W^`b_F` sous 5 g et au-delà de 280 g | Nawwab 1987 ; les raccords (5 à 10,5 g, et vers 280 g) sont des choix du projet | Voir `fish.a_F_petit` |

**Effet des valeurs du poisson sur le gain par jour** (calcul à la main à 28 °C : ration et protéine de la table de l'app, sans floc, eau sans stress)

| Poids | Gain avant | Gain maintenant | Écart | Ce qui limite maintenant |
|---|---|---|---|---|
| 10 g | 0,365 g/j | 0,376 g/j | +3,2 % | énergie |
| 50 g | 1,17 g/j | 1,16 g/j | −0,7 % | protéine |
| 100 g | 1,92 g/j | 1,90 g/j | −0,7 % | protéine |
| 200 g | 2,55 g/j | 2,54 g/j | −0,7 % | protéine |
| 400 g | 3,55 g/j | 3,53 g/j | −0,7 % | protéine |

**Vérifiés et gardés :** `fish.PL_fish` 0,07 (0,049 à 0,072 dans Wageningen 2025), `fish.R_stom_max` 0,06, `fish.a_E` 0,28, `fish.k_g` 0,64, `fish.ADC_P_pellet` 0,88 et `fish.ADC_DM_feed` 0,78 (un peu haut : 0,65 à 0,73 chez Nawwab 1987).

**Liens :** [Nawwab 1987](https://www.storre.stir.ac.uk/handle/1893/31334) (passages lus) ; [Wageningen 2025](https://edepot.wur.nl/705246) (lu) ; [Wageningen 2023](https://edepot.wur.nl/634101) (lu) ; [FAO, table 26](https://www.fao.org/fileadmin/user_upload/affris/img/Niletilapia_table/table_26.pdf) (lu) ; [Lupatsch, tilapia hybride](https://www.globalseafood.org/advocate/optimized-feed-management-for-intensively-reared-tilapia/) (extrait) ; [étude de 1989](https://www.sciencedirect.com/science/article/abs/pii/0044848689904699) (résumé). Détails : `REFERENCES.md` n° 49, 50 et 51.

**Mesures du 1er janvier 2027** (`outils/controle_croissance.py` et `outils/mesurer_chiffres.py`, sur PC, version `0a6c414` ; mêmes valeurs avant et après la limite de la courbe de Nawwab à 10,5 g)

Scénario par défaut, 180 jours : **383 g** avec l'aliment du modèle (FCR 1,32, marge 856), **336 g** avec le programme FAO (FCR 1,39, marge 429). Avec `f_floc_diet_max` à 0,40, c'était 448 g et 399 g.

Une seule chose remise à son ancienne valeur, le reste comme maintenant (aliment du modèle) :

| Version | 23 °C | 28 °C | 32 °C | Écart moyen, 7 essais | Écart moyen, 5 essais Nawwab |
|---|---|---|---|---|---|
| Actuel | 306 g | 383 g | 314 g | 15 % | 32 % |
| `f_floc_diet_max` 0,40 | 395 g | 448 g | 361 g | 20 % | 32 % |
| 3 repas à tous les poids | 303 g | 374 g | 302 g | 14 % | 32 % |
| Anciennes valeurs du poisson (`ed_inc_const` 6,5, `PD_fish` 0,149, sans `a_F_petit`) | 260 g | 383 g | 314 g | 11 % | 30 % |
| Protéine 16 % | 283 g | 348 g | 290 g | 13 % | 32 % |

| Essai publié | Mesuré | Calculé | Écart |
|---|---|---|---|
| Article 1, biofloc | 314,8 g | 349,1 g | +11 % |
| Article 4, biofloc | 251,0 g | 275,2 g | +10 % |
| Article 11, biofloc | 252,9 g | 269,1 g | +6 % |
| Article 5, nurserie | 18,7 g | 24,5 g | +31 % |
| Article 2, biofloc | 33,4 g | 28,1 g | −16 % |
| Article 1, eau claire | 317,1 g | 315,0 g | −1 % |
| Article 2, eau claire | 63,4 g | 46,0 g | −28 % |

- **Les anciennes valeurs du poisson restent plus proches des essais** : 11 % au lieu de 15 %. Presque tout vient de la nurserie (+9 au lieu de +31 %). L'écart vient de `a_F_petit` : sans elle, la nurserie finit à +10 % et l'écart moyen est de 11 % ; avec `ed_inc_const` à 6,5 seulement, +30 % et 14 %. Limiter la courbe aux poids mesurés (10,5 g et plus, raccord dès 5 g) n'y change rien.
- **Pourquoi la garder quand même.** Dans ce contrôle, la nurserie reçoit environ 8,7 % du poids par jour, et près de la moitié de l'aliment est donnée au-dessus de 10,5 g. À 15 g, l'ancienne courbe s'arrête à 5,3 % : le poisson refuse une partie de l'aliment, ce qui cache un gain trop fort. Les auteurs y donnent 5,95 %. Nawwab mesure 7,5 %.
- **Le vrai défaut est ailleurs : aux fortes rations, l'app transforme trop bien l'aliment en poids.** Calcul à la main, kg d'aliment par kg de gain, calculé contre mesuré : nurserie 0,86 contre 1,14 (le floc mangé compte en plus) ; Nawwab 3 % 1,0 contre 1,2 ; Nawwab 4 % 1,0 contre 1,8. Cause à chercher.
- **Le nouveau calcul du jeûne n'a pas de colonne « avant »** : c'est une formule, pas un réglage. Son effet seul n'est pas mesuré.
- **Le carbone une fois par jour ne rapporte plus** avec le programme FAO : +38 g, mais marge 298 au lieu de 429. Avec `f_floc_diet_max` à 0,40, il augmentait la marge. Cette conclusion dépend donc d'une valeur à caler.
- **Essais de Nawwab : l'écart suit la ration.** Jeûne −54 %, 1 % −32 %, 2 % −12 %, 3 % +11 %, 4 % +51 %. Le poisson de l'app maigrit trop vite à jeun (14,1 → 5,4 g ; mesuré 11,6 g, soit une perte 3,5 fois trop forte) et grossit trop aux fortes rations. Cause non trouvée.
