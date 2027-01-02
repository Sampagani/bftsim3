# Référentiel des formules de calcul

Ce document donne **toutes les formules que BFTSim utilise**, fichier par fichier : ce que chacune calcule, sa forme, ses lignes dans le code, et sa comparaison avec votre référentiel (fichier `REFERENTIEL-BFT.html`, 111 équations).

**Un seul calcul a été corrigé après la première version : l'entretien du poisson (numéro E34) : sa valeur (`a_E` 0,20 → 0,28) et l'effet de la température (`q10_maint` 1 → 1,8).** Aucun essai n'a été lancé. Les verdicts viennent de la lecture du code et des articles.

| Document | Contenu |
|---|---|
| `REFERENTIEL_FORMULES.md` (celui-ci) | 252 formules expliquées |
| `REFERENTIEL_FORMULES_LIGNES.md` | les 1535 lignes de calcul du code Python, copiées une par une, avec le numéro de leur formule |
| `REFERENTIEL_PARAMETRES.md` | la valeur, la plage et la référence de chaque paramètre |

## 1. Comment lire

| Signe | Sens | Nombre |
|---|---|---|
| ✅ | Même formule que le référentiel, ou formule classique connue | 88 |
| 🟡 | Le référentiel fait autrement, ou seulement une partie | 74 |
| ⬜ | Formule du code, absente du référentiel | 20 |
| ⚙️ | Simple gestion : arrondi, date, cumul, affichage | 70 |

- La colonne **Réf.** donne le numéro de l'équation dans votre référentiel.
- 🟡 ne veut pas dire « faux ». Souvent le code est plus complet.
- Votre référentiel prévient lui-même que ses sources R1 à R3 sont des documents faits avec une IA. Un accord avec lui n'est donc pas une preuve. Les vraies preuves sont les articles, notés [1] à [12] et listés en partie 7.
- Dans les formules : T = température (°C), Tk = T + 273,15, S = salinité (g/L), W = poids (g), N = nombre de poissons, M(C) = C/(K + C), `max(a ; b)` = le plus grand des deux.

## 2. À retenir

### 2.1 Les écarts qui comptent

| N° | Sujet | Ce que fait le code | Ce que disent les sources | Effet attendu |
|---|---|---|---|---|
| E34 | Énergie d'entretien `a_E` | ✅ **corrigé** : 0,28, soit 70 kJ/kg⁰·⁸/j (avant : 0,20, soit 50) | 56 à 89, moyenne 71, sur 8 essais de tilapia [1] ; 96 et 110 dans une thèse [2]. En unité de l'app : 0,22 à 0,35, moyenne 0,28 | Avant, le poisson simulé grossissait trop vite. Effet mesuré : −8 % de poids à 0,255 et −20 % à 0,315 |
| E28 | Eau filtrée par le poisson | 0,08 **par heure** | 0,04 **par jour** dans votre référentiel | **Le code a raison** : à 100 g il donne 29 L/kg/h, et la mesure publiée environ 25. La valeur du référentiel est trop petite. Rien à corriger |
| E29 | Limite du floc mangé | 24 % de la ration complète de la table (depuis le 2 janvier 2027) | 20 à 30 % de la **croissance** vient du floc [3] ; 48 % de l'**azote** dans un essai préliminaire | Les deux mesures ne comptent pas la même chose : 40 → 18 % le 1er janvier 2027, puis 24 % le 2 janvier avec la protéine du floc corrigée (`REFERENCES.md` n° 54) ; à confirmer par une mesure de terrain |
| E38 | Protéine gardée `k_p` | 0,54 fixe | 53 % au mieux, et 32 % quand l'aliment est très riche en protéine [2] | Avec un aliment très protéiné, l'app est trop optimiste |
| E34 | Température et entretien | ✅ **corrigé** : × 1,8 pour 10 °C de plus (avant : aucun effet) | + 63 % de 24 à 32 °C, soit × 1,84 pour 10 °C [9] ; × 1,79 pour l'oxygène au repos, de 18 à 38 °C [10]. En sens contraire : très peu d'effet à 100 g et plus, de 20 à 26 °C [8] | Rien ne change à 28 °C. Entretien plus faible de 25 % à 23 °C, plus fort de 27 % à 32 °C |
| C16 | Vitesse des déchets lents `k_H_XF` | 5,2 par jour à 30 °C | 0,5 à 5,8 à 30 °C pour la cellulose avec oxygène [11] [12] ; 0,11 à 0,15 sans oxygène [6], formule différente, pas comparable | Dans le haut de la plage : à caler sur vos MES. À 1 par jour, un essai déjà fait donne plus de boues (MES 371 au lieu de 240) et 4,6 % de poids en moins |
| I3 | Coût par kg de poisson | divisé par toute la récolte | divisé par le poids gagné | Coût affiché un peu plus bas. À dire à l'écran, ou à changer |
| V2 | Dose de mélasse du site Vite (page Académie) | 6,5 kg pour 4,5 kg d'aliment à 32 % | Le moteur donne 2,7 kg pour le même repas | **2,4 fois trop** : risque de chute d'oxygène. Même calcul dans l'app `app_mobile_expo` |
| V3 | Dose de carbone du site Vite (page Carbone) quand l'O₂ est très bas | baisse de 8 % seulement | Le moteur arrête tout sous 2,5 mg/L d'O₂ | Le site conseille du carbone quand il ne faut pas en donner |

### 2.2 Ce qui est solide

- **Chimie de l'eau** : NH₃ libre, pH, oxygène, CO₂ et azote dissous suivent les formules publiées, terme par terme.
- **Bilans de matière** : azote, carbone, DCO, phosphore, soufre et charge sont contrôlés pendant chaque calcul. Le référentiel ne contrôle que l'azote.
- **Nombres 7,14 ; 4,57 ; 3,57 ; 2,86** : le code ne les écrit pas, il les retrouve par l'équilibre des réactions, à peu près : la part d'azote prise par les bactéries est comptée en plus.
- **Énergie → croissance** : même équation que le référentiel, et `k_g` = 0,64 est confirmé par un article [2].

### 2.3 Ordre conseillé si vous voulez corriger

1. Site Vite et `app_mobile_expo` : reprendre la formule de carbone du moteur (V2 et V3). C'est une question de sécurité pour les poissons, et cela ne change aucun résultat de simulation.
2. `a_E` : **fait** (0,20 → 0,28). Les poids finaux baissent ; refaire les calages.
3. Le reste après vos premières pesées réelles.

## 3. Les formules, fichier par fichier

### A. Chimie de l’eau

Fichier `bftsim3/chemistry.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| A1 | 14 | Logarithme de 10, utilisé partout | LN10 = ln(10) | — | ⚙️ |
| A2 | 38-46 | Densité de l’eau salée (équation EOS-80) | ρ = (ρ0(T) + A(T)·S + B(T)·S^1,5 + C·S²)/1000 ; ρ0 = polynôme de degré 5 en T | — | ⬜ |
| A3 | 52-66 | Constantes d’équilibre du CO₂ et de l’eau | pK1 = 3404,71/Tk + 0,032786·Tk − 14,8435 ; pK2 = 2902,39/Tk + 0,02379·Tk − 6,4980 ; pKw = 4470,99/Tk − 6,0875 + 0,01706·Tk ; plus les termes de salinité | 4.3 | ✅ |
| A4 | 72-80 | Constantes de l’acide phosphorique (3 étapes) | KP1, KP2, KP3 = exp(a + b/Tk + c·ln Tk + termes de salinité) | 4.3 | 🟡 |
| A5 | 88-94 | Constante du borate (Dickson 1990) | KB = exp((−8966,9 − 2890,53·√S − …)/Tk + 148,0248 + …) | — | ⬜ |
| A6 | 106-119 | Passage des unités de l’app en mol par litre | Alk = alk/1000 ; DIC = dic/(12,011·1000) ; PO4 = po4/30,974/1000 ; bore = B35·S/35·ρ | — | ⚙️ |
| A7 | 126-162 | Le pH : l’app cherche le pH qui équilibre les charges | 0 = DIC·(K1·h + 2·K1·K2)/(h² + K1·h + K1·K2) + Kw/h − h + PO4·(KP1·h² + 2·KP1KP2·h + 3·KP1KP2KP3)/(…) + TB·KB/(h + KB) − Alk ; h = 10^−pH ; méthode de Newton, avec coupe en deux si elle sort des bornes | 4.3 | ✅ |
| A8 | 168-171 | CO₂ libre, bicarbonate et carbonate | CO₂ = DIC/(1 + K1/h + K1·K2/h²) ; HCO₃ = CO₂·K1/h ; CO₃ = CO₂·K1·K2/h² | 4.3 | ✅ |
| A8b | 226-244 | Carbone d’une eau d’après son alcalinité et son pH | formule A7 résolue pour DIC ; sans pH : DIC = 12·Alk (tout en bicarbonate) | 4.3 | ✅ |
| A9 | 201-205 | Pas de valeur négative à l’entrée | x = max(0 ; x) | — | ⚙️ |
| A10 | 220-225 | Passage entre alcalinité titrée (kit) et alcalinité du modèle | Alk titrée = Alk modèle − P/30,974 ; et l’inverse | 4.3 | 🟡 |
| A11 | 230-235 | pKa de l’ammonium (Emerson 1975) | pKa = 0,09018 + 2729,92/Tk + (0,1552 − 0,0003142·T)·I ; I = 19,9273·S/(1000 − 1,005109·S) | 4.1 | ✅ |
| A12 | 240-242 | pKa de l’acide nitreux (Anthonisen 1976) | pKa = 2300/(Tk·ln 10) − 0,27·S/35 | 5.6 | ✅ |
| A13 | 248-249 | pKa du sulfure d’hydrogène | pKa = 7,04 − 0,012·(T − 25) − 0,15·S/35 | 5S.3 | 🟡 |
| A14 | 253 | Pression de vapeur de l’eau | Pv = exp(11,8571 − 3840,70/Tk − 216961/Tk²) | 4.4 | ✅ |
| A15 | 259-268 | Oxygène à saturation (Benson et Krause 1984) | ln C = −139,34411 + 1,575701e5/Tk − 6,642308e7/Tk² + 1,243800e10/Tk³ − 8,621949e11/Tk⁴ − S·(0,017674 − 10,754/Tk + 2140,7/Tk²) ; puis correction de pression | 4.4 | ✅ |
| A16 | 275-284 | CO₂ à saturation (Weiss 1974) | CO₂sat = K0(T ; S)·(P − Pv)·ppm | 4.9 | 🟡 |
| A17 | 289-299 | Azote gazeux à saturation (Hamme et Emerson 2004) | ln C = A0 + A1·Ts + A2·Ts² + A3·Ts³ + S·(B0 + B1·Ts + B2·Ts²) ; Ts = ln((298,15 − T)/Tk) | — | ⬜ |

Remarques :

- **A2** : Formule officielle UNESCO. Le référentiel n’en parle pas.
- **A3** : Le code ajoute la correction de salinité (Millero), que le référentiel n’a pas.
- **A4** : Le référentiel garde seulement KP2. Le code est plus complet.
- **A5** : Compte seulement en eau salée.
- **A7** : Même équilibre que le référentiel, avec en plus le borate et les trois étapes du phosphate.
- **A10** : Convention propre au modèle : le phosphore est compté depuis H₃PO₄.
- **A11** : Identique en eau douce. Le code ajoute l’effet du sel.
- **A12** : Le terme de sel est ajouté par le code, sans source trouvée.
- **A13** : Référentiel : 7,05 − 0,014·(T − 25). À 28 °C : 7,004 contre 7,008. Écart sans importance.
- **A15** : Mêmes coefficients. Le sel suit la formule d’origine, au lieu d’un simple facteur β.
- **A16** : Le référentiel cite CO₂sat sans donner sa formule.

### B. Composition des matières et équilibre des réactions

Fichier `bftsim3/states.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| B1 | 13 | Carbone de l’urée | C/N = 12,011/28,02 = 0,4287 g C par g N | — | ✅ |
| B2 | 87-112 | Contenu de chaque variable en azote, carbone, DCO, phosphore, soufre et charge | NO₂ : DCO = −48/14 ; NO₃ : −64/14 ; N₂ : −24/14 ; H₂S : 64/32,065 ; bactéries : 0,0875 g N/g DCO ; XS et EPS : 0,04 ; algues : 0,10 ; carbone organique : 0,375 g C/g DCO | 5.8, 5.9 | 🟡 |
| B3 | 143-150 | Équilibrage automatique de chaque réaction | coefficient de fermeture = −(somme de l’élément)/(contenu de la variable de fermeture) ; écart refusé au-dessus du seuil | 5.8, 5.9, 8.7 | ✅ |
| B4 | 168-180 | Matières en suspension (MES) | MES = (XH + XS + XALG + XAOB + XNOB + XI + XEPS + XF)/1,42 + XMIN ; si les minéraux sont coupés : 0,873 × DCO | 5.10 | 🟡 |
| B5 | `states.py` 167 | Passage de la DCO à la matière sèche (valeurs par défaut) | MES = DCO/1,42 ; matière sèche = 0,873 × MES | 8.1 | 📐 |

