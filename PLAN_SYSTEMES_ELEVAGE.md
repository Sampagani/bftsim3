# Plan : comparer biofloc, RAS et étang pour aider à décider

**Statut : plan à valider. Aucun code n'est écrit.**
Le référentiel des formules est dans [REFERENTIEL_RAS_ETANG.md](REFERENTIEL_RAS_ETANG.md).

## 1. Ce que l'on veut

Un administrateur choisit un scénario X (un bassin biofloc déjà réglé). En un clic, il voit ce que
donneraient **les mêmes poissons** élevés de trois autres façons :

| Système | En deux mots |
|---|---|
| **Biofloc** (le scénario X) | Bassin aéré, eau très peu changée, bactéries nourries au carbone |
| **RAS** (recirculation) | Bassins + filtre mécanique + biofiltre + dégazage, eau recyclée à plus de 90 % |
| **Étang aéré** | Étang en terre avec aérateurs, aliment complet, renouvellement d'eau modéré |
| **Étang ouvert (non aéré)** | Étang en terre fertilisé, aliment d'appoint, pas d'aérateur |

Le résultat est un tableau et quelques graphiques de comparaison :
- rendement en kg/m³ et en t/ha ;
- poids final et FCR ;
- survie ;
- eau consommée par kg de poisson ;
- énergie par kg ;
- coût et marge ;
- azote rejeté ;
- risques principaux.

But : **aider à choisir un système**, pas prévoir au kilo près.

## 2. Ce que la recherche sur GitHub a donné (dit franchement)

Il n'existe pas, sur GitHub, de dépôt sérieux et réutilisable de « calculs d'élevage de tilapia
en RAS ou en étang ». Voici ce qui a été trouvé et lu :

