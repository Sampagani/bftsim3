# Référentiel des paramètres et variables de calcul

Ce document liste **tout ce qui entre dans le calcul** de BFTSim : 389 paramètres, 40 variables d'état, les tables et les constantes. Pour chacun : à quoi il sert, sa valeur, la plage publiée, la référence, ce qui se passe au minimum et au maximum, et sa place dans le code.

**Changements faits dans l'app après la première version, chacun avec sa référence :** `fish.a_E` (0,20 → 0,28), `fish.q10_maint` (1 → 1,8), et les plages de `fish.a_E`, `fish.q10_maint` et `bio.k_H_XF`.

## 1. Comment lire

| Signe | Sens | Nombre |
|---|---|---|
| ✅ | Dans la plage publiée | 103 |
| 🟡 | Proche, ou preuve partielle | 105 |
| ❌ | Hors de la plage publiée | 3 |
| ⬜ | Aucune référence trouvée | 23 |
| ⚙️ | Réglage, saisie ou choix | 141 |
| 📐 | Constante ou convention | 14 |

**Ce que valent les références.** Il y en a cinq sortes :

- **Plage publiée** : chiffre venu d'un **résumé de recherche web**, pas de l'article lu. Avant de changer une valeur, il faut ouvrir l'article et vérifier le chiffre et son unité.
- **Articles lus** : 16 articles fournis en décembre 2026. Les méthodes et les tableaux utiles ont été lus directement (les trois revues, 14 à 16, par passages). C'est la preuve la plus sûre de ce document.
- **Livre, thèses et article lus** : le guide d'Avnimelech, la thèse d'Ekasari et le mémoire de Fougeray (17 à 19), lus par passages, un article d'Avnimelech de 2012 (20), lu en entier, Maas 2021 (21), méthodes, résultats et tableaux, et Lorenzen 2000 (22), partie sur la mortalité. Le mémoire porte sur le sandre, pas sur le tilapia. Sept documents reçus le 28 décembre 2026 s'y ajoutent (23 à 29), lus par passages : voir la partie 2.8.
- **Référentiel consolidé** : formules et tableaux de la version 5.3 du référentiel du projet, preuve notée A à D. Voir la partie 2.7.
- **Référentiel du projet** : l'export « Dashboard administrateur » d'une version antérieure de BFTSim (356 paramètres). Preuve notée de A (forte) à D (faible) par ce référentiel. Ses sources n'ont pas été rouvertes ici.

Parmi les paramètres ⬜, 7 n'ont **aucune mesure publiée directe**, ni sur internet, ni dans les documents fournis (certaines fiches donnent une valeur voisine) : `env.f_sed_denit`, `fish.f_waste_dens`, `fish.edibilite_ALG`, `fish.K_refuge_ALG`, `fish.ADC_DM_EPS`, `fish.ADC_E_EPS`, `fish.ADC_P_EPS`. Leur valeur est à mesurer ou à caler.

Le signe ✅ 🟡 ❌ dépend seulement de la plage trouvée sur internet. Il ne dit pas si le référentiel du projet est d'accord : voir la partie 2.3.

**Ce que veulent dire « au minimum » et « au maximum ».** L'app a été lancée une fois à chaque borne, en changeant **un seul paramètre**. Scénario par défaut : 100 m³, 5 600 poissons de 10 g, 28 °C, 180 jours, précision « Rapide ».

| Scénario témoin | Poids final | Survie | FCR | O₂ minimum | Nitrate final | MES moyennes |
|---|---|---|---|---|---|---|
| Par défaut (carbone au besoin) | 498 g | 96,1 % | 1,17 | 4,6 mg/L | 743 mg/L | 240 mg/L |
| Carbone quotidien | 650 g | 96,3 % | 1,05 | 4,4 mg/L | 173 mg/L | 492 mg/L |

- Un écart de poids sous 0,5 % est noté « aucun effet visible ». Dans un autre bassin (eau neuve, froid, forte densité), le même paramètre peut compter.
- Le scénario par défaut n'utilise pas de carbone : les paramètres du carbone y semblent sans effet. Les plus importants ont aussi été essayés avec carbone quotidien.
- Beaucoup de plages de l'app sont « exploratoires » : la valeur × 0,5 et × 1,5. Elles montrent la sensibilité, **pas ce qui est possible dans la nature**.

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
| `fish.PD_fish` | 0,149 | 0,16 g protéine/g | [0,15 ; 0,18] g protéine/g | ❌ hors plage | B |
| `fish.DENS_50` | 35 | 16,7 kg/m3 | [10 ; 25] kg/m3 | ❌ hors plage | C |
| `fish.f_floc_diet_max` | 0,4 | 0,18 g MS/g MS (`f_floc_pellet`) | [0,15 ; 0,21] g MS/g MS | ❌ hors plage | B |
| `bio.b_H` | 0,15 | 0,35 /j | [0,2 ; 0,5] /j | ❌ hors plage | C |
| `fish.ADC_DM_H` | 0,6 | 0,42 fraction (`ADC_DM_floc`) | [0,3 ; 0,58] fraction | ❌ hors plage | B |
| `bio.f_XI` | 0,1 | 0,2 fraction COD | [0,15 ; 0,25] fraction COD | ❌ hors plage | C |
| `fish.NO2_crit_mort` | 10 | 2 g N/m3 (`NO2_seuil`) | [1 ; 3] g N/m3 | ❌ hors plage | D |
| `fish.R_stom_max` | 0,06 | 0,2 g MS/g/j | [0,15 ; 0,25] g MS/g/j | ❌ hors plage | B |
| `fish.k_p` | 0,54 | 0,47 fraction | [0,4 ; 0,55] fraction | dans la plage | B |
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

Une valeur différente n'est pas forcément une erreur : certaines ont été changées exprès depuis, avec une nouvelle source (voir `REFERENCES.md`). `fish.R_stom_max` n'a pas le même sens : capacité de l'estomac à un instant dans le code, capacité par jour dans le référentiel.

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
| `fish.PD_fish` | 0,0745 → 664 g | 0,2235 → 257 g | 🟡 proche, ou preuve partielle |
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
| Limite du floc mangé | 40 % de la ration | pas de limite dans la formule ; résultat attendu 0,15 à 0,21 | Voir les essais ci-dessous |
| Efficacité de la protéine | fixe, 0,54 | 0,47 (tableau 1.3) ou **0,53** en biofloc (§ 2.3 ter) ; baisse quand la ration monte (éq. 2.5) | Le référentiel donne deux valeurs |
| Énergie du gain | fixe, 6,5 kJ/g | 5,37 + 0,0055 × poids | Choix sourcé du code (voir `REFERENCES.md`) |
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

## 3. Fiches des paramètres

### 3.1 Le bassin et sa conduite

Ce que vous choisissez ou mesurez chez vous.

#### `racine.duration_d` ⚙️

- **À quoi il sert :** Durée du cycle simulé (jours).
- **Valeur dans l'app :** 180 ; plage de l'app : 90 à 270 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** essais de 24 semaines ; 5 à 8 mois pour 400–500 g
- **Si on raccourcit :** poissons plus petits, moins d'aliment, FCR meilleur
- **Si on allonge :** poissons plus gros, mais FCR moins bon, plus de MES et de nitrate
- **Place dans le code :** défini `scenario.py:97` ; utilisé `engine.py:333`, `348`, `349`, `350` et 2 autres lignes

#### `racine.dt_max_min` ⚙️

- **À quoi il sert :** Pas de calcul maximal (min) ; plus petit = plus précis et plus lent.
- **Valeur dans l'app :** 15 ; plage de l'app : 7,5 à 22,5 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** réglage du calcul (pas de temps) : aucune référence scientifique nécessaire
- **Si on diminue :** calcul plus précis et plus lent
- **Si on augmente :** calcul plus rapide, moins précis. Aucun sens biologique
- **Place dans le code :** défini `scenario.py:98` ; utilisé `engine.py:333`, `346`

#### `racine.record_min` ⚙️

- **À quoi il sert :** Intervalle d'enregistrement des résultats (min).
- **Valeur dans l'app :** 60 ; plage de l'app : 30 à 90 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** réglage du calcul (enregistrement) : aucune référence scientifique nécessaire
- **Si on diminue ou augmente :** courbes plus ou moins détaillées ; aucun effet sur le calcul
- **Place dans le code :** défini `scenario.py:99` ; utilisé `engine.py:333`, `347`, `350`

#### `racine.volume_m3` ⚙️

- **À quoi il sert :** Volume d'eau du bassin (m³).
- **Valeur dans l'app :** 100 ; plage de l'app : 50 à 150 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (50) :** poids final 417 g (−16 %) ; FCR 1,35 ; O₂ minimum 3,8 mg/L ; nitrite max 0,416 ; nitrate final 555 ; MES moyennes 388 ; bicarbonate 423 kg ; électricité 3,64 kWh/kg ; eau 63,9 m³ ; marge 1699
- **Au maximum (150) :** poids final 504 g (+1,1 %) ; O₂ minimum 5,2 mg/L ; nitrate final 530 ; MES moyennes 202 ; électricité 8,14 kWh/kg ; marge 1429
- **Place dans le code :** défini `scenario.py:100` ; utilisé `engine.py:333`, `401`, `424`, `466` et 41 autres lignes

#### `racine.depth_m` ⚙️

- **À quoi il sert :** Profondeur d'eau (m).
- **Valeur dans l'app :** 1,2 ; plage de l'app : 0,6 à 1,8 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,6) :** poids final 513 g (+2,9 %) ; MES moyennes 209 ; marge 2250
- **Au maximum (1,8) :** poids final 488 g (−2,2 %) ; MES moyennes 266 ; marge 1987
- **Place dans le code :** défini `scenario.py:101` ; utilisé `engine.py:333`, `410`, `442`

#### `racine.t_c` ⚙️

- **À quoi il sert :** Température de l'eau (°C).
- **Valeur dans l'app :** 28 ; plage de l'app : 23 à 32 (curseur du tableau de bord)
- **Plage publiée :** 26 à 32 °C, pic vers 30 °C
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Au minimum (23) :** poids final 362 g (−27 %) ; FCR 1,38 ; O₂ minimum 5,3 mg/L ; NH₃ max 0,0268 ; nitrate final 603 ; MES moyennes 361 ; bicarbonate 418 kg ; électricité 7,6 kWh/kg ; marge 621
- **Au maximum (32) :** poids final 413 g (−17 %) ; FCR 1,33 ; NH₃ max 0,0429 ; nitrate final 681 ; MES moyennes 343 ; électricité 6,71 kWh/kg ; marge 1049
- **Place dans le code :** défini `scenario.py:102` ; utilisé `engine.py:339`, `341`, `411`, `439`

#### `racine.t_min_c` ⚙️

- **À quoi il sert :** Température minimale admise par l'app (°C). C'est une borne de saisie, pas l'optimum du poisson.
- **Valeur dans l'app :** 23 ; plage de l'app : 18 à 28 (exploratoire ±5 °C (non validée))
- **Plage publiée :** croissance réduite sous 21–22 °C et à 34 °C
- **Référence :** [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Au minimum (18) :** aucun effet visible
- **Au maximum (28) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:103` ; utilisé `engine.py:337`, `338`, `339`, `341` et 2 autres lignes
- **À savoir :** Bornes de sécurité de l'app, gardées à votre demande.

#### `racine.t_max_c` ⚙️

- **À quoi il sert :** Température maximale admise par le scénario (°C).
- **Valeur dans l'app :** 32 ; plage de l'app : 27 à 37 (exploratoire ±5 °C (non validée))
- **Plage publiée :** croissance réduite sous 21–22 °C et à 34 °C
- **Référence :** [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Au minimum (27) :** valeur refusée par l'app (température du bassin hors bornes)
- **Au maximum (37) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:104` ; utilisé `engine.py:337`, `338`, `339`, `341` et 2 autres lignes
- **À savoir :** Bornes de sécurité de l'app, gardées à votre demande.

#### `racine.par_max` ⚙️

- **À quoi il sert :** Lumière maximale pour les algues (PAR, W/m²).
- **Valeur dans l'app :** 150 ; plage de l'app : 75 à 225 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (75) :** poids final 492 g (−1,4 %)
- **Au maximum (225) :** poids final 509 g (+2,1 %)
- **Place dans le code :** défini `scenario.py:105` ; utilisé `engine.py:452`
- **À savoir :** Climat du site.

#### `racine.solar_max` ⚙️

- **À quoi il sert :** Ensoleillement maximal (W/m²).
- **Valeur dans l'app :** 650 ; plage de l'app : 325 à 975 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (325) :** aucun effet visible
- **Au maximum (975) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:106` ; utilisé `engine.py:453`
- **À savoir :** Climat du site.

#### `racine.sunrise_h` ⚙️

- **À quoi il sert :** Heure du lever du jour.
- **Valeur dans l'app :** 6 ; plage de l'app : 3 à 9 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (3) :** aucun effet visible
- **Au maximum (9) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:107` ; utilisé `engine.py:335`, `336`, `441`
- **À savoir :** Climat du site.

#### `racine.day_length_h` ⚙️

- **À quoi il sert :** Durée du jour (h).
- **Valeur dans l'app :** 12 ; plage de l'app : 6 à 18 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (6) :** poids final 490 g (−1,6 %)
- **Au maximum (18) :** poids final 530 g (+6,4 %) ; MES moyennes 276 ; électricité 5,22 kWh/kg ; marge 2402
- **Place dans le code :** défini `scenario.py:108` ; utilisé `engine.py:335`, `336`, `450`, `451`
- **À savoir :** Climat du site.

#### `racine.n_fish` ⚙️

- **À quoi il sert :** Nombre de poissons mis dans le bassin.
- **Valeur dans l'app :** 5600 ; plage de l'app : 4200 à 7000 (étude de sensibilité)
- **Plage publiée :** optimum économique 33 poissons/m³ ; 52/m³ sans renouvellement
- **Référence :** [Dénitrification dans des bassins de décantation tropicaux](https://pmc.ncbi.nlm.nih.gov/articles/PMC3433476/)
- **Articles lus :** 50 poissons/m³ en grossissement ; 50 à 200 testés jusqu'à 250 g ; 200 à 800 en nurserie ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Au minimum (4200) :** poids final 503 g (+0,95 %) ; O₂ minimum 5 mg/L ; nitrate final 585 ; MES moyennes 211 ; bicarbonate 358 kg ; électricité 7,26 kWh/kg ; marge 1254
- **Au maximum (7000) :** poids final 484 g (−2,8 %) ; O₂ minimum 4,3 mg/L ; nitrate final 871 ; MES moyennes 283 ; bicarbonate 585 kg ; électricité 4,65 kWh/kg ; marge 2740
- **Place dans le code :** défini `scenario.py:109` ; utilisé `engine.py:401`, `1030`
- **À savoir :** 5 600 dans 100 m³ = 56/m³ : au-dessus des deux optimums publiés.

#### `racine.w0_g` ⚙️

- **À quoi il sert :** Poids moyen au départ (g).
- **Valeur dans l'app :** 10 ; plage de l'app : 5 à 15 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (5) :** poids final 438 g (−12 %) ; survie 95,5 % ; nitrate final 660 ; bicarbonate 412 kg ; électricité 6,32 kWh/kg ; marge 1681
- **Au maximum (15) :** poids final 542 g (+8,6 %) ; nitrate final 803 ; électricité 5,1 kWh/kg ; marge 2388
- **Place dans le code :** défini `scenario.py:110` ; utilisé `engine.py:401`

#### `racine.purge_tss_cible` ✅

- **À quoi il sert :** MES au-delà desquelles on purge (g MS/m³) ; vide = pas de purge.
- **Valeur dans l'app :** 400 (avant : 550)
- **Plage publiée :** 300–500 mg/L (tilapia) ; 200–400 (Avnimelech)
- **Référence :** [Hargreaves 2013, SRAC 4503 (biofloc)](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf) ; [Revue « Water quality in biofloc technology »](https://www.scribd.com/document/789084162/Water-quality-in-biofloc-technology-BFT-an-applied-review-for-an-evolving-aquaculture)
- **Articles lus :** 356 à 468 mg/L et 409 à 473 mg/L dans deux essais ; 249 à 650 en nurserie (600 voulu au plus) ; revues : 240 à 350, ou souvent moins de 500 ([article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 15](https://doi.org/10.3390/ani14101489) ; [article 16](https://doi.org/10.1155/2024/7496572))
- **Livre, thèses et article lus :** objectif 200 à 500 mg/L (sandre) ([article 19](https://dumas.ccsd.cnrs.fr/dumas-05899695))
- **Au minimum (250) :** (mesuré avec l'ancien modèle) NH₃ max 0,15 ; nitrite max 0,426 ; nitrate final 561 ; MES moyennes 204 ; eau 91,4 m³
- **Au maximum (650) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Place dans le code :** défini `scenario.py:117` ; utilisé `engine.py:366`, `468`, `470`, `474` et 3 autres lignes
- **À savoir :** 400 est au milieu de la plage. Avant : 550.

#### `racine.purge_c_conc` ⚙️

- **À quoi il sert :** Concentration du floc dans l'eau purgée (× celle du bassin).
- **Valeur dans l'app :** 4,5 ; plage de l'app : 1 à 20 (curseur du tableau de bord)
- **Référentiel du projet (`c_conc`) :** 4,5 ; plage [3 ; 8] ; hypothèse, preuve D. Source : R2 M6, facteur d'épaississement du décanteur
- **Au minimum (1) :** aucun effet visible
- **Au maximum (20) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:118` ; utilisé `engine.py:468`, `470`, `473`, `474` et 3 autres lignes

#### `racine.purge_interval_d` ⚙️

- **À quoi il sert :** Fréquence de contrôle de la purge (j).
- **Valeur dans l'app :** 1 ; plage de l'app : 1 à 7 (curseur du tableau de bord)
- **Référentiel du projet (`interval_d`) :** 1 j ; plage [0,25 ; 7] j ; hypothèse, preuve D. Source : gestion demo (pas de valeur R2)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (7) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:119` ; utilisé `engine.py:613`, `862`

#### `racine.exchange_no3_cible` ⚙️

- **À quoi il sert :** NO3 au-delà duquel on renouvelle l'eau (mg N/L) ; vide = pas d'échange.
- **Valeur dans l'app :** —
- **Plage publiée :** ne pas dépasser 500 mg N/L
- **Référence :** [Monsees et al. 2017, nitrate](https://thefishsite.com/articles/chronic-exposure-to-high-nitrate-concentration-reduces-growth-and-affects-health-of-juvenile-nile-tilapia-in-ras)
- **Articles lus :** nitrate de 94 à 203 mg/L (nurserie) et de 437 à 469 mg/L (essai de 9 semaines) sans perte notable ([article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 2](https://doi.org/10.1155/are/6748659))
- **Au minimum (100) :** poids final 491 g (−1,4 %) ; nitrite max 0,211 ; nitrate final 136 ; MES moyennes 174 ; bicarbonate 399 kg ; eau 476 m³ ; marge 1935
- **Au maximum (500) :** nitrate final 534 ; eau 52,2 m³
- **Place dans le code :** défini `scenario.py:120` ; utilisé `engine.py:368`, `615`, `864`, `865`

#### `racine.exchange_interval_d` ⚙️

- **À quoi il sert :** Fréquence de contrôle de l'échange d'eau (j).
- **Valeur dans l'app :** 7 ; plage de l'app : 1 à 14 (curseur du tableau de bord)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (14) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:121` ; utilisé `engine.py:615`, `872`

#### `racine.sludge_target_gCOD_m2` ⚙️

- **À quoi il sert :** Ancienne cible de curage, en matière organique du fond (g DCO/m²) ; vide = pas de curage sur ce critère.
- **Valeur dans l'app :** —
- **Au minimum (30) :** aucun effet visible
- **Au maximum (120) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:122` ; utilisé `engine.py:374`, `616`, `876`

#### `racine.sludge_target_ms_gMS_m2` ⚙️

- **À quoi il sert :** Boue du fond, matière sèche totale, au-delà de laquelle on cure (g/m²).
- **Valeur dans l'app :** 200 ; plage de l'app : 100 à 300 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (100) :** poids final 504 g (+1,2 %) ; MES moyennes 214
- **Au maximum (300) :** poids final 494 g (−0,93 %) ; MES moyennes 262
- **Place dans le code :** défini `scenario.py:125` ; utilisé `engine.py:374`, `616`, `876`

#### `racine.sludge_interval_d` ⚙️

- **À quoi il sert :** Fréquence de contrôle du curage (j).
- **Valeur dans l'app :** 1 ; plage de l'app : 1 à 14 (curseur du tableau de bord)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (14) :** poids final 491 g (−1,4 %) ; MES moyennes 275
- **Place dans le code :** défini `scenario.py:126` ; utilisé `engine.py:617`, `886`

#### `racine.sludge_conc_gMS_m3` ✅

- **À quoi il sert :** Concentration des boues retirées au curage (g MS/m³).
- **Valeur dans l'app :** 20000 ; plage de l'app : 10000 à 30000 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** eau de lavage 1 000 à 20 000 ; boue épaissie 30 000 à 100 000 (résumé de recherche seulement)
- **Référence :** [Bonnes pratiques en aquaculture recirculée](https://www.researchgate.net/publication/229953454_Better_Management_Practices_for_Recirculating_Aquaculture_Systems) ; [Boues d'aquaculture et marais filtrants](https://www.researchgate.net/publication/222317468_Aquaculture_Sludge_Removal_and_Stabilization_within_Created_Wetlands)
- **Au minimum (10000) :** eau 26,1 m³
- **Au maximum (30000) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:127` ; utilisé `engine.py:186`, `204`, `206`, `207` et 4 autres lignes
- **À savoir :** 20 000 g/m³ = 2 % de matière sèche. Cela correspond à une boue peu épaissie. Une boue bien décantée est plus concentrée, donc on perd moins d'eau. Facile à mesurer dans votre bassin.

#### `racine.temp_amp_c` ⚙️

- **À quoi il sert :** Écart de température entre le jour et la nuit (°C).
- **Valeur dans l'app :** 0 ; plage de l'app : 0 à 6 (curseur du tableau de bord)
- **Au minimum (0) :** aucun effet visible
- **Au maximum (6) :** poids final 478 g (−4,2 %) ; FCR 1,21 ; marge 1822
- **Place dans le code :** défini `scenario.py:132` ; utilisé `engine.py:343`, `344`, `444`, `445`
- **À savoir :** Climat du site.

#### `racine.carbon_interval_d` ⚙️

- **À quoi il sert :** Nombre de jours entre deux apports de carbone (1 ou moins : dosage normal).
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** après le repas de midi (REFERENCES.md, source 4)
- **Au minimum (0,5) :** aucun effet visible
- **Au maximum (1,5) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:133` ; utilisé `engine.py:360`, `361`, `512`

#### `racine.carbon_mode` ⚙️

- **À quoi il sert :** Moment où l'on donne le carbone : `continu`, `quotidien` ou `tan` (au besoin).
- **Valeur dans l'app :** tan
- **Plage publiée :** carbone facultatif en bassin mûr
- **Référence :** [Hargreaves 2013, SRAC 4503 (biofloc)](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf)
- **Place dans le code :** défini `scenario.py:137` ; utilisé `engine.py:356`, `357`, `360`, `361` et 3 autres lignes

#### `racine.carbon_heure_h` ⚙️

- **À quoi il sert :** Heure de l'apport ou du contrôle.
- **Valeur dans l'app :** 13 ; plage de l'app : 6,5 à 19,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** après le repas de midi (REFERENCES.md, source 4)
- **Au minimum (6,5) :** aucun effet visible
- **Au maximum (19,5) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:138` ; utilisé `engine.py:358`, `359`, `514`

#### `racine.carbon_tan_seuil` ⚙️

- **À quoi il sert :** TAN au-delà duquel on donne du carbone, en mode `tan` (mg N/L).
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 2 mg/L utilisé dans une étude (REFERENCES.md, source 6)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:139` ; utilisé `engine.py:358`, `359`, `831`

#### `racine.salt_no2_cible_ratio` 🟡

- **À quoi il sert :** Rapport chlorure/nitrite tenu par le salage automatique ; vide = pas de sel.
- **Valeur dans l'app :** —
- **Plage publiée :** au moins 9 à 10 pour 1 (silure) ; 50–150 dans des cas de tilapia
- **Référence :** [SRAC 462, nitrite en étang](http://agrilife.org/fisheries/files/2013/09/SRAC-Publication-No.-0462-%E2%80%93-Nitrite-in-Fish-Ponds.pdf) ; [Trois cas d'empoisonnement au nitrite en RAS](https://actavet.vfu.cz/media/pdf/avb_2005074010129.pdf)
- **Livre, thèses et article lus :** chlorure 10 à 20 fois plus haut que le nitrite pour protéger (article 17)
- **Au minimum (6) :** aucun effet visible
- **Au maximum (15) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:140` ; utilisé `engine.py:370`, `888`, `889`
- **À savoir :** Le seuil d'alerte 6 est sous la recommandation de 10. Vérifier si le rapport est en NO₂ ou en N.

#### `racine.salt_no2_trigger` ⚙️

- **À quoi il sert :** Nitrite qui déclenche le salage (mg N/L).
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,5) :** aucun effet visible
- **Au maximum (1,5) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:141` ; utilisé `engine.py:888`

#### `racine.po4_min_cible` ⚙️

- **À quoi il sert :** Phosphate sous lequel on ajoute du phosphore (mg P/L) ; vide = pas d'apport.
- **Valeur dans l'app :** —
- **Au minimum (0,05) :** aucun effet visible
- **Au maximum (0,5) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:142` ; utilisé `engine.py:372`, `902`

#### `racine.po4_dose_target` ⚙️

- **À quoi il sert :** Phosphate visé après l'apport (mg P/L).
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0,15 à 0,45 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,15) :** aucun effet visible
- **Au maximum (0,45) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:143` ; utilisé `engine.py:903`

#### `racine.alk_min_cible` 🟡

- **À quoi il sert :** Alcalinité minimum tenue au bicarbonate (mg CaCO₃/L) ; vide = pas de minimum.
- **Valeur dans l'app :** —
- **Plage publiée :** 100 à 250 mg CaCO₃/L
- **Référence :** [SRAC 282, tilapia en bacs](https://aquaculture.mgcafe.uky.edu/sites/aquaculture.ca.uky.edu/files/srac_282_tank_culture_of_tilapia.pdf)
- **Articles lus :** 100 à 150 mg CaCO₃/L (revue) ; plus de 150 dans un essai ; essais réussis aussi à 60–80 et vers 50 ([article 16](https://doi.org/10.1155/2024/7496572) ; [article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 2](https://doi.org/10.1155/are/6748659))
- **Livre, thèses et article lus :** garder au-dessus de 50–100 mg CaCO₃/L (17) ; objectif plus de 100, conseillé 100–150 (19) (article 17 ; [article 19](https://dumas.ccsd.cnrs.fr/dumas-05899695))
- **Au minimum (60) :** aucun effet visible
- **Au maximum (150) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:144` ; utilisé `engine.py:364`, `913`, `915`, `916`
- **À savoir :** L'alerte du pilote (1,6 meq/L = 80 mg/L) est sous le minimum conseillé de 100.

#### `racine.alk_dose_pas` ⚙️

- **À quoi il sert :** De combien on dépasse le minimum d'alcalinité à chaque apport (mg CaCO₃/L).
- **Valeur dans l'app :** 20 ; plage de l'app : 10 à 30 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (10) :** aucun effet visible
- **Au maximum (30) :** aucun effet visible
- **Place dans le code :** défini `scenario.py:145` ; utilisé `engine.py:916`

### 3.2 Aération, gaz et pression

Comment l'oxygène entre et comment le CO₂, l'azote et l'ammoniac sortent.

#### `bio.k_La_20` ⚙️

- **À quoi il sert :** Capacité d'aération à 20 °C (1/h) : vitesse à laquelle l'oxygène entre dans l'eau.
- **Valeur dans l'app :** 6 ; plage de l'app : 1 à 15 (curseur du tableau de bord)
- **Référentiel du projet :** 4,5 /h ; plage [2 ; 10] /h ; littérature, preuve B. Source : R2 M4 — transfert volumique O2 @20°C ; ×24 pour passer en /j
- **Au minimum (1) :** poids final 435 g (−13 %) ; FCR 1,26 ; O₂ minimum 1,3 mg/L ; électricité 1,68 kWh/kg ; marge 2493
- **Au maximum (15) :** poids final 466 g (−6,5 %) ; FCR 1,21 ; O₂ minimum 6 mg/L ; MES moyennes 369 ; électricité 14,7 kWh/kg ; marge −452
- **Place dans le code :** défini `biology.py:51` ; utilisé `biology.py:411`, `engine.py:377`, `384`, `526` et 1 autre ligne
- **À savoir :** Dépend de votre aérateur : à demander au vendeur ou à mesurer.

#### `bio.theta_aer` 📐

- **À quoi il sert :** Correction de l'aération avec la température.
- **Valeur dans l'app :** 1,024
- **Plage publiée :** 1,024 : valeur normalisée du transfert d'oxygène
- **Livre, thèses et article lus :** 1,024, de 1,005 à 1,030 (manuel 28)
- **Référentiel du projet :** 1,024 ; plage [1,015 ; 1,03] ; littérature, preuve B. Source : R2 M4 — ASCE (2007)
- **Au minimum (1,01) :** poids final 502 g (+0,67 %)
- **Au maximum (1,04) :** poids final 494 g (−0,8 %) ; O₂ minimum 4,9 mg/L
- **Place dans le code :** défini `biology.py:52` ; utilisé `biology.py:411`, `engine.py:377`, `384`, `526`
- **À savoir :** Classique ; non relue dans un article ici.

#### `bio.alpha_aer` 🟡

- **À quoi il sert :** Efficacité de l'aération en eau chargée / eau propre.
- **Valeur dans l'app :** 0,85 ; plage de l'app : 0,3 à 1 (curseur du tableau de bord)
- **Plage publiée :** rendement réel 40–60 % du rendement en eau propre (source secondaire) ; environ 1,1 à 1 g/L dans une thèse
- **Référence :** [Boyd 1998, aération des étangs](https://ecowin.org/pdf/documents/Boyd%201998%20pond%20aeration%20systems.pdf)
- **Référentiel du projet :** 0,85 ; plage [0,7 ; 0,95] ; littérature, preuve B. Source : R2 M4 — Timmons & Ebeling (2010)
- **Au minimum (0,3) :** poids final 511 g (+2,5 %) ; O₂ minimum 2,5 mg/L ; MES moyennes 198 ; électricité 6,57 kWh/kg ; marge 1870
- **Au maximum (1) :** poids final 493 g (−1,1 %) ; O₂ minimum 4,9 mg/L
- **Place dans le code :** défini `biology.py:53` ; utilisé `biology.py:410`, `engine.py:377`, `384`, `527`
- **À savoir :** Peu d'accord entre les sources : 0,3 à 1,1.

#### `bio.alpha_tss_k` ✅

- **À quoi il sert :** Perte d'efficacité d'aération par g de MES (m³/g).
- **Valeur dans l'app :** 0,0000771 ; plage de l'app : 0,00003855 à 0,0001157 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** baisse exponentielle avec les solides ; alpha 0,32–0,41 à 10 g/L
- **Référence :** [Transfert d'O₂ en bioréacteur à membrane](https://pubmed.ncbi.nlm.nih.gov/22049761/)
- **Référentiel du projet :** 0 m3/g MS ; plage [0 ; 0,005] m3/g MS ; hypothèse, preuve C. Source : α = α_aer·exp(−k·TSS) : décroissance exponentielle avec les solides (Günder 2001 ; Fröse 2001, via Henkel 2010 ; Krampe & Krauth 2003)
- **Au minimum (0,00003855) :** aucun effet visible
- **Au maximum (0,0001157) :** aucun effet visible
- **Place dans le code :** défini `biology.py:54` ; utilisé `biology.py:410`, `engine.py:378`, `385`, `527`
- **À savoir :** 0,0771 par g/L donne 0,39 à 10 g/L (avec 0,85 au départ) : dans la plage.

#### `bio.P_atm_kPa` 📐

- **À quoi il sert :** Pression de l'air (kPa) ; baisse avec l'altitude.
- **Valeur dans l'app :** 101,325 ; plage de l'app : 80 à 101,3 (physique : niveau de la mer à ~1900 m)
- **Plage publiée :** 101,325 kPa au niveau de la mer ; environ 425 ppm
- **Référentiel du projet :** 93,76 kPa ; plage [70 ; 105] kPa ; littérature, preuve A. Source : R2 M4 (site 650 m = 93,76 kPa ; niveau de la mer = 101,325 kPa) ; facteur de pression Benson & Krause (1984) — pression atmosphérique locale du bassin ; utilisée par la correction de pression B&K, pas par la solubilité de Henry se
- **Au minimum (80) :** poids final 491 g (−1,5 %) ; O₂ minimum 3,7 mg/L ; électricité 6,29 kWh/kg ; marge 1836
- **Au maximum (101,3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:55` ; utilisé `biology.py:413`, `417`, `422`

#### `bio.co2_ppm` 📐

- **À quoi il sert :** CO2 de l'air (ppm).
- **Valeur dans l'app :** 425 ; plage de l'app : 212,5 à 637,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 101,325 kPa au niveau de la mer ; environ 425 ppm
- **Au minimum (212,5) :** poids final 495 g (−0,63 %)
- **Au maximum (637,5) :** poids final 502 g (+0,74 %)
- **Place dans le code :** défini `biology.py:56` ; utilisé `biology.py:417`

#### `bio.DO_cible` ⚙️

- **À quoi il sert :** O2 visé par l'aération (mg/L) ; fixé par le pilote s'il est actif.
- **Valeur dans l'app :** 4,5 ; plage de l'app : 3 à 7 (curseur du tableau de bord)
- **Plage publiée :** > 5 mg/L conseillé
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tran-Duy, appétit et O₂ (Wageningen)](https://research.wur.nl/en/publications/feed-intake-growth-and-metabolism-of-nile-tilapia-oreochromis-nil/)
- **Articles lus :** plus de 5 mg/L (revue) ; essais réussis à 5,0 et 6,1–7,4 ([article 15](https://doi.org/10.3390/ani14101489) ; [article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x))
- **Référentiel du projet :** 0 g O2/m3 ; plage [0 ; 12] g O2/m3 ; hypothèse, preuve D. Source : conduite : consigne d'aeration (0 = action desactivee)
- **Au minimum (3) :** O₂ minimum 3,7 mg/L
- **Au maximum (7) :** poids final 495 g (−0,71 %) ; O₂ minimum 5,2 mg/L ; électricité 6,3 kWh/kg ; marge 1864
- **Place dans le code :** défini `biology.py:57` ; utilisé `biology.py:409`, `engine.py:525`, `539`, `603` et 2 autres lignes

#### `bio.kla_boost_max` ⬜

- **À quoi il sert :** Surplus maximal d'aération quand l'O2 est sous la cible.
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 2 ; plage [0 ; 9] ; hypothèse, preuve D. Source : conduite : marge de brasse disponible (0 = aucune)
- **Au minimum (1) :** O₂ minimum 4,4 mg/L
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:58` ; utilisé `biology.py:409`, `engine.py:525`, `539`

#### `bio.f_CO2_O2` 🟡

- **À quoi il sert :** Dégazage du CO2 relatif à l'O2.
- **Valeur dans l'app :** 0,88 ; plage de l'app : 0,44 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,85 à 0,87
- **Référence :** [Dégazage du CO₂ (note technique, source secondaire)](https://bioprocesstools.com/blog/dissolved-co2-bioreactor-scale-up/)
- **Référentiel du projet :** 0,88 ; littérature, preuve D. Source : R2 M4 — k_La,CO2 / k_La,O2 ; inline dans R2, non repris au tableau M4
- **Au minimum (0,44) :** poids final 506 g (+1,5 %)
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `biology.py:59` ; utilisé `biology.py:418`

#### `bio.f_N2_O2` ✅

- **À quoi il sert :** Dégazage du N2 relatif à l'O2.
- **Valeur dans l'app :** 0,95 ; plage de l'app : 0,475 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,83 mesuré ; 1,05–1,10 calculé
- **Référence :** [Aération, Pêches et Océans Canada](https://waves-vagues.dfo-mpo.gc.ca/Library/451.pdf)
- **Référentiel du projet :** 0,95 ; plage [0,5 ; 1,5] ; littérature, preuve B. Source : ratio des coefficients de transfert liquide kLa(N2)/kLa(O2) = (D_N2/D_O2)^0,5 (deux-films, n=0,5) — 0,95 = (D_N2/D_O2)^0,5 ; rapport de diffusivité liquide, sans calibration
- **Au minimum (0,475) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `biology.py:60` ; utilisé `biology.py:423`

#### `bio.k_NH3_20` 🟡

- **À quoi il sert :** Volatilisation de l'ammoniac à 20 °C.
- **Valeur dans l'app :** 0,0566 ; plage de l'app : 0,0283 à 0,0849 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,0566 vient de Stratton 1969 ; un article de 2010 prévient que ce n’est pas un vrai coefficient de transfert (résumé de recherche seulement)
- **Référence :** [Volatilisation de l'ammoniac, étangs MEDLI](https://science.qld.gov.au/__data/assets/pdf_file/0025/273373/qwmn-medli-pond-chemistry-module.pdf) ; [Camargo Valero et Mara 2010, départ de l’ammoniac dans l’air](https://eprints.whiterose.ac.uk/id/eprint/42803/)
- **Référentiel du projet :** 0,0566 m/d ; plage [0,005 ; 0,5] m/d ; littérature, preuve B. Source : coefficient de transfert liquide de NH3 à 20 °C, K_l = (0,0566/d)·exp(0,13(T−20)) (Stratton 1968/1969) — k_vol = k_NH3_20 / profondeur × theta_NH3^(T−20) ; non calibré pour ce bassin (bulles/brassage)
- **Au minimum (0,0283) :** aucun effet visible
- **Au maximum (0,0849) :** aucun effet visible
- **Place dans le code :** défini `biology.py:61` ; utilisé `biology.py:424`
- **À savoir :** Valeur utilisée hors de son sens d'origine. En biofloc, l'ammoniac parti dans l'air est faible devant la nitrification.

#### `bio.theta_NH3` ⬜

- **À quoi il sert :** Correction de la volatilisation avec la température.
- **Valeur dans l'app :** 1,1388
- **Plage publiée :** aucune trouvée pour ce coefficient
- **Référence :** [Volatilisation de l'ammoniac, étangs MEDLI](https://science.qld.gov.au/__data/assets/pdf_file/0025/273373/qwmn-medli-pond-chemistry-module.pdf) ; [Camargo Valero et Mara 2010, départ de l’ammoniac dans l’air](https://eprints.whiterose.ac.uk/id/eprint/42803/)
- **Référentiel du projet :** 1,1388 ; plage [1 ; 1,3] ; littérature, preuve B. Source : facteur thermique exp(0,13) de la volatilisation NH3 (Stratton 1968/1969) — 1,1388 = exp(0,13) ; neutre à 20 °C
- **Au minimum (1,05) :** aucun effet visible
- **Au maximum (1,2) :** aucun effet visible
- **Place dans le code :** défini `biology.py:62` ; utilisé `biology.py:424`
- **À savoir :** origine non retrouvée. Un article de 2010 prévient que la formule de Stratton (1969), souvent utilisée pour ce calcul, n'est pas un vrai coefficient de transfert (résumé de recherche seulement).

### 3.3 Bactéries du floc (hétérotrophes)

Elles mangent le carbone et fabriquent le floc.

#### `bio.mu_max_H` ✅

- **À quoi il sert :** Croissance maximale des bactéries du floc (1/j).
- **Valeur dans l'app :** 4,8 ; plage de l'app : 3,6 à 6 (étude de sensibilité)
- **Plage publiée :** 3,0 à 6,0 /j
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters)
- **Référentiel du projet :** 3,4 /j ; plage [3,4 ; 6,5] /j ; littérature, preuve D. Source : R2 M5 — Henze (2000) ; BFT = 4,80
- **Au minimum (3,6) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (6) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `biology.py:64` ; utilisé `biology.py:349`

#### `bio.K_S` ✅

- **À quoi il sert :** Affinité des hétérotrophes pour le substrat (g DCO/m³).
- **Valeur dans l'app :** 8 ; plage de l'app : 4 à 12 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 5 à 225 g DCO/m³ ; 20 par défaut dans ASM1
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters)
- **Référentiel du projet :** 8 g COD/m3 ; plage [2 ; 15] g COD/m3 ; littérature, preuve D. Source : R2 M5 — calibré BFT
- **Au minimum (4) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (12) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `biology.py:65` ; utilisé `biology.py:348`, `366`
- **À savoir :** 8 est dans le bas : bactéries très efficaces.

#### `bio.K_O2_H` 🟡

- **À quoi il sert :** Affinité des hétérotrophes pour l'O2 (mg/L).
- **Valeur dans l'app :** 0,2 ; plage de l'app : 0,1 à 0,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 et 0,5 : valeurs connues des modèles ASM
- **Référentiel du projet :** 0,2 g O2/m3 ; plage [0,1 ; 0,3] g O2/m3 ; littérature, preuve B. Source : R2 M5 — Henze (2000)
- **Au minimum (0,1) :** aucun effet visible
- **Au maximum (0,3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:66` ; utilisé `biology.py:349`
- **À savoir :** Valeurs des manuels, non retrouvées dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.K_NH4_H` 🟡

- **À quoi il sert :** Affinité des hétérotrophes pour le TAN (mg N/L).
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,01 (compilation Henze)
- **Référence :** [Thèse, Université technique d'Istanbul (valeurs ASM3)](https://polen.itu.edu.tr/server/api/core/bitstreams/6756361b-04f7-4bab-82bb-712f704f2019/content)
- **Référentiel du projet :** 0,15 g N/m3 ; plage [0,05 ; 0,3] g N/m3 ; littérature, preuve B. Source : R2 M5 — Ebeling (2006)
- **Au minimum (0,075) :** aucun effet visible
- **Au maximum (0,225) :** aucun effet visible
- **Place dans le code :** défini `biology.py:67` ; utilisé `biology.py:349`, `362`
- **À savoir :** Lecture incertaine du tableau.

#### `bio.K_PO4_het` 🟡

- **À quoi il sert :** Affinité des hétérotrophes pour le PO4 (mg P/L).
- **Valeur dans l'app :** 0,01 ; plage de l'app : 0,005 à 0,015 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,01 : valeur connue des modèles ASM
- **Référentiel du projet :** 0,01 g P/m3 ; plage [0 ; 0,5] g P/m3 ; littérature, preuve A. Source : Henze et al. (1999) ASM2d — demi-saturation orthophosphates des hétérotrophes (IWA STR n°9) — co-limitation Monod PO4/(K_PO4_het+PO4) sur la croissance aérobie et anoxique ; 0 = désactivée
- **Au minimum (0,005) :** aucun effet visible
- **Au maximum (0,015) :** aucun effet visible
- **Place dans le code :** défini `biology.py:68` ; utilisé `biology.py:350`, `362`, `366`
- **À savoir :** Valeur des manuels, non retrouvée dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.Y_H` ✅

- **À quoi il sert :** Rendement des hétérotrophes sur substrat (g biomasse/g DCO).
- **Valeur dans l'app :** 0,63 ; plage de l'app : 0,315 à 0,945 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,63 (ASM3) ; 0,67 (ASM1)
- **Référence :** [Koch et al. 2000, calage d'ASM3 (Suisse)](https://ethz.ch/content/dam/ethz/special-interest/baug/ifu/water-management-dam/documents/education/Lectures/UWM3/koch_et_al_2000.pdf) ; [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters)
- **Livre, thèses et article lus :** 40 à 60 % du carbone consommé devient bactérie (mesure en carbone, pas en DCO) (article 17)
- **Référentiel du projet :** 0,63 g COD/g COD ; plage [0,5 ; 0,71] g COD/g COD ; littérature, preuve C. Source : R2 M5 (mode ASM3 ; Ebeling = 0,708 pour carbone sans N) — substrat azoté -> ASM3 ; ADR-0007
- **Au minimum (0,315) :** poids final 425 g (−15 %) ; FCR 1,29 ; nitrate final 811 ; MES moyennes 219 ; bicarbonate 529 kg ; électricité 6,5 kWh/kg ; marge 1177. Avec carbone quotidien : poids final 612 g (−5,9 %) ; O₂ minimum 4,1 mg/L ; nitrite max 0,309 ; nitrate final 482 ; MES moyennes 421 ; bicarbonate 383 kg ; électricité 4,73 kWh/kg ; eau 54,1 m³ ; marge 2154
- **Au maximum (0,945) :** poids final 592 g (+19 %) ; FCR 1,08 ; nitrite max 0,209 ; nitrate final 458 ; MES moyennes 388 ; bicarbonate 380 kg ; électricité 4,66 kWh/kg ; eau 49,7 m³ ; marge 3249. Avec carbone quotidien : poids final 622 g (−4,3 %) ; FCR 1,08 ; O₂ minimum 4,8 mg/L ; NH₃ max 0,0993 ; nitrite max 0,351 ; nitrate final 0,0239 ; MES moyennes 542 ; carbone 2284 kg ; bicarbonate 3,12 kg ; eau 299 m³
- **Place dans le code :** défini `biology.py:69` ; utilisé `biology.py:198`

#### `bio.Y_H_mel` 🟡

- **À quoi il sert :** Rendement des hétérotrophes sur mélasse.
- **Valeur dans l'app :** 0,708 ; plage de l'app : 0,354 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,63 à 0,80 (ASM3)
- **Référence :** [Koch et al. 2000, calage d'ASM3 (Suisse)](https://ethz.ch/content/dam/ethz/special-interest/baug/ifu/water-management-dam/documents/education/Lectures/UWM3/koch_et_al_2000.pdf)
- **Référentiel du projet :** 0,708 g COD/g COD ; plage [0,65 ; 0,75] g COD/g COD ; littérature, preuve C. Source : R2 M5 (mode Ebeling, carbone sans N) — Ebeling (2006) ; reproduit 4,71 g O2/g N (ADR-0009)
- **Au minimum (0,354) :** aucun effet visible. Avec carbone quotidien : poids final 602 g (−7,3 %) ; O₂ minimum 3,9 mg/L ; nitrite max 0,245 ; nitrate final 462 ; MES moyennes 417 ; bicarbonate 383 kg ; électricité 4,84 kWh/kg ; eau 53,7 m³ ; marge 2091
- **Au maximum (1) :** aucun effet visible. Avec carbone quotidien : poids final 646 g (−0,6 %) ; O₂ minimum 4,6 mg/L ; NH₃ max 0,0567 ; nitrite max 0,919 ; nitrate final 63,6 ; bicarbonate 29,3 kg ; eau 239 m³
- **Place dans le code :** défini `biology.py:70` ; utilisé `biology.py:166`, `201`

#### `bio.f_EPS` ✅

- **À quoi il sert :** Part de la croissance bactérienne en EPS (exopolymères).
- **Valeur dans l'app :** 0,25 ; plage de l'app : 0,125 à 0,375 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 7–19 % de la matière volatile ; 10–40 % dans une revue
- **Référence :** [EPS des boues activées](https://www.sciencedirect.com/science/article/abs/pii/S0043135421009003) ; [Revue critique sur les EPS](https://www.researchgate.net/publication/317156422_Critical_review_of_EPS_production_synthesis_and_composition_for_sludge_flocculation)
- **Au minimum (0,125) :** poids final 515 g (+3,3 %) ; marge 2295. Avec carbone quotidien : poids final 682 g (+4,9 %) ; nitrite max 0,753 ; nitrate final 116 ; bicarbonate 107 kg ; marge 3058
- **Au maximum (0,375) :** poids final 482 g (−3,4 %) ; marge 1910. Avec carbone quotidien : poids final 616 g (−5,3 %) ; nitrite max 0,448 ; nitrate final 242 ; bicarbonate 268 kg ; électricité 4,63 kWh/kg ; marge 2379
- **Place dans le code :** défini `biology.py:71` ; utilisé `biology.py:166`, `198`, `201`

#### `bio.floc_seed_startup_d` 🟡

- **À quoi il sert :** Durée de l'ensemencement en floc au démarrage (j).
- **Valeur dans l'app :** 7 ; plage de l'app : 3,5 à 10,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** mise en route du floc : environ 30 jours
- **Référence :** [Démarrage du floc](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7241270/)
- **Au minimum (3,5) :** aucun effet visible
- **Au maximum (10,5) :** poids final 507 g (+1,8 %) ; MES moyennes 291
- **Place dans le code :** défini `biology.py:84` ; utilisé `engine.py:936`
- **À savoir :** 7 jours suppose un ensemencement avec un floc déjà mûr.

#### `bio.T_min_bact` 🟡

- **À quoi il sert :** Température minimale des bactéries (°C).
- **Valeur dans l'app :** 5 ; plage de l'app : 0 à 10 (exploratoire ±5 °C (non validée))
- **Plage publiée :** 10 à 45 °C pour les bactéries mésophiles
- **Référence :** [Bactéries mésophiles et température](https://link.springer.com/article/10.1007/s13201-020-1171-x)
- **Au minimum (0) :** aucun effet visible
- **Au maximum (10) :** aucun effet visible
- **Place dans le code :** défini `biology.py:85` ; utilisé `biology.py:335`, `338`

#### `bio.T_opt_bact` ✅

- **À quoi il sert :** Température optimale des bactéries (°C).
- **Valeur dans l'app :** 30 ; plage de l'app : 25 à 35 (exploratoire ±5 °C (non validée))
- **Plage publiée :** optimum 30 à 37 °C ; limite 45 °C
- **Référence :** [Bactéries mésophiles et température](https://link.springer.com/article/10.1007/s13201-020-1171-x)
- **Au minimum (25) :** aucun effet visible
- **Au maximum (35) :** poids final 502 g (+0,78 %)
- **Place dans le code :** défini `biology.py:86` ; utilisé `biology.py:338`, `339`

#### `bio.T_max_bact` ✅

- **À quoi il sert :** Température maximale des bactéries (°C).
- **Valeur dans l'app :** 42 ; plage de l'app : 37 à 47 (exploratoire ±5 °C (non validée))
- **Plage publiée :** optimum 30 à 37 °C ; limite 45 °C
- **Référence :** [Bactéries mésophiles et température](https://link.springer.com/article/10.1007/s13201-020-1171-x)
- **Au minimum (37) :** aucun effet visible
- **Au maximum (47) :** aucun effet visible
- **Place dans le code :** défini `biology.py:87` ; utilisé `biology.py:335`, `339`

#### `bio.b_T_bact` ⬜

- **À quoi il sert :** Forme de la courbe de température des bactéries.
- **Valeur dans l'app :** 4 ; plage de l'app : 2 à 6 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel consolidé :** 4 ; plage [2 ; 6], preuve D. Source : même courbe de température que le poisson (éq. 1.4)
- **Au minimum (2) :** aucun effet visible
- **Au maximum (6) :** aucun effet visible
- **Place dans le code :** défini `biology.py:88` ; utilisé `biology.py:340`

#### `bio.b_H` 🟡

- **À quoi il sert :** Mortalité des hétérotrophes (1/j).
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 à 0,62 /j (ASM1) ; 0,1 à 0,2 (ASM3)
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters) ; [Thèse, Université technique d'Istanbul (valeurs ASM3)](https://polen.itu.edu.tr/server/api/core/bitstreams/6756361b-04f7-4bab-82bb-712f704f2019/content)
- **Référentiel du projet :** 0,35 /j ; plage [0,2 ; 0,5] /j ; littérature, preuve C. Source : R2 M5 — Henze (2000) ×1,72
- **Au minimum (0,075) :** poids final 521 g (+4,5 %) ; marge 2327. Avec carbone quotidien : poids final 676 g (+4 %) ; nitrate final 125 ; bicarbonate 126 kg ; marge 3012
- **Au maximum (0,225) :** poids final 490 g (−1,8 %) ; MES moyennes 294 ; marge 1970. Avec carbone quotidien : poids final 628 g (−3,5 %) ; nitrate final 213 ; bicarbonate 232 kg ; marge 2501
- **Place dans le code :** défini `biology.py:89` ; utilisé `biology.py:353`
- **À savoir :** Conforme à ASM3, bas pour ASM1.

#### `bio.b_EPS` ✅

- **À quoi il sert :** Dégradation des EPS (1/j).
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,12 et 0,17 par jour (deux études citées) (résumé de recherche seulement)
- **Référence :** [Boues activées en digestion, qui cite deux vitesses pour les EPS](https://www.sciencedirect.com/science/article/abs/pii/S0043135416302020) ; [Modèle de boues activées à forte charge](https://www.researchgate.net/publication/314516010_Mathematical_Modeling_of_Carbon_Removal_in_the_High-Rate_Activated_Sludge_System_Model_Presentation_and_Application)
- **Au minimum (0,075) :** poids final 501 g (+0,54 %). Avec carbone quotidien : poids final 642 g (−1,2 %) ; nitrate final 154
- **Au maximum (0,225) :** aucun effet visible. Avec carbone quotidien : poids final 655 g (+0,71 %) ; nitrate final 187
- **Place dans le code :** défini `biology.py:90` ; utilisé `biology.py:358`
- **À savoir :** Bien placé entre les deux valeurs publiées.

#### `bio.k_H` 🟡

- **À quoi il sert :** Hydrolyse de la matière organique particulaire XS (1/j).
- **Valeur dans l'app :** 5,2 ; plage de l'app : 2,6 à 7,8 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 3 /j (ASM1) ; boues d'écloserie 0,11–0,15 /j sans oxygène
- **Référence :** [Hydrolyse des boues d'écloserie (anaérobie)](https://www.researchgate.net/publication/348326367_Biomethane_Potential_of_Sludges_from_a_Brackish_Water_Fish_Hatchery)
- **Livre, thèses et article lus :** décomposition de l'aliment : amidon et protéines environ 0,8 /j ; granulés 0,27 /j avec oxygène, 0,07 sans. Mesure différente de l'hydrolyse seule (article 17)
- **Référentiel du projet :** 5,2 /j ; plage [3 ; 6] /j ; littérature, preuve C. Source : R2 M5 — Henze (2000) ×1,72 ; hydrolyse X_S
- **Au minimum (2,6) :** poids final 493 g (−1 %)
- **Au maximum (7,8) :** aucun effet visible
- **Place dans le code :** défini `biology.py:91` ; utilisé `biology.py:359`
- **À savoir :** Valeur ASM1 connue des manuels. 5,2 est plus rapide : floc nourri plus vite.

#### `bio.k_H_XF` 🟡

- **À quoi il sert :** Vitesse de dégradation de la partie fibreuse des fèces et de l'aliment perdu (1/j).
- **Valeur dans l'app :** 5,2 à 30 °C (4,3 à 23 °C ; 5,1 à 28 °C ; 4,9 à 32 °C) ; plage de l'app : 0,5 à 5,8 (littérature)
- **Plage publiée :** 0,35 à 3,74 /j à 20 °C pour la cellulose avec oxygène, soit **0,5 à 5,8** à 30 °C (conversion faite ici avec la courbe de température de l'app)
- **Référence :** [Elbahrawi 2021, thèse, cellulose et boues activées](https://uwo.scholaris.ca/server/api/core/bitstreams/c661282f-b93c-4eb1-8fd5-23465ffca3ff/content) ; [Ahmed 2020, thèse, dégradation de la cellulose](https://uwo.scholaris.ca/server/api/core/bitstreams/31b5fd4e-d490-4d7e-8e5f-1e6ef2f39344/content) ; [Kim et al. 2022, cellulose des eaux usées](https://pubmed.ncbi.nlm.nih.gov/34461471/) (résumé seulement)
- **Livre, thèses et article lus :** même formule que l'app (Contois, K_X = 1), à 20 °C : cellulose 0,35 à 0,70 quand il y en a peu, 3,0 quand il y en a beaucoup ; boues riches en papier 0,6 à 1,0 (thèse 30). 3,74 ± 0,33, température d'essai à confirmer (thèse 31). Sans oxygène et avec une autre formule : 0,11 à 0,15 (article 27), donc pas comparable
- **Au minimum (1) :** poids final 476 g (−4,6 %) ; FCR 1,21 ; nitrate final 565 ; MES moyennes 371 ; eau 51,6 m³ ; marge 1801
- **Au maximum (10) :** aucun effet visible
- **Place dans le code :** défini `biology.py:92` ; utilisé `biology.py:361`
- **À savoir :** classé à tort « hors plage » dans une version précédente : la comparaison se faisait avec une mesure sans oxygène. 5,2 est dans le haut de la plage ; plusieurs mesures sont entre 0,5 et 1,8. Ces études portent sur la cellulose, pas sur des fèces de tilapia : la valeur est à caler sur des MES pesées.

#### `bio.K_X` ✅

- **À quoi il sert :** Saturation de l'hydrolyse.
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1 dans ASM3 (20 °C) ; 0,03 dans ASM1
- **Référentiel du projet :** 1 g COD/g COD ; plage [0,8 ; 1,2] g COD/g COD ; littérature, preuve C. Source : R2 M5 — ASM3, demi-saturation hydrolyse
- **Au minimum (0,5) :** aucun effet visible
- **Au maximum (1,5) :** aucun effet visible
- **Référence :** [Ahmed 2020, thèse, qui cite ASM3](https://uwo.scholaris.ca/server/api/core/bitstreams/31b5fd4e-d490-4d7e-8e5f-1e6ef2f39344/content) ; [Elbahrawi 2021, thèse, qui utilise 1 pour la cellulose](https://uwo.scholaris.ca/server/api/core/bitstreams/c661282f-b93c-4eb1-8fd5-23465ffca3ff/content)
- **Place dans le code :** défini `biology.py:93` ; utilisé `biology.py:359`, `361`
- **À savoir :** 1 est la valeur d'ASM3, confirmée par les deux thèses.

#### `bio.q_den` 🟡

- **À quoi il sert :** Vitesse de dénitrification dans l'eau.
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,5 à 2,1 mg N/g de matière volatile par heure avec des eaux usées, soit 0,008 à 0,035 g N/g DCO par jour ; 2,5 à 25 avec du méthanol, soit 0,04 à 0,42 (conversions faites ici) (résumé de recherche seulement)
- **Référence :** [Bilan N, P, C du tilapia en biofloc (2025)](https://doi.org/10.3390/su17135670) ; [Vitesses de dénitrification, boues activées, Water SA](https://www.scielo.org.za/pdf/wsa/v35n1/a13v35n1.pdf)
- **Référentiel du projet :** 0,1 /j ; plage [0,05 ; 0,15] /j ; littérature, preuve D. Source : R2 M5 — denitrification anoxique (V5,2)
- **Au minimum (0,05) :** aucun effet visible
- **Au maximum (0,15) :** aucun effet visible
- **Place dans le code :** défini `biology.py:94` ; utilisé `biology.py:365`
- **À savoir :** 0,1 correspond à une eau riche en carbone facile. Aucune vitesse trouvée pour le biofloc.

#### `bio.K_NO3` 🟡

- **À quoi il sert :** Affinité pour le NO3 en dénitrification (mg N/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 et 0,5 : valeurs connues des modèles ASM
- **Référentiel du projet :** 0,5 g N/m3 ; plage [0,3 ; 1] g N/m3 ; littérature, preuve D. Source : R2 M5 — demi-saturation NO3 denitrification
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `biology.py:95` ; utilisé `biology.py:365`
- **À savoir :** Valeurs des manuels, non retrouvées dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.K_O2_den` 🟡

- **À quoi il sert :** Inhibition de la dénitrification par l'O2 (mg/L).
- **Valeur dans l'app :** 0,2 ; plage de l'app : 0,1 à 0,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 et 0,5 : valeurs connues des modèles ASM
- **Référentiel du projet :** 0,2 g O2/m3 ; plage [0,1 ; 0,3] g O2/m3 ; littérature, preuve D. Source : R2 M5 — inhibition par O2 de la denitrification
- **Au minimum (0,1) :** aucun effet visible
- **Au maximum (0,3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:96` ; utilisé `biology.py:365`
- **À savoir :** Valeurs des manuels, non retrouvées dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.k_urea` ⬜

- **À quoi il sert :** Hydrolyse de l'urée en TAN (1/j).
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 1 /j ; plage [0,5 ; 5] /j ; hypothèse, preuve D. Source : aucune — hydrolyse rapide de l'urée (hypothèse L0)
- **Au minimum (0,5) :** aucun effet visible
- **Au maximum (1,5) :** aucun effet visible
- **Place dans le code :** défini `biology.py:97` ; utilisé `biology.py:364`
- **À savoir :** Vitesse mesurée : 5,5 à 80,8 nmol/L par heure, sans la concentration : on ne peut pas en tirer une valeur par jour. [Urée dans un étang d’eau douce très riche](https://int-res.com/abstracts/ame/v13/n3/p303-311) (résumé de recherche seulement)

#### `bio.f_XI` ✅

- **À quoi il sert :** Part inerte de la biomasse morte.
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,08 (ASM1) à 0,20 (ASM3)
- **Référence :** [Koch et al. 2000, calage d'ASM3 (Suisse)](https://ethz.ch/content/dam/ethz/special-interest/baug/ifu/water-management-dam/documents/education/Lectures/UWM3/koch_et_al_2000.pdf)
- **Référentiel du projet :** 0,2 fraction COD ; plage [0,15 ; 0,25] fraction COD ; littérature, preuve C. Source : R2 M5 (ASM3, fraction inerte de lyse) — part de X_H lysée vers X_I ; doit rester égale à f_XI de nitrification_l0
- **Au minimum (0,05) :** poids final 501 g (+0,53 %) ; MES moyennes 205. Avec carbone quotidien : poids final 655 g (+0,73 %) ; nitrate final 194 ; bicarbonate 218 kg
- **Au maximum (0,15) :** MES moyennes 274. Avec carbone quotidien : poids final 646 g (−0,6 %) ; nitrate final 157 ; bicarbonate 171 kg
- **Place dans le code :** défini `biology.py:98` ; utilisé `biology.py:355`, `356`, `357`, `384` et 5 autres lignes

#### `bio.f_lysis_XS` 🟡

- **À quoi il sert :** Part de la biomasse morte qui redevient substrat.
- **Valeur dans l'app :** 0,7 ; plage de l'app : 0,35 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,92 (ASM1 : 8 % de la biomasse morte devient inerte) (résumé de recherche seulement)
- **Référence :** [ASM1, valeurs par défaut (WaterTAP)](https://watertap.readthedocs.io/en/0.6.0/technical_reference/property_models/ASM1.html)
- **Référentiel du projet :** 0 ; plage [0 ; 1] ; hypothèse, preuve A. Source : fraction de la lyse algale non inerte routée vers X_S (ASM3)
- **Au minimum (0,35) :** MES moyennes 267. Avec carbone quotidien : poids final 645 g (−0,84 %) ; nitrate final 215 ; bicarbonate 236 kg
- **Au maximum (1) :** poids final 507 g (+1,7 %). Avec carbone quotidien : poids final 654 g (+0,62 %) ; nitrate final 139 ; bicarbonate 149 kg
- **Place dans le code :** défini `biology.py:99` ; utilisé `biology.py:355`, `356`, `384`, `385` et 4 autres lignes
- **À savoir :** L'app met une part inerte à part (`f_XI`), puis 0,7 du reste : plus bas que ASM1.

#### `bio.ramp_o2_dmin` ⚙️

- **À quoi il sert :** O2 sous lequel l'oxydation ralentit (mg/L).
- **Valeur dans l'app :** 0,01 ; plage de l'app : 0,005 à 0,015 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** réglage du calcul (arrêt en douceur près de zéro O₂) : aucune référence scientifique nécessaire
- **Au minimum (0,005) :** aucun effet visible
- **Au maximum (0,015) :** aucun effet visible
- **Place dans le code :** défini `biology.py:147` ; utilisé `biology.py:354`

#### `bio.conv_COD_VSS` 📐

- **À quoi il sert :** Conversion de la DCO en matière organique sèche (g/g).
- **Valeur dans l'app :** 0,704225 ; plage de l'app : 0,3521 à 1,056 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1/1,42 g/g : biomasse C₅H₇O₂N
- **Référentiel du projet :** 0,7042 g MS/g COD ; plage [0,65 ; 0,75] g MS/g COD ; littérature, preuve C. Source : matière volatile 1/1,42 (Ash=0) ; cendres explicites dans water.x_min — utilisé seulement si xmin_on=1
- **Au minimum (0,3521) :** poids final 510 g (+2,4 %) ; MES moyennes 207
- **Au maximum (1,056) :** poids final 494 g (−0,97 %) ; MES moyennes 301
- **Place dans le code :** défini `biology.py:150` ; utilisé `biology.py:332`, `engine.py:378`, `385`, `420` et 7 autres lignes
- **À savoir :** Valeur classique du traitement des eaux.

#### `bio.conv_COD_MS` ✅

- **À quoi il sert :** Conversion DCO → matière sèche.
- **Valeur dans l'app :** 0,873 ; plage de l'app : 0,4365 à 1,31 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,42 à 1,48 g DCO par g de matière volatile (résumé de recherche seulement)
- **Référence :** [DCO par gramme de matière volatile, boues activées](https://open.uct.ac.za/items/c7d52357-6969-4c3f-bb65-fc3e7f4f2016)
- **Référentiel du projet :** 0,873 g MS/g COD ; plage [0,85 ; 0,9] g MS/g COD ; littérature, preuve C. Source : R2 M5 : 1/[1,42(1-Ash_floc)] — conversion COD -> TSS pour alpha_tss_k
- **Au minimum (0,4365) :** aucun effet visible
- **Au maximum (1,31) :** aucun effet visible
- **Place dans le code :** défini `biology.py:151` ; utilisé `biology.py:332`, `engine.py:379`, `386`, `420` et 7 autres lignes
- **À savoir :** 0,873 = 1/1,42 divisé par 0,81 : cela suppose 19 % de cendres dans le floc. Sert seulement si xmin_on = off.

#### `bio.xmin_on` ⚙️

- **À quoi il sert :** Compter la matière minérale dans les MES.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve B. Source : commutateur TSS VSS+X_min (ADR-0039)
- **Si on le met sur off :** valeur refusée par l'app (xmin_on incohérent entre BioParams (0.0) et FishParams (True)
- **Place dans le code :** défini `biology.py:152` ; utilisé `biology.py:332`, `engine.py:379`, `386`, `389` et 9 autres lignes

### 3.4 Bactéries nitrifiantes

Elles changent l'ammoniac en nitrite, puis en nitrate.

#### `bio.k_probiotic_nit` 🟡

- **À quoi il sert :** Accélération des bactéries nitrifiantes par facteur 10 de probiotique.
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (0,05) :** aucun effet visible
- **Au maximum (0,15) :** aucun effet visible
- **Place dans le code :** défini `biology.py:77` ; utilisé `biology.py:345`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée. Vingt-six essais sur tilapia reçus le 30 décembre 2026 ; voir `CATALOGUE_ETUDES_PROBIOTIQUES.md` : S011 est le seul essai qui ensemence un biofiltre de RAS avec un consortium de *Bacillus* et mesure la nitrification. Il **ne trouve aucune différence** sur TAN, NH₃, NO₂ et NO₃ ; seules l'alcalinité, le pH et les solides dissous changent, et les écarts de croissance restent des tendances (p entre 0,067 et 0,073). Un travail cité par S011 obtient en revanche moins de nitrite avec *Nitrosomonas* et *Nitrobacter*, à 1,5 mg/L : l'effet, s'il existe, viendrait de souches nitrifiantes, pas de *Bacillus*.

#### `bio.mu_max_AOB` ✅

- **À quoi il sert :** Croissance maximale des bactéries qui changent l'ammoniac en nitrite, à 20 °C (1/j).
- **Valeur dans l'app :** 0,85 ; plage de l'app : 0,64 à 1,06 (étude de sensibilité)
- **Plage publiée :** 0,2 à 1,0 (ASM1) ; 0,57 ; 0,24 à 2,1 selon les études
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters) ; [Facteurs de croissance des AOB et NOB](https://pubmed.ncbi.nlm.nih.gov/21345481/)
- **Référentiel du projet :** 0,85 1/d ; plage [0,6 ; 1,1] 1/d ; littérature, preuve B. Source : R2 tableau M5 — Henze (2000) via R2
- **Au minimum (0,64) :** aucun effet visible
- **Au maximum (1,06) :** aucun effet visible
- **Place dans le code :** défini `biology.py:101` ; utilisé `biology.py:376`

#### `bio.K_NH4_AOB` ✅

- **À quoi il sert :** Affinité des AOB pour le TAN (mg N/L).
- **Valeur dans l'app :** 0,7 ; plage de l'app : 0,35 à 1,05 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,75 à 1,0 (ASM1) ; 9,1 en granules
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters) ; [Cinétique AOB/NOB en granules (2009)](https://link.springer.com/article/10.1007/s00253-009-2011-y)
- **Référentiel du projet :** 0,7 g N/m3 ; plage [0,4 ; 1,2] g N/m3 ; littérature, preuve B. Source : R2 tableau M5 — Hargreaves (2006) via R2
- **Au minimum (0,35) :** aucun effet visible
- **Au maximum (1,05) :** aucun effet visible
- **Place dans le code :** défini `biology.py:102` ; utilisé `biology.py:377`

#### `bio.K_O2_AOB` ✅

- **À quoi il sert :** Affinité des AOB pour l'O2 (mg/L).
- **Valeur dans l'app :** 0,9 ; plage de l'app : 0,45 à 1,35 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,4 à 2
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters)
- **Référentiel du projet :** 0,9 g O2/m3 ; plage [0,5 ; 1,5] g O2/m3 ; littérature, preuve B. Source : R2 tableau M5 — Ebeling (2006) via R2
- **Au minimum (0,45) :** aucun effet visible
- **Au maximum (1,35) :** aucun effet visible
- **Place dans le code :** défini `biology.py:103` ; utilisé `biology.py:377`

#### `bio.Y_AOB` 🟡

- **À quoi il sert :** Rendement des AOB.
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,21 (granules) ; 0,24 pour les deux étapes
- **Référence :** [Cinétique AOB/NOB en granules (2009)](https://link.springer.com/article/10.1007/s00253-009-2011-y) ; [Koch et al. 2000, calage d'ASM3 (Suisse)](https://ethz.ch/content/dam/ethz/special-interest/baug/ifu/water-management-dam/documents/education/Lectures/UWM3/koch_et_al_2000.pdf)
- **Référentiel du projet :** 0,15 g COD/g N ; plage [0,1 ; 0,2] g COD/g N ; littérature, preuve C. Source : R2 tableau M5 — Henze (2000) via R2 ; sert seulement à dériver r_max en L0
- **Au minimum (0,075) :** aucun effet visible
- **Au maximum (0,225) :** aucun effet visible
- **Place dans le code :** défini `biology.py:104` ; utilisé `biology.py:223`

#### `bio.b_AOB` 🟡

- **À quoi il sert :** Mortalité des AOB (1/j).
- **Valeur dans l'app :** 0,08 ; plage de l'app : 0,04 à 0,12 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,05 à 0,15 (ASM3) ; 0,22 à 0,28 mesuré en aérobie
- **Référence :** [Thèse, Université technique d'Istanbul (valeurs ASM3)](https://polen.itu.edu.tr/server/api/core/bitstreams/6756361b-04f7-4bab-82bb-712f704f2019/content) ; [Mortalité AOB/NOB selon l'aération](https://www.researchgate.net/publication/287348351_Role_of_solids_retention_time_and_alternating_aerobic-anoxic_conditions_in_the_selection_of_nitrifying_biomass_in_activated_sludge_systems)
- **Référentiel du projet :** 0,08 1/d ; plage [0,04 ; 0,12] 1/d ; littérature, preuve B. Source : R2 tableau M5 — Henze (2000) via R2 ; lyse minéralisée (pas de X_I en L0)
- **Au minimum (0,04) :** aucun effet visible
- **Au maximum (0,12) :** aucun effet visible
- **Place dans le code :** défini `biology.py:105` ; utilisé `biology.py:383`

#### `bio.mu_max_NOB` ✅

- **À quoi il sert :** Croissance maximale des bactéries nitratantes NOB (1/j).
- **Valeur dans l'app :** 0,75 ; plage de l'app : 0,375 à 1,125 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,18 à 2,6 /j selon les études
- **Référence :** [Facteurs de croissance des AOB et NOB](https://pubmed.ncbi.nlm.nih.gov/21345481/)
- **Référentiel du projet :** 0,75 1/d ; plage [0,5 ; 0,95] 1/d ; littérature, preuve B. Source : R2 tableau M5 — Henze (2000) via R2
- **Au minimum (0,375) :** nitrite max 0,281
- **Au maximum (1,125) :** aucun effet visible
- **Place dans le code :** défini `biology.py:106` ; utilisé `biology.py:379`

#### `bio.K_NO2_NOB` 🟡

- **À quoi il sert :** Affinité des NOB pour le NO2 (mg N/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 4,85 en granules
- **Référence :** [Cinétique AOB/NOB en granules (2009)](https://link.springer.com/article/10.1007/s00253-009-2011-y)
- **Livre, thèses et article lus :** 1,3 mg N/L à 20 °C et 2,7 à 25 °C : plus haut que l'app (article 17)
- **Référentiel du projet :** 0,5 g N/m3 ; plage [0,25 ; 0,9] g N/m3 ; littérature, preuve B. Source : R2 tableau M5 — Hargreaves (2006) via R2
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** nitrite max 0,173
- **Place dans le code :** défini `biology.py:107` ; utilisé `biology.py:380`
- **À savoir :** En granules la diffusion freine : valeur publiée trop haute pour un floc libre.

#### `bio.K_O2_NOB` ✅

- **À quoi il sert :** Affinité des NOB pour l'O2 (mg/L).
- **Valeur dans l'app :** 1,2 ; plage de l'app : 0,6 à 1,8 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,4 à 2
- **Référence :** [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters)
- **Référentiel du projet :** 1,2 g O2/m3 ; plage [0,8 ; 2] g O2/m3 ; littérature, preuve B. Source : R2 tableau M5 — Henze (2000) via R2
- **Au minimum (0,6) :** aucun effet visible
- **Au maximum (1,8) :** aucun effet visible
- **Place dans le code :** défini `biology.py:108` ; utilisé `biology.py:380`

#### `bio.Y_NOB` ✅

- **À quoi il sert :** Rendement des NOB.
- **Valeur dans l'app :** 0,06 ; plage de l'app : 0,03 à 0,09 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,05
- **Référence :** [Cinétique AOB/NOB en granules (2009)](https://link.springer.com/article/10.1007/s00253-009-2011-y)
- **Référentiel du projet :** 0,06 g COD/g N ; plage [0,04 ; 0,09] g COD/g N ; littérature, preuve C. Source : R2 tableau M5 — Henze (2000) via R2 ; sert seulement à dériver r_max en L0
- **Au minimum (0,03) :** aucun effet visible
- **Au maximum (0,09) :** aucun effet visible
- **Place dans le code :** défini `biology.py:109` ; utilisé `biology.py:228`

#### `bio.b_NOB` 🟡

- **À quoi il sert :** Mortalité des NOB (1/j).
- **Valeur dans l'app :** 0,07 ; plage de l'app : 0,035 à 0,105 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,05 à 0,15 (ASM3) ; 0,22 à 0,28 mesuré en aérobie
- **Référence :** [Thèse, Université technique d'Istanbul (valeurs ASM3)](https://polen.itu.edu.tr/server/api/core/bitstreams/6756361b-04f7-4bab-82bb-712f704f2019/content) ; [Mortalité AOB/NOB selon l'aération](https://www.researchgate.net/publication/287348351_Role_of_solids_retention_time_and_alternating_aerobic-anoxic_conditions_in_the_selection_of_nitrifying_biomass_in_activated_sludge_systems)
- **Référentiel du projet :** 0,07 1/d ; plage [0,03 ; 0,1] 1/d ; littérature, preuve B. Source : R2 tableau M5 — Henze (2000) via R2 ; lyse minéralisée (pas de X_I en L0)
- **Au minimum (0,035) :** aucun effet visible
- **Au maximum (0,105) :** nitrite max 0,188
- **Place dans le code :** défini `biology.py:110` ; utilisé `biology.py:387`

#### `bio.K_ALK` 🟡

- **À quoi il sert :** Besoin d'alcalinité de la nitrification (meq/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 pour les bactéries du floc ; 0,5 connu pour les nitrifiantes
- **Référence :** [Thèse, Université technique d'Istanbul (valeurs ASM3)](https://polen.itu.edu.tr/server/api/core/bitstreams/6756361b-04f7-4bab-82bb-712f704f2019/content)
- **Référentiel du projet :** 0,5 eq/m3 ; plage [0,3 ; 0,8] eq/m3 ; littérature, preuve B. Source : R2 tableau M5 (K_ALK = 25 g CaCO3/m³ = 0,5 éq/m³) — Timmons & Ebeling (2010) ; stoppe la nitrification quand l'alcalinité s'épuise
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `biology.py:111` ; utilisé `biology.py:377`
- **À savoir :** La valeur 0,5 vient des manuels, non retrouvée dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.K_PO4_nit` 🟡

- **À quoi il sert :** Affinité des nitrifiantes pour le PO4 (mg P/L).
- **Valeur dans l'app :** 0,01 ; plage de l'app : 0,005 à 0,015 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,01 : valeur connue des modèles ASM
- **Référentiel du projet :** 0,01 g P/m3 ; plage [0 ; 0,5] g P/m3 ; littérature, preuve A. Source : Henze et al. (1999) ASM2d — demi-saturation orthophosphates des autotrophes nitrifiants (IWA STR n°9) — co-limitation Monod PO4/(K_PO4_nit+PO4) sur AOB et NOB ; 0 = désactivée
- **Au minimum (0,005) :** aucun effet visible
- **Au maximum (0,015) :** aucun effet visible
- **Place dans le code :** défini `biology.py:112` ; utilisé `biology.py:378`, `381`
- **À savoir :** Valeur des manuels, non retrouvée dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `bio.theta_nit` ✅

- **À quoi il sert :** Correction de la nitrification AOB avec la température.
- **Valeur dans l'app :** 1,08
- **Plage publiée :** 1,079 (RAS, 6–30 °C) ; 1,062 (20–35 °C) ; jusqu'à 1,10
- **Référence :** [Température et nitrification en RAS (DTU)](https://orbit.dtu.dk/en/publications/impact-of-temperature-on-ammonium-and-nitrite-removal-rates-in-ra/) ; [Température et ammoniac libre sur la nitrification](https://www.sciencedirect.com/science/article/abs/pii/S1359511307003054)
- **Référentiel du projet (`theta_aob`) :** 1,08 ; hypothèse, preuve C. Source : coefficient d'Arrhenius nitrification usuel
- **Au minimum (1,062) :** aucun effet visible
- **Au maximum (1,1) :** aucun effet visible
- **Place dans le code :** défini `biology.py:113` ; utilisé `biology.py:369`

#### `bio.theta_nit_NOB` ✅

- **À quoi il sert :** Correction de la nitrification NOB avec la température.
- **Valeur dans l'app :** 1,06
- **Plage publiée :** 1,054 (RAS) ; jusqu'à 1,098
- **Référence :** [Température et nitrification en RAS (DTU)](https://orbit.dtu.dk/en/publications/impact-of-temperature-on-ammonium-and-nitrite-removal-rates-in-ra/)
- **Référentiel du projet (`theta_nob`) :** 1,08 ; hypothèse, preuve C. Source : coefficient d'Arrhenius nitrification usuel
- **Au minimum (1,05) :** aucun effet visible
- **Au maximum (1,1) :** aucun effet visible
- **Place dans le code :** défini `biology.py:114` ; utilisé `biology.py:370`

#### `bio.T_ref_nit` 📐

- **À quoi il sert :** Température de référence de la nitrification (°C).
- **Valeur dans l'app :** 20 ; plage de l'app : 15 à 25 (exploratoire ±5 °C (non validée))
- **Plage publiée :** 20 °C : convention
- **Référentiel du projet (`T_ref_C`) :** 20 °C ; hypothèse, preuve C. Source : référence de la loi d'Arrhenius θ^(T−T_ref)
- **Au minimum (15) :** aucun effet visible
- **Au maximum (25) :** aucun effet visible
- **Place dans le code :** défini `biology.py:115` ; utilisé `biology.py:369`, `370`

#### `bio.T_opt_nit_hi` 🟡

- **À quoi il sert :** Température au-delà de laquelle la nitrification freine (°C).
- **Valeur dans l'app :** 34 ; plage de l'app : 29 à 39 (exploratoire ±5 °C (non validée))
- **Plage publiée :** meilleure nitrification entre 30 et 38 °C selon les sources (résumé de recherche seulement)
- **Référence :** résumés de recherche sur la nitrification en eau chaude ; aucune page précise n'a pu être vérifiée, donc aucun lien n'est donné ici
- **Au minimum (29) :** aucun effet visible
- **Au maximum (39) :** aucun effet visible
- **Place dans le code :** défini `biology.py:116` ; utilisé `biology.py:181`, `182`, `371`, `372`
- **À savoir :** Pages exactes à confirmer, donc pas de lien.

#### `bio.T_max_nit` 🟡

- **À quoi il sert :** Température qui arrête la nitrification (°C).
- **Valeur dans l'app :** 42 ; plage de l'app : 37 à 47 (exploratoire ±5 °C (non validée))
- **Plage publiée :** nitrification très lente au-dessus de 40 °C et sous 5 °C (résumé de recherche seulement)
- **Référence :** [Bactéries nitrifiantes, pH et température (synthèse)](https://taylorandfrancis.com/knowledge/Engineering_and_technology/Biomedical_engineering/Nitrifying_bacteria)
- **Au minimum (37) :** aucun effet visible
- **Au maximum (47) :** aucun effet visible
- **Place dans le code :** défini `biology.py:117` ; utilisé `biology.py:181`, `182`, `372`
- **À savoir :** 42 °C est cohérent. Hors de la plage de travail, 23 à 32 °C.

#### `bio.K_I_FA_AOB` ✅

- **À quoi il sert :** Inhibition des AOB par l'ammoniac libre.
- **Valeur dans l'app :** 35 ; plage de l'app : 17,5 à 52,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 10 à 150 mg/L
- **Référence :** [Anthonisen et al. 1976](https://pubmed.ncbi.nlm.nih.gov/948105/)
- **Référentiel du projet :** 35 g N/m3 ; plage [10 ; 150] g N/m3 ; littérature, preuve B. Source : R2 tableau M5 (Anthonisen 1976) — inhibition NH3 libre sur AOB
- **Au minimum (17,5) :** aucun effet visible
- **Au maximum (52,5) :** aucun effet visible
- **Place dans le code :** défini `biology.py:118` ; utilisé `biology.py:376`

#### `bio.K_I_FA_NOB` ✅

- **À quoi il sert :** Inhibition des NOB par l'ammoniac libre.
- **Valeur dans l'app :** 0,35 ; plage de l'app : 0,175 à 0,525 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 à 1,0 mg/L
- **Référence :** [Anthonisen et al. 1976](https://pubmed.ncbi.nlm.nih.gov/948105/)
- **Référentiel du projet :** 0,35 g N/m3 ; plage [0,1 ; 1] g N/m3 ; littérature, preuve B. Source : R2 tableau M5 (Anthonisen 1976) — inhibition NH3 libre sur NOB
- **Au minimum (0,175) :** aucun effet visible
- **Au maximum (0,525) :** aucun effet visible
- **Place dans le code :** défini `biology.py:119` ; utilisé `biology.py:379`

#### `bio.K_I_FNA` ✅

- **À quoi il sert :** Inhibition par l'acide nitreux libre.
- **Valeur dans l'app :** 0,03 ; plage de l'app : 0,015 à 0,045 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** bactéries à nitrite : effet dès 0,02 mg/L, arrêt entre 0,023 et 0,24 mg/L ; Anthonisen 1976 : 0,22 à 2,8 mg/L (toute la nitrification) (résumé de recherche seulement)
- **Référence :** [Anthonisen et al. 1976](https://pubmed.ncbi.nlm.nih.gov/948105/) ; [Acide nitreux libre et bactéries à nitrite, étude de 2019 qui cite Vadivelu](https://wsws.ijournals.cn/wswxtbcn/article/pdf/tb19081927)
- **Référentiel du projet :** 0,03 g N/m3 ; plage [0,015 ; 0,06] g N/m3 ; littérature, preuve B. Source : R2 tableau M5 (Anthonisen 1976) — inhibition HNO2 libre sur NOB
- **Au minimum (0,015) :** aucun effet visible
- **Au maximum (0,045) :** aucun effet visible
- **Essai à 0,22 :** aucun effet visible
- **Place dans le code :** défini `biology.py:120` ; utilisé `biology.py:379`
- **À savoir :** Classé à tort hors plage : 0,22 à 2,8 vaut pour toute la nitrification. Dans l'app, ce réglage ne freine que les bactéries à nitrite, plus fragiles : 0,03 convient.

#### `bio.pH_lo_nit` 🟡

- **À quoi il sert :** PH sous lequel la nitrification ralentit.
- **Valeur dans l'app :** 6,5 ; plage de l'app : 6 à 7 (exploratoire ±0,5 pH (non validée))
- **Plage publiée :** meilleure activité de 7,8 à 8,9, ou de 7 à 8 selon les sources (résumé de recherche seulement)
- **Référence :** [Bactéries nitrifiantes, pH et température (synthèse)](https://taylorandfrancis.com/knowledge/Engineering_and_technology/Biomedical_engineering/Nitrifying_bacteria)
- **Référentiel du projet :** 6,5 ; plage [5,5 ; 7,5] ; littérature, preuve B. Source : R2 §5,4 — inhibition acide de la nitrification (demi-inhibition) — pH de demi-inhibition acide ; optima publiés AOB 8,2±0,3 / NOB 7,9±0,4 (Park et al. 2007)
- **Au minimum (6) :** aucun effet visible
- **Au maximum (7) :** aucun effet visible
- **Place dans le code :** défini `biology.py:121` ; utilisé `biology.py:188`, `189`, `375`
- **À savoir :** Les sources donnent la zone favorable, pas le début du frein.

#### `bio.pH_hi_nit` 🟡

- **À quoi il sert :** PH au-dessus duquel la nitrification ralentit.
- **Valeur dans l'app :** 9 ; plage de l'app : 8,5 à 9,5 (exploratoire ±0,5 pH (non validée))
- **Plage publiée :** meilleure activité de 7,8 à 8,9, ou de 7 à 8 selon les sources (résumé de recherche seulement)
- **Référence :** [Bactéries nitrifiantes, pH et température (synthèse)](https://taylorandfrancis.com/knowledge/Engineering_and_technology/Biomedical_engineering/Nitrifying_bacteria)
- **Référentiel du projet :** 9 ; plage [8 ; 10] ; littérature, preuve B. Source : R2 §5,4 — inhibition alcaline de la nitrification (demi-inhibition) — pH de demi-inhibition basique ; la cloche est normalisée à 1 au milieu (6,5+9,0)/2 = 7,75
- **Au minimum (8,5) :** aucun effet visible
- **Au maximum (9,5) :** aucun effet visible
- **Place dans le code :** défini `biology.py:122` ; utilisé `biology.py:188`, `189`, `375`
- **À savoir :** Les sources donnent la zone favorable, pas le début du frein.

#### `bio.n_hill_fa` ⬜

- **À quoi il sert :** Forme de l'inhibition par l'ammoniac libre.
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel consolidé :** 2 (exposant de l'éq. 5.6, Anthonisen 1976)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:148` ; utilisé `biology.py:376`

### 3.5 Algues et lumière

#### `bio.mu_max_ALG` ✅

- **À quoi il sert :** Croissance maximale des algues à 20 °C (1/j).
- **Valeur dans l'app :** 1,5 ; plage de l'app : 0,75 à 2,25 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,0 à 2,0 /j ; 1,23 dans un modèle de rivière
- **Référence :** [Cornell, chapitre 12, modèles de qualité de l'eau](https://ecommons.cornell.edu/bitstream/handle/1813/2804/12_chapter12.pdf?sequence=9&isAllowed=y) ; [Modèle de la rivière Aroostook, Maine DEP 2004](https://www.maine.gov/dep/water/monitoring/rivers_and_streams/modelinganddatareports/aroostook/Aroostook%20River%202004%20Modeling%20Report.pdf)
- **Livre, thèses et article lus :** 1,5 /j, de 1,0 à 2,0 (manuel 28)
- **Référentiel du projet :** 1,5 /j ; plage [1 ; 2,5] /j ; littérature, preuve C. Source : R2 M5-BIS — croissance max microalgues ; non calibré
- **Au minimum (0,75) :** poids final 491 g (−1,6 %)
- **Au maximum (2,25) :** poids final 521 g (+4,5 %) ; MES moyennes 264 ; marge 2316
- **Place dans le code :** défini `biology.py:124` ; utilisé `biology.py:397`

#### `bio.K_N_ALG` ✅

- **À quoi il sert :** Affinité des algues pour l'azote (mg N/L).
- **Valeur dans l'app :** 0,02 (avant : 0,5)
- **Plage publiée :** 0,001 à 0,15 mg/L
- **Référence :** [Modèle de la rivière Aroostook, Maine DEP 2004](https://www.maine.gov/dep/water/monitoring/rivers_and_streams/modelinganddatareports/aroostook/Aroostook%20River%202004%20Modeling%20Report.pdf) ; [Calage de la croissance des algues, MDPI 2018](https://mdpi.com/2077-1312/6/4/137/htm)
- **Livre, thèses et article lus :** 0,01 à 0,02 mg N/L ; une autre source du manuel donne 50 à 200 µg NO₃/L, soit 0,01 à 0,045 mg N/L (manuel 28)
- **Référentiel du projet :** 0,5 g N/m3 ; plage [0,1 ; 2] g N/m3 ; littérature, preuve C. Source : R2 M5-BIS — demi-saturation N (TAN + NO3)
- **Au minimum (0,25) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Au maximum (0,75) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Place dans le code :** défini `biology.py:125` ; utilisé `biology.py:397`
- **À savoir :** Avant : 0,5.

#### `bio.K_CO2_ALG` ✅

- **À quoi il sert :** Affinité des algues pour le CO2.
- **Valeur dans l'app :** 0,03 (avant : 0,5)
- **Plage publiée :** 1 à 12,5 µmol/L de CO₂, soit 0,012 à 0,15 g C/m³ (conversion faite ici) ; Chlorella 2,5 et Scenedesmus 2,0 µmol/L (résumé de recherche seulement)
- **Référence :** [Ji et al. 2017, algues et CO₂, tableau 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5853874/table/T2)
- **Référentiel du projet :** 0,5 g C/m3 ; plage [0,2 ; 1] g C/m3 ; littérature, preuve C. Source : R2 M5-BIS — CO2 libre (spéciation Alk+DIC), pas le DIC total
- **Au minimum (0,25) :** (mesuré avec l'ancien modèle) poids final 515 g (+3,4 %) ; marge 2251
- **Au maximum (0,75) :** (mesuré avec l'ancien modèle) poids final 494 g (−0,92 %)
- **Place dans le code :** défini `biology.py:126` ; utilisé `biology.py:397`
- **À savoir :** Avant : 0,5. Changé avec `bio.k_light_tss`.

#### `bio.K_I_ALG` ✅

- **À quoi il sert :** Lumière de saturation des algues.
- **Valeur dans l'app :** 100 ; plage de l'app : 50 à 150 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 125 W/m²
- **Référence :** [Calage de la croissance des algues, MDPI 2018](https://mdpi.com/2077-1312/6/4/137/htm)
- **Référentiel du projet :** 100 µmol/m2/s ; plage [50 ; 200] µmol/m2/s ; littérature, preuve C. Source : R2 M5-BIS — demi-saturation lumineuse
- **Au minimum (50) :** poids final 522 g (+4,7 %) ; MES moyennes 266 ; marge 2332
- **Au maximum (150) :** poids final 493 g (−1 %)
- **Place dans le code :** défini `biology.py:127` ; utilisé `biology.py:398`

#### `bio.K_PO4_alg` ✅

- **À quoi il sert :** Affinité des algues pour le PO4 (mg P/L).
- **Valeur dans l'app :** 0,02 ; plage de l'app : 0,01 à 0,03 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,001 à 0,05 mg/L
- **Référence :** [Modèle de la rivière Aroostook, Maine DEP 2004](https://www.maine.gov/dep/water/monitoring/rivers_and_streams/modelinganddatareports/aroostook/Aroostook%20River%202004%20Modeling%20Report.pdf) ; [Calage de la croissance des algues, MDPI 2018](https://mdpi.com/2077-1312/6/4/137/htm)
- **Livre, thèses et article lus :** 0,001 à 0,005 ou 0,02 à 0,07 mg P/L selon la source citée (manuel 28) : 0,02 est dans la plage
- **Référentiel du projet :** 0,02 g P/m3 ; plage [0 ; 0,5] g P/m3 ; littérature, preuve B. Source : R2 M5-BIS (Chapra 1997 / Eppley) — demi-saturation orthophosphates du phytoplancton/algues BFT — co-limitation Monod PO4/(K_PO4_alg+PO4) sur la photosynthèse algale (TAN et NO3) ; 0 = désactivée
- **Au minimum (0,01) :** aucun effet visible
- **Au maximum (0,03) :** aucun effet visible
- **Place dans le code :** défini `biology.py:128` ; utilisé `biology.py:399`

#### `bio.Q_10_ALG` ✅

- **À quoi il sert :** Effet de la température sur les algues (Q10).
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,88 (Eppley 1972 et Bissinger 2008) ; 2,08 (Goldman et Carpenter 1974) (résumé de recherche seulement)
- **Référence :** [Bissinger et al. 2008, température et croissance du phytoplancton](https://nora.nerc.ac.uk/id/eprint/5372/) ; [Eppley 1972, température et croissance du phytoplancton](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1972/704/eppley.pdf)
- **Référentiel du projet :** 2 ; plage [1,5 ; 2,5] ; littérature, preuve C. Source : R2 M5-BIS — Q10 algues, référence 20 °C
- **Au minimum (1) :** poids final 491 g (−1,4 %)
- **Au maximum (3) :** poids final 513 g (+3 %) ; marge 2246
- **Place dans le code :** défini `biology.py:129` ; utilisé `biology.py:398`
- **À savoir :** 2 est entre les deux valeurs. Mesures sur des algues de mer.

#### `bio.T_opt_alg_hi` 🟡

- **À quoi il sert :** Température au-delà de laquelle les algues freinent (°C).
- **Valeur dans l'app :** 35 ; plage de l'app : 30 à 40 (exploratoire ±5 °C (non validée))
- **Plage publiée :** meilleure température : 20 à 30 °C ; Chlorella vulgaris freinée au-dessus de 30 °C (résumé de recherche seulement)
- **Référence :** [Température, lumière et croissance des algues, revue](https://www.jlakes.org/config/hpkx/news_category/2016-03-22/1-s2.0-S1364032115004839-main.pdf) ; [Conditions de culture de Chlorella vulgaris](https://www.researchgate.net/publication/289881354_Effects_of_Culture_Conditions_on_Growth_and_Biochemical_Profile_of_Chlorella_Vulgaris)
- **Livre, thèses et article lus :** meilleure température : Chlorella 30 ± 4,8 °C, Scenedesmus 29,4 ± 3 °C ; C. vulgaris 28,9 °C, C. sorokiniana 36,7 °C (article 26). 35 °C est dans le haut de la plage
- **Au minimum (30) :** aucun effet visible
- **Au maximum (40) :** valeur refusée par l'app (T_max_alg (40.0) doit être > T_opt_alg_hi (40.0)
- **Place dans le code :** défini `biology.py:130` ; utilisé `biology.py:183`, `184`, `373`, `374`
- **À savoir :** L'app ne freine les algues qu'à partir de 35 °C : trop haut pour les espèces courantes, possible pour Chlorella sorokiniana, qui pousse encore vite à 40 °C.

#### `bio.T_max_alg` ✅

- **À quoi il sert :** Température qui arrête les algues (°C).
- **Valeur dans l'app :** 40 ; plage de l'app : 35 à 45 (exploratoire ±5 °C (non validée))
- **Plage publiée :** 26 à 42 °C selon l'espèce de Chlorella ; 38 à 42 °C pour C. sorokiniana ; 35 à 38 °C pour C. vulgaris (résumé de recherche seulement)
- **Référence :** [Limites hautes de température de 14 Chlorella](https://link.springer.com/article/10.1007/BF02418020) ; [Conditions de culture de Chlorella vulgaris](https://www.researchgate.net/publication/289881354_Effects_of_Culture_Conditions_on_Growth_and_Biochemical_Profile_of_Chlorella_Vulgaris) ; [Étude de cas Chlorella vulgaris, UPM](https://oa.upm.es/89116/1/10360326.pdf)
- **Livre, thèses et article lus :** arrêt de la croissance : Chlorella 41,2 ± 6,1 °C, Scenedesmus 42,1 ± 6,3 °C (article 26) : 40 °C est confirmé
- **Au minimum (35) :** valeur refusée par l'app (T_max_alg (35.0) doit être > T_opt_alg_hi (35.0)
- **Au maximum (45) :** aucun effet visible
- **Place dans le code :** défini `biology.py:131` ; utilisé `biology.py:183`, `184`, `374`
- **À savoir :** 40 °C convient aux algues qui supportent la chaleur.

#### `bio.b_ALG` ✅

- **À quoi il sert :** Mortalité des algues (1/j).
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0 à 0,25 /j (plus 0,05–0,5 de respiration)
- **Référence :** [Modèle de la rivière Aroostook, Maine DEP 2004](https://www.maine.gov/dep/water/monitoring/rivers_and_streams/modelinganddatareports/aroostook/Aroostook%20River%202004%20Modeling%20Report.pdf)
- **Référentiel du projet :** 0,1 /j ; plage [0,05 ; 0,2] /j ; littérature, preuve C. Source : R2 M5-BIS — lyse/minéralisation continue (jour et nuit)
- **Au minimum (0,05) :** poids final 510 g (+2,4 %) ; marge 2208
- **Au maximum (0,15) :** poids final 493 g (−1,1 %)
- **Place dans le code :** défini `biology.py:132` ; utilisé `biology.py:404`, `405`

#### `bio.k_light_bg` 🟡

- **À quoi il sert :** Atténuation de la lumière par l'eau claire (1/m).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 /m (modèle de rivière) (résumé de recherche seulement)
- **Référence :** [QUAL2K, étude de cas en Irak](https://ijce.uoanbar.edu.iq/ijce/article/download/169/169)
- **Référentiel du projet :** 0,5 1/m ; plage [0 ; 3] 1/m ; littérature, preuve B. Source : extinction lumineuse de fond d'une eau claire/colorée (Kirk 1994 ; Chapra 1997) — coefficient de base sans solides ; kd = k_bg + k_TSS·TSS
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `biology.py:133` ; utilisé `biology.py:395`
- **À savoir :** 0,5 est plus sombre. Aucun effet visible de 0,25 à 0,75.

#### `bio.k_light_tss` 🟡

- **À quoi il sert :** Atténuation de la lumière par les MES (m²/g).
- **Valeur dans l'app :** 0,174 (avant : 0,005)
- **Plage publiée :** matière organique morte : 0,008 à 0,174 m²/g (0,174 retenu) ; particules minérales : 0,019 à 0,137 ; Chlorella : environ 0,2 ; particules en mer : 0,05 à 1,5 (résumé de recherche seulement)
- **Référence :** [Atténuation de la lumière par les particules (mer)](https://www.vliz.be/imisdocs/publications/ocrd/229784.pdf) ; [Modèle de culture de Chlorella, lumière](https://arxiv.org/pdf/2108.10009) ; [QUAL2K, rivière Yellowstone, Montana DEQ 2013](https://deq.mt.gov/files/Water/WQPB/Standards/PDF/LowerYellowstoneModel2013/WQPBDMSTECH22FinalCombo.pdf)
- **Référentiel du projet :** 0,005 m2/g MS ; plage [0 ; 0,05] m2/g MS ; hypothèse, preuve C. Source : extinction spécifique des solides en suspension (Kirk 1994 ; Chapra 1997 ; Weiskerger et al. 2018)
- **Au minimum (0,0025) :** (mesuré avec l'ancien modèle) poids final 504 g (+1,1 %)
- **Au maximum (0,0075) :** (mesuré avec l'ancien modèle) poids final 495 g (−0,6 %)
- **Place dans le code :** défini `biology.py:134` ; utilisé `biology.py:395`
- **À savoir :** Avant : 0,005. Valeur de rivière, aucune mesure trouvée sur du biofloc. Changé avec `bio.K_CO2_ALG`.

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
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (0,06) :** aucun effet visible
- **Au maximum (0,18) :** aucun effet visible
- **Place dans le code :** défini `biology.py:74` ; utilisé `biology.py:342`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée. Vingt-six essais sur tilapia reçus le 30 décembre 2026 ; voir `CATALOGUE_ETUDES_PROBIOTIQUES.md` : en système réel, S020 (biofloc à forte densité) et S011 (RAS) ne montrent pas de gain de croissance, et S017 mesure une baisse de l'oxygène dissous dans les bacs traités. La forme `1 + k·log10(UFC/référence)` monte sans fin avec la dose ; **quatre essais à doses multiples sur cinq montrent au contraire un optimum puis une baisse** (S001 : meilleur à 0,2 g/kg, moins bon à 0,3 ; S006 : meilleur à 10⁹ UFC/kg, moins bon à 10¹⁰ et 10¹¹ ; S016 : effet à 10⁸, aucun à 10⁹ ; S003 : poids meilleur à 10⁶, conversion meilleure à 10⁵). Seul S013 monte encore à 10¹⁰.

#### `bio.probiotic_interval_d` 🟡

- **À quoi il sert :** Intervalle entre doses de probiotique (j) ; 0 = jamais.
- **Valeur dans l'app :** 0
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (3) :** poids final 518 g (+4 %) ; marge 2309
- **Au maximum (15) :** poids final 516 g (+3,5 %) ; marge 2282
- **Place dans le code :** défini `biology.py:78` ; utilisé `engine.py:518`, `732`, `738`, `739`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée.

#### `bio.probiotic_dose_cfu_ml` 🟡

- **À quoi il sert :** Dose de probiotique (UFC/mL).
- **Valeur dans l'app :** 100 millions ; plage de l'app : 50 millions à 150 millions (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (50 millions) :** aucun effet visible
- **Au maximum (150 millions) :** aucun effet visible
- **Place dans le code :** défini `biology.py:79` ; utilisé `engine.py:733`, `736`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée.

#### `bio.probiotic_half_life_d` 🟡

- **À quoi il sert :** Demi-vie du probiotique dans l'eau (j).
- **Valeur dans l'app :** 7 ; plage de l'app : 3,5 à 10,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (3,5) :** aucun effet visible
- **Au maximum (10,5) :** aucun effet visible
- **Place dans le code :** défini `biology.py:80` ; utilisé `engine.py:744`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée.

#### `bio.probiotic_full_cfu_ml` 🟡

- **À quoi il sert :** Dose de probiotique (UFC/mL) à laquelle son effet sur le poisson est complet.
- **Valeur dans l'app :** 100 millions ; plage de l'app : 50 millions à 150 millions (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,1 g/m³ (produit concentré) à 3 g/m³ tous les 3 jours
- **Référence :** [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33) ; [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, tilapia rouge en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (50 millions) :** aucun effet visible
- **Au maximum (150 millions) :** aucun effet visible
- **Place dans le code :** défini `biology.py:83` ; utilisé `engine.py:747`
- **À savoir :** Effet réel mais variable ; la durée de vie dans l'eau n'a pas été trouvée.

#### `bio.pH_cible` ⚙️

- **À quoi il sert :** PH sous lequel l'app dose du bicarbonate.
- **Valeur dans l'app :** 7,3 ; plage de l'app : 7 à 7,6 (étude de sensibilité)
- **Plage publiée :** 6 à 9 pour le tilapia
- **Référence :** [SRAC 282, tilapia en bacs](https://aquaculture.mgcafe.uky.edu/sites/aquaculture.ca.uky.edu/files/srac_282_tank_culture_of_tilapia.pdf)
- **Référentiel du projet :** 7,3 ; plage [6,5 ; 8,5] ; hypothèse, preuve C. Source : consigne pH du bassin biofloc
- **Au minimum (7) :** aucun effet visible
- **Au maximum (7,6) :** aucun effet visible
- **Place dans le code :** défini `biology.py:136` ; utilisé `biology.py:179`, `180`, `427`, `engine.py:363`

#### `bio.gain_alk_ph` ⚙️

- **À quoi il sert :** Intensité du dosage d'alcalinité.
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Référentiel du projet :** 2 eq/m3 ; plage [0,1 ; 20] eq/m3 ; hypothèse, preuve D. Source : gain proportionnel alcalinité par unité de pH
- **Au minimum (1) :** aucun effet visible
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `biology.py:137` ; utilisé `biology.py:427`
- **À savoir :** Réglage du doseur, pas une donnée biologique.

#### `bio.tau_dose` ⚙️

- **À quoi il sert :** Temps de réponse du dosage d'alcalinité (j).
- **Valeur dans l'app :** 0,0416667 ; plage de l'app : 0,02083 à 0,0625 (exploratoire ×0,5–×1,5 (non validée))
- **Référentiel du projet :** 0,0416667 j ; hypothèse, preuve C. Source : hypothèse : remplissage du déficit en ~1 h
- **Au minimum (0,02083) :** aucun effet visible
- **Au maximum (0,0625) :** aucun effet visible
- **Place dans le code :** défini `biology.py:138` ; utilisé `biology.py:427`
- **À savoir :** Réglage du doseur, pas une donnée biologique.

#### `bio.C_per_eq` 📐

- **À quoi il sert :** Carbone apporté par eq d'alcalinité (12 = NaHCO3).
- **Valeur dans l'app :** 12,011 ; plage de l'app : 6,005 à 18,02 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 12,011 g C par équivalent de NaHCO₃
- **Référentiel du projet :** 12,011 g C/eq ; hypothèse, preuve A. Source : stœchiométrie NaHCO₃ (1 mol C par équivalent)
- **Au minimum (6,005) :** aucun effet visible
- **Au maximum (18,02) :** aucun effet visible
- **Place dans le code :** défini `biology.py:139` ; utilisé `biology.py:179`, `264`, `engine.py:610`, `649` et 1 autre ligne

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
- **Place dans le code :** défini `biology.py:143` ; utilisé `biology.py:290`, `429`

#### `bio.carbon_source` ⚙️

- **À quoi il sert :** Source de carbone.
- **Valeur dans l'app :** molasses
- **Plage publiée :** carbone : mélasse 23–37,5 %, farine de blé 46 %, sons 43 %
- **Référence :** [Guide biofloc crevette, Virginia Tech](https://www.pubs.ext.vt.edu/AREC/arec-314-practical-guide-for-rearing-pacific-white-shrimp-penaeus-vannamei-in-biofloc-systems.html)
- **Articles lus :** la mélasse contient 22 %, 37,5 % ou 40 % de carbone selon l'article : lire l'analyse du produit ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 8](https://doi.org/10.1051/e3sconf/202451604003))
- **Livre, thèses et article lus :** mélasse à 40 % de carbone (17) et 53 % (18) ; amidon et farines environ 50 % (17) (article 17 ; article 18)
- **Place dans le code :** défini `biology.py:144` ; utilisé `biology.py:186`, `187`, `292`, `293` et 4 autres lignes

#### `bio.DO_min_carbone` 🟡

- **À quoi il sert :** O2 sous lequel le carbone est suspendu (mg/L).
- **Valeur dans l'app :** 2,5 ; plage de l'app : 1,25 à 3,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** ne jamais descendre sous 2 mg/L d’oxygène en biofloc (crevette) (résumé de recherche seulement)
- **Référence :** [Oxygène critique en biofloc, crevette](https://www.globalseafood.org/advocate/survival-of-pacific-white-shrimp-juveniles-after-exposure-to-critical-oxygen-levels-in-biofloc-culture/)
- **Référentiel du projet :** 0 g O2/m3 ; plage [0 ; 12] g O2/m3 ; hypothèse, preuve D. Source : conduite : pas de carbone sous hypoxie (0 = desactive)
- **Au minimum (1,25) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (3,75) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `biology.py:145` ; utilisé `biology.py:289`, `428`
- **À savoir :** 2,5 garde une petite marge. Aucune étude ne donne un seuil pour l'arrêt du carbone.

#### `bio.ramp_o2_carbone` ⚙️

- **À quoi il sert :** Progressivité de la reprise du carbone au-dessus de DO_min_carbone.
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** réglage du pilote : passage progressif, aucune référence scientifique nécessaire
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `biology.py:146` ; utilisé `biology.py:289`, `428`

### 3.7 Boues du fond, soufre et décanteur

#### `env.sedimentation_on` ⚙️

- **À quoi il sert :** Les particules tombent au fond et s'y décomposent.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve D. Source : commutateur 0=désactivé (bit-identique 2A-b), 1=sédimentation de water.x_s active
- **Si on le met sur off :** poids final 432 g (−13 %) ; FCR 1,27 ; nitrite max 0,192 ; nitrate final 386 ; MES moyennes 473 ; électricité 6,38 kWh/kg ; eau 117 m³ ; marge 1341
- **Place dans le code :** défini `env.py:17` ; utilisé `env.py:160`

#### `env.v_settle_m_d` 🟡

- **À quoi il sert :** Vitesse de chute nette des particules dans un bassin brassé (m/j).
- **Valeur dans l'app :** 0,25 ; plage de l'app : 0,125 à 0,375 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,10–0,11 cm/s, soit environ 95 m/j, en eau calme
- **Référence :** [Vitesse de chute des bioflocs](https://www.researchgate.net/publication/350445601_Settling_velocity_distribution_of_bioflocules_generated_with_different_carbon_sources_during_the_rearing_of_the_river_shrimp_Cryphiops_caementarius_with_biofloc_technology)
- **Référentiel du projet :** 0,5 m/j ; plage [0 ; 3] m/j ; littérature, preuve B. Source : Chapra (1997) / De Schryver et al. (2008) — vitesse nette de sédimentation des détritus organiques/flocs en bassin brassé (plage 0,1–3,0 m/j) — vitesse de chute effective de water.x_s vers le fond (water.x_sed) ; taux = (v_settle_
- **Au minimum (0,125) :** poids final 478 g (−4 %) ; MES moyennes 337 ; marge 1869
- **Au maximum (0,375) :** poids final 507 g (+1,7 %) ; MES moyennes 199
- **Place dans le code :** défini `env.py:18` ; utilisé `env.py:162`
- **À savoir :** Non comparable directement : 0,25 m/j est la chute nette dans un bassin brassé.

#### `env.r_settle_min` 🟡

- **À quoi il sert :** Décantation renforcée de la matière minérale.
- **Valeur dans l'app :** 1,5 ; plage de l'app : 0,75 à 2,25 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,10–0,11 cm/s, soit environ 95 m/j, en eau calme
- **Référence :** [Vitesse de chute des bioflocs](https://www.researchgate.net/publication/350445601_Settling_velocity_distribution_of_bioflocules_generated_with_different_carbon_sources_during_the_rearing_of_the_river_shrimp_Cryphiops_caementarius_with_biofloc_technology)
- **Référentiel du projet :** 1,5 ; plage [1 ; 5] ; hypothèse, preuve C. Source : rapport de vitesse des minéraux (densité ~2,5) aux flocs organiques
- **Au minimum (0,75) :** poids final 477 g (−4,3 %) ; MES moyennes 332 ; marge 1855
- **Au maximum (2,25) :** poids final 509 g (+2,1 %) ; MES moyennes 203 ; marge 2223
- **Place dans le code :** défini `env.py:19` ; utilisé `env.py:166`
- **À savoir :** Non comparable directement : 0,25 m/j est la chute nette dans un bassin brassé.

#### `env.beta_min` 🟡

- **À quoi il sert :** Effet de la part minérale sur la décantation.
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,10–0,11 cm/s, soit environ 95 m/j, en eau calme
- **Référence :** [Vitesse de chute des bioflocs](https://www.researchgate.net/publication/350445601_Settling_velocity_distribution_of_bioflocules_generated_with_different_carbon_sources_during_the_rearing_of_the_river_shrimp_Cryphiops_caementarius_with_biofloc_technology)
- **Référentiel du projet :** 0,5 ; plage [0 ; 5] ; hypothèse, preuve C. Source : accélération de la chute par la charge minérale (densité)
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:20` ; utilisé `env.py:161`
- **À savoir :** Non comparable directement : 0,25 m/j est la chute nette dans un bassin brassé.

#### `env.k_sed_min` 🟡

- **À quoi il sert :** Minéralisation aérobie du sédiment (1/j).
- **Valeur dans l'app :** 0,05 ; plage de l'app : 0,025 à 0,075 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** demande du fond 2,4 à 7,2 g O₂/m²/j ; maximum 3 dans une autre source
- **Référence :** [Avnimelech, sols d'étang](https://www.researchgate.net/publication/222413258_Shrimp_and_fish_pond_soils_Processes_and_management) ; [O₂ des étangs tropicaux (2026)](https://www.tandfonline.com/doi/full/10.1080/02705060.2026.2717833)
- **Livre, thèses et article lus :** oxygène pris par le fond : 1,5 g O₂/m²/j sur boue vieillie (1 à 2), 4 sur boue municipale (2 à 10), 0,5 sur sable (manuel 28). Unité différente de celle de l'app : sert à contrôler le résultat, pas le paramètre
- **Référentiel du projet :** 0 /j ; plage [0 ; 0,5] /j ; hypothèse, preuve B. Source : minéralisation benthique lente (SOD) — Di Toro (2001), Chapra (1997), module SOD WASP/EPA, AED (Hipsey et al.) éq. 4,6-4,8
- **Au minimum (0,025) :** aucun effet visible
- **Au maximum (0,075) :** aucun effet visible
- **Place dans le code :** défini `env.py:21` ; utilisé `env.py:179`
- **À savoir :** 60 g DCO/m² × 0,05/j = 3 g O₂/m²/j : dans la plage.

#### `env.K_O2_sed` 🟡

- **À quoi il sert :** Affinité du sédiment pour l'O2 (mg/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** demande du fond 2,4 à 7,2 g O₂/m²/j ; maximum 3 dans une autre source
- **Référence :** [Avnimelech, sols d'étang](https://www.researchgate.net/publication/222413258_Shrimp_and_fish_pond_soils_Processes_and_management) ; [O₂ des étangs tropicaux (2026)](https://www.tandfonline.com/doi/full/10.1080/02705060.2026.2717833)
- **Référentiel du projet :** 0,5 g O2/m3 ; plage [0,1 ; 2] g O2/m3 ; littérature, preuve B. Source : demi-saturation O2 de la demande benthique (Chapra 1997 ; AED éq. 4,7 ; WASP SOD) — limite la minéralisation en hypoxie (Monod O₂)
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:22` ; utilisé `env.py:179`, `180`
- **À savoir :** 60 g DCO/m² × 0,05/j = 3 g O₂/m²/j : dans la plage.

#### `env.theta_sed` ✅

- **À quoi il sert :** Correction de l'activité du sédiment avec la température.
- **Valeur dans l'app :** 1,07
- **Plage publiée :** 1,065
- **Référence :** [Bilan d'O₂ en étang (thèse)](https://fagr.stafpu.bu.edu.eg/Agricultural%20Engineering/1241/publications/Samir%20Ahmad%20Ali_3.pdf)
- **Référentiel du projet :** 1,07 ; plage [1 ; 1,12] ; littérature, preuve B. Source : coefficient thermique de la dégradation benthique (Chapra 1997 ; EPA Region 4 SOP FSBPROC-507-R6 : θ=1,065) — facteur θ^(T−T_ref), neutre à 28 °C ; 1,07 retenu (marge) vs 1,065 publié
- **Au minimum (1,03) :** aucun effet visible
- **Au maximum (1,12) :** aucun effet visible
- **Place dans le code :** défini `env.py:23` ; utilisé `env.py:172`

#### `env.T_ref_sed` 📐

- **À quoi il sert :** Température de référence du sédiment (°C).
- **Valeur dans l'app :** 28 ; plage de l'app : 23 à 33 (exploratoire ±5 °C (non validée))
- **Plage publiée :** 28 °C : convention du projet
- **Référentiel du projet :** 28 °C ; plage [0 ; 45] °C ; hypothèse, preuve C. Source : température de référence du facteur θ_sed
- **Au minimum (23) :** aucun effet visible
- **Au maximum (33) :** aucun effet visible
- **Place dans le code :** défini `env.py:24` ; utilisé `env.py:172`

#### `env.L_aer_gCOD_m2` 🟡

- **À quoi il sert :** Charge du fond au-delà de laquelle il devient anoxique (g DCO/m²).
- **Valeur dans l'app :** 60 ; plage de l'app : 30 à 90 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** demande du fond 2,4 à 7,2 g O₂/m²/j ; maximum 3 dans une autre source
- **Référence :** [Avnimelech, sols d'étang](https://www.researchgate.net/publication/222413258_Shrimp_and_fish_pond_soils_Processes_and_management) ; [O₂ des étangs tropicaux (2026)](https://www.tandfonline.com/doi/full/10.1080/02705060.2026.2717833)
- **Référentiel du projet :** 0 g COD/m2 ; plage [0 ; 500] g COD/m2 ; hypothèse, preuve C. Source : Di Toro (2001) — charge surfacique caractéristique de pénétration O2 dans le lit (0 = désactivé)
- **Au minimum (30) :** aucun effet visible
- **Au maximum (90) :** aucun effet visible
- **Place dans le code :** défini `env.py:25` ; utilisé `env.py:175`
- **À savoir :** 60 g DCO/m² × 0,05/j = 3 g O₂/m²/j : dans la plage.

#### `env.k_sed_denit` ⬜

- **À quoi il sert :** Dénitrification dans le sédiment (1/j).
- **Valeur dans l'app :** 0,05 ; plage de l'app : 0,025 à 0,075 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 0 /j ; plage [0 ; 0,5] /j ; hypothèse, preuve C. Source : Chapra (1997) / Di Toro (2001) — dénitrification benthique sur water.x_sed (0 = désactivée)
- **Au minimum (0,025) :** aucun effet visible
- **Au maximum (0,075) :** aucun effet visible
- **Place dans le code :** défini `env.py:26` ; utilisé `env.py:181`, `182`

#### `env.f_sed_denit` ⬜

- **À quoi il sert :** Part active de la dénitrification au fond (facteur empirique).
- **Valeur dans l'app :** 0,35 ; plage de l'app : 0,175 à 0,525 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Azote d'un étang tropical semi-intensif](https://www.researchgate.net/publication/230099227_The_Nitrogen_Budget_of_a_Tropical_Semi-Intensive_Freshwater_Fish_Culture_Pond) ; [Dénitrification dans des bassins de décantation tropicaux](https://pmc.ncbi.nlm.nih.gov/articles/PMC3433476/)
- **Au minimum (0,175) :** aucun effet visible
- **Au maximum (0,525) :** aucun effet visible
- **Place dans le code :** défini `env.py:27` ; utilisé `env.py:182`
- **À savoir :** Facteur empirique, sans équivalent publié. Pour contrôler le résultat, pas le réglage : en étang, la dénitrification enlève environ 1 à 2,5 % de l'azote apporté (résumé de recherche).

#### `env.K_NO3_sed` 🟡

- **À quoi il sert :** Affinité du sédiment pour le NO3 (mg N/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 et 0,5 : valeurs connues des modèles ASM
- **Référentiel du projet :** 0,5 g N/m3 ; plage [0,1 ; 5] g N/m3 ; hypothèse, preuve C. Source : demi-saturation NO3 de la dénitrification benthique
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:28` ; utilisé `env.py:182`, `184`, `187`
- **À savoir :** Valeurs des manuels, non retrouvées dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `env.k_sed_ferm` 🟡

- **À quoi il sert :** Fermentation dans le sédiment (1/j).
- **Valeur dans l'app :** 0,02 ; plage de l'app : 0,01 à 0,03 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,11 à 0,15 /j pour des boues d’écloserie sans oxygène (article 27, lu) ; 0,15 /j pour la matière organique d’étangs aérés (résumé de recherche seulement)
- **Référence :** [Matière organique des étangs intensifs, 1995](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........3c105d05e81f4420112cb881e375c74b)
- **Référentiel du projet :** 0 /j ; plage [0 ; 0,5] /j ; hypothèse, preuve D. Source : fermentation/solubilisation anaérobie de water.x_sed vers water.s_s (0 = désactivée)
- **Au minimum (0,01) :** aucun effet visible
- **Au maximum (0,03) :** aucun effet visible
- **Place dans le code :** défini `env.py:29` ; utilisé `env.py:183`, `185`
- **À savoir :** L'app est 5 fois plus lente. Aucun effet visible de 0,01 à 0,03.

#### `env.k_resusp` ⬜

- **À quoi il sert :** Remise en suspension du sédiment (1/j).
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 0 /j ; plage [0 ; 2] /j ; hypothèse, preuve D. Source : Chapra (1997) / Partheniades (1965) — érosion des boues par brassage (0 = désactivée)
- **Au minimum (0,05) :** poids final 505 g (+1,3 %) ; MES moyennes 210
- **Au maximum (0,15) :** poids final 492 g (−1,2 %) ; MES moyennes 267
- **Place dans le code :** défini `env.py:30` ; utilisé `env.py:167`, `168`
- **À savoir :** Dans un étang aéré, 71 à 80 % de ce qui tombe vient du fond remis en suspension ; pas de valeur par jour. [Remise en suspension du sédiment, étangs à poissons et crevettes](https://archimer.ifremer.fr/doc/00000/1224/874.pdf) (résumé de recherche seulement)

#### `env.k_La_crit` ⬜

- **À quoi il sert :** Aération au-delà de laquelle les boues du fond remontent (1/h).
- **Valeur dans l'app :** 3 ; plage de l'app : 1,5 à 4,5 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 3 /h ; plage [0,5 ; 10] /h ; hypothèse, preuve D. Source : seuil critique d'intensité de brassage déclenchant la remise en suspension
- **Au minimum (1,5) :** poids final 478 g (−4,1 %) ; MES moyennes 337 ; marge 1872
- **Au maximum (4,5) :** poids final 507 g (+1,8 %) ; MES moyennes 201
- **Place dans le code :** défini `env.py:31` ; utilisé `env.py:167`, `168`

#### `env.h2s_dyn_on` ⚙️

- **À quoi il sert :** Cycle du soufre (H2S).
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve B. Source : commutateur 0=H2S diagnostic seul, 1=sulfato-réduction benthique + oxydation H2S
- **Si on le met sur off :** aucun effet visible
- **Place dans le code :** défini `env.py:33` ; utilisé `env.py:186`, `190`

#### `env.k_sed_so4` 🟡

- **À quoi il sert :** Sulfato-réduction dans le sédiment (production de H2S).
- **Valeur dans l'app :** 0,04 ; plage de l'app : 0,02 à 0,06 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** matière organique d’étangs aérés : 0,15 /j pour toute la dégradation (résumé de recherche seulement)
- **Référence :** [Matière organique des étangs intensifs, 1995](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........3c105d05e81f4420112cb881e375c74b)
- **Référentiel du projet :** 0,04 /j ; plage [0 ; 0,5] /j ; hypothèse, preuve C. Source : taux spécifique de sulfato-réduction sur x_sed anaérobie (Di Toro 2001)
- **Au minimum (0,02) :** aucun effet visible
- **Au maximum (0,06) :** aucun effet visible
- **Place dans le code :** défini `env.py:34` ; utilisé `env.py:186`, `188`
- **À savoir :** La part due aux sulfates est plus petite que ce total ; 0,04 est possible. Aucune mesure en bassin de biofloc.

#### `env.K_SO4_sed` ✅

- **À quoi il sert :** Affinité pour le sulfate (mg S/L).
- **Valeur dans l'app :** 5 ; plage de l'app : 2,5 à 7,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,083 et 13,8 g S/m³ (2,6 et 430 µmol/L, conversion faite ici) (résumé de recherche seulement)
- **Référence :** [Réduction des sulfates dans un sédiment marin, deux affinités](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_miscellaneous_889428309)
- **Référentiel du projet :** 5 g S/m3 ; plage [0,5 ; 50] g S/m3 ; hypothèse, preuve C. Source : demi-saturation en sulfate de la sulfato-réduction
- **Au minimum (2,5) :** aucun effet visible
- **Au maximum (7,5) :** aucun effet visible
- **Place dans le code :** défini `env.py:35` ; utilisé `env.py:188`
- **À savoir :** Sédiment marin : deux groupes de bactéries, l'un très efficace, l'autre moins. 5 est entre les deux.

#### `env.k_h2s_ox` 🟡

- **À quoi il sert :** Oxydation du H2S par l'O2.
- **Valeur dans l'app :** 10 ; plage de l'app : 5 à 15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,33 /j par la chimie seule (moitié disparue en 50 ± 16 h à 25 °C, eau de mer, conversion faite ici) (résumé de recherche seulement)
- **Référence :** [Saltzman et Cooper, H₂S, citant Millero et al. 1987](https://dx.doi.org/10.2307/1352015)
- **Référentiel du projet :** 10 /j ; plage [0 ; 50] /j ; littérature, preuve B. Source : oxydation chimique et bactérienne de H2S dans la colonne d'eau (Millero 1987) — actif seulement si h2s_dyn_on=1
- **Au minimum (5) :** aucun effet visible
- **Au maximum (15) :** aucun effet visible
- **Place dans le code :** défini `env.py:36` ; utilisé `env.py:192`
- **À savoir :** 10 /j compte aussi les bactéries, bien plus rapides. Aucune mesure trouvée en biofloc. Calcul coupé par défaut.

#### `env.K_O2_h2s` ⬜

- **À quoi il sert :** Affinité de l'oxydation du H2S pour l'O2 (mg/L).
- **Valeur dans l'app :** 0,2 ; plage de l'app : 0,1 à 0,3 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 0,2 g O2/m3 ; plage [0,05 ; 1] g O2/m3 ; hypothèse, preuve C. Source : demi-saturation O2 de l'oxydation des sulfures
- **Au minimum (0,1) :** aucun effet visible
- **Au maximum (0,3) :** aucun effet visible
- **Place dans le code :** défini `env.py:37` ; utilisé `env.py:192`

#### `env.f_H2S_O2` ✅

- **À quoi il sert :** Dégazage du H2S relatif à l'O2.
- **Valeur dans l'app :** 0,85 ; plage de l'app : 0,425 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,86 ± 0,08
- **Référence :** [Transfert air–eau du H₂S](https://www.researchgate.net/publication/8643786_Air-Water_Transfer_of_Hydrogen_Sulfide_An_Approach_for_Application_in_Sewer_Networks)
- **Référentiel du projet :** 0,85 ; plage [0,4 ; 1,4] ; littérature, preuve B. Source : rapport de diffusivité liquide kLa(H2S)/kLa(O2) — approximation (D_H2S/D_O2)^0,5
- **Au minimum (0,425) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `env.py:38` ; utilisé `env.py:195`

#### `env.clarifier_on` ⚙️

- **À quoi il sert :** Décanteur couplé (clarifier).
- **Valeur dans l'app :** off
- **Référentiel du projet :** 0 ; hypothèse, preuve D. Source : commutateur 0=désactivé (bit-identique), 1=décanteur couplé actif
- **Si on le met sur on :** poids final 435 g (−13 %) ; FCR 1,26 ; nitrite max 0,185 ; nitrate final 176 ; bicarbonate 118 kg ; électricité 6,33 kWh/kg ; marge 1661
- **Place dans le code :** défini `env.py:40` ; utilisé `env.py:200`

#### `env.k_clar_d` ✅

- **À quoi il sert :** Débit vers le décanteur (volumes de bassin par jour).
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,27 volume par jour (essai UVI, tilapia, calculé ici) ; 0,6 à 2,9 (bar rayé hybride) (résumé de recherche seulement)
- **Référence :** [Tilapia en biofloc, décanteur, essais UVI](https://core.ac.uk/download/372999248.pdf) ; [Décanteur en biofloc, bar rayé hybride 2022](https://digitalcommons.unl.edu/usdaarsfacpub/2614)
- **Référentiel du projet :** 2 /j ; plage [0 ; 24] /j ; hypothèse, preuve B. Source : taux de renouvellement hydraulique Q_clar / V_tank vers le décanteur
- **Au minimum (1) :** aucun effet visible
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `env.py:41` ; utilisé `env.py:201`
- **À savoir :** 2 est dans la plage. Décanteur coupé par défaut.

#### `env.eta_trap` 🟡

- **À quoi il sert :** Efficacité de capture des MES par le décanteur.
- **Valeur dans l'app :** 0,65 ; plage de l'app : 0,325 à 0,975 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** environ 90 % des solides en 50 minutes
- **Référence :** [Hargreaves 2013, SRAC 4503 (biofloc)](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf)
- **Livre, thèses et article lus :** des décanteurs ont réduit les MES du bassin de 59 % (crevettes). C'est l'effet sur le bassin, pas l'efficacité du décanteur (article 17)
- **Référentiel du projet :** 0,65 ; plage [0 ; 1] ; hypothèse, preuve C. Source : efficacité moyenne de capture particulaire du décanteur
- **Au minimum (0,325) :** aucun effet visible
- **Au maximum (0,975) :** aucun effet visible
- **Place dans le code :** défini `env.py:42` ; utilisé `env.py:201`

#### `env.k_ras_d` ⬜

- **À quoi il sert :** Retour des boues du décanteur vers le bassin (1/j).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 0,5 /j ; plage [0 ; 24] /j ; hypothèse, preuve D. Source : taux de retour des boues activées (RAS) vers le bassin (0 = rétention pure)
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:43` ; utilisé `env.py:205`

#### `env.q_clar_den` 🟡

- **À quoi il sert :** Dénitrification dans le décanteur.
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,008 à 0,035 g N/g DCO par jour avec des eaux usées ; 0,04 à 0,42 avec du méthanol (conversions faites ici) (résumé de recherche seulement)
- **Référence :** [Vitesses de dénitrification, boues activées, Water SA](https://www.scielo.org.za/pdf/wsa/v35n1/a13v35n1.pdf)
- **Référentiel du projet :** 0,15 /j ; plage [0 ; 1] /j ; hypothèse, preuve C. Source : dénitrification anoxique incidente dans le lit de boues du décanteur
- **Au minimum (0,075) :** aucun effet visible
- **Au maximum (0,225) :** aucun effet visible
- **Place dans le code :** défini `env.py:44` ; utilisé `env.py:207`
- **À savoir :** Décanteur coupé par défaut.

#### `env.K_NO3_clar` 🟡

- **À quoi il sert :** Affinité du décanteur pour le NO3 (mg N/L).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,2 et 0,5 : valeurs connues des modèles ASM
- **Référentiel du projet :** 0,5 g N/m3 ; plage [0,1 ; 5] g N/m3 ; littérature, preuve C. Source : demi-saturation NO3 dans le décanteur — demi-saturation NO3 dans le décanteur
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:45` ; utilisé `env.py:207`
- **À savoir :** Valeurs des manuels, non retrouvées dans les recherches ; à relire dans le rapport IWA n° 9 (Henze et al. 2000).

#### `env.K_S_clar` ✅

- **À quoi il sert :** Affinité du décanteur pour le substrat.
- **Valeur dans l'app :** 20 ; plage de l'app : 10 à 30 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 20 g DCO/m³ ; plage 5 à 225 (résumé de recherche seulement)
- **Référence :** [ASM1, tableau des plages](https://www.scribd.com/document/394700371/asm1-2004-pdf)
- **Référentiel du projet :** 20 g COD/m3 ; plage [1 ; 200] g COD/m3 ; hypothèse, preuve D. Source : demi-saturation en X_S piégé dans le décanteur
- **Au minimum (10) :** aucun effet visible
- **Au maximum (30) :** aucun effet visible
- **Place dans le code :** défini `env.py:46` ; utilisé `env.py:207`
- **À savoir :** Valeur standard d'ASM1. Décanteur coupé par défaut.

#### `env.b_clar` ✅

- **À quoi il sert :** Mortalité de la biomasse dans le décanteur (1/j).
- **Valeur dans l'app :** 0,25 ; plage de l'app : 0,125 à 0,375 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,62 /j à 20 °C et 0,20 à 10 °C ; plage 0,05 à 1,6 (résumé de recherche seulement)
- **Référence :** [ASM1, tableau des plages](https://www.scribd.com/document/394700371/asm1-2004-pdf)
- **Référentiel du projet :** 0,25 /j ; plage [0 ; 1] /j ; hypothèse, preuve C. Source : lyse anoxique/fermentation dans le décanteur (X_H/X_ALG -> X_S + X_I)
- **Au minimum (0,125) :** aucun effet visible
- **Au maximum (0,375) :** aucun effet visible
- **Place dans le code :** défini `env.py:47` ; utilisé `env.py:208`, `209`, `210`, `211`
- **À savoir :** 0,25 est dans la plage. Décanteur coupé par défaut.

#### `env.f_XI_clar` ✅

- **À quoi il sert :** Part inerte formée dans le décanteur.
- **Valeur dans l'app :** 0,2 ; plage de l'app : 0,1 à 0,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,20 (ASM3)
- **Référence :** [Koch et al. 2000, calage d'ASM3 (Suisse)](https://ethz.ch/content/dam/ethz/special-interest/baug/ifu/water-management-dam/documents/education/Lectures/UWM3/koch_et_al_2000.pdf)
- **Référentiel du projet :** 0,2 ; plage [0 ; 0,4] ; littérature, preuve C. Source : fraction inerte de lyse vers clarifier.x_i — fraction inerte de lyse vers clarifier.x_i
- **Au minimum (0,1) :** aucun effet visible
- **Au maximum (0,3) :** aucun effet visible
- **Place dans le code :** défini `env.py:48` ; utilisé `env.py:208`, `209`, `210`, `211`

#### `env.evap_rate_d` ⚙️

- **À quoi il sert :** Évaporation & appoint constant (sans thermique).
- **Valeur dans l'app :** 0
- **Articles lus :** 0,3 % du volume par jour en bac couvert ([article 2](https://doi.org/10.1155/are/6748659))
- **Référentiel du projet :** 0 /j ; plage [0 ; 0,2] /j ; hypothèse, preuve D. Source : taux d'évaporation compensé à volume constant (0 = désactivé)
- **Au minimum (0,002) :** eau 49,1 m³
- **Au maximum (0,01) :** eau 193 m³
- **Place dans le code :** défini `env.py:50` ; utilisé `env.py:213`, `engine.py:813`, `814`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_sal` ⚙️

- **À quoi il sert :** Salinité de l'eau d'appoint (g/m³).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 g/m3 ; plage [0 ; 40000] g/m3 ; hypothèse, preuve D. Source : salinité de l'eau d'appoint compensant l'évaporation
- **Au minimum (500) :** aucun effet visible
- **Au maximum (2000) :** aucun effet visible
- **Place dans le code :** défini `env.py:51` ; utilisé `env.py:215`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_cl` ⚙️

- **À quoi il sert :** Chlorure de l'eau d'appoint (mg/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 g/m3 ; plage [0 ; 25000] g/m3 ; hypothèse, preuve D. Source : concentration en chlorures de l'eau d'appoint
- **Au minimum (50) :** aucun effet visible
- **Au maximum (500) :** aucun effet visible
- **Place dans le code :** défini `env.py:52` ; utilisé `env.py:215`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_alk` ⚙️

- **À quoi il sert :** Alcalinité de l'eau d'appoint (meq/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 eq/m3 ; plage [0 ; 10] eq/m3 ; hypothèse, preuve D. Source : alcalinité de l'eau d'appoint
- **Au minimum (1) :** aucun effet visible
- **Au maximum (6) :** aucun effet visible
- **Place dans le code :** défini `env.py:53` ; utilisé `env.py:215`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_no3` ⚙️

- **À quoi il sert :** NO3 de l'eau d'appoint (mg N/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 g N/m3 ; plage [0 ; 100] g N/m3 ; hypothèse, preuve D. Source : nitrate de l'eau d'appoint
- **Au minimum (5) :** aucun effet visible
- **Au maximum (50) :** aucun effet visible
- **Place dans le code :** défini `env.py:54` ; utilisé `env.py:216`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_dic` ⚙️

- **À quoi il sert :** Carbone inorganique de l'eau d'appoint (g C/m³).
- **Valeur dans l'app :** 0
- **Au minimum (12) :** aucun effet visible
- **Au maximum (72) :** aucun effet visible
- **Place dans le code :** défini `env.py:55` ; utilisé `env.py:216`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_o2` ⚙️

- **À quoi il sert :** O2 de l'eau d'appoint (mg/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 g O2/m3 ; plage [0 ; 20] g O2/m3 ; hypothèse, preuve D. Source : oxygène dissous de l'eau d'appoint
- **Au minimum (4) :** aucun effet visible
- **Au maximum (8) :** aucun effet visible
- **Place dans le code :** défini `env.py:56` ; utilisé `env.py:216`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_po4` ⚙️

- **À quoi il sert :** PO4 de l'eau d'appoint (mg P/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** 0 g P/m3 ; plage [0 ; 50] g P/m3 ; hypothèse, preuve D. Source : orthophosphates de l'eau d'appoint compensant l'évaporation
- **Au minimum (0,1) :** aucun effet visible
- **Au maximum (2) :** aucun effet visible
- **Place dans le code :** défini `env.py:57` ; utilisé `env.py:216`
- **À savoir :** Analyse de votre eau et climat du site.

#### `env.makeup_tan` ⚙️

- **À quoi il sert :** TAN de l'eau d'appoint (mg N/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** absent : champ ajouté avec « Mon eau »
- **Place dans le code :** défini et utilisé dans `env.py`
- **À savoir :** Analyse de votre eau. Si tous les champs `env.makeup_*` sont à 0, l'eau évaporée est remplacée par la même eau claire que les purges.

#### `env.makeup_no2` ⚙️

- **À quoi il sert :** NO2 de l'eau d'appoint (mg N/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** absent : champ ajouté avec « Mon eau »
- **Place dans le code :** défini et utilisé dans `env.py`
- **À savoir :** Analyse de votre eau. Si tous les champs `env.makeup_*` sont à 0, l'eau évaporée est remplacée par la même eau claire que les purges.

#### `env.makeup_so4` ⚙️

- **À quoi il sert :** Sulfate de l'eau d'appoint (mg S/L).
- **Valeur dans l'app :** 0
- **Référentiel du projet :** absent : champ ajouté avec « Mon eau »
- **Place dans le code :** défini et utilisé dans `env.py`
- **À savoir :** Analyse de votre eau. Si tous les champs `env.makeup_*` sont à 0, l'eau évaporée est remplacée par la même eau claire que les purges.

#### `env.k_La_20` ⚙️

- **À quoi il sert :** Aération utilisée par le module « fond » seulement s'il tourne seul ; dans une simulation normale, il reçoit l'aération réelle.
- **Valeur dans l'app :** 4,5 ; plage de l'app : 2,25 à 6,75 (exploratoire ×0,5–×1,5 (non validée))
- **Référentiel du projet :** 4,5 /h ; plage [2 ; 10] /h ; littérature, preuve B. Source : R2 M4 — transfert volumique O2 @20°C ; ×24 pour passer en /j
- **Au minimum (2,25) :** aucun effet visible
- **Au maximum (6,75) :** aucun effet visible
- **Place dans le code :** défini `env.py:62` ; utilisé `env.py:152`, `engine.py:377`, `384`, `526` et 1 autre ligne
- **À savoir :** Dépend de votre aérateur : à demander au vendeur ou à mesurer.

#### `env.theta_aer` 📐

- **À quoi il sert :** Correction de l'aération avec la température.
- **Valeur dans l'app :** 1,024
- **Plage publiée :** 1,024 : valeur normalisée du transfert d'oxygène
- **Référentiel du projet :** 1,024 ; plage [1,015 ; 1,03] ; littérature, preuve B. Source : R2 M4 — ASCE (2007)
- **Au minimum (1,012) :** aucun effet visible
- **Au maximum (1,04) :** aucun effet visible
- **Place dans le code :** défini `env.py:63` ; utilisé `env.py:152`, `engine.py:377`, `384`, `526`
- **À savoir :** Classique ; non relue dans un article ici.

#### `env.alpha_aer` 🟡

- **À quoi il sert :** Efficacité de l'aération en eau chargée.
- **Valeur dans l'app :** 0,85 ; plage de l'app : 0,425 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** rendement réel 40–60 % du rendement en eau propre (source secondaire) ; environ 1,1 à 1 g/L dans une thèse
- **Référence :** [Boyd 1998, aération des étangs](https://ecowin.org/pdf/documents/Boyd%201998%20pond%20aeration%20systems.pdf)
- **Référentiel du projet :** 0,85 ; plage [0,7 ; 0,95] ; littérature, preuve B. Source : R2 M4 — Timmons & Ebeling (2010)
- **Au minimum (0,425) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `env.py:64` ; utilisé `env.py:151`, `engine.py:377`, `384`, `527`
- **À savoir :** Peu d'accord entre les sources : 0,3 à 1,1.

#### `env.alpha_tss_k` ✅

- **À quoi il sert :** Perte d'efficacité d'aération par g de MES.
- **Valeur dans l'app :** 0,0000771 ; plage de l'app : 0,00003855 à 0,0001157 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** baisse exponentielle avec les solides ; alpha 0,32–0,41 à 10 g/L
- **Référence :** [Transfert d'O₂ en bioréacteur à membrane](https://pubmed.ncbi.nlm.nih.gov/22049761/)
- **Référentiel du projet :** 0 m3/g MS ; plage [0 ; 0,005] m3/g MS ; hypothèse, preuve C. Source : α = α_aer·exp(−k·TSS) : décroissance exponentielle avec les solides (Günder 2001 ; Fröse 2001, via Henkel 2010 ; Krampe & Krauth 2003)
- **Au minimum (0,00003855) :** aucun effet visible
- **Au maximum (0,0001157) :** aucun effet visible
- **Place dans le code :** défini `env.py:65` ; utilisé `env.py:151`, `engine.py:378`, `385`, `527`
- **À savoir :** 0,0771 par g/L donne 0,39 à 10 g/L (avec 0,85 au départ) : dans la plage.

#### `env.conv_COD_VSS` 📐

- **À quoi il sert :** Conversion DCO → matière volatile.
- **Valeur dans l'app :** 0,704225 ; plage de l'app : 0,3521 à 1,056 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1/1,42 g/g : biomasse C₅H₇O₂N
- **Référentiel du projet :** 0,7042 g MS/g COD ; plage [0,65 ; 0,75] g MS/g COD ; littérature, preuve C. Source : matière volatile 1/1,42 (Ash=0) ; cendres explicites dans water.x_min — utilisé seulement si xmin_on=1
- **Au minimum (0,3521) :** aucun effet visible
- **Au maximum (1,056) :** aucun effet visible
- **Place dans le code :** défini `env.py:66` ; utilisé `env.py:149`, `engine.py:378`, `385`, `420` et 7 autres lignes
- **À savoir :** Valeur classique du traitement des eaux.

#### `env.conv_COD_MS` ✅

- **À quoi il sert :** Conversion DCO → matière sèche.
- **Valeur dans l'app :** 0,873 ; plage de l'app : 0,4365 à 1,31 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,42 à 1,48 g DCO par g de matière volatile (résumé de recherche seulement)
- **Référence :** [DCO par gramme de matière volatile, boues activées](https://open.uct.ac.za/items/c7d52357-6969-4c3f-bb65-fc3e7f4f2016)
- **Référentiel du projet :** 0,873 g MS/g COD ; plage [0,85 ; 0,9] g MS/g COD ; littérature, preuve C. Source : R2 M5 : 1/[1,42(1-Ash_floc)] — conversion COD -> TSS pour alpha_tss_k
- **Au minimum (0,4365) :** aucun effet visible
- **Au maximum (1,31) :** aucun effet visible
- **Place dans le code :** défini `env.py:67` ; utilisé `env.py:149`, `engine.py:379`, `386`, `420` et 7 autres lignes
- **À savoir :** 0,873 = 1/1,42 divisé par 0,81 : cela suppose 19 % de cendres dans le floc. Sert seulement si xmin_on = off.

#### `env.xmin_on` ⚙️

- **À quoi il sert :** Compter la matière minérale dans les MES.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve B. Source : commutateur TSS VSS+X_min (ADR-0039)
- **Si on le met sur off :** aucun effet visible
- **Place dans le code :** défini `env.py:68` ; utilisé `env.py:149`, `165`, `203`, `engine.py:379` et 11 autres lignes

### 3.8 Poisson : appétit et table de ration

Combien le poisson veut manger, et ce qui lui coupe l'appétit.

#### `fish.a_F` 🟡

- **À quoi il sert :** Appétit maximal : coefficient (ration physiologique = a_F × W^b_F).
- **Valeur dans l'app :** 0,125 ; plage de l'app : 0,0625 à 0,1875 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** appétit de 1,4 × poids(kg)^−0,35 % par jour à 27–29 °C, soit 0,157 × W^0,65 (conversion faite ici) ; mesure plus ancienne : 9,1 % à 10 g et 2,4 % à 200 g (résumé de recherche seulement)
- **Référence :** [FAO, conduite de l'alimentation du tilapia](https://www.fao.org/fishery/docs/CDrom/T583/root/03.pdf) ; [Nawwab 1987, thèse, université de Stirling, prise alimentaire du tilapia du Nil](https://www.storre.stir.ac.uk/handle/1893/31334) ; [Zemach, prise alimentaire et croissance du tilapia du Nil, de la larve à 700 g](https://www.researchgate.net/publication/394520902_Feeding_and_Growth_Parameters_of_the_Tilapia_Oreochromis_Niloticus_in_the_body_weight_range_from_newly_hatched_larvae_about_5_mgrams_to_about_700_grams)
- **Référentiel du projet :** 0,125 g MS/g^bF/j ; plage [0,1 ; 0,15] g MS/g^bF/j ; littérature, preuve B. Source : R2 M2 — Cuenco (1985)
- **Au minimum (0,0625) :** poids final 289 g (−42 %) ; survie 95,5 % ; FCR 1,54 ; O₂ minimum 5,2 mg/L ; nitrate final 567 ; MES moyennes 384 ; bicarbonate 396 kg ; électricité 9,55 kWh/kg ; eau 23,6 m³ ; marge −108
- **Au maximum (0,1875) :** aucun effet visible
- **Place dans le code :** défini `fish.py:136` ; utilisé `fish.py:438`
- **À savoir :** À 100 g : 2,9 % par jour dans l'app, 3,1 % dans l'étude. À 10 g : 6,0 % contre 7,0 à 9,1 % (un peu faible chez l'alevin). À 200 g : 2,3 % contre 2,4 à 2,5 %. La FAO donne une ration (3 à 5 % par jour à 30 g), pas un appétit maximal. `a_F` et `b_F` vont ensemble. **Référence à confirmer :** la formule de Zemach a été vue une seule fois, dans un résumé, et mal imprimée (l'exposant y est lu ici) ; une deuxième recherche ne l'a pas retrouvée.

#### `fish.b_F` 🟡

- **À quoi il sert :** Appétit maximal : exposant du poids.
- **Valeur dans l'app :** 0,68 ; plage de l'app : 0,34 à 1,02 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,65 (de la larve à 700 g) ; environ 0,55 dans une mesure plus ancienne (résumé de recherche seulement)
- **Référence :** [FAO, conduite de l'alimentation du tilapia](https://www.fao.org/fishery/docs/CDrom/T583/root/03.pdf) ; [Nawwab 1987, thèse, université de Stirling, prise alimentaire du tilapia du Nil](https://www.storre.stir.ac.uk/handle/1893/31334) ; [Zemach, prise alimentaire et croissance du tilapia du Nil, de la larve à 700 g](https://www.researchgate.net/publication/394520902_Feeding_and_Growth_Parameters_of_the_Tilapia_Oreochromis_Niloticus_in_the_body_weight_range_from_newly_hatched_larvae_about_5_mgrams_to_about_700_grams)
- **Référentiel du projet :** 0,68 ; plage [0,65 ; 0,75] ; littérature, preuve B. Source : R2 M2 — Cuenco (1985)
- **Au minimum (0,34) :** poids final 115 g (−77 %) ; survie 94,6 % ; FCR 2,67 ; O₂ minimum 6 mg/L ; nitrite max 0,168 ; nitrate final 444 ; MES moyennes 406 ; bicarbonate 316 kg ; électricité 24,1 kWh/kg ; eau 27,5 m³ ; marge −1728
- **Au maximum (1,02) :** aucun effet visible
- **Place dans le code :** défini `fish.py:137` ; utilisé `fish.py:438`
- **À savoir :** 0,68 est très proche de 0,65. Voir `fish.a_F`. **Référence à confirmer :** la formule de Zemach a été vue une seule fois, dans un résumé, et mal imprimée (l'exposant y est lu ici) ; une deuxième recherche ne l'a pas retrouvée.

#### `fish.feed_frac` ⚙️

- **À quoi il sert :** Part de la table de ration réellement distribuée ; fixée par le pilote s'il est actif.
- **Valeur dans l'app :** 0,82 ; plage de l'app : 0,6 à 1 (curseur du tableau de bord)
- **Plage publiée :** ration réduite de 20 à 25 % tolérée en biofloc ; au-delà de 20–30 % la croissance baisse
- **Référence :** [Bambi Langa 2026, ration réduite en biofloc](https://onlinelibrary.wiley.com/doi/full/10.1155/are/6748659)
- **Articles lus :** 2,0 à 1,3 % du poids par jour de 72 à 315 g ; 3 à 2 % de 11 à 33 g ; 12,7 % (0,5–5 g), 6,8 % (5–10 g), 5,95 % (10–20 g) ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Référentiel du projet :** 1 ; plage [0 ; 1,5] ; hypothèse, preuve D. Source : fraction de la ration de table FAO effectivement visee (levier de conduite)
- **Au minimum (0,6) :** poids final 291 g (−42 %) ; survie 95,5 % ; O₂ minimum 5,4 mg/L ; nitrate final 509 ; MES moyennes 192 ; bicarbonate 303 kg ; électricité 9,48 kWh/kg ; marge 556. Avec carbone quotidien : poids final 402 g (−38 %) ; survie 95,7 % ; FCR 1 ; O₂ minimum 4,9 mg/L ; nitrite max 0,421 ; nitrate final 214 ; MES moyennes 445 ; carbone 1881 kg ; bicarbonate 146 kg ; électricité 6,85 kWh/kg ; eau 56,7 m³ ; marge 1157
- **Au maximum (1) :** poids final 690 g (+38 %) ; FCR 1,29 ; O₂ minimum 4,1 mg/L ; nitrite max 0,321 ; nitrate final 589 ; MES moyennes 362 ; bicarbonate 659 kg ; électricité 4,17 kWh/kg ; eau 82,5 m³ ; marge 2869. Avec carbone quotidien : poids final 782 g (+20 %) ; FCR 1,29 ; O₂ minimum 3,9 mg/L ; nitrite max 0,808 ; nitrate final 156 ; MES moyennes 543 ; bicarbonate 304 kg ; électricité 3,83 kWh/kg ; eau 306 m³ ; marge 2576
- **Place dans le code :** défini `fish.py:138` ; utilisé `fish.py:441`, `444`, `engine.py:603`, `727` et 1 autre ligne
- **À savoir :** La valeur 0,82 (−18 %) est dans la zone tolérée.

#### `fish.f_waste` 🟡

- **À quoi il sert :** Part de l'aliment distribué non mangé.
- **Valeur dans l'app :** 0,03 ; plage de l'app : 0,015 à 0,045 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 5 % supposé dans un modèle ; 10 à 30 % dans une revue ; 16 à 20 % en écloserie ; 18 % en cages (résumé de recherche seulement)
- **Référence :** [Rejets d'un élevage en cages](https://www.researchgate.net/publication/369392575_Modeling_of_waste_outputs_in_the_aquatic_environment_from_a_commercial_cage_farm_under_neotropical_climate_conditions) ; [Bilan d'azote et de phosphore d'une écloserie de tilapia](https://www.researchgate.net/publication/340266836_Nitrogen_and_Phosphorus_budget_for_Nile_tilapia_hatchery_Egyptian_Journal_for_Aquaculture)
- **Référentiel du projet :** 0,03 fraction ; plage [0,01 ; 0,05] fraction ; littérature, preuve B. Source : R2 M2 — Timmons & Ebeling (2010)
- **Au minimum (0,015) :** poids final 504 g (+1,2 %)
- **Au maximum (0,045) :** poids final 492 g (−1,3 %)
- **Place dans le code :** défini `fish.py:139` ; utilisé `fish.py:484`
- **À savoir :** 3 % suppose un nourrissage bien suivi en bac. Les mesures publiées en cage et en écloserie sont plus hautes. Si vous voyez des granulés restants, augmentez cette valeur.

#### `fish.f_waste_dens` ⬜

- **À quoi il sert :** Gaspillage supplémentaire à forte densité.
- **Valeur dans l'app :** 0,03 ; plage de l'app : 0,015 à 0,045 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet. Valeur du projet.
- **Au minimum (0,015) :** aucun effet visible
- **Au maximum (0,045) :** aucun effet visible
- **Place dans le code :** défini `fish.py:140` ; utilisé `fish.py:484`

#### `fish.DENS_50` 🟡

- **À quoi il sert :** Densité qui réduit l'appétit de moitié (kg/m³).
- **Valeur dans l'app :** 35 ; plage de l'app : 17,5 à 52,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** biomasse finale maximale observée 13 à 37 kg/m³ en biofloc, jusqu'à 45 selon une revue
- **Référence :** [Dénitrification dans des bassins de décantation tropicaux](https://pmc.ncbi.nlm.nih.gov/articles/PMC3433476/)
- **Articles lus :** 12,9 kg/m³ en nurserie, 15,3 en grossissement et jusqu'à 46,4 kg/m³ atteints ; à 200 poissons/m³ le poids final baisse ([article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x))
- **Livre, thèses et article lus :** 10 à 50 kg/m³ de tilapia en étang biofloc ; environ 20 dans une ferme (article 17)
- **Référentiel du projet :** 16,7 kg/m3 ; plage [10 ; 25] kg/m3 ; hypothèse, preuve C. Source : ARS Stuttgart 2018 (Green et al.) : 155 g a 100 poissons/m2 ~ 20 kg/m3, 81 g a 300/m2 ~ 32 kg/m3
- **Au minimum (17,5) :** poids final 426 g (−15 %) ; FCR 1,34 ; O₂ minimum 4,9 mg/L ; nitrate final 630 ; MES moyennes 303 ; électricité 6,46 kWh/kg ; eau 29,7 m³ ; marge 1105
- **Au maximum (52,5) :** poids final 502 g (+0,66 %)
- **Place dans le code :** défini `fish.py:141` ; utilisé `fish.py:424`, `advisor.py:241`
- **À savoir :** Aucun article ne donne « appétit réduit de moitié à 35 kg/m³ » : ordre de grandeur seulement.

#### `fish.DENS_n` 🟡

- **À quoi il sert :** Forme de l'effet de la densité.
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** biomasse finale maximale observée 13 à 37 kg/m³ en biofloc, jusqu'à 45 selon une revue
- **Référence :** [Dénitrification dans des bassins de décantation tropicaux](https://pmc.ncbi.nlm.nih.gov/articles/PMC3433476/)
- **Référentiel du projet :** 2 ; plage [1 ; 3] ; hypothèse, preuve C. Source : forme de Hill (hypothese de lissage)
- **Au minimum (1) :** poids final 482 g (−3,3 %) ; MES moyennes 260 ; marge 1877
- **Au maximum (3) :** poids final 502 g (+0,63 %)
- **Place dans le code :** défini `fish.py:142` ; utilisé `fish.py:424`, `advisor.py:241`
- **À savoir :** Aucun article ne donne « appétit réduit de moitié à 35 kg/m³ » : ordre de grandeur seulement.

#### `fish.T_min` ✅

- **À quoi il sert :** Température sous laquelle l'appétit s'arrête (°C).
- **Valeur dans l'app :** 16 ; plage de l'app : 11 à 21 (exploratoire ±5 °C (non validée))
- **Plage publiée :** l'appétit s'arrête entre 10 et 20 °C selon les études ; mort vers 10–12 °C
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia) ; [Production d'hiver du tilapia du Nil](https://www.researchgate.net/publication/346918324_Improving_winter_production_of_Nile_tilapia_What_can_be_done)
- **Référentiel du projet :** 16 °C ; plage [14 ; 17] °C ; littérature, preuve B. Source : R2 M1 — Cuenco (1985)
- **Au minimum (11) :** aucun effet visible
- **Au maximum (21) :** aucun effet visible
- **Place dans le code :** défini `fish.py:169` ; utilisé `fish.py:370`, `373`, `645`, `646`

#### `fish.T_opt` ✅

- **À quoi il sert :** Température optimale du tilapia (°C).
- **Valeur dans l'app :** 28,5 ; plage de l'app : 23,5 à 33,5 (exploratoire ±5 °C (non validée))
- **Plage publiée :** 26 à 32 °C, pic vers 30 °C
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Articles lus :** 26 à 30 °C ([article 1](https://doi.org/10.1590/0001-3765202620250607))
- **Référentiel du projet :** 28,5 °C ; plage [27 ; 30] °C ; littérature, preuve B. Source : R2 M1 — Cuenco (1985)
- **Au minimum (23,5) :** poids final 462 g (−7,2 %) ; FCR 1,24 ; MES moyennes 283 ; électricité 5,96 kWh/kg ; marge 1638
- **Au maximum (33,5) :** poids final 460 g (−7,7 %) ; FCR 1,24 ; MES moyennes 285 ; électricité 5,99 kWh/kg ; marge 1614
- **Place dans le code :** défini `fish.py:170` ; utilisé `fish.py:372`, `373`, `376`
- **À savoir :** 28,5 est dans la plage, un peu sous le pic de 30 °C.

#### `fish.T_max` 🟡

- **À quoi il sert :** Température maximale du tilapia (°C).
- **Valeur dans l'app :** 38 ; plage de l'app : 33 à 43 (exploratoire ±5 °C (non validée))
- **Plage publiée :** stress au-delà de 36 °C ; mort vers 42 °C ; croissance déjà réduite à 34 °C
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/) ; [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
- **Référentiel du projet :** 38 °C ; plage [37 ; 39] °C ; littérature, preuve B. Source : R2 M1 — Cuenco (1985)
- **Au minimum (33) :** aucun effet visible
- **Au maximum (43) :** aucun effet visible
- **Place dans le code :** défini `fish.py:171` ; utilisé `fish.py:370`, `376`, `643`, `644`

#### `fish.b_T` 🟡

- **À quoi il sert :** Forme de la courbe de température (côté froid).
- **Valeur dans l'app :** 4 ; plage de l'app : 2 à 6 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** l’appétit s’arrête à 18,5 °C ; meilleure croissance de 25 à 30 °C (résumé de recherche seulement)
- **Référence :** [Azaza et Dhraief 2020, température et appétit du tilapia du Nil](https://www.researchgate.net/publication/343009134_Modeling_the_Effects_of_Water_Temperature_on_Growth_Rates_Gastric_Evacuation_and_the_Return_of_Appetite_in_Juvenile_Nile_Tilapia_Oreochromis_niloticus_L)
- **Référentiel du projet :** 4 ; plage [2 ; 6] ; littérature, preuve D. Source : R2 M1 — Cuenco (1985)
- **Au minimum (2) :** aucun effet visible
- **Au maximum (6) :** aucun effet visible
- **Place dans le code :** défini `fish.py:172` ; utilisé `fish.py:374`
- **À savoir :** L'étude donne des points de la courbe, pas ce nombre. L'app arrête l'appétit à 16 °C.

#### `fish.b_T_high` 🟡

- **À quoi il sert :** Forme de la courbe de température (côté chaud).
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** pas de nombre publié. Croissance à 32 °C égale ou meilleure qu'à 28 °C, plus basse à 34 °C et au-delà
- **Référence :** [Likongwe et al. 1996](https://ecowin.org/pdf/documents/Likongwe%201996%20effect%20of%20water%20temperature%20and%20salinity%20of%20tilapia%20growth.pdf) ; [Workagegn, 24 à 34 °C](https://thefishsite.com/articles/evaluation-of-growth-performance-feed-utilization-efficiency-and-survival-rate-of-juvenile-nile-tilapia-reared-at-different-water-temperature) ; [Wageningen 2023](https://edepot.wur.nl/634101)
- **Référentiel consolidé :** 4 ; plage [2 ; 6], preuve D. Source : Cuenco 1985, même exposant des deux côtés (éq. 1.4). Écarté : il donnait 69 % d'appétit à 32 °C, contraire aux trois essais
- **Place dans le code :** défini `fish.py:173` ; utilisé `fish.py:377`
- **À savoir :** valeur calée, pas publiée : 99 % d'appétit à 30 °C, 91 % à 32 °C, 75 % à 34 °C. Essais faits sur des poissons de moins de 140 g. Sans effet sous 28,5 °C.

#### `fish.ration_ft_on` ⚙️

- **À quoi il sert :** La ration suit la température.
- **Valeur dans l'app :** off
- **Si on le met sur on :** poids final 495 g (−0,69 %)
- **Place dans le code :** défini `fish.py:174` ; utilisé `fish.py:446`

#### `fish.ration_appetit_on` ⚙️

- **À quoi il sert :** On arrête de nourrir quand les poissons ne mangent plus.
- **Valeur dans l'app :** off
- **Si on le met sur on :** aucun effet visible
- **Place dans le code :** défini `fish.py:177` ; utilisé `fish.py:494`

#### `fish.DO_crit` ✅

- **À quoi il sert :** O2 en dessous duquel le poisson cesse de manger et souffre (mg/L).
- **Valeur dans l'app :** 1,2 ; plage de l'app : 0,6 à 1,8 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,7 à 1,6 mg/L : gêne forte puis mort
- **Référence :** [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/)
- **Référentiel du projet :** 1,2 mg O2/L ; plage [1 ; 1,5] mg O2/L ; littérature, preuve A. Source : R2 M1 — Timmons & Ebeling (2010) ; seuil critique de f_DO
- **Au minimum (0,6) :** aucun effet visible
- **Au maximum (1,8) :** aucun effet visible
- **Place dans le code :** défini `fish.py:206` ; utilisé `fish.py:362`, `364`, `365`, `491` et 6 autres lignes

#### `fish.DO_ref` ✅

- **À quoi il sert :** O2 au-dessus duquel l'appétit est complet (mg/L).
- **Valeur dans l'app :** 5 ; plage de l'app : 2,5 à 7,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 3 mg/L (60–100 g) à 5,5 mg/L (200–270 g) ; > 5 conseillé
- **Référence :** [Tran-Duy, appétit et O₂ (Wageningen)](https://research.wur.nl/en/publications/feed-intake-growth-and-metabolism-of-nile-tilapia-oreochromis-nil/) ; [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/)
- **Référentiel du projet :** 5 mg O2/L ; plage [4,5 ; 6] mg O2/L ; littérature, preuve B. Source : R2 M1 — Cuenco (1985) ; f_DO = 1 à DO_ref
- **Au minimum (2,5) :** aucun effet visible
- **Au maximum (7,5) :** poids final 492 g (−1,3 %)
- **Place dans le code :** défini `fish.py:207` ; utilisé `fish.py:365`
- **À savoir :** L'app met 5 à tous les poids. Les petits poissons ont besoin de moins, les gros d'un peu plus.

#### `fish.K_DO` 🟡

- **À quoi il sert :** Forme de l'effet de l'O2 sur l'appétit.
- **Valeur dans l'app :** 2,5 ; plage de l'app : 1,25 à 3,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** l’appétit ne monte plus au-dessus de 3 mg/L sous 100 g, et de 5,5 mg/L au-dessus de 200 g (résumé de recherche seulement)
- **Référence :** [Oxygène et prise alimentaire du tilapia du Nil, 2012](https://open-science.unesco.org/records/qf7tk-2r933)
- **Référentiel du projet :** 2,5 mg O2/L ; plage [2 ; 3] mg O2/L ; littérature, preuve B. Source : R2 M1 — Cuenco (1985)
- **Au minimum (1,25) :** aucun effet visible
- **Au maximum (3,75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:208` ; utilisé `fish.py:364`, `365`
- **À savoir :** L'étude donne le niveau où l'appétit est complet, pas `K_DO` lui-même : pas comparable directement. Elle montre que le gros poisson a besoin de plus d'oxygène pour bien manger ; l'app ne fait pas cette différence.

#### `fish.K_I_UIA` ✅

- **À quoi il sert :** Inhibition de l'appétit par l'ammoniac libre (mg N/L).
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** aucun effet à 0,068 ; croissance réduite à 0,144 mg N/L
- **Référence :** [El-Shafai et al. 2004, NH₃ chronique](https://ui.adsabs.harvard.edu/abs/2004Aquac.232..117E/abstract)
- **Référentiel du projet :** 0,1 mg N/L ; plage [0,05 ; 0,25] mg N/L ; littérature, preuve D. Source : R2 M1 — Hargreaves (2006) ; Benli (2008) ; inhibition de l'ingestion
- **Au minimum (0,05) :** aucun effet visible
- **Au maximum (0,15) :** aucun effet visible
- **Place dans le code :** défini `fish.py:209` ; utilisé `fish.py:410`
- **À savoir :** Attention : l'étude montre une perte de croissance, pas une baisse nette de l'appétit.

#### `fish.K_I_NO2` ✅

- **À quoi il sert :** Nitrite qui réduit l'appétit de moitié, en eau douce sans sel (mg N/L).
- **Valeur dans l'app :** 8 ; plage de l'app : 4 à 12 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h : 8 mg N/L (91 g), 81 (4 g) ; 16 dans un autre essai
- **Référence :** [Atwood et al. 2001, nitrite, taille et chlorure](https://www.researchgate.net/publication/232847781_Toxicity_of_Nitrite_to_Nile_Tilapia_Effect_of_Fish_Size_and_Environmental_Chloride) ; [SRAC 462, nitrite en étang](http://agrilife.org/fisheries/files/2013/09/SRAC-Publication-No.-0462-%E2%80%93-Nitrite-in-Fish-Ponds.pdf)
- **Au minimum (4) :** aucun effet visible
- **Au maximum (12) :** aucun effet visible
- **Place dans le code :** défini `fish.py:210` ; utilisé `fish.py:411`

#### `fish.K_CL_NO2` 🟡

- **À quoi il sert :** Chlorure qui double la tolérance au nitrite (mg/L).
- **Valeur dans l'app :** 50 ; plage de l'app : 25 à 75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** environ 25 mg/L, calculé pour ce document : la dose mortelle de nitrite passe de 28,2 à 44,7 mg/L quand le chlorure passe de 35 à 70 mg/L (résumé de recherche seulement)
- **Référence :** [Nitrite et chlorure, poisson d'eau douce, Springer](https://link.springer.com/doi/10.1007/s10695-005-5744-2)
- **Au minimum (25) :** aucun effet visible
- **Au maximum (75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:211` ; utilisé `fish.py:391`
- **À savoir :** Espèce non confirmée. Le référentiel consolidé donne κ_Cl = 0,085 L/mg [0,05 ; 0,12], soit 12 mg/L [8 ; 20]. Avec 50, l'app protège moins par le sel.

#### `fish.cl_from_sal_frac` ⚙️

- **À quoi il sert :** Part du chlorure dans la salinité, si le chlorure n'est pas donné.
- **Valeur dans l'app :** 0,55 ; plage de l'app : 0,275 à 0,825 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** composition de l'eau de mer : environ 19,35 g de chlorure pour 35,2 g de sels, soit 0,55. Pour du sel de cuisine pur, ce serait 0,61 (35,45 / 58,44)
- **Au minimum (0,275) :** aucun effet visible
- **Au maximum (0,825) :** aucun effet visible
- **Place dans le code :** défini `fish.py:212` ; utilisé `fish.py:390`

#### `fish.K_I_H2S` ✅

- **À quoi il sert :** H₂S libre qui réduit l'appétit de moitié (mg S/L).
- **Valeur dans l'app :** 0,04 ; plage de l'app : 0,02 à 0,06 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h : 0,02 à 0,05 mg/L (poissons d'eau douce) ; tilapia ≈ 0,4 mg/L en 2 h
- **Référence :** [H₂S en aquaculture, Global Seafood Alliance](https://www.globalseafood.org/advocate/hydrogen-sulfide-toxic-but-manageable/) ; [H₂S, tilapia et milkfish, Philippines](https://link.springer.com/article/10.1023/A:1003420312764)
- **Au minimum (0,02) :** aucun effet visible
- **Au maximum (0,06) :** aucun effet visible
- **Place dans le code :** défini `fish.py:213` ; utilisé `fish.py:413`

#### `fish.TSS_gill_crit` ✅

- **À quoi il sert :** MES au-delà desquelles les branchies sont gênées et l'appétit baisse (mg/L).
- **Valeur dans l'app :** 500 (avant : 600)
- **Plage publiée :** conseillé 200–500 mg/L ; risque pour les branchies dès 220–250 selon Hargreaves cité par une revue ; bons résultats jusqu'à 600 chez l'alevin
- **Référence :** [Hargreaves 2013, SRAC 4503 (biofloc)](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf) ; [Revue « Water quality in biofloc technology »](https://www.scribd.com/document/789084162/Water-quality-in-biofloc-technology-BFT-an-applied-review-for-an-evolving-aquaculture) ; [Alevins de tilapia en biofloc, solides et densité (2025)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12560881/)
- **Articles lus :** 356 à 468 mg/L et 409 à 473 mg/L dans deux essais ; 249 à 650 en nurserie (600 voulu au plus) ; revues : 240 à 350, ou souvent moins de 500 ([article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 5](https://doi.org/10.1590/1413-7054202246022321) ; [article 15](https://doi.org/10.3390/ani14101489) ; [article 16](https://doi.org/10.1155/2024/7496572))
- **Livre, thèses et article lus :** objectif 200 à 500 mg/L (sandre) ([article 19](https://dumas.ccsd.cnrs.fr/dumas-05899695))
- **Référentiel du projet (`TSS_app_seuil`) :** 500 g MS/m3 ; plage [200 ; 1200] g MS/m3 ; littérature, preuve B. Source : seuil de gêne branchiale réduisant l'ingestion (Gaona 2017 / Schveitzer 2013) — aucune pénalité sous ce seuil
- **Au minimum (300) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Au maximum (900) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Essai à 250 :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : poids final 561 g (−14 %) ; FCR 1,17 ; O₂ minimum 4,7 mg/L ; nitrate final 155 ; carbone 2298 kg ; électricité 5,02 kWh/kg ; marge 1715
- **Place dans le code :** défini `fish.py:214` ; utilisé `fish.py:419`, `420`
- **À savoir :** Avant : 600. 500 est le haut de la plage.

#### `fish.TSS_gill_scale` ⬜

- **À quoi il sert :** Vitesse de la perte d'appétit au-delà de TSS_gill_crit.
- **Valeur dans l'app :** 500 ; plage de l'app : 250 à 750 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet (`K_I_TSS_app`) :** 400 g MS/m3 ; plage [100 ; 1500] g MS/m3 ; hypothèse, preuve D. Source : demi-saturation de l'inhibition d'appétit au-dessus de TSS_app_seuil
- **Au minimum (250) :** aucun effet visible
- **Au maximum (750) :** aucun effet visible
- **Place dans le code :** défini `fish.py:215` ; utilisé `fish.py:419`, `420`
- **À savoir :** classé à tort hors plage : la plage citée était une quantité de MES, pas une pente. Une étude signale moins d'appétit au-dessus de 700 mg/L ([Turk. J. Fish. Aquat. Sci. 22](https://www.trjfas.org/pdf.php?id=14868)).

#### `fish.n_hill_tox` ⬜

- **À quoi il sert :** Forme des effets toxiques.
- **Valeur dans l'app :** 2 ; plage de l'app : 1 à 3 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel consolidé :** 2 ; plage [1,5 ; 4], preuve D (exposants n_U et n_N, tableau 8.2 ; éq. 1.6)
- **Au minimum (1) :** aucun effet visible
- **Au maximum (3) :** aucun effet visible
- **Place dans le code :** défini `fish.py:216` ; utilisé `fish.py:410`, `412`, `413`, `419`

#### `fish.discrete_meals_on` ⚙️

- **À quoi il sert :** Repas à heures fixes, avec un estomac qui se vide.
- **Valeur dans l'app :** on
- **Si on le met sur off :** poids final 532 g (+6,8 %) ; FCR 1,12 ; O₂ minimum 5,6 mg/L ; électricité 5,14 kWh/kg ; marge 2548
- **Place dans le code :** défini `fish.py:251` ; utilisé `fish.py:487`

#### `fish.meals_per_day` ⚙️

- **À quoi il sert :** Nombre de repas par jour.
- **Valeur dans l'app :** 3 ; plage de l'app : 1,5 à 4,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 2 repas par jour courants au-delà de 20 g
- **Référence :** [FAO, conduite de l'alimentation du tilapia](https://www.fao.org/fishery/docs/CDrom/T583/root/03.pdf)
- **Au minimum (1,5) :** valeur refusée par l'app (meals_per_day=1.5 : 2 à 5 repas/j uniquement)
- **Au maximum (4,5) :** poids final 513 g (+3 %) ; marge 2282
- **Place dans le code :** défini `fish.py:252` ; utilisé `fish.py:344`, `345`, `488`, `489`

#### `fish.meal_hours` ⚙️

- **À quoi il sert :** Heures des repas.
- **Valeur dans l'app :** (8.0, 12.5, 17.0)
- **Plage publiée :** 2 repas par jour courants au-delà de 20 g
- **Référence :** [FAO, conduite de l'alimentation du tilapia](https://www.fao.org/fishery/docs/CDrom/T583/root/03.pdf)
- **Effet :** déplace les baisses d'oxygène dans la journée ; vide = horaires automatiques
- **Place dans le code :** défini `fish.py:253` ; utilisé `fish.py:488`, `489`

#### `fish.meal_dur_h` 🟡

- **À quoi il sert :** Durée d'un repas (h).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 35 min avec 4 repas par jour ; 70 min avec 2 repas (résumé de recherche seulement)
- **Référence :** [Fréquence des repas du tilapia du Nil, mémoire NMBU](https://nmbu.brage.unit.no/nmbu-xmlui/handle/11250/227029)
- **Livre, thèses et article lus :** moins de 1 h par repas, 2 repas par jour ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:254` ; utilisé `fish.py:490`
- **À savoir :** L'app utilise 30 min.

#### `fish.k_gut_d` ✅

- **À quoi il sert :** Vitesse de vidange de l'intestin (1/j).
- **Valeur dans l'app :** 4 ; plage de l'app : 2 à 6 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 80 % vidé en 6 à 9 h (soit 4,3 à 6,4/j) ; vidange complète en 7 h à 28 °C
- **Référence :** [Vidange de l'estomac et retour de l'appétit](https://www.researchgate.net/publication/44843221_Effect_of_feeding_frequency_on_gastric_evacuation_and_the_return_of_appetite_in_tilapia_Oreochromis_niloticus_L)
- **Au minimum (2) :** poids final 522 g (+4,8 %) ; O₂ minimum 4,9 mg/L ; électricité 5,26 kWh/kg ; marge 2413
- **Au maximum (6) :** poids final 462 g (−7,3 %) ; FCR 1,23 ; O₂ minimum 4,4 mg/L ; électricité 6 kWh/kg ; marge 1651
- **Place dans le code :** défini `fish.py:255` ; utilisé `fish.py:485`

#### `fish.q10_gut` 🟡

- **À quoi il sert :** Effet de la température sur la digestion (Q10).
- **Valeur dans l'app :** 1,9 ; plage de l'app : 0,95 à 2,85 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,7 (résumé de recherche seulement)
- **Référence :** [Vidange de l'estomac d'un poisson plat, qui cite 1,7 pour le tilapia du Nil](https://www.maxapress.com/article/doi/10.1155/2024/1803613)
- **Au minimum (0,95) :** aucun effet visible
- **Au maximum (2,85) :** aucun effet visible
- **Place dans le code :** défini `fish.py:256` ; utilisé `fish.py:485`
- **À savoir :** L'équation 2.6 du référentiel consolidé (e^0,062T) donne 1,86.

#### `fish.t_ref_gut` 📐

- **À quoi il sert :** Température de référence de la digestion (°C).
- **Valeur dans l'app :** 28 ; plage de l'app : 23 à 33 (exploratoire ±5 °C (non validée))
- **Au minimum (23) :** poids final 471 g (−5,5 %) ; FCR 1,21 ; électricité 5,88 kWh/kg ; marge 1762
- **Au maximum (33) :** poids final 513 g (+3 %) ; marge 2291
- **Place dans le code :** défini `fish.py:257` ; utilisé `fish.py:485`

#### `fish.R_stom_max` ❌

- **À quoi il sert :** Capacité de l'estomac (g d'aliment/g de poisson).
- **Valeur dans l'app :** 0,06 ; plage de l'app : 0,03 à 0,09 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,0127 à 200 g et 0,0196 à 10 g (plus gros repas pris en une fois) (résumé de recherche seulement)
- **Référence :** [Nawwab 1987, thèse, université de Stirling, prise alimentaire du tilapia du Nil](https://www.storre.stir.ac.uk/handle/1893/31334)
- **Référentiel du projet :** 0,2 g MS/g/j ; plage [0,15 ; 0,25] g MS/g/j ; littérature, preuve B. Source : R2 M2 — Jobling (1995) ; capacité stomacale journalière
- **Au minimum (0,03) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,09) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:268` ; utilisé `fish.py:493`, `539`
- **À savoir :** hors plage exprès. Avec 0,02, l'essai de nurserie (0,66 g au départ) finit 53 % trop bas ; les six autres essais, à partir de 10 g, ne changent pas entre 0,02 et 0,06. Aucune mesure publiée sous 10 g.

#### `fish.feed_plan_on` ⚙️

- **À quoi il sert :** Ration et protéines suivent la table selon le poids.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 1 ; littérature, preuve B. Source : FAO AFFRIS Nile tilapia Table 25 / 26b (Orachunwong 2001) — 1 = ration selon le poids (30 -> 1,5 %/j) et proteine par stade ; 0 = ration constante (historique)
- **Si on le met sur off :** poids final 519 g (+4,1 %) ; survie 95,3 % ; FCR 1,26 ; O₂ minimum 3,8 mg/L ; nitrite max 0,639 ; nitrate final 396 ; MES moyennes 287 ; eau 93,4 m³ ; marge 1873
- **Place dans le code :** défini `fish.py:291` ; utilisé `fish.py:440`

#### `fish.ration_const` ⚙️

- **À quoi il sert :** Ration fixe si feed_plan_on = off (g/g de poisson/j).
- **Valeur dans l'app :** 0,03 ; plage de l'app : 0,015 à 0,045 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 3–5 %/j à 30 g ; 1,5–2 % au-delà de 250 g
- **Référence :** [FAO, conduite de l'alimentation du tilapia](https://www.fao.org/fishery/docs/CDrom/T583/root/03.pdf)
- **Articles lus :** 2,0 à 1,3 % du poids par jour de 72 à 315 g ; 3 à 2 % de 11 à 33 g ; 12,7 % (0,5–5 g), 6,8 % (5–10 g), 5,95 % (10–20 g) ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 2](https://doi.org/10.1155/are/6748659) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Au minimum (0,015) :** aucun effet visible
- **Au maximum (0,045) :** aucun effet visible
- **Place dans le code :** défini `fish.py:292` ; utilisé `fish.py:444`

#### `fish.cp_const` ⚙️

- **À quoi il sert :** Protéines fixes si feed_plan_on = off.
- **Valeur dans l'app :** 0,31 ; plage de l'app : 0,155 à 0,465 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 35 % (20–40 g) ; 25–32 % en grossissement
- **Référence :** [Besoin en protéines selon le poids](https://www.sciencedirect.com/science/article/abs/pii/S0044848609008849)
- **Articles lus :** 40 puis 32 % (72–315 g) ; 30 % (12–260 g) ; 45 % puis 36 % (0,7–19 g) ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Au minimum (0,155) :** aucun effet visible
- **Au maximum (0,465) :** aucun effet visible
- **Place dans le code :** défini `fish.py:293` ; utilisé `fish.py:445`

#### `fish.cp_scale` ⚙️

- **À quoi il sert :** Multiplie les protéines de la table (1 = table).
- **Valeur dans l'app :** 1 ; plage de l'app : 0,85 à 1,15 (curseur du tableau de bord)
- **Plage publiée :** 35 % (20–40 g) ; 25–32 % en grossissement
- **Référence :** [Besoin en protéines selon le poids](https://www.sciencedirect.com/science/article/abs/pii/S0044848609008849)
- **Articles lus :** 40 puis 32 % (72–315 g) ; 30 % (12–260 g) ; 45 % puis 36 % (0,7–19 g) ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Au minimum (0,85) :** poids final 388 g (−22 %) ; FCR 1,33 ; nitrate final 563 ; bicarbonate 351 kg ; électricité 7,11 kWh/kg ; marge 977
- **Au maximum (1,15) :** poids final 595 g (+19 %) ; FCR 1,08 ; nitrate final 941 ; MES moyennes 262 ; bicarbonate 609 kg ; électricité 4,66 kWh/kg ; marge 3085
- **Place dans le code :** défini `fish.py:294` ; utilisé `fish.py:358`, `442`, `445`

### 3.9 Poisson : aliment et digestion

#### `fish.beta_COD_feed` 🟡

- **À quoi il sert :** DCO par g d'aliment.
- **Valeur dans l'app :** 1,35 ; plage de l'app : 0,675 à 2,025 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** environ 1 (Nijhof 1994, cité) ; environ 1,2 calculé ici pour 32 % de protéines, 6 % de graisses et 45 % de glucides, avec 1,66, 2,78 et 1,19 g DCO/g (résumé de recherche seulement)
- **Référence :** [Thèse de Wageningen, DCO de l’aliment et des nutriments](https://edepot.wur.nl/311243)
- **Référentiel du projet :** 1,35 g COD/g MS ; plage [1,2 ; 1,5] g COD/g MS ; littérature, preuve B. Source : R2 M3 — Timmons & Ebeling (2010)
- **Au minimum (0,675) :** poids final 484 g (−2,9 %) ; O₂ minimum 6 mg/L ; marge 1942
- **Au maximum (2,025) :** poids final 512 g (+2,7 %) ; O₂ minimum 3,6 mg/L ; MES moyennes 269
- **Place dans le code :** défini `fish.py:143` ; utilisé `fish.py:655`, `656`, `657`
- **À savoir :** 1,35 est un peu haut. Le calcul dépend de l'étiquette de l'aliment : plus de graisse donne plus de DCO.

#### `fish.beta_COD_feces` 🟡

- **À quoi il sert :** DCO par g de fèces.
- **Valeur dans l'app :** 1,15 ; plage de l'app : 0,575 à 1,725 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,4 à 1,8 g DCO/g de matière sèche pour les boues d’élevage recirculé (résumé de recherche seulement)
- **Référence :** [Delaide et al. 2018, boues d’élevage recirculé](https://orbi.uliege.be/bitstream/2268/225286/1/N%c2%b0674%20-%20Delaide%202018.pdf)
- **Référentiel du projet :** 1,15 g COD/g MS ; plage [1 ; 1,3] g COD/g MS ; littérature, preuve B. Source : R2 M3 — Ebeling (2006)
- **Au minimum (0,575) :** poids final 441 g (−12 %) ; FCR 1,26 ; MES moyennes 183 ; électricité 6,27 kWh/kg ; marge 1407
- **Au maximum (1,725) :** poids final 547 g (+9,8 %) ; FCR 1,12 ; MES moyennes 315 ; électricité 5,04 kWh/kg ; marge 2694
- **Place dans le code :** défini `fish.py:144` ; utilisé `fish.py:654`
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
- **Place dans le code :** défini `fish.py:145` ; utilisé `fish.py:455`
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
- **Place dans le code :** défini `fish.py:146` ; utilisé `fish.py:454`, `engine.py:1015`, `1019`, `1025`

#### `fish.ADC_phos` ✅

- **À quoi il sert :** Part du phosphore de l'aliment que le poisson digère.
- **Valeur dans l'app :** 0,45 (avant : 0,75)
- **Plage publiée :** 0,41 à 0,49 sans phytase ; 0,64 à 0,65 avec phytase
- **Référence :** [Digestibilité, SciELO (sources de protéines)](https://www.scielo.br/j/rbz/a/dkf6DQRy7KYNWWzNMQtn6bd/?format=html&lang=en&ilang=en)
- **Livre, thèses et article lus :** le poisson garde 13 à 64 % du phosphore de l'aliment selon l'espèce (31 % chez le tilapia du Nil). C'est la part gardée, pas la part digérée. phosphore digéré à 41–44 % sans phytase, 64–65 % avec phytase : l'app est au-dessus des deux (21) (article 18 ; [article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,375) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Au maximum (1) :** (mesuré avec l'ancien modèle) aucun effet visible
- **Place dans le code :** défini `fish.py:147` ; utilisé `fish.py:663`
- **À savoir :** Avant : 0,75. Avec un aliment à phytase, mettre 0,65.

#### `fish.P_excr_alk_eq_mol` ⚙️

- **À quoi il sert :** Alcalinité rendue par mole de phosphore excrété ; 0 = le phosphore acidifie l'eau.
- **Valeur dans l'app :** 1 ; plage de l'app : 0,5 à 1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Origine :** chimie : 1 mole de H₂PO₄⁻ compte pour 1 équivalent dans le calcul du pH ; ce n'est pas une valeur à caler
- **Au minimum (0,5) :** aucun effet visible
- **Au maximum (1,5) :** aucun effet visible
- **Place dans le code :** défini `fish.py:148` ; utilisé `fish.py:767`

#### `fish.DE_pellet_sp` ✅

- **À quoi il sert :** Énergie digestible de l'aliment (kJ/g).
- **Valeur dans l'app :** 14,2 ; plage de l'app : 7,1 à 21,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 13,4 à 14,2 kJ/g (3,2 et 3,4 kcal/g) pour deux aliments à 33 % de protéines (résumé de recherche seulement)
- **Référence :** [Litaiff et al. 2023, aliments à 33 % de protéines pour juvéniles de tilapia](https://www.scielo.br/j/cab/a/vQTLbDjHWYft9MHv5mswgpK/?lang=en)
- **Livre, thèses et article lus :** 15,0 à 15,8 kJ/g de matière sèche, soit environ 13,7 à 14,5 par g d'aliment (calcul fait ici) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Référentiel du projet :** 14,2 kJ/g MS ; plage [13,5 ; 15] kJ/g MS ; littérature, preuve B. Source : R2 M2 — Van Trung (2011) ; énergie digestible du granulé
- **Au minimum (7,1) :** poids final 140 g (−72 %) ; survie 94,5 % ; FCR 2,13 ; O₂ minimum 5,4 mg/L ; nitrate final 594 ; MES moyennes 182 ; bicarbonate 354 kg ; électricité 19,8 kWh/kg ; marge −1356
- **Au maximum (21,3) :** poids final 535 g (+7,3 %) ; FCR 1,14 ; électricité 5,17 kWh/kg ; marge 2503
- **Place dans le code :** défini `fish.py:150` ; utilisé `fish.py:453`, `engine.py:1023`
- **À savoir :** 14,2 est la valeur du plus riche des deux aliments. Remplacez-la par celle de votre fabricant.

#### `fish.P_feed` 🟡

- **À quoi il sert :** Phosphore de l'aliment (g P/g).
- **Valeur dans l'app :** 0,01 ; plage de l'app : 0,005 à 0,015 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** besoin de l’alevin : 1,10 % de phosphore total (essai de 0,55 à 1,59 %) (résumé de recherche seulement)
- **Référence :** [Ribeiro et al. 2006, phosphore total chez l’alevin de tilapia](https://doaj.org/article/892960e2259a4004b0557a531c6a26a4)
- **Référentiel du projet :** 0,01 g P/g MS ; plage [0,005 ; 0,02] g P/g MS ; littérature, preuve B. Source : NRC (2011) — teneur en phosphore total d'un aliment tilapia standard (~1,0 % MS) — phosphore total ingéré avec le granulé ; le refus suit la composition de water.s_s (I_P_SS)
- **Au minimum (0,005) :** aucun effet visible
- **Au maximum (0,015) :** aucun effet visible
- **Place dans le code :** défini `fish.py:164` ; utilisé `fish.py:456`
- **À savoir :** C'est un besoin, pas la composition d'un aliment du commerce. Lisez l'étiquette de votre aliment.

#### `fish.f_ash_feed` ⚙️

- **À quoi il sert :** Cendres de l'aliment.
- **Valeur dans l'app :** 0,09 ; plage de l'app : 0,045 à 0,135 (exploratoire ×0,5–×1,5 (non validée))
- **Référentiel du projet :** 0,09 g MS min/g MS aliment ; plage [0,05 ; 0,15] g MS min/g MS aliment ; littérature, preuve B. Source : fraction minérale (cendres) du granulé, NRC (2011) — F_ash = (ingéré + refusé)·f_ash_feed vers water.x_min ; non mesurée sur ce bassin
- **Au minimum (0,045) :** poids final 511 g (+2,5 %) ; MES moyennes 205 ; marge 2239
- **Au maximum (0,135) :** poids final 489 g (−1,9 %) ; MES moyennes 270
- **Place dans le code :** défini `fish.py:166` ; utilisé `fish.py:457`, `engine.py:1012`
- **À savoir :** À lire sur l'étiquette du sac.

#### `fish.f_C_feed` ⚙️

- **À quoi il sert :** Carbone de l'aliment (g C/g).
- **Valeur dans l'app :** 0,506 ; plage de l'app : 0,253 à 0,759 (exploratoire ×0,5–×1,5 (non validée))
- **Référentiel du projet :** 0,506 g C/g ; hypothèse, preuve C. Source : calage ADR-0008 : C = 0,375 x beta_COD_feed
- **Au minimum (0,253) :** aucun effet visible
- **Au maximum (0,759) :** aucun effet visible
- **Place dans le code :** défini `fish.py:167` ; utilisé `fish.py:458`
- **À savoir :** À lire sur l'étiquette du sac.

#### `fish.ne_on` ⚙️

- **À quoi il sert :** Calcul en énergie nette au lieu de l'énergie digestible.
- **Valeur dans l'app :** off
- **Si on le met sur on :** poids final 444 g (−11 %) ; FCR 1,24 ; électricité 6,21 kWh/kg ; marge 1502
- **Place dans le code :** défini `fish.py:189` ; utilisé `fish.py:480`, `568`, `591`, `engine.py:1024` et 1 autre ligne

#### `fish.ne_cp` ✅

- **À quoi il sert :** Énergie nette des protéines (kJ/g), mode énergie nette.
- **Valeur dans l'app :** 13,2 ; plage de l'app : 6,6 à 19,8 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** protéine 11,5 à 14,7 ; lipides 32,0 à 35,8 kJ/g
- **Référence :** [Énergie nette : amidon et fibres, Wageningen](https://research.wur.nl/en/publications/energy-utilisation-efficiencies-of-digestible-starch-and-non-star/) ; [Énergie nette selon la température](https://edepot.wur.nl/634101) ; [Schrama et al. 2018, énergie nette](https://www.researchgate.net/publication/323968457_Energy_efficiency_of_digestible_protein_fat_and_carbohydrate_utilisation_for_growth_in_rainbow_trout_and_Nile_tilapia)
- **Livre, thèses et article lus :** 11,5 kJ par g de protéine digestible ([article 23](https://doi.org/10.1017/S0007114518000259)) : l'app met 13,2, un peu au-dessus
- **Au minimum (6,6) :** aucun effet visible
- **Au maximum (19,8) :** aucun effet visible
- **Place dans le code :** défini `fish.py:190` ; utilisé `fish.py:125`, `571`, `engine.py:1019`
- **À savoir :** Valeurs exactes de l'étude de Wageningen (13,2 et 33,5).

#### `fish.ne_fat` ✅

- **À quoi il sert :** Énergie nette des lipides (kJ/g).
- **Valeur dans l'app :** 33,5 ; plage de l'app : 16,75 à 50,25 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** protéine 11,5 à 14,7 ; lipides 32,0 à 35,8 kJ/g
- **Référence :** [Énergie nette : amidon et fibres, Wageningen](https://research.wur.nl/en/publications/energy-utilisation-efficiencies-of-digestible-starch-and-non-star/) ; [Énergie nette selon la température](https://edepot.wur.nl/634101) ; [Schrama et al. 2018, énergie nette](https://www.researchgate.net/publication/323968457_Energy_efficiency_of_digestible_protein_fat_and_carbohydrate_utilisation_for_growth_in_rainbow_trout_and_Nile_tilapia)
- **Livre, thèses et article lus :** 35,8 kJ par g de lipides digestibles ([article 23](https://doi.org/10.1017/S0007114518000259)) : l'app est un peu au-dessous
- **Au minimum (16,75) :** aucun effet visible
- **Au maximum (50,25) :** aucun effet visible
- **Place dans le code :** défini `fish.py:191` ; utilisé `fish.py:125`, `572`, `engine.py:1020`
- **À savoir :** Valeurs exactes de l'étude de Wageningen (13,2 et 33,5).

#### `fish.ne_starch` ✅

- **À quoi il sert :** Énergie nette de l'amidon (kJ/g).
- **Valeur dans l'app :** 12,5 ; plage de l'app : 6,25 à 18,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** glucides 10,6 à 11,3 ; efficacité de l'amidon 73 % (soit 12,6 kJ/g)
- **Référence :** [Énergie nette : amidon et fibres, Wageningen](https://research.wur.nl/en/publications/energy-utilisation-efficiencies-of-digestible-starch-and-non-star/) ; [Schrama et al. 2018, énergie nette](https://www.researchgate.net/publication/323968457_Energy_efficiency_of_digestible_protein_fat_and_carbohydrate_utilisation_for_growth_in_rainbow_trout_and_Nile_tilapia)
- **Livre, thèses et article lus :** 11,3 kJ par g de glucides digestibles, amidon et fibres ensemble ([article 23](https://doi.org/10.1017/S0007114518000259))
- **Au minimum (6,25) :** aucun effet visible
- **Au maximum (18,75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:192` ; utilisé `fish.py:126`, `573`, `engine.py:1021`

#### `fish.ne_nsp` ✅

- **À quoi il sert :** Énergie nette des fibres (kJ/g).
- **Valeur dans l'app :** 0,9 ; plage de l'app : 0,45 à 1,35 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** efficacité des fibres 5 % (soit 0,9 kJ/g)
- **Référence :** [Énergie nette : amidon et fibres, Wageningen](https://research.wur.nl/en/publications/energy-utilisation-efficiencies-of-digestible-starch-and-non-star/)
- **Au minimum (0,45) :** aucun effet visible
- **Au maximum (1,35) :** aucun effet visible
- **Place dans le code :** défini `fish.py:193` ; utilisé `fish.py:127`, `574`, `engine.py:1022`

#### `fish.starch_frac_nfe` 🟡

- **À quoi il sert :** Part d'amidon dans l'extractif non azoté.
- **Valeur dans l'app :** 0,68 ; plage de l'app : 0,34 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,39 à 0,41 dans un aliment riche en fibres (article lu)
- **Livre, thèses et article lus :** amidon et sucres = 39 à 41 % des glucides, dans un aliment choisi très riche en fibres. Un aliment courant en contient plus ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,34) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `fish.py:194` ; utilisé `fish.py:124`, `569`, `engine.py:1018`
- **À savoir :** À calculer avec la composition de votre aliment. Sert seulement en mode énergie nette.

#### `fish.ADC_Starch` ✅

- **À quoi il sert :** Digestibilité de l'amidon.
- **Valeur dans l'app :** 0,962 ; plage de l'app : 0,481 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 98 % (article lu)
- **Livre, thèses et article lus :** amidon digéré à 98,1–98,5 % ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,481) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `fish.py:195` ; utilisé `fish.py:126`, `573`, `engine.py:1021`
- **À savoir :** Sert seulement en mode énergie nette.

#### `fish.ADC_NSP` ✅

- **À quoi il sert :** Digestibilité des fibres.
- **Valeur dans l'app :** 0,243 ; plage de l'app : 0,1215 à 0,3645 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 24,3 % en moyenne sur 95 cas ; 23 à 73 % dans un essai (résumé de recherche seulement)
- **Référence :** [Glucides chez le tilapia, méta-analyse](https://agris.fao.org/search/en/records/64746aec2d3f560f80a86628) ; [Amidon ou fibres chez le tilapia du Nil, Wageningen](https://research.wur.nl/en/publications/the-effect-of-type-of-carbohydrate-starch-vs-nonstarch-polysaccha)
- **Livre, thèses et article lus :** fibres digérées à 27,3–28,6 % ; 33,6–38,4 % avec enzymes ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0,1215) :** aucun effet visible
- **Au maximum (0,3645) :** aucun effet visible
- **Place dans le code :** défini `fish.py:196` ; utilisé `fish.py:127`, `574`, `engine.py:1022`
- **À savoir :** Sert seulement en mode énergie nette.

#### `fish.fat_pellet` ⚙️

- **À quoi il sert :** Lipides de l'aliment.
- **Valeur dans l'app :** 0,06 ; plage de l'app : 0,03 à 0,09 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,03) :** aucun effet visible
- **Au maximum (0,09) :** aucun effet visible
- **Place dans le code :** défini `fish.py:200` ; utilisé `fish.py:459`, `engine.py:1009`
- **À savoir :** À lire sur l'étiquette du sac.

#### `fish.carb_pellet` ⚙️

- **À quoi il sert :** Glucides de l'aliment ; négatif = calculés par différence.
- **Valeur dans l'app :** −1 ; plage de l'app : −0,5 à −1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Effet :** négatif = calculés par différence. Plus de glucides : plus d'énergie digestible, mais bien moins efficace que les lipides
- **Place dans le code :** défini `fish.py:201` ; utilisé `fish.py:460`, `engine.py:1009`
- **À savoir :** À lire sur l'étiquette du sac.

#### `fish.fiber_pellet` ⚙️

- **À quoi il sert :** Fibres de l'aliment.
- **Valeur dans l'app :** 0,05 ; plage de l'app : 0,025 à 0,075 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,025) :** aucun effet visible
- **Au maximum (0,075) :** aucun effet visible
- **Place dans le code :** défini `fish.py:202` ; utilisé `fish.py:470`, `engine.py:1013`
- **À savoir :** À lire sur l'étiquette du sac.

#### `fish.moisture_pellet` ⚙️

- **À quoi il sert :** Humidité de l'aliment.
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum (0,05) :** aucun effet visible
- **Au maximum (0,15) :** aucun effet visible
- **Place dans le code :** défini `fish.py:203` ; utilisé `fish.py:471`, `engine.py:1013`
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
- **Place dans le code :** défini `fish.py:204` ; utilisé `fish.py:461`, `engine.py:1016`, `1020`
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
- **Place dans le code :** défini `fish.py:205` ; utilisé `fish.py:462`, `engine.py:1017`
- **À savoir :** Comparaison indirecte : pas de coefficient publié trouvé pour un aliment complet.

#### `fish.probiotic_adc_gain` 🟡

- **À quoi il sert :** Gain de digestion avec probiotique à pleine dose.
- **Valeur dans l'app :** 0,04 ; plage de l'app : 0 à 0,3 (curseur du tableau de bord)
- **Plage publiée :** effets positifs mais variables
- **Référence :** [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Maas et al. 2021, probiotique et enzymes en eau claire](https://doi.org/10.1016/j.aquaculture.2020.736226) ; [Asha et al. 2024, trois produits du commerce en biofloc](https://doi.org/10.3390/biology13050299)
- **Livre, thèses et article lus :** *Bacillus* : lipides mieux digérés (87,1 → 89,8 %), protéine non (89,1 → 89,0 %) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (0) :** aucun effet visible
- **Au maximum (0,3) :** aucun effet visible
- **Place dans le code :** défini `fish.py:238` ; utilisé `fish.py:472`
- **À savoir :** Vingt-six essais sur tilapia reçus le 30 décembre 2026 ; voir `CATALOGUE_ETUDES_PROBIOTIQUES.md`. Sur les 26, **quinze montrent un gain de croissance ou de conversion, et huit n'en montrent aucun** : S010 (trois souches, aucun écart de poids final), S012 (*Cetobacterium* 10⁸ UFC/g, aucun écart), S016 (aucun écart après quatre semaines), S021 (croissance légèrement plus faible que le témoin), S020 (biofloc) et S011 (RAS). Les essais les plus favorables (S013 : conversion 0,7 contre 1,4 ; S003 : poids +9,9 %) sont en bacs d'aquarium ; **les trois essais menés en biofloc ou en RAS ne montrent aucun gain**. Un gain de 4 % reste donc le haut de ce que l'élevage réel soutient, et zéro serait défendable en biofloc. Maas 2021 (lu en entier) : indice de conversion 1,33 → 1,25 en eau claire, croissance +5,5 % ; Asha 2024 : écarts d'indice non significatifs entre trois produits.  Voir REFERENCES.md, sources 11 à 20.

### 3.10 Poisson : énergie, protéines et croissance

Ce que devient l'aliment digéré : entretien, puis chair.

#### `fish.Q_ox` 📐

- **À quoi il sert :** Énergie par g d'O2 consommé (kJ/g).
- **Valeur dans l'app :** 13,56 ; plage de l'app : 6,78 à 20,34 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 13,56 kJ/g O₂ : valeur classique de l'oxycalorimétrie
- **Référentiel du projet :** 13,56 kJ/g O2 ; plage [13 ; 14] kJ/g O2 ; littérature, preuve A. Source : R2 M1 — Brett & Groves (1979)
- **Au minimum (6,78) :** poids final 495 g (−0,63 %) ; O₂ minimum 5,6 mg/L
- **Au maximum (20,34) :** O₂ minimum 4,4 mg/L
- **Place dans le code :** défini `fish.py:151` ; utilisé `fish.py:700`, `701`
- **À savoir :** Valeur connue des manuels ; aucun article ouvert pendant cette recherche ne la confirme.

#### `fish.RQ` ✅

- **À quoi il sert :** Quotient respiratoire (CO2 produit / O2 consommé).
- **Valeur dans l'app :** 0,83 ; plage de l'app : 0,415 à 1,245 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,85 supposé en RAS ; proche de 1,0 mesuré chez T. mossambica bien oxygéné
- **Référence :** [Modèle de RAS (RQ supposé 0,85)](https://doi.org/10.3390/su18084104) ; [Quotient respiratoire de Tilapia mossambica](https://link.springer.com/article/10.1007/BF00347950)
- **Référentiel du projet :** 0,83 mol CO2/mol O2 ; plage [0,8 ; 0,87] mol CO2/mol O2 ; littérature, preuve A. Source : R2 M3 — Brett & Groves (1979) ; RQ proteines, aliment 36% PB
- **Au minimum (0,415) :** aucun effet visible
- **Au maximum (1,245) :** aucun effet visible
- **Place dans le code :** défini `fish.py:152` ; utilisé `fish.py:723`

#### `fish.a_E` ✅

- **À quoi il sert :** Énergie d'entretien : ce que le poisson brûle sans grossir (kJ par g^0,8 et par jour).
- **Valeur dans l'app :** **0,28** ; plage de l'app : 0,22 à 0,35 (littérature). Avant la correction du 28 décembre 2026 : 0,20, plage 0,1 à 0,3
- **Plage publiée :** 54,7 à 64,1 kJ/kg⁰·⁸/j (trois études) ; 55,5 ; 79,1 (étude 2021) ; 51 à 24 °C et 83 à 32 °C, soit environ 65 à 28 °C (résumé de recherche seulement)
- **Référence :** [Aquaculture 533 (2021), énergie d'entretien](https://edepot.wur.nl/537365) ; [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions) ; [Température et énergie chez le tilapia du Nil, Wageningen](https://edepot.wur.nl/634101)
- **Livre, thèses et article lus :** 75,0 à 86,3 kJ/kg⁰·⁸/j selon l'aliment, moyenne 79,1, soit 0,30 à 0,34 dans l'unité de l'app ; autres études citées : 54,7 à 64,1, et jusqu'à 103 avec beaucoup de fibres. Mesuré sur l'énergie métabolisable, l'app compte sur l'énergie digestible ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226)) ; 56 à 89 kJ/kg⁰·⁸/j, moyenne **71**, sur 8 essais de tilapia entre 26,9 et 28,3 °C, soit 0,22 à 0,35 dans l'unité de l'app, moyenne **0,28** ([article 23](https://doi.org/10.1017/S0007114518000259)) ; 96 avec de l'amidon et 110 avec des fibres, à 28 °C (thèse 24). Ces deux sources comptent en énergie digestible, comme l'app : la comparaison est directe
- **Référentiel du projet :** 0,24 kJ/g^b_e/j ; plage [0,18 ; 0,24] kJ/g^b_e/j ; littérature, preuve D. Source : R2 M1 — Van Trung (2011) ; maintenance energetique (valeur source, pas de calibrage)
- **Au minimum (0,1) :** poids final 538 g (+7,9 %) ; FCR 1,13 ; électricité 5,15 kWh/kg ; marge 2548
- **Au maximum (0,3) :** poids final 413 g (−17 %) ; FCR 1,29 ; électricité 6,67 kWh/kg ; marge 1142
- **Essai à 0,221 :** poids final 484 g (−2,9 %) ; marge 1938. Avec carbone quotidien : poids final 632 g (−2,8 %) ; marge 2520
- **Essai à 0,255 :** poids final 457 g (−8,4 %) ; FCR 1,23 ; électricité 6,04 kWh/kg ; marge 1629. Avec carbone quotidien : poids final 599 g (−7,8 %) ; FCR 1,08 ; électricité 4,75 kWh/kg ; marge 2140
- **Essai à 0,315 :** poids final 397 g (−20 %) ; FCR 1,32 ; électricité 6,94 kWh/kg ; marge 967. Avec carbone quotidien : poids final 533 g (−18 %) ; FCR 1,14 ; nitrite max 0,722 ; nitrate final 188 ; électricité 5,32 kWh/kg ; marge 1392
- **Place dans le code :** défini `fish.py:153` ; utilisé `fish.py:584`, `engine.py:1054`
- **À savoir :** corrigé de 0,20 (50 kJ/kg⁰·⁸/j, sous presque toutes les mesures) à **0,28 (70 kJ/kg⁰·⁸/j)**, tout près de la moyenne de 71 de l'article 23. Les essais ci-dessus sont comparés à l'ancienne valeur 0,20. Une recherche donne aussi 25,9 kJ/kg⁰·⁸/j à 28 °C pour un modèle factoriel du tilapia, bien plus bas que tout le reste : non confirmé, article non lu.

#### `fish.b_e` ✅

- **À quoi il sert :** Besoin d'entretien : exposant du poids.
- **Valeur dans l'app :** 0,8 ; plage de l'app : 0,4 à 1,2 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,79 à 0,80
- **Référence :** [Aquaculture 533 (2021), énergie d'entretien](https://edepot.wur.nl/537365) ; [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions)
- **Référentiel du projet :** 0,8 ; plage [0,75 ; 0,85] ; littérature, preuve B. Source : R2 M1 — Van Trung (2011)
- **Au minimum (0,4) :** poids final 539 g (+8,2 %) ; FCR 1,13 ; électricité 5,13 kWh/kg ; marge 2561
- **Au maximum (1,2) :** poids final 27,3 g (−95 %) ; survie 93 % ; FCR 8,48 ; O₂ minimum 6 mg/L ; nitrate final 423 ; MES moyennes 156 ; bicarbonate 236 kg ; électricité 104 kWh/kg ; eau 2,21 m³ ; marge −2103
- **Place dans le code :** défini `fish.py:154` ; utilisé `fish.py:577`, `584`, `814`, `engine.py:1051` et 2 autres lignes

#### `fish.c_pump_maint` 🟡

- **À quoi il sert :** Surcoût d'entretien quand le poisson filtre beaucoup.
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** chez un autre poisson filtreur (menhaden), filtrer et digérer prennent 59 % de l'énergie dépensée (résumé de recherche seulement)
- **Référence :** [Coût de la filtration chez un poisson filtreur (menhaden)](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1980/784/durbin.pdf)
- **Référentiel consolidé :** 0,10 ; plage [0,05 ; 0,25], preuve C. Source : Cuenco 1985 (coût d'activité f_act, sens voisin)
- **Au minimum (0,05) :** poids final 503 g (+0,84 %)
- **Au maximum (0,15) :** poids final 494 g (−0,86 %)
- **Place dans le code :** défini `fish.py:155` ; utilisé `fish.py:578`, `584`
- **À savoir :** Espèce de mer qui nage sans arrêt : pas comparable directement. Le sens est le même : filtrer coûte de l'énergie.

#### `fish.a_P` ✅

- **À quoi il sert :** Perte de protéines d'entretien : coefficient.
- **Valeur dans l'app :** 0,00485 ; plage de l'app : 0,002425 à 0,007275 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,49 à 0,98 g/kg⁰·⁷/j
- **Référence :** [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions) ; [Israeli J. Aquaculture, besoins du tilapia](https://ija.scholasticahq.com/article/20354.pdf)
- **Référentiel du projet :** 0,00485 g/g^b_p/j ; plage [0,004 ; 0,006] g/g^b_p/j ; littérature, preuve D. Source : R2 M1 — Van Trung (2011) ; maintenance protéique
- **Au minimum (0,002425) :** poids final 555 g (+11 %) ; FCR 1,11 ; électricité 4,98 kWh/kg ; marge 2759
- **Au maximum (0,007275) :** poids final 434 g (−13 %) ; FCR 1,26 ; électricité 6,36 kWh/kg ; marge 1364
- **Place dans le code :** défini `fish.py:156` ; utilisé `fish.py:607`
- **À savoir :** 0,00485 par g⁰·⁷ = 0,61 g/kg⁰·⁷/j.

#### `fish.b_p` ✅

- **À quoi il sert :** Perte de protéines d'entretien : exposant du poids.
- **Valeur dans l'app :** 0,7 ; plage de l'app : 0,35 à 1,05 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,69 à 0,70
- **Référence :** [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions) ; [Israeli J. Aquaculture, besoins du tilapia](https://ija.scholasticahq.com/article/20354.pdf)
- **Référentiel du projet :** 0,7 ; plage [0,65 ; 0,75] ; littérature, preuve B. Source : R2 M1 — Van Trung (2011)
- **Au minimum (0,35) :** poids final 585 g (+17 %) ; FCR 1,08 ; électricité 4,72 kWh/kg ; marge 3126
- **Au maximum (1,05) :** poids final 104 g (−79 %) ; survie 94,8 % ; FCR 3,12 ; O₂ minimum 5,8 mg/L ; MES moyennes 188 ; bicarbonate 412 kg ; électricité 26,6 kWh/kg ; marge −2041
- **Place dans le code :** défini `fish.py:157` ; utilisé `fish.py:607`

#### `fish.k_g` ✅

- **À quoi il sert :** Efficacité de l'énergie pour la croissance.
- **Valeur dans l'app :** 0,64 ; plage de l'app : 0,32 à 0,96 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,61 à 0,68
- **Référence :** [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions) ; [Modèle nutritionnel, énergie et protéines du tilapia](https://www.researchgate.net/publication/251502754_Development_of_a_nutritional_model_to_define_the_energy_and_protein_requirements_of_tilapia_Oreochromis_niloticus)
- **Livre, thèses et article lus :** 0,645 avec de l'amidon, 0,584 avec des fibres, à 28 °C (thèse 24) : 0,64 est confirmé
- **Référentiel du projet :** 0,64 fraction ; plage [0,55 ; 0,7] fraction ; littérature, preuve B. Source : R2 M1 — Van Trung (2011) ; rendement DE->gain (valeur source, pas de calibrage)
- **Au minimum (0,32) :** poids final 193 g (−61 %) ; survie 94,8 % ; FCR 1,76 ; O₂ minimum 5,1 mg/L ; nitrate final 622 ; MES moyennes 190 ; bicarbonate 376 kg ; électricité 14,4 kWh/kg ; marge −871
- **Au maximum (0,96) :** poids final 519 g (+4,2 %) ; marge 2308
- **Place dans le code :** défini `fish.py:158` ; utilisé `fish.py:575`, `591`

#### `fish.k_p` 🟡

- **À quoi il sert :** Efficacité de la protéine digérée pour la croissance.
- **Valeur dans l'app :** 0,54 ; plage de l'app : 0,27 à 0,81 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,35 ; 0,47 ; 0,52 (0,33 à 0,80 selon le rapport protéine/énergie)
- **Référence :** [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions) ; [Israeli J. Aquaculture, besoins du tilapia](https://ija.scholasticahq.com/article/20354.pdf) ; [Modèle nutritionnel, énergie et protéines du tilapia](https://www.researchgate.net/publication/251502754_Development_of_a_nutritional_model_to_define_the_energy_and_protein_requirements_of_tilapia_Oreochromis_niloticus)
- **Livre, thèses et article lus :** 0,50 et 0,53 sans enzymes, 0,60 et 0,61 avec, calculé ici avec l'entretien de l'app (`a_P`). Azote gardé / azote digéré, entretien compris : 41 à 49 % ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226)) ; efficacité de la protéine de 0,53 quand l'aliment a 16,6 g de protéine par MJ, puis baisse en ligne droite jusqu'à 0,32 à 27,4 g/MJ (thèse 24). 0,54 est donc près du maximum
- **Référentiel du projet :** 0,47 fraction ; plage [0,4 ; 0,55] fraction ; littérature, preuve B. Source : R2 M1 — Van Trung (2011) ; rendement DP→gain
- **Référentiel consolidé :** 0,47 ; plage [0,40 ; 0,55], preuve B (tableau 1.3), mais **0,53 en biofloc** (§ 2.3 ter)
- **Au minimum (0,27) :** poids final 158 g (−68 %) ; survie 94,7 % ; FCR 2,03 ; O₂ minimum 5,1 mg/L ; nitrate final 624 ; MES moyennes 187 ; bicarbonate 376 kg ; électricité 17,5 kWh/kg ; marge −1256
- **Au maximum (0,81) :** poids final 664 g (+33 %) ; FCR 1,03 ; nitrate final 652 ; MES moyennes 279 ; électricité 4,18 kWh/kg ; eau 24,9 m³ ; marge 3986
- **Essai à 0,35 :** poids final 246 g (−51 %) ; survie 95,3 % ; FCR 1,64 ; O₂ minimum 4,9 mg/L ; MES moyennes 203 ; bicarbonate 425 kg ; électricité 11,2 kWh/kg ; marge −519. Avec carbone quotidien : poids final 347 g (−47 %) ; survie 95,6 % ; FCR 1,36 ; nitrate final 236 ; bicarbonate 214 kg ; électricité 8,07 kWh/kg ; eau 100 m³ ; marge −427
- **Essai à 0,47 :** poids final 400 g (−20 %) ; FCR 1,3 ; électricité 6,89 kWh/kg ; marge 1030. Avec carbone quotidien : poids final 549 g (−16 %) ; FCR 1,11 ; nitrate final 194 ; électricité 5,17 kWh/kg ; marge 1642
- **Essai à 0,52 :** poids final 471 g (−5,5 %) ; électricité 5,86 kWh/kg ; marge 1797. Avec carbone quotidien : poids final 624 g (−4 %) ; marge 2445
- **Place dans le code :** défini `fish.py:159` ; utilisé `fish.py:610`, `824`
- **À savoir :** 0,54 est au-dessus des trois valeurs centrales : le poisson transforme trop bien la protéine.

#### `fish.a_ED` ✅

- **À quoi il sert :** Énergie contenue dans le poisson, valeur de base (kJ/g). Sert au poisson mort et, si `ed_inc_const` = 0, à la croissance.
- **Valeur dans l'app :** 5,37 ; plage de l'app : 2,685 à 8,055 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** de 5,4 à 10 kJ/g quand le poids monte, de 0,01 à 1470 g ; poissons maigres : 4,1 à 5,3 (résumé de recherche seulement)
- **Référence :** [Composition du tilapia du Nil élevé en eau recyclée](https://www.researchgate.net/publication/375641831_Growth_Performance_and_Biochemical_Composition_of_Nile_Tilapia_Oreochromis_niloticus_Reared_in_Membrane_Bioreactor_Treated_Wastewater) ; [Van Trung et al. 2011, modèle nutritionnel du tilapia](https://www.researchgate.net/publication/251502754_Development_of_a_nutritional_model_to_define_the_energy_and_protein_requirements_of_tilapia_Oreochromis_niloticus)
- **Référentiel du projet :** 5,37 kJ/g ; plage [4,8 ; 5,8] kJ/g ; littérature, preuve B. Source : R2 M1 — Van Trung (2011) ; densité énergétique corporelle
- **Au minimum (2,685) :** aucun effet visible
- **Au maximum (8,055) :** aucun effet visible
- **Place dans le code :** défini `fish.py:160` ; utilisé `fish.py:587`, `588`, `engine.py:1027`
- **À savoir :** 5,37 est la valeur publiée pour les plus petits poissons.

#### `fish.b_ED` 🟡

- **À quoi il sert :** Énergie contenue dans le poisson, hausse avec le poids. Même usage que `a_ED`.
- **Valeur dans l'app :** 0,0055 ; plage de l'app : 0,00275 à 0,00825 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** de 5,4 à 10 kJ/g entre 0,01 et 1470 g (résumé de recherche seulement)
- **Référence :** [Van Trung et al. 2011, modèle nutritionnel du tilapia](https://www.researchgate.net/publication/251502754_Development_of_a_nutritional_model_to_define_the_energy_and_protein_requirements_of_tilapia_Oreochromis_niloticus)
- **Référentiel du projet :** 0,0055 kJ/g^2 ; plage [0,004 ; 0,007] kJ/g^2 ; littérature, preuve B. Source : R2 M1 — Van Trung (2011)
- **Au minimum (0,00275) :** aucun effet visible
- **Au maximum (0,00825) :** aucun effet visible
- **Place dans le code :** défini `fish.py:161` ; utilisé `fish.py:587`, `588`, `engine.py:1027`
- **À savoir :** L'app donne 8,1 kJ/g à 500 g, dans la plage, mais 13,5 à 1470 g, au-dessus. Correct pour une récolte jusqu'à environ 800 g.

#### `fish.PD_fish` 🟡

- **À quoi il sert :** Part de protéines dans le poisson.
- **Valeur dans l'app :** 0,149 ; plage de l'app : 0,0745 à 0,2235 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,138 + 0,000037 × poids (g) ; 0,149–0,163 ; 0,167
- **Référence :** [Composition du tilapia en cages selon le poids](https://www.researchgate.net/publication/276156794_Length-weight_relationship_and_prediction_equations_of_body_composition_for_growing-finishing_cage-farmed_Nile_tilapia) ; [Israeli J. Aquaculture, besoins du tilapia](https://ija.scholasticahq.com/article/20354.pdf)
- **Articles lus :** 50 à 55 % de protéines dans la matière sèche, 67 à 73 % d'eau, soit environ 15 à 18 % du poids frais (calcul fait ici) ([article 11](https://doi.org/10.1155/anu/5868806))
- **Livre, thèses et article lus :** 15,1 à 15,3 % de protéines dans le poisson frais ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Référentiel du projet :** 0,16 g protéine/g ; plage [0,15 ; 0,18] g protéine/g ; littérature, preuve B. Source : R2 M1 — Lupatsch (2010) ; teneur protéines poids vif
- **Référentiel consolidé :** 0,16 ; plage [0,15 ; 0,18], preuve B (tableau 1.3), mais **0,15 en biofloc** (§ 2.3 ter)
- **Au minimum (0,0745) :** poids final 664 g (+33 %) ; FCR 1,03 ; nitrate final 993 ; MES moyennes 284 ; bicarbonate 709 kg ; électricité 4,2 kWh/kg ; eau 26,2 m³ ; marge 3779
- **Au maximum (0,2235) :** poids final 257 g (−48 %) ; survie 95,3 % ; FCR 1,61 ; O₂ minimum 4,9 mg/L ; nitrate final 545 ; MES moyennes 203 ; bicarbonate 334 kg ; électricité 10,7 kWh/kg ; marge −339
- **Essai à 0,167 :** poids final 417 g (−16 %) ; FCR 1,28 ; nitrate final 681 ; électricité 6,61 kWh/kg ; marge 1239. Avec carbone quotidien : poids final 564 g (−13 %) ; FCR 1,1 ; bicarbonate 172 kg ; électricité 5,03 kWh/kg ; marge 1903
- **Place dans le code :** défini `fish.py:162` ; utilisé `fish.py:611`, `614`, `676`, `677` et 2 autres lignes
- **À savoir :** 0,149 est dans la plage, côté bas. Une valeur basse fait grossir plus vite avec la même protéine.

#### `fish.PL_fish` ✅

- **À quoi il sert :** Part de lipides dans le poisson.
- **Valeur dans l'app :** 0,07 ; plage de l'app : 0,035 à 0,105 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,006 à 0,024 (chair) ; 0,093 + 0,000057 × poids (corps entier)
- **Référence :** [Composition du tilapia en cages selon le poids](https://www.researchgate.net/publication/276156794_Length-weight_relationship_and_prediction_equations_of_body_composition_for_growing-finishing_cage-farmed_Nile_tilapia)
- **Au minimum (0,035) :** aucun effet visible
- **Au maximum (0,105) :** aucun effet visible
- **Place dans le code :** défini `fish.py:163` ; utilisé `engine.py:1028`

#### `fish.P_body` 🟡

- **À quoi il sert :** Phosphore du poisson (g P/g).
- **Valeur dans l'app :** 0,0045 ; plage de l'app : 0,00225 à 0,00675 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,0039 à 0,0096
- **Référence :** [Composition du tilapia, Sakon Nakhon](https://www.researchgate.net/publication/373573869_Analysis_of_the_Nile_Tilapia_fish's_Oreochromis_niloticus_L_proximate_composition_in_Sakon_Nakhon_province_Thailand_The_proximate_composition_of_Nile_Tilapia_fish_Oreochromis_niloticus_L)
- **Référentiel du projet :** 0,0045 g P/g ; plage [0,003 ; 0,0065] g P/g ; littérature, preuve B. Source : NRC (2011) — teneur en phosphore corporel du tilapia (4,0–5,0 g P/kg poids vif) — poids vif (comme PD_fish/N_body) ; vivant (p_ret) et transfert conservatif fish.body->solids (p_dead)
- **Au minimum (0,00225) :** aucun effet visible
- **Au maximum (0,00675) :** aucun effet visible
- **Place dans le code :** défini `fish.py:165` ; utilisé `fish.py:691`, `694`, `695`
- **À savoir :** 0,0045 est dans le bas de la plage.

#### `fish.q10_maint` ✅

- **À quoi il sert :** Effet de la température sur l'entretien (Q10).
- **Valeur dans l'app :** **1,8** ; plage de l'app : 1,5 à 2,0 (littérature). Avant la correction du 28 décembre 2026 : 1 (aucun effet)
- **Plage publiée :** 1,84 (entretien plus élevé de 63 % à 32 °C qu'à 24 °C, Q10 calculé ici) ; 1,79 (oxygène au repos, 18 à 38 °C) ; 1,5 à 2,0 (revue du genre, 25 à 35 °C) (résumés de recherche seulement)
- **Référence :** [Température et énergie chez le tilapia du Nil, Aquaculture, Wageningen](https://edepot.wur.nl/634101) ; [Adaptation à la température du tilapia du Nil, J. Thermal Biology 2022](https://doi.org/10.1016/j.jtherbio.2022.103206) ; [Revue du genre Oreochromis, J. Fish Biology 2019](https://onlinelibrary.wiley.com/doi/abs/10.1111/jfb.13945) ; [Consommation d'O₂ à 20 et 26 °C, Hokkaido](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/23635/29%282%29_P100-109.pdf)
- **Livre, thèses et article lus :** mesures à 20 et 26 °C, poisson au repos, Q10 calculé ici : environ 2,4 à 4 g ; 1,9 à 44 g ; 1,1 à 104 g ; aucun effet à 180 g ([article 25](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/23635/29%282%29_P100-109.pdf)). L'effet de la température est donc net chez l'alevin et faible, au repos, chez le gros poisson
- **Au minimum (1,5) :** entretien de 57 kJ/kg⁰·⁸/j à 23 °C et 82 à 32 °C (calcul). Effet sur le poids : pas encore mesuré
- **Au maximum (2,0) :** entretien de 49 kJ/kg⁰·⁸/j à 23 °C et 92 à 32 °C (calcul). Effet sur le poids : pas encore mesuré
- **Place dans le code :** défini `fish.py:181` ; utilisé `fish.py:582`
- **À savoir :** **corrigé de 1 à 1,8.** À 28 °C rien ne change. À 23 °C l'entretien baisse de 25 %, à 32 °C il monte de 27 %. L'article 25 dit le contraire pour les gros poissons (presque aucun effet au-dessus de 100 g), mais il s'arrête à 26 °C.

#### `fish.t_ref_maint` 📐

- **À quoi il sert :** Température de référence de l'entretien (°C).
- **Valeur dans l'app :** 28 ; plage de l'app : 23 à 33 (exploratoire ±5 °C (non validée))
- **Au minimum (23) :** aucun effet visible
- **Au maximum (33) :** aucun effet visible
- **Place dans le code :** défini `fish.py:182` ; utilisé `fish.py:582`

#### `fish.e_maint_ft_on` ⚙️

- **À quoi il sert :** L'entretien suit la courbe de température.
- **Valeur dans l'app :** off
- **Si on le met sur on :** aucun effet visible
- **À savoir :** à laisser sur off. `q10_maint` règle déjà l'effet de la température ; activer les deux le compterait deux fois.
- **Place dans le code :** défini `fish.py:183` ; utilisé `fish.py:583`

#### `fish.ed_inc_const` ✅

- **À quoi il sert :** Énergie nécessaire pour fabriquer 1 g de poisson (kJ/g).
- **Valeur dans l'app :** 6,5 ; plage de l'app : 6 à 6,8 (littérature (Xie et al. 1997 ; Lupatsch et al. 2010))
- **Plage publiée :** 6,7 kJ/g en moyenne
- **Référence :** [Israeli J. Aquaculture, besoins du tilapia](https://ija.scholasticahq.com/article/20354.pdf)
- **Livre, thèses et article lus :** 7,2 à 8,1 kJ gardés par g de croissance (calcul fait ici) : plus que l'app ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum (6) :** poids final 506 g (+1,5 %)
- **Au maximum (6,8) :** poids final 492 g (−1,3 %)
- **Place dans le code :** défini `fish.py:187` ; utilisé `fish.py:588`, `engine.py:1027`
- **À savoir :** Plage déjà fixée dans l'app d'après Xie 1997 et Lupatsch 2010.

#### `fish.fhp_ref` ✅

- **À quoi il sert :** Production de chaleur à jeun de référence.
- **Valeur dans l'app :** 41 ; plage de l'app : 20,5 à 61,5 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 27,6 à 24 °C et 54,4 à 32 °C, soit environ 39 à 28 °C (calcul fait ici) ; 30 dans l'équation d'énergie nette (résumé de recherche seulement)
- **Référence :** [Énergie nette : amidon et fibres, Wageningen](https://research.wur.nl/en/publications/energy-utilisation-efficiencies-of-digestible-starch-and-non-star/) ; [Nutriments et environnement chez le tilapia du Nil, Wageningen](https://research.wur.nl/en/publications/nutritional-value-of-macronutrients-for-nile-tilapia-environment-)
- **Livre, thèses et article lus :** 44 ± 7 kJ/kg⁰·⁸/j d'énergie nette d'entretien ([article 23](https://doi.org/10.1017/S0007114518000259)) : 41 est dans la plage
- **Au minimum (20,5) :** aucun effet visible
- **Au maximum (61,5) :** aucun effet visible
- **Place dans le code :** défini `fish.py:197` ; utilisé `fish.py:577`, `engine.py:1063`
- **À savoir :** L'app utilise 41 à 28 °C : proche de la mesure de Wageningen. Sert seulement en mode énergie nette.

#### `fish.q10_fhp` ✅

- **À quoi il sert :** Effet de la température sur la chaleur à jeun (Q10).
- **Valeur dans l'app :** 1,9 ; plage de l'app : 0,95 à 2,85 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 2,3 (27,6 kJ/kg⁰·⁸/j à 24 °C et 54,4 à 32 °C, Q10 calculé ici) ; 1,5 à 2,6 (O₂) (résumé de recherche seulement)
- **Référence :** [Consommation d'O₂ du tilapia du Nil à 20 et 26 °C, Hokkaido](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/23635/29%282%29_P100-109.pdf) ; [Nutriments et environnement chez le tilapia du Nil, Wageningen](https://research.wur.nl/en/publications/nutritional-value-of-macronutrients-for-nile-tilapia-environment-)
- **Livre, thèses et article lus :** environ 2,4 à 4 g ; 1,9 à 44 g ; 1,1 à 104 g, entre 20 et 26 °C, Q10 calculé ici ([article 25](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/23635/29%282%29_P100-109.pdf))
- **Au minimum (0,95) :** aucun effet visible
- **Au maximum (2,85) :** aucun effet visible
- **Place dans le code :** défini `fish.py:198` ; utilisé `fish.py:576`
- **À savoir :** Sert seulement en mode énergie nette.

#### `fish.t_ref_fhp` 📐

- **À quoi il sert :** Température de référence de la chaleur à jeun (°C).
- **Valeur dans l'app :** 28 ; plage de l'app : 23 à 33 (exploratoire ±5 °C (non validée))
- **Au minimum (23) :** aucun effet visible
- **Au maximum (33) :** aucun effet visible
- **Place dans le code :** défini `fish.py:199` ; utilisé `fish.py:576`

#### `fish.b_pump` ✅

- **À quoi il sert :** Filtration : exposant du poids.
- **Valeur dans l'app :** 0,78 ; plage de l'app : 0,39 à 1,17 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 641 mg C/kg/h à 26 mg C/L, soit environ 25 L/kg/h
- **Référence :** [Bilan d'énergie du tilapia filtrant des algues](https://www.researchgate.net/publication/230088487_Can_fish_survive_by_filter-feeding_on_microparticles_Energy_balance_in_tilapia_grazing_on_algal_suspensions)
- **Référentiel du projet :** 0,78 ; plage [0,72 ; 0,82] ; littérature, preuve C. Source : R2 M2-BIS — allométrie de ventilation
- **Au minimum (0,39) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (1,17) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:260` ; utilisé `fish.py:536`
- **À savoir :** À 100 g le modèle donne 29 L/kg/h : même ordre. (Conversion faite ici.)

#### `fish.a_ES` 🟡

- **À quoi il sert :** Écartement des branchiospines : coefficient (µm).
- **Valeur dans l'app :** 40 (avant : 124)
- **Plage publiée :** écart = 0,035 + 0,000034 × longueur, soit environ 0,04 mm = 40 µm (unités à confirmer)
- **Référence :** [Appareil filtrant du tilapia du Nil](https://www.researchgate.net/publication/229993766_The_development_and_structure_of_pharyngeal_apparatus_associated_with_filter_feeding_in_tilapias_Oreochromis_niloticus)
- **Référentiel du projet :** 124 µm/g^b_ES ; plage [100 ; 150] µm/g^b_ES ; littérature, preuve B. Source : R2 M2-BIS — Ibrahim (2015) ; espacement branchiospinal
- **Au minimum (62) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (186) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:261` ; utilisé `fish.py:530`
- **À savoir :** Avant : 124. Unités de l’étude à confirmer.

#### `fish.fasting_catab_on` ⚙️

- **À quoi il sert :** Le poisson puise dans ses réserves à jeun.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve B. Source : commutateur 0=plancher dw>=0 P0, 1=perte de poids en déficit énergétique/protéique
- **Si on le met sur off :** aucun effet visible
- **Place dans le code :** défini `fish.py:290` ; utilisé `fish.py:590`

### 3.11 Poisson : floc mangé

**C'est la partie la moins sûre du modèle**, et celle qui explique les poids trop élevés.

#### `fish.V_filt_max` ✅

- **À quoi il sert :** Eau filtrée par un poisson de 1 g (L/h) ; multipliée par le poids à la puissance `b_pump`.
- **Valeur dans l'app :** 0,08 ; plage de l'app : 0,06 à 0,1 (étude de sensibilité)
- **Plage publiée :** 641 mg C/kg/h à 26 mg C/L, soit environ 25 L/kg/h
- **Référence :** [Bilan d'énergie du tilapia filtrant des algues](https://www.researchgate.net/publication/230088487_Can_fish_survive_by_filter-feeding_on_microparticles_Energy_balance_in_tilapia_grazing_on_algal_suspensions)
- **Livre, thèses et article lus :** un tilapia de 9,6 g, seul dans 2 L brassés et sans granulés, a mangé tout le floc (0,20 à 0,58 g/L) au 2e jour. Calcul fait ici : il a filtré au moins 1 L par jour, plutôt 2,5 à 3. L'app permet 11 L par jour pour ce poids, le référentiel consolidé 0,23 : **la valeur par jour du référentiel est trop petite** (article 18)
- **Référentiel du projet :** 0,08 L/g^b_pump/j ; plage [0,02 ; 0,08] L/g^b_pump/j ; hypothèse, preuve D. Source : R2 M2-BIS, règle d'or de calibration (I_floc/I_pellet≈0,18)
- **Référentiel consolidé :** 0,04 L/**jour** ; plage [0,02 ; 0,08], preuve D. Le code compte par **heure** (voir 2.7)
- **Au minimum (0,06) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,1) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:259` ; utilisé `fish.py:536`
- **À savoir :** À 100 g le modèle donne 29 L/kg/h : même ordre. (Conversion faite ici.)

#### `fish.b_ES` 🟡

- **À quoi il sert :** Écartement des branchiospines : exposant du poids.
- **Valeur dans l'app :** 0 (avant : 0,2)
- **Plage publiée :** écart = 0,035 + 0,000034 × longueur, soit environ 0,04 mm = 40 µm (unités à confirmer)
- **Référence :** [Appareil filtrant du tilapia du Nil](https://www.researchgate.net/publication/229993766_The_development_and_structure_of_pharyngeal_apparatus_associated_with_filter_feeding_in_tilapias_Oreochromis_niloticus)
- **Référentiel du projet :** 0,2 ; plage [0,15 ; 0,25] ; littérature, preuve B. Source : R2 M2-BIS — exposant ontogénétique
- **Au minimum (0,1) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,3) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:262` ; utilisé `fish.py:530`
- **À savoir :** Avant : 0,2. Unités de l’étude à confirmer.

#### `fish.k_sieving` ⬜

- **À quoi il sert :** Netteté du tamisage du floc par les branchies.
- **Valeur dans l'app :** 0,035 ; plage de l'app : 0,0175 à 0,0525 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Retenue des particules sans branchiospines](https://www.sciencedirect.com/science/article/abs/pii/S0944200613000834)
- **Livre, thèses et article lus :** le tilapia de 1 à 10 g environ mange toutes les tailles, même sous 48 µm (article 18)
- **Référentiel du projet :** 0,035 1/µm ; plage [0,02 ; 0,05] 1/µm ; littérature, preuve D. Source : R2 M2-BIS — raideur de sélectivité du tamis
- **Au minimum (0,0175) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,0525) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:263` ; utilisé `fish.py:531`
- **À savoir :** Le tilapia retient des particules dès 11–25 µm même sans branchiospines ; aucun coefficient publié trouvé.

#### `fish.d_floc_um` ✅

- **À quoi il sert :** Taille des flocs (µm).
- **Valeur dans l'app :** 74 (avant : 400)
- **Plage publiée :** 74 µm en moyenne (119 µm pour les flocs > 100 µm)
- **Référence :** [Taille des flocs et valeur nutritive](https://www.researchgate.net/publication/260215902_The_size_of_biofloc_determines_the_nutritional_composition_and_the_nitrogen_recovery_by_aquaculture_animals)
- **Articles lus :** les flocs peuvent atteindre 1000 µm (revue) : c'est un maximum, pas une moyenne ([article 15](https://doi.org/10.3390/ani14101489))
- **Livre, thèses et article lus :** 73,8 ± 54,3 µm en moyenne (18) ; 100 à 3000 µm (17) (article 18 ; article 17)
- **Référentiel du projet (`d_floc`) :** 200 µm ; plage [50 ; 600] µm ; littérature, preuve B. Source : R2 M2-BIS — Ekasari (2014) ; diamètre moyen des flocs
- **Au minimum (200) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (600) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Essai à 119 :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Essai à 74 :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:264` ; utilisé `fish.py:531`
- **À savoir :** Avant : 400. Changé avec `fish.a_ES`.

#### `fish.eta_mucus` ⬜

- **À quoi il sert :** Capture du floc par le mucus.
- **Valeur dans l'app :** 0,28 ; plage de l'app : 0,14 à 0,42 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Retenue des particules sans branchiospines](https://www.sciencedirect.com/science/article/abs/pii/S0944200613000834)
- **Référentiel du projet :** 0,28 ; plage [0,2 ; 0,35] ; littérature, preuve B. Source : R2 M2-BIS (texte) — piégeage muco-ciliaire basal
- **Au minimum (0,14) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,42) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:265` ; utilisé `fish.py:533`
- **À savoir :** Le tilapia retient des particules dès 11–25 µm même sans branchiospines ; aucun coefficient publié trouvé.

#### `fish.eta_max_vis` ⬜

- **À quoi il sert :** Capture visuelle maximale du floc (petits poissons).
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Retenue des particules sans branchiospines](https://www.sciencedirect.com/science/article/abs/pii/S0944200613000834)
- **Référentiel du projet :** 0,5 ; plage [0,3 ; 0,7] ; littérature, preuve D. Source : R2 M2-BIS — prédation visuelle juvénile
- **Au minimum (0,25) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,75) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:266` ; utilisé `fish.py:532`
- **À savoir :** Le tilapia retient des particules dès 11–25 µm même sans branchiospines ; aucun coefficient publié trouvé.

#### `fish.W_vis` 🟡

- **À quoi il sert :** Poids au-delà duquel la capture visuelle disparaît (g).
- **Valeur dans l'app :** 25 (avant : 100)
- **Plage publiée :** changement vers 60 mm de long, soit quelques grammes ; l’adulte ne chasse plus à vue (résumé de recherche seulement)
- **Référence :** [Retenue des particules sans branchiospines](https://www.sciencedirect.com/science/article/abs/pii/S0944200613000834) ; [Northcott 1988, thèse, université de Stirling, filtration chez le tilapia](https://www.storre.stir.ac.uk/bitstream/1893/31144/1/Northcott%20-Thesis.pdf.pdf) ; [Capture du zooplancton par le tilapia du Nil, Zoologia 2015](https://doaj.org/article/adbf8b2361fa43f2913dc8032519a7c4)
- **Référentiel du projet :** 100 g ; plage [80 ; 120] g ; littérature, preuve D. Source : R2 M2-BIS — atténuation de la prédation visuelle avec la taille
- **Au minimum (50) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (150) :** (mesuré avec l'ancien modèle) aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:267` ; utilisé `fish.py:532`
- **À savoir :** Avant : 100. Les études donnent une longueur ou un stade, pas ce poids : 25 g vient de la taille adulte de la FAO.

#### `fish.f_floc_diet_max` 🟡

- **À quoi il sert :** Floc mangé au maximum, en part de la ration du jour (0,4 = 40 %).
- **Valeur dans l'app :** 0,4 ; plage de l'app : 0,3 à 0,6 (littérature (calcul approché, azote 15 sur tilapia))
- **Plage publiée :** 0,24 à 0,34 (azote 15) ou 0,40 à 0,56 (baisse du floc), calcul fait ici sur le résumé d'Avnimelech 2007 (résumé de recherche seulement). Part de l'azote ou de la protéine du poisson venue du floc : 25 à 50 %, jusqu'à 70 % dans un essai. **Ce n'est pas la même unité que ce réglage** (floc mangé / ration)
- **Référence :** [Avnimelech 2007, floc mangé par le tilapia](https://www.researchgate.net/publication/248341155_Feeding_with_microbial_floc_by_tilapia_in_minimal_discharge_bioflocs_technology_ponds) ; [Azote 15 et part du floc](https://www.globalseafood.org/advocate/nitrogen-isotope-evaluating-protein-uptake-biofloc-systems/) ; [Avnimelech 2007, page du résumé](https://www.sciencedirect.com/science/article/abs/pii/S0044848606008933)
- **Articles lus :** jusqu'à 20 % d'aliment économisé (revue). Un essai ne montre aucun gain de poids avec mélasse par rapport au bac sans mélasse à eau renouvelée (315 et 276 g contre 317 g) ([article 16](https://doi.org/10.1155/2024/7496572) ; [article 1](https://doi.org/10.1590/0001-3765202620250607))
- **Livre, thèses et article lus :** protéine nette tirée du floc = 25 à 50 % de celle d'un aliment classique ; dans des fermes, aliment réduit de 20 %. Attention : la première mesure porte sur la protéine, la limite de l'app sur la ration. Azote 15 naturel (20) : 48 % de l'azote du poisson viendrait du floc en étang, 70 % en bacs ; résultats préliminaires, sans correction de l'enrichissement propre au poisson (article 17 ; [article 20](https://www.globalseafood.org/advocate/nitrogen-isotope-evaluating-protein-uptake-biofloc-systems/)) ; 20 à 30 % de la **croissance** du tilapia et de la crevette vient de la protéine du floc (guide 29). Ce n'est pas la même mesure que la part de la ration
- **Référentiel du projet (`f_floc_pellet`) :** 0,18 g MS/g MS ; plage [0,15 ; 0,21] g MS/g MS ; littérature, preuve B. Source : R2 §3,4 (règle d'or Avnimelech 2007, δ15N) — cible de validation I_floc/I_pellet (0,15–0,21) ; la filtration M2-BIS est pilotée par V_filt, pas par cette fraction constante
- **Au minimum (0,3) :** poids final 476 g (−4,5 %) ; MES moyennes 269 ; marge 1875. Avec carbone quotidien : poids final 573 g (−12 %) ; FCR 1,09 ; carbone 2274 kg ; électricité 4,92 kWh/kg ; marge 2091
- **Au maximum (0,6) :** poids final 524 g (+5,2 %) ; MES moyennes 210 ; marge 2365. Avec carbone quotidien : poids final 789 g (+21 %) ; FCR 1 ; nitrite max 0,788 ; carbone 3361 kg ; électricité 3,73 kWh/kg ; marge 3805
- **Essai à 0,1 :** poids final 393 g (−21 %) ; FCR 1,29 ; nitrate final 586 ; MES moyennes 399 ; bicarbonate 417 kg ; électricité 7,01 kWh/kg ; eau 26,1 m³ ; marge 1039. Avec carbone quotidien : poids final 406 g (−38 %) ; survie 95,8 % ; FCR 1,27 ; O₂ minimum 4,6 mg/L ; nitrite max 0,381 ; nitrate final 158 ; carbone 1473 kg ; électricité 6,83 kWh/kg ; marge 650
- **Essai à 0,2 :** poids final 443 g (−11 %) ; FCR 1,23 ; MES moyennes 317 ; électricité 6,23 kWh/kg ; marge 1539. Avec carbone quotidien : poids final 492 g (−24 %) ; FCR 1,16 ; nitrite max 0,444 ; nitrate final 187 ; carbone 1883 kg ; électricité 5,68 kWh/kg ; marge 1392
- **Place dans le code :** défini `fish.py:269` ; utilisé `fish.py:542`
- **À savoir :** 0,40 est le double de la cible du référentiel du projet. Avec un aliment à 23–30 % de protéines, 0,40 donne environ 21 à 26 % de l'azote digéré venu du floc, et 0,18 environ 11 à 14 % (calcul fait ici). Les essais publiés rejoués (partie 2.2) vont vers 0,18. Mettre 0 veut dire « sans limite ». **Résumé d'Avnimelech 2007** : tilapia de 107 g, 6,2 g de floc sec mangé par kg de poisson et par jour (azote 15), ou 10,3 g (baisse du floc dans l'eau). La première mesure vaut environ 25 % de la protéine d'un aliment normal, soit une ration de 18 à 26 g/kg avec un aliment à 25–35 % de protéines : d'où les plages ci-dessus. Aucune ne descend à 0,18.

#### `fish.edibilite_ALG` ⬜

- **À quoi il sert :** Part des algues consommable.
- **Valeur dans l'app :** 0,7 ; plage de l'app : 0,35 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Tilapia et carpe argentée devant les algues vertes et bleues](https://www.researchgate.net/publication/273133851_Selective_feeding_of_Nile_tilapia_and_silver_carp_on_green_algae_and_cyanobacteria_in_aquaculture) ; [Algues mangées par la larve de tilapia](https://www.sciencedirect.com/science/article/abs/pii/S0044848604002595)
- **Au minimum (0,35) :** poids final 506 g (+1,6 %). Avec carbone quotidien : poids final 654 g (+0,54 %)
- **Au maximum (1) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:270` ; utilisé `fish.py:519`
- **À savoir :** Indice seulement (résumé de recherche) : le tilapia retient mieux les grosses algues ; une larve prend au plus 20 % des Chlorella présentes. Aucun chiffre publié ne donne directement ce réglage.

#### `fish.K_refuge_ALG` ⬜

- **À quoi il sert :** Concentration d'algues sous laquelle elles échappent au broutage.
- **Valeur dans l'app :** 10 ; plage de l'app : 5 à 15 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Tilapia et carpe argentée devant les algues vertes et bleues](https://www.researchgate.net/publication/273133851_Selective_feeding_of_Nile_tilapia_and_silver_carp_on_green_algae_and_cyanobacteria_in_aquaculture) ; [Algues mangées par la larve de tilapia](https://www.sciencedirect.com/science/article/abs/pii/S0044848604002595)
- **Au minimum (5) :** aucun effet visible
- **Au maximum (15) :** aucun effet visible
- **Place dans le code :** défini `fish.py:271` ; utilisé `fish.py:520`, `521`
- **À savoir :** Indice seulement (résumé de recherche) : le tilapia retient mieux les grosses algues ; une larve prend au plus 20 % des Chlorella présentes. Aucun chiffre publié ne donne directement ce réglage.

#### `fish.k_comp_grazing` ⬜

- **À quoi il sert :** Broutage compensatoire quand la ration est réduite.
- **Valeur dans l'app :** 3 ; plage de l'app : 1,5 à 4,5 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** aucune trouvée sur internet.
- **Référentiel du projet :** 3 ; plage [0 ; 6] ; hypothèse, preuve B. Source : R2 §3,4 (restriction) ; Santos Lima (2022) ; Egypt. J. Aquat. Biol. Fish. 27(3):69–85 (2023)
- **Au minimum (1,5) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (4,5) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:272` ; utilisé `fish.py:536`

#### `fish.GE_floc` 🟡

- **À quoi il sert :** Énergie brute du floc (kJ/g).
- **Valeur dans l'app :** 20,2 ; plage de l'app : 10,1 à 30,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 15,4 kJ/g avec 15 % de cendres, soit 18,1 kJ/g de matière organique
- **Référence :** [Composition du biofloc en élevage de tilapia](https://www.researchgate.net/publication/330100413_Microeukaryote_community_and_the_nutritional_composition_of_the_biofloc_during_Nile_tilapia_culture_in_water-reusing_biofloc_systems)
- **Articles lus :** composition du floc : protéines 30 %, lipides 5 à 17 %, cendres 35 % ; ailleurs lipides 3 à 7 %, cendres 17 à 25 % ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x))
- **Livre, thèses et article lus :** floc : protéines 25 %, lipides 7,2 % (6,0 à 7,5 % selon la taille) (article 18)
- **Référentiel du projet :** 20,2 kJ/g MS ; plage [18 ; 22] kJ/g MS ; littérature, preuve A. Source : R2 M2-BIS — Al-Souti (2025) ; énergie brute du floc
- **Au minimum (10,1) :** poids final 464 g (−7 %) ; électricité 5,95 kWh/kg ; marge 1756. Avec carbone quotidien : poids final 580 g (−11 %) ; FCR 1,08 ; électricité 4,9 kWh/kg ; marge 1998
- **Au maximum (30,3) :** poids final 523 g (+4,9 %) ; marge 2358. Avec carbone quotidien : poids final 696 g (+7,1 %) ; électricité 4,11 kWh/kg ; marge 3249
- **Essai à 18,1 :** poids final 492 g (−1,3 %). Avec carbone quotidien : poids final 637 g (−1,9 %)
- **Place dans le code :** défini `fish.py:273` ; utilisé `fish.py:566`
- **À savoir :** 20,2 est environ 11 % trop haut.

#### `fish.f_prot_floc` ✅

- **À quoi il sert :** Part de protéines du floc assimilable.
- **Valeur dans l'app :** 0,9 ; plage de l'app : 0,45 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,80 (hypothèse pour des bactéries de rumen) ; 0,83 à 0,93 calculé ici à partir de 7,4 à 17,4 % de l’azote dans les acides nucléiques (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Protéine vraie des bactéries (nutrition des ruminants)](https://www.uky.edu/Ag/AnimalSciences/instruction/asc684/PDF/JDS75_2618.pdf) ; [Acides nucléiques dans des aliments à base de bactéries](https://link.springer.com/content/pdf/10.1186/1751-0147-49-33.pdf)
- **Articles lus :** floc à 22–34 % de protéines selon le milieu ; 29,9 à 30,3 % en grossissement ; 26 à 45 % chez l'alevin ([article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 6](https://doi.org/10.22092/ISFJ.2021.124698))
- **Livre, thèses et article lus :** floc à 25 % de protéines, 17,2 % sous 48 µm, 23,4 % de 48 à 100 µm, 27,8 % au-dessus de 100 µm (18) ; 25 à 30 % en ferme de tilapia (17). Cela donne la teneur, pas la part assimilable (article 18 ; article 17)
- **Au minimum (0,45) :** poids final 422 g (−15 %) ; FCR 1,26 ; électricité 6,53 kWh/kg ; marge 1284. Avec carbone quotidien : poids final 517 g (−20 %) ; FCR 1,14 ; nitrate final 201 ; électricité 5,48 kWh/kg ; marge 1283
- **Au maximum (1) :** poids final 513 g (+2,9 %) ; marge 2265. Avec carbone quotidien : poids final 670 g (+3,2 %) ; marge 2960
- **Place dans le code :** défini `fish.py:274` ; utilisé `fish.py:599`
- **À savoir :** 0,9 est dans la plage. Aucune mesure trouvée sur du biofloc.

#### `fish.ADC_DM_H` 🟡

- **À quoi il sert :** Digestibilité de la matière des bactéries.
- **Valeur dans l'app :** 0,6 ; plage de l'app : 0,3 à 0,9 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** valeurs voisines : 0,37 pour des détritus avec leurs bactéries ; 0,43 cité pour Tilapia nilotica (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Bowen 1979, tilapia mangeur de détritus, lac Sibaya](https://agris.fao.org/search/en/records/65dfe93e6eef00c2cea3564f)
- **Référentiel du projet (`ADC_DM_floc`) :** 0,42 fraction ; plage [0,3 ; 0,58] fraction ; littérature, preuve B. Source : R2 M2-BIS (Luo 2014b) — digestibilité de la matière sèche du biofloc
- **Au minimum (0,3) :** poids final 520 g (+4,2 %) ; MES moyennes 267 ; marge 2355. Avec carbone quotidien : nitrate final 150 ; carbone 2357 kg ; marge 2902
- **Au maximum (0,9) :** poids final 481 g (−3,6 %) ; MES moyennes 221 ; marge 1892. Avec carbone quotidien : nitrate final 196 ; carbone 2952 kg ; marge 2553
- **Place dans le code :** défini `fish.py:275` ; utilisé `fish.py:527`, `552`
- **À savoir :** 0,6 est au-dessus de ces valeurs voisines, mais des bactéries vivantes se digèrent mieux que des détritus. Le référentiel du projet donne 0,42 pour tout le floc. **Paramètre important** : aucun coefficient mesuré sur du floc.

#### `fish.ADC_DM_ALG` 🟡

- **À quoi il sert :** Digestibilité de la matière des algues.
- **Valeur dans l'app :** 0,55 ; plage de l'app : 0,275 à 0,825 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** algues vertes digérées à 45 %, cyanobactéries à 76 % (Dempster, cité par un autre article) (résumé de recherche seulement)
- **Référence :** [Tilapia et carpe argentée devant les algues vertes et bleues](https://www.researchgate.net/publication/273133851_Selective_feeding_of_Nile_tilapia_and_silver_carp_on_green_algae_and_cyanobacteria_in_aquaculture)
- **Référentiel du projet :** 0,55 fraction ; plage [0,3 ; 0,8] fraction ; hypothèse, preuve C. Source : digestibilité matière sèche des microalgues X_ALG
- **Au minimum (0,275) :** aucun effet visible
- **Au maximum (0,825) :** aucun effet visible
- **Place dans le code :** défini `fish.py:276` ; utilisé `fish.py:527`
- **À savoir :** La nature exacte de la mesure (matière, énergie ou carbone) reste à vérifier dans l'article d'origine.

#### `fish.ADC_DM_S` 🟡

- **À quoi il sert :** Digestibilité de la matière du substrat.
- **Valeur dans l'app :** 0,25 ; plage de l'app : 0,125 à 0,375 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** matière organique de détritus : 0,37 (juvéniles) ; 0,33 pour le régime naturel au lac Langeno (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Bowen 1979, tilapia mangeur de détritus, lac Sibaya](https://agris.fao.org/search/en/records/65dfe93e6eef00c2cea3564f) ; [Régime et digestion d’Oreochromis niloticus, lac Langeno](https://link.springer.com/article/10.1023/A:1003807318933)
- **Référentiel du projet :** 0,25 fraction ; plage [0,1 ; 0,5] fraction ; hypothèse, preuve D. Source : digestibilité matière sèche des détritus/fèces X_S
- **Au minimum (0,125) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,375) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:277` ; utilisé `fish.py:527`
- **À savoir :** L'app est un peu plus basse. Détritus de lac, pas déchets de biofloc.

#### `fish.ADC_DM_EPS` ⬜

- **À quoi il sert :** Digestibilité de la matière des EPS.
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0,15 à 0,45 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Glucides chez le tilapia, méta-analyse de Maas 2020](https://edepot.wur.nl/514544)
- **Au minimum (0,15) :** poids final 502 g (+0,66 %). Avec carbone quotidien : aucun effet visible
- **Au maximum (0,45) :** poids final 495 g (−0,64 %). Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:278` ; utilisé `fish.py:527`
- **À savoir :** Rien de mesuré sur les EPS. Valeur voisine : le tilapia digère 26,4 % des fibres en moyenne (résumé de recherche), et l'app met 0,30 (matière) et 0,25 (énergie).

#### `fish.ADC_E_H` 🟡

- **À quoi il sert :** Digestibilité de l'énergie des bactéries.
- **Valeur dans l'app :** 0,55 ; plage de l'app : 0,275 à 0,825 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** valeur voisine : 0,42 pour l’énergie de détritus avec leurs bactéries (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Bowen 1979, tilapia mangeur de détritus, lac Sibaya](https://agris.fao.org/search/en/records/65dfe93e6eef00c2cea3564f)
- **Référentiel du projet (`ADC_E_floc`) :** 0,45 fraction ; plage [0,3 ; 0,6] fraction ; hypothèse, preuve D. Source : hypothèse L0 (pas de valeur R2 explicite)
- **Au minimum (0,275) :** poids final 472 g (−5,3 %) ; électricité 5,85 kWh/kg ; marge 1836. Avec carbone quotidien : poids final 594 g (−8,7 %) ; électricité 4,79 kWh/kg ; marge 2132
- **Au maximum (0,825) :** poids final 519 g (+4,1 %) ; marge 2314. Avec carbone quotidien : poids final 690 g (+6,2 %) ; électricité 4,14 kWh/kg ; marge 3179
- **Place dans le code :** défini `fish.py:279` ; utilisé `fish.py:528`, `553`
- **À savoir :** 0,55 est au-dessus de cette valeur voisine. **Paramètre important** (−5 à +6 % sur le poids) : aucun coefficient mesuré sur du floc.

#### `fish.ADC_E_ALG` 🟡

- **À quoi il sert :** Digestibilité de l'énergie des algues.
- **Valeur dans l'app :** 0,5 ; plage de l'app : 0,25 à 0,75 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** algues vertes digérées à 45 %, cyanobactéries à 76 % (Dempster, cité par un autre article) (résumé de recherche seulement)
- **Référence :** [Tilapia et carpe argentée devant les algues vertes et bleues](https://www.researchgate.net/publication/273133851_Selective_feeding_of_Nile_tilapia_and_silver_carp_on_green_algae_and_cyanobacteria_in_aquaculture)
- **Référentiel du projet :** 0,5 fraction ; plage [0,25 ; 0,7] fraction ; hypothèse, preuve C. Source : digestibilité énergétique de X_ALG
- **Au minimum (0,25) :** aucun effet visible
- **Au maximum (0,75) :** aucun effet visible
- **Place dans le code :** défini `fish.py:280` ; utilisé `fish.py:528`
- **À savoir :** La nature exacte de la mesure (matière, énergie ou carbone) reste à vérifier dans l'article d'origine.

#### `fish.ADC_E_S` 🟡

- **À quoi il sert :** Digestibilité de l'énergie du substrat.
- **Valeur dans l'app :** 0,22 ; plage de l'app : 0,11 à 0,33 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** énergie de détritus : 0,42 (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Bowen 1979, tilapia mangeur de détritus, lac Sibaya](https://agris.fao.org/search/en/records/65dfe93e6eef00c2cea3564f)
- **Référentiel du projet :** 0,22 fraction ; plage [0,05 ; 0,45] fraction ; hypothèse, preuve D. Source : digestibilité énergétique des détritus X_S
- **Au minimum (0,11) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Au maximum (0,33) :** aucun effet visible. Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:281` ; utilisé `fish.py:528`
- **À savoir :** L'app est 2 fois plus basse. Détritus de lac, pas déchets de biofloc.

#### `fish.ADC_E_EPS` ⬜

- **À quoi il sert :** Digestibilité de l'énergie des EPS.
- **Valeur dans l'app :** 0,25 ; plage de l'app : 0,125 à 0,375 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Glucides chez le tilapia, méta-analyse de Maas 2020](https://edepot.wur.nl/514544)
- **Au minimum (0,125) :** poids final 495 g (−0,73 %). Avec carbone quotidien : poids final 643 g (−1,1 %)
- **Au maximum (0,375) :** poids final 502 g (+0,7 %). Avec carbone quotidien : poids final 657 g (+1,1 %)
- **Place dans le code :** défini `fish.py:282` ; utilisé `fish.py:528`
- **À savoir :** Rien de mesuré sur les EPS. Valeur voisine : le tilapia digère 26,4 % des fibres en moyenne (résumé de recherche), et l'app met 0,30 (matière) et 0,25 (énergie).

#### `fish.ADC_P_H` 🟡

- **À quoi il sert :** Digestibilité des protéines des bactéries.
- **Valeur dans l'app :** 0,7 ; plage de l'app : 0,35 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** plus de 0,90 pour des bactéries chez la crevette ; 0,855 pour un champignon chez le tilapia du Nil (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Protéine de bactéries chez la crevette à pattes blanches](https://www.sciencedirect.com/science/article/abs/pii/S0377840122003479) ; [Protéine de champignon (Paecilomyces variotii) chez le tilapia du Nil](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6032277)
- **Livre, thèses et article lus :** azote du floc gardé par le tilapia en 4 jours : 32 % (floc entier), 29 % (48–100 µm), 66 % (> 100 µm). La valeur de 245 % sous 48 µm est impossible, l'auteure le dit. La part digérée est au moins égale à la part gardée (article 18)
- **Référentiel du projet (`ADC_P_floc`) :** 0,5 fraction ; plage [0,32 ; 0,72] fraction ; hypothèse, preuve B. Source : R2 M2-BIS (médiane ADC_P,floc 0,32–0,72)
- **Au minimum (0,35) :** poids final 435 g (−13 %) ; FCR 1,25 ; électricité 6,34 kWh/kg ; marge 1409. Avec carbone quotidien : poids final 534 g (−18 %) ; FCR 1,12 ; nitrate final 197 ; électricité 5,31 kWh/kg ; marge 1454
- **Au maximum (1) :** poids final 531 g (+6,5 %) ; FCR 1,14 ; électricité 5,21 kWh/kg ; marge 2472. Avec carbone quotidien : poids final 694 g (+6,7 %) ; électricité 4,12 kWh/kg ; marge 3218
- **Place dans le code :** défini `fish.py:283` ; utilisé `fish.py:600`
- **À savoir :** L'app est plus prudente. Ces farines sont séchées et pures ; aucune mesure trouvée sur du floc vivant. **Paramètre important** (−13 % et −18 % sur le poids).

#### `fish.ADC_P_ALG` 🟡

- **À quoi il sert :** Digestibilité des protéines des algues.
- **Valeur dans l'app :** 0,65 ; plage de l'app : 0,325 à 0,975 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,905 pour la farine de Chlorella chez le tilapia (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Farine de Chlorella sorokiniana chez le tilapia](https://revistas.usp.br/sa/en/article/view/142944)
- **Référentiel du projet :** 0,65 fraction ; plage [0,35 ; 0,85] fraction ; hypothèse, preuve C. Source : digestibilité protéique des microalgues X_ALG
- **Au minimum (0,325) :** poids final 496 g (−0,52 %)
- **Au maximum (0,975) :** aucun effet visible
- **Place dans le code :** défini `fish.py:284` ; utilisé `fish.py:601`
- **À savoir :** L'app est plus basse. Une algue vivante a une paroi dure : la farine séchée se digère mieux.

#### `fish.ADC_P_S` 🟡

- **À quoi il sert :** Digestibilité des protéines du substrat.
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0,15 à 0,45 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** protéines de détritus : 0,46 ; régime naturel au lac Langeno : 0,41 (résumé de recherche seulement)
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp) ; [Bowen 1979, tilapia mangeur de détritus, lac Sibaya](https://agris.fao.org/search/en/records/65dfe93e6eef00c2cea3564f) ; [Régime et digestion d’Oreochromis niloticus, lac Langeno](https://link.springer.com/article/10.1023/A:1003807318933)
- **Référentiel du projet :** 0,3 fraction ; plage [0,1 ; 0,6] fraction ; hypothèse, preuve D. Source : digestibilité protéique des détritus X_S
- **Au minimum (0,15) :** poids final 496 g (−0,54 %). Avec carbone quotidien : aucun effet visible
- **Au maximum (0,45) :** poids final 501 g (+0,54 %). Avec carbone quotidien : aucun effet visible
- **Place dans le code :** défini `fish.py:285` ; utilisé `fish.py:600`
- **À savoir :** L'app est un peu plus basse.

#### `fish.ADC_P_EPS` ⬜

- **À quoi il sert :** Digestibilité des protéines des EPS.
- **Valeur dans l'app :** 0,35 ; plage de l'app : 0,175 à 0,525 (exploratoire ×0,5–×1,5 (non validée))
- **Référence :** [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp)
- **Au minimum (0,175) :** poids final 494 g (−0,87 %). Avec carbone quotidien : poids final 643 g (−1,1 %)
- **Au maximum (0,525) :** poids final 503 g (+0,86 %). Avec carbone quotidien : poids final 657 g (+1 %)
- **Place dans le code :** défini `fish.py:286` ; utilisé `fish.py:601`
- **À savoir :** Un essai montre seulement que la matière sèche du floc se digère moins bien que l'aliment. **Aucun coefficient chiffré trouvé** pour le floc : c'est le plus gros trou du modèle.

#### `fish.conv_COD_VSS` 📐

- **À quoi il sert :** Conversion DCO → matière volatile.
- **Valeur dans l'app :** 0,704225 ; plage de l'app : 0,3521 à 1,056 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1/1,42 g/g : biomasse C₅H₇O₂N
- **Référentiel du projet :** 0,7042 g MS/g COD ; plage [0,65 ; 0,75] g MS/g COD ; littérature, preuve C. Source : matière volatile 1/1,42 (Ash=0) ; cendres explicites dans water.x_min — utilisé seulement si xmin_on=1
- **Au minimum (0,3521) :** poids final 486 g (−2,6 %) ; marge 1921
- **Au maximum (1,056) :** MES moyennes 266
- **Place dans le code :** défini `fish.py:287` ; utilisé `fish.py:403`, `engine.py:378`, `385`, `420` et 7 autres lignes
- **À savoir :** Valeur classique du traitement des eaux.

#### `fish.conv_COD_MS` ✅

- **À quoi il sert :** Conversion DCO → matière sèche.
- **Valeur dans l'app :** 0,873 ; plage de l'app : 0,4365 à 1,31 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 1,42 à 1,48 g DCO par g de matière volatile (résumé de recherche seulement)
- **Référence :** [DCO par gramme de matière volatile, boues activées](https://open.uct.ac.za/items/c7d52357-6969-4c3f-bb65-fc3e7f4f2016)
- **Référentiel du projet :** 0,873 g MS/g COD ; plage [0,85 ; 0,9] g MS/g COD ; littérature, preuve C. Source : R2 M5 : 1/[1,42(1-Ash_floc)] — conversion COD -> TSS pour alpha_tss_k
- **Au minimum (0,4365) :** aucun effet visible
- **Au maximum (1,31) :** aucun effet visible
- **Place dans le code :** défini `fish.py:288` ; utilisé `fish.py:403`, `engine.py:379`, `386`, `420` et 7 autres lignes
- **À savoir :** 0,873 = 1/1,42 divisé par 0,81 : cela suppose 19 % de cendres dans le floc. Sert seulement si xmin_on = off.

#### `fish.xmin_on` ⚙️

- **À quoi il sert :** Compter la matière minérale dans les MES.
- **Valeur dans l'app :** on
- **Référentiel du projet :** 0 ; hypothèse, preuve B. Source : commutateur TSS VSS+X_min (ADR-0039)
- **Si on le met sur off :** valeur refusée par l'app (xmin_on incohérent entre BioParams (True) et FishParams (0.0)
- **Place dans le code :** défini `fish.py:289` ; utilisé `fish.py:403`, `404`, `653`, `engine.py:379` et 11 autres lignes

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
- **Valeur dans l'app :** 0,65 ; plage de l'app : 0 à 1 (curseur du tableau de bord)
- **Plage publiée :** un essai de choc NH₃ donne −65 % de mortalité, mais **trois essais qui ont mesuré l'azote dans un vrai élevage ne trouvent aucun effet**
- **Référence :** [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, ammonium et nitrite plus bas en biofloc avec probiotique](https://doi.org/10.3390/ani11123514)
- **Au minimum (0) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `fish.py:233` ; utilisé `fish.py:632`, `engine.py:1066`
- **À savoir :** Vingt-six essais sur tilapia reçus le 30 décembre 2026 ; voir `CATALOGUE_ETUDES_PROBIOTIQUES.md`. Trois d'entre eux mesurent l'azote de l'eau : S011 (biofiltre de RAS ensemencé de *Bacillus*) ne trouve aucune différence sur TAN, NH₃, NO₂ ni NO₃ ; S020 (biofloc) non plus après test de Tukey ; S017 non plus sur nitrite, nitrate et ammonium. **La valeur 0,65 n'est donc pas soutenue par les essais en élevage** ; elle vient d'un choc d'ammoniac en aquarium. Son statut passe de ✅ à preuve partielle.

#### `fish.probiotic_stress_protection` 🟡

- **À quoi il sert :** Part du stress (O₂, NH₃, nitrite) évitée avec probiotique à pleine dose.
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0 à 1 (curseur du tableau de bord)
- **Plage publiée :** effets positifs mais variables
- **Référence :** [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016) ; [Zabidi et al. 2021, survie après infection](https://doi.org/10.3390/ani11123514) ; [Padeniya et al. 2023, Streptococcus iniae en biofloc](https://doi.org/10.1111/jfd.13833)
- **Au minimum (0) :** aucun effet visible
- **Au maximum (1) :** aucun effet visible
- **Place dans le code :** défini `fish.py:242` ; utilisé `fish.py:414`
- **À savoir :** Les deux essais portent sur la survie après une infection, pas sur le stress ordinaire : la valeur reste prudente. Vingt-six essais sur tilapia reçus le 30 décembre 2026 ; voir `CATALOGUE_ETUDES_PROBIOTIQUES.md` : c'est l'effet le mieux établi des 26. Après une attaque ou un toxique, la mortalité baisse de 30 à 75 % (S007, malathion : 26,7 % contre 53,3 % ; S003 : survie 61,7 à 75 % contre 45 % ; S005 : mortalité 20 % contre 80 % ; S019 : 33 à 47 % contre 66,7 % ; S023 : survie 70 % contre 20 %). **Mais sans attaque, aucun essai ne montre de meilleure survie** (S004, S010, S021, S024). La valeur 0,30 est donc le bas de la fourchette publiée, ce qui convient tant qu'elle s'applique au stress ordinaire ; 0,50 serait soutenu pour une période de maladie.  Voir REFERENCES.md, sources 11 à 20.

#### `fish.Z_temp_max` ✅

- **À quoi il sert :** Mortalité en cas de choc thermique, hors de T_min–T_max (1/j).
- **Valeur dans l'app :** 0,25 ; plage de l'app : −4,75 à 5,25 (exploratoire ±5 °C (non validée))
- **Plage publiée :** à 12 °C, la moitié des juvéniles meurt en 3,14 jours, soit 0,22 /j (calcul fait ici) (résumé de recherche seulement)
- **Référence :** [Liu et al. 2022, froid mortel chez le tilapia du Nil](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9495169/)
- **Référentiel consolidé :** 1 /j ; plage [0,5 ; 2], preuve D (Z_max, tableau 8.2). **L'app est en dessous de cette plage**, mais sa formule est différente
- **Au minimum (−4,75) :** aucun effet visible
- **Au maximum (5,25) :** aucun effet visible
- **Place dans le code :** défini `fish.py:243` ; utilisé `fish.py:642`, `644`, `646`
- **À savoir :** L'app compte 0,25 /j à 12 °C : presque le même chiffre. La plage affichée par l'app (−4,75 à 5,25) n'a pas de sens : c'est une erreur de catalogue, une part par jour n'est pas une température.

#### `fish.UIA_crit_mort` 🟡

- **À quoi il sert :** Ammoniac libre mortel (mg N/L).
- **Valeur dans l'app :** 0,15 ; plage de l'app : 0,075 à 0,225 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h : 0,7 à 1,5 mg/L (0,98 le plus cité)
- **Référence :** [Evans et al., NH₃ aigu (LC50)](https://digitalcommons.unl.edu/cgi/viewcontent.cgi?article=1536&context=usdaarsfacpub)
- **Référentiel du projet (`UIA_seuil`) :** 0,25 g N/m3 ; plage [0,15 ; 0,35] g N/m3 ; littérature, preuve B. Source : R2 M7 (Benli 2008) — seuil de mortalité ammoniac libre
- **Au minimum (0,075) :** aucun effet visible
- **Au maximum (0,225) :** aucun effet visible
- **Place dans le code :** défini `fish.py:244` ; utilisé `fish.py:630`, `631`
- **À savoir :** Le modèle fait commencer la mortalité bien avant la LC50 : choix prudent, peu de morts à ce seuil.

#### `fish.NO2_crit_mort` ✅

- **À quoi il sert :** Nitrite mortel (mg N/L).
- **Valeur dans l'app :** 10 ; plage de l'app : 5 à 15 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h : 8 mg N/L (91 g), 81 (4 g) ; 16 dans un autre essai
- **Référence :** [Atwood et al. 2001, nitrite, taille et chlorure](https://www.researchgate.net/publication/232847781_Toxicity_of_Nitrite_to_Nile_Tilapia_Effect_of_Fish_Size_and_Environmental_Chloride) ; [SRAC 462, nitrite en étang](http://agrilife.org/fisheries/files/2013/09/SRAC-Publication-No.-0462-%E2%80%93-Nitrite-in-Fish-Ponds.pdf)
- **Référentiel du projet (`NO2_seuil`) :** 2 g N/m3 ; plage [1 ; 3] g N/m3 ; hypothèse, preuve D. Source : R2 M7 (Atwood 2001)
- **Au minimum (5) :** aucun effet visible
- **Au maximum (15) :** aucun effet visible
- **Place dans le code :** défini `fish.py:245` ; utilisé `fish.py:635`

#### `fish.H2S_crit_mort` ✅

- **À quoi il sert :** H2S libre mortel (mg S/L).
- **Valeur dans l'app :** 0,03 ; plage de l'app : 0,015 à 0,045 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** LC50 à 96 h : 0,02 à 0,05 mg/L (poissons d'eau douce) ; tilapia ≈ 0,4 mg/L en 2 h
- **Référence :** [H₂S en aquaculture, Global Seafood Alliance](https://www.globalseafood.org/advocate/hydrogen-sulfide-toxic-but-manageable/) ; [H₂S, tilapia et milkfish, Philippines](https://link.springer.com/article/10.1023/A:1003420312764)
- **Référentiel du projet (`H2S_seuil`) :** 0,005 g S/m3 ; plage [0,001 ; 0,05] g S/m3 ; littérature, preuve B. Source : seuil de toxicite sublétale H2S libre pour le tilapia (Boyd 2015) — H2S libre (fraction non dissociée), pas le sulfure total
- **Au minimum (0,015) :** aucun effet visible
- **Au maximum (0,045) :** aucun effet visible
- **Place dans le code :** défini `fish.py:246` ; utilisé `fish.py:640`, `641`

#### `fish.f_uree_basal` 🟡

- **À quoi il sert :** Part de l'azote excrété en urée (normale).
- **Valeur dans l'app :** 0,12 ; plage de l'app : 0,06 à 0,18 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** urée 34 % de l'azote en eau très alcaline ; × 3 à 5 en excès d'ammoniac
- **Référence :** [Excrétion de l'azote et urée, tilapia d'eau douce](https://www.journals.uchicago.edu/doi/abs/10.1086/physzool.66.6.30163745) ; [Tilapia du Nil en eau alcaline](https://www.researchgate.net/publication/338350567_Transcriptome_changes_for_Nile_tilapia_Oreochromis_niloticus_in_response_to_alkalinity_stress)
- **Livre, thèses et article lus :** urée = 5 à 15 % de l'azote rejeté (article 18)
- **Référentiel du projet :** 0,12 fraction N_diss ; plage [0,1 ; 0,15] fraction N_diss ; littérature, preuve B. Source : R2 M3 éq. 3,4 — Timmons & Ebeling (2010) ; le tableau M3 donne 0,10
- **Au minimum (0,06) :** aucun effet visible
- **Au maximum (0,18) :** aucun effet visible
- **Place dans le code :** défini `fish.py:247` ; utilisé `fish.py:682`
- **À savoir :** Le sens est confirmé ; la valeur normale 12 % n'a pas été trouvée.

#### `fish.f_uree_max` 🟡

- **À quoi il sert :** Part supplémentaire en urée sous stress ammoniac.
- **Valeur dans l'app :** 0,23 ; plage de l'app : 0,115 à 0,345 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** urée 34 % de l'azote en eau très alcaline ; × 3 à 5 en excès d'ammoniac
- **Référence :** [Excrétion de l'azote et urée, tilapia d'eau douce](https://www.journals.uchicago.edu/doi/abs/10.1086/physzool.66.6.30163745) ; [Tilapia du Nil en eau alcaline](https://www.researchgate.net/publication/338350567_Transcriptome_changes_for_Nile_tilapia_Oreochromis_niloticus_in_response_to_alkalinity_stress)
- **Référentiel du projet :** 0,23 fraction N_diss ; plage [0,15 ; 0,3] fraction N_diss ; littérature, preuve B. Source : R2 M3 éq. 3,4 — activation du cycle ornithine-urée sous stress UIA
- **Au minimum (0,115) :** aucun effet visible
- **Au maximum (0,345) :** aucun effet visible
- **Place dans le code :** défini `fish.py:248` ; utilisé `fish.py:682`
- **À savoir :** Le sens est confirmé ; la valeur normale 12 % n'a pas été trouvée.

#### `fish.UIA_50` 🟡

- **À quoi il sert :** Ammoniac libre qui donne la moitié du surplus d'urée.
- **Valeur dans l'app :** 1,45 ; plage de l'app : 0,725 à 2,175 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** urée 34 % de l'azote en eau très alcaline ; × 3 à 5 en excès d'ammoniac
- **Référence :** [Excrétion de l'azote et urée, tilapia d'eau douce](https://www.journals.uchicago.edu/doi/abs/10.1086/physzool.66.6.30163745) ; [Tilapia du Nil en eau alcaline](https://www.researchgate.net/publication/338350567_Transcriptome_changes_for_Nile_tilapia_Oreochromis_niloticus_in_response_to_alkalinity_stress)
- **Référentiel du projet :** 1,45 g N/m3 ; plage [1,1 ; 2] g N/m3 ; littérature, preuve A. Source : R2 M7 (El-Shafai 2004) — CL50 ammoniac libre
- **Au minimum (0,725) :** aucun effet visible
- **Au maximum (2,175) :** aucun effet visible
- **Place dans le code :** défini `fish.py:249` ; utilisé `fish.py:682`
- **À savoir :** Le sens est confirmé ; la valeur normale 12 % n'a pas été trouvée.

### 3.13 Aliments par tranche de poids

À lire sur l'étiquette du sac.

#### `feeds.name` ⚙️

- **À quoi il sert :** Nom de l'aliment.
- **Valeur dans l'app :** exemple
- **Place dans le code :** défini `fish.py:70` ; utilisé `fish.py:349`, `351`, `433`, `economics.py:98`

#### `feeds.cp` ⚙️

- **À quoi il sert :** Protéines (g/g d'aliment).
- **Valeur dans l'app :** 0,3 ; plage de l'app : 0,15 à 0,45 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 45 % (0,5 g) ; 35 % (20–40 g) ; 25–32 % en grossissement
- **Référence :** [Besoin en protéines selon le poids](https://www.sciencedirect.com/science/article/abs/pii/S0044848609008849)
- **Articles lus :** 40 puis 32 % (72–315 g) ; 30 % (12–260 g) ; 45 % puis 36 % (0,7–19 g) ([article 1](https://doi.org/10.1590/0001-3765202620250607) ; [article 4](https://doi.org/10.1038/s41598-025-28812-x) ; [article 5](https://doi.org/10.1590/1413-7054202246022321))
- **Au minimum / au maximum :** même rôle que `fish.cp_scale` ; voir sa fiche
- **Place dans le code :** défini `fish.py:71` ; utilisé `fish.py:93`, `102`, `103`, `107` et 4 autres lignes

#### `feeds.DE` ✅

- **À quoi il sert :** Énergie digestible de l'aliment (kJ/g).
- **Valeur dans l'app :** 14,2 ; plage de l'app : 7,1 à 21,3 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 13,4 à 14,2 kJ/g (3,2 et 3,4 kcal/g) pour deux aliments à 33 % de protéines (résumé de recherche seulement)
- **Référence :** [Litaiff et al. 2023, aliments à 33 % de protéines pour juvéniles de tilapia](https://www.scielo.br/j/cab/a/vQTLbDjHWYft9MHv5mswgpK/?lang=en)
- **Livre, thèses et article lus :** 15,0 à 15,8 kJ/g de matière sèche, soit environ 13,7 à 14,5 par g d'aliment (calcul fait ici) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Référentiel consolidé :** 14,2 kJ/g ; plage [13,5 ; 15], preuve B. Source : Van Trung 2011
- **Au minimum / au maximum :** même rôle que `fish.DE_pellet_sp` ; voir sa fiche
- **Place dans le code :** défini `fish.py:72` ; utilisé `fish.py:104`, `350`, `465`
- **À savoir :** 14,2 est la valeur du plus riche des deux aliments. Remplacez-la par celle de votre fabricant.

#### `feeds.P` 🟡

- **À quoi il sert :** Phosphore (g/g d'aliment).
- **Valeur dans l'app :** 0,01 ; plage de l'app : 0,005 à 0,015 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** besoin de l’alevin : 1,10 % de phosphore total (essai de 0,55 à 1,59 %) (résumé de recherche seulement)
- **Référence :** [Ribeiro et al. 2006, phosphore total chez l’alevin de tilapia](https://doaj.org/article/892960e2259a4004b0557a531c6a26a4)
- **Livre, thèses et article lus :** 0,4 à 2,1 % de phosphore dans les aliments (article 18)
- **Référentiel consolidé :** 0,011 g/g ; plage [0,008 ; 0,015], preuve B. Source : Lupatsch 2010
- **Au minimum / au maximum :** même rôle que `fish.P_feed` ; voir sa fiche
- **Place dans le code :** défini `fish.py:73` ; utilisé `fish.py:466`
- **À savoir :** C'est un besoin, pas la composition d'un aliment du commerce. Lisez l'étiquette de votre aliment.

#### `feeds.f_C` ⚙️

- **À quoi il sert :** Carbone (g C/g).
- **Valeur dans l'app :** 0,506 ; plage de l'app : 0,253 à 0,759 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.f_C_feed` ; voir sa fiche
- **Place dans le code :** défini `fish.py:74` ; utilisé `fish.py:466`
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.f_ash` ⚙️

- **À quoi il sert :** Cendres (g/g).
- **Valeur dans l'app :** 0,09 ; plage de l'app : 0,045 à 0,135 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.f_ash_feed` ; voir sa fiche
- **Place dans le code :** défini `fish.py:75` ; utilisé `fish.py:93`, `466`
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.ADC_DM` ✅

- **À quoi il sert :** Digestibilité de la matière sèche.
- **Valeur dans l'app :** 0,78 ; plage de l'app : 0,39 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** maïs 0,76 ; amidon 0,71 ; sons 0,45
- **Référence :** [Digestibilité, SciELO (maïs, son, amidon)](https://www.scielo.br/j/pab/a/MHfXYzCYQ5xWnsTBSjjf5xf/?format=html&lang=en&ilang=en)
- **Articles lus :** matière sèche digérée à 78,5–82,3 % ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** matière sèche digérée à 67,5–72,3 % (aliment riche en fibres) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum / au maximum :** même rôle que `fish.ADC_DM_feed` ; voir sa fiche
- **Place dans le code :** défini `fish.py:76` ; utilisé `fish.py:465`

#### `feeds.ADC_P` ✅

- **À quoi il sert :** Digestibilité des protéines.
- **Valeur dans l'app :** 0,88 ; plage de l'app : 0,44 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** 0,84 à 0,91 (soja 0,87–0,91 ; maïs 0,84)
- **Référence :** [Digestibilité des ingrédients, tilapia du Nil](https://www.sciencedirect.com/science/article/abs/pii/S0044848604007148) ; [Digestibilité, SciELO (sources de protéines)](https://www.scielo.br/j/rbz/a/dkf6DQRy7KYNWWzNMQtn6bd/?format=html&lang=en&ilang=en)
- **Articles lus :** protéine digérée à 88,0–91,6 % (mesures de 85,5 à 92,8) ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** protéine digérée à 89,0–89,7 % ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum / au maximum :** même rôle que `fish.ADC_P_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:77` ; utilisé `fish.py:110`, `114`, `465`

#### `feeds.price_per_kg` ⚙️

- **À quoi il sert :** Prix (monnaie du compte/kg).
- **Valeur dans l'app :** 1,15 ; plage de l'app : 0,575 à 1,725 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `eco.feed_per_kg` ; voir sa fiche
- **Place dans le code :** défini `fish.py:78` ; utilisé `economics.py:98`

#### `feeds.w_max_g` ⚙️

- **À quoi il sert :** Poids de poisson jusqu'auquel cet aliment est servi (g).
- **Valeur dans l'app :** ∞
- **Place dans le code :** défini `fish.py:79` ; utilisé `fish.py:352`, `354`, `355`, `428`

#### `feeds.fat` ⚙️

- **À quoi il sert :** Lipides (g/g).
- **Valeur dans l'app :** 0,06 ; plage de l'app : 0,03 à 0,09 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.fat_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:80` ; utilisé `fish.py:93`, `107`, `110`, `117` et 1 autre ligne
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.carb` ⚙️

- **À quoi il sert :** Glucides (g/g) ; négatif = calculés par différence.
- **Valeur dans l'app :** −1 ; plage de l'app : −0,5 à −1,5 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.carb_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:81` ; utilisé `fish.py:91`, `92`
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.fiber` ⚙️

- **À quoi il sert :** Fibres (g/g).
- **Valeur dans l'app :** 0,05 ; plage de l'app : 0,025 à 0,075 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.fiber_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:82` ; utilisé `fish.py:93`
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.moisture` ⚙️

- **À quoi il sert :** Humidité (g/g).
- **Valeur dans l'app :** 0,1 ; plage de l'app : 0,05 à 0,15 (exploratoire ×0,5–×1,5 (non validée))
- **Au minimum / au maximum :** même rôle que `fish.moisture_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:83` ; utilisé `fish.py:93`
- **À savoir :** À lire sur l'étiquette du sac.

#### `feeds.ADC_Fat` ✅

- **À quoi il sert :** Digestibilité des lipides.
- **Valeur dans l'app :** 0,9 ; plage de l'app : 0,45 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** énergie du maïs digérée à 0,86 ; matière sèche de l'amidon 0,71
- **Référence :** [Digestibilité, SciELO (maïs, son, amidon)](https://www.scielo.br/j/pab/a/MHfXYzCYQ5xWnsTBSjjf5xf/?format=html&lang=en&ilang=en)
- **Articles lus :** lipides digérés à 92,4–93,7 % ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** lipides digérés à 87,1–91,6 % ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum / au maximum :** même rôle que `fish.ADC_Fat_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:84` ; utilisé `fish.py:110`, `117`, `468`
- **À savoir :** Comparaison indirecte : pas de coefficient publié trouvé pour un aliment complet.

#### `feeds.ADC_Carb` ✅

- **À quoi il sert :** Digestibilité des glucides.
- **Valeur dans l'app :** 0,73 ; plage de l'app : 0,365 à 1 (exploratoire ×0,5–×1,5 (non validée))
- **Plage publiée :** énergie du maïs digérée à 0,86 ; matière sèche de l'amidon 0,71
- **Référence :** [Digestibilité, SciELO (maïs, son, amidon)](https://www.scielo.br/j/pab/a/MHfXYzCYQ5xWnsTBSjjf5xf/?format=html&lang=en&ilang=en)
- **Articles lus :** glucides digérés à 72,5 % ([article 10](https://doi.org/10.3390/ani10101724))
- **Livre, thèses et article lus :** glucides digérés à 55,9–61,7 % (aliment riche en fibres) ([article 21](https://doi.org/10.1016/j.aquaculture.2020.736226))
- **Au minimum / au maximum :** même rôle que `fish.ADC_Carb_pellet` ; voir sa fiche
- **Place dans le code :** défini `fish.py:85` ; utilisé `fish.py:111`, `120`, `468`
- **À savoir :** Comparaison indirecte : pas de coefficient publié trouvé pour un aliment complet.

#### `feeds.defaut` ⚙️

- **À quoi il sert :** Tranche qui utilise la table de protéines du modèle.
- **Valeur dans l'app :** off
- **Place dans le code :** défini `fish.py:88` ; utilisé `fish.py:99`, `434`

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
- **Valeur dans l'app :** 0,82 ; plage de l'app : 0,6 à 1 (curseur du tableau de bord)
- **Plage publiée :** ration réduite de 20 à 25 % tolérée en biofloc ; au-delà de 20–30 % la croissance baisse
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

## 4. Variables d'état

Ce sont les grandeurs que l'app calcule à chaque pas. On n'y fixe qu'une valeur de départ (section `init:` du scénario). Elles sont définies dans `states.py`.

| Variable | Unité | Sens | Départ | Repère | Si trop bas | Si trop haut | Code |
|---|---|---|---|---|---|---|---|
| `TAN` | mg N/L | Azote ammoniacal total (NH₄⁺ + NH₃) | 0,5 | Agir sur le NH₃ libre, pas sur le TAN seul | bon signe ; les algues et le floc peuvent manquer d'azote | le NH₃ libre monte, surtout si le pH est haut : appétit puis mortalité | `states.py:19` |
| `NO2` | mg N/L | Nitrite | 0,1 | Alerte 2 ; LC50 8 mg N/L (91 g) | bon signe | sang brun, appétit réduit ; le sel protège | `states.py:20` |
| `NO3` | mg N/L | Nitrate | 5 | Ne pas dépasser 500 | normal avec beaucoup de carbone | stress chronique ; il faut renouveler l'eau. **Aucun effet sur le poisson dans le modèle**, seulement une alerte | `states.py:21` |
| `O2` | mg O₂/L | Oxygène dissous | 6 | > 5 conseillé ; gêne < 3 ; danger < 1 | appétit réduit, puis mort ; nitrification freinée | aucun gain au-delà de 5–6, électricité perdue | `states.py:22` |
| `ALK` | meq/L (modèle) | Alcalinité, phosphore compris ; × 50 ≈ mg CaCO₃/L | 4 | 100 à 250 mg CaCO₃/L | pH instable, nitrification bloquée | bicarbonate gaspillé, pH plus haut donc plus de NH₃ | `states.py:23` |
| `DIC` | g C/m³ | Carbone minéral dissous (CO₂ + bicarbonates) | 48 | — | pH haut, algues et nitrifiantes freinées | CO₂ élevé et pH bas | `states.py:24` |
| `SS` | g DCO/m³ | Matière organique dissoute, vite consommée | 0 | — | bactéries affamées | consomme l'oxygène | `states.py:25` |
| `SMEL` | g DCO/m³ | Mélasse dissoute pas encore consommée | 0 | — | normal | forte baisse d'oxygène à prévoir | `states.py:26` |
| `XH` | g DCO/m³ | Bactéries vivantes du floc | 425 | — | peu d'ammoniac capté | plus d'oxygène consommé, plus de MES | `states.py:27` |
| `XS` | g DCO/m³ | Matière organique en particules (fèces, bactéries mortes) | 110 | — | peu de réserve | boues, oxygène consommé | `states.py:28` |
| `XF` | g DCO/m³ | Partie fibreuse des fèces, sans azote ni phosphore | 0 | — | — | MES plus hautes | `states.py:62` |
| `XALG` | g DCO/m³ | Algues | 35 | Alerte au-delà de 45 % du floc | peu d'effet sous serre | pH et oxygène varient beaucoup entre jour et nuit | `states.py:29` |
| `XAOB` | g DCO/m³ | Bactéries ammoniac → nitrite | 10 | — | eau neuve : pic d'ammoniac | nitrification rapide, alcalinité consommée | `states.py:30` |
| `XNOB` | g DCO/m³ | Bactéries nitrite → nitrate | 10 | — | eau neuve : pic de nitrite | nitrite bas | `states.py:31` |
| `XI` | g DCO/m³ | Matière inerte, jamais dégradée | 0 | — | — | s'accumule jusqu'à la purge | `states.py:32` |
| `XEPS` | g DCO/m³ | Colle du floc (exopolymères) | 140 | 7 à 40 % de la matière volatile | floc qui se défait | floc visqueux | `states.py:49` |
| `XMIN` | g/m³ | Matière minérale (cendres) dans l'eau | 0 | 15 % du floc dans une étude | — | MES plus hautes sans valeur nutritive | `states.py:38` |
| `N2` | mg N/L | Azote gazeux dissous | 0 | Saturation | — | sursaturation (maladie des bulles) | `states.py:33` |
| `UREA` | mg N/L | Urée | 0 | — | — | réserve d'ammoniac à venir | `states.py:34` |
| `PO4` | mg P/L | Phosphate | 1 | Minimum du projet 0,05 | bactéries et nitrification bloquées | rejets plus polluants | `states.py:35` |
| `SAL` | g/m³ | Salinité (1 000 = 1 g/L) | 0 | — | peu de protection contre le nitrite | moins d'oxygène dissous | `states.py:36` |
| `CL` | mg/L | Chlorure | 0 | 9 à 10 fois le nitrite (N) | nitrite plus toxique | — | `states.py:37` |
| `SO4` | mg S/L | Sulfate | 6,676 | — | peu de H₂S | H₂S possible si le fond manque d'oxygène | `states.py:47` |
| `H2S` | mg S/L | Sulfure total ; la forme libre est toxique | 0 | Limite 0,002 ; LC50 0,02–0,05 mg/L libre | bon signe | mort rapide, surtout à pH bas | `states.py:48` |
| `XSED` | g DCO/m³ | Boue organique au fond (par m³ d'eau) | 0 | 60 g DCO/m² (projet) | fond propre | fond sans oxygène, H₂S | `states.py:45` |
| `XSED_MIN` | g/m³ | Boue minérale au fond | 0 | 200 g/m² au total (projet) | — | volume perdu, curage | `states.py:46` |
| `DEPTH` | m | Profondeur d'eau | 1,2 | — | dépôts plus concentrés | échanges avec l'air plus faibles | `states.py:40` |
| `HOUR` | h | Heure du jour | 6 | — | — | — | `states.py:41` |
| `TEMP` | °C | Température de l'eau | 28 | 26–32, bornes de l'app 23–32 | appétit et digestion lents | moins d'oxygène, NH₃ plus toxique | `states.py:42` |
| `PAR` | W/m² | Lumière utile aux algues | 0 | 125 : saturation publiée | pas d'algues | plus d'algues | `states.py:43` |
| `AER_MULT` | — | Marche de l'aération (1 = normal, 0 = panne) | 1 | 1 | panne : oxygène à zéro en peu de temps | aération renforcée | `states.py:59` |
| `CXH` | g DCO/m³ | Bactéries dans le décanteur | 0 | — | — | décanteur plein | `states.py:51` |
| `CXS` | g DCO/m³ | Matière organique dans le décanteur | 0 | — | — | décanteur plein | `states.py:52` |
| `CXALG` | g DCO/m³ | Algues dans le décanteur | 0 | — | — | décanteur plein | `states.py:53` |
| `CXI` | g DCO/m³ | Matière inerte dans le décanteur | 0 | — | — | décanteur plein | `states.py:54` |
| `CXMIN` | g/m³ | Matière minérale dans le décanteur | 0 | — | — | décanteur plein | `states.py:55` |
| `DFLOC` | µm | **Réservé** : taille du floc. Lue par aucun calcul (le calcul utilise `fish.d_floc_um`) | 200 | 74–119 publié | aucun | aucun | `states.py:50` |
| `TAIR` | °C | **Réservé** : température de l'air. Aucun calcul ne la lit | 26 | — | aucun | aucun | `states.py:56` |
| `SOLAR` | W/m² | **Réservé** : soleil. Aucun calcul ne le lit | 0 | — | aucun | aucun | `states.py:57` |
| `WIND` | m/s | **Réservé** : vent. Aucun calcul ne le lit | 1 | — | aucun | aucun | `states.py:58` |

Grandeurs déduites : le pH et le CO₂ libre viennent de ALK, DIC, PO₄, SAL et TEMP ; le NH₃ libre vient du TAN et du pH ; les MES additionnent toutes les particules (`XH`, `XS`, `XALG`, `XAOB`, `XNOB`, `XI`, `XEPS`, `XF`, `XMIN`).

## 5. Constantes et tables écrites dans le code

Elles ne sont pas réglables dans l'app.

| Constante | Valeur | Place | Origine |
|---|---|---|---|
| Masses molaires C, CO₂, P, N₂ | 12,011 ; 44,01 ; 30,974 ; 28,013 | `chemistry.py:10` | physique |
| Équilibres du CO₂ (K1, K2) et de l'eau | formules | `chemistry.py:50` | Millero 1995 et 2010 |
| Équilibres du phosphate | formules | `chemistry.py:70` | Dickson et al. 2007 |
| Équilibre du borate ; bore 432,6 µmol/kg à 35 g/L | formules | `chemistry.py:86` | Dickson 1990 ; Lee et al. 2010 |
| Densité de l'eau | formules | `chemistry.py:35` | Millero et Poisson 1981 |
| pKa de NH₄⁺ (part de NH₃ libre) | 0,09018 + 2729,92/T | `chemistry.py:229` | formule d'Emerson et al. 1975 (source non écrite dans le code) |
| pKa de l'acide nitreux | 2300/T | `chemistry.py:239` | Anthonisen et al. 1976 (source non écrite dans le code) |
| pKa du H₂S | 7,04 − 0,012 (T − 25) | `chemistry.py:246` | Millero et al. 1988 |
| Oxygène à saturation | formules | `chemistry.py:257` | Benson et Krause 1984 |
| CO₂ à saturation | formules | `chemistry.py:272` | Weiss 1974 |
| Azote à saturation | formules | `chemistry.py:287` | Hamme et Emerson 2004 |
| mg CaCO₃ par équivalent ; NaHCO₃ | 50,04 ; 84,007 g/mol | `engine.py:27` | physique |
| Alcalinité par g d'azote | 1/14 eq, soit 3,57 g CaCO₃ | `fish.py:37` | stœchiométrie ; 3,57 et 7,05 g/g chez Ebeling 2006 |
| Azote des bactéries | 0,0875 g N/g DCO | `states.py:95` | biomasse C₅H₇O₂N |
| Azote des algues | 0,10 g N/g DCO | `states.py:97` | aucune référence écrite |
| Azote du substrat et des EPS | 0,04 g N/g DCO | `states.py:96` | aucune référence écrite |
| Phosphore des bactéries, du substrat, des algues, des EPS | 0,02 ; 0,01 ; 0,0138 ; 0,005 g P/g DCO | `states.py:95` | valeurs courantes des modèles ASM ; aucune référence écrite |
| Carbone de toute matière organique | 0,375 g C/g DCO | `states.py:93` | valeur du glucose (12/32) |
| Table de ration (% du poids par jour) | 1 g : 10 % ; 20 g : 4 % ; 100 g : 3 % ; 250 g : 2 % ; 500 g : 1,5 % | `fish.py:13` | proche de la FAO : 3–5 % à 30 g ; 1,5–2 % au-delà de 250 g |
| Table de protéines | 1 g : 44 % ; 5 g : 40 % ; 20 g : 36 % ; 100 g : 31 % ; 250 g : 28 % | `fish.py:15` | dans les plages publiées (45 % ; 35 % ; 25–32 %) |
| Heures des repas | 2 à 5 repas | `fish.py:19` | choix du projet |
| DCO des sources de carbone | mélasse 0,70 ; farine de blé 1,05 ; son de blé 0,95 ; son de riz 1,15 g/g | `biology.py:26` | aucune DCO publiée trouvée. Par le carbone publié : mélasse 0,6 à 1,0 ; farine 1,2 ; sons 1,15 (calcul : carbone × 2,67) |
| Heure de départ du calcul | 6 h | `engine.py:256` | choix du projet |
| Phosphate de départ | 1,0 mg P/L | `scenario.py:25` | choix du projet |
| Eau neuve (plans de ferme) | bactéries et algues presque nulles | `ferme.py:660` | choix du projet |
| Alcalinité minimum des plans | 100 mg CaCO₃/L | `ferme.py:627` | SRAC 282 : 100 à 250 |
| Plus petite dose de bicarbonate montrée | 5 g/m³ | `ferme.py:628` | choix du projet |
| Oxygène de danger immédiat | 1,0 mg/L | `ferme.py:692` | 0,7–1,6 : gêne forte puis mort |
| Densité « très chargée » | 40 kg/m³ | `ferme.py:693` | maximum 37 à 45 kg/m³ en biofloc |
| Croissance maximale crédible | racine cubique du poids, d'après 79,2 → 813,8 g et 73,6 → 678 g en 24 semaines | `ferme.py:727` | essais des Îles Vierges (SRAC 454 ; USDA-NIFA 0179067) |
| Marges prudente et bonne | −15 % / +5 % de récolte | `ferme.py:696` | exemples, pas des mesures |
| Chute de floc | 50 % | `ferme.py:1011` | choix du projet |
| Boue du fond | 20 kg/m³ | `ferme.py:1406` | choix du projet |
| Mortalité d'alerte | 0,5 % par jour, au moins 5 poissons | `ferme.py:1604` | choix du projet |
| Alerte MES | 1,2 × la cible | `ferme.py:1606` | choix du projet |
| Repères de terrain : O₂ 3 ; NO₂ 2 ; MES 550 ; Imhoff 50 ; CO₂ 20 ; NH₃ 0,08 ; NO₃ 300 ; PO₄ 0,05 | voir ci-contre | `terrain.py:113` | voir les fiches du pilote et `REFERENCES.md` |
| pH et température acceptés | 6,5–8,5 ; 23–32 °C | `terrain.py:126` | pH 6–9 (SRAC 282) ; température 26–32 (optimum) |
| Part de l'azote de l'aliment rejetée | 50 % | `calculatrices.py:24` | Avnimelech 1999 |
| Azote → protéine | 6,25 | `calculatrices.py:26` | convention |
| Chlorure dans la salinité | 0,55 | `calculatrices.py:22` | eau de mer : 0,55 ; sel de cuisine pur : 0,61 |
| Conversion Imhoff → MES | au moins 3 couples, écart ≤ 35 % | `calage.py:84` | choix du projet |

Limites cachées dans les formules :

| Limite | Place | Rôle |
|---|---|---|
| Gaspillage d'aliment limité à 25 % | `fish.py:480` | le gaspillage ne peut jamais dépasser 25 % |
| Digestibilité limitée à 97 % | `fish.py:471` | borne l'effet du probiotique |
| Broutage limité à la moitié du floc par pas de calcul | `fish.py:542` | évite de vider le floc d'un coup |
| Rendement 0,85 à jeun | `fish.py:589` | un poisson qui maigrit perd son énergie à 85 % |
| Mortalité de stress limitée à 1 par jour | `fish.py:641` | borne hors manque total d'oxygène |
| Mort de choc thermique : écart de 4 °C | `fish.py:638` | forme choisie par le projet |
| Ration coupée à 30 % si H₂S haut | `advisor.py:206` | choix du projet |
| Ration réduite de 100 % à 30 % entre 5 et 12 mg/L de nitrite | `advisor.py:204` | choix du projet |
| Ration réduite jusqu'à 50 % si MES hautes | `advisor.py:208` | choix du projet |
| Freins de la nitrification au carré au-delà de la température optimale | `biology.py:371` | forme choisie par le projet |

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
- **Place dans le code :** défini `systemes.py:35` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.dens_ras_non_aere` ⬜

- **À quoi il sert :** Combien de kilos un mètre cube de RAS sans aération porte à la récolte.
- **Valeur dans l'app :** 15 (bas 10, haut 20) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** **aucune** : aucun RAS sans aération n'a été trouvé dans la littérature
- **Référence :** Hypothèse : aucun RAS sans aération n'a été trouvé dans la littérature.
- **Au minimum (10) :** RAS très peu chargé
- **Au maximum (20) :** densité que rien ne vient confirmer
- **Place dans le code :** défini `systemes.py:36` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.rdt_etang_aere` ✅

- **À quoi il sert :** Ce qu'un hectare d'étang aéré produit en un cycle.
- **Valeur dans l'app :** 15,1 (bas 9,6, haut 20) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 9,6 à 20
- **Référence :** Sultana et al. 2017 (9,6 t/ha en 100 j) ; Roy et al. 2026 (15,1 t/ha en 120 j, aération de surface) ; El-Sayed 2013, FAO (15 à 20 t/ha, étangs intensifs d'Égypte).
- **Au minimum (9,6) :** rendement d'un étang peu chargé
- **Au maximum (20) :** rendement des étangs intensifs d'Égypte
- **Place dans le code :** défini `systemes.py:37` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.rdt_etang_non_aere` ✅

- **À quoi il sert :** Ce qu'un hectare d'étang sans aération produit en un cycle.
- **Valeur dans l'app :** 6,5 (bas 5,8, haut 10,2) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 5,8 à 10,2
- **Référence :** Salger et al. 2020 (5,8 à 6,6 t/ha) ; Sultana et al. 2017 (6,5 t/ha) ; Roy et al. 2026 (10,2 t/ha, 10 poissons/m²).
- **Au minimum (5,8) :** étang peu chargé ou nourri un jour sur deux
- **Au maximum (10,2) :** étang chargé à 10 poissons/m²
- **Place dans le code :** défini `systemes.py:38` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.profondeur_etang` 🟡

- **À quoi il sert :** La hauteur d'eau moyenne de l'étang, qui sert à passer des tonnes par hectare aux kilos par m³.
- **Valeur dans l'app :** 1,2 (bas 1,2, haut 1,2) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 1 à 1,56 m d'eau dans les études citées ; la valeur 1,2 m y est, mais elle a été fixée d'avance
- **Référence :** Sultana et al. 2017 (1 m) ; Roy et al. 2026 (1,56 m) ; Bahnasawy 2003 (1,2 m) — voir `REFERENTIEL_RAS_ETANG.md`. La valeur 1,2 m reste un choix : aucune étude ne la donne comme profondeur de référence.
- **Au minimum (1,2) :** sans objet : la valeur ne varie pas
- **Au maximum (1,2) :** sans objet : la valeur ne varie pas
- **Place dans le code :** défini `systemes.py:39` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.surv_ras_aere` ✅

- **À quoi il sert :** Part des poissons encore vivants à la récolte en RAS aéré.
- **Valeur dans l'app :** 0,92 (bas 0,89, haut 0,96) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 0,89 à 0,96
- **Référence :** Gullian-Klanian 2013 (89,5 à 93,6 %) ; Sri-uam 2016 (91 %) ; Kim 2020 (96 %).
- **Au minimum (0,89) :** un poisson sur dix perdu
- **Au maximum (0,96) :** quatre poissons sur cent perdus
- **Place dans le code :** défini `systemes.py:41` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.surv_ras_non_aere` ⬜

- **À quoi il sert :** Part des poissons encore vivants à la récolte en RAS sans aération.
- **Valeur dans l'app :** 0,92 (bas 0,89, haut 0,96) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** **aucune** pour un RAS sans aération ; les valeurs sont celles du RAS aéré, faute d'essai
- **Référence :** Mêmes valeurs que le RAS aéré (pas d'étude sans aération).
- **Au minimum (0,89) :** un poisson sur dix perdu
- **Au maximum (0,96) :** quatre poissons sur cent perdus
- **Place dans le code :** défini `systemes.py:42` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.surv_etang_aere` ✅

- **À quoi il sert :** Part des poissons encore vivants à la récolte en étang aéré.
- **Valeur dans l'app :** 0,95 (bas 0,91, haut 0,97) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 0,91 à 0,97
- **Référence :** Roy et al. 2026 (90,8 à 96,9 %).
- **Au minimum (0,91) :** neuf poissons sur dix
- **Au maximum (0,97) :** presque tous
- **Place dans le code :** défini `systemes.py:43` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.surv_etang_non_aere` ✅

- **À quoi il sert :** Part des poissons encore vivants à la récolte en étang sans aération.
- **Valeur dans l'app :** 0,92 (bas 0,87, haut 0,98) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 0,87 à 0,98
- **Référence :** Bahnasawy 2003 (87 %) ; Roy 2026 (92,3 %) ; Salger 2020 (97,7 %).
- **Au minimum (0,87) :** treize poissons sur cent perdus
- **Au maximum (0,98) :** deux sur cent perdus
- **Place dans le code :** défini `systemes.py:44` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.debit_l_min_par_kg_j` ✅

- **À quoi il sert :** Combien d'eau le RAS fait tourner par kilo d'aliment donné dans la journée.
- **Valeur dans l'app :** 63 (bas 42, haut 84) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 42 à 84
- **Référence :** SRAC 453 (Malone 2013) : 42 à 84 L/min par kg d'aliment par jour.
- **Au minimum (42) :** pompage deux fois moins cher, eau moins bien tenue
- **Au maximum (84) :** pompage deux fois plus cher
- **Place dans le code :** défini `systemes.py:46` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.hauteur_pompe_m` ✅

- **À quoi il sert :** De combien de mètres la pompe du RAS doit relever l'eau.
- **Valeur dans l'app :** 3 (bas 3, haut 8) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 3 à 8
- **Référence :** SRAC 453 : environ 3 m dans les RAS récents, 8 m dans les anciens.
- **Au minimum (3) :** RAS récent, pompage à plat
- **Au maximum (8) :** RAS ancien, pompage coûteux
- **Place dans le code :** défini `systemes.py:47` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.rendement_pompe` ⬜

- **À quoi il sert :** Part de l'électricité de la pompe qui devient vraiment du débit.
- **Valeur dans l'app :** 0,65 (bas 0,7, haut 0,55) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** **aucune** : rendement courant d'une pompe centrifuge, repris sans source
- **Référence :** Hypothèse (rendement courant d'une pompe centrifuge).
- **Au minimum (0,7) :** pompe efficace, moins de kWh
- **Au maximum (0,55) :** pompe usée, plus de kWh
- **Place dans le code :** défini `systemes.py:48` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.o2_par_kg_aliment` ✅

- **À quoi il sert :** Combien d'oxygène il faut fournir par kilo d'aliment donné.
- **Valeur dans l'app :** 0,5 (bas 0,3, haut 0,75) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 0,3 à 0,75
- **Référence :** SRAC 451 (Masser, Rakocy, Losordo) : 0,3 à 0,75 kg O₂ par kg d'aliment.
- **Au minimum (0,3) :** élevage peu exigeant en oxygène
- **Au maximum (0,75) :** élevage très exigeant
- **Place dans le code :** défini `systemes.py:49` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.kg_o2_par_kwh` ✅

- **À quoi il sert :** Combien d'oxygène un kilowattheure met dans l'eau.
- **Valeur dans l'app :** 1,2 (bas 1,8, haut 0,6) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 1,8 à 0,6
- **Référence :** SRAC 3700 (Tucker 2005) : diffuseurs à 1 m de fond, 1 à 3 lb O₂/ch·h = 0,6 à 1,8 kg O₂/kWh.
- **Au minimum (1,8) :** aération efficace, moins de courant
- **Au maximum (0,6) :** aération médiocre, trois fois plus de courant
- **Place dans le code :** défini `systemes.py:50` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.aerateur_kw_ha` ✅

- **À quoi il sert :** Puissance d'aérateur installée par hectare d'étang.
- **Valeur dans l'app :** 3,7 (bas 1,84, haut 5,5) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 1,84 à 5,5
- **Référence :** SRAC 3700 : 1 à 3 ch par acre couramment = 1,84 à 5,5 kW/ha.
- **Au minimum (1,84) :** un cheval par acre
- **Au maximum (5,5) :** trois chevaux par acre
- **Place dans le code :** défini `systemes.py:52` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.aerateur_h_j` ✅

- **À quoi il sert :** Combien d'heures par jour les aérateurs de l'étang tournent.
- **Valeur dans l'app :** 4,5 (bas 3, haut 9) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 3 à 9
- **Référence :** SRAC 3700 : 500 à 1 000 h par saison, soit 3 à 6 h par jour ; Sultana 2017 : 9 h.
- **Au minimum (3) :** trois heures, surtout avant l'aube
- **Au maximum (9) :** neuf heures, comme dans l'essai de Sultana
- **Place dans le code :** défini `systemes.py:53` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.hauteur_pompage_etang_m` ⬜

- **À quoi il sert :** De combien de mètres on relève l'eau qui entre dans l'étang.
- **Valeur dans l'app :** 5 (bas 3, haut 10) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** **aucune** : dépend du puits ou du canal de la ferme
- **Référence :** Hypothèse (dépend du puits ou du canal).
- **Au minimum (3) :** canal proche, pompage bon marché
- **Au maximum (10) :** puits profond, pompage coûteux
- **Place dans le code :** défini `systemes.py:54` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.eau_neuve_ras` ✅

- **À quoi il sert :** Part du volume du RAS renouvelée chaque jour.
- **Valeur dans l'app :** 0,05 (bas 0,02, haut 0,1) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 0,02 à 0,1
- **Référence :** Gullian-Klanian 2013 : 2,1 % par jour ; SRAC 452 : 5 à 10 % par jour.
- **Au minimum (0,02) :** 2 % par jour, comme chez Gullian-Klanian
- **Au maximum (0,1) :** 10 % par jour, haut de SRAC 452
- **Place dans le code :** défini `systemes.py:56` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.evaporation_mm_j` ✅

- **À quoi il sert :** Hauteur d'eau que l'étang perd par évaporation chaque jour.
- **Valeur dans l'app :** 5 (bas 3, haut 7) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 3 à 7
- **Référence :** FAO (manuel de formation, eau des étangs) : évaporation du bac classe A × 0,75. Mettre la valeur de la station météo locale.
- **Au minimum (3) :** climat doux
- **Au maximum (7) :** plein été
- **Place dans le code :** défini `systemes.py:57` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.infiltration_mm_j` ✅

- **À quoi il sert :** Hauteur d'eau que l'étang perd dans le sol chaque jour.
- **Valeur dans l'app :** 2,5 (bas 1,25, haut 10) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** 1,25 à 10
- **Référence :** FAO (même manuel) : argile 1,25 à 10 mm/jour ; limon tassé 2 à 3 mm/jour.
- **Au minimum (1,25) :** fond argileux bien tassé
- **Au maximum (10) :** fond perméable, pertes huit fois plus fortes
- **Place dans le code :** défini `systemes.py:58` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

#### `systemes.renouvellement_etang` ⬜

- **À quoi il sert :** Part du volume de l'étang changée chaque jour.
- **Valeur dans l'app :** 0,01 (bas 0, haut 0,03) ; modifiable dans la page de comparaison des systèmes
- **Plage publiée :** **aucune** : les études citées ne font qu'un appoint (Bahnasawy 2003)
- **Référence :** Hypothèse : les études citées ne font qu'un appoint (Bahnasawy 2003).
- **Au minimum (0) :** aucun renouvellement, appoint seulement
- **Au maximum (0,03) :** 3 % par jour
- **Place dans le code :** défini `systemes.py:59` ; utilisé `systemes.py:60` (`Hypotheses.valeurs`), `dashboard_advanced.py:5765`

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

## 6 bis. Les 43 champs du code qui n'ont pas de fiche, et pourquoi

Le code compte 455 champs de classe. 412 ont une fiche. Les 43 qui n'en ont pas ne sont pas des
réglages : ce sont des boîtes qui transportent un résultat, ou des cases d'écran. Chacun est listé
ici, pour que rien du code ne reste sans décision.

| Classe et fichier | Champs | Pourquoi aucune fiche |
|---|---|---|
| `RunResult` (`engine.py`) | `action_log`, `clipped_fish_flux`, `closure_residual`, `feed_ts`, `gas_flux`, `inputs_used`, `mass_injected`, `n_ts`, `pilot_ts`, `probiotic_ts`, `ration_ts` | **Résultats de la simulation**, pas des entrées. Ce sont les séries que le moteur remplit pendant le calcul : aliment jour par jour, azote, gaz échangés, écart de bilan de masse. Rien à régler, rien à sourcer. |
| `ScenarioConfig` (`scenario.py`) | `bio`, `eco`, `env`, `farm_checks`, `fish`, `init`, `makeup`, `outages`, `pilot`, `warnings` | **Des boîtes qui contiennent d'autres réglages.** `bio` contient les 90 paramètres bactériens, `fish` les 146 du poisson, et ainsi de suite. Les fiches sont sur ce qu'elles contiennent, pas sur la boîte. |
| `Champ` (`ferme.py`, `eaux.py`) | `aide`, `choix`, `dv`, `facteur`, `maxi`, `mini`, `pas`, `unite`, `utilise` | **La description d'une case d'écran** : son unité, son pas, son texte d'aide, ses bornes de saisie. C'est de la présentation, pas du modèle. |
| `Mesure` (`terrain.py`) | `aide`, `cle_calage`, `facteur_calage`, `pas` | Même chose pour les mesures de terrain : comment la case est affichée et à quel paramètre elle se rattache. |
| `CycleDiagnostic` (`advisor.py`) | `max_h2s_free_mgS_L`, `min_alk_titree_eq_m3` | **Deux résultats de diagnostic** : le pire H₂S libre et la plus basse alcalinité titrée du cycle. Le moteur les calcule, personne ne les entre. Les seuils qui servent à les juger, eux, ont leurs fiches. |
| `Resultat`, `Reference` (`systemes.py`) | `bicarbonate_kg`, `details`, `melasse_kg`, `rendement_t_ha` | **Sorties de la page de comparaison** : ce que chaque système consomme et produit, une fois le calcul fait. |
| `FishParams.feeds`, `FishExchange.limiting_nutrient` | | `feeds` est la **liste des aliments** du programme, décrite au chapitre 3.13 ; `limiting_nutrient` dit **lequel des nutriments a limité la croissance** ce jour-là : c'est une réponse du calcul. |
| `Exemple.curseurs` (`scenarios_exemples.py`) | | Les positions de curseur d'un scénario d'exemple, c'est-à-dire des valeurs déjà fichées ailleurs, rangées pour l'affichage. |

**Donc : 455 champs, 412 fiches, 43 décisions écrites, 0 champ laissé sans réponse.**

## 7. Page Stratégie

Paramètres nationaux et économiques, sans effet sur la simulation du bassin.

| Paramètre | Valeur | Unité | Source |
|---|---|---|---|
| `production_actuelle_t` : Production actuelle | 7 000 | t/an | Ministère, tilapia 2023 (d'autres articles : 250 à 500 t) |
| `annee_actuelle` : Année de ce chiffre de production | 2023 | — | Chiffre du ministère pour 2023 ; la trajectoire part de cette année |
| `objectif_court_t` : Objectif à court terme | 20 000 | t/an | APS, mai 2026 : plus de 20 000 t en 2027 |
| `annee_court` : Année de l'objectif court | 2027 | — | APS, mai 2026 |
| `objectif_long_t` : Objectif à long terme | 40 000 | t/an | Ministre, oct. 2024 : 40 000 t en eau douce en 2030 |
| `annee_long` : Année de l'objectif long | 2030 | — | Ministre, oct. 2024 |
| `prix_vente_da_kg` : Prix de vente | 650 | DA/kg | Ministère 2024 : 600 à 700 DA/kg |
| `prime_da_kg` : Prime à la production | 50 | DA/kg | Prime tilapia depuis janvier 2024 |
| `capacite_usine_t` : Capacité d'une usine d'aliment | 6 000 | t/an | Usine d'Aïn Oussara, 6 000 t/an annoncées |
| `habitants_m` : Population | 47 | millions | Hypothèse (ordre de grandeur) |
| `taux_interet_pct` : Taux d'intérêt du crédit d'investissement | 6 | %/an | Hypothèse (taux bancaire courant ; 0 pour un prêt ANADE non rémunéré) |
| `entretien_pct` : Entretien et réparations | 2 | % de l'investissement par an | Hypothèse (valeur courante des budgets d'élevage) |
| `salaire_mensuel_da` : Salaire mensuel d'un ouvrier | 36 000 | DA/mois | Hypothèse : 1,5 × SNMG ; SNMG 24 000 DA depuis janvier 2026 (décret 26-01) |
| `charges_sociales_pct` : Charges sociales de l'employeur | 26 | % du salaire | CNAS, part patronale |
| `jours_vide` : Jours de vide entre deux cycles | 15 | jours | Hypothèse : vidange, nettoyage, désinfection et remise en eau. Les cycles par an sont limités à 365 / (durée du cycle + jours de vide) |

Les prix détaillés des intrants et de l'investissement sont dans `strategie.py` (`INTRANTS_DEFAUT`, `FIXES_DEFAUT`, `AUTRES_INVEST_DEFAUT`), chacun avec sa source ou la mention « hypothèse ».

## 8. Champs de la fiche bassin (app mobile et site)

Ce que l'éleveur saisit. Hors de ces bornes, l'app refuse la valeur.

| Champ | Défaut | Minimum | Maximum | Unité | Paramètre du modèle |
|---|---|---|---|---|---|
| Nom du bassin | — | — | — | — | — |
| Date de mise en charge (jour 0) | aujourd'hui | — | — | — | — |
| Durée du cycle prévue | 180 | 30 | 365 | jours | `racine.duration_d` |
| Volume d'eau | 100 | 1 | 2000 | m³ | `racine.volume_m3` |
| Profondeur d'eau | 1,2 | 0,3 | 4 | m | `racine.depth_m` |
| Nombre de poissons mis en charge | 5600 | 100 | 20000 | poissons | `racine.n_fish` |
| Poids moyen au jour 0 | 10 | 1 | 200 | g | `racine.w0_g` |
| Pertes à la mise en charge | 0 | 0 | 50 | % | — |
| Température moyenne de l'eau attendue | 28 | 23 | 32 | °C | `racine.t_c` |
| Eau du bassin au jour 0 | Floc déjà mûr (eau d'un bassin en marche) | — | — | — | — |
| Alcalinité de l'eau neuve (puits, forage) | 100 | 0 | 600 | mg CaCO₃/L | — |
| Nitrate de l'eau neuve | 0,5 | 0 | 100 | mg N/L | — |
| Évaporation | 0 | 0 | 20 | mm/jour | `env.evap_rate_d` |
| Altitude de la ferme | 0 | 0 | 3000 | m | `bio.P_atm_kPa` |
| Ration (en % de la table d'alimentation) | 82 | 60 | 100 | % | `fish.feed_frac` |
| Monnaie des prix | Non précisée | — | — | — | — |
| Prix de l'aliment | 1,15 | 0 | 5000 | par kg | `eco.feed_per_kg` |
| Source de carbone | Mélasse de canne | — | — | — | `bio.carbon_source` |
| Rapport C:N visé | 16,14 | 8 | 25 | g DCO/g N | `bio.carbon_ratio` |
| Quand donner du carbone | Au besoin : si l'ammoniac (TAN) dépasse 2 mg/L | — | — | — | `racine.carbon_mode` |
| Rappel probiotique (réensemencer le floc) | Tous les 7 jours | — | — | — | — |
| MES visées (purge au-delà) | 550 | 300 | 650 | mg/L | `pilot.tss_cible` |
| Oxygène visé | 5 | 3 | 7 | mg/L | `pilot.target_do` |
| Capacité d'aération (k_La à 20 °C) | 6 | 1 | 15 | 1/h | `bio.k_La_20` |
| Rendement de l'aérateur | 1,6 | 0,4 | 4 | kg O₂/kWh | `eco.sae_kgO2_kWh` |
| Prix de vente du poisson | 2,8 | 0 | 10000 | par kg | `eco.fish_per_kg` |
| Poissons invendables | 0 | 0 | 50 | % | — |
| Prix de l'électricité | 0,1 | 0 | 500 | par kWh | `eco.kwh` |
| Prix de l'eau | 0,3 | 0 | 2000 | par m³ | `eco.water_per_m3` |
| Prix d'un alevin | 0 | 0 | 1000 | par poisson | — |
| Prix de la source de carbone | 0,45 | 0 | 2000 | par kg | — |
| Prix du bicarbonate | 0,8 | 0 | 2000 | par kg | `eco.alk_per_kg` |
| Prix du probiotique | 0 | 0 | 100000 | par kg | `eco.probiotic_per_kg` |
| Prix du sel | 0,2 | 0 | 2000 | par kg | `eco.salt_per_kg` |
| Charges fixes et main-d'œuvre | 0 | 0 | 10 millions | par jour | — |
| Renouvellement d'eau quand les nitrates montent | oui | — | — | — | `racine.exchange_no3_cible` |
| Sel contre le nitrite | non | — | — | — | `racine.salt_no2_cible_ratio` |
| Curage des boues du fond | oui | — | — | — | `racine.sludge_target_ms_gMS_m2` |

## 9. Résultats et actions calculés

| Résultat | Unité | Sens |
|---|---|---|
| `fish_stats.w_mean_g` | g | Poids moyen final |
| `fish_stats.biomass_kg` | kg | Biomasse finale |
| `fish_stats.survival_pct` | % | Survie |
| `fish_stats.fcr_eaten` | — | FCR sur l'aliment mangé |
| `fish_stats.fcr_nominal` | — | FCR sur l'aliment distribué |
| `fish_stats.fcr_bio` | — | FCR biologique (floc compris) |
| `fish_stats.feed_kg` | kg | Aliment mangé |
| `fish_stats.grazed_ms_kg` | kg MS | Floc brouté |
| `fish_stats.n_excr_mg_kg08_d` | mg N/kg^0,8/j | Azote excrété (TAN + urée) |
| `fish_stats.ed_inc_kj_g` | kJ/g | Énergie du gain (à comparer à 4–8) |
| `diagnostic.max_uia_mgN_L` | mg N/L | NH3 libre maximal (alerte 0,08 ; mortalité 0,15) |
| `diagnostic.max_no2_mgN_L` | mg N/L | Nitrite maximal |
| `diagnostic.min_o2_mg_L` | mg/L | O2 minimal |
| `diagnostic.max_h2s_free_mgS_L` | mg S/L | H2S libre maximal |
| `diagnostic.min_alk_titree_eq_m3` | meq/L | Alcalinité titrée minimale |
| `diagnostic.dominant_limit` | — | Facteur limitant la croissance le plus souvent |
| `diagnostic.recommendations` | texte | Alertes et conseils du modèle |
| `inputs_used.carbon_product_g` | g | Carbone (produit) consommé |
| `inputs_used.alk_eq` | eq | Alcalinité dosée (× 0,084 = kg NaHCO3) |
| `inputs_used.kwh_aer` | kWh | Électricité d'aération (majorant) |
| `inputs_used.water_m3` | m³ | Eau utilisée (purge + échange + curage) |
| `inputs_used.purged_ms_kg` | kg MS | Matière sèche purgée |
| `inputs_used.salt_added_kg` | kg | Sel ajouté |
| `economics.net_margin / margin_label` | monnaie du compte | Marge (nette ou sur coûts variables) |
| `economics.cost_per_kg_fish` | monnaie du compte/kg | Coût par kg de poisson |
| `action_log` | liste | Toutes les actions datées (voir onglet Actions) |
| `pilot_ts` | séries | Décisions du pilote dans le temps |
| `y (états)` | voir Entrées | Les 40 états à chaque pas de sortie |
| `drift_max` | — | Contrôle de validité : doit rester < 1e-10 |

| Action du plan | Quand | Réglage |
|---|---|---|
| Ensemencement en floc | démarrage (7 premiers jours) | `bio.floc_seed_startup_d ; floc_seed_on` |
| Apport de carbone | continu ou quotidien : TAN excrété × carbon_ratio × carbon_scale du pilote ; tan : TAN présent × carbon_ratio × carbon_scale si TAN > seuil | `bio.carbon_ratio, carbon_source, carbon_interval_d, carbon_dosing` |
| Purge des boues | MES > cible, vérifiée tous les interval_d | `purge.overrides.TSS_cible, c_conc, interval_d` |
| Échange d'eau | NO3 > cible | `exchange.NO3_cible, interval_d` |
| Curage du sédiment | charge du fond > cible | `sludge_drain.*` |
| Salage | NO2 > no2_trigger et Cl- < ratio × NO2 | `salt_dosing.*` |
| Apport de phosphore | PO4 < min | `po4_dosing.*` |
| Dose de probiotique | tous les probiotic_interval_d | `bio.probiotic_*` |
| Panne d'aération | dates du scénario | `outages` |
| Bicarbonate | pH < pH_cible (total du jour), ou alcalinité titrée < alk_dosing.min | `bio.pH_cible, gain_alk_ph ; alk_dosing.*` |
| Ration, O2 visé, carbone autorisé | à chaque pas, selon stress et MES | `pilot.*` |

## 10. Liste des références

### 10.1 Articles lus

1. [Silva et al. 2026, tilapia en biofloc, grossissement 107 jours](https://doi.org/10.1590/0001-3765202620250607)
2. [Bambi Langa et al. 2026, taux de ration en biofloc](https://doi.org/10.1155/are/6748659)
3. [Shourbela et al. 2021, densité et sources de carbone (santé seulement, pas de croissance)](https://doi.org/10.3390/ani11010184)
4. [Sallam et al. 2025, tilapia rouge, salinité et densité, 6 mois](https://doi.org/10.1038/s41598-025-28812-x)
5. [Silva B.C. et al. 2022, nurserie sans carbone ajouté](https://doi.org/10.1590/1413-7054202246022321)
6. [Sarsangi et al. 2021, alevins à 500 et 1000 poissons/m³](https://doi.org/10.22092/ISFJ.2021.124698)
7. [Zablon et al. 2022, alevins, mélasse et glucose](https://doi.org/10.1002/aff2.32)
8. [Jong et al. 2024, tilapia rouge, rapport C/N, ration et densité](https://doi.org/10.1051/e3sconf/202451604003)
9. [Zabidi et al. 2021, probiotiques en biofloc](https://doi.org/10.3390/ani11123514)
10. [Mannan-oligosaccharides et glycérol en biofloc, Animals 2020](https://doi.org/10.3390/ani10101724)
11. [Probiotiques et biofloc à forte densité, Aquaculture Nutrition 2025](https://doi.org/10.1155/anu/5868806)
12. [Probiotiques du commerce en biofloc, Biology 2024](https://doi.org/10.3390/biology13050299)
13. [Komal et al. 2024, tilapia en raceway d'étang (sans biofloc)](https://doi.org/10.1177/00368504241257128)
14. [Yu et al. 2023, revue du biofloc en pisciculture](https://doi.org/10.3390/antiox12020398)
15. [Raza et al. 2024, revue du biofloc](https://doi.org/10.3390/ani14101489)
16. [Biofloc : ce qui marche, ce qui échoue, revue 2024](https://doi.org/10.1155/2024/7496572)
17. Avnimelech, Biofloc Technology: A Practical Guide Book, 3e édition (texte numérisé, quelques chiffres mal lus)
18. Ekasari 2014, thèse, université de Gand, ISBN 978-90-5989-738-0
22. [Lorenzen 2000, dynamique des populations de tilapia, chapitre de livre (partie 6.2.2 sur la mortalité)](http://fisheriessolutions.org/wp-content/uploads/2015/02/Lorenzen_2000_Tilapia.pdf)
21. [Maas et al. 2021, enzymes et probiotique chez le tilapia du Nil, 39 à 103 g, 42 jours à 27,5 °C, eau claire](https://doi.org/10.1016/j.aquaculture.2020.736226)
20. [Avnimelech 2012, azote 15, Global Aquaculture Advocate](https://www.globalseafood.org/advocate/nitrogen-isotope-evaluating-protein-uptake-biofloc-systems/)
19. [Fougeray 2026, mémoire sur le sandre en biofloc (eau à 22,5 °C)](https://dumas.ccsd.cnrs.fr/dumas-05899695)
23. [Schrama et al. 2018, énergie nette, truite et tilapia du Nil](https://doi.org/10.1017/S0007114518000259)
24. Haidar 2016, thèse, université de Wageningen, aliments et énergie chez le tilapia du Nil
25. [Mishrigi et Kubo 1978, oxygène consommé par le tilapia du Nil à 20 et 26 °C, 1,5 à 186 g](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/23635/29%282%29_P100-109.pdf)
26. Rossi et al. 2023, Science of the Total Environment 873, 162275, température et algues
27. Potentiel méthane de boues d'écloserie en eau saumâtre, 2021, Applied Sciences 11, 552
28. [Manuel de Cornell, chapitre 12, modèles de qualité de l'eau](https://ecommons.cornell.edu/bitstream/handle/1813/2804/12_chapter12.pdf?sequence=9&isAllowed=y)
29. [Hargreaves 2013, SRAC 4503, biofloc](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf)
30. [Elbahrawi 2021, thèse, université Western Ontario, cellulose et boues activées](https://uwo.scholaris.ca/server/api/core/bitstreams/c661282f-b93c-4eb1-8fd5-23465ffca3ff/content)
31. [Ahmed 2020, thèse, université Western Ontario, dégradation de la cellulose](https://uwo.scholaris.ca/server/api/core/bitstreams/31b5fd4e-d490-4d7e-8e5f-1e6ef2f39344/content)

### 10.2 Recherche web

Trouvées en décembre 2026 par recherche web, résumés seulement. Les sources déjà présentes dans `REFERENCES.md` restent valables.

1. [Paramètres ASM1, plages de la littérature](https://iwaponline.com/wpt/article/17/1/268/85067/Evaluation-and-optimization-of-ASM1-parameters)
2. [Koch et al. 2000, calage d'ASM3 (Suisse)](https://ethz.ch/content/dam/ethz/special-interest/baug/ifu/water-management-dam/documents/education/Lectures/UWM3/koch_et_al_2000.pdf)
3. [Thèse, Université technique d'Istanbul (valeurs ASM3)](https://polen.itu.edu.tr/server/api/core/bitstreams/6756361b-04f7-4bab-82bb-712f704f2019/content)
4. [Cinétique AOB/NOB en granules (2009)](https://link.springer.com/article/10.1007/s00253-009-2011-y)
5. [Facteurs de croissance des AOB et NOB](https://pubmed.ncbi.nlm.nih.gov/21345481/)
6. [Mortalité AOB/NOB selon l'aération](https://www.researchgate.net/publication/287348351_Role_of_solids_retention_time_and_alternating_aerobic-anoxic_conditions_in_the_selection_of_nitrifying_biomass_in_activated_sludge_systems)
7. [Température et nitrification en RAS (DTU)](https://orbit.dtu.dk/en/publications/impact-of-temperature-on-ammonium-and-nitrite-removal-rates-in-ra/)
8. [Température et ammoniac libre sur la nitrification](https://www.sciencedirect.com/science/article/abs/pii/S1359511307003054)
9. [Anthonisen et al. 1976](https://pubmed.ncbi.nlm.nih.gov/948105/)
10. [Modèle de la rivière Aroostook, Maine DEP 2004](https://www.maine.gov/dep/water/monitoring/rivers_and_streams/modelinganddatareports/aroostook/Aroostook%20River%202004%20Modeling%20Report.pdf)
11. [Calage de la croissance des algues, MDPI 2018](https://mdpi.com/2077-1312/6/4/137/htm)
12. [Transfert d'O₂ en bioréacteur à membrane](https://pubmed.ncbi.nlm.nih.gov/22049761/)
13. [Boyd 1998, aération des étangs](https://ecowin.org/pdf/documents/Boyd%201998%20pond%20aeration%20systems.pdf)
14. [Rendement des aérateurs, Global Seafood Alliance](https://www.globalseafood.org/advocate/efficiency-of-mechanical-aeration/)
15. [Transfert air–eau du H₂S](https://www.researchgate.net/publication/8643786_Air-Water_Transfer_of_Hydrogen_Sulfide_An_Approach_for_Application_in_Sewer_Networks)
16. [Dégazage du CO₂ (note technique, source secondaire)](https://bioprocesstools.com/blog/dissolved-co2-bioreactor-scale-up/)
17. [Aération, Pêches et Océans Canada](https://waves-vagues.dfo-mpo.gc.ca/Library/451.pdf)
18. [EPS des boues activées](https://www.sciencedirect.com/science/article/abs/pii/S0043135421009003)
19. [Revue critique sur les EPS](https://www.researchgate.net/publication/317156422_Critical_review_of_EPS_production_synthesis_and_composition_for_sludge_flocculation)
20. [Bactéries mésophiles et température](https://link.springer.com/article/10.1007/s13201-020-1171-x)
21. [Guide biofloc crevette, Virginia Tech](https://www.pubs.ext.vt.edu/AREC/arec-314-practical-guide-for-rearing-pacific-white-shrimp-penaeus-vannamei-in-biofloc-systems.html)
22. [SRAC 282, tilapia en bacs](https://aquaculture.mgcafe.uky.edu/sites/aquaculture.ca.uky.edu/files/srac_282_tank_culture_of_tilapia.pdf)
23. [Ebeling et al. 2006 (stœchiométrie)](https://www.aesweb.org/presentations/biofloc/lasvegas2006/Review%20of%20autotrophic%20and%20heterotrophic%20bacterial%20control%20of%20ammonia-nitrogen%20in%20zero-exchange%20production%20systems-%20stoichiometry%20and%20experimental%20verification.pdf)
24. [Aquaculture 533 (2021), énergie d'entretien](https://edepot.wur.nl/537365)
25. [Modèle bioénergétique factoriel du tilapia](https://www.researchgate.net/publication/319991622_Bioenergetics-Based_Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_Produced_under_Commercial_Conditions)
26. [Israeli J. Aquaculture, besoins du tilapia](https://ija.scholasticahq.com/article/20354.pdf)
27. [Modèle nutritionnel, énergie et protéines du tilapia](https://www.researchgate.net/publication/251502754_Development_of_a_nutritional_model_to_define_the_energy_and_protein_requirements_of_tilapia_Oreochromis_niloticus)
28. [Énergie nette : amidon et fibres, Wageningen](https://research.wur.nl/en/publications/energy-utilisation-efficiencies-of-digestible-starch-and-non-star/)
29. [Énergie nette selon la température](https://edepot.wur.nl/634101)
30. [Schrama et al. 2018, énergie nette](https://www.researchgate.net/publication/323968457_Energy_efficiency_of_digestible_protein_fat_and_carbohydrate_utilisation_for_growth_in_rainbow_trout_and_Nile_tilapia)
31. [Composition du tilapia en cages selon le poids](https://www.researchgate.net/publication/276156794_Length-weight_relationship_and_prediction_equations_of_body_composition_for_growing-finishing_cage-farmed_Nile_tilapia)
32. [Composition du tilapia, Sakon Nakhon](https://www.researchgate.net/publication/373573869_Analysis_of_the_Nile_Tilapia_fish's_Oreochromis_niloticus_L_proximate_composition_in_Sakon_Nakhon_province_Thailand_The_proximate_composition_of_Nile_Tilapia_fish_Oreochromis_niloticus_L)
33. [Digestibilité des ingrédients, tilapia du Nil](https://www.sciencedirect.com/science/article/abs/pii/S0044848604007148)
34. [Digestibilité, SciELO (maïs, son, amidon)](https://www.scielo.br/j/pab/a/MHfXYzCYQ5xWnsTBSjjf5xf/?format=html&lang=en&ilang=en)
35. [Digestibilité, SciELO (sources de protéines)](https://www.scielo.br/j/rbz/a/dkf6DQRy7KYNWWzNMQtn6bd/?format=html&lang=en&ilang=en)
36. [Quotient respiratoire de Tilapia mossambica](https://link.springer.com/article/10.1007/BF00347950)
37. [Modèle de RAS (RQ supposé 0,85)](https://doi.org/10.3390/su18084104)
38. [Revue bien-être du tilapia du Nil (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/)
39. [Tilapia en eaux géothermales, Tunisie](https://www.academia.edu/14507290/Effects_of_water_temperature_on_growth_and_sex_ratio_of_juvenile_Nile_tilapia_Oreochromis_niloticus_Linnaeus_reared_in_geothermal_waters_in_southern_Tunisia)
40. [Production d'hiver du tilapia du Nil](https://www.researchgate.net/publication/346918324_Improving_winter_production_of_Nile_tilapia_What_can_be_done)
41. [Tran-Duy, appétit et O₂ (Wageningen)](https://research.wur.nl/en/publications/feed-intake-growth-and-metabolism-of-nile-tilapia-oreochromis-nil/)
42. [Hypoxie chronique, tilapia du Nil](https://www.sciencedirect.com/science/article/abs/pii/S1095643320301203)
43. [El-Shafai et al. 2004, NH₃ chronique](https://ui.adsabs.harvard.edu/abs/2004Aquac.232..117E/abstract)
44. [Evans et al., NH₃ aigu (LC50)](https://digitalcommons.unl.edu/cgi/viewcontent.cgi?article=1536&context=usdaarsfacpub)
45. [Atwood et al. 2001, nitrite, taille et chlorure](https://www.researchgate.net/publication/232847781_Toxicity_of_Nitrite_to_Nile_Tilapia_Effect_of_Fish_Size_and_Environmental_Chloride)
46. [SRAC 462, nitrite en étang](http://agrilife.org/fisheries/files/2013/09/SRAC-Publication-No.-0462-%E2%80%93-Nitrite-in-Fish-Ponds.pdf)
47. [Trois cas d'empoisonnement au nitrite en RAS](https://actavet.vfu.cz/media/pdf/avb_2005074010129.pdf)
48. [H₂S en aquaculture, Global Seafood Alliance](https://www.globalseafood.org/advocate/hydrogen-sulfide-toxic-but-manageable/)
49. [H₂S, tilapia et milkfish, Philippines](https://link.springer.com/article/10.1023/A:1003420312764)
50. [Monsees et al. 2017, nitrate](https://thefishsite.com/articles/chronic-exposure-to-high-nitrate-concentration-reduces-growth-and-affects-health-of-juvenile-nile-tilapia-in-ras)
51. [CO₂ en RAS, Aquacultural Engineering 2012](https://archimer.ifremer.fr/doc/00072/18324/16001.pdf)
52. [CO₂ en aquaculture (fournisseur)](https://aquaculturefrance.com/en/blog/carbon-dioxide-in-aquaculture-the-silent-killer-b144.html)
53. [Revue « Water quality in biofloc technology »](https://www.scribd.com/document/789084162/Water-quality-in-biofloc-technology-BFT-an-applied-review-for-an-evolving-aquaculture)
54. [Alevins de tilapia en biofloc, solides et densité (2025)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12560881/)
55. [Dénitrification dans des bassins de décantation tropicaux](https://pmc.ncbi.nlm.nih.gov/articles/PMC3433476/)
56. [Vidange de l'estomac et retour de l'appétit](https://www.researchgate.net/publication/44843221_Effect_of_feeding_frequency_on_gastric_evacuation_and_the_return_of_appetite_in_tilapia_Oreochromis_niloticus_L)
57. [FAO, conduite de l'alimentation du tilapia](https://www.fao.org/fishery/docs/CDrom/T583/root/03.pdf)
58. [Besoin en protéines selon le poids](https://www.sciencedirect.com/science/article/abs/pii/S0044848609008849)
59. [Bilan d'énergie du tilapia filtrant des algues](https://www.researchgate.net/publication/230088487_Can_fish_survive_by_filter-feeding_on_microparticles_Energy_balance_in_tilapia_grazing_on_algal_suspensions)
60. [Appareil filtrant du tilapia du Nil](https://www.researchgate.net/publication/229993766_The_development_and_structure_of_pharyngeal_apparatus_associated_with_filter_feeding_in_tilapias_Oreochromis_niloticus)
61. [Retenue des particules sans branchiospines](https://www.sciencedirect.com/science/article/abs/pii/S0944200613000834)
62. [Taille des flocs et valeur nutritive](https://www.researchgate.net/publication/260215902_The_size_of_biofloc_determines_the_nutritional_composition_and_the_nitrogen_recovery_by_aquaculture_animals)
63. [Farine de biofloc pour tilapia et carpe](https://www.researchgate.net/publication/324090835_Utilization_of_biofloc_meal_as_a_feed_ingredient_for_Nile_tilapia_and_common_carp)
64. [Composition du biofloc en élevage de tilapia](https://www.researchgate.net/publication/330100413_Microeukaryote_community_and_the_nutritional_composition_of_the_biofloc_during_Nile_tilapia_culture_in_water-reusing_biofloc_systems)
65. [Avnimelech 2007, floc mangé par le tilapia](https://www.researchgate.net/publication/248341155_Feeding_with_microbial_floc_by_tilapia_in_minimal_discharge_bioflocs_technology_ponds)
66. [Bambi Langa 2026, ration réduite en biofloc](https://onlinelibrary.wiley.com/doi/full/10.1155/are/6748659)
67. [Excrétion de l'azote et urée, tilapia d'eau douce](https://www.journals.uchicago.edu/doi/abs/10.1086/physzool.66.6.30163745)
68. [Tilapia du Nil en eau alcaline](https://www.researchgate.net/publication/338350567_Transcriptome_changes_for_Nile_tilapia_Oreochromis_niloticus_in_response_to_alkalinity_stress)
69. [Avnimelech, sols d'étang](https://www.researchgate.net/publication/222413258_Shrimp_and_fish_pond_soils_Processes_and_management)
70. [O₂ des étangs tropicaux (2026)](https://www.tandfonline.com/doi/full/10.1080/02705060.2026.2717833)
71. [Bilan d'O₂ en étang (thèse)](https://fagr.stafpu.bu.edu.eg/Agricultural%20Engineering/1241/publications/Samir%20Ahmad%20Ali_3.pdf)
72. [Vitesse de chute des bioflocs](https://www.researchgate.net/publication/350445601_Settling_velocity_distribution_of_bioflocules_generated_with_different_carbon_sources_during_the_rearing_of_the_river_shrimp_Cryphiops_caementarius_with_biofloc_technology)
73. [Hydrolyse des boues d'écloserie (anaérobie)](https://www.researchgate.net/publication/348326367_Biomethane_Potential_of_Sludges_from_a_Brackish_Water_Fish_Hatchery)
74. [Bilan N, P, C du tilapia en biofloc (2025)](https://doi.org/10.3390/su17135670)
75. [Probiotiques : source déjà citée dans REFERENCES.md](https://doi.org/10.1016/j.aninu.2023.05.016)
76. [Bacillus multisouche en biofloc tilapia](https://www.mdpi.com/2673-9496/6/3/33)
77. [Volatilisation de l'ammoniac, étangs MEDLI](https://science.qld.gov.au/__data/assets/pdf_file/0025/273373/qwmn-medli-pond-chemistry-module.pdf)
78. [Démarrage du floc](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7241270/)
79. [FAO AC168E, tilapia sans oxygène](https://www.fao.org/4/ac168e/ac168e00.htm)
80. [Vidange de l'estomac d'un poisson plat, qui cite 1,7 pour le tilapia du Nil](https://www.maxapress.com/article/doi/10.1155/2024/1803613)
81. [Glucides chez le tilapia, méta-analyse](https://agris.fao.org/search/en/records/64746aec2d3f560f80a86628)
82. [Amidon ou fibres chez le tilapia du Nil, Wageningen](https://research.wur.nl/en/publications/the-effect-of-type-of-carbohydrate-starch-vs-nonstarch-polysaccha)
83. [Fréquence des repas du tilapia du Nil, mémoire NMBU](https://nmbu.brage.unit.no/nmbu-xmlui/handle/11250/227029)
84. [Nitrite et chlorure, poisson d'eau douce, Springer](https://link.springer.com/doi/10.1007/s10695-005-5744-2)
85. [Avnimelech 2007, page du résumé](https://www.sciencedirect.com/science/article/abs/pii/S0044848606008933)
86. [Nutriments et environnement chez le tilapia du Nil, Wageningen](https://research.wur.nl/en/publications/nutritional-value-of-macronutrients-for-nile-tilapia-environment-)
87. [Limites hautes de température de 14 Chlorella](https://link.springer.com/article/10.1007/BF02418020)
88. [Conditions de culture de Chlorella vulgaris](https://www.researchgate.net/publication/289881354_Effects_of_Culture_Conditions_on_Growth_and_Biochemical_Profile_of_Chlorella_Vulgaris)
89. [Température, lumière et croissance des algues, revue](https://www.jlakes.org/config/hpkx/news_category/2016-03-22/1-s2.0-S1364032115004839-main.pdf)
90. [Étude de cas Chlorella vulgaris, UPM](https://oa.upm.es/89116/1/10360326.pdf)
91. [Boues activées en digestion, qui cite deux vitesses pour les EPS](https://www.sciencedirect.com/science/article/abs/pii/S0043135416302020)
92. [Modèle de boues activées à forte charge](https://www.researchgate.net/publication/314516010_Mathematical_Modeling_of_Carbon_Removal_in_the_High-Rate_Activated_Sludge_System_Model_Presentation_and_Application)
93. [Bonnes pratiques en aquaculture recirculée](https://www.researchgate.net/publication/229953454_Better_Management_Practices_for_Recirculating_Aquaculture_Systems)
94. [Boues d'aquaculture et marais filtrants](https://www.researchgate.net/publication/222317468_Aquaculture_Sludge_Removal_and_Stabilization_within_Created_Wetlands)
95. [Tilapia et carpe argentée devant les algues vertes et bleues](https://www.researchgate.net/publication/273133851_Selective_feeding_of_Nile_tilapia_and_silver_carp_on_green_algae_and_cyanobacteria_in_aquaculture)
96. [Algues mangées par la larve de tilapia](https://www.sciencedirect.com/science/article/abs/pii/S0044848604002595)
97. [Glucides chez le tilapia, méta-analyse de Maas 2020](https://edepot.wur.nl/514544)
98. [Bilan d'azote et de phosphore d'une écloserie de tilapia](https://www.researchgate.net/publication/340266836_Nitrogen_and_Phosphorus_budget_for_Nile_tilapia_hatchery_Egyptian_Journal_for_Aquaculture)
99. [Rejets d'un élevage en cages](https://www.researchgate.net/publication/369392575_Modeling_of_waste_outputs_in_the_aquatic_environment_from_a_commercial_cage_farm_under_neotropical_climate_conditions)
100. [Azote d'un étang tropical semi-intensif](https://www.researchgate.net/publication/230099227_The_Nitrogen_Budget_of_a_Tropical_Semi-Intensive_Freshwater_Fish_Culture_Pond)
101. [Adaptation du tilapia du Nil à la température, J. Thermal Biology 2022, 103206](https://doi.org/10.1016/j.jtherbio.2022.103206)
102. [Kim et al. 2022, dégradation de la cellulose avec oxygène](https://pubmed.ncbi.nlm.nih.gov/34461471/)
103. [Burggren et al. 2019, oxygène consommé par le genre Oreochromis, J. Fish Biology](https://onlinelibrary.wiley.com/doi/abs/10.1111/jfb.13945)
104. [Nawwab 1987, thèse, université de Stirling, prise alimentaire du tilapia du Nil](https://www.storre.stir.ac.uk/handle/1893/31334)
105. [Bissinger et al. 2008, température et croissance du phytoplancton](https://nora.nerc.ac.uk/id/eprint/5372/)
106. [Eppley 1972, température et croissance du phytoplancton](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1972/704/eppley.pdf)
107. [Ji et al. 2017, algues et CO₂, tableau 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5853874/table/T2)
108. [Atténuation de la lumière par les particules (mer)](https://www.vliz.be/imisdocs/publications/ocrd/229784.pdf)
109. [Modèle de culture de Chlorella, lumière](https://arxiv.org/pdf/2108.10009)
110. [Delaide et al. 2018, boues d’élevage recirculé](https://orbi.uliege.be/bitstream/2268/225286/1/N%c2%b0674%20-%20Delaide%202018.pdf)
111. [Thèse de Wageningen, DCO de l’aliment et des nutriments](https://edepot.wur.nl/311243)
112. [Litaiff et al. 2023, aliments à 33 % de protéines pour juvéniles de tilapia](https://www.scielo.br/j/cab/a/vQTLbDjHWYft9MHv5mswgpK/?lang=en)
113. [Ribeiro et al. 2006, phosphore total chez l’alevin de tilapia](https://doaj.org/article/892960e2259a4004b0557a531c6a26a4)
114. [Protéine vraie des bactéries (nutrition des ruminants)](https://www.uky.edu/Ag/AnimalSciences/instruction/asc684/PDF/JDS75_2618.pdf)
115. [Acides nucléiques dans des aliments à base de bactéries](https://link.springer.com/content/pdf/10.1186/1751-0147-49-33.pdf)
116. [Protéine de bactéries chez la crevette à pattes blanches](https://www.sciencedirect.com/science/article/abs/pii/S0377840122003479)
117. [Protéine de champignon (Paecilomyces variotii) chez le tilapia du Nil](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6032277)
118. [Farine de Chlorella sorokiniana chez le tilapia](https://revistas.usp.br/sa/en/article/view/142944)
119. [Composition du tilapia du Nil élevé en eau recyclée](https://www.researchgate.net/publication/375641831_Growth_Performance_and_Biochemical_Composition_of_Nile_Tilapia_Oreochromis_niloticus_Reared_in_Membrane_Bioreactor_Treated_Wastewater)
120. [Réduction des sulfates dans un sédiment marin, deux affinités](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_miscellaneous_889428309)
121. [Saltzman et Cooper, H₂S, citant Millero et al. 1987](https://dx.doi.org/10.2307/1352015)
122. [Bactéries nitrifiantes, pH et température (synthèse)](https://taylorandfrancis.com/knowledge/Engineering_and_technology/Biomedical_engineering/Nitrifying_bacteria)
123. [Manque d’oxygène chez Tilapia nilotica, 1973](https://link.springer.com/article/10.1007/BF00348684)
124. [Camargo Valero et Mara 2010, départ de l’ammoniac dans l’air](https://eprints.whiterose.ac.uk/id/eprint/42803/)
125. [DCO par gramme de matière volatile, boues activées](https://open.uct.ac.za/items/c7d52357-6969-4c3f-bb65-fc3e7f4f2016)
126. [Oxygène et prise alimentaire du tilapia du Nil, 2012](https://open-science.unesco.org/records/qf7tk-2r933)
127. [Zemach, prise alimentaire et croissance du tilapia du Nil, de la larve à 700 g](https://www.researchgate.net/publication/394520902_Feeding_and_Growth_Parameters_of_the_Tilapia_Oreochromis_Niloticus_in_the_body_weight_range_from_newly_hatched_larvae_about_5_mgrams_to_about_700_grams)
128. [Acide nitreux libre et bactéries à nitrite, étude de 2019 qui cite Vadivelu](https://wsws.ijournals.cn/wswxtbcn/article/pdf/tb19081927)
129. [QUAL2K, rivière Yellowstone, Montana DEQ 2013](https://deq.mt.gov/files/Water/WQPB/Standards/PDF/LowerYellowstoneModel2013/WQPBDMSTECH22FinalCombo.pdf)
130. [QUAL2K, étude de cas en Irak](https://ijce.uoanbar.edu.iq/ijce/article/download/169/169)
131. [Bowen 1979, tilapia mangeur de détritus, lac Sibaya](https://agris.fao.org/search/en/records/65dfe93e6eef00c2cea3564f)
132. [Régime et digestion d’Oreochromis niloticus, lac Langeno](https://link.springer.com/article/10.1023/A:1003807318933)
133. [Liu et al. 2022, froid mortel chez le tilapia du Nil](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9495169/)
134. [Thèse, université du Michigan, ammoniac chez le tilapia du Nil](https://d.lib.msu.edu/etd/28868/FULL_TEXT/view)
135. [ASM1, valeurs par défaut (WaterTAP)](https://watertap.readthedocs.io/en/0.6.0/technical_reference/property_models/ASM1.html)
136. [ASM1, tableau des plages](https://www.scribd.com/document/394700371/asm1-2004-pdf)
137. [Vitesses de dénitrification, boues activées, Water SA](https://www.scielo.org.za/pdf/wsa/v35n1/a13v35n1.pdf)
138. [Tilapia en biofloc, décanteur, essais UVI](https://core.ac.uk/download/372999248.pdf)
139. [Décanteur en biofloc, bar rayé hybride 2022](https://digitalcommons.unl.edu/usdaarsfacpub/2614)
140. [Northcott 1988, thèse, université de Stirling, filtration chez le tilapia](https://www.storre.stir.ac.uk/bitstream/1893/31144/1/Northcott%20-Thesis.pdf.pdf)
141. [Capture du zooplancton par le tilapia du Nil, Zoologia 2015](https://doaj.org/article/adbf8b2361fa43f2913dc8032519a7c4)
142. [Coût de la filtration chez un poisson filtreur (menhaden)](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1980/784/durbin.pdf)
143. [Matière organique des étangs intensifs, 1995](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........3c105d05e81f4420112cb881e375c74b)
144. [Oxygène critique en biofloc, crevette](https://www.globalseafood.org/advocate/survival-of-pacific-white-shrimp-juveniles-after-exposure-to-critical-oxygen-levels-in-biofloc-culture/)
145. [Azaza et Dhraief 2020, température et appétit du tilapia du Nil](https://www.researchgate.net/publication/343009134_Modeling_the_Effects_of_Water_Temperature_on_Growth_Rates_Gastric_Evacuation_and_the_Return_of_Appetite_in_Juvenile_Nile_Tilapia_Oreochromis_niloticus_L)
146. [Urée dans un étang d’eau douce très riche](https://int-res.com/abstracts/ame/v13/n3/p303-311)
147. [Remise en suspension du sédiment, étangs à poissons et crevettes](https://archimer.ifremer.fr/doc/00000/1224/874.pdf)
148. [Padeniya et al. 2023, Streptococcus iniae et probiotique en biofloc](https://doi.org/10.1111/jfd.13833)
149. [Laverde et al. 2026, méta-analyse, le système d’élevage change l’effet du probiotique](https://doi.org/10.1111/raq.70199)
150. [Méta-analyse brésilienne 2026, gain de poids du tilapia sous probiotique](https://www.scielo.br/j/cab/a/7SLRDSNCzFXpG56n4gxRRFM/?lang=en)
151. [FAO, sélection des souches probiotiques et gènes de résistance](https://openknowledge.fao.org/server/api/core/bitstreams/2fda2226-b000-4cee-8186-8cacab86316b/content)
152. [Bacillus halotolérants de la grande sebkha d’Oran](https://sciforum.net/paper/13139)
153. [Bactéries lactiques de poissons au large de Mostaganem](https://doi.org/10.3390/life13091833)
154. [Biofloc et Bacillus en bassins de terre sans bâche, AACL Bioflux 2022](https://bioflux.com.ro/docs/2022.424-435.pdf)
155. [Bassins agricoles empoissonnés en Algérie, thèse de l’université de Biskra](http://thesis.univ-biskra.dz/6949/1/Th%C3%A8se%20doctorat%20finale%20Mechouma%20hakim%20010.pdf)
156. [Bacillus subtilis et licheniformis dans l’eau d’élevage du tilapia](https://doi.org/10.1007/s10499-024-01503-6)
157. [Bacillus velezensis S141 dans l’aliment du tilapia du Nil](https://pubmed.ncbi.nlm.nih.gov/42309366/)
158. [Bacillus velezensis AAHM-BV2302 et Streptococcus agalactiae](https://doi.org/10.3390/antiox14111356)
159. [Mélange de deux Bacillus en aquaponie, tilapia du Mozambique](https://doi.org/10.1080/10454438.2021.1986192)
160. [DGRSDT, programmes nationaux de recherche](https://pnr.dgrsdt.dz/)