Remarques :

- **B1** : Vient des masses molaires.
- **B2** : Les rapports 48/14, 64/14 et 24/14 viennent de la chimie. Les teneurs en N et P sont des choix du modèle.
- **B3** : Les nombres 7,14 ; 3,57 ; 4,57 et 2,86 du référentiel ne sont pas écrits dans le code : ils sortent de ce calcul, corrigés de la part d’azote prise par les bactéries.
- **B4** : Référentiel : 0,873 × DCO + minéraux + zooplancton. Le code évite de compter deux fois les cendres : 1/1,42 = 0,704 est la part organique seule.

### C. Bactéries, algues et gaz

Fichier `bftsim3/biology.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| C1 | 162 | Pression de l’air selon l’altitude | P = 101,325·(1 − 2,25577e-5·h)^5,25588 | 4.4 | ✅ |
| C2 | 143-155 | Valeurs calculées au chargement | τ dosage = 1/24 j ; DCO → MS = 1/1,42 | 5.10 | ⚙️ |
| C3 | 165-171 | Rapport DCO/N qui permet au floc de prendre tout l’ammonium | R = 1/(Y_mél·((1 − f_EPS)·0,0875 + f_EPS·0,04)) | 5.11 | ✅ |
| C4 | 174-175 | Loi de Monod (freinage quand un aliment manque) | M(C ; K) = C/(K + C) | 5.2 | ✅ |
| C5 | 188-195 | Valeur de référence de la courbe du pH des nitrifiants | norme = 1/(1 + 10^(pHbas − pHopt) + 10^(pHopt − pHhaut)) ; pHopt = (pHbas + pHhaut)/2 | — | ⬜ |
| C6 | 201-275 | Table des réactions biologiques (ce que chaque réaction prend et rend) | croissance : −1/Y de substrat, + (1 − f_EPS) XH, + f_EPS XEPS ; nitrification : −1/Y de N, + N oxydé, + bactéries ; le reste est équilibré | 5.3, 5.8, 5.9 | ✅ |
| C7 | 288 | Azote rejeté, gardé pour le dosage | max(0 ; N) | — | ⚙️ |
| C8 | 290-302 | Dose de carbone une fois par jour | DCO = R·N rejeté·intervalle·f(O₂) ; f(O₂) = entre 0 et 1 de 2,5 à 3 mg/L d’O₂ | 5.11 | ✅ |
| C9 | 308-333 | Lecture des concentrations sans valeur négative ; salinité | x = max(0 ; x) ; S(g/L) = SAL/1000 | — | ⚙️ |
| C10 | 334-338 | NH₃ libre et acide nitreux libre | FA = TAN/(1 + 10^(pKa − pH)) ; FNA = NO₂/(1 + 10^(pH − pKa)) | 4.1, 5.6 | ✅ |
| C11 | 339-345 | Effet de la température sur les bactéries du floc | f = V^b·e^(b(1 − V)) ; V = (T − Tmin)/(Topt − Tmin) avant l’optimum, (Tmax − T)/(Tmax − Topt) après | 5.2 | 🟡 |
| C12 | 346-354 | Effet du probiotique sur les bactéries, plafonné par prudence | f = 1 + k·min(log_max ; log10(dose/référence)) au-dessus de la référence | — | ⬜ |
| C13 | 355-359 | Croissance des hétérotrophes | μ = μmax·f_T·f_prob·M(TAN)·M(O₂)·M(PO₄)·S/(K_S + S + mélasse)·XH | 5.2 | 🟡 |
| C14 | 360-365 | Mort des hétérotrophes et de l’EPS | r = b·XH·f_T, partagé en minéralisé, XS et inerte ; la part minéralisée suit min(1 ; O₂/rampe) | 5.3, 5.8 | 🟡 |
| C15 | 366 | Hydrolyse de la matière lente (XS) | r = k_H·(XS/(K_X·XH + XS))·XH·f_T | 5.1 | ✅ |
| C16 | 367-370 | Hydrolyse des déchets pauvres en azote (XF) | r = k_H_XF·(XF/(K_X·XH + XF))·XH·f_T·M(TAN)·M(PO₄) | 5.1 | 🟡 |
| C17 | 371 | Urée transformée en ammonium | r = k_urée·urée·f_T | 5.8 | ✅ |
| C18 | 372-373 | Dénitrification dans l’eau | r = q_den·M(NO₃)·K_O₂/(K_O₂ + O₂)·M(SS)·M(PO₄)·XH·f_T | 5.7 | ✅ |
| C19 | 376-381 | Température des nitrifiants et des algues | f = θ^(T − Tréf) ; au-dessus de Topt : × ((Tmax − T)/(Tmax − Topt))² | 5.4 | 🟡 |
| C20 | 382 | Effet du pH sur les nitrifiants | f = cloche(pH)/norme, au plus 1 ; cloche = 1/(1 + 10^(pHbas − pH) + 10^(pH − pHhaut)) | — | ⬜ |
| C21 | 383-385 | Croissance des AOB (ammonium → nitrite) | μ = μmax·f_T·f_pH·M(TAN)·M(O₂)·M(Alk)·M(PO₄)·X/(1 + (FA/K_I)^n) | 5.4, 5.6 | ✅ |
| C22 | 386-388 | Croissance des NOB (nitrite → nitrate) | μ = μmax·f_T·f_pH·M(NO₂)·M(O₂)·M(PO₄)·X/((1 + FA/K1)·(1 + FNA/K2)) | 5.5, 5.6 | 🟡 |
| C23 | 390-397 | Mort des nitrifiants | r = b·X·θ^(T − Tréf), partagé en minéralisé, XS et inerte | 5.3 | 🟡 |
| C24 | 400-410 | Croissance des algues avec la lumière qui baisse en profondeur | I = PAR·(1 − e^−τ)/τ ; τ = (k_fond + k_MES·MES)·profondeur ; μ = μmax·M(N)·M(CO₂)·M(I)·M(PO₄)·Q10^((T − 20)/10)·frein à chaud·X ; partage NH₄/NO₃ selon leur part | 5.12 | 🟡 |
| C25 | 411-412 | Mort des algues | r = b_ALG·X, partagé en minéralisé et XS | 5.12 | 🟡 |
| C26 | 415-418 | Transfert d’oxygène k_La réel | kLa = 24·kLa20·1,024^(T − 20)·α·e^(−k·MES)·(1 + renfort·max(0 ; 1 − O₂/cible))·multiplicateur | 4.5 | 🟡 |
| C27 | 420-422 | Oxygène qui entre, ou qui part si l’eau est sursaturée | entrée = kLa·max(0 ; sat − O₂) ; sortie = kLa·max(0 ; O₂ − sat) | 4.5 | ✅ |
| C28 | 424-427 | Échange de CO₂ avec l’air | flux = f_CO₂·kLa·(CO₂ libre − CO₂sat) | 4.9 | ✅ |
| C29 | 429-430 | Départ de l’azote gazeux | flux = f_N₂·kLa·max(0 ; N₂ − N₂sat) | — | ⬜ |
| C30 | 431-432 | Ammoniac qui s’évapore | r = k_NH3/profondeur·θ^(T − 20)·FA | — | ⬜ |
| C31 | 434 | Bicarbonate dosé selon le pH | dose = max(0 ; pH cible − pH)·gain/τ | 6.5 | 🟡 |
| C32 | 435-441 | Carbone dosé en continu | r = R·N rejeté par les poissons·f(O₂) | 5.11 | ✅ |
| C33 | 449-457 | Assemblage | dy/dt = table des réactions × vitesses | 4.6, 5.8 | ✅ |

Remarques :

- **C1** : Atmosphère normalisée.
- **C3** : Même idée que 6,07 g C par g N du référentiel, écrite en DCO. Ici 16,14 g DCO/g N, soit 6,05 g C/g N.
- **C5** : Sert à la formule du pH plus bas. Le référentiel ne freine pas les nitrifiants par le pH.
- **C6** : Mêmes bilans. Le code ajoute l’EPS et le phosphore.
- **C8** : La coupe quand l’O₂ est bas est une sécurité du code.
- **C11** : Même forme que l’équation 1.4 des poissons. Le référentiel laisse f_T des bactéries sans formule.
- **C12** : Hypothèse du modèle.
- **C13** : Référentiel : minimum entre carbone et azote, puis O₂ et alcalinité. Code : produit de tous les freins, plus le phosphore. Le produit freine plus quand deux éléments manquent ensemble.
- **C14** : Référentiel : (1 − f_XI) part directement en N. Le code en envoie une part en XS et freine sans O₂.
- **C15** : Même équation, écrite autrement.
- **C16** : Variable ajoutée par le code. Même forme que dans deux thèses sur la cellulose avec oxygène [11] [12]. k_H_XF = 5,2 /j est dans le haut de la plage publiée (0,5 à 5,8 à 30 °C).
- **C18** : Le code ajoute la température et le phosphore.
- **C19** : Le référentiel laisse f_T sans formule. Pour les algues, une étude de 2023 [4] donne Topt 30 ± 5 °C et Tmax 41 ± 6 °C : le Topt haut de 35 °C du code est dans le haut de la plage.
- **C20** : Absent du référentiel, présent dans d’autres modèles de nitrification.
- **C21** : Le code ajoute le pH, le phosphore et le frein à chaud.
- **C22** : Le référentiel ajoute l’alcalinité et le fer, absents ici.
- **C23** : Même partage que pour les hétérotrophes.
- **C24** : Mêmes freins, mais le code prend la lumière moyenne de Beer-Lambert puis Monod, au lieu de la formule de Steele. Manuel de Cornell [5] : 1 à 2 /j pour μmax ; 0,01 à 0,02 mg/L pour K_N (le code met 0,5).
- **C25** : Pas de mort dans l’équation du référentiel.
- **C26** : Le code n’a pas le terme EPS du référentiel et ajoute le renfort automatique. θ = 1,024 confirmé (1,005 à 1,030) [5].
- **C28** : Même forme, appliquée au CO₂ libre du calcul du pH.
- **C29** : Absent du référentiel.
- **C30** : Absent des équations du référentiel.
- **C31** : Le référentiel dose selon l’alcalinité. L’app a aussi ce mode, dans le moteur.

### D. Fond du bassin, soufre, décanteur

Fichier `bftsim3/env.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| D1 | 63 | Passage de la DCO aux matières sèches | 1/1,42 | 5.10 | ✅ |
| D2 | 130-160 | Lecture des valeurs ; kLa si le moteur ne le donne pas | mêmes formules que la partie C | 4.5 | ⚙️ |
| D3 | 161-166 | Dépôt des déchets au fond | r = v·(1 + β·XMIN/MES)/profondeur·XS ; minéraux : × r_min | 6.1 | 🟡 |
| D4 | 167-170 | Remise en suspension quand l’aération brasse fort | r = k·(kLa/kLa crit − 1)·dépôt | — | ⬜ |
| D5 | 172-180 | Oxygène mangé par le fond | r = k·θ^(T − Tréf)·O₂/(K + O₂)·dépôt aéré ; dépôt aéré = min(1 ; L_aér/charge) | — | ⬜ |
| D6 | 181-182 | Dénitrification au fond | r = f·k·θ^(T − Tréf)·NO₃/(K + NO₃)·dépôt sans O₂ | 5.7 | 🟡 |
| D7 | 183-185 | Fermentation du dépôt | r = k·θ^(T − Tréf)·K_NO3/(K_NO3 + NO₃)·dépôt sans O₂ | — | ⬜ |
| D8 | 186-188 | Production de sulfure (H₂S) au fond | r = (32/64)·k·θ^(T − Tréf)·K_NO3/(K_NO3 + NO₃)·SO₄/(K + SO₄)·dépôt sans O₂ | 5S.1 | 🟡 |
| D9 | 190-195 | H₂S oxydé ou évaporé | oxydé = k·O₂/(K + O₂)·H₂S ; évaporé = f·kLa·H₂S/(1 + 10^(pH − pKa)) | 5S.2, 5S.3 | 🟡 |
| D10 | 197-211 | Décanteur : ce qui y entre, en revient, y meurt et y dénitrifie | entrée = débit·efficacité·X ; retour = k·X ; mort = b·X ; dénitrification = q·M(NO₃)·M(XS)·XH | — | ⬜ |
| D11 | 213-217 | Eau d’appoint qui remplace l’évaporation | apport = taux d’évaporation·composition de l’eau d’appoint | 4.8, 6.4 | 🟡 |
| D12 | 228-235 | Assemblage | dy/dt = table des réactions × vitesses | 5S.2 | ✅ |

