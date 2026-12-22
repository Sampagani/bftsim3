# Plan : comparer biofloc, RAS et étang pour aider à décider

**Statut : étapes 1 à 6 faites (22/12/2026). Reste l'étape 7, votre essai.**
L'étape 3 (contrôle ±15 % contre le moteur) a été remplacée par deux points. Le biofloc reprend le
résultat du moteur tel quel. Pour les autres systèmes, l'aliment vient d'un **indice de conversion
publié choisi par l'utilisateur** (7 ou 8 études par système), et l'électricité et l'eau de
formules publiées (SRAC 451, 452, 453 et 3700, FAO). Le contrôle porte sur des repères publiés :
RAS aéré environ 2,1 kWh/kg calculé sans chauffage (0,8 à 29 kWh/kg publiés), biofloc du scénario
par défaut 4,4 kWh/kg (4,2 publiés pour un biofloc en lot).
Le référentiel des formules et des valeurs est dans [REFERENTIEL_RAS_ETANG.md](REFERENTIEL_RAS_ETANG.md).

## 1. Ce que l'on veut

Un **administrateur** choisit un scénario biofloc **déjà calculé** (le scénario X). En un clic, il
voit à côté **quatre autres systèmes**. Chacun est rempli à **sa propre densité permise**, selon ce
que donne la littérature :

| N° | Système | En deux mots |
|---|---|---|
| 1 | **Biofloc** (le scénario X) | Résultat déjà calculé par le moteur complet, repris tel quel |
| 2 | **RAS aéré** (oxygène renforcé) | Eau recyclée par filtre et biofiltre, aération forte ou oxygène pur : forte densité |
| 3 | **RAS non aéré** | Même circuit, l'oxygène vient seulement du débit d'eau et d'un peu d'air : densité plus faible |
| 4 | **Étang aéré** | Étang en terre avec aérateurs, aliment complet |
| 5 | **Étang ouvert non aéré** | Étang en terre sans aérateur, aliment ou fertilisation |

**On ne montre que** :
- les **rendements** : kg par m³, tonnes par hectare, poids moyen final, kg récoltés ;
- les **entrées** :
  - **aliment** : kg au total et kg par kg de poisson ;
  - **électricité** : kWh au total et kWh par kg ;
  - **eau** : m³ au total et m³ par kg.

**Pas d'investissement, pas de marge, pas de coûts**. Tout le reste (risques, compétences, pannes,
maladies, climat, rejets) est écrit **en mots simples**, dans un encadré « Conduite et points
d'attention » propre à chaque système. Ce n'est pas un calcul.

## 2. Ce que la recherche sur GitHub a donné (dit franchement)

Il n'existe pas, sur GitHub, de dépôt sérieux et réutilisable de calculs d'élevage de tilapia en RAS
ou en étang.

