# Plan d'action : prix, monnaie, aliments par tranche et journal économique

Rédigé le 20/12/2026 à partir des décisions de l'utilisateur. Chaque étape sera marquée **fait**
dans ce document quand elle sera terminée et testée.

## Décisions prises

| Sujet | Décision |
|---|---|
| Monnaie | **Liste de choix** : dinar algérien (DZD), dinar tunisien (TND), euro (EUR), dollar (USD). |
| Prix pendant le cycle | **Un prix par intrant pour tout le cycle.** Si les prix changent, l'utilisateur relance le calcul avec ses nouveaux prix. |
| Journal | Un **journal de calcul économique** garde, pour chaque calcul, les prix utilisés et les résultats. |
| Prix d'exemple | On peut partir des prix d'exemple. **Avant chaque calcul, l'application montre les prix** et l'utilisateur les garde ou les change. |
| Aliments | **Un prix par aliment.** À chaque tranche de poids, l'utilisateur **garde l'aliment par défaut ou en choisit un autre**. |
| Fiche bassin | Préremplie avec les prix et la monnaie du responsable (point 5). |
| App mobile | Affiche la monnaie (point 6). |
| Tests et documentation | Pour chaque étape (point 7). |

## Ce que le code fait aujourd'hui (point de départ)

- « Mes prix » : 12 prix par compte, gardés d'un calcul à l'autre, **sans monnaie**. Les montants
  s'affichent sans unité, ou avec « u. éco. ».
- Un calcul lancé avec des prix modifiés **remplace** les prix gardés du compte.
- Le programme d'aliments par tranche de poids existe dans le moteur (`fish.feeds` : nom,
  protéine, énergie, phosphore, lipides, fibres, cendres, humidité, digestibilités, prix, poids de
  fin de tranche). Mais il ne se définit **que dans le fichier YAML** du scénario : l'écran ne le
  montre pas, un scénario enregistré ne peut pas le porter, et le prix « Aliment » de Mes prix est
  alors ignoré sans le dire.
- Les résultats enregistrés gardent leurs paramètres (donc leurs prix), mais aucun journal
  lisible des calculs économiques n'existe.

---

## Phase A : monnaie et prix gardés (≈ 1 jour) — **fait** (20/12/2026)