Remarques :

- **D3** : Référentiel : vitesse de Stokes fractale selon la taille du floc. Code : vitesse fixe, plus grande si le floc contient des minéraux.
- **D4** : Hypothèse du modèle.
- **D5** : Ordre de grandeur publié [5] : 1,5 g O₂/m²/j (1 à 2) sur boue vieillie, 4 (2 à 10) sur boue municipale.
- **D6** : Le référentiel ne la calcule que dans l’eau.
- **D7** : Absent du référentiel.
- **D8** : Référentiel : dans l’eau et le cône, selon les bactéries. Code : dans le dépôt, bloqué par le nitrate.
- **D9** : Même forme ; le référentiel ne donne pas la formule de l’oxydation.
- **D10** : Dans le référentiel, un traitement au cône seulement.
- **D11** : Le taux est saisi à la main. Le référentiel le calcule avec le vent et l’humidité.

### E. Poisson

Fichier `bftsim3/fish.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| E1 | 44 | Alcalinité apportée par l’ammonium rejeté | 1/14 éq par g de N | 5.9 | ✅ |
| E2 | 294 | Passage de la DCO aux matières sèches | 1/1,42 | 5.10 | ✅ |
| E3 | 47-55 | Lecture des tables de ration et de protéine selon le poids | valeur = v0 + (ln W − ln w0)/(ln w1 − ln w0)·(v1 − v0) | 2.1 | 🟡 |
| E4 | 58-71 | Aliment distribué seulement aux heures de repas | multiplicateur = (temps de repas dans le pas/pas)·24/durée totale des repas | 2.6 | ⚙️ |
| E5 | 102-111 | Même aliment avec plus ou moins de protéine | CP = CP·k ; les glucides font le complément ; DE suit l’écart calculé | — | ⚙️ |
| E6 | 113-115 | Énergie brute de l’aliment | GE = 23,6·CP + 39,5·lipides + 17,2·glucides | 2.3 | ✅ |
| E7 | 116-126 | Énergie et nutriments digestibles | DE = 23,6·ADC_P·CP + 39,5·ADC_L·lipides + 17,2·ADC_G·glucides | 2.3 | 🟡 |
| E8 | 127-134 | Énergie nette de l’aliment | NE = ne_cp·dCP + ne_fat·dL + ne_amidon·ADC·amidon + ne_fibre·ADC·fibre | 1.1 | 🟡 |
| E9 | 137-138 | Glucides par différence | NFE = max(0 ; 1 − CP − lipides − cendres − fibres − eau) | — | ✅ |
| E10 | 385-391 | Effet de l’oxygène sur l’appétit | f = [(O₂ − crit)/(K + O₂ − crit)]/[(réf − crit)/(K + réf − crit)], entre 0 et 1 | 1.5 | ✅ |
| E11 | 393-403 | Effet de la température sur l’appétit | f = V^b·e^(b(1 − V)), une branche de chaque côté de l’optimum | 1.4 | ✅ |
| E12 | 405-414 | Lecture des concentrations | x = max(0 ; x) | — | ⚙️ |
| E13 | 415-416 | Le chlore du sel protège du nitrite | protection = 1 + Cl/K_Cl | 7.4 | ✅ |
| E14 | 418-423 | NH₃ libre et H₂S libre | UIA = TAN/(1 + 10^(pKa − pH)) ; H₂S libre = H₂S/(1 + 10^(pH − pKa)) | 4.2, 5S.3 | ✅ |
| E15 | 425-433 | Floc disponible et sa part organique | floc = (XH + XS + XALG + XEPS)/1,42 ; part = floc/(floc + minéraux) | 5.10 | 🟡 |
| E16 | 435-438 | Freins de l’appétit par NH₃, NO₂ et H₂S | f = 1/(1 + (C/K)^n) | 1.6 | ✅ |
| E17 | 439-443 | Le probiotique réduit la perte d’appétit | f = 1 − (1 − f)·(1 − protection) | — | ⬜ |
| E18 | 444-445 | Frein par trop de MES (branchies) | f = 1/(1 + ((MES − crit)/échelle)^n) au-dessus de crit | 7.7 | 🟡 |
| E19 | 446-449 | Température, biomasse, frein de densité | B = N·W ; densité = B/(1000·V) ; f = 1/(1 + (densité/D50)^n) | 6.6 | 🟡 |
| E20 | 463-464 | Appétit | appétit = N·[base + part·max(0 ; a_F_petit·W^b_F_petit − base)]·f_T·f_O2·f_NH3·f_NO2·f_H2S·f_MES·f_densité | 2.1 | ✅ |
| E21 | 465-476 | Ration servie | ration = taux de la table(W)·B·part de ration ; ou la ration notée par l’éleveur | 2.1 | 🟡 |
| E22 | 478-507 | Composition retenue, gain de digestion du probiotique, énergie recalculée | ADC = min(0,97 ; ADC·(1 + gain)) ; DE = formule de la ligne « Énergie digestible » | 2.3 | 🟡 |
| E23 | 509 | Aliment perdu | perte = min(0,25 ; f_perte + f_densité·(1 − frein de densité)) | 2.1 | 🟡 |
| E24 | 510-511 | Vitesse de digestion | k = k0·Q10^((T − Tréf)/10), au plus 0,9 par pas | 2.6 | 🟡 |
| E25 | 512-543 | Repas : ce qui est servi, mangé, perdu, digéré | mangé = min(appétit ; ration·(1 − perte) ; place dans l’estomac) ; perdu = ration − mangé ; digéré = k·contenu de l’estomac | 2.1, 2.2 | ✅ |
| E26 | 545-558 | Composition et digestibilité du floc mangé | part de chaque type = X/total ; ADC du floc = somme des parts·ADC | 2B.5 | 🟡 |
| E27 | 560-563 | Le poisson retient-il le floc ? (branchiospines) | ES = a·W^b ; filtre = 1/(1 + e^(−k(d − ES))) ; capture = min(1 ; mucus + (1 − mucus)·filtre + vue·e^(−W/Wv)) | 2B.1, 2B.2 | ✅ |
| E28 | 565-567 | Floc qu’il peut filtrer | V = 0,024·V_filt·W^b·(1 + k·manque) ; pris = V·MES·capture·f_MES | 2B.3 | 🟡 |
| E29 | 568-573 | Floc réellement mangé | mangé = min(filtré ; place dans l’estomac·k ; part maximale·ration complète) | 2B.4, 2.2 | 🟡 |
| E30 | 574-586 | Floc retiré de l’eau | retiré = min(voulu ; ce que l’eau contient, au plus 50 % par pas) ; vitesse = retiré/disponible | 2B.8 | ✅ |
| E31 | 588-593 | Azote, phosphore et fèces du floc mangé | N = DCO mangée·Σ(part·teneur) ; fèces = DCO·(1 − ADC) | 3.2, 3.5 | ✅ |
| E32 | 595-597 | Énergie digestible totale | DE = digéré·DE aliment + floc·GE floc·ADC | 2.3 | ✅ |
| E33 | 598-610 | Bilan en énergie nette (mode facultatif) | bilan = NE aliment + DE floc·k_g − N·FHP·W^0,8·Q10^((T − Tréf)/10) | 1.1, 1.7 | 🟡 |
| E34 | 611-616 | Énergie d’entretien et bilan | entretien = N·a_E·W^b_e·Q10^((T − Tréf)/10)·(1 + coût de filtration) ; bilan = DE − entretien | 1.7, 1.8 | 🟡 |
| E35 | 617-618 | Énergie contenue dans 1 g de poisson | corps = a_ED + b_ED·W ; pour 1 g de plus : a_ED + 2·b_ED·W | 1.1b | ✅ |
| E36 | 620-627 | Croissance permise par l’énergie | dW = k_g·bilan/(N·énergie du gain), nourri ou à jeun | 1.1b, 1.7 | ✅ |
| E37 | 641-650 | Protéine digestible (aliment + floc) | DP = 6,25·N digéré·ADC_P + 6,25·f·Σ(DCO·ADC_P·teneur en N) × min(1 ; (0,34 / 0,65) / protéine du floc) | 2B.6 | ✅ |
| E38 | 637-644 | Croissance permise par la protéine | dW = k_p·(DP − N·a_P·W^b_p)/(N·0,16) | 1.7 | 🟡 |
| E39 | 646-651 | Croissance finale : le plus petit des deux | dW = min(énergie ; protéine), perte limitée à la moitié du poids par jour | 1.1b | ✅ |
| E40 | 653-655 | Mortalité de base | Z = Z_0·W^(−b_Z) | 7.1 | ✅ |
| E41 | 656-659 | Mortalité par manque d’O₂ | Z = Zmax·((crit − O₂)/crit)² | 7.2 | 🟡 |
| E42 | 660-664 | Mortalité par NH₃ | Z = Zmax·((UIA − crit)/(crit + UIA))² | 7.3 | 🟡 |
| E43 | 665-669 | Mortalité par nitrite, seuil relevé par le chlore | Z = Zmax·((NO₂ − crit)/(crit + NO₂))² ; crit = seuil·(1 + Cl/K) | 7.4 | 🟡 |
| E44 | 670-671 | Mortalité par H₂S | Z = Zmax·((H₂S − crit)/(crit + H₂S))² | 5S.4 | 🟡 |
| E45 | 672-676 | Mortalité par froid ou chaleur | Z = Zmax·min(4 ; (écart/4)²) | 7.5 | 🟡 |
| E46 | 677-680 | Mortalité totale | Z = min(1 ; base + stress) ; + Z_anoxie·(1 − O₂/seuil) sans oxygène ; morts = Z·N·W | 7.1 | 🟡 |
| E47 | 682-687 | Fèces, cendres et DCO de l’aliment | fèces = digéré·(1 − ADC_MS) ; DCO = masse·β | 3.5, 3.8 | ✅ |
| E48 | 688-704 | Azote et phosphore des fèces et de l’aliment perdu | N fèces = N digéré·(1 − ADC_P) ; P fèces = P digéré·(1 − ADC_phos) ; XS porte ce que sa composition permet, le reste va en XF ou se dissout | 3.2, 3.7 | 🟡 |
| E49 | 705-714 | Azote gardé et ammonium rejeté | gardé = min(protéine ; 0,16·croissance)/6,25 ; rejeté = digéré + floc − fèces − gardé ; urée = f0 + fmax·UIA/(UIA50 + UIA) | 3.1 à 3.4 | ✅ |
| E50 | 715-728 | Bilan du phosphore | gardé = min(P corps·croissance ; P absorbé) ; dissous = absorbé − gardé + lessivage | 3.7 | 🟡 |
| E51 | 729-743 | Oxygène respiré par les poissons | O₂ = DCO digérée − DCO du gain − DCO des fèces ; idem pour le floc ; limité si O₂ < 0,5 mg/L | 1.2, 1.3 | 🟡 |
| E52 | 744-756 | Carbone et CO₂ respiré | CO₂ = O₂·RQ·12/32 ; C organique = 0,375·DCO ; reste = contrôle du bilan | 3.6 | 🟡 |
| E53 | 788-833 | Échanges poisson → eau | par m³ : TAN, urée, O₂, CO₂, PO₄, fèces ; alcalinité + 1/14 éq par g de N | 4.6, 5.8 | ✅ |
| E54 | 835-866 | Avancée des compteurs | W = W + dW·dt ; N = N·(1 − Z·dt) ; estomac = estomac + mangé − digéré ; cumuls | 7.1 | ✅ |
| E55 | 868-879 | Protéine de l’aliment qu’il aurait fallu en moyenne | CP plateau = (besoin de croissance + entretien − protéine du floc)/aliment digestible | 1.7 | 🟡 |

Remarques :

- **E3** : Le référentiel ne donne pas de table de ration.
- **E4** : Le total du jour ne change pas.
- **E6** : Coefficients habituels en nutrition.
- **E7** : Référentiel : I × GE × un seul coefficient de digestibilité. Code : un coefficient par nutriment, plus précis.
- **E8** : Mode facultatif. Une étude de 2018 [1] donne 11,5·dCP + 35,8·dLip + 11,3·dGluc ; le code met 13,2 ; 33,5 ; 12,5.
- **E9** : Convention des tables d’aliments.
- **E11** : Le code permet un exposant différent au-dessus de l’optimum.
- **E15** : Même règle que pour les MES.
- **E16** : Le référentiel l’écrit pour NH₃ seulement, avec n = 2.
- **E17** : Hypothèse du modèle.
- **E18** : Le référentiel parle d’une perte (1 − ψ) sans formule. Conseil publié [3] : 200 à 500 mg/L, jamais plus de 1 000.
- **E19** : Référentiel : densité maximale fixe. Code : l’appétit baisse peu à peu.
- **E20** : base = a_F·W^b_F ; part = 0 sous 5 g, 1 dès 10,5 g, droite entre les deux. Même équation, sans la durée du jour (photopériode).
- **E21** : Dans le référentiel, la ration est une entrée.
- **E22** : Le gain du probiotique est une hypothèse du modèle.
- **E23** : Référentiel : perte fixe.
- **E24** : Référentiel : puissance 2/3 du volume de l’estomac et effet du poids. Code : proportionnel au contenu.
- **E25** : Aucun repas si O₂ ≤ O₂ critique.
- **E26** : Référentiel : dépend du pH de l’estomac. Code : moyenne selon la composition.
- **E28** : **Unités différentes** : le code compte V_filt par heure (0,08), le référentiel par jour (0,04). Le code est proche de la mesure publiée (environ 25 L par kg et par heure) : c’est la valeur du référentiel qui est trop petite.
- **E29** : Le plafond « part de la ration » n’est pas dans le référentiel. Repères : 20 à 30 % de la croissance vient du floc [3] ; 48 % de l’azote selon un essai préliminaire [7].
- **E33** : Étude 2018 [1] : NE d’entretien 44 ± 7 kJ/kg^0,8/j ; le code met 41.
- **E34** : Référentiel : exposant qui change avec le poids. a_E était à 0,20, sous presque toutes les mesures lues ; **corrigé à 0,28** (voir partie 2).
- **E35** : Dérivée exacte de E = a·W + b·W².
- **E36** : k_g = 0,64 confirmé : 64,5 % avec l’amidon, 58,4 % avec les fibres [2]. À jeun, même droite depuis le 1er janvier 2027 (`REFERENCES.md` n° 50) ; avant, le bilan était divisé par 0,85, sans source.
- **E38** : Le référentiel baisse k_p quand la ration approche du maximum (2.5). Une thèse [2] montre 53 % à DP/DE 16,6 g/MJ et 32 % à 27,4 : k_p = 0,54 fixe est près du maximum.
- **E41** : Référentiel : courbe de Hill avec un point à 50 %.
- **E42** : Référentiel : courbe de Hill.
- **E43** : Même protection ; autre forme de courbe.
- **E45** : Référentiel : exponentielle.
- **E46** : Référentiel : probabilités combinées, 1 − Π(1 − Z). Le code additionne puis plafonne.
- **E48** : Le partage XS/XF est propre au code.
- **E50** : Référentiel : part dissoute fixe. Code : ce qui n’est ni gardé ni dans les fèces.
- **E51** : Référentiel : respiration de repos + activité + digestion. Code : par bilan, donc toujours cohérent avec la croissance. Effet de la température publié [8] : fort à 4 g (Q10 ≈ 2,4), faible à 100 g et plus (≈ 1,1).
- **E52** : Référentiel : RQ qui change selon le nutriment brûlé. Code : RQ fixe.
- **E55** : Même besoin, retourné pour trouver la protéine de l’aliment.

### F. Moteur du simulateur

Fichier `bftsim3/engine.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| F1 | 26 | Rapport sodium/chlore du sel | Na/Cl = 22,98977/35,453 | — | ✅ |
| F2 | 62-83 | Volume à purger pour revenir à la cible de MES | V = volume·(MES − cible)/(c·(MES − algues) + algues) | 6.3 | 🟡 |
| F3 | 86-114 | Effet de la purge | floc·(1 − min(1 ; f·c)) ; dissous + f·(eau neuve − eau) ; f = V/volume | 6.3, 6.4 | ✅ |
| F4 | 117-133 | Échange d’eau pour baisser le nitrate | f = (NO₃ − cible)/(NO₃ − NO₃ eau neuve) | 6.4 | 🟡 |
| F5 | 136-151 | Dilution | C = C + f·(C eau neuve − C) | 6.4 | ✅ |
| F6 | 166-251 | Curage du fond | part = max((DCO/m² − cible)/DCO/m² ; idem en matière sèche) ; volume = boue/concentration | — | ⬜ |
| F7 | 346-352 | Pas de temps | pas = enregistrement/arrondi supérieur(enregistrement/pas max) | — | ⚙️ |
| F8 | 407-425 | État de départ et dose de floc de départ | XH = XH + (floc voulu − floc présent)·1,42 | — | ⚙️ |
| F9 | 430-462 | Température et lumière dans la journée, pannes | T = Tmoy − 0,5·ampl·cos(2π·h/24) ; PAR = max·sin(π·h/durée du jour) ; air = eau − 2 + 3·sin(…) ; aération = min des pannes | 2T.1, 4.7 | 🟡 |
| F10 | 466-514 | Départ des bilans, part de purge de l’alerte, première dose de carbone | inventaire = contenu·volume | — | ⚙️ |
| F11 | 521-528 | kLa réel (même formule que partie C) | kLa = 24·kLa20·1,024^(T − 20)·α·e^(−k·MES)·renfort·multiplicateur | 4.5 | 🟡 |
| F12 | 530-541 | Puissance électrique de l’aérateur | kW = kLa20·renfort·multiplicateur·9,09·volume/1000/SAE | 6.2 | 🟡 |
| F13 | 543-562 | Oxygène et carbone gazeux : produit, consommé, apporté | somme des réactions positives, négatives et de l’aération | 4.6 | ✅ |
| F14 | 567-582 | Cumuls (bicarbonate, carbone, kWh, gaz) | cumul = cumul + 0,5·dt·(début + fin) | 8.2, 8.4 | ✅ |
| F15 | 610-704 | Rejouer les actions notées par l’éleveur | carbone : DCO = kg·1000·DCO/g ; bicarbonate : éq = kg·1000/84 ; sel : Cl = NaCl/(1 + Na/Cl) ; eau, curage, phosphore | 6.3, 6.5, 7.4 | ✅ |
| F16 | 714-750 | Temps, dose de probiotique et sa baisse | dose = réf + excès·0,5^(dt/demi-vie) ; efficacité = log(dose/réf)/log(pleine/réf) | — | ⬜ |
| F17 | 754-757 | Ration imposée ; charge en azote donnée au dosage | charge = N rejeté·part de carbone autorisée | 5.11 | ✅ |
| F18 | 764-773 | Pas plus petits quand l’O₂ est bas | pas sûr = 0,5·O₂/consommation nette ; de 1 à 96 sous-pas | — | ⚙️ |
| F19 | 775-794 | Secours : ne jamais passer sous zéro | α = min(1 ; stock/(consommation·dt)) | — | ⚙️ |
| F20 | 798-821 | Avancée et cumuls des entrées | stock = stock + flux·dt | — | ⚙️ |
| F21 | 827-848 | Dose de carbone au moment prévu | DCO = TAN·R·f(O₂)·part autorisée ; produit = DCO/DCO par gramme | 5.11 | ✅ |
| F22 | 850-886 | Purge, échange et curage aux jours prévus | voir plus haut | 6.3 | ✅ |
| F23 | 888-900 | Sel ajouté contre le nitrite | Cl visé = rapport·NO₂ ; NaCl = (Cl visé − Cl)·(1 + Na/Cl) | 7.4 | 🟡 |
| F24 | 902-911 | Phosphate ajouté | PO₄ ajouté = max(0 ; cible − PO₄) | — | ⬜ |
| F25 | 913-934 | Bicarbonate pour garder l’alcalinité | éq = (cible + pas − alcalinité)/50,04 ; kg = éq·volume·0,084 | 6.5 | 🟡 |
| F26 | 936-952 | Floc de réensemencement | DCO = (floc visé − floc)·1,42 | — | ⬜ |
| F27 | 954-966 | Contrôle des bilans pendant le calcul | erreur = eau + poissons + fermeture − aération − entrées ; dérive = erreur/stock | 8.7 | ✅ |
| F28 | 971-991 | Temps, pH de chaque point, contrôle final | mêmes formules | 8.7 | ✅ |
| F29 | 995-1000 | Biomasse, gain, morts, aliment | gain = (N·W − N0·W0)/1000 | 8.1 | ✅ |
| F30 | 1014-1028 | Énergie de l’aliment en fin de cycle | GE, DE, NE, DP/DE, énergie du gain = 23,6·0,16 + 39,5·lipides | 2.3 | ✅ |
| F31 | 1029-1067 | Résultats finaux | survie = 100·N/N0 ; FCR = aliment/gain, en 3 formes : servi, mangé, avec les morts | 2.4, 8.11 | ✅ |
| F32 | 1070-1091 | Total des intrants | kg = g/1000 ; produit carboné = DCO/DCO par gramme | 8.2 | ✅ |
| F33 | 366 | Morts imposées du jour (essais et calage) | morts = Σ max(0 ; morts notées du jour) | — | ⚙️ |

