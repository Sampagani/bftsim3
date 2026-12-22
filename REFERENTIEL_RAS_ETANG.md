# Référentiel : rendements et entrées (aliment, électricité, eau) par système

**Statut : valeurs reprises d'études lues en texte complet (décembre 2026). Le code lit les mêmes
valeurs dans `bftsim3/systemes.py` (`INDICES`, `SOURCES_HYP`).**

Chaque valeur porte une mention :
- **sourcé** : la source est donnée et a été lue (au moins son résumé) ;
- **à vérifier** : valeur courante, pas encore retrouvée dans le texte d'origine ;
- **vendeur** : chiffre publié par une entreprise qui vend ce système ;
- **hypothèse** : choix de départ, modifiable par l'administrateur.

## 1. Entrées reprises du scénario X (biofloc)

- poids initial ;
- durée ;
- température ;
- table d'aliment ;
- volume du bassin ;
- le résultat déjà enregistré : biomasse, aliment, électricité, eau.

Le biofloc n'est **pas recalculé**.

## 2. Densité permise à la récolte et rendement

| Hypothèse | Bas | Central | Haut | Source |
|---|---|---|---|---|
| RAS aéré : densité à la récolte (kg/m³) | 32,00 | 37,00 | 46,00 | Gullian-Klanian et Arámburu-Adame 2013 (37,1 à 46,4 kg/m³) ; Kim et al. 2020 (environ 32 kg/m³ à 894 g). |
| RAS non aéré : densité à la récolte (kg/m³) | 10,00 | 15,00 | 20,00 | Hypothèse : aucun RAS sans aération n'a été trouvé dans la littérature. |
| Étang aéré : rendement par cycle (t/ha) | 9,60 | 15,10 | 20,00 | Sultana et al. 2017 (9,6 t/ha en 100 j) ; Roy et al. 2026 (15,1 t/ha en 120 j, aération de surface) ; El-Sayed 2013, FAO (15 à 20 t/ha, étangs intensifs d'Égypte). |
| Étang non aéré : rendement par cycle (t/ha) | 5,80 | 6,50 | 10,20 | Salger et al. 2020 (5,8 à 6,6 t/ha) ; Sultana et al. 2017 (6,5 t/ha) ; Roy et al. 2026 (10,2 t/ha, 10 poissons/m²). |
| Étang : profondeur moyenne (m) | 1,20 | 1,20 | 1,20 | Hypothèse ; les études citées ont 1 à 1,56 m d'eau. |

Pour passer de t/ha à kg/m³ : profondeur moyenne 1,2 m, soit 1 ha ≈ 12 000 m³. Les rendements
d'étang sont par cycle (100 à 210 jours dans les études).

## 3. Survie

| Hypothèse | Bas | Central | Haut | Source |
|---|---|---|---|---|
| RAS aéré : survie | 0,89 | 0,92 | 0,96 | Gullian-Klanian 2013 (89,5 à 93,6 %) ; Sri-uam 2016 (91 %) ; Kim 2020 (96 %). |
| RAS non aéré : survie | 0,89 | 0,92 | 0,96 | Mêmes valeurs que le RAS aéré (pas d'étude sans aération). |
| Étang aéré : survie | 0,91 | 0,95 | 0,97 | Roy et al. 2026 (90,8 à 96,9 %). |
| Étang non aéré : survie | 0,87 | 0,92 | 0,98 | Bahnasawy 2003 (87 %) ; Roy 2026 (92,3 %) ; Salger 2020 (97,7 %). |

## 4. Aliment : indices de conversion publiés (au choix dans la page)

    aliment (kg) = gain de poids (kg) × indice de conversion choisi

Il n'y a plus de facteur inventé. L'administrateur choisit, pour chaque système, l'étude publiée
qui ressemble le plus à son élevage. La page affiche les conditions de l'étude et quand la choisir.
Chaque valeur a été lue dans le texte complet de l'étude (tableau de résultats), sauf la moyenne de
la revue 2025, reprise de son tableau de synthèse. Indice par défaut : marqué ★.

### RAS (aéré ; aussi proposés pour le RAS non aéré)

| Indice | Étude | Conditions | Quand le choisir |
|---|---|---|---|
| **1,27** | [Gullian-Klanian M. et Arámburu-Adame C. 2013. Lat. Am. J. Aquat. Res. 41(1):150-162](https://www.scielo.cl/pdf/lajar/v41n1/art12.pdf) | RAS de 12 m³ au Yucatán. 400 poissons/m³, de 2,1 à 68,8 g en 70 jours. Eau à 25,6 °C, O₂ 5,1 mg/L, 2,1 % d'eau neuve par jour. Aliment à 40 puis 32 % de protéines. Survie 93,6 %, 37,1 kg/m³ à la fin. | Pour un RAS bien conduit, en pré-grossissement (petits poissons). Optimiste pour un cycle complet jusqu'à 400-600 g, car les petits poissons convertissent mieux. |
| **1,39** ★ | [Gullian-Klanian M. et Arámburu-Adame C. 2013. Lat. Am. J. Aquat. Res. 41(1):150-162](https://www.scielo.cl/pdf/lajar/v41n1/art12.pdf) | Même RAS et même conduite. 500 poissons/m³, jusqu'à 66,3 g en 70 jours. Survie 91,8 %, 43,8 kg/m³. | Valeur médiane pour un RAS chargé. Bon choix par défaut si l'on vise 40 à 45 kg/m³. |
| **1,78** | [Gullian-Klanian M. et Arámburu-Adame C. 2013. Lat. Am. J. Aquat. Res. 41(1):150-162](https://www.scielo.cl/pdf/lajar/v41n1/art12.pdf) | Même RAS. 600 poissons/m³, jusqu'à 59,8 g en 70 jours. Survie 89,5 %, 46,4 kg/m³. La croissance ralentit : l'eau devient limite. | Pour voir ce que coûte une surcharge : plus de kg par m³ mais plus d'aliment par kg. |
| **1,50** (1,30 à 1,70) ★ | [Sri-uam P. et al. 2016. Sustainability 8(7):592](https://www.mdpi.com/2071-1050/8/7/592) | RAS « multi-trophique » : un bac de plantes et de sol nettoie l'eau. 50 poissons/m³, de 2,4 à 240 g en 112 jours. Aliment à 28 % de protéines. Seule l'eau évaporée est remplacée. Survie 91 %, 11 kg/m³. Indice 1,5 ± 0,2. | Pour un petit RAS simple en climat chaud, à faible densité, qui va jusqu'à 250 g. |
| **1,25** | [Hernández-Barraza C.A. et al. 2016. Lat. Am. J. Aquat. Res. 44(4):869-874](https://www.lajar.cl/index.php/rlajar/article/view/vol44-issue4-fulltext-24) | Bacs de 3,14 m³ en recirculation, 180 alevins par bac. De 1,4 à 32 g en 75 jours. Eau à 28 °C, O₂ 4,7 mg/L. Aliment flottant à 50 % de protéines, 9 % de la biomasse par jour. Survie 85,6 %. (Hybride Spring : 1,14 ; lignée Pargo-UNAM : 1,40.) | Seulement pour la phase alevin. Trop optimiste pour un grossissement complet. |
| **2,35** (2,33 à 2,35) | [Kim P.B., Gullian-Klanian M. et Seijo J.C. 2020. Lat. Am. J. Aquat. Res. 48(1):65-73](https://www.lajar.cl/index.php/rlajar/article/view/vol48-issue1-fulltext-2360) | Ferme commerciale au Yucatán. Bassins ronds de 1,7 m³ aérés par une soufflante de 5 ch (l'article ne parle pas de recirculation ; la revue MDPI 2025 le range avec les RAS). 40 poissons/m³, de 100 à 894 g en 330 jours. Aliment à 35 % de protéines. Survie 96 %. | Pour viser de très gros poissons sur un cycle long : l'indice monte avec la taille. Choix prudent (pessimiste) pour un RAS commercial. |
| **1,80** (1,36 à 2,35) | [Production Costs and Growth Performance of Tilapia in Intensive Production Systems: A Review. Sustainability 2025, 17(4):1745](https://www.mdpi.com/2071-1050/17/4/1745) | Moyenne des études RAS qui vont de l'alevin à la taille de vente : 65 poissons/m³, de 25 à 403 g en 193 jours en moyenne. Les essais à grande échelle (160 à 330 jours) vont de 1,36 à 2,35. | Valeur « moyenne du terrain » quand on ne connaît pas encore son propre RAS. |

### Étang aéré

| Indice | Étude | Conditions | Quand le choisir |
|---|---|---|---|
| **1,20** | [Sultana T. et al. 2017. J. Bangladesh Agril. Univ. 15(1):113-122](https://pdfs.semanticscholar.org/66c1/542802e0e027eb9741028493ba1c2b612b42.pdf) | Étangs en terre de 40 m², 1 m d'eau. 7,4 poissons/m², de 0,4 à 144 g en 100 jours (mai à septembre). Soufflante 9 h par jour (23-2 h, 3-6 h, 9-12 h). Eau à 28-32 °C, O₂ moyen 7,2 mg/L. 9,6 t/ha en 100 jours. | Étang tropical bien aéré, poissons vendus petits (150 g). Indice bas, aidé par la nourriture naturelle de l'étang. |
| **1,51** (1,46 à 1,56) ★ | [Roy et al. 2026. Aquaculture, Fish and Fisheries 6(5), doi 10.1002/aff2.70322](https://dspace.stir.ac.uk/handle/1893/38459) | Étangs en terre de 77 m³, 1,56 m d'eau. 10 poissons/m², de 0,9 à 161 g en 120 jours. Aérateur flottant de 1,5 kW, mis en route au jour 59 quand l'O₂ du matin passait sous 4 mg/L. Aliment flottant de 40 à 28 % de protéines. Survie 95 %, 15,1 t/ha. | Cas le plus courant : un aérateur de surface (type roue à aubes ou pompe flottante). Bon choix par défaut pour un étang aéré. |
| **1,76** (1,73 à 1,79) | [Roy et al. 2026. Aquaculture, Fish and Fisheries 6(5), doi 10.1002/aff2.70322](https://dspace.stir.ac.uk/handle/1893/38459) | Mêmes étangs et poissons. Soufflante de 1,5 kW et deux disques diffuseurs au fond. Moins d'O₂ en surface. 133 g à la fin, survie 90,8 %, 12 t/ha. | Si l'étang est aéré par bulles au fond seulement : moins efficace qu'en surface. |
| **1,41** (1,39 à 1,43) | [Roy et al. 2026. Aquaculture, Fish and Fisheries 6(5), doi 10.1002/aff2.70322](https://dspace.stir.ac.uk/handle/1893/38459) | Mêmes étangs et poissons. Les deux systèmes ensemble (3 kW installés). 172 g à la fin, survie 96,9 %, 16,5 t/ha. Meilleur résultat de l'essai, mais deux fois plus de puissance installée. | Étang très bien aéré, conduite soignée. Optimiste si l'on n'a qu'un aérateur. |
| **1,35** (1,20 à 1,50) | [El-Sayed A.-F.M. 2013. Pratiques d'alimentation du tilapia en Égypte, dans FAO Fisheries and Aquaculture Technical Paper 583, p. 101-129](https://www.fao.org/fishery/docs/CDrom/T583/root/04.pdf) | Enquête FAO dans les fermes d'Égypte (Behaira, Kafr El-Sheikh). Étangs aérés par compresseurs ou roues à aubes, 5 à 10 poissons/m², pas d'engrais. Aliment à 25-35 % de protéines. Grossissement : 1,2 à 1,5. 15 à 20 t/ha. | Pour une ferme commerciale qui donne un granulé qui coule (pas extrudé). |
| **1,10** (1,00 à 1,20) | [El-Sayed A.-F.M. 2013. Pratiques d'alimentation du tilapia en Égypte, dans FAO Fisheries and Aquaculture Technical Paper 583, p. 101-129](https://www.fao.org/fishery/docs/CDrom/T583/root/04.pdf) | Même enquête FAO. 70 % des fermes donnent un aliment extrudé (flottant). Grossissement : 1,0 à 1,2. | Pour une ferme commerciale avec un aliment extrudé flottant, bien distribué. Optimiste. |
| **1,30** | [Algazzar, Osman et Sadek 2008, cité par Sadek S. 2011, FAO](https://www.fao.org/4/ba0114e/ba0114e08.pdf) | Ferme d'Al-Wadi (Wadi El-Natroun). Bassins ronds en béton de 250 m³, 8 500 poissons de 50 g, 180 jours. Roues à aubes de 2 ch, 20 % d'eau changée par jour. 17 kg/m³ et 510 g de gain. | Pour un bassin béton intensif aéré avec beaucoup d'eau changée (plus proche d'un bassin que d'un étang en terre). |

### Étang non aéré

| Indice | Étude | Conditions | Quand le choisir |
|---|---|---|---|
| **1,70** | [Sultana T. et al. 2017. J. Bangladesh Agril. Univ. 15(1):113-122](https://pdfs.semanticscholar.org/66c1/542802e0e027eb9741028493ba1c2b612b42.pdf) | Mêmes étangs que l'essai aéré de Sultana : 7,4 poissons/m², 100 jours, mais sans soufflante. O₂ moyen 2,3 mg/L seulement. 111 g à la fin, 6,5 t/ha. | Étang trop chargé pour se passer d'aération : l'indice monte parce que les poissons manquent d'oxygène. |
| **1,94** (1,91 à 1,97) | [Roy et al. 2026. Aquaculture, Fish and Fisheries 6(5), doi 10.1002/aff2.70322](https://dspace.stir.ac.uk/handle/1893/38459) | Témoin sans aération de l'essai de Roy : 10 poissons/m², 120 jours, 112 g à la fin. Survie 92,3 %, 10,2 t/ha. | Cas pessimiste : forte densité sans aérateur. Montre le coût en aliment du manque d'oxygène. |
| **0,82** | [Bahnasawy M.H., Abdel-Baky T.E. et Abd-Allah G.A. 2003. Arch. Pol. Fish. 11(2):277-285](https://fal.infish.com.pl/index.php/FisheriesAndAquaticLife/article/view/130) | Étang en terre de 4 800 m² à Damiette, 1,2 m d'eau, sans aération. 2,4 poissons/m², de 6,4 g à 110-250 g en 210 jours. Engrais (superphosphate et urée). Aliment à 25 % de protéines, environ la moitié de la ration. Survie 87 %, 6,9 t/ha/an. | Étang peu chargé et fertilisé : la nourriture naturelle fait une grande part. Très optimiste si l'étang est plus chargé ou non fertilisé. |
| **1,64** ★ | [Salger S.A. et al. 2020. PLOS ONE 15(7):e0236100](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0236100) | Étangs de 0,1 ha à Mymensingh, 5 poissons/m² mâles, de 3,6 à 128 g en environ 114 jours. Aliment à 30 % de protéines chaque jour, engrais chaque semaine. Survie 93,4 %, 6,3 t/ha. | Étang semi-intensif classique, nourri chaque jour. Bon choix par défaut sans aération. |
| **1,61** | [Salger S.A. et al. 2020. PLOS ONE 15(7):e0236100](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0236100) | Même essai, sans engrais. 130 g à la fin, survie 97,7 %, 6,6 t/ha. | Étang nourri seulement à l'aliment, sans fertilisation. |
| **0,93** | [Salger S.A. et al. 2020. PLOS ONE 15(7):e0236100](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0236100) | Même essai, aliment un jour sur deux et engrais. 120 g à la fin, 5,8 t/ha. | Pour économiser l'aliment en comptant sur la nourriture naturelle : moins de rendement, mais moins d'aliment par kg. |
| **1,55** (1,30 à 1,80) | [El-Sayed A.-F.M. 2013. Pratiques d'alimentation du tilapia en Égypte, dans FAO Fisheries and Aquaculture Technical Paper 583, p. 101-129](https://www.fao.org/fishery/docs/CDrom/T583/root/04.pdf) | Enquête FAO. Étangs semi-intensifs, souvent fertilisés. Engraissement au granulé : 1,3 à 1,8 (extrudé : 1,0 à 1,4). L'auteur prévient que ces valeurs sont peu sûres, car la nourriture naturelle n'est pas comptée. | Valeur « moyenne du terrain » pour un étang semi-intensif. |
| **0,60** | [Bhujel R.C. 2013. Pratiques d'alimentation du tilapia en Thaïlande, dans FAO Fisheries and Aquaculture Technical Paper 583](https://www.fao.org/fishery/docs/CDrom/T583/root/06.pdf) | Enquête 2010. 2,4 alevins/m², 866 kg/ha de fumier de poule, 128 kg d'aliment par ha et par jour. 6,1 t/ha, poissons de 200 à 500 g. Indice « apparent » : la nourriture naturelle n'est pas comptée. | Seulement pour un étang très fertilisé. Ne pas l'utiliser pour un étang nourri surtout à l'aliment. |

**Attention.** Aucune étude publiée de RAS **sans aération** n'a été trouvée. Pour le RAS non
aéré, la page propose les mêmes indices que le RAS (défaut : Sri-uam 2016, faible densité).
En étang, une partie de la nourriture est naturelle : l'indice « apparent » peut être très bas
(0,6 à 0,9) dans un étang fertilisé et peu chargé.

## 5. Électricité : formules publiées

**RAS** (pompage et oxygène ; pas de chauffage) :

    aliment par jour = aliment du cycle / durée
    débit (L/min) = 42 à 84 × aliment par jour (kg/j)               SRAC 453 (Malone 2013)
    puissance de pompe (kW) = 9,81 × débit (m³/s) × hauteur (m) / rendement
    kWh de pompage = puissance × 24 h × durée
    kWh d'oxygène = aliment (kg) × O₂ par kg d'aliment / kg O₂ par kWh   SRAC 451 et SRAC 3700

**Étang aéré** :

    kWh d'aération = puissance des aérateurs (kW/ha) × surface (ha) × heures par jour × durée   SRAC 3700
    kWh de pompage = eau pompée (m³) × 9,81 × hauteur (m) / rendement / 3 600

1 ch par acre = 1,84 kW/ha ; 1 lb O₂/ch·h = 0,61 kg O₂/kWh (SRAC 3700).

| Hypothèse | Bas | Central | Haut | Source |
|---|---|---|---|---|
| RAS : débit de recirculation (L/min par kg d'aliment donné par jour) | 42,00 | 63,00 | 84,00 | SRAC 453 (Malone 2013) : 42 à 84 L/min par kg d'aliment par jour. |
| RAS : hauteur de pompage (m) | 3,00 | 3,00 | 8,00 | SRAC 453 : environ 3 m dans les RAS récents, 8 m dans les anciens. |
| Rendement des pompes | 0,70 | 0,65 | 0,55 | Hypothèse (rendement courant d'une pompe centrifuge). |
| RAS aéré : oxygène consommé (kg O₂ par kg d'aliment) | 0,30 | 0,50 | 0,75 | SRAC 451 (Masser, Rakocy, Losordo) : 0,3 à 0,75 kg O₂ par kg d'aliment. |
| RAS aéré : oxygène apporté par kWh (kg O₂/kWh) | 1,80 | 1,20 | 0,60 | SRAC 3700 (Tucker 2005) : diffuseurs à 1 m de fond, 1 à 3 lb O₂/ch·h = 0,6 à 1,8 kg O₂/kWh. |
| Étang aéré : puissance des aérateurs (kW/ha) | 1,84 | 3,70 | 5,50 | SRAC 3700 : 1 à 3 ch par acre couramment = 1,84 à 5,5 kW/ha. |
| Étang aéré : heures d'aération par jour | 3,00 | 4,50 | 9,00 | SRAC 3700 : 500 à 1 000 h par saison, soit 3 à 6 h par jour ; Sultana 2017 : 9 h. |
| Étang : hauteur de pompage de l'eau (m) | 3,00 | 5,00 | 10,00 | Hypothèse (dépend du puits ou du canal). |

**Repères publiés pour vérifier l'ordre de grandeur** (résumés lus, pas le texte complet). Une revue de 2026 sur l'énergie des RAS
donne 0,77 à 29,4 kWh/kg (moyenne 9,7 ; tilapia 9,8 ± 8,7) ; une analyse de cycle de vie suédoise
donne environ 3,1 kWh/kg de tilapia vivant. Ces chiffres incluent souvent le chauffage, l'oxygène
pur et les bâtiments, que le calcul ici ne compte pas : notre RAS (environ 2 kWh/kg) est donc en
**bas** de la fourchette publiée. Le biofloc du scénario donne environ 4,4 kWh/kg.

## 6. Eau : formules publiées

    RAS : eau = remplissage + eau neuve par jour × volume × durée              SRAC 452
    Étang : eau = remplissage + (évaporation + infiltration) × surface × durée + renouvellement
    évaporation de l'étang = évaporation du bac classe A × 0,75               FAO

| Hypothèse | Bas | Central | Haut | Source |
|---|---|---|---|---|
| RAS : eau neuve par jour (part du volume) | 0,02 | 0,05 | 0,10 | Gullian-Klanian 2013 : 2,1 % par jour ; SRAC 452 : 5 à 10 % par jour. |
| Étang : évaporation (mm/jour) | 3,00 | 5,00 | 7,00 | FAO (manuel de formation, eau des étangs) : évaporation du bac classe A × 0,75. Mettre la valeur de la station météo locale. |
| Étang : infiltration (mm/jour) | 1,25 | 2,50 | 10,00 | FAO (même manuel) : argile 1,25 à 10 mm/jour ; limon tassé 2 à 3 mm/jour. |
| Étang : renouvellement d'eau (part du volume par jour) | 0,00 | 0,01 | 0,03 | Hypothèse : les études citées ne font qu'un appoint (Bahnasawy 2003). |

## 7. Conduite et points d'attention (texte de la page, en mots simples)

**Biofloc**
- Très peu d'eau changée.
- Le floc nourrit en partie les poissons.
- L'aération doit tourner **sans arrêt** : une panne de quelques heures peut tuer le bassin.
- Il faut mesurer chaque jour (O₂, TAN, NO₂, MES), ajouter du carbone, purger et curer.
- Il demande du savoir-faire.

**RAS aéré**
- La plus forte production par m³ et l'eau la mieux contrôlée.
- Il faut beaucoup d'équipements (filtres, biofiltre, pompes, oxygène), du courant **garanti**
  (groupe électrogène) et une équipe formée.
- Une panne de pompe ou d'oxygène est grave en quelques minutes ou heures.
- La maladie se propage vite dans une eau commune.

**RAS non aéré**
- Plus simple et moins gourmand en électricité.
- Il faut accepter une densité 2 à 3 fois plus faible.
- On surveille l'oxygène, surtout quand il fait chaud et à la fin du cycle.

**Étang aéré**
- Grande surface et peu de technique.
- Les aérateurs servent surtout **la nuit et à l'aube**, quand l'oxygène baisse.
- Il dépend du climat (température, pluie).
- Les poissons peuvent prendre le goût de vase : prévoir un dégorgement avant la vente.

**Étang ouvert non aéré**
- Le moins d'électricité, le plus de surface et le moins de rendement.
- Le risque principal est le **manque d'oxygène à l'aube** quand il fait chaud ou couvert : nourrir
  moins, surveiller les poissons qui « pipent » en surface.
- La fertilisation fait pousser la nourriture naturelle.

**Probiotique** (tous les systèmes)
- Les études montrent en moyenne une meilleure croissance, un meilleur FCR et une meilleure
  résistance aux maladies.
- La survie **hors maladie** ne change pas de façon nette.
- L'effet varie selon la souche et la dose. Dans le biofloc, il est déjà compté par le moteur.

## 8. Sources

**Densités et rendements**
- Comparaison RAS et biofloc, tilapia, Indonésie (Jurnal Perikanan dan Kelautan ; à relire en entier) : <https://garuda.kemdiktisaintek.go.id/documents/detail/6317545>
- Oxygène et densités, article de producteurs (Afrique du Sud) : <https://www.farmersweekly.co.za/animals/aquaculture/oxygen-and-stocking-rates/>
- RAS tilapia, densités citées (Mexique) : <https://www.redalyc.org/pdf/1750/175025740011.pdf>
- RAS tilapia au Kenya, densité et énergie : <https://doaj.org/article/0bbeac1b9b574c158e14b7373a051f48>
- Étang aéré et non aéré, Bangladesh : <https://banglajol.info/index.php/JBAU/article/view/33536/22599>
- Étangs à palettes, tilapia rouge (Thaïlande) : <https://li01.tci-thaijo.org/index.php/anres/article/download/242186/165153>
- FAO, tilapia du Nil, fertilisation : <https://www.fao.org/fishery/affris/species-profiles/nile-tilapia/fertilizers-and-fertilization/en/>
- Aération en étang, Égypte : <https://fayoum.edu.eg/agri/AnimalProduction/pdf/Effectofaeration_ar.pdf>

**Électricité**
- Comparaison économique et environnementale des systèmes (Global Seafood Alliance, SAFF) : <https://www.globalseafood.org/advocate/optimizing-tilapia-biofloc-technology-systems-part-3/>
- Ferme biofloc de Chambo : <https://www.globalseafood.org/advocate/optimizing-tilapia-biofloc-technology-systems-part-1/>
- Aérateurs en conditions d'étang (SRAC) : <https://srac.tamu.edu/fact-sheets/serve/292>

**Eau**
- Boyd, usage de l'eau en aquaculture : <https://www.globalseafood.org/advocate/water-use-in-aquaculture/>
- Pluie, ruissellement, évaporation, infiltration : <https://www.globalseafood.org/advocate/estimating-water-volumes-in-aquaculture/>
- Contrôle des pertes d'eau (Texas A&M) : <https://extension.rwfm.tamu.edu/wp-content/uploads/sites/9/2010/04/1_Controlling_Water_Losses.pdf>
- FAO, besoins en eau : <https://www.fao.org/fishery/static/FAO_Training/FAO_Training/General/x6705e/x6705e02.htm>

**Méthode RAS et probiotique**
- FishSim/LibRAS : <https://github.com/FishSim/LibRAS>
- Dimensionnement du biofiltre : <https://www.globalseafood.org/advocate/estimating-biofilter-size-for-ras-systems/>
- SRAC 453, RAS en bassins : <https://www.srac.msstate.edu/pdfs/Fact%20Sheets/453%20Recirculating%20Aquaculture%20Tank%20Production%20Systems-%20A%20Review%20of%20Current%20Design%20Practice.pdf>
- Méta-analyse sur les probiotiques chez le tilapia : <https://link.springer.com/10.1007/s10499-024-01404-8>

**Formules (lues en entier)**
- SRAC 451, Masser, Rakocy et Losordo, RAS : points critiques (O₂ 0,3 à 0,75 kg par kg d'aliment ; 3 % de l'aliment devient de l'azote ammoniacal) : <https://srac.msstate.edu/pdfs/Fact%20Sheets/451%20Recirculating%20Aquaculture%20Tank%20Production%20Systems-%20An%20Overview%20of%20Critical%20Considerations.pdf>
- SRAC 452, conduite des RAS (eau neuve 5 à 10 % par jour) : <https://srac.msstate.edu/pdfs/Fact%20Sheets/452%20Recirculating%20Aquaculture%20Tank%20Production%20Systems-%20Management%20of%20Recirculating%20Systems.pdf>
- SRAC 453, Malone 2013 (débit 42 à 84 L/min par kg d'aliment/jour ; hauteur 3 m) : lien ci-dessus.
- SRAC 3700, Tucker 2005, aération des étangs (rendement des aérateurs, ch par acre, heures) : <https://srac.msstate.edu/pdfs/Fact%20Sheets/3700%20Pond%20Aeration.pdf>

**Indices de conversion** : liens dans le tableau de la section 4.

**À consulter** (pas en accès libre ici) : Timmons et Ebeling, *Recirculating Aquaculture* ; Boyd et
Tucker (1998), *Pond Aquaculture Water Quality Management*.