| Dépôt | Ce que c'est | Utile pour nous ? |
|---|---|---|
| [FishSim/LibRAS](https://github.com/FishSim/LibRAS) (université Chalmers, Suède) | Bibliothèque Modelica de simulation RAS : bassins, biofiltre, pompes, oxygène. Croissance par TGC, FCR fixe. Saumon et truite seulement | **Oui pour la structure** : bilans de masse du RAS. Licence **GPL-3** : on peut reprendre les **formules** (publiées) mais **pas copier le code** dans un dépôt privé |
| [cran/RAC](https://github.com/cran/RAC) (Baldan et al., licence MIT) | Paquet R : bilan énergétique individuel du poisson (dorade, bar), moules, palourdes | **Peu** : pas de tilapia ; la méthode du bilan énergétique est déjà dans BFTSim |
| [Diego-Ibarra/aquaculture-modelling](https://github.com/Diego-Ibarra/aquaculture-modelling) | Cours de modélisation (Dalhousie) : plancton, oxygène d'un étang, capacité de charge | **Pour l'idée** : modèle simple d'oxygène d'étang. Pas de licence indiquée : **ne rien copier** |
| [isaactony/aquaculture-pond-model](https://github.com/isaactony/aquaculture-pond-model) | Détection d'étangs sur images satellite | **Non** (hors sujet) |
| Dépôts « biofloc » (IoT, capteurs) | Surveillance par capteurs | **Non** |

**Conclusion** : les bonnes sources sont les **livres et guides de référence**, pas GitHub :
- Timmons et Ebeling, *Recirculating Aquaculture* (RAS) ;
- les fiches SRAC (RAS et étangs) ;
- Boyd et Tucker (étangs et aération) ;
- les fiches FAO sur le tilapia ;
- Avnimelech (biofloc) ;
- les méta-analyses sur les probiotiques.

Le référentiel est construit à partir de ces sources, avec pour chaque valeur sa source ou la mention
« à vérifier ».

## 3. Le principe des calculs simplifiés

On **ne refait pas** le moteur complet pour chaque système. Le calcul est **simple et
transparent**, jour par jour, avec des bilans de masse :

1. **Les poissons** : la même courbe de croissance pour tous, avec la même table d'aliment et la même
   température que le scénario X. Chaque système **freine** cette croissance quand une limite est
   atteinte : oxygène, densité maximale, ammoniac, ou nourriture naturelle seule en étang non nourri.
2. **L'eau** : TAN produit, oxygène consommé, solides produits, à partir de l'aliment distribué
   (formules du référentiel).
3. **Le système** traite ces déchets à sa façon :
   - RAS : biofiltre et filtre ;
   - biofloc : bactéries et carbone ;
   - étang : algues, renouvellement d'eau, aération ou pas.
4. **L'économie** : aliment, énergie, eau, carbone, alevins, amortissement des équipements, prix de
   vente. Les prix sont **ceux du scénario X** pour que la comparaison soit juste.
5. **Les effets du biofloc et du probiotique** sont donnés en **fourchettes** (bas, central, haut),
   jamais en un seul chiffre, parce que les études ne sont pas d'accord entre elles.

**Garde-fou** : le calcul simplifié du **biofloc** doit retomber à **±15 %** sur le moteur complet
pour le scénario X : poids final, FCR, aliment total. S'il n'y arrive pas, la comparaison n'est
pas affichée comme fiable.

## 4. Les étapes, pas à pas

| N° | Étape | Qui | Durée estimée | Résultat attendu |
|---|---|---|---|---|
| 0 | Relire ce plan et le référentiel ; dire oui, non ou quoi changer | **Vous** | 1 à 2 jours | Plan validé |
| 1 | Compléter le référentiel : vérifier chaque valeur « à vérifier » dans la source (Timmons et Ebeling, SRAC, FAO, Boyd) | Moi, puis **vous ou un expert** pour relire | 1 à 2 jours | Tableau des paramètres avec sources |
| 2 | Écrire le module de calcul `systemes.py` (un calcul par système, mêmes entrées, mêmes sorties) et ses tests | Moi | 2 jours | Calculs testés, sans interface |
| 3 | Garde-fou : comparer le biofloc simplifié au moteur complet sur 3 scénarios d'exemple | Moi | une demi-journée | Écart à ±15 % ou explication |
| 4 | Page « Comparer les systèmes d'élevage » (administrateur seulement) + bouton dans la barre latérale de la page Simulation | Moi | 1 à 2 jours | Page utilisable |
| 5 | Réglages modifiables par l'administrateur : densité maximale, aération, renouvellement d'eau, prix des équipements, fourchettes biofloc et probiotique | Moi | 1 jour | Hypothèses visibles et modifiables |
| 6 | Explications dans la page + section du Guide d'utilisation | Moi | une demi-journée | Page compréhensible |
| 7 | Essai par vous sur 2 ou 3 scénarios réels ; corrections | **Vous**, puis moi | 1 semaine | Version prête |
| 8 | Plus tard : confronter aux chiffres d'une vraie ferme RAS ou étang, si vous en avez | **Vous** | quand possible | Valeurs ajustées |

Au total, il faut environ **6 à 8 jours de travail de mon côté**, plus vos relectures.

## 5. Ce que la page montrera

1. **En haut** : le scénario X choisi, et les hypothèses communes (poissons, durée, température, prix).
2. **Tableau principal** : une colonne par système, une ligne par résultat. Le meilleur de chaque ligne
   est mis en évidence.
3. **Graphiques** : poids moyen, biomasse, eau consommée cumulée, marge cumulée.
4. **Effet du biofloc et du probiotique** : pour chaque système, le résultat **sans** et **avec**
   probiotique, en fourchette. Pour le biofloc, la part de l'aliment économisée grâce au floc.
5. **Risques** : panne d'aération, maladie, coût de l'énergie, besoin en eau, compétences.
6. **Ce que le calcul ne prend pas en compte**, écrit en clair.

## 6. Décisions à prendre par vous (étape 0)

1. **Même nombre de poissons** dans chaque système, ou **même surface ou volume** ? Je propose le même
   nombre de poissons : c'est plus simple à comprendre, et chaque système est dimensionné en
   conséquence (surface d'étang, taille du biofiltre…).
2. **Étang** : faut-il un seul type d'étang (aéré), ou les deux (aéré et non aéré) ? Je propose les deux.
3. **Coûts d'équipement** (investissement) : les inclure dans la marge (amortis sur X ans) ou les montrer
   à part ? Je propose de les montrer à part **et** une marge « après amortissement ».
4. **Qui voit la page** : administrateur seulement, comme demandé. Faut-il l'ouvrir aussi aux chercheurs
   plus tard ?

## 7. Limites (à garder en tête)

- C'est une **aide à la décision**, pas une prévision précise. Les écarts entre systèmes sont plus
  fiables que les valeurs absolues.
- Les effets du probiotique varient beaucoup selon la souche, la dose et l'eau : on montre une
  fourchette.
- L'étang dépend du climat, du sol et de la nourriture naturelle. Ces éléments sont simplifiés.
- Le RAS dépend énormément de la conception et de la compétence de l'équipe ; une panne coûte très cher.