Remarques :

- **F1** : Masses molaires.
- **F2** : Même formule, mais les algues ne se concentrent pas dans la purge.
- **F4** : Simple dilution.
- **F6** : Le référentiel ne calcule que la purge.
- **F9** : Référentiel : durée du jour par astronomie et bilan de chaleur. Code : courbes simples réglées à la main.
- **F12** : Référentiel : oxygène demandé/(24·α·SAE), au moins la puissance de brassage. Code : oxygène que l’appareil peut donner en eau propre, donc le courant ne baisse pas si le bassin a peu besoin d’O₂.
- **F14** : Méthode des trapèzes.
- **F16** : Hypothèse du modèle.
- **F23** : Le référentiel donne la protection, pas la dose.
- **F24** : Absent du référentiel.
- **F25** : Référentiel : consommation prévue + retour à la cible. Code : mesure puis remonte.
- **F26** : Absent du référentiel.
- **F27** : Fait pour N, C, DCO, P, S et la charge ; le référentiel ne le fait que pour N.
- **F31** : Le FCR sur le servi est celui du référentiel. Pas d’eFCR (avec la mélasse).

### G. Solveur (méthode de calcul)

Fichier `bftsim3/solver.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| G1 | 17-20 | Pas de Heun (ordre 2) et son erreur | y = y + 0,5·dt·(k1 + k2) ; erreur = 0,5·dt·(k2 − k1) | — | ⚙️ |
| G2 | 27-35 | Méthode de Runge-Kutta 4 (contrôle) | y = y + dt·(k1 + 2k2 + 2k3 + k4)/6 | — | ⚙️ |
| G3 | 65-125 | Pas qui s’adapte à l’erreur | en = max(erreur/(atol + rtol·y)) ; pas suivant = pas·min(2 ; max(0,2 ; 0,9·en^−0,5)) ; refusé si en > 1 | — | ⚙️ |
| G4 | 45-60 | Tolérances par défaut du solveur | rtol = 10⁻⁶ ; atol = 10⁻⁹ ; pas minimal donné à la construction | — | ⚙️ |

### H. Pilote automatique

Fichier `bftsim3/advisor.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| H1 | 18 | CO₂ en g de carbone → g de CO₂ | × 44,01/12,011 | — | ✅ |
| H2 | 145-190 | Mesures lues à chaque pas et extrêmes du cycle | NH₃ libre, H₂S libre, CO₂, rapport Cl/NO₂, part d’algues ; min et max | 4.1, 5S.3 | ✅ |
| H3 | 197-215 | Coupe de la ration quand l’eau est mauvaise | O₂ : (O₂ − moitié)/moitié ; NH₃ : 1 − (UIA − alerte)/pente ; NO₂ : 1 − (NO₂ − seuil)/10 ; MES : 1 − (MES − alerte)/300 ; H₂S : 0,3 ; on garde la plus forte coupe | 7.7 | 🟡 |
| H4 | 221-228 | Carbone réduit quand les MES montent | part = (fin − MES)/(fin − début), entre 0 et 1 | — | ⚙️ |
| H5 | 231-234 | O₂ visé plus haut quand la biomasse monte | cible = O₂ visé + renfort·min(1 ; densité/densité de référence) | — | ⚙️ |
| H6 | 241-255 | Ce qui limite la croissance | le premier facteur sous son seuil, sinon le plus petit entre protéine et énergie | 1.7 | ⚙️ |
| H7 | 263-333 | Diagnostic et conseils de fin de cycle | parts en % ; dépôt par m² = (DCO/1,42 + minéraux)·profondeur | — | ⚙️ |