| Dépôt | Ce que c'est | Utile pour nous ? |
|---|---|---|
| [FishSim/LibRAS](https://github.com/FishSim/LibRAS) (université Chalmers) | Simulateur RAS en Modelica, pour le saumon et la truite | **Pour la méthode** (bilans de masse, débit, biofiltre). Licence GPL-3 : on reprend les formules publiées, **pas le code** |
| [cran/RAC](https://github.com/cran/RAC) | Paquet R, bilan énergétique de la dorade et du bar | Peu (pas de tilapia) |
| [Diego-Ibarra/aquaculture-modelling](https://github.com/Diego-Ibarra/aquaculture-modelling) | Cours de modélisation : oxygène d'un étang, capacité de charge | Pour l'idée seulement ; pas de licence : on ne copie rien |
| Dépôts « pond » et « biofloc » | Satellite, capteurs IoT | Non |

Les vraies sources sont donc :
- les **articles et guides** : FAO, SRAC, Global Seafood Alliance (Boyd), Timmons et Ebeling ;
- les **études comparatives** sur le tilapia.

Elles sont listées dans le référentiel.

## 3. Le principe du calcul (simple et transparent)

1. **Biofloc** : on reprend le résultat enregistré du scénario X, **sans le recalculer**.
2. **Pour les 4 autres systèmes**, mêmes poissons au départ (même poids initial), même durée, même
   température et même table d'aliment que le scénario X.
3. **La densité permise de chaque système** fixe ce qu'il peut porter à la récolte (kg/m³, ou t/ha
   pour l'étang). Le nombre de poissons mis en charge en découle :

       poissons mis en charge = densité permise × volume ÷ poids final visé ÷ survie

4. **Croissance** : la même courbe de poids que le scénario X.
5. **Aliment** : la table d'aliment × le nombre de poissons vivants, chaque jour. Pour l'étang non
   aéré, on retire la part fournie par la nourriture naturelle.
6. **Électricité** : la puissance des appareils propres à chaque système (pompes, aérateurs,
   soufflantes, oxygène) × leurs heures de marche.
7. **Eau** : remplissage + eau neuve chaque jour (RAS) + évaporation et infiltration (étang) +
   vidange en fin de cycle.
8. Chaque valeur du référentiel a une **fourchette** (bas, central, haut). L'administrateur peut la
   changer, et la page montre le résultat central avec sa fourchette.

**Base de comparaison** : les résultats sont donnés **pour 1 m³ d'eau d'élevage** et **pour
1 hectare d'étang** (1 ha d'étang de 1,2 m de profondeur ≈ 12 000 m³), **et** pour un volume égal
à celui du bassin du scénario X.

## 4. Les étapes, pas à pas

| N° | Étape | Qui | Durée estimée | Résultat attendu |
|---|---|---|---|---|
| 0 | Décisions prises (densité propre à chaque système, pas de coûts, 5 systèmes) | Vous | fait | — |
| 1 | Compléter le référentiel : densités, énergie, eau ; chaque valeur avec sa source ou « hypothèse » | Moi, puis **vous** pour relire | 1 à 2 jours | Tableau des valeurs validé |
| 2 | Écrire le module de calcul `systemes.py` (5 colonnes, mêmes sorties) et ses tests | Moi | 1 à 2 jours | Calculs testés |
| 3 | Contrôle : la méthode simple appliquée au biofloc doit retrouver le scénario X à ±15 % (aliment, kg récoltés) | Moi | une demi-journée | Confiance dans la méthode |
| 4 | Page « Comparer les systèmes d'élevage » (administrateur seulement) + bouton dans la barre latérale | Moi | 1 jour | Page utilisable |
| 5 | Encadrés « Conduite et points d'attention » en mots simples pour chaque système | Moi, puis **vous** pour relire | une demi-journée | Conseils clairs |
| 6 | Section dans le Guide d'utilisation, tests complets | Moi | une demi-journée | Prêt |
| 7 | Essai par vous sur 2 ou 3 scénarios ; corrections | **Vous**, puis moi | 1 semaine | Version validée |

Au total : environ **4 à 6 jours de travail de mon côté**, plus vos relectures.

## 5. Ce que la page montrera

1. Le choix du scénario X, parmi les résultats biofloc déjà enregistrés.
2. **Tableau** : 5 colonnes (Biofloc, RAS aéré, RAS non aéré, Étang aéré, Étang non aéré) ;
   lignes :
   - densité à la récolte (kg/m³) ;
   - rendement (t/ha) ;
   - poids final ;
   - kg récoltés ;
   - aliment (kg et kg/kg) ;
   - électricité (kWh et kWh/kg) ;
   - eau (m³ et m³/kg).
3. **Graphiques** : un graphique par grandeur, chacun sur sa propre ligne, comme pour les autres
   pages. Grandeurs : rendement, aliment par kg, électricité par kg, eau par kg.
4. **Encadrés « Conduite et points d'attention »**, un par système, en mots simples.
5. **Ce que le calcul ne prend pas en compte**, écrit en clair.

## 6. Limites

- C'est une **aide à la décision**. Les écarts entre systèmes comptent plus que les chiffres exacts.
- Les densités permises varient beaucoup selon la conception, l'oxygène et le savoir-faire. On
  montre une fourchette.
- Les chiffres d'énergie publiés viennent de systèmes très différents. Certains sont donnés par des
  vendeurs de matériel : ils sont signalés comme tels.
