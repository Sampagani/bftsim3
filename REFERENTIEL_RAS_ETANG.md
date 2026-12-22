# Référentiel : calculs simplifiés biofloc, RAS et étang (tilapia)

**Statut : brouillon, à relire (étape 1 du [plan](PLAN_SYSTEMES_ELEVAGE.md)).**

Chaque valeur porte une mention :
- **sourcé** : la source est donnée et a été lue ;
- **à vérifier** : la valeur courante dans la littérature, mais je ne l'ai pas encore retrouvée dans
  le texte d'origine ;
- **hypothèse** : un choix de départ, à régler par l'administrateur.

Aucune valeur « à vérifier » ne sera présentée comme sûre dans l'application.

## 1. Entrées communes (reprises du scénario X)

| Entrée | Symbole | D'où elle vient |
|---|---|---|
| Nombre de poissons au départ | N₀ | scénario X |
| Poids initial (g) | W₀ | scénario X |
| Durée du cycle (jours) | D | scénario X |
| Température de l'eau (°C) | T | scénario X (pour l'étang : température extérieure, voir § 5) |
| Table d'alimentation et aliments (protéine PC, prix) | F(W), PC | scénario X |
| Prix de vente, alevins, énergie, eau, carbone, probiotique | — | scénario X |

## 2. Formules communes à tous les systèmes

### 2.1 Croissance

**Méthode retenue** : on reprend la courbe de poids du **moteur BFTSim en conditions sans
contrainte**. C'est la même biologie pour les 4 systèmes. Chaque système applique ensuite ses limites
(§ 2.4).

**Méthode de secours** (pour le contrôle) : le coefficient de croissance thermique (TGC) :

    W(t)^(1/3) = W₀^(1/3) + TGC × Σ T(jour) / 1000

TGC du tilapia : **à vérifier**. Des valeurs autour de 1,5 à 2,5 sont citées pour des poissons nourris à
satiété en eau chaude. LibRAS utilise ce modèle pour le saumon et la truite.

### 2.2 Déchets produits par l'aliment (par jour)

| Grandeur | Formule | Statut |
|---|---|---|
| TAN produit (g N/j) | P_TAN = aliment (g/j) × PC × 0,092 | **à vérifier** dans Timmons et Ebeling (2007). Ce coefficient regroupe : protéine à 16 % d'azote, part non retenue par le poisson et part excrétée en TAN. Variante de Losordo (SRAC) : aliment × PC × 0,16 × part d'azote rejetée × 1,2 |
| Oxygène consommé par les poissons (kg O₂/j) | 0,25 à 0,5 × aliment (kg/j) | **à vérifier** (règle courante en RAS : 0,25 pour le poisson seul ; davantage en comptant le biofiltre et les solides) |
| Oxygène de la nitrification (g O₂/j) | 4,57 × TAN nitrifié (g N/j) | **sourcé** (chimie de la nitrification) |
| Alcalinité consommée par la nitrification | 7,14 g CaCO₃ par g de TAN nitrifié | **sourcé** (chimie de la nitrification) |
| Alcalinité consommée par la voie hétérotrophe (biofloc) | 3,57 g CaCO₃ par g de TAN | **sourcé** (Ebeling et al. 2006) |
| CO₂ produit (g/j) | 1,375 × O₂ consommé (g/j) | **sourcé** (quotient respiratoire ≈ 1 ; 44/32) |
| Solides produits (kg MES/j) | 0,25 à 0,30 × aliment (kg/j) | **à vérifier** (Timmons et Ebeling) |