Remarques :

- **H3** : Référentiel : produit de pertes (1 − ψ). Code : la plus forte seulement. Règles de conduite, pas des mesures.

### I. Argent et optimisation

Fichier `bftsim3/economics.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| I1 | 54-73 | Quantités achetées | bicarbonate = éq·0,084 kg ; probiotique = nombre d’apports·g/m³·volume/1000 | 8.2 | ✅ |
| I2 | 76-103 | Coûts et recette | coût = quantité·prix ; premier remplissage = volume·prix de l’eau ; recette = biomasse finale·prix ; total = somme | 8.2 | ✅ |
| I3 | 104-137 | Marge et coût par kg | marge = recette − coût ; coût/kg = coût/biomasse récoltée ; kWh/kg = kWh/biomasse récoltée | 8.1, 8.3, 8.4 | 🟡 |
| I4 | 221-261 | Recherche des meilleurs réglages | note = −marge + 10·(recette + coût)·pénalité ; pénalité = Σ(1 + dépassement relatif) pour O₂, NH₃, NO₂, H₂S, densité | 6.6 | 🟡 |

Remarques :

- **I2** : Même somme de postes, plus le phosphore et le probiotique.
- **I3** : **Le référentiel divise par le gain** (récolte − alevins). Le code divise par toute la récolte : le coût par kg sort un peu plus bas.
- **I4** : Méthode de recherche, pas une formule biologique.

### J. Lecture d’un scénario

Fichier `bftsim3/scenario.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| J1 | 21-187 | Alcalinité saisie en mg/L de CaCO₃ | éq/m³ = mg/L/50,04 | 4.3 | ✅ |
| J2 | 196-503 | Contrôles des durées, des pas et des valeurs | arrondi et comparaison | — | ⚙️ |

