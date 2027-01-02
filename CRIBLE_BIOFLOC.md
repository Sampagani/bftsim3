# Crible du FCR : biofloc, probiotique, carbone ajouté

2 janvier 2027. **Liste à vérifier.** Mesures faites avant la correction du floc : les propositions 1 et 2 de la
partie 3 sont maintenant dans le code, avec 34 % de protéines par défaut (`REFERENCES.md` n° 54). Les chiffres et numéros de ligne sont ceux d'avant.

**Départ :** scénario « Chercheur 7 » (aliments à 40, 35 puis 30 % de protéines, ration 0,82, probiotique,
mélasse chaque jour) : **FCR 1,173 et 485 g en 180 jours**. Chaque réglage est mis au bas puis au haut de sa
plage, seul, sans toucher aux autres. Plus le FCR est petit, mieux c'est.

Ce sont des calculs, pas des mesures en bassin. Sur les essais publiés en grossissement, l'app donne un
poisson 10 à 17 % trop gros en biofloc (`outils/controle_croissance.py`).

## 1. Ce qui fait vraiment baisser le FCR

### Ce que l'éleveur peut faire

| Action | FCR | Poids final | À savoir |
|---|---|---|---|
| Ni probiotique, ni carbone | 1,272 | 408 g | même aliment, même ration : point de comparaison |
| + carbone chaque jour | 1,211 | 450 g | −4,8 % |
| + carbone et probiotique (départ) | 1,173 | 485 g | −3,1 % de plus |
| Arrêter à 300 g | 1,094 | 300 g | le FCR monte avec le poids du poisson |
| Ration 0,75 | 1,167 | 402 g | presque aucun gain de FCR, 83 g de perdus |
| Ration 0,75 et eau à 26 °C | **1,112** | 440 g | meilleur réglage trouvé ; l'effet de la température est à vérifier |
| Ration 1,00 | 1,409 | 593 g | à éviter pour le FCR |
| 80 poissons/m³ | 1,292 | 435 g | à éviter pour le FCR |

### Ce qui, dans le modèle, pèse le plus

| Réglage | Effet sur le FCR | Peut-on le changer ? |
|---|---|---|
| `fish.k_p`, protéine digérée gardée par le poisson | 0,35 → 1,579 | non : 0,54 est déjà le haut des valeurs publiées |
| `fish.f_floc_diet_max`, floc mangé au maximum | 0,15 → 1,197 ; 0,56 → 1,059 | oui, plage publiée large ; voir le point A |
| `fish.a_E`, énergie d'entretien | 0,22 → 1,118 ; 0,35 → 1,276 | 0,28 est au milieu des mesures : à garder |
| `fish.PD_fish`, protéines du poisson | 0,142 → 1,150 ; 0,167 → 1,245 | 0,15 est conseillé en biofloc : à garder |
| `fish.a_P`, perte de protéines d'entretien | 0,0039 → 1,161 ; 0,0078 → 1,234 | à garder |
| `fish.probiotic_adc_gain`, digestion avec probiotique | 0 → 1,211 ; 0,08 → 1,143 | preuves partagées ; voir le point C |

Prendre pour chaque réglage la valeur qui arrange donnerait un beau FCR, mais ne prouverait rien.

## 2. Points à vérifier dans les formules

### A. Le floc mangé touche toujours son plafond

`fish.py:581` prend le plus petit de trois nombres : ce que le poisson filtre, ce que son estomac contient,
et le plafond (18 % de la ration complète). **Le plafond décide à 100 % des pas de calcul.**
Conséquence : 12 réglages du broutage n'ont aucun effet (`V_filt_max`, `b_pump`, `a_ES`, `b_ES`,
`k_sieving`, `d_floc_um`, `eta_mucus`, `eta_max_vis`, `W_vis`, `k_comp_grazing`, et
`edibilite_ALG`, `K_refuge_ALG`, car il y a aussi très peu d'algues). Plus de floc dans l'eau ne veut pas dire plus de floc mangé.

### B. Le floc du modèle est trop riche en protéines

| | Modèle | Mesuré (articles 1 et 4 du référentiel) |
|---|---|---|
| Protéines dans la matière **organique** du floc | 65 % | environ 46 % (30 % de protéines et 35 % de cendres) |
| Protéines dans la matière **sèche**, avec mélasse chaque jour | 46 % | 30 % en grossissement ; 22 à 34 % selon le milieu |
| Protéines dans la matière **sèche**, sans carbone | 31 % | pareil |
| Minéraux du floc, sans carbone | 50 à 55 % | 17 à 35 % de cendres |

Cause : toute bactérie compte 0,0875 g d'azote par g de DCO (`states.py:95`), valeur juste pour une bactérie
pure, mais un vrai floc contient aussi des réserves, des fibres et des débris. Sans carbone, trop de minéraux
cachent cet écart.