### 2.3 Bilan d'azote (pour comparer les rejets)

    N aliment = aliment × PC × 0,16
    N retenu dans le poisson = gain de biomasse × 0,028   (environ 2,8 % d'azote dans le tilapia frais : à vérifier)
    N rejeté = N aliment − N retenu, réparti selon le système (§ 3 à 5)

### 2.4 Limites qui freinent la croissance

La croissance du jour est multipliée par un facteur entre 0 et 1, le plus petit de :
- **densité** : 1 en dessous de la densité maximale du système ; on arrête de nourrir à la densité
  maximale (hypothèse : récolte partielle non simulée) ;
- **oxygène** : si l'oxygène disponible ne couvre pas la demande, la ration baisse d'autant ;
- **ammoniac** : si le TAN dépasse le seuil du système, la ration baisse (même règle que le pilote) ;
- **nourriture** (étang non nourri) : la croissance est plafonnée par la production naturelle (§ 5.2).

### 2.5 Économie (identique pour tous)

    Recette = biomasse récoltée (kg) × prix de vente
    Coûts variables = aliment + alevins + énergie (kWh × prix) + eau (m³ × prix)
                      + carbone + probiotique + chaux ou bicarbonate + main-d'œuvre
    Amortissement annuel = investissement / durée de vie (années)
    Marge par cycle = Recette − Coûts variables − Amortissement × (D / 365)

Indicateurs affichés :
- kg par m³ et t par ha ;
- FCR ;
- survie ;
- m³ d'eau par kg de poisson ;
- kWh par kg ;
- coût par kg ;
- marge par cycle et par an ;
- azote rejeté par kg de poisson.

## 3. RAS (recirculation)

Schéma : bassins → filtre mécanique → biofiltre → dégazage → oxygénation → retour aux bassins.

| Paramètre | Valeur de départ | Statut |
|---|---|---|
| Densité maximale | 50 à 80 kg/m³ | **à vérifier** (fiches SRAC ; dépend de l'oxygène pur) |
| Survie | 90 à 95 % | **hypothèse** |
| FCR | celui de la courbe de croissance (eau bien contrôlée) | — |
| Capacité du biofiltre (VTR) | 190 g TAN/m³ de média/jour (mesuré en RAS tilapia) ; 300 à 700 pour un lit mobile en eau chaude | **sourcé** pour 190 (étude saoudienne, PVC, aliment à 34 %) ; **à vérifier** pour la plage |
| Volume de média | V_média = P_TAN / VTR | **sourcé** (Losordo, SRAC) |
| Débit de recirculation | Q = max(Q_TAN, Q_O₂, Q_MES) ; Q_TAN = P_TAN / (TAN entrée − TAN sortie biofiltre) ; Q_O₂ = demande O₂ / (O₂ entrée − O₂ sortie bassin) | **sourcé** (méthode Timmons et Ebeling, LibRAS) |
| Eau neuve | 5 à 10 % du volume par jour | **à vérifier** |
| Pompage | P (kW) = 9,81 × Q (m³/s) × hauteur (m) / rendement (0,6 à 0,7) | **sourcé** (physique) |
| Énergie totale | pompage + oxygène + aération + chauffage éventuel ; ordre de grandeur 5 à 15 kWh/kg | **à vérifier** |
| Investissement | par m³ de bassin | **hypothèse** (saisie par l'administrateur) |

Effet du probiotique en RAS : appliqué à la croissance, au FCR et à la survie (§ 6). Le probiotique
ajouté à l'eau est en partie éliminé par le filtre et le stérilisateur UV, si le système en a un
(**hypothèse** : effet dans l'eau réduit de moitié).

## 4. Biofloc (le scénario X)

Le **moteur complet** reste la référence. Le calcul simplifié sert au **garde-fou** (§ plan) :

| Paramètre | Valeur de départ | Statut |
|---|---|---|
| Carbone à ajouter | environ 20 g de glucides par g de TAN (C:N ≈ 15 à 20) | **sourcé** (Avnimelech 1999, 2012 ; voir REFERENCES.md) |
| Densité maximale | 20 à 40 kg/m³ | **à vérifier** (Avnimelech 2009) |
| Gain de FCR grâce au floc mangé | 10 à 20 % d'aliment en moins | **à vérifier** (fourchette, § 6) |
| Eau neuve | moins de 1 % du volume par jour, plus les purges et curages | **sourcé** par le moteur (bilan d'eau du scénario X) |
| Oxygène | poissons + bactéries hétérotrophes (environ 1 g O₂ par g de carbone ajouté : à vérifier) + nitrification | **à vérifier** |
| Énergie | aération (kLa du scénario X) | **sourcé** par le moteur |

## 5. Étang en terre

### 5.1 Étang aéré, aliment complet

| Paramètre | Valeur de départ | Statut |
|---|---|---|
| Densité de mise en charge | 3 à 6 poissons/m² | **à vérifier** |
| Limite d'aliment par jour | environ 100 à 150 kg/ha/j avec aération | **à vérifier** (Boyd et Tucker) |
| Rendement aérateur à palettes | environ 1 à 2 kg O₂ par kWh sur le terrain | **à vérifier** (Boyd) |
| Oxygène produit par les algues | 5 à 15 g O₂/m²/j selon le soleil et les nutriments | **à vérifier** |
| Pertes d'eau | évaporation + infiltration ≈ 1 cm/j, plus le renouvellement choisi | **hypothèse** |
| Survie | 80 à 90 % | **hypothèse** |

### 5.2 Étang ouvert, non aéré, fertilisé

| Paramètre | Valeur de départ | Statut |
|---|---|---|
| Rendement net, fertilisation seule | 3,4 à 4,5 t/ha en 150 jours à 3 poissons/m² (Thaïlande) ; 3,7 t/ha à 2 poissons/m² (Honduras) | **sourcé** (FAO, fiche « fertilisation » du tilapia du Nil) |
| Fertilisation + aliment d'appoint | rendement plus élevé que la fertilisation seule ; 13 à 17 t/ha/an cités | **à vérifier** (ISTA 6, AIT) |
| Limite d'aliment sans aérateur | environ 30 à 40 kg/ha/j | **à vérifier** (Boyd et Tucker) |
| Survie | 70 à 85 % | **hypothèse** |
| Température | suit l'air : saisons et nuits plus froides, croissance plus lente | **hypothèse** (courbe mensuelle saisie) |

Le risque principal est le manque d'oxygène à l'aube. Il est montré comme un risque, sans être simulé
heure par heure.

## 6. Effets du biofloc et du probiotique (fourchettes)

Les études montrent un effet, mais de taille très variable. L'application montre toujours **bas,
central, haut**.

| Effet | Bas | Central | Haut | Statut |
|---|---|---|---|---|
| Probiotique : gain de croissance | 0 % | +5 % | +15 % | **hypothèse** fondée sur les méta-analyses (gain de poids et SGR en hausse significative ; FCR en baisse significative) |
| Probiotique : FCR | 0 % | −5 % | −10 % | **hypothèse** (même source) |
| Probiotique : survie hors maladie | 0 % | 0 % | +3 % | **sourcé** : pas de hausse significative de la survie avant une infection |
| Probiotique : survie en cas de maladie | 0 % | +10 % | +25 % | **hypothèse** : la résistance aux maladies s'améliore nettement dans les études. À relier à un « risque de maladie » choisi |
| Biofloc : aliment économisé (floc mangé) | 5 % | 10 % | 20 % | **à vérifier** (Avnimelech) |

Dans BFTSim, le probiotique agit déjà sur la digestion, le stress, la toxicité du NH₃ et les
bactéries. Ce sont des paramètres du catalogue ; voir REFERENCES.md, références 11 à 15. Pour le
biofloc, le calcul simplifié reprend ces valeurs pour rester cohérent avec le moteur.

## 7. Sources

**Lues pendant cette recherche**
- FishSim/LibRAS, simulateur RAS en Modelica (Chalmers, licence GPL-3) : <https://github.com/FishSim/LibRAS>
- RAC, paquet R de bilan énergétique (licence MIT) : <https://github.com/cran/RAC>
- Cours de modélisation aquacole (D. Ibarra) : <https://github.com/Diego-Ibarra/aquaculture-modelling>
- FAO, tilapia du Nil, fertilisation : <https://www.fao.org/fishery/affris/species-profiles/nile-tilapia/fertilizers-and-fertilization/en/>
- Losordo et Hobbs, dimensionnement du biofiltre (Global Seafood Alliance) : <https://www.globalseafood.org/advocate/estimating-biofilter-size-for-ras-systems/>
- SRAC 453, conception des RAS en bassins : <https://www.srac.msstate.edu/pdfs/Fact%20Sheets/453%20Recirculating%20Aquaculture%20Tank%20Production%20Systems-%20A%20Review%20of%20Current%20Design%20Practice.pdf>
- Ebeling, conception des biofiltres (atelier ISTA 7) : <https://cales.arizona.edu/azaqua/ista/ISTA7/RecircWorkshop/Workshop%20PP%20%20&%20Misc%20Papers%20Adobe%202006/7%20Biofiltration/Nitrification-Biofiltration/Biofiltration-Nitrification%20Design%20Overview.pdf>
- Fertilisation et aliment d'appoint en étang (ISTA 6) : <https://cales.arizona.edu/azaqua/ista/ista6/ista6web/pdf/529.pdf>
- Méta-analyse sur les probiotiques chez le tilapia (67 études) : <https://link.springer.com/10.1007/s10499-024-01404-8>
- Méta-analyse sur la croissance (7 études) : <https://www.scielo.br/j/cab/a/7SLRDSNCzFXpG56n4gxRRFM/?lang=en>
- Probiotiques et tilapia (revue PMC) : <https://pmc.ncbi.nlm.nih.gov/articles/PMC10576497>

**À consulter pour l'étape 1** (pas en accès libre ici)
- Timmons, M.B. et Ebeling, J.M. (2007, puis éditions suivantes). *Recirculating Aquaculture.*
- Boyd, C.E. et Tucker, C.S. (1998). *Pond Aquaculture Water Quality Management.*
- Avnimelech, Y. (2009, 2012). *Biofloc Technology – A Practical Guide Book.*
- Ebeling, J.M., Timmons, M.B., Bisogni, J.J. (2006). Engineering analysis of the stoichiometry of
  photoautotrophic, autotrophic, and heterotrophic removal of ammonia–nitrogen. *Aquaculture* 257.