### K. Calage sur les mesures et statistiques

Fichier `bftsim3/calib.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| K1 | 29-31 | CO₂ libre du modèle, en mg/L | CO₂ = C·44,0095/12,011 | 4.3 | ✅ |
| K2 | 35-43 | Valeur du modèle au moment de la mesure | ligne droite entre deux points | — | ⚙️ |
| K3 | 63-102 | Écart entre modèle et mesures | RMSE = √(moyenne des écarts²) ; note = moyenne(écart²/échelle²), une part par type de mesure | 12-x0 | 🟡 |
| K4 | 117-167 | Recherche des paramètres (Hooke et Jeeves) | essai à ± pas ; si mieux : saut 2·nouveau − ancien ; sinon pas/2 ; départ à 10 % de la plage | — | ⚙️ |

Remarques :

- **K3** : Référentiel : vraisemblance avec erreurs liées dans le temps. Code : moindres carrés simples, ou médiane.

Fichier `bftsim3/calage.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| K5 | 102-103 | Rapport MES / cône Imhoff du bassin | rapport = médiane(MES/Imhoff) ; dispersion = écart-type/moyenne | — | ⬜ |
| K6 | 132-188 | Mesures rangées par jour, MES tirées de l’Imhoff | MES = Imhoff·rapport | — | ⚙️ |
| K7 | 259-276 | Valeurs du modèle par jour | biomasse = N·W/1000 | 8.1 | ✅ |
| K8 | 306-376 | Déroulement du calage et contrôle | écart = (trouvé − vrai)/(max − min) | — | ⚙️ |
| K9 | 413-469 | Bassin fictif pour essayer le calage | mesure = max(0 ; vrai + erreur au hasard(a + r·valeur)) | — | ⚙️ |
| K10 | 483 | Position dans la plage | (valeur − min)/(max − min) | — | ⚙️ |

Remarques :

- **K5** : Repère publié [3] : 25 à 50 mL/L pour le tilapia.

Fichier `bftsim3/simulations.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| K11 | 116-184 | Réglages et moyennes par jour | moyenne des points du jour ; dernier jour incomplet enlevé | — | ⚙️ |
| K12 | 296-309 | Moyenne et écart-type des bassins | écart-type = √(Σ(x − m)²/(n − 1)) | — | ✅ |
| K13 | 317-328 | Comparaison de deux groupes (test de Welch) | erreur = √(s1²/n1 + s2²/n2) ; ddl de Welch-Satterthwaite ; IC 95 % = écart ± t·erreur | — | ✅ |
| K14 | 394-409 | Lecture de la liste de références | texte | — | ⚙️ |

Remarques :

- **K12** : Statistique classique.
- **K13** : Statistique classique.

Fichier `bftsim3/comparaison.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| K15 | 110-179 | Écart entre scénarios et meilleur résultat | écart % = 100·(valeur − référence)/référence ; vainqueur seulement si l’écart dépasse le minimum | — | ⚙️ |
| K16 | 289-421 | Moyenne par jour et courbes | moyenne des points du jour | — | ⚙️ |

Fichier `bftsim3/etudes.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| K17 | 135-166 | Sensibilité : effet de chaque réglage | Δbas = résultat(bas) − référence ; Δhaut = résultat(haut) − référence ; amplitude = le plus grand | — | ⚙️ |
| K18 | 181-232 | Plusieurs départs d’optimisation | le meilleur = moins de pénalité, puis plus grande marge | — | ⚙️ |

Fichier `bftsim3/fiches.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| K19 | 119-288 | Contrôle d’une fiche de calage | réussi si RMSE ≤ (1 + tolérance)·RMSE de référence | — | ⚙️ |
| K20 | `calib.py` 46 | Conversion par défaut des mesures d’Imhoff | MES = DCO/1,42 | 8.1 | 📐 |
| K21 | `calage.py` 383-392 | Écart d’un paramètre retrouvé, en part de sa plage | écart = |calé − vrai| ÷ (haut − bas) | — | ⚙️ |

### L. Autres systèmes (RAS, étang)

Fichier `bftsim3/systemes.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| L1 | 344 | FCR du scénario | aliment servi/(biomasse finale − initiale) | 8.11 | ✅ |
| L2 | 355-380 | Eau utilisée et valeur par kg | eau = volume + eau ajoutée ; par kg = x/densité | 8.5 | 🟡 |
| L3 | 390-401 | Bassin en eau recirculée (RAS) | aliment = gain·FCR ; débit = L/min par kg d’aliment/jour ; pompe kW = 9,81·débit·hauteur/rendement ; O₂ kWh = aliment·O₂ par kg/kg O₂ par kWh | 6.2 | 🟡 |
| L4 | 410-421 | Étang | densité = rendement·1000/(10 000·profondeur) ; eau = 1 + ((évaporation + infiltration)/profondeur + renouvellement)·jours | 6.4, 8.5 | 🟡 |
| L5 | 426-480 | Biofloc et tableau | valeurs du scénario divisées par le volume ; bas, central, haut | — | ⚙️ |

Remarques :

- **L2** : Ne compte pas la pluie.
- **L3** : Calcul d’hydraulique classique. Les valeurs viennent du référentiel RAS et étang du projet.

### M. Stratégie nationale

Fichier `bftsim3/strategie.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| M1 | 298-348 | Lecture des saisies | max(0 ; x) | — | ⚙️ |
| M2 | 409-410 | Quantités par kg produit | x par m³/densité | 8.3 | ✅ |
| M3 | 418-420 | Cycles par an | min(cycles voulus ; 365/(durée + jours vides)) | — | ⚙️ |
| M4 | 425-426 | Remboursement d’un prêt par an | annuité = r/(1 − (1 + r)^−n) ; sans intérêt : 1/n | — | ✅ |
| M5 | 435-441 | Capacité de production par an | kg par m³ et par an = densité·cycles ; par ha : × profondeur·10 000 | — | ⚙️ |
| M6 | 453-503 | Coût complet par kg | somme de quantité par kg·prix + investissement·annuité + entretien + salaires·12·(1 + charges)/(tonnes par ouvrier·1000) | 8.2, 8.3 | 🟡 |
| M7 | 513-578 | Besoins du pays pour un objectif en tonnes | aliment = kg·aliment par kg ; volume = kg/densité/cycles ; alevins = kg/poids/survie ; reste = prix de vente − coût | 6.6b | 🟡 |
| M8 | 585-613 | Trajectoire et fourchette d’aliment | ligne droite entre deux années ; tonnes·part·FCR bas et haut | — | ⚙️ |

Remarques :

- **M4** : Formule bancaire classique. Le référentiel n’a pas de coût de prêt.
- **M6** : Plus large que le référentiel : prêt, entretien et salaires compris.
- **M7** : Le nombre d’alevins suit la même idée que l’équation 6.6b.

### N. Ferme : fiche, plan du jour, alertes

Fichier `bftsim3/ferme.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| N1 | 183-340 | Droits et codes d’accès | texte et listes | — | ⚙️ |
| N2 | 543-600 | Valeurs par défaut et contrôles de la fiche | valeur/facteur, arrondie | — | ⚙️ |
| N3 | 646-654 | Fiche → réglages | valeur·facteur ; prix = prix·(1 − invendable) | 8.2 | ⚙️ |
| N4 | 678-696 | Eau de départ, pertes d’alevins, évaporation | Alk éq = mg/L/50 ; DIC = 12·Alk, ou formule A8b si l’eau est analysée ; N = N·(1 − pertes) ; prix alevin/(1 − pertes) ; évaporation = mm/1000/profondeur | 4.3, 6.4 | 🟡 |
| N5 | 720-726 | Temps avant danger si l’aération s’arrête | minutes = min((O₂ − 1)/consommation)·1440 | — | ⬜ |
| N6 | 736-759 | Contrôle de la croissance contre deux essais publiés | x = W^(1/3) ; vitesse = (813,8^(1/3) − 79,2^(1/3))/168 ; poids limite = (x + vitesse·jours)³ | 1.10 | ✅ |
| N7 | 776-827 | Avertissements du plan | densité = biomasse/volume ; comparaisons | — | ⚙️ |
| N8 | 840-865 | Coût du probiotique et trois cas de marge | kg = arrondi supérieur(jours/rythme)·3 g/m³·volume/1000 ; marge = r·recette·p − a·aliment − autres | 8.2 | 🟡 |
| N9 | 893-1033 | Jour du cycle, rappel du probiotique | jour = date − mise en eau ; rappel si jour est un multiple du rythme | — | ⚙️ |
| N10 | 1040-1044 | Alerte : le floc s’effondre | alerte si valeur < 0,5·maximum des 7 derniers jours | — | ⚙️ |
| N11 | 1054-1066 | Mesures à faire chaque jour | reste de jour/7 | — | ⚙️ |
| N12 | 1101-1194 | Plan jour par jour tiré de la simulation | valeur à l’heure de la mesure ; aliment du jour = cumul(j + 1) − cumul(j) ; petites doses de bicarbonate reportées | — | ⚙️ |
| N12b | 1248-1253 | Repas du jour et aliment par repas dans le plan | horaire selon le poids à 6 h (6, 5, 4 ou 3 repas), ou nombre fixe réglé ; aliment par repas = aliment du jour ÷ nombre de repas | — | ⚙️ |
| N13 | 1306-1433 | Volume de curage à faire | m³ = kg de boue sèche/teneur de la boue | — | ⬜ |
| N14 | 1558-1590 | Liste des tâches | arrondi | — | ⚙️ |
| N15 | 1603-1629 | Seuils d’alerte du bassin | morts = max(minimum ; 0,5 % du stock par jour) ; MES = max(seuil général ; facteur·cible) | 7.6 | 🟡 |
| N16 | 1656-1750 | Dates et contrôle des saisies | jour = date − mise en eau | — | ⚙️ |
| N17 | 718 | Alcalinité de la fiche, en unités du moteur | éq/m³ = mg CaCO₃/L ÷ 50,04 | — | ✅ |
| N18 | 733-734 | Bicarbonate ajouté au remplissage pour atteindre l’alcalinité du plan | manque = max(0 ; alcalinité du plan ÷ 50,04 − ALK de l’eau) ; carbone ajouté = manque × 12,011 g C par équivalent | — | ✅ |
| N19 | 1202-1204 | Heure civile des séries horaires | heure = (rang de l’heure − heure de départ) ÷ 24 ; les heures d’avant la mise en eau restent vides | — | ⚙️ |
| N20 | 1494 | Oxygène rangé par jour civil | la série horaire est découpée en tranches de 24 heures | — | ⚙️ |
| N21 | `croissance.py` 248-279 | Densité d’empoissonnement de la page croissance | densité = nombre de poissons ÷ volume ; nombre = densité × volume, arrondi | — | ✅ |

Remarques :

- **N4** : 50 au lieu de 50,04 : écart de 0,08 %. Le code du moteur utilise 50,04.
- **N5** : Prudent : la consommation réelle baisse quand l’O₂ baisse.
- **N6** : Même idée que le coefficient TGC (racine cubique du poids), sans la température.
- **N8** : Les écarts des trois cas (−15 %, +10 %…) sont des exemples, pas des mesures.
- **N13** : La teneur de la boue est une hypothèse de l’app.
- **N15** : Repères de conduite.

### O. Mesures de terrain et sondes

Fichier `bftsim3/terrain.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| O1 | 45-113 | Limites de saisie et repères | listes de seuils | — | ⚙️ |
| O2 | 206 | NH₃ libre d’une mesure | TAN/(1 + 10^(pKa − pH)) | 4.1, 4.2 | ✅ |
| O3 | 247-260 | Mesure étonnante | question si la valeur est 5 fois plus grande ou plus petite, ou trop loin de la précédente | — | ⚙️ |
| O4 | 298-484 | Dates, conversions pour le calage, import | valeur·facteur | — | ⚙️ |