### A1. Case « Garder ces prix comme les miens » — **fait**
- Sous Mes prix, une case cochée par défaut.
- Décochée : le calcul utilise les prix affichés **sans** remplacer les prix gardés du compte (test
  « et si l'aliment montait ? »).
- *Fait quand* : un test vérifie que les prix gardés ne bougent pas quand la case est décochée.

### A2. Monnaie par compte — **fait**
- Liste de choix en tête de Mes prix : DZD, TND, EUR, USD. Gardée avec les prix du compte.
- La monnaie s'affiche partout où il y a un montant :
  - simulateur : marge, coût par kg, graphique des coûts par poste, onglet Synthèse, export CSV ;
  - Comparer, Optimisation, Résultats enregistrés ;
  - catalogue : remplacer les 5 « u. éco. ».
- **Pas de conversion entre monnaies** : l'application n'a pas de taux de change, et ne doit pas en
  inventer.
- **Changer de monnaie ne convertit pas les prix.** Un message le rappelle : « Les prix restent
  ceux saisis : vérifiez-les dans la nouvelle monnaie. »
- *Fait quand* : chaque montant affiché porte sa monnaie ; un test le vérifie sur la Synthèse et
  sur Comparer.

### A3. Monnaie enregistrée avec chaque résultat, contrôle dans Comparer — **fait**
- Chaque résultat enregistré garde sa monnaie. Les anciens résultats sont marqués « monnaie non
  précisée ».
- Comparer : si les résultats choisis n'ont pas tous la même monnaie, un avertissement s'affiche,
  et **aucun « meilleur » n'est désigné** sur la marge et les coûts. Les indicateurs techniques
  (poids, FCR, survie, O₂…) restent comparés.
- *Fait quand* : un test compare un résultat en DZD et un en EUR et vérifie l'avertissement.

### Trouvé et corrigé pendant la phase A
- **Plafonds des prix trop bas pour le dinar algérien** : le prix du poisson était limité à 50 par
  kg, alors qu'il se compte en centaines de DZD. Les plafonds conviennent maintenant aux 4
  monnaies (poisson jusqu'à 10 000 par kg, etc.), dans Mes prix comme dans la fiche du bassin.
- **Comparer, Sensibilité et Optimisation ignoraient Mes prix** : ils repartaient des prix
  d'exemple du scénario. Ils utilisent maintenant les prix et la monnaie du compte.
- Sans monnaie choisie, un avertissement le demande ; le calcul reste possible, les montants
  s'affichent alors sans unité (la vérification avant calcul de la phase C le rappellera).

## Phase B : un aliment et un prix par tranche de poids (≈ 2 jours) — **fait** (20/12/2026)

### B1. Catalogue d'aliments — **fait**
- **Aliments d'exemple** fournis par l'application : démarrage, croissance, finition, avec une
  composition type tilapia et un prix d'exemple. Ils sont marqués « exemple, à vérifier avec
  l'étiquette du fournisseur ».
- **Mes aliments** : chaque compte peut ajouter ses propres aliments (nom, protéine, lipides,
  fibres, cendres, humidité, énergie digestible si connue, phosphore, prix). Les digestibilités
  gardent les valeurs par défaut du modèle, sauf pour un chercheur, qui peut les changer.
- Contrôles à la saisie : pourcentages entre 0 et 100, total des composants ≤ 100 %.
- *Fait quand* : un compte crée un aliment, le retrouve à la session suivante, et ne voit pas
  ceux d'un autre compte.

### B2. Programme par tranche de poids à l'écran — **fait**
- Nouvelle section « Aliments » dans la barre latérale du simulateur, visible par tous les rôles.
- Un tableau, une ligne par tranche : « jusqu'à 30 g », « 30 à 200 g », « plus de 200 g »…
  - pour chaque tranche, **« aliment par défaut »** ou un autre aliment du catalogue ;
  - le prix de l'aliment choisi est rappelé, et modifiable.
- On peut ajouter ou retirer une tranche ; le dernier poids reste ouvert (« plus de … g »).
- Le programme est enregistré avec le scénario et avec chaque résultat. Cela demande d'ajouter le
  programme aux paramètres enregistrés : aujourd'hui seul le fichier YAML le porte.
- Avec une seule tranche, on retrouve exactement le calcul actuel (à vérifier par un test).
- *Fait quand* : un programme de 3 tranches saisi à l'écran donne le même résultat que le même
  programme écrit dans le fichier YAML.

### B3. Coûts par aliment — **fait**
- Le coût de l'aliment est détaillé par produit (déjà calculé par le moteur : kg distribués par
  aliment). Il apparaît dans le graphique des coûts et dans l'export CSV.
- Le prix « Aliment » unique de Mes prix devient le prix de l'aliment par défaut.

### Ce qui a été livré dans la phase B
- **Mes aliments** (bouton de la barre latérale, grande fenêtre) : un tableau par compte (nom,
  protéine, lipides, cendres, fibres, humidité, phosphore, énergie digestible, prix). Trois aliments
  d'exemple (démarrage 40 %, croissance 32 %, finition 28 %) tant que le compte n'a rien gardé.
  L'énergie digestible affichée est celle calculée depuis la composition ; elle n'est gardée que
  si l'utilisateur met celle de l'étiquette. Contrôles : nom obligatoire et unique, composants
  entre 0 et 100 %, total ≤ 100 %, énergie entre 5 et 25 MJ/kg, prix ≥ 0.
- **Tranches** (bouton, grande fenêtre) : une ligne par tranche, « jusqu'à … g » puis
  « fin du cycle » ; pour chacune « Aliment par défaut » ou un aliment de Mes aliments. La barre
  latérale résume le programme avec le prix de chaque aliment. Le programme est gardé par compte
  et enregistré avec chaque résultat (`params.aliments`).
- **Aliment par défaut** dans une tranche : protéine selon le poids comme avant, prix « Aliment »
  de Mes prix. Une seule tranche par défaut donne exactement le calcul d'avant (test).
- **Coûts** : un poste par aliment dans le graphique des coûts et dans le rapport ; colonne
  `aliment` dans l'export CSV ; Comparer, Sensibilité et Optimisation utilisent le programme et
  les aliments du compte.
- Tests : `tests/test_aliments.py` (contrôles, identité avec le fichier YAML, comptes séparés,
  écran, export).

### Reporté
- Digestibilités modifiables par le chercheur : elles gardent les valeurs du modèle (protéine
  0,88, lipides 0,90, glucides 0,73). À faire si un chercheur le demande.
- Le prix d'un aliment se change dans « Mes aliments », pas dans la fenêtre des tranches : un
  seul endroit, donc un seul prix par aliment.

## Phase C : vérification des prix avant chaque calcul (≈ ½ jour) — **fait** (20/12/2026)

- En cliquant « Lancer la simulation », une fenêtre récapitule avant le calcul :
  - la monnaie ;
  - chaque prix, avec la mention **« exemple »** pour ceux que le compte n'a jamais changés ;
  - le programme d'aliments : tranches, aliment choisi, prix.
- Deux boutons : **« Lancer avec ces prix »** et **« Modifier »**.
- Une case « Ne plus me demander pour ce scénario » évite la fenêtre à chaque calcul. Elle est
  ignorée tant qu'un prix d'exemple n'a pas été vérifié.
- Même récapitulatif dans les fermes, avant de demander le plan d'un bassin.
- *Fait quand* : un test vérifie qu'aucun calcul ne part sans passer par la fenêtre, et que
  « Modifier » ne lance rien.

### Ce qui a été livré dans la phase C
- « Lancer la simulation » et « Enregistrer et lancer » ouvrent la fenêtre **Vérifier les prix
  avant le calcul** : monnaie, les 12 prix avec leur origine (« exemple » ou « les vôtres »), et
  l'aliment de chaque tranche avec son prix. Un avertissement liste les prix d'exemple.
- **« Lancer avec ces prix »** lance le calcul et garde les prix vus (sauf si « Garder ces prix
  comme les miens » est décochée) : ils ne sont plus des prix d'exemple au calcul suivant.
  **« Modifier »** ferme la fenêtre sans rien calculer.
- **« Ne plus me demander pour ce scénario »** : grisée tant qu'il reste un prix d'exemple ;
  valable pour la session en cours.
- Fermes : « Relancer le calcul du plan » montre d'abord les prix de la fiche du bassin ; un
  prix resté égal à celui du modèle est signalé comme exemple. Le plan créé depuis l'app mobile
  part de la fiche que l'éleveur vient de remplir, prix compris (préremplissage : phase E).
- Tests : `tests/test_verification_prix.py`, `test_relance_du_plan_montre_les_prix`
  (`tests/test_ferme.py`) ; les tests d'écran passent par `tests/ui.py` (`lancer`).

## Phase D : journal de calcul économique (≈ ½ jour) — **fait** (20/12/2026)

- Chaque calcul ajoute une ligne au journal :
  - date et heure, compte, scénario ou bassin, durée du cycle ;
  - monnaie, tous les prix, programme d'aliments ;
  - résultats : coûts par poste, coût total, chiffre d'affaires, marge, coût par kg.
- Page « Journal économique » :
  - chacun voit ses calculs, l'administrateur voit tous les calculs ;
  - filtres par date, scénario, monnaie ;
  - export CSV.
- Le journal ne s'efface pas depuis l'écran. Il est compris dans les sauvegardes de nuit.
- *Fait quand* : deux calculs avec des prix différents donnent deux lignes qui montrent bien la
  différence de prix et de marge.

### Ce qui a été livré dans la phase D
- Table `journal_economique` dans la base (donc dans les sauvegardes) et module
  `bftsim3/journal_eco.py`. Une ligne par **simulation lancée** (après la fenêtre des prix ; un
  simple réaffichage n'ajoute rien) et par **plan de bassin calculé** (au nom du compte qui l'a
  demandé).
- Chaque ligne : date, compte, origine, scénario ou bassin, durée, monnaie, les 12 prix, les
  aliments par tranche avec leur prix, les coûts par poste (et par aliment), coût total, chiffre
  d'affaires, marge, coût par kg, biomasse.
- Page **Journal économique** (Bassin), pour tous les rôles : chacun voit ses calculs,
  l'administrateur ceux de tous les comptes. Filtres par période, scénario ou bassin, monnaie (et
  compte pour l'administrateur) ; avertissement si les monnaies sont mélangées ; export CSV avec
  une colonne par prix et par poste. Rien ne s'efface depuis l'écran.
- Pas dans le journal : Comparer, Sensibilité, Optimisation et Calage, qui font de nombreux
  calculs d'étude ; leurs résultats restent dans leurs pages.
- Tests : `tests/test_journal_eco.py` (deux prix, deux lignes, écart de marge égal à l'écart de
  chiffre d'affaires ; chacun ses calculs), `test_plan_calcule_entre_au_journal_economique`.

## Phase E : fiche bassin, app mobile, tests et documentation (≈ 1 jour) — **fait** (20/12/2026)

### E1 (point 5). Fiche bassin préremplie — **fait**
- La fiche d'un nouveau bassin reprend la monnaie, les prix et les aliments du responsable de la
  ferme. Il ne change que ce qui diffère pour ce bassin.
- Le plan figé du bassin garde sa monnaie et ses prix, même si le responsable change les siens
  ensuite.

### E2 (point 6). App mobile — **fait**
- La monnaie s'affiche avec la marge et les coûts du plan (« Marge 2 340 TND »).
- L'API envoie la monnaie avec le résumé du bassin.

### E3 (point 7). Tests et documentation — **fait**
- Tests de chaque phase (voir les critères « Fait quand »), et suite complète au vert.
- README, `CALCULS_ET_ANALYSES.md` et ce plan mis à jour.

### Ce qui a été livré dans la phase E
- Le **responsable d'une ferme** est le compte qui l'a créée. Le formulaire « nouveau bassin »
  de l'app mobile (`/api/fiche`) est prérempli avec sa monnaie et ses prix (« Mes prix ») ;
  l'éleveur ne change que ce qui diffère. Nouveau champ **Monnaie des prix** (« Non précisée »
  possible).
- À la création du bassin, le **programme d'aliments** du responsable (tranches et aliments
  utilisés, avec leurs prix) est copié dans la fiche. Le plan est calculé avec, puis figé :
  si le responsable change ensuite ses prix ou ses aliments, le plan déjà calculé ne bouge pas ;
  seuls les nouveaux bassins prennent les nouveaux prix.
