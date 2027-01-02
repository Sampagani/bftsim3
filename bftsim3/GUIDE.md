# Guide d'utilisation de BFTSim

Ce guide explique, avec des mots simples, tout ce qu'il faut pour utiliser l'application :
les rôles, chaque page, les actions du bassin, les décisions du pilote, les bonnes
pratiques et les mots techniques.

## 1. Pour commencer

**BFTSim, c'est quoi ?** Un simulateur d'élevage de tilapia en biofloc. Il calcule jour après
jour ce qui se passe dans un bassin : croissance des poissons, oxygène, ammoniac, nitrite,
floc, boues, coûts et marge. Il sert à **tester une conduite avant de la faire** et à
**suivre les vrais bassins** avec les mesures de terrain.

**Les trois rôles**

| Rôle | Ce qu'il peut faire |
|---|---|
| Opérateur (fermier) | Simuler, noter les mesures de terrain, voir ses résultats et la check-list |
| Chercheur | Tout ce que fait l'opérateur, plus : réglages experts, enregistrer des scénarios, comparer, calage, sensibilité, optimisation, corriger les mesures |
| Administrateur | Tout ce que fait le chercheur, plus : comptes, journal d'activité, fermes et app mobile, maintenance |

**Parcours type**

1. Le fermier note chaque jour ses mesures dans **Saisie terrain** (ou dans l'app mobile).
2. Il les relit dans **Mesures** et fait sa tournée avec la **Check-list terrain**.
3. Le chercheur prépare des **scénarios** dans **Simulation** et les met côte à côte dans
   **Comparer des scénarios**.
4. Quand assez de mesures existent, le chercheur fait un **Calage** pour que le modèle colle
   au vrai bassin.
5. Le modèle calé sert ensuite à prévoir le cycle suivant.

**Règle d'or** : tant que le modèle n'est pas calé sur vos mesures, fiez-vous aux
**écarts entre scénarios**, pas aux valeurs absolues.

## 2. Les pages, une par une

### Simulation (menu Bassin)

- **À quoi ça sert** : simuler un cycle complet d'élevage avec les réglages de la barre
  latérale (durée, poissons, aliment, carbone, aération, pilote…).
- **Comment** : choisir un scénario, régler, cliquer **Lancer la simulation**, vérifier les
  prix dans la fenêtre qui s'ouvre, puis lire les onglets de résultats.
- **Où sont les résultats** : onglets Synthèse, Production, Oxygène, Eau & azote,
  Floc & solides, Actions, Audit, Terrain, Export. Chaque résultat est enregistré
  automatiquement.
- **Bon réflexe** : enregistrer le scénario modifié avant de le lancer (un scénario modifié
  mais non enregistré ne se lance pas), et ne changer qu'une chose à la fois.
- **Vos aliments** : dans la barre latérale, **Mes aliments** donne vos aliments (composition
  de l'étiquette du fournisseur, prix par kg). La liste **Programme** choisit quel
  aliment donner selon le poids des poissons : FAO, aliment du modèle ou un des vôtres.
- **Créer un programme d'aliments** : **Modifier ou créer**, changer les tranches, donner un
  nom, puis **Garder ce programme**. Un autre nom fait une copie. Un scénario enregistré garde
  ses propres tranches, même si le programme est changé ou supprimé ensuite.
- **Vos prix** : **Prix et monnaie** donne votre monnaie et vos prix (poisson, aliment,
  alevin, carbone, bicarbonate, sel, électricité, eau, charges fixes). Changer de monnaie ne
  convertit pas les prix. Décochez « Garder ces prix comme les miens » pour des **prix pour
  voir** : ils servent aux calculs mais ne sont pas gardés. Tant que vous n'avez pas saisi
  vos prix, ce sont des **prix d'exemple**.
- **Avant chaque calcul**, une fenêtre montre la monnaie, les prix et l'aliment de chaque
  tranche, avec leur origine (« les vôtres » ou « exemple ») : **Lancer avec ces prix** ou
  **Modifier**.
- **Calé ou non calé** : en haut de la page, **Jeu de paramètres calé** choisit une fiche de
  calage. Sans fiche, le bandeau **Non calé** rappelle de se fier aux écarts entre scénarios
  plutôt qu'aux valeurs ; avec une fiche, le bandeau **Calé** la nomme.
- **Avec ou sans pilote** : dans l'onglet Actions, **Calculer sans le pilote** relance le
  même scénario pilote coupé, pour voir ce que le pilote a apporté.

### Saisie terrain (menu Bassin)

- **À quoi ça sert** : noter ce qui a été mesuré et fait au bassin, jour par jour.
- **Comment** : choisir le bassin et le jour, remplir **seulement** ce qui a été mesuré. Une
  case vide n'est pas enregistrée ; ressaisir une valeur le même jour remplace l'ancienne.
  On peut aussi importer un fichier CSV ou Excel, ou des relevés de sonde.
- **Rappels du jour** : pour un bassin suivi avec l'app mobile, les urgences (en rouge) et
  les rappels (en bleu) du plan de ce jour s'affichent au-dessus des cases.
- **Bon réflexe** : noter l'aliment distribué **tous les jours** ; c'est la donnée la plus
  importante pour le calage.

### Résultats enregistrés (menu Bassin)

- **À quoi ça sert** : retrouver toutes les simulations déjà faites, même après avoir fermé
  l'application.
- **Comment** : cocher **une** ligne pour rouvrir un résultat, ou **2 à 4** lignes pour les
  comparer, sans recalcul.
- **Bassins de l'app** : un bassin créé dans l'app ou sur le site arrive ici tout seul quand son
  plan est calculé (auteur « App (bassin) »). Pour un bassin plus ancien, cliquer sur
  « Ajouter ces bassins ». On le compare aussi dans **Comparer des scénarios**.
- **Qui voit quoi** : chacun voit ses propres résultats et ceux des bassins de ses fermes ;
  l'administrateur les voit tous.
- **Colonne Modèle** : « actuel » si le résultat a été calculé avec le modèle d'aujourd'hui,
  « ancien » s'il date d'avant une mise à jour du modèle (relancez-le pour le comparer à un
  résultat récent).

### Journal économique (menu Bassin)

- **À quoi ça sert** : garder une trace de chaque calcul avec ses prix, sa monnaie, ses
  aliments et ses résultats économiques. Il ne s'efface pas depuis l'écran.

### Mesures (menu Bassin)

- **À quoi ça sert** : relire tout ce qui a été noté pour un bassin : fiche du bassin,
  chiffres clés, courbes avec seuils d'alerte, relevés sur 24 h, tableau, et données prêtes
  pour le calage.
- **Bon réflexe** : remplir une fois la **fiche du bassin** (date de mise en eau, volume,
  nombre de poissons). Sans la date, le calage est impossible.

### Check-list terrain (menu Bassin)

- **À quoi ça sert** : un aide-mémoire pour la tournée. On coche ce qu'on voit (mousse,
  odeur, branchies, refus d'aliment…) et les actions à faire s'affichent tout de suite.
- **Attention** : rien n'y est enregistré et elle n'est liée à aucun bassin. Pour garder
  une trace, notez dans Saisie terrain.

### Comparer des scénarios (menu Recherche)

- **À quoi ça sert** : mettre 2 à 4 scénarios côte à côte, à partir de leurs résultats
  enregistrés. Rien n'est recalculé, sauf si vous cliquez sur « Calculer ce qui manque »,
  et rien ne s'ajoute à vos résultats enregistrés.
- **Ce qu'on lit** : d'abord **les entrées qui changent** d'un scénario à l'autre, puis **les
  résultats**, puis les courbes superposées.
- **Variante** : un scénario dont on change une seule valeur, sans l'enregistrer.
- **Bon réflexe** : un seul changement par scénario, sinon les effets se mélangent.

### Croissance (menu Recherche, chercheur et administrateur)

- **À quoi ça sert** : voir et régler ce qui fait grossir le poisson, avec les études qui le
  justifient. On choisit un scénario ; chaque variable part de sa valeur conseillée.
- **La règle** : un curseur ne sort jamais de la plage publiée. Le bouton « Références » donne
  la plage, la raison de la valeur conseillée et les liens. Une variable sans plage publiée est
  listée en bas de page, sans curseur.
- **Température, densité et biologie du poisson** restent celles du scénario tant que vous
  n'allumez pas leur interrupteur.
- **Ensuite** : « Calculer et comparer au scénario », puis enregistrer sous un nouveau nom.
  Le scénario de départ n'est pas modifié.
- **Attention** : « conseillé » ne veut pas dire « poids maximum ». Plusieurs valeurs sont celles
  de l'app, dans la plage publiée, sans optimum publié ; la page le dit pour chacune.

### Sensibilité (menu Recherche)

- **À quoi ça sert** : savoir quels réglages pèsent le plus sur un résultat (poids final,
  marge…). Chaque réglage est mis au bas puis au haut de sa plage, les autres restant fixes.

### Optimisation (menu Recherche)

- **À quoi ça sert** : chercher la ration, l'oxygène visé et la MES cible qui donnent la
  meilleure marge sans dépasser les limites sanitaires.
- **Attention** : l'optimum est une **piste à tester**, pas une consigne, tant que le modèle
  n'est pas calé.

### Calage (menu Recherche)

- **À quoi ça sert** : ajuster quelques réglages mal connus pour que le modèle colle aux
  mesures d'un vrai bassin.
- **Comment** : choisir le bassin, le scénario de départ et les blocs, dans l'ordre :
  croissance (pesées), nitrification (TAN, NO2, NO3), solides (MES). Lancer, puis lire
  l'onglet Résultats.
- **Expérience jumelle** : un test de l'outil avec de fausses mesures, pour savoir si un
  protocole de mesures suffit avant de le faire sur le terrain. Le bassin jumeau est rangé
  dans votre ferme : un compte sans ferme ne peut pas lancer l'expérience.
- **Fiche de calage** : elle fige les valeurs trouvées. Elle ne devient « validée » qu'après
  avoir bien prévu un autre cycle sans être recalée.

### Calculs (menu Recherche)

- **À quoi ça sert** : suivre les calculs longs (calage, sensibilité, optimisation). Ils
  tournent en arrière-plan : on peut fermer la page pendant le calcul. « Voir le résultat »
  d'un plan ouvre Suivi des bassins sur le bassin de ce plan.

### Suivi des bassins (menu Fermes)

- **À quoi ça sert** : voir d'un coup d'œil l'état des bassins de vos fermes (tous pour
  l'administrateur). Rouge = une mesure
  récente dépasse un seuil d'alerte. Orange = saisie en retard, pesée ou aliment loin du
  plan.
- **Ouvrir les résultats complets** : dans le détail d'un bassin, montre tous les tableaux et
  courbes de son plan, comme pour un scénario.
- **Réponses de l'éleveur** : le badge « réponse(s) à lire » reste affiché tant que vous
  n'avez pas cliqué sur « Marquer les réponses comme lues » dans le détail du bassin.

### Catalogue (menu Documentation)

- **À quoi ça sert** : la liste de tous les paramètres du modèle, avec leur rôle, leur plage
  et leur effet mesuré. Pour les chercheurs.

### Administration (administrateur seulement)

- **Comptes et rôles** : créer les comptes, donner les rôles et choisir les **fermes de
  chaque compte**. L'administrateur voit tout. Un chercheur ou un opérateur ne voit que les
  bassins de ses fermes (Saisie terrain, Mesures, Calage, Suivi des bassins) et seulement son
  propre travail (résultats, calculs, fiches de calage). Un compte sans ferme ne voit aucun
  bassin. Un bassin créé dans Saisie terrain par un chercheur ou un opérateur est rangé dans
  sa ferme ; un nom déjà pris par une autre ferme est refusé. Les bassins saisis sans ferme
  (avant ce réglage) se rattachent en bas de la page. Sans connexion configurée (mode local,
  un seul poste), rien n'est cloisonné.
- **Journal d'activité** : qui a fait quoi et quand (connexions, simulations, calculs,
  suppressions).
- **Fermes et app mobile** : créer les fermes et enregistrer le Gmail des éleveurs,
  qui se connectent ensuite à l'app avec Google.
- **Maintenance** : sauvegardes et état de la base.
- **Stratégie nationale** (menu Administration, administrateur seul) : passe du bassin
  au pays. Pour atteindre les objectifs nationaux, la page calcule l'aliment, les usines d'aliment,
  les alevins, l'électricité, l'eau, la surface d'étangs, le volume de bassins et l'argent en jeu,
  pour chaque stratégie (part de chaque système). Onglets : tableau de bord, comparaison des
  stratégies, feuille de route, références. Dans **Modifier les données**, tout se change (chiffres
  nationaux, prix, stratégies, cycles, indices de conversion, références, étapes) et se recalcule
  aussitôt ; « Enregistrer » le garde pour la prochaine ouverture.
  L'onglet **Coûts détaillés** donne le coût complet d'un kg dans chaque système, poste par poste :
  aliment, électricité, eau, alevins (prix par système), autres intrants (mélasse, bicarbonate,
  chaux, fumier… et toute ligne ajoutée, avec sa quantité par kg d'aliment, par kg de poisson, par m³
  ou par ha), investissement remboursé avec intérêts, entretien et main-d'œuvre. Chaque valeur
  porte sa source et un statut : « source », « hypothèse » ou « à renseigner ». La liste complète
  est dans l'onglet Références. Tout est enregistré dans la base (table `strategie`).
  Points à connaître :
  - **Biofloc** : le résultat du scénario choisi est pris tel quel (aliment, survie, poids final,
    électricité, eau, mélasse, bicarbonate). La stratégie le multiplie seulement : la carte
    « Biofloc : fois le scénario » dit combien de fois. Par défaut, le simulateur n'ajoute de la
    mélasse que si le TAN dépasse 2 mg/L (le scénario par défaut n'en utilise pas) ; pour le
    mode continu, lancez un scénario avec ce mode et choisissez-le comme référence.
  - **RAS et étangs** : l'indice de conversion est celui que vous choisissez.
  - **Autres investissements** : serre, chauffage, terrain et toute ligne ajoutée, par système.
    Durée 0 = non amorti (terrain) : seuls les intérêts comptent.
  - Le coût d'un kg est la somme des postes, sans intérêts de fonds de roulement.
  - **Cycles par an** : limités à 365 / (durée du cycle + jours de vide entre deux cycles).
  - **Étangs** : la page compare l'investissement par kg de capacité au chiffre de Relizane
    (400 DA par kg/an) et signale un écart important.
  - **Trajectoire** : elle part de l'année du chiffre de production actuelle (2023 par défaut).
- **Comparer les systèmes d'élevage** : un résultat biofloc déjà calculé, mis à côté d'un RAS aéré,
  d'un RAS non aéré, d'un étang aéré et d'un étang ouvert non aéré. Chacun est rempli à **sa
  densité permise** (valeurs de la littérature). On ne compare que le rendement et les entrées :
  aliment, électricité, eau, par kg et pour produire autant que le biofloc. Pour l'aliment, vous
  **choisissez l'indice de conversion** parmi des études publiées (au moins 5 par système) ;
  chaque étude est présentée avec ses conditions et quand la choisir. L'électricité et l'eau
  viennent de formules publiées (fiches SRAC, FAO). Chaque valeur est donnée avec sa fourchette
  (bas à haut). Les autres hypothèses, avec leur source, se modifient dans la page. La conduite
  de chaque système est décrite en mots simples. On y arrive aussi par le bouton **Comparer avec
  RAS et étang** de la barre latérale, après une simulation. Ce n'est pas une simulation : c'est
  une aide à la décision.

## 3. Les actions du bassin

Une **action** est un apport ou une intervention ponctuelle sur le bassin. On les voit dans
l'onglet **Actions** d'une simulation : un résumé par type, un journal (une ligne par jour
ou toutes les lignes) et le détail d'une action choisie. La colonne **« décidé par »** dit
qui a pris la décision.

| Action | Ce que c'est | Pourquoi | Qui décide |
|---|---|---|---|
| Carbone | Mélasse, farine, son de blé ou de riz ajouté à l'eau | Nourrir les bactéries du floc, qui transforment l'ammoniac en floc | Le pilote (continu), une règle du scénario (une fois par jour, ou si le TAN dépasse un seuil), ou la ferme |
| Purge des boues | Retirer du floc en suspension | Les MES dépassent la cible : trop de floc gêne les branchies et consomme l'oxygène | Règle du scénario, ou la ferme |
| Curage du sédiment | Vider la boue tombée au fond | La boue dépasse le seuil : elle pourrit et peut produire du H2S. Le curage sort aussi de l'eau | Règle du scénario, ou la ferme |
| Échange d'eau | Remplacer une partie de l'eau | Le nitrate (NO3) dépasse le seuil | Règle du scénario, ou la ferme |
| Salage | Ajouter du sel | Le nitrite (NO2) monte : le chlorure protège les poissons | Règle du scénario, ou la ferme |
| Apport de phosphore | Ajouter du phosphore | Le phosphate (PO4) est trop bas pour les bactéries | Règle du scénario, ou la ferme |
| Bicarbonate | Ajouter du bicarbonate de soude | Le pH passe sous le pH visé (total du jour), ou l'alcalinité passe sous le minimum choisi | Règle du scénario, ou la ferme |
| Probiotique | Dose de probiotique | Programme du scénario, tous les X jours | Règle du scénario |
| Ensemencement en floc | Floc ajouté au départ | Les bactéries s'installent plus vite | Démarrage du cycle |
| Panne d'aération | Aération coupée ou réduite | Tester la résistance du bassin | Événement programmé (test) |

**Pourquoi beaucoup de lignes ?** En mode continu, le carbone est noté plusieurs fois par
jour. La présentation « Une ligne par jour » additionne ce qui s'est passé dans la journée.

## 4. Les décisions du pilote

Le **pilote** est un régulateur automatique, comme un éleveur attentif qui ajuste en
permanence. Ses décisions ne sont pas des actions ponctuelles : elles changent tout le
temps et se voient en **courbes** sous le journal, dans l'onglet Actions.

- **Ration** : la part de la table d'alimentation réellement donnée. Le pilote la baisse
  quand l'oxygène est bas, que l'ammoniac libre (NH3) est toxique, que le nitrite est haut
  ou que le floc est trop chargé. Il ne descend jamais sous la **ration plancher**.
- **Oxygène visé** : la teneur en oxygène que l'aération cherche à tenir.
- **Carbone autorisé** : la part du carbone continu permise. Elle baisse quand l'oxygène
  manque ou que les MES sont trop hautes.
- **FCR cible max** : au-delà, le diagnostic signale que l'aliment est mal valorisé.

Sans pilote, la ration suit la table et le carbone suit sa règle, sans tenir compte de
l'état de l'eau. Pour voir son effet, comparez le même scénario avec et sans pilote.

## 5. Bonnes pratiques de conduite (repères)

Les seuils d'alerte de l'application :

| Mesure | Repère | Que faire |
|---|---|---|
| Oxygène (O2) | pas sous 3 mg/L | Renforcer l'aération, réduire l'aliment |
| Nitrite (NO2) | pas au-dessus de 2 mg N/L | Réduire l'aliment, saler |
| Ammoniac libre (NH3) | pas au-dessus de 0,08 mg N/L | Couper la ration, ajouter du carbone, surveiller le pH |
| MES | viser 400 mg/L, pas au-dessus de 500 (branchies gênées) | Purger |
| Cône Imhoff | pas au-dessus de 50 mL/L | Purger |
| Alcalinité | pas sous 80 mg CaCO3/L | Ajouter du bicarbonate |
| Phosphate (PO4) | pas sous 0,05 mg P/L (ligne de la courbe « Phosphate et chlorures ») | Ajouter du phosphore |
| CO2 | pas au-dessus de 20 mg CO2/L, soit environ 5,5 g C/m³ (ligne de la courbe « CO₂ dissous », en g C/m³) | Renforcer l'aération ou le dégazage |

**Au quotidien**

1. Mesurer O2, température et pH chaque jour ; TAN et NO2 au moins 3 fois par semaine.
2. Noter l'aliment distribué chaque jour.
3. Peser un échantillon de poissons toutes les 2 semaines.
4. Mesurer les MES (ou le cône Imhoff) au moins une fois par semaine.
5. Noter toutes les interventions : carbone, purge, curage, eau changée, sel, bicarbonate.
6. Faire la tournée avec la Check-list terrain.

## 6. Bonnes pratiques avec l'application

1. **Une seule chose à la fois** : un scénario = un changement par rapport à la référence.
2. **Enregistrer** les scénarios avant de les lancer, avec un nom clair.
3. **Comparer** plutôt que lire un chiffre seul, tant que le modèle n'est pas calé.
4. **Noter tout** dans Saisie terrain, même ce qui semble sans importance : le calage rejoue
   ce qui est noté, et un jour non noté compte comme « rien fait ».
5. **Ne pas supprimer** de mesures sans raison : chaque suppression est notée au journal.
6. **Télécharger** les tableaux (CSV) pour les garder ou les partager.

## 7. Comment l'application utilise vos informations

À lire par tous ceux qui saisissent des données ou qui lisent un résultat.

### Trois sortes de chiffres

- **Ce que vous donnez** : volume, nombre de poissons, étiquette de l'aliment, prix. L'application
  refuse les valeurs impossibles, mais une erreur vraisemblable passe sans message et fausse
  le résultat.
- **Ce que vous mesurez** : pesées, aliment du jour, TAN, NO2, NO3, MES, notés dans Saisie
  terrain. Ils servent à **vérifier** et à **caler**. Une mesure notée ne change pas toute seule
  un scénario : il faut lancer un calage.
- **Ce que l'application suppose** : appétit, digestion du floc, vitesse des bactéries. Ce sont
  des valeurs de publications ou des hypothèses, pas des mesures de votre bassin.

### Ce que devient chaque information

| Information | D'où elle vient | Ce que l'application en fait |
|---|---|---|
| Étiquette de l'aliment | Vous, dans **Mes aliments** | Calcule l'énergie digestible si vous ne la donnez pas ; fixe la croissance possible et les rejets d'azote et de phosphore |
| Aliment par tranche de poids | Vous, dans **Programme** | Change d'aliment quand le poisson atteint le poids indiqué |
| Ration du jour | Table selon le poids, baissée par le pilote si l'eau est mauvaise | Dans un scénario, c'est elle qui limite le plus souvent ce que le poisson mange |
| Appétit (`a_F_petit`, `b_F_petit`, puis `a_F`, `b_F` au-dessus de 280 g) | Mesuré de 10,5 à 178 g (Nawwab 1987), supposé en dessous et au-delà | Maximum que le poisson peut manger ; il baisse si l'eau est froide, pauvre en oxygène ou chargée |
| Plafond du floc (`f_floc_diet_max`) | 24 % de la ration complète (azote 15 : 24 à 34 %) ; **à caler** | Limite le floc mangé, donc la nourriture gratuite |
| Digestion du floc (`f_prot_floc`, `ADC_P_H`, `ADC_E_H`, `ADC_DM_H`) | Supposée | Dit combien de protéine et d'énergie le poisson tire du floc mangé |
| Température du bassin | Vous, de 23 à 32 °C | Change la vitesse des bactéries, l'appétit, la digestion, l'entretien du poisson et l'oxygène dissous, à chaque pas du calcul |
| Entretien du poisson (`a_E`, `q10_maint`) | Publications (Schrama et al., 2018 ; Wageningen) | Énergie dépensée pour vivre, retirée avant la croissance ; plus forte en eau chaude |
| Fèces et aliment en DCO (`beta_COD_feces`, `beta_COD_feed`) | Supposés | Transforment les fèces et l'aliment perdu en matière à dégrader : floc, oxygène consommé |
| Pesées, aliment noté, TAN, NO2, NO3, MES | Vous, dans **Saisie terrain** | Pendant un calage : l'aliment et les actions notés sont rejoués jour par jour, puis les pesées et les analyses sont comparées au modèle |

### Le chemin du calcul pour la croissance

1. La ration est la quantité donnée. Le poisson mange au plus son appétit ; le reste va dans l'eau.
2. L'aliment mangé et le floc mangé apportent de l'énergie et de la protéine.
3. L'application retire l'entretien du poisson, puis calcule le gain de poids possible avec
   l'énergie, et celui possible avec la protéine.
4. Elle garde **le plus petit des deux**. Donner plus de protéine ne sert donc à rien si c'est
   l'énergie qui manque, et l'inverse.

### Que faire de chaque valeur supposée

| Valeur | Que faire |
|---|---|
| Énergie digestible de l'aliment | La **lire** sur la fiche du fournisseur, ou laisser l'application la calculer depuis l'étiquette |
| Appétit | Le **mesurer** par un petit essai, ou garder la valeur |
| Plafond du floc | Choix de l'administrateur, de 15 à 60 %. Le **caler** avec les pesées et l'aliment noté chaque jour (bloc Croissance) |
| Vitesse des bactéries | La **caler** avec TAN, NO2 et NO3 (bloc Nitrification) |
| Déchets lents | Les **caler** avec la MES pesée (bloc Solides) |
| Digestion du floc, DCO, algues, remise en suspension des boues | **Garder** la valeur |

- **Pourquoi ne pas tout caler** : avec des pesées seules, plusieurs mélanges de réglages donnent
  le même poids. Le calcul trouverait des chiffres, mais pas forcément les vrais.
- **Aliment mal noté, calage faux** : une erreur de 10 % sur l'aliment fausse le plafond du floc
  de 40 % de sa plage.
- **Après le calage** : figer les valeurs dans une fiche, puis la vérifier sur un **autre** cycle
  ou un autre bassin. Une fiche validée peut ensuite servir aux nouveaux plans d'une ferme.

### Quelle confiance donner au poids calculé

Sept essais publiés ont été recalculés avec l'aliment réellement donné par leurs auteurs.
L'écart moyen avec le poids mesuré est de **16 %** (mesuré le 2 janvier 2027). Les numéros d'articles sont ceux de
`REFERENTIEL_PARAMETRES.md`.

| Essai | Mesuré | Calculé | Écart |
|---|---|---|---|
| Article 1, biofloc | 314,8 g | 381,2 g | +21 % |
| Article 4, biofloc | 251,0 g | 294,2 g | +17 % |
| Article 11, biofloc | 252,9 g | 280,7 g | +11 % |
| Article 5, nurserie | 18,7 g | 24,1 g | +29 % |
| Article 2, biofloc | 33,4 g | 32,6 g | −2 % |
| Article 1, eau claire | 317,1 g | 315,0 g | −1 % |
| Article 2, eau claire | 63,4 g | 46,0 g | −28 % |

- En biofloc, le poids annoncé est **le plus souvent trop haut**. En eau claire, il est juste ou trop bas.
- Avant un calage sur votre bassin, comparez des scénarios entre eux ; ne promettez pas un poids.

## 8. Mots techniques

| Mot | Sens simple |
|---|---|
| Biofloc | Élevage où des bactéries en flocons (le floc) nettoient l'eau et servent de nourriture |
| Floc | Petits amas de bactéries et de matière organique en suspension dans l'eau |
| TAN | Azote ammoniacal total : l'ammoniac rejeté par les poissons |
| NH3 libre | La partie toxique de l'ammoniac ; elle augmente avec le pH et la température |
| NO2 (nitrite) | Produit de la transformation de l'ammoniac ; toxique en excès |
| NO3 (nitrate) | Produit final, peu toxique ; s'accumule et se retire par échange d'eau |
| Nitrification | Transformation par des bactéries de l'ammoniac en nitrite puis en nitrate |
| MES | Matières en suspension : la quantité de floc et de particules dans l'eau (mg/L) |
| Cône Imhoff | Cône gradué : volume de floc déposé en 15 à 20 minutes (mL/L) |
| Boue, sédiment | Matière tombée au fond du bassin |
| Purge | Retirer du floc en suspension |
| Curage | Vider la boue du fond |
| Alcalinité | Capacité de l'eau à garder un pH stable |
| C:N (ratio) | Quantité de carbone ajoutée pour chaque gramme d'azote à traiter |
| DCO | Demande chimique en oxygène : façon de mesurer la matière organique |
| MS | Matière sèche |
| FCR | Indice de conversion : kg d'aliment pour 1 kg de poisson produit (plus bas = mieux) |
| Ration, table d'alimentation | Quantité d'aliment par jour selon le poids des poissons |
| Pilote | Régulateur automatique de la ration, de l'oxygène visé et du carbone |
| Scénario | Ensemble de réglages enregistré sous un nom |
| Variante | Scénario dont on change une seule valeur, sans l'enregistrer |
| Calage | Ajuster le modèle pour qu'il colle aux mesures d'un vrai bassin |
| Expérience jumelle | Test du calage sur de fausses mesures fabriquées par le modèle |
| Fiche de calage | Valeurs calées figées, avec leur version et leur statut |
| RMSE | Erreur moyenne entre le modèle et les mesures (plus petit = mieux) |
| Probiotique | Bactéries utiles ajoutées à l'eau |
| kLa | Transfert d'oxygène : vitesse à laquelle l'oxygène entre dans l'eau |
| Rejeu | Le modèle refait exactement ce que la ferme a noté |
| RAS | Système en recirculation : l'eau passe par des filtres et un biofiltre, puis revient aux bassins |
| Étang aéré, étang ouvert | Étang en terre, avec ou sans aérateurs |
| Densité permise | Le poids de poisson qu'un système peut porter à la récolte (kg/m³ ou t/ha) |