Remarques :

- **O2** : Eau douce : la salinité mesurée n’est pas utilisée.

Fichier `bftsim3/sondes.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| O5 | 101-149 | Lecture du fichier de sonde | texte et dates | — | ⚙️ |
| O6 | 174 | Fahrenheit → Celsius | (F − 32)·5/9 | — | ✅ |
| O7 | 187 | % de saturation → mg/L | O₂ = %/100·O₂sat(T ; S) | 4.4 | ✅ |
| O8 | 232-294 | Résumé d’un jour | couverture = relevés·pas/86 400 ; minimum, moyenne | — | ⚙️ |

Remarques :

- **O7** : Pression au niveau de la mer : en altitude, la valeur sort trop haute.

Fichier `bftsim3/suivi.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| O9 | 87-250 | Suivi des bassins | écart de poids = mesuré/prévu − 1 ; écart d’aliment ; part du protocole faite | — | ⚙️ |

### P. Aliments et catalogue

Fichier `bftsim3/aliments.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| P1 | 74-81 | Deux aliments sont-ils pareils ? | écart < 0,0001 | — | ⚙️ |
| P2 | 95 | Énergie digestible quand elle n’est pas saisie | DE = 23,6·0,88·CP + 39,5·0,90·lipides + 17,2·0,73·glucides | 2.3 | 🟡 |
| P3 | 113-115 | Contrôle de la composition | la somme doit rester ≤ 100 % | — | ✅ |

Remarques :

- **P2** : Coefficients de digestibilité fixes, alors que le moteur prend ceux de l’aliment.

Fichier `bftsim3/catalogue.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| P4 | 62-69 | Plage d’essai de chaque paramètre | ± 5 °C ; ± 0,5 pH ; sinon × 0,5 à × 1,5 | — | ⚙️ |
| P5 | 607-812 | Tableaux du catalogue | texte | — | ⚙️ |
| P6 | `limites.py` 66 | Marge de tolérance sur la ration en eau chaude | l’avertissement se déclenche si ration < ration essayée − 0,005 | 7.2 | ⚙️ |

Remarques :

- **P4** : Pas une plage scientifique : voir le référentiel des paramètres.

### Q. Calculatrices

