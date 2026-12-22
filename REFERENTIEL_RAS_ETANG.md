# Référentiel : rendements et entrées (aliment, électricité, eau) par système

**Statut : brouillon, étape 1 du [plan](PLAN_SYSTEMES_ELEVAGE.md), à relire.**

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

## 2. Densité permise à la récolte (ce qui fixe le rendement)

| Système | Bas | Central | Haut | Statut et source |
|---|---|---|---|---|
| RAS aéré (aération forte ou oxygène pur) | 30 kg/m³ | 40 kg/m³ | 60 kg/m³ | 35 à 40 kg/m³ par cycle mesurés en RAS tilapia (comparaison RAS et biofloc, Indonésie) : **sourcé**. Au-delà de 40 à 50 kg/m³, il faut un équipement d'oxygène poussé (article de producteurs, Afrique du Sud) : **sourcé, non revu par des pairs** |
| RAS non aéré (air faible, oxygène apporté par le débit) | 10 kg/m³ | 15 kg/m³ | 20 kg/m³ | 15 à 20 kg/m³ présentés comme « plus sûrs » sans équipement d'oxygène (même article) ; bonne croissance et 97,6 % de survie à environ 10 kg/m³ (étude citée en RAS, Mexique) : **sourcé, à confirmer** |
| Étang aéré, aliment complet | 8 t/ha | 9,6 t/ha | 12 t/ha | 9 582 kg/ha en 100 jours avec aération (Bangladesh, même densité de mise en charge que le non aéré) ; 12 283 kg/ha en étang à palettes (Thaïlande) : **sourcé** |
| Étang non aéré, nourri | 4 t/ha | 6,5 t/ha | 7 t/ha | 6 491 kg/ha en 100 jours sans aération (Bangladesh) : **sourcé** |
| Étang non aéré, fertilisation seule | 3,4 t/ha | 4 t/ha | 4,5 t/ha | 3,4 à 4,5 t/ha nets en 150 jours à 3 poissons/m² (FAO, Thaïlande) : **sourcé**. Option de l'étang non aéré |

Pour passer de t/ha à kg/m³ : profondeur moyenne **1,2 m** (**hypothèse**), soit 1 ha ≈ 12 000 m³.
Par exemple, 9,6 t/ha ≈ 0,8 kg/m³ : l'étang porte **50 fois moins par m³** qu'un RAS. En revanche,
il coûte beaucoup moins en électricité.

## 3. Survie

| Système | Valeur | Statut |
|---|---|---|
| RAS aéré | 90 % (85 à 95) | hypothèse |
| RAS non aéré | 90 % (85 à 97) | hypothèse ; 97,6 % mesuré à 10 kg/m³ (étude citée) |
| Étang aéré | 85 % (80 à 90) | hypothèse |
| Étang non aéré | 80 % (70 à 85) | hypothèse |

## 4. Aliment

    aliment du jour = table d'aliment (g par poisson et par jour, au poids du jour) × poissons vivants

| Système | Règle | Statut |
|---|---|---|
| RAS aéré et non aéré | aliment complet, comme le scénario X | — |
| Règle de calcul | aliment par kg = celui du biofloc × un facteur propre au système (le floc mangé en moins, le gaspillage et les nuits plus fraîches en étang en plus, la nourriture naturelle en moins) | hypothèse |
| RAS (aéré ou non) | facteur 1,10 (1,05 à 1,20) | hypothèse |
| Étang aéré | facteur 1,25 (1,10 à 1,50) | hypothèse |
| Étang non aéré, nourri | facteur 1,30 (1,10 à 1,60) | hypothèse |
| Étang non aéré, fertilisé seul | pas d'aliment ; engrais à la place (indiqué, pas compté comme aliment) | **sourcé** (FAO) |
| Plafond d'aliment par jour en étang | sans aérateur, environ 30 à 40 kg/ha/j ; avec aération, beaucoup plus | **à vérifier** (Boyd et Tucker, 1998) |

Pour le biofloc, le floc mangé réduit l'aliment. C'est déjà compté dans le résultat du scénario X.

## 5. Électricité

    kWh = Σ (puissance de chaque appareil en kW × heures de marche)

| Système | Appareils | Valeur de départ | Statut |
|---|---|---|---|
| RAS aéré | pompe de recirculation, soufflante ou oxygène, filtre | 1,3 à 1,7 kWh/kg produit (bas) ; jusqu'à environ 5 kWh/kg (hypothèse haute) | **vendeur** pour 1,3 à 1,7 (système SAFF) ; haut : hypothèse |
| RAS non aéré | pompe de recirculation seulement (moins de débit) | 0,4 à 2,4 kWh d'énergie totale selon la densité (2,3 à 10 kg/m³) dans une étude kényane | **sourcé** (étude en kWh, pas en kWh/kg : à convertir) |
| Pompage (calcul) | P (kW) = 9,81 × débit (m³/s) × hauteur (m) / rendement de la pompe (0,6 à 0,7) | — | **sourcé** (physique) |
| Étang aéré | aérateurs à palettes | 4 à 8 kW/ha la nuit, environ 8 h/j | **hypothèse** à vérifier (Boyd) |
| Étang non aéré | pompe de remplissage et d'appoint seulement | selon l'eau pompée et la hauteur | calcul de pompage |
| Biofloc (repère) | soufflantes, brassage | 4,24 kWh/kg en lot ; 1,7 kWh/kg en cohortes successives (Chambo) | **vendeur et sourcé** ; le scénario X donne sa propre valeur |

## 6. Eau

    eau totale = remplissage + eau neuve chaque jour + pertes (évaporation, infiltration) + eau des purges

| Système | Règle | Valeur de départ | Statut |
|---|---|---|---|
| RAS aéré et non aéré | eau neuve chaque jour (part du volume) | 5 % par jour (2 à 10) | **à vérifier** (fourchette courante) |
| Étang aéré et non aéré | évaporation = 0,81 × évaporation du bac (pan), moins la pluie | à saisir selon le climat (mm/j) | **sourcé** (Auburn, cité par Boyd) |
| Étang | infiltration | 0,25 à 5 mm/j selon le sol | **sourcé** (vulgarisation Texas A&M : 0,01 à 0,2 pouce/j) |
| Étang | renouvellement volontaire | 0 à 5 % par jour | hypothèse |
| Repère étang | eau totale par kg | environ 10 m³/kg pour un étang semi-intensif de carpe | **sourcé**, mais pour la carpe : repère seulement |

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

**À consulter** (pas en accès libre ici) : Timmons et Ebeling, *Recirculating Aquaculture* ; Boyd et
Tucker (1998), *Pond Aquaculture Water Quality Management*.