Essai fait en baissant la protéine du floc à 43 % de la matière organique, soit 30 % de la matière sèche
avec mélasse (coefficient `f_prot_floc` à 0,587, seulement pour l'essai) :

| Protéine du floc | Plafond du floc | FCR | Poids | Écart moyen avec les essais des articles |
|---|---|---|---|---|
| actuelle | 18 % | 1,173 | 485 g | 15 % |
| corrigée | 18 % | 1,204 | 453 g | **13 %** |
| corrigée | 24 % | **1,166** | 490 g | 14 % |
| corrigée | 34 % | 1,120 | 546 g | 19 % |

**Lecture honnête :** la correction rapproche l'app des essais, mais le FCR monte un peu. Avec un plafond à
24 % (bas de la mesure à l'azote 15 : 24 à 34 %), on retrouve le même FCR, avec deux valeurs mieux appuyées.
À 34 %, le FCR est plus bas mais l'app s'éloigne des essais.

### C. Le probiotique n'agit que par deux voies, et une seule compte

1. **Digestion de l'aliment** (`fish.py:505`) : +4 %. C'est tout l'effet sur le FCR (1,211 → 1,173).
   Le gain porte sur protéines, lipides et glucides. Maas 2021 le mesure pour les lipides, pas pour les
   protéines. Or ici c'est souvent la protéine qui limite la croissance.
2. **Croissance des bactéries** (`biology.py:350`) : `k_probiotic` de 0 à 0,24 ne change **rien**. Les bactéries
   sont limitées par le carbone disponible, pas par leur vitesse de croissance.
3. Protection contre l'ammoniac et le stress : sans effet ici, car l'eau reste bonne.
4. Le gain ne s'applique pas à la digestion du **floc**. Aucune mesure trouvée pour le dire juste ou faux.

Essais publiés : 1,33 → 1,25 en eau claire (−6 %, Maas 2021). En biofloc les essais ne sont pas
d'accord : 0,92 → 0,76 (Zabidi 2021, petits aquariums), 1,12 → 1,03 à 1,05 (Oliveira 2025), rien de net ailleurs.
L'app donne −3 %. Un gain de 8 % donnerait 1,143, sans preuve suffisante aujourd'hui.

### D. Le carbone n'est presque jamais donné avec le mode par défaut

Le mode « seuil TAN » attend 2 mg/L d'ammoniac. L'eau n'y arrive pas, donc **aucun carbone n'est apporté** dans
le cycle de référence. Le mode « quotidien » fait passer ce scénario de 1,232 à 1,173.
Le carbone agit en enrichissant le floc mangé : environ 70 % de matière organique au lieu de 45 à 50 %. Une partie de ce
gain dépend donc du point B. La dose (8 à 20) et la source (mélasse, blé, sons) comptent peu : moins de 1 %.

### E. Autres points

- **Température :** la ration suit la table sans se régler sur la température. Le bon résultat à 26 °C vient de là
  et d'un entretien plus faible : à vérifier en bassin.
- **Lumière dans le floc** (`k_light_tss`) : 0,008 donne 1,137. Valeur incertaine, une mesure d'algues aiderait.
- **Aliment :** lipides, fibres, cendres et énergie de la fiche « aliment du modèle » n'ont aucun effet ici, car le
  scénario utilise les aliments du commerce avec leur propre composition.

## 3. Ce que je propose, dans l'ordre

1. Ajouter un coefficient « protéine du floc » réglé sur les 30 % mesurés, sans toucher à l'azote des bactéries.
2. En même temps, passer le plafond du floc de 18 à 24 %. Les deux ensemble : FCR 1,166, écart aux essais 14 %.
   Avec ration 0,75 et 26 °C : **1,109 et 441 g**.
3. Proposer le carbone « quotidien » dans les scénarios de biofloc.
4. Garder le probiotique à +4 % tant qu'un essai en biofloc ne montre pas plus.
5. Mesurer en bassin : avec et sans probiotique, même aliment ; protéines et cendres du floc ; aliment donné et
   poids. L'app ne peut pas prouver le probiotique : son effet y est une valeur écrite à la main.

## 4. Les formules, ce qu'elles font

### Probiotique

| Formule | Place | Ce qu'elle fait | Effet sur le FCR |
|---|---|---|---|
| efficacité = log10(dose / fond) / log10(pleine dose / fond), de 0 à 1 | `engine.py:780` | force du probiotique sur le poisson | règle les trois effets ci-dessous |
| digestion × (1 + 0,04 × efficacité), maximum 0,97 | `fish.py:505` | aliment mieux digéré | **−3 %** |
| stress × (1 − 0,30 × efficacité) | `fish.py:446` | moins de perte d'appétit si O₂ bas, ammoniac ou nitrite | aucun ici |
| mortalité ammoniac × (1 − 0,65 × efficacité) | `fish.py:670` | moins de morts par ammoniac | aucun ici |
| croissance des bactéries × (1 + 0,12 × facteurs 10) | `biology.py:350` | bactéries plus rapides | aucun |
| nitrification × (1 + 0 × facteurs 10) | `biology.py:351` | coupé, preuves partagées | aucun, même à 0,10 |
| dose divisée par 2 tous les 7 jours | `engine.py:775` | le probiotique disparaît entre deux doses | non essayé (dose entretenue ici) |

### Carbone ajouté

| Formule | Place | Ce qu'elle fait | Effet sur le FCR |
|---|---|---|---|
| carbone = ratio × ammoniac rejeté × frein O₂ | `biology.py:290` et `436` | dose du jour ou dose continue | quotidien et continu : pareil |
| seuil : rien si l'ammoniac est sous 2 mg/L | `engine.py:865` | mode par défaut | **+5 %** |
| frein O₂ : 0 sous 2,5 mg/L, plein à 3 mg/L | `biology.py:294` | protège l'oxygène | aucun ici |
| frein MES du pilote, de 1 à 0 | `advisor.py:218` | coupe le carbone si trop de floc | MES visées 300 ou 600 : moins de 1 % |
| produit = DCO / (0,70 mélasse ; 1,05 farine ; 0,95 son de blé ; 1,15 son de riz) | `biology.py:26` | kg à peser | moins de 1 % |
| ratio qui absorbe tout l'ammoniac : 18,7 | `biology.py:165` | pour information | à 20 : −0,9 % |

### Bactéries et floc

| Formule | Place | Ce qu'elle fait | Effet sur le FCR |
|---|---|---|---|
| croissance = max × température × ammoniac × O₂ × phosphore × sucre | `biology.py:356` | fabrique le floc, retire l'ammoniac | aucun : le sucre manque d'abord |
| mort des bactéries | `biology.py:360` | débris et inerte | `b_H` à 0,62 : +4,6 % |
| part de colle (EPS) | `biology.py:204` | floc moins nourrissant | 0,10 : −1,5 % ; 0,40 : +1,6 % |
| hydrolyse des débris et des fèces | `biology.py:366` et `368` | rend du sucre aux bactéries | moins de 1 % |
| nitrification, dénitrification, algues | `biology.py:383`, `386`, `372`, `404` | ammoniac → nitrite → nitrate ; O₂ de jour | moins de 1 %, sauf la lumière |

### Floc mangé et croissance du poisson

| Formule | Place | Ce qu'elle fait | Effet sur le FCR |
|---|---|---|---|
| eau filtrée × MES × part capturée | `fish.py:574` | floc que le poisson peut filtrer | aucun : jamais la limite |
| place libre dans l'estomac | `fish.py:576` | floc que l'estomac accepte | aucun : jamais la limite |
| plafond × ration complète | `fish.py:580` | floc permis | **c'est lui qui décide** |
| énergie du floc = quantité × 20,2 × digestibilité | `fish.py:604` | 10 % de l'énergie digérée | 1 à 2 % |
| protéines du floc = 6,25 × 0,90 × azote × digestibilité | `fish.py:637` | 18 % des protéines digérées | 1 à 3 % |
| gain par l'énergie = 0,64 × (énergie − entretien) / 6,3 | `fish.py:633` | limite 56 % du temps | fort |
| gain par la protéine = 0,54 × (protéine − entretien) / 0,15 | `fish.py:649` | limite 44 % du temps | fort |
| gain = le plus petit des deux | `fish.py:655` | la croissance du jour | explique pourquoi l'aliment riche aide |

## 5. Tous les réglages, mesurés un par un

Dans chaque tableau, le plus fort effet est en haut. Colonne « Plage » :

- **publiée** : valeurs des fiches de `referentiel/` ;
- **projet** : plage du référentiel du projet ;
- **essai** et **±20 %** : aucune source, pour voir seulement ;
- **conduite** : choix de l'éleveur.

Pour refaire les mesures : `python outils/crible_biofloc.py` (environ 20 minutes).

<!-- crible : début -->

Départ : FCR 1,173, 485 g en 180 jours, FCR 1,094 à 300 g.

### Conduite (ce que l'éleveur choisit)

| Réglage | Ce qu'il fait | Valeur | Bas | FCR · poids | Haut | FCR · poids | Plage |
|---|---|---|---|---|---|---|---|
| Ration (part de la table) |  |  | 0,75 | 1,167 (-0,5 %) · 402 g | 1,00 | 1,409 (+20,1 %) · 593 g | conduite |
| Poids de départ |  |  | 5 g | 1,140 (-2,9 %) · 429 g | 30 g | 1,306 (+11,3 %) · 596 g | conduite |
| Densité |  |  | 33/m³ | 1,159 (-1,2 %) · 491 g | 80/m³ | 1,292 (+10,1 %) · 435 g | conduite |
| Température |  |  | 25 °C | 1,202 (+2,4 %) · 492 g | 31 °C | 1,271 (+8,3 %) · 417 g | conduite |
| Apport du carbone |  |  | seuil TAN | 1,232 (+5,0 %) · 437 g | continu | 1,173 (-0,0 %) · 485 g | conduite |
| Probiotique |  |  | sans | 1,211 (+3,2 %) · 450 g | avec | aucun effet | conduite |
| Repas par jour |  |  | 2 | 1,190 (+1,4 %) · 466 g | 6 | 1,164 (-0,8 %) · 487 g | conduite |
| Source de carbone (1) |  |  | farine de blé | 1,181 (+0,7 %) · 478 g | son de blé | 1,181 (+0,7 %) · 478 g | conduite |
| Source de carbone (2) |  |  | mélasse | aucun effet | son de riz | 1,181 (+0,7 %) · 478 g | conduite |
| MES visées |  |  | 300 mg/L | 1,177 (+0,4 %) · 483 g | 600 mg/L | 1,166 (-0,6 %) · 490 g | conduite |
| Oxygène visé |  |  | 4 mg/L | 1,172 (-0,1 %) · 485 g | 6 mg/L | 1,176 (+0,3 %) · 483 g | conduite |
| Heure du carbone |  |  | 8 h | 1,174 (+0,1 %) · 484 g | 18 h | 1,172 (-0,1 %) · 486 g | conduite |

### Bactéries du floc

| Réglage | Ce qu'il fait | Valeur | Bas | FCR · poids | Haut | FCR · poids | Plage |
|---|---|---|---|---|---|---|---|
| `bio.b_H` (biology.py:94) | Mortalité des hétérotrophes (1/j). | 0,15 | 0,1 | 1,165 (-0,7 %) · 495 g | 0,62 | 1,227 (+4,6 %) · 435 g | publiée |
| `bio.f_EPS` (biology.py:71) | Part de la croissance bactérienne en EPS (exopolymères). | 0,25 | 0,1 | 1,156 (-1,5 %) · 502 g | 0,4 | 1,192 (+1,6 %) · 467 g | publiée |
| `bio.k_H_XF` (biology.py:97) | Vitesse de dégradation de la partie fibreuse des fèces et de l'aliment perdu (1/j). | 5,2 | 0,5 | 1,184 (+0,9 %) · 478 g | 5,8 | aucun effet | publiée |
| `bio.f_XI` (biology.py:103) | Part inerte de la biomasse morte. | 0,1 | 0,08 | 1,172 (-0,1 %) · 486 g | 0,2 | 1,177 (+0,3 %) · 481 g | publiée |
| `bio.Y_H_mel` (biology.py:70) | Rendement des hétérotrophes sur mélasse. | 0,708 | 0,63 | 1,176 (+0,3 %) · 482 g | 0,8 | 1,170 (-0,3 %) · 488 g | publiée |
| `bio.T_opt_bact` (biology.py:91) | Température optimale des bactéries (°C). | 30 | 24 | 1,171 (-0,2 %) · 487 g | 36 | 1,171 (-0,2 %) · 488 g | ±20 % |
| `bio.k_H` (biology.py:96) | Hydrolyse de la matière organique particulaire XS (1/j). | 5,2 | 3 | 1,175 (+0,2 %) · 483 g | 6 | 1,173 (-0,0 %) · 485 g | projet |
| `bio.Y_H` (biology.py:69) | Rendement des hétérotrophes sur substrat (g biomasse/g DCO). | 0,63 | 0,63 | aucun effet | 0,67 | 1,171 (-0,2 %) · 487 g | publiée |
| `bio.f_lysis_XS` (biology.py:104) | Part de la biomasse morte qui redevient substrat. | 0,7 | 0,7 | aucun effet | 0,92 | 1,171 (-0,2 %) · 487 g | publiée |
| `bio.K_X` (biology.py:98) | Saturation de l'hydrolyse. | 1 | 0,8 | 1,173 (-0,1 %) · 485 g | 1,2 | 1,174 (+0,1 %) · 484 g | projet |
| `bio.b_EPS` (biology.py:95) | Dégradation des EPS (1/j). | 0,15 | 0,12 | 1,174 (+0,1 %) · 484 g | 0,17 | 1,173 (-0,0 %) · 486 g | publiée |
| `bio.mu_max_H` (biology.py:64) | Croissance maximale des bactéries du floc (1/j). | 4,8 | 3 | aucun effet | 6 | aucun effet | publiée |
| `bio.K_S` (biology.py:65) | Affinité des hétérotrophes pour le substrat (g DCO/m³). | 8 | 5 | aucun effet | 20 | aucun effet | publiée |
| `bio.K_NH4_H` (biology.py:67) | Affinité des hétérotrophes pour le TAN (mg N/L). | 0,15 | 0,01 | aucun effet | 0,15 | aucun effet | publiée |
| `bio.q_den` (biology.py:99) | Vitesse de dénitrification dans l'eau. | 0,1 | 0,05 | aucun effet | 0,15 | aucun effet | projet |
| `bio.K_O2_den` (biology.py:101) | Inhibition de la dénitrification par l'O2 (mg/L). | 0,2 | 0,1 | aucun effet | 0,3 | aucun effet | projet |
| `bio.b_T_bact` (biology.py:93) | Forme de la courbe de température des bactéries. | 4 | 3,2 | aucun effet | 4,8 | aucun effet | ±20 % |
| `bio.K_O2_H` (biology.py:66) | Affinité des hétérotrophes pour l'O2 (mg/L). | 0,2 | 0,2 | aucun effet | 0,5 | aucun effet | publiée |
| `bio.K_PO4_het` (biology.py:68) | Affinité des hétérotrophes pour le PO4 (mg P/L). | 0,01 | 0,0001 | aucun effet | 0,5 | aucun effet | projet |
| `bio.k_urea` (biology.py:102) | Hydrolyse de l'urée en TAN (1/j). | 1 | 0,5 | aucun effet | 5 | aucun effet | projet |
| `bio.K_NO3` (biology.py:100) | Affinité pour le NO3 en dénitrification (mg N/L). | 0,5 | 0,3 | aucun effet | 1 | aucun effet | projet |
| `bio.floc_seed_startup_d` (biology.py:89) | Durée de l'ensemencement en floc au démarrage (j). | 7 | 5,6 | aucun effet | 8,4 | aucun effet | ±20 % |

### Carbone, alcalinité et probiotique

| Réglage | Ce qu'il fait | Valeur | Bas | FCR · poids | Haut | FCR · poids | Plage |
|---|---|---|---|---|---|---|---|
| `bio.carbon_ratio` (biology.py:148) | Carbone apporté, en g de DCO par g d'azote ammoniacal. Ce n'est pas le C:N total des livres. | 16,14 | 8 | 1,179 (+0,5 %) · 480 g | 20 | 1,163 (-0,9 %) · 498 g | essai |
| `bio.pH_cible` (biology.py:141) | PH sous lequel l'app dose du bicarbonate. | 7,3 | 6,5 | aucun effet | 8 | 1,178 (+0,4 %) · 483 g | essai |
| `bio.probiotic_full_cfu_ml` (biology.py:88) | Dose de probiotique (UFC/mL) à laquelle son effet sur le poisson est complet. | 1e+08 | 8e+07 | aucun effet | 1,2e+08 | 1,175 (+0,1 %) · 483 g | ±20 % |
| `bio.k_probiotic` (biology.py:74) | Gain de croissance bactérienne dû au probiotique. | 0,12 | 0 | aucun effet | 0,24 | aucun effet | essai |
| `bio.gain_alk_ph` (biology.py:142) | Intensité du dosage d'alcalinité. | 2 | 0,1 | aucun effet | 20 | aucun effet | projet |
| `bio.probiotic_log_max` (biology.py:78) | L'écart de dose au-dessus du fond, en facteurs 10, au-delà duquel une dose plus forte n'accélère plus les bactéries. | 2 | 1 | aucun effet | 2 | aucun effet | essai |
| `fish.probiotic_stress_protection` (fish.py) | Part du stress (oxygène, nitrite) évitée par le probiotique. | 0,3 | 0,24 | aucun effet | 0,36 | aucun effet | ±20 % |
| `bio.tau_dose` (biology.py:143) | Temps de réponse du dosage d'alcalinité (j). | 0,04167 | 0,03333 | aucun effet | 0,05 | aucun effet | ±20 % |
| `bio.DO_min_carbone` (biology.py:150) | O2 sous lequel le carbone est suspendu (mg/L). | 2,5 | 2 | aucun effet | 3,5 | aucun effet | essai |
| `bio.ramp_o2_carbone` (biology.py:151) | Progressivité de la reprise du carbone au-dessus de DO_min_carbone. | 0,5 | 0,4 | aucun effet | 0,6 | aucun effet | ±20 % |
| `fish.probiotic_uia_protection` (fish.py) | Mortalité due à l'ammoniac évitée par le probiotique. | 0,65 | 0,52 | aucun effet | 0,78 | aucun effet | ±20 % |

### Floc mangé

| Réglage | Ce qu'il fait | Valeur | Bas | FCR · poids | Haut | FCR · poids | Plage |
|---|---|---|---|---|---|---|---|
| `fish.f_floc_diet_max` (fish.py:281) | Floc mangé au maximum, en part de la ration complète de la table ce jour-là (0,18 = 18 %). Depuis le 2 janvier 2027, donner moins d'aliment ne réduit plus cette limite (`REFERENCES.md` n° 53). | 0,18 | 0,15 | 1,197 (+2,0 %) · 462 g | 0,56 | 1,059 (-9,7 %) · 695 g | publiée |
| `fish.ADC_E_H` (fish.py:291) | Digestibilité de l'énergie des bactéries. | 0,55 | 0,42 | 1,189 (+1,3 %) · 470 g | 0,55 | aucun effet | publiée |
| `fish.ADC_P_H` (fish.py:295) | Digestibilité des protéines des bactéries. | 0,7 | 0,7 | aucun effet | 0,9 | 1,158 (-1,3 %) · 502 g | publiée |
| `fish.f_prot_floc` (fish.py:286) | Part de protéines du floc assimilable. | 0,9 | 0,8 | 1,182 (+0,7 %) · 476 g | 0,93 | 1,171 (-0,2 %) · 487 g | publiée |
| `fish.GE_floc` (fish.py:285) | Énergie brute du floc (kJ/g). | 20,2 | 18,1 | 1,181 (+0,7 %) · 478 g | 20,2 | aucun effet | publiée |
| `fish.ADC_E_EPS` (fish.py:294) | Digestibilité de l'énergie des EPS. | 0,25 | 0,2 | 1,175 (+0,2 %) · 483 g | 0,3 | 1,171 (-0,2 %) · 487 g | ±20 % |
| `fish.ADC_E_S` (fish.py:293) | Digestibilité de l'énergie du substrat. | 0,22 | 0,22 | aucun effet | 0,42 | 1,172 (-0,1 %) · 486 g | publiée |
| `fish.ADC_DM_H` (fish.py:287) | Part de la matière sèche des bactéries vivantes (X_H) que le poisson digère. Le coefficient (ADC) est une fraction : 0,6 veut dire que 60 g sur 100 g mangés sont digérés, 40 g partent dans les fèces. Chaque composant du floc a le sien (`ADC_DM_S`, `ADC_DM_ALG`, `ADC_DM_EPS`). | 0,6 | 0,37 | 1,172 (-0,1 %) · 486 g | 0,6 | aucun effet | publiée |
| `fish.ADC_P_EPS` (fish.py:298) | Digestibilité des protéines des EPS. | 0,35 | 0,28 | 1,174 (+0,1 %) · 484 g | 0,42 | 1,172 (-0,1 %) · 486 g | ±20 % |
| `fish.ADC_P_S` (fish.py:297) | Digestibilité des protéines du substrat. | 0,3 | 0,3 | aucun effet | 0,46 | 1,173 (-0,0 %) · 485 g | publiée |
| `fish.ADC_DM_EPS` (fish.py:290) | Digestibilité de la matière des EPS. | 0,3 | 0,24 | aucun effet | 0,36 | aucun effet | ±20 % |
| `fish.ADC_DM_S` (fish.py:289) | Digestibilité de la matière du substrat. | 0,25 | 0,25 | aucun effet | 0,37 | aucun effet | publiée |
| `fish.ADC_P_ALG` (fish.py:296) | Digestibilité des protéines des algues. | 0,65 | 0,65 | aucun effet | 0,905 | aucun effet | publiée |
| `fish.ADC_E_ALG` (fish.py:292) | Digestibilité de l'énergie des algues. | 0,5 | 0,45 | aucun effet | 0,76 | aucun effet | publiée |
| `fish.edibilite_ALG` (fish.py:282) | Part des algues consommable. | 0,7 | 0,56 | aucun effet | 0,84 | aucun effet | ±20 % |
| `fish.K_refuge_ALG` (fish.py:283) | Concentration d'algues sous laquelle elles échappent au broutage. | 10 | 8 | aucun effet | 12 | aucun effet | ±20 % |
| `fish.ADC_DM_ALG` (fish.py:288) | Digestibilité de la matière des algues. | 0,55 | 0,45 | aucun effet | 0,76 | aucun effet | publiée |
| `fish.V_filt_max` (fish.py:271) | Eau filtrée par un poisson de 1 g (L/h) ; multipliée par le poids à la puissance `b_pump`. | 0,08 | 0,02 | aucun effet | 0,08 | aucun effet | projet |
| `fish.b_ES` (fish.py:274) | Écartement des branchiospines : exposant du poids. | 0 | 0 | aucun effet | 0,05 | aucun effet | publiée |
| `fish.k_sieving` (fish.py:275) | Netteté du tamisage du floc par les branchies. | 0,035 | 0,02 | aucun effet | 0,05 | aucun effet | projet |
| `fish.d_floc_um` (fish.py:276) | Taille des flocs (µm). | 74 | 50 | aucun effet | 1000 | aucun effet | publiée |
| `fish.eta_mucus` (fish.py:277) | Capture du floc par le mucus. | 0,28 | 0,2 | aucun effet | 0,35 | aucun effet | projet |
| `fish.eta_max_vis` (fish.py:278) | Capture visuelle maximale du floc (petits poissons). | 0,5 | 0,3 | aucun effet | 0,7 | aucun effet | projet |
| `fish.W_vis` (fish.py:279) | Poids au-delà duquel la capture visuelle disparaît (g). | 25 | 5 | aucun effet | 25 | aucun effet | publiée |
| `fish.k_comp_grazing` (fish.py:284) | Broutage compensatoire quand la ration est réduite. | 3 | 0,0001 | aucun effet | 6 | aucun effet | projet |

### Aliment et digestion

| Réglage | Ce qu'il fait | Valeur | Bas | FCR · poids | Haut | FCR · poids | Plage |
|---|---|---|---|---|---|---|---|
| `fish.probiotic_adc_gain` (fish.py:250) | Gain de digestion avec probiotique à pleine dose. | 0,04 | 0 | 1,211 (+3,2 %) · 450 g | 0,08 | 1,143 (-2,6 %) · 518 g | essai |
| `fish.ADC_P_pellet` (fish.py:158) | Digestibilité des protéines de l'aliment. | 0,88 | 0,84 | 1,201 (+2,3 %) · 458 g | 0,91 | 1,158 (-1,3 %) · 502 g | publiée |
| `fish.ADC_DM_feed` (fish.py:157) | Digestibilité de la matière sèche de l'aliment. | 0,78 | 0,7 | 1,168 (-0,5 %) · 490 g | 0,85 | 1,180 (+0,6 %) · 479 g | projet |
| `fish.beta_COD_feces` (fish.py:156) | DCO par g de fèces. | 1,15 | 1 | 1,175 (+0,2 %) · 483 g | 1,3 | 1,171 (-0,2 %) · 487 g | projet |
| `fish.beta_COD_feed` (fish.py:155) | DCO par g d'aliment. | 1,35 | 1,2 | aucun effet | 1,5 | aucun effet | projet |
| `fish.ADC_phos` (fish.py:159) | Part du phosphore de l'aliment que le poisson digère. | 0,45 | 0,41 | aucun effet | 0,65 | aucun effet | publiée |
| `fish.DE_pellet_sp` (fish.py:162) | Énergie digestible de l'aliment (kJ/g). | 14,2 | 13,5 | aucun effet | 15 | aucun effet | projet |
| `fish.P_feed` (fish.py:176) | Phosphore de l'aliment (g P/g). | 0,01 | 0,005 | aucun effet | 0,02 | aucun effet | projet |
| `fish.f_ash_feed` (fish.py:178) | Cendres de l'aliment. | 0,09 | 0,05 | aucun effet | 0,15 | aucun effet | projet |
| `fish.f_C_feed` (fish.py:179) | Carbone de l'aliment (g C/g). | 0,506 | 0,4048 | aucun effet | 0,6072 | aucun effet | ±20 % |
| `fish.fat_pellet` (fish.py:212) | Lipides de l'aliment. | 0,06 | 0,048 | aucun effet | 0,072 | aucun effet | ±20 % |
| `fish.fiber_pellet` (fish.py:214) | Fibres de l'aliment. | 0,05 | 0,04 | aucun effet | 0,06 | aucun effet | ±20 % |
| `fish.moisture_pellet` (fish.py:215) | Humidité de l'aliment. | 0,1 | 0,08 | aucun effet | 0,12 | aucun effet | ±20 % |
| `fish.ADC_Fat_pellet` (fish.py:216) | Digestibilité des lipides. | 0,9 | 0,8 | aucun effet | 0,95 | aucun effet | essai |
| `fish.ADC_Carb_pellet` (fish.py:217) | Digestibilité des glucides. | 0,73 | 0,584 | aucun effet | 0,876 | aucun effet | ±20 % |

### Énergie et protéines du poisson

| Réglage | Ce qu'il fait | Valeur | Bas | FCR · poids | Haut | FCR · poids | Plage |
|---|---|---|---|---|---|---|---|
| `fish.k_p` (fish.py:171) | Efficacité de la protéine digérée pour la croissance. | 0,54 | 0,35 | 1,579 (+34,6 %) · 252 g | 0,54 | aucun effet | publiée |
| `fish.a_E` (fish.py:165) | Énergie d'entretien : ce que le poisson brûle sans grossir (kJ par g^0,8 et par jour). | 0,28 | 0,22 | 1,118 (-4,7 %) · 533 g | 0,35 | 1,276 (+8,8 %) · 411 g | publiée |
| `fish.PD_fish` (fish.py:174) | Part de protéines dans le poisson. | 0,15 | 0,142 | 1,150 (-1,9 %) · 510 g | 0,167 | 1,245 (+6,1 %) · 422 g | publiée |
| `fish.a_P` (fish.py:168) | Perte de protéines d'entretien : coefficient. | 0,00485 | 0,0039 | 1,161 (-1,0 %) · 497 g | 0,0078 | 1,234 (+5,2 %) · 431 g | publiée |
| `fish.b_p` (fish.py:169) | Perte de protéines d'entretien : exposant du poids. | 0,7 | 0,65 | 1,159 (-1,3 %) · 498 g | 0,75 | 1,201 (+2,3 %) · 464 g | projet |
| `fish.ed_inc_const` (fish.py:199) | Énergie nécessaire pour fabriquer 1 g de poisson (kJ/g). | 6,3 | 6 | 1,165 (-0,7 %) · 494 g | 6,8 | 1,193 (+1,7 %) · 462 g | publiée |
| `fish.b_e` (fish.py:166) | Besoin d'entretien : exposant du poids. | 0,8 | 0,79 | 1,156 (-1,5 %) · 497 g | 0,8 | aucun effet | publiée |
| `fish.k_g` (fish.py:170) | Efficacité de l'énergie pour la croissance. | 0,64 | 0,61 | 1,184 (+0,9 %) · 472 g | 0,68 | 1,164 (-0,8 %) · 495 g | publiée |
| `fish.c_pump_maint` (fish.py:167) | Surcoût d'entretien quand le poisson filtre beaucoup. | 0,1 | 0,08 | 1,170 (-0,3 %) · 488 g | 0,12 | 1,176 (+0,3 %) · 482 g | ±20 % |
| `fish.Q_ox` (fish.py:163) | Énergie par g d'O2 consommé (kJ/g). | 13,56 | 13 | aucun effet | 14 | aucun effet | projet |
| `fish.P_body` (fish.py:177) | Phosphore du poisson (g P/g). | 0,0045 | 0,003 | aucun effet | 0,0065 | aucun effet | projet |
| `fish.RQ` (fish.py:164) | Quotient respiratoire (CO2 produit / O2 consommé). | 0,83 | 0,8 | aucun effet | 0,87 | aucun effet | projet |
| `fish.PL_fish` (fish.py:175) | Part de lipides dans le poisson. | 0,07 | 0,049 | aucun effet | 0,072 | aucun effet | publiée |
| `fish.q10_maint` (fish.py:193) | Effet de la température sur l'entretien (Q10). | 1,8 | 1,5 | aucun effet | 2 | aucun effet | publiée |
| `fish.b_pump` (fish.py:272) | Filtration : exposant du poids. | 0,78 | 0,72 | aucun effet | 0,82 | aucun effet | projet |
| `fish.a_ES` (fish.py:273) | Écartement des branchiospines : coefficient (µm). | 40 | 35 | aucun effet | 45 | aucun effet | publiée |

### Nitrification

| Réglage | Ce qu'il fait | Valeur | Bas | FCR · poids | Haut | FCR · poids | Plage |
|---|---|---|---|---|---|---|---|
| `bio.pH_lo_nit` (biology.py:126) | PH sous lequel la nitrification ralentit. | 6,5 | 5,5 | aucun effet | 7,5 | 1,175 (+0,1 %) · 484 g | projet |
| `bio.K_NH4_AOB` (biology.py:107) | Affinité des AOB pour le TAN (mg N/L). | 0,7 | 0,4 | aucun effet | 1,2 | aucun effet | projet |
| `bio.mu_max_AOB` (biology.py:106) | Croissance maximale des bactéries qui changent l'ammoniac en nitrite, à 20 °C (1/j). | 0,85 | 0,6 | aucun effet | 1,1 | aucun effet | projet |
| `bio.b_AOB` (biology.py:110) | Mortalité des AOB (1/j). | 0,08 | 0,04 | aucun effet | 0,12 | aucun effet | projet |
| `bio.mu_max_NOB` (biology.py:111) | Croissance maximale des bactéries nitratantes NOB (1/j). | 0,75 | 0,5 | aucun effet | 0,95 | aucun effet | projet |
| `bio.K_NO2_NOB` (biology.py:112) | Affinité des NOB pour le NO2 (mg N/L). | 0,5 | 0,25 | aucun effet | 0,9 | aucun effet | projet |
| `bio.k_probiotic_nit` (biology.py:82) | Accélération des bactéries nitrifiantes par facteur 10 de probiotique. | 0 | 0 | aucun effet | 0,1 | aucun effet | essai |
| `bio.b_NOB` (biology.py:115) | Mortalité des NOB (1/j). | 0,07 | 0,03 | aucun effet | 0,1 | aucun effet | projet |
| `bio.K_O2_AOB` (biology.py:108) | Affinité des AOB pour l'O2 (mg/L). | 0,9 | 0,5 | aucun effet | 1,5 | aucun effet | projet |
| `bio.pH_hi_nit` (biology.py:127) | PH au-dessus duquel la nitrification ralentit. | 9 | 8 | aucun effet | 10 | aucun effet | projet |
| `bio.Y_AOB` (biology.py:109) | Rendement des AOB. | 0,15 | 0,1 | aucun effet | 0,2 | aucun effet | projet |
| `bio.theta_nit` (biology.py:118) | Correction de la nitrification AOB avec la température. | 1,08 | 1,062 | aucun effet | 1,1 | aucun effet | publiée |
| `bio.K_ALK` (biology.py:116) | Besoin d'alcalinité de la nitrification (meq/L). | 0,5 | 0,3 | aucun effet | 0,8 | aucun effet | projet |
| `bio.theta_nit_NOB` (biology.py:119) | Correction de la nitrification NOB avec la température. | 1,06 | 1,054 | aucun effet | 1,098 | aucun effet | publiée |
| `bio.Y_NOB` (biology.py:114) | Rendement des NOB. | 0,06 | 0,04 | aucun effet | 0,09 | aucun effet | projet |
| `bio.K_O2_NOB` (biology.py:113) | Affinité des NOB pour l'O2 (mg/L). | 1,2 | 0,8 | aucun effet | 2 | aucun effet | projet |
| `bio.K_I_FA_NOB` (biology.py:124) | Inhibition des NOB par l'ammoniac libre. | 0,35 | 0,1 | aucun effet | 1 | aucun effet | projet |
| `bio.K_PO4_nit` (biology.py:117) | Affinité des nitrifiantes pour le PO4 (mg P/L). | 0,01 | 0,0001 | aucun effet | 0,5 | aucun effet | projet |
| `bio.K_I_FNA` (biology.py:125) | Inhibition par l'acide nitreux libre. | 0,03 | 0,015 | aucun effet | 0,06 | aucun effet | projet |
| `bio.n_hill_fa` (biology.py:153) | Forme de l'inhibition par l'ammoniac libre. | 2 | 1,6 | aucun effet | 2,4 | aucun effet | ±20 % |
| `bio.K_I_FA_AOB` (biology.py:123) | Inhibition des AOB par l'ammoniac libre. | 35 | 10 | aucun effet | 150 | aucun effet | projet |

### Algues

| Réglage | Ce qu'il fait | Valeur | Bas | FCR · poids | Haut | FCR · poids | Plage |
|---|---|---|---|---|---|---|---|
| `bio.k_light_tss` (biology.py:139) | Atténuation de la lumière par les MES (m²/g). | 0,174 | 0,008 | 1,137 (-3,1 %) · 492 g | 0,2 | aucun effet | publiée |
| `bio.b_ALG` (biology.py:137) | Mortalité des algues (1/j). | 0,1 | 0,05 | 1,173 (-0,0 %) · 485 g | 0,2 | 1,173 (-0,0 %) · 485 g | projet |
| `bio.K_I_ALG` (biology.py:132) | Lumière de saturation des algues. | 100 | 50 | aucun effet | 200 | aucun effet | projet |
| `bio.mu_max_ALG` (biology.py:129) | Croissance maximale des algues à 20 °C (1/j). | 1,5 | 1 | aucun effet | 2 | aucun effet | publiée |
| `bio.K_CO2_ALG` (biology.py:131) | Affinité des algues pour le CO2. | 0,03 | 0,012 | aucun effet | 0,15 | aucun effet | publiée |
| `bio.Q_10_ALG` (biology.py:134) | Effet de la température sur les algues (Q10). | 2 | 1,5 | aucun effet | 2,5 | aucun effet | projet |
| `bio.k_light_bg` (biology.py:138) | Atténuation de la lumière par l'eau claire (1/m). | 0,5 | 0,0001 | aucun effet | 3 | aucun effet | projet |
| `bio.K_PO4_alg` (biology.py:133) | Affinité des algues pour le PO4 (mg P/L). | 0,02 | 0,001 | aucun effet | 0,05 | aucun effet | publiée |
| `bio.K_N_ALG` (biology.py:130) | Affinité des algues pour l'azote (mg N/L). | 0,02 | 0,01 | aucun effet | 0,045 | aucun effet | publiée |

### Réglages non essayés un par un

Unités, constantes, interrupteurs, températures limites, doses (le probiotique est essayé en bloc : avec ou sans) et options fermées dans ce scénario.

| Réglage | Ce qu'il fait | Valeur |
|---|---|---|
| `bio.T_min_bact` (biology.py:90) | Température minimale des bactéries (°C). | 5 |
| `bio.T_max_bact` (biology.py:92) | Température maximale des bactéries (°C). | 42 |
| `bio.ramp_o2_dmin` (biology.py:152) | O2 sous lequel l'oxydation ralentit (mg/L). | 0,01 |
| `bio.conv_COD_VSS` (biology.py:155) | Conversion de la DCO en matière organique sèche (g/g). | 0,7042 |
| `bio.conv_COD_MS` (biology.py:156) | Conversion DCO → matière sèche. | 0,873 |
| `bio.xmin_on` (biology.py:157) | Compter la matière minérale dans les MES. | oui |
| `bio.probiotic_cfu_ml` (biology.py:72) | Probiotique initial dans l'eau (UFC/mL). | 1e+06 |
| `bio.probiotic_ref_cfu` (biology.py:73) | Niveau de référence du probiotique (UFC/mL). | 1e+06 |
| `bio.probiotic_interval_d` (biology.py:83) | Intervalle entre doses de probiotique (j) ; 0 = jamais. | 0 |
| `bio.probiotic_dose_cfu_ml` (biology.py:84) | Dose de probiotique (UFC/mL). | 1e+08 |
| `bio.probiotic_half_life_d` (biology.py:85) | Demi-vie du probiotique dans l'eau (j). | 7 |
| `bio.C_per_eq` (biology.py:144) | Carbone apporté par eq d'alcalinité (12 = NaHCO3). | 12,01 |
| `bio.carbon_source` (biology.py:149) | Source de carbone. | molasses |
| `fish.conv_COD_VSS` (fish.py:299) | Conversion DCO → matière volatile. | 0,7042 |
| `fish.conv_COD_MS` (fish.py:300) | Conversion DCO → matière sèche. | 0,873 |
| `fish.xmin_on` (fish.py:301) | Compter la matière minérale dans les MES. | oui |
| `fish.P_excr_alk_eq_mol` (fish.py:160) | Alcalinité rendue par mole de phosphore excrété ; 0 = le phosphore acidifie l'eau. | 1 |
| `fish.ne_on` (fish.py:201) | Calcul en énergie nette au lieu de l'énergie digestible. | non |
| `fish.ne_cp` (fish.py:202) | Énergie nette des protéines (kJ/g), mode énergie nette. | 13,2 |
| `fish.ne_fat` (fish.py:203) | Énergie nette des lipides (kJ/g). | 33,5 |
| `fish.ne_starch` (fish.py:204) | Énergie nette de l'amidon (kJ/g). | 12,5 |
| `fish.ne_nsp` (fish.py:205) | Énergie nette des fibres (kJ/g). | 0,9 |
| `fish.starch_frac_nfe` (fish.py:206) | Part d'amidon dans l'extractif non azoté. | 0,68 |
| `fish.ADC_Starch` (fish.py:207) | Digestibilité de l'amidon. | 0,962 |
| `fish.ADC_NSP` (fish.py:208) | Digestibilité des fibres. | 0,243 |
| `fish.carb_pellet` (fish.py:213) | Glucides de l'aliment ; négatif = calculés par différence. | -1 |
| `fish.a_ED` (fish.py:172) | Énergie contenue dans le poisson, valeur de base (kJ/g). Sert au poisson mort et, si `ed_inc_const` = 0, à la croissance. | 5,37 |
| `fish.b_ED` (fish.py:173) | Énergie contenue dans le poisson, hausse avec le poids. Même usage que `a_ED`. | 0,0055 |
| `fish.t_ref_maint` (fish.py:194) | Température de référence de l'entretien (°C). | 28 |
| `fish.e_maint_ft_on` (fish.py:195) | L'entretien suit la courbe de température. | non |
| `fish.fhp_ref` (fish.py:209) | Production de chaleur à jeun de référence. | 41 |
| `fish.q10_fhp` (fish.py:210) | Effet de la température sur la chaleur à jeun (Q10). | 1,9 |
| `fish.t_ref_fhp` (fish.py:211) | Température de référence de la chaleur à jeun (°C). | 28 |
| `fish.fasting_catab_on` (fish.py:302) | Le poisson puise dans ses réserves à jeun. | oui |
| `bio.T_ref_nit` (biology.py:120) | Température de référence de la nitrification (°C). | 20 |
| `bio.T_opt_nit_hi` (biology.py:121) | Température au-delà de laquelle la nitrification freine (°C). | 34 |
| `bio.T_max_nit` (biology.py:122) | Température qui arrête la nitrification (°C). | 42 |
| `bio.T_opt_alg_hi` (biology.py:135) | Température au-delà de laquelle les algues freinent (°C). | 35 |
| `bio.T_max_alg` (biology.py:136) | Température qui arrête les algues (°C). | 40 |

<!-- crible : fin -->