Fichier `bftsim3/calculatrices.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| Q1 | 20 | Rapport sodium/chlore | 22,98977/35,453 | — | ✅ |
| Q2 | 35 | Sel pour monter la salinité | kg = (visée − actuelle)·volume | — | ✅ |
| Q3 | 42-46 | Sel contre le nitrite | Cl visé = 6·NO₂ ; kg = (Cl visé − Cl)·(1 + Na/Cl)·volume/1000 | 7.4 | 🟡 |
| Q4 | 51-55 | Ration du jour | biomasse = N·W/1000 ; ration = taux(W)·biomasse·part | 2.1 | 🟡 |
| Q5 | 68-73 | Carbone à donner | N rejeté = aliment·CP/6,25·0,5 ; produit = 16,14·N/DCO par gramme·f(O₂) | 5.11 | 🟡 |
| Q6 | 88-89 | Volume à purger | V = volume·(MES − cible)/(4,5·MES) | 6.3 | ✅ |
| Q7 | 108 | Écriture des cas de contrôle | nombre de cas | — | ⚙️ |

Remarques :

- **Q2** : 1 g/L = 1 kg/m³.
- **Q3** : Le rapport 6 est une règle de conduite.
- **Q4** : Même table que le moteur.
- **Q5** : 50 % de l’azote rejeté : donnée d’Avnimelech 1999. Le guide de Hargreaves [3] donne 70 à 80 % rejeté : la vraie dose peut être plus forte.

### R. Tableau de bord (Streamlit)

Fichier `bftsim3/dashboard_advanced.py`

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| R1 | 82-226 | Fichiers et bornes de saisie | min(max ; max(min ; x)) | — | ⚙️ |
| R2 | 248-253 | NH₃ et H₂S libres pour les courbes | mêmes formules que la partie A | 4.2, 5S.3 | ✅ |
| R3 | 261 | Azote dissous de l’eau, sans le gaz N₂ | N = TAN + NO₂ + NO₃ + urée | 8.7 | 🟡 |
| R4 | 263 | Boue au fond par m² | (DCO/1,42 + minéraux)·profondeur | — | ✅ |
| R5 | 267-315 | Courbes : biomasse, FCR, densité, survie, O₂ en % | biomasse = N·W/1000 ; densité = biomasse/volume ; FCR = aliment/gain ; O₂ % = 100·O₂/sat | 8.1, 8.11 | ✅ |
| R6 | 400-421 | Bilans de matière | floc net = (floc fin − floc début)·volume + purgé + curé ; part du floc = DE floc/(DE aliment + DE floc) | 2B.7 | 🟡 |
| R7 | 481-1100 | Couleurs, réglages et saisies | affichage | — | ⚙️ |
| R8 | 1145-2061 | Prix, temps estimé et résumés | affichage | — | ⚙️ |
| R9 | 2133-2145 | « Quel aérateur couvre le besoin ? » | besoin kg O₂/h = conso·volume/24 000 ; besoin en eau propre = (conso − production)/(α·e^(−k·MES)·1,024^(T − 20)·(sat − O₂ gardé)/9,09) ; kW = besoin/SAE | 6.2 | ✅ |
| R10 | 2234-4101 | Affichage des pages Eau, Pilote, Audit, Comparer, Optimisation | moyennes, écarts et temps estimés | — | ⚙️ |
| R11 | 4102-4805 | Optimisation et calage : gains et temps | gain = marge trouvée − marge d’origine | — | ⚙️ |
| R12 | 4902-5270 | Saisies, relevés 24 h, mesures | heures et jours | — | ⚙️ |
| R13 | 5432-6049 | Pages Systèmes et Stratégie | voir parties L et M | — | ⚙️ |
| R14 | 6220-6752 | Fiche, suivi, maintenance, autocontrôle | affichage | — | ⚙️ |

Remarques :

- **R3** : Ce total compte le N₂ gazeux et l’urée, mais pas l’azote du floc.
- **R6** : Référentiel : part en protéine. Écran : part en énergie.
- **R9** : Passage classique du terrain à l’eau propre. Pas de minimum de brassage.

### W. Analyse de l’eau claire du bulletin

Fichier `bftsim3/eaux.py`. Ce fichier transforme un bulletin de laboratoire en états du moteur.
Il n’était dans aucun groupe avant le 30 décembre 2026.

| N° | Lignes | Ce qui est calculé | Formule | Réf. | Verdict |
|---|---|---|---|---|---|
| W1 | 33-37 | Part de l’élément suivi dans l’ion mesuré | N/NH₄ = 14,007/18,039 ; N/NO₂ = 14,007/46,005 ; N/NO₃ = 14,007/62,004 ; P/PO₄ = 30,974/94,971 ; S/SO₄ = 32,065/96,06 | — | 📐 |
| W2 | 41-44 | Unités d’alcalinité des bulletins | mg CaCO₃/L = 1 ; °f = 10 ; meq/L = 50,04 ; mg HCO₃/L = 50,04/61,017 | — | 📐 |
| W3 | 46-48 | Masse d’un équivalent, pour la balance ionique | Ca 40,078/2 ; Mg 24,305/2 ; Na 22,990 ; K 39,098 ; alcalinité 50,04 ; Cl 35,453 ; SO₄ 96,06/2 ; NO₃ 62,004 | — | 📐 |
| W4 | 158-160 | Alcalinité du bulletin en mg CaCO₃/L | Alk = valeur × facteur de l’unité, arrondi au centième | — | ✅ |
| W5 | 163-170 | Balance ionique | cations = Σ(mg/L ÷ masse d’un équivalent) ; anions de même | 34 | ✅ |
| W6 | 184-190 | Écart de la balance ionique, et seuil d’alerte | écart % = 100·(cations − anions)/(cations + anions) ; faux si écart > 5 % (ou > 0,5 meq/L quand les anions sont sous 3 meq/L) | 34 | ✅ |
| W7 | 196-203 | Alcalinité et nitrate non mesurés, repris de la fiche | NO₃ non mesuré : valeur = N visé ÷ (14,007/62,004) | — | ⚙️ |
| W8 | 206-212 | Nitrate déjà présent dans l’eau de remplissage | alerte si NO₃ mesuré × 14,007/62,004 > azote visé | — | ⚙️ |
| W9 | 224-231 | Passage du bulletin aux états du moteur | SAL = salinité × 1000 ; TAN = NH₄ × N/NH₄ ; NO₂, NO₃, PO₄, SO₄ de même ; sans chlorure mesuré : Cl = 0,55 × SAL | — | ✅ |
| W10 | 232-235 | Alcalinité et carbone de l’eau du bulletin | titrée = alcalinité ÷ 50,04 (ou 2 éq/m³ si non mesurée) ; ALK = formule A10 ; DIC = formule A8b à 25 °C | 4.3 | 🟡 |
| W11 | 152 | Chlorure impossible pour cette salinité | alerte si Cl > 1000 × salinité | — | ⚙️ |

- **W1 à W3** : masses molaires, donc exactes par construction.
- **W10** : l’alcalinité supposée de 2 éq/m³ est le même choix que le moteur. Elle n’est pas mesurée :
  tout ce qui en dépend porte cette incertitude.

## 4. Autres programmes

### S. App mobile et site Next.js (dépôt bftsim3)

Les résultats de simulation viennent du serveur. Seuls ces petits calculs sont faits sur l'appareil.

| N° | Fichier | Ce qui est calculé | Formule | Verdict |
|---|---|---|---|---|
| S1 | `app-mobile/src/lib/calculatrices.ts` 42–51 | Taux de ration selon le poids | même table et même calcul que E, lignes 40–48 | ✅ copie exacte |
| S2 | `app-mobile/src/lib/calculatrices.ts` 53–63 | Sel (salinité, nitrite) | comme la partie Q | ✅ copie exacte |
| S3 | `app-mobile/src/lib/calculatrices.ts` 65–73 | Ration du jour | comme la partie Q | ✅ copie exacte |
| S4 | `app-mobile/src/lib/calculatrices.ts` 75–82 | Carbone | 16,14 × N rejeté × f(O₂)/DCO par gramme | ✅ copie exacte |
| S5 | `app-mobile/src/lib/calculatrices.ts` 84–92 | Purge | volume × (MES − cible)/(4,5 × MES) | ✅ copie exacte |
| S6 | `app-mobile/src/lib/seuils.ts` 5–12 | NH₃ libre | TAN/(1 + 10^(pKa − pH)) | ✅ réf. 4.1 |
| S7 | `app-mobile/src/lib/seuils.ts` 50–92 | Chute du floc et mesure étonnante | comme les parties N et O | ⚙️ |
| S8 | `simulations.ts`, `courbe.ts`, `planLocal.ts`, `resumePlan.ts`, `contraste.ts`, `fraicheur.ts` | Écarts en %, échelles, jour du cycle, couleurs | arrondis et dates | ⚙️ |
| S9 | `web/lib/exemple.ts` 19–71 | Courbes de démonstration du site Next.js | formules inventées pour l'exemple | ⚠️ **fictif**, le fichier le dit lui-même |

### V. Site Vite et `app_mobile_expo` (dépôt bftsim_vite)

| N° | Fichier | Ce qui est calculé | Formule | Verdict |
|---|---|---|---|---|
| V1 | `src/data/biofloc.ts` 268–274 | NH₃ libre | Emerson : pKa = 0,09018 + 2729,92/Tk | ✅ réf. 4.1 |
| V2 | `src/data/biofloc.ts` 251–264 | Mélasse, page Académie | aliment·CP·0,16·0,75·rapport C/N/0,40 | ❌ voir plus bas |
| V3 | `src/data/fieldPages.ts` 136–164 | Carbone, page Carbone | aliment·CP·2,004·(0,4/part de carbone) ; × 0,92 si O₂ < 5 mg/L | 🟡 voir plus bas |
| V4 | `src/data/biofloc.ts` 222–249 | MES par filtration | (P2 − P1)/volume | ✅ mesure de laboratoire classique ; seuils 200, 500 et 700 mg/L |
| V5 | `src/components/field/OutilsGridView.tsx` 50–51 | Ration et sel | biomasse·taux/100 ; volume·g/L | ✅ mais l'éleveur doit saisir le taux lui-même |
| V6 | `src/data/biofloc.ts` 175–220 | Récolte, aliment, marge | poissons·survie·poids ; biomasse·FCR ; ventes − aliment | 🟡 sert seulement aux données d'exemple ; ne compte que l'aliment dans les coûts |
| V7 | `src/data/simulationEngine.ts` 268–815 | « Simulation » faite dans le navigateur | courbes dessinées d'avance : croissance p^1,52/(p^1,52 + 0,09·(1 − p)^1,6), pics de TAN et de nitrite en forme de cloche | ⚠️ **pas un vrai calcul** |

**V2, dose de mélasse.** Trois différences avec le moteur : 75 % de l'azote rejeté au lieu de 50 %, tout le rapport C/N est ajouté sans enlever le carbone déjà dans l'aliment, et 40 % de carbone dans la mélasse. Exemple avec 4,5 kg d'aliment à 32 % et C/N = 15 :

- site Vite : 4 500 × 0,32 × 0,16 × 0,75 × 15/0,40 = **6 480 g** ;
- moteur : 4,5 × 0,32/6,25 × 0,5 × 16,14/0,70 = **2,66 kg**.

**V3, dose de carbone.** Pour la mélasse, le site et le moteur donnent le même chiffre quand l'O₂ est entre 3 et 5 mg/L. Ailleurs, ils ne sont plus d'accord :

| Cas | Écart du site avec le moteur |
|---|---|
| Mélasse, O₂ de 5 mg/L ou plus, ou non saisi | + 9 % |
| Farine de blé, O₂ entre 3 et 5 | + 33 % |
| Son de blé, O₂ entre 3 et 5 | + 26 % |
| Son de riz, O₂ entre 3 et 5 | + 60 % |
| O₂ sous 2,5 mg/L | le moteur dit 0, le site donne presque toute la dose |

**V7, simulation du navigateur.** Les pages qui l'utilisent (`ScenariosView`, `ResultsView`, `CompareView`) ne sont pas appelées par `src/App.tsx` : l'utilisateur ne les voit pas aujourd'hui. Ne pas les rebrancher telles quelles : leurs chiffres ne viennent pas de BFTSim.

## 5. Équations du référentiel absentes du code

| Équations | Sujet | Est-ce gênant ? |
|---|---|---|
| 1.1c, 1.9 | Le squelette ne rétrécit pas ; eau du corps selon la graisse | Non, sauf longs jeûnes |
| 1.10, 2.4 | SGR, TGC, K, PER, PPV | Non pour le calcul. Utiles à afficher : ils se tirent des résultats |
| 2.5 | `k_p` baisse quand la ration est forte | **Oui**, une thèse va dans ce sens [2] |
| 2B.5 | Digestion du floc selon le pH de l'estomac | Peu : aucune mesure lue |
| 2B.9 à 2B.12 | Zooplancton | Peu connu |
| 2B.13 | Acides aminés | Oui si l'aliment manque de lysine ou de méthionine |
| 4.7, 4.8 | Chaleur et évaporation calculées | Oui en bassin ouvert : la température et l'évaporation se saisissent à la main |
| 4B.1 à 4B.4 | Dureté et dépôt de calcaire | Oui si l'eau du forage est très dure |
| 5.2bis | Stockage du carbone par les bactéries | Peu |
| 5.12 (titre) | Comammox | Non : l'équation du référentiel parle en fait des algues |
| 5T.1 à 5T.3 | Struvite, cendres du floc, fer | Peu |
| 7.6 | Mort par trop de MES | Le code baisse l'appétit, mais ne tue pas |
| 7.8, 7.9, 7B.1 à 7B.3 | Dommages qui s'accumulent, sang et branchies | Le code oublie les stress passés |
| 7P.1, 7P.2 | Maladies | **Oui** : une simulation ne prévoit jamais une épidémie |
| 8.5 à 8.10 | Eau, azote, phosphore et carbone par kg produit | Non pour le calcul. Utiles à afficher |
| 1R.1 à 1R.3 | Femelles et reproduction | Non avec des mâles seuls |
| 2T.1 à 2T.6 | Durée du jour, repas et saison | Peu en bassin couvert |
| 11-x0, 11-x1 | Goût de vase, âge du floc | Utiles à afficher |

## 6. Limites de ce document

- La comparaison est faite **à la lecture**. Les formules n'ont pas été relancées une par une.
- Les coefficients longs (sel, densité, gaz) sont résumés ici. Les chiffres exacts sont dans `REFERENTIEL_FORMULES_LIGNES.md`.
- Les numéros de lignes sont ceux du 28 décembre 2026, après la correction de `a_E` et de `q10_maint`. Ils bougent dès que le code change.
- Les verdicts sur les effets (« grossit trop vite »…) viennent des essais déjà notés dans `REFERENTIEL_PARAMETRES.md`.

## 7. Références

Articles lus dans les documents fournis :

1. [Schrama et al. 2018, énergie nette, truite et tilapia du Nil](https://doi.org/10.1017/S0007114518000259)
2. Haidar 2016, thèse, université de Wageningen, aliments et énergie chez le tilapia du Nil
3. [Hargreaves 2013, SRAC 4503, biofloc](https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf)
4. Rossi et al. 2023, Science of the Total Environment 873, 162275, température et algues
5. [Manuel de Cornell, chapitre 12, modèles de qualité de l'eau](https://ecommons.cornell.edu/bitstream/handle/1813/2804/12_chapter12.pdf?sequence=9&isAllowed=y)
6. Potentiel méthane de boues d'écloserie en eau saumâtre, 2021, Applied Sciences 11, 552
7. [Avnimelech 2012, azote 15 et floc](https://www.globalseafood.org/advocate/nitrogen-isotope-evaluating-protein-uptake-biofloc-systems/)
8. [Mishrigi et Kubo 1978, oxygène consommé par le tilapia à 20 et 26 °C](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/23635/29%282%29_P100-109.pdf)
9. [Température et énergie chez le tilapia du Nil, Aquaculture, Wageningen](https://edepot.wur.nl/634101) (résumé seulement)
10. [Adaptation du tilapia du Nil à la température, J. Thermal Biology 2022, 103206](https://doi.org/10.1016/j.jtherbio.2022.103206) (résumé seulement)
11. [Elbahrawi 2021, thèse, cellulose et boues activées](https://uwo.scholaris.ca/server/api/core/bitstreams/c661282f-b93c-4eb1-8fd5-23465ffca3ff/content)
12. [Ahmed 2020, thèse, dégradation de la cellulose](https://uwo.scholaris.ca/server/api/core/bitstreams/31b5fd4e-d490-4d7e-8e5f-1e6ef2f39344/content)

Formules classiques citées par le code, articles d'origine **non relus ici** : Emerson 1975 (NH₃), Anthonisen 1976 (NH₃ et HNO₂ libres), Benson et Krause 1984 (O₂), Weiss 1974 (CO₂), Hamme et Emerson 2004 (N₂), Dickson 1990 (borate), Millero (carbonates).