- La monnaie est dans le résumé du plan et dans la réponse de l'API pour chaque bassin ; l'app
  mobile (web et Expo) l'affiche après la marge (« Marge … 2 340 DZD »). La fenêtre « Relancer le
  calcul du plan » du tableau de bord affiche la monnaie de la fiche.
- Tests : `test_fiche_preremplie_par_le_responsable_et_plan_fige` (`tests/test_ferme.py`) ;
  suite complète : 103 tests au vert, autotest du tableau de bord OK, app Expo compilée
  (`tsc --noEmit`).

## Bilan
Les cinq phases sont faites. Chaque compte a sa monnaie, ses prix et ses aliments ; chaque
calcul montre les prix avant de partir et laisse une ligne dans le journal économique ; les
bassins des fermes partent des prix de leur responsable et gardent ceux de leur plan.

---

## Calendrier

| Phase | Contenu | Durée | Cumul |
|---|---|---|---|
| A | Garder les prix, monnaie, Comparer | 1 j | 1 j |
| B | Catalogue d'aliments, programme par tranche, coûts par aliment | 2 j | 3 j |
| C | Vérification des prix avant calcul | ½ j | 3½ j |
| D | Journal économique | ½ j | 4 j |
| E | Fiche bassin, app mobile, tests, documentation | 1 j | 5 j |

**Total : environ 5 jours de travail.** Chaque phase est livrée testée, et peut être utilisée sans
attendre les suivantes.

## Points de vigilance

1. **Prix d'exemple** : ce ne sont pas des prix du marché algérien, tunisien ou européen. Ils sont
   là pour démarrer, et la vérification avant calcul (phase C) les signale tant qu'ils n'ont pas été
   changés.
2. **Aliments d'exemple** : composition type, pas celle d'un fournisseur réel. La composition de
   l'étiquette change le calcul de croissance, pas seulement le coût.
3. **Anciens résultats** : ils restent lisibles, marqués « monnaie non précisée ».
4. **Un seul prix par intrant pour tout le cycle** : c'est un choix assumé. Une variation de prix
   s'étudie en relançant le calcul, et le journal garde la trace des deux.
