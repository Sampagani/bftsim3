# bftsim3

Simulateur de bassin biofloc (BFT) pour le tilapia : chimie de l'eau, floc bactérien,
nitrification, croissance des poissons, pilote adaptatif, diagnostic et économie du cycle.

**Guide pour les centres de recherche :** ouvrir `guide/GUIDE_BFTSIM.html` dans un navigateur (un seul fichier, sans réseau). Après un changement des référentiels, le refaire avec `python guide/construire.py`.

## Installation

```bash
pip install -r requirements.txt
```

## Utilisation

Simulation en ligne de commande à partir d'un scénario YAML :

```bash
python -m bftsim3.app scenario_bftsim.yaml --pilot
```

Tableau de bord (depuis la racine du dépôt) :

```bash
streamlit run bftsim3/dashboard_advanced.py
```

Le tableau de bord cherche `scenario_bftsim.yaml` à la racine du dépôt puis dans `scenarios/`.

Le tableau de bord a deux pages (menu de gauche) :

- **Apport du carbone** (barre latérale, section du carbone) : continu réglé par le pilote, une fois par jour à l'heure choisie (méthode classique d'Avnimelech), ou seulement quand le TAN dépasse un seuil (2 mg N/L par défaut). Voir CALCULS_ET_ANALYSES.md et REFERENCES.md.
- **Scénario enregistré avant tout calcul** : des réglages modifiés ne se lancent pas tels quels. Le chercheur leur donne un nom et clique « Enregistrer et lancer » ; l'opérateur lance les scénarios enregistrés. Le curage du fond est actif par défaut (200 g MS/m², chaque jour), car la purge ne retire que les MES en suspension.
- **Simulation**, avec un onglet **Actions** : le journal daté de toutes les actions du run (carbone, purges, renouvellements, vidanges de boues, sel, phosphate, ensemencement, probiotique, pannes d'aération), un résumé par type, un filtre, l'export CSV et les décisions du pilote (ration, O₂ visé, carbone autorisé) dans le temps.
- **Catalogue** : tous les paramètres (défaut, plage, origine de la plage, rôle, effet mesuré, description, lu ou non par le modèle), les interrupteurs on/off et dispositifs activables par YAML, les types d'action, les entrées (état initial) et les sorties. Les plages « exploratoires » ne sont pas validées ; seules celles du tableau de bord et de l'étude de sensibilité ont été choisies ou testées.

Exporter le catalogue en CSV (un fichier par table, séparateur `;`) :

```bash
python -m bftsim3.catalogue catalogue_csv
```

## Comptes et rôles

Le menu de gauche dépend du rôle :

| Rôle | Pages | Réglages de simulation |
|---|---|---|
| Opérateur | Simulation, Saisie terrain, Mesures, Check-list terrain, Catalogue | durée, conduite et ses propres prix ; le reste vient du scénario choisi ; ne peut pas enregistrer de scénario ni supprimer de mesures |
| Chercheur | idem + Comparer, Croissance, Sensibilité, Optimisation, Calculs | tous les réglages ; enregistre des scénarios ; supprime des mesures |
| Administrateur | idem + pages Chercheur, Comptes et rôles, Journal d'activité, Fermes et app mobile, Maintenance ; voit et annule tous les calculs | tous |

Les comptes et le journal (connexions, simulations lancées, scénarios enregistrés, changements de comptes) sont dans un fichier SQLite : `data/bftsim.db`, ou le chemin de la variable `BFTSIM_DB`. Sauvegarder ce fichier suffit.

**Mode local** (par défaut) : sans connexion configurée, pas d'identification ; le rôle vient de `BFTSIM_ROLE_LOCAL` (`admin` par défaut) et un administrateur peut « voir comme » un autre rôle. Ce mode ne protège rien : ne l'exposez pas sur un réseau.

**Avec connexion** (Google ou Microsoft, via `st.login`) : copier `.streamlit/secrets.toml.exemple` en `.streamlit/secrets.toml` et le remplir. Chaque personne se connecte avec son compte ; seuls les comptes ajoutés dans « Comptes et rôles » ont accès. Le premier administrateur se déclare avec `BFTSIM_ADMINS=adresse@exemple.org` (plusieurs adresses séparées par des virgules).

## Suivi sur ferme et app mobile des éleveurs

But : vérifier le modèle sur de vrais bassins. L'éleveur décrit son bassin sur son téléphone ; le serveur calcule le **plan de référence** du cycle (simulation complète sur la durée choisie) ; chaque jour, l'éleveur lit ses consignes, mesure ce qui est demandé et note ce qu'il a réellement fait. Les mesures arrivent dans **Mesures** et dans **Calage**.

Sur un poste, une seule commande lance le tableau de bord (port 8501), l'API et l'app mobile (port 8000) et le travailleur de calculs :

```bash
python -m bftsim3.lancer
```

Le tableau de bord ne s'ouvre que sur ce poste : sans connexion réglée, il donne les droits d'administrateur. Pour l'ouvrir au réseau (réglez d'abord la connexion, voir plus haut), donner `BFTSIM_ADRESSE_TDB=0.0.0.0` avant la commande.

L'app mobile est à `http://<adresse du poste>:8000/`. Il faut **un seul travailleur de calculs par base** : sans `bftsim3.lancer`, c'est celui de Streamlit (démarré à l'ouverture d'une page du tableau de bord), ou `python -m bftsim3.jobs travailleur`, ou `BFTSIM_TRAVAILLEUR_API=1` sur l'API ; avec Docker, c'est le service `api`. Documentation de l'API : `/api/docs`.

1. **Administration → Fermes et app mobile** : créer la ferme, puis enregistrer le Gmail de chaque éleveur : il se connecte avec Google et sa ferme s'ouvre. Ancienne méthode : un code d'accès par personne, qui s'affiche une seule fois, avec un lien `…/#code=…` qui ouvre l'app et l'enregistre sur le téléphone. Un code donne accès à une seule ferme ; on peut le désactiver (téléphone perdu).
2. **Sur le téléphone** : « Nouveau bassin » → fiche (date du jour 0, durée, volume, profondeur, nombre et poids des poissons, température, ration, carbone, C:N, MES et O₂ visés, aération, prix, options). Le plan se calcule en arrière-plan (environ 30 s pour 180 jours).
3. **Le plan est figé** : la base refuse de le modifier ou de le supprimer une fois prêt. C'est la prévision du jour 0 à laquelle on compare les mesures. S'il échoue, on peut le relancer.
4. **Chaque jour**, onglet Aujourd'hui :
   - consignes : aliment (kg, nombre de repas, heures, kg par repas), carbone (kg et source), purge, renouvellement, curage, sel et phosphore quand le plan en prévoit ;
   - valeurs prévues : eau à 7 h ; oxygène = minimum du jour ;
   - prélèvements du protocole standard : chaque jour température, O₂, pH, aliment distribué, morts ; TAN et NO₂ les jours 0, 2 et 4 de chaque semaine ; NO₃ et PO₄ le jour 0 ; MES et Imhoff les jours 0 et 3 ; alcalinité les jours 0 et 3 ; pesée de 30 poissons ou plus tous les 14 jours.
5. **Les alertes sur mesure passent avant le plan** (O₂ bas, nitrite ou NH₃ haut, MES, alcalinité, pH) : l'app affiche l'action à faire, quoi que prévoie le plan.
6. Onglets **Plan** (prévision de fin de cycle, semaine par semaine) et **Courbes** (prévu contre mesuré, écart de la dernière mesure).

L'app est une PWA : elle s'installe depuis le navigateur (« Ajouter à l'écran d'accueil ») et s'ouvre sans réseau. Les saisies faites hors réseau attendent sur le téléphone et partent quand le réseau revient. Une installation par HTTPS est nécessaire pour l'installation sur l'écran d'accueil et le mode hors ligne, sauf sur `localhost`.

Une app native (Android, iPhone), construite avec Expo, est dans `app-mobile/` : mêmes écrans, même API, même code d'accès. Voir `app-mobile/README.md` pour l'essayer avec Expo Go et la construire pour les magasins.

### Suivi des bassins et messages à l'éleveur

Page **Fermes → Suivi des bassins** (chercheurs et administrateurs) : tous les bassins des fermes, du plus urgent au moins urgent.

| Niveau | Quand |
|---|---|
| Rouge « À traiter » | une mesure d'aujourd'hui ou d'hier dépasse un seuil d'alerte (O₂, nitrite, NH₃, MES, alcalinité, pH) |
| Orange « À surveiller » | plus de 2 jours sans saisie ; dernière pesée à plus de ±15 % du plan ; aliment noté à plus de ±20 % de la consigne 3 jours de suite (même sens) ; moins de 60 % des prélèvements demandés faits sur les 7 derniers jours (à partir du jour 3) ; plan en échec |
| Vert « Tout va bien » | cycle en cours, plan prêt, rien de ce qui précède |
| Gris | pas encore commencé, cycle terminé, pas de plan ou plan en calcul |

Les seuils sont des constantes en tête de `bftsim3/suivi.py`. « Ouvrir » affiche le détail du bassin : poids et O₂ prévus contre mesurés, les 10 dernières saisies et les messages.

**Messages** : depuis le détail, le conseiller écrit un message (2 000 caractères au plus). L'éleveur le voit en haut de son écran Aujourd'hui, sous les alertes, et répond « Lu » ou « Fait ✓ » avec un mot s'il veut. Les réponses non lues sont comptées sur la page de suivi et passent à lues quand on ouvre le bassin. Un message « fait » disparaît de l'app et reste dans l'historique. Pas de notification sur le téléphone : l'éleveur voit le message en ouvrant l'app.

## Mise en service (étape 6)

Installation sur un serveur avec Docker, connexion Google ou Microsoft, sauvegardes et mises à jour : voir **[MISE_EN_SERVICE.md](MISE_EN_SERVICE.md)**.

Inventaire de tous les calculs, entrées, sorties et analyses possibles, avec les précautions d'interprétation : voir **[CALCULS_ET_ANALYSES.md](CALCULS_ET_ANALYSES.md)**.

Treize scénarios d'exemple (opérateur, chercheur, administrateur), avec le quoi, le pourquoi et les résultats attendus : voir **[SCENARIOS_EXEMPLES.md](SCENARIOS_EXEMPLES.md)**. Installation : `python -m bftsim3.scenarios_exemples`.

Graphiques : une couleur fixe par grandeur, dégradé sous la courbe, tracé animé à l'ouverture.

- `Dockerfile`, `docker-compose.yml` (profil `https` avec Caddy et certificat automatique), `.env.exemple`, `deploy/` (Caddyfile, tâche cron de sauvegarde, service systemd pour une installation sans Docker).
- L'image refuse tout accès tant que la connexion n'est pas configurée (`BFTSIM_EXIGER_CONNEXION=1`).
- Page **Administration → Maintenance** : taille de la base, lignes par table, calculs, version du code et empreinte du modèle, sauvegarde à télécharger, contrôle d'intégrité, purge des vieux calculs, compactage.
- En ligne de commande : `python -m bftsim3.admin etat | sauvegarder <dossier> [--garder N] | verifier | purger --jours N | compacter | restaurer <archive> --oui`.
- Les scénarios enregistrés vont dans `BFTSIM_SCENARIOS` (par défaut `scenarios/`).

## Résultats enregistrés

Chaque simulation lancée depuis la page **Simulation** est enregistrée automatiquement avec **tous ses résultats** : séries temporelles, états, actions, bilans, économie et configuration. Une simulation identique (mêmes réglages, même version du modèle) n'est enregistrée qu'une fois. Une ligne sous le titre donne son numéro, avec un bouton **Renommer** (nom et note).

Page **Résultats enregistrés** (tous les rôles ; un opérateur ne voit que les siens) :

- tableau de tous les résultats : nom, date, auteur, durée, poids final, FCR, survie, marge, O₂ min, version du modèle ;
- **cocher un résultat** : il se rouvre tel quel, sans recalcul, avec tous les onglets de la page Simulation ;
- **cocher 2 à 4 résultats** : comparaison (indicateurs, écarts en %, meilleur par indicateur, courbes superposées, réglages qui diffèrent) ;
- renommer, annoter, supprimer (auteur ou administrateur).

Un bassin créé dans l'app ou sur le site y entre aussi, dès que son plan est calculé (auteur « App (bassin) ») ; un bassin plus ancien s'ajoute avec le bouton **Ajouter ces bassins**. Il est proposé dans **Comparer des scénarios**, seul ou comme base d'une variante, avec la durée, la précision et les prix de sa fiche.

Un résultat garde l'empreinte du modèle qui l'a calculé : après une mise à jour du modèle, il reste affiché tel qu'il a été calculé, avec la mention « ancien ». Place occupée : environ 2,5 Mo par simulation de 180 jours, dans la base (donc dans les sauvegardes).

## Comparer des scénarios

Page **Comparer des scénarios** (chercheur et administrateur) : jusqu'à 4 scénarios enregistrés ou **variantes** (un scénario dont on change une seule valeur sans l'enregistrer : ration, densité, O₂ visé, MES cible, température, C:N, protéines, plafond du floc, k_La, poids initial, volume).

- La comparaison lit les résultats enregistrés et ne recalcule rien. S'il en manque un, la page le dit ; il n'est calculé que sur demande.
- Durée et précision du solveur communes, au choix, pour comparer à conditions égales.
- Tableau de 20 indicateurs (poids, FCR distribué et ingéré, survie, marge, coût/kg, kWh/kg, O₂ min, NH₃ libre max, NO₂ max, NO₃ final, alcalinité min, intrants, eau), écart en % au premier scénario et scénario le meilleur par indicateur ; export CSV.
- Courbes superposées, en moyenne par jour (désactivable pour voir les minima de nuit).
- Liste des réglages qui diffèrent, pour vérifier que la comparaison ne mélange pas plusieurs effets.

Le modèle n'étant pas calé, lire les écarts entre scénarios plutôt que les valeurs absolues.

## Calculs longs : sensibilité et optimisation

Les études longues passent par une **file de calculs** (table `calculs` du fichier SQLite). Chaque calcul tourne dans un processus séparé : on peut fermer la page et revenir, et « Annuler » arrête vraiment le processus. Le tableau de bord démarre son propre travailleur (un calcul à la fois ; `BFTSIM_PARALLELES=2` pour deux). Pour un travailleur séparé, lancer le tableau de bord avec `BFTSIM_TRAVAILLEUR=0` et :

```bash
python -m bftsim3.jobs travailleur
```

N'utiliser qu'un seul des deux : au démarrage, un travailleur marque en échec les calculs restés « en cours » (serveur arrêté pendant un calcul).

- **Croissance** (chercheurs et administrateurs, calcul immédiat) : les variables du grossissement, à leur valeur conseillée et réglables seulement dans la plage publiée ; plages, raisons et sources dans `bftsim3/croissance.py`. Enregistre un nouveau scénario, ne modifie pas celui de départ.
- **Sensibilité** : chaque paramètre au bas puis au haut de sa plage, les autres au scénario (1 + 2 × n simulations). Par défaut les 13 paramètres de l'étude de sensibilité, avec ses plages ; on peut ajouter n'importe lequel des ~300 paramètres numériques du catalogue et modifier les bornes. Résultat : graphique « tornade » pour l'indicateur choisi, tableau, CSV. Les paramètres liés sont changés ensemble (ration du pilote et du poisson, O₂ visé du pilote et de l'aération, MES cible du pilote et de la purge).
- **Optimisation** : `optimize_management` (ration, O₂ visé, MES cible ; marge maximale sous limites O₂, NH₃ libre, nitrite, densité), depuis 1 à 4 points de départ. Résultat : réglages trouvés, scénario contre optimum (20 indicateurs), marge à chaque évaluation, avertissement si la recherche n'a pas convergé ; l'optimum peut être enregistré comme scénario. L'optimiseur tient compte désormais des options du scénario (précision, amplitude thermique, alevins, frais fixes).
- **Calculs** : progression en direct, durée, erreurs détaillées, annulation, lien vers le résultat.

**Attention, `fish.f_floc_diet_max = 0` signifie « pas de plafond » (floc illimité), pas « pas de floc ».** Le curseur affiche maintenant « sans plafond » à 0, et les plages d'étude commencent à 5 %.

## Calage sur les mesures (étape 5)

Page **Calage** (chercheurs et administrateurs), en calcul de fond comme la sensibilité.

- **Rejeu des actions notées** : le moteur rejoue ce que la ferme a réellement fait.
  - **Aliment** et **température** du jour (`ration_imposee_kg_j`, `temp_imposee_c`) : un jour non noté reprend la ration ou la température du modèle. L'aliment noté est distribué tel quel : ce que le poisson ne mange pas reste dans l'eau.
  - **Carbone, bicarbonate, purge des boues, renouvellement d'eau, sel, phosphore** (`carbone_impose_kg_j`, `bicarbonate_impose_kg_j`, `purge_imposee_m3_j`, `echange_impose_m3_j`, `sel_impose_kg_j`, `phosphore_impose_g_j`) : dès qu'un apport est noté **un seul jour**, l'action automatique du modèle correspondante est coupée pour tout le cycle, et un jour sans valeur compte comme « rien fait ». La quantité du jour est apportée d'un coup au début du jour. Un apport jamais noté reste décidé par le modèle ; la page Calage dit lesquels.
  - Le carbone est compté en kg du produit choisi dans le scénario (mélasse, farine…). La purge sort le floc concentré comme la purge automatique (`purge_c_conc`). Le curage du fond (m³ de boue) est rejoué aussi, à la concentration de boue du scénario (`sludge_conc_gMS_m3`).
- **Calage par blocs** (`bftsim3/calage.py`) : croissance (plafond du floc, sur les pesées ; `a_ED` n'est pas calé car les expériences jumelles le montrent non identifiable sur des pesées seules), puis nitrification (`mu_max_AOB`, `mu_max_NOB`, sur TAN, NO₂, NO₃), puis solides (`k_H_XF`, sur les MES). Plages du catalogue. Le bassin fournit la durée, le volume, le nombre de poissons et le poids de départ (pesée du jour 0). Résultat : paramètres calés (signalés s'ils touchent une borne), erreur avant et après pour chaque mesure, courbes modèle et mesures ; les valeurs peuvent être enregistrées comme scénario.
- Les données utilisées sont **copiées dans le calcul** avec une empreinte : un calage reste rejouable même si les mesures changent.
- **Expérience jumelle** : on cache des valeurs « vraies », le modèle fabrique les mesures d'un cycle (protocole allégé, standard ou intensif ; bruit d'appareil ; erreur possible sur l'aliment noté), puis on cale en partant du scénario. Les mesures fabriquées sont rangées sous un bassin `JUMEAU-…`. Cela teste l'outil et le protocole, **pas la justesse du modèle**.

### Fiches de calage

Onglet **Fiches** de la page Calage (`bftsim3/fiches.py`, tables `fiches_calage` et `fiches_validations`).

- Une fiche se crée depuis un résultat de calage (pas depuis une expérience jumelle). Elle fige les valeurs calées avec une copie des données, leur empreinte et l'empreinte du code du modèle. Elle n'est jamais modifiée : le même nom donne une nouvelle version.
- Statuts : **brouillon** → **validée** → **retirée**. « Validée » n'est possible qu'après une **validation réussie** : sur d'autres données (autre bassin ou autre cycle), sans recaler, la fiche doit faire au moins aussi bien que les paramètres par défaut sur les mesures calées, avec le modèle actuel. Une fiche retirée reste consultable.
- **Contrôle** : si le code du modèle change, la fiche est signalée « à recontrôler ». Le contrôle rejoue ses propres données ; il échoue si l'erreur se dégrade de plus de 10 %.
- **Export YAML** des seules valeurs calées, avec leur origine en commentaire.
- Page **Simulation** : choix du « jeu de paramètres calé » (les opérateurs ne voient que les fiches validées). Ses valeurs remplacent celles du scénario. Un bandeau dit « Non calé » sans fiche, ou rappelle la fiche, son statut et l'erreur du calage.

Un calage sur un seul jeu de données n'est pas une validation : il faut ensuite prédire un autre cycle sans recaler.

## Mesures de terrain

- **Saisie terrain** : formulaire du jour (eau, azote, floc, poissons, apports), utilisable sur téléphone. Une case vide n'est pas enregistrée ; ressaisir une grandeur le même jour remplace la valeur. Une valeur hors de la plage possible (ex. pH 74) est refusée. Les alertes reprennent les seuils du pilote (O₂ < 3, NO₂ > 2, NH₃ libre > 0,08 calculé depuis TAN, pH et température, alcalinité < 80 mg CaCO₃/L, MES > 500 (ou 1,2 × la cible du bassin si elle est plus haute, comme le pilote), Imhoff > 50).
- **Probiotique** : en simulation, une seule case « Probiotique entretenu » (effet maintenu tout le cycle, sans dose à saisir). Ses effets (digestion, stress, qualité de l'eau) se règlent dans la section « Probiotique » ; sources dans `REFERENCES.md`. Sur le terrain, le calendrier rappelle de donner le probiotique (réensemencer le floc) le jour 0 puis tous les 7 ou 15 jours (choix de la fiche du bassin), et passe en urgence si le floc s'effondre (Imhoff ou MES divisés par deux en une semaine). La quantité versée est notée pour le cahier d'élevage ; le modèle ne la rejoue pas.
- **Mes prix** (encadré de la barre latérale : monnaie et quatre prix principaux ; bouton « Prix et monnaie » pour tout voir et modifier dans une fenêtre) : chaque compte, opérateur compris, choisit sa monnaie (dinar algérien, dinar tunisien, euro, dollar ; sans conversion) et saisit ses propres prix (poisson, aliment, alevin, 4 sources de carbone, bicarbonate, sel, électricité, eau, charges fixes par jour). Ils sont gardés pour ses simulations suivantes, sauf si la case « Garder ces prix comme les miens » est décochée (test d'un prix « pour voir »). Simulation, Comparer, Sensibilité et Optimisation utilisent ces prix ; chaque montant affiche sa monnaie, et Comparer ne désigne pas de « meilleur » sur la marge et les coûts si les monnaies diffèrent. La fiche d'un nouveau bassin de ferme est préremplie avec la monnaie, les prix et le programme d'aliments du responsable de la ferme (le compte qui l'a créée) ; le plan du bassin les garde, même si le responsable change les siens ensuite. L'app mobile affiche la monnaie avec la marge. Un scénario qui définit un programme de plusieurs aliments garde le prix de chaque aliment écrit dans son fichier.
- **Mes aliments et tranches** : chaque compte décrit ses aliments (composition de l'étiquette et prix) et choisit, pour chaque tranche de poids, l'aliment par défaut du modèle ou un des siens. Par défaut, le programme suit les classes de poids de la FAO pour le tilapia du Nil : Alevin 40 % jusqu'à 10 g, Juvénile 35 % de 10 à 25 g, Grossissement 30 % de 25 à 100 g, Finition 28 % au-delà (composition type, au prix « Aliment » du compte ; voir REFERENCES.md). Chaque compte peut garder plusieurs programmes sous un nom et les choisir dans la liste « Programme » (Streamlit et site web). La barre latérale montre le programme en petit tableau. Le coût est détaillé par aliment (graphique des coûts, rapport, colonne `aliment` du CSV).
- **Mon eau** : chaque compte recopie l'analyse de son eau claire (puits, forage, réseau) dans l'unité du laboratoire : alcalinité (mg CaCO₃/L, °f, meq/L ou bicarbonate, au choix), pH, chlorure, salinité, ammonium, nitrite, nitrate, phosphate, sulfate. Conductivité, dureté, fer, calcium, magnésium, sodium et potassium sont gardés pour information : le modèle ne les utilise pas. Si tous les ions principaux sont saisis, l'app signale un bulletin déséquilibré (`REFERENCES.md` n° 34). Une valeur non mesurée garde celle du modèle ; une alcalinité vide est affichée « supposée, non mesurée » (100 mg CaCO₃/L, ou la valeur de la fiche du bassin). L'eau choisie est enregistrée avec le scénario ; elle remplace l'eau purgée, renouvelée, curée ou évaporée, et ses sels (salinité, chlorure, sulfate) sont dans le bassin dès le premier jour. Dans la fiche d'un nouveau bassin, « Analyse de l'eau claire » propose les analyses du responsable de la ferme ; le bassin en garde une copie.
- **Vérification des prix** : avant chaque calcul, une fenêtre montre la monnaie, les prix et l'aliment de chaque tranche, en signalant les prix d'exemple ; « Modifier » ne lance rien. Même vérification avant de relancer le plan d'un bassin de ferme.
- **Journal économique** : chaque simulation lancée et chaque plan de bassin calculé y laissent une ligne (monnaie, prix, aliments, coûts, marge). Chacun voit ses calculs, l'administrateur tous ; filtres et export CSV ; rien ne s'efface depuis l'écran.
- **Valeurs notées** : eau (température, O₂, pH, alcalinité, phosphate, **salinité**, **CO₂ dissous**), azote (TAN, NO₂, NO₃), floc (MES, Imhoff), poissons (pesée, morts, **comptage et biomasse à la récolte**), conduite (aliment, carbone, bicarbonate, purge, renouvellement, curage, sel, phosphore). Les apports de la conduite sont proposés chaque jour « si fait » dans la liste du jour (`ferme.prelevements`) ; ils ne comptent pas comme mesures manquantes.
- **Comparées au modèle** dans le calage (erreur avant / après) : salinité, CO₂ (calculé depuis ALK, DIC, température, salinité), effectif et biomasse à la récolte. Elles ne sont dans aucun bloc : elles contrôlent le modèle sans caler de paramètre.
- **Cône Imhoff → MES** : si un bassin a au moins 3 jours avec MES pesée et Imhoff le même jour, et que le rapport MES / Imhoff varie de moins de 35 %, les jours avec Imhoff seul reçoivent une MES estimée (rapport médian). Sinon l'Imhoff n'est pas utilisé, et la page Calage dit pourquoi.
- **Import CSV / Excel** : une ligne par jour et par bassin. Un modèle de fichier est téléchargeable dans la page ; les en-têtes usuels en français sont reconnus. Si une ligne est invalide, rien n'est importé.
- **Fichier de sonde** (onglet de Saisie terrain) : le fichier exporté par l'enregistreur (un relevé toutes les quelques minutes ; O₂ en mg/L ou % de saturation, température en °C ou °F, pH, salinité ; lignes d'informations en tête sautées). Valeur du jour écrite dans les mesures : O₂ = minimum du jour, température et pH = moyenne ; une valeur saisie à la main est gardée ; un jour couvert à moins de 50 % n'écrit pas de valeur du jour. Tous les relevés sont gardés (un réimport ne crée pas de doublon) et tracés sur 24 h dans la page Mesures, à côté d'une simulation enregistrée si on le veut.
- **Mesures** : fiche du bassin (date de mise en eau = jour 0), courbes, tableau, export CSV, et les observations converties dans les unités du modèle, prêtes pour `calibrate_v2` (`terrain.observations_calage(bassin)`).

Les mesures sont dans le même fichier SQLite que les comptes.

## Tests

```bash
python -m pytest -q tests
```

Les tests tournent aussi à chaque push (GitHub Actions, `.github/workflows/tests.yml`).

## Changement de modèle : énergie du gain fixe (6,5 kJ/g)

`fish.ed_inc_const` est passé à **6,5 kJ/g** par défaut (6,3 depuis le 1er janvier 2027, voir plus bas), au lieu de l'ancienne droite `a_ED + 2·b_ED·W` (aucune source retrouvée ; 10,6 kJ/g en fin de cycle, soit 69 % au-dessus du contrôle interne du modèle par la composition corporelle, 6,28 kJ/g). Plage proposée dans le tableau de bord (Expert) : 6,0 (Xie et al. 1997) à 6,8 kJ/g (Lupatsch et al. 2010). La position « ancienne droite » (`ed_inc_const: 0`) reste disponible.

Effet sur le scénario par défaut (180 j) : poids final 478 → 498 g, FCR 1,21 → 1,15, marge 1452 → 1773. Les chiffres de sensibilité du catalogue ont été remesurés. Un scénario YAML qui fixe `ed_inc_const: 0` garde l'ancien comportement. Avec cette valeur fixe, `a_ED` et `b_ED` n'agissent plus sur la croissance.

## Changement de modèle : entretien du poisson (70 kJ/kg⁰·⁸/j)

`fish.a_E` vaut désormais **0,28** au lieu de 0,20, soit 70 kJ/kg⁰·⁸ par jour au lieu de 50. Source : Schrama et al. 2018 (doi:10.1017/S0007114518000259), 8 essais de tilapia, 56 à 89, moyenne 71. Plage du catalogue : 0,22 à 0,35.

Effet : poids final plus bas, FCR plus haut, marge plus basse. Les scénarios déjà enregistrés sont signalés « modèle ancien » : les recalculer, et refaire les calages. Les chiffres du catalogue et de `SCENARIOS_EXEMPLES.md` ont été mesurés avant ce changement ; le scénario de référence de la page Stratégie a été refait, puis mis à jour le 29 décembre (430 g, 2 310 kg récoltés).

Contrôle sur les essais publiés (ancienne et nouvelle valeur côte à côte) : `python outils/controle_croissance.py`. Résultat :

| Essai | Mesuré | `a_E` 0,20 | `a_E` 0,28 |
|---|---|---|---|
| Article 1, biofloc | 314,8 g | 406,8 g (+29 %) | 363,0 g (+15 %) |
| Article 4, biofloc | 251,0 g | 340,0 g (+35 %) | 315,2 g (+26 %) |
| Article 11, biofloc | 252,9 g | 299,2 g (+18 %) | 263,2 g (+4 %) |
| Article 5, nurserie | 18,7 g | 24,4 g (+31 %) | 23,1 g (+23 %) |
| Article 2, biofloc | 33,4 g | 33,4 g (0 %) | 28,9 g (−13 %) |
| Article 1, eau claire | 317,1 g | 323,6 g (+2 %) | 294,2 g (−7 %) |
| Article 2, eau claire | 63,4 g | 47,5 g (−25 %) | 42,3 g (−33 %) |
| **Écart moyen** | | **20 %** | **17 %** |

Quatre essais s'améliorent, trois se dégradent : le biofloc reste surtout trop haut et l'eau claire trop basse. L'entretien n'explique donc qu'une partie de l'écart. Scénario par défaut (180 j) : poids final 498 → 433 g, FCR 1,17 → 1,26, marge 2102 → 1368.

## Changement de modèle : entretien du poisson selon la température

`fish.q10_maint` vaut désormais **1,8** au lieu de 1 : l'entretien suit la température du bassin. Sources : entretien plus élevé de 63 % à 32 °C qu'à 24 °C chez le tilapia du Nil, soit un Q10 de 1,84 (https://edepot.wur.nl/634101) ; oxygène au repos de 18 à 38 °C, Q10 de 1,79 (doi:10.1016/j.jtherbio.2022.103206). Résumés lus, pas les articles entiers. Plage du catalogue : 1,5 à 2,0.

| Température du bassin | 23 °C | 26 °C | 28 °C | 30 °C | 32 °C |
|---|---|---|---|---|---|
| Entretien (kJ/kg⁰·⁸/j) | 52 | 62 | 70 | 79 | 89 |

À 28 °C (température de référence, et celle du scénario par défaut), aucun résultat ne change. En eau plus froide le poisson grossit un peu plus qu'avant dans le calcul, en eau plus chaude un peu moins. Contrôle : `python outils/controle_croissance.py` (essais publiés, et scénario par défaut à 23, 28 et 32 °C).

Le tableau de tout ce qui suit la température est dans `REFERENTIEL_PARAMETRES.md`, partie 2.9.

## Changement de modèle : dix valeurs ramenées dans la plage publiée

Références : `REFERENCES.md` n° 30. Plusieurs ne sont connues que par un résumé.

| Paramètre | Avant | Maintenant |
|---|---|---|
| MES : cible de purge (et du pilote) | 550 | 400 mg/L |
| `fish.TSS_gill_crit`, gêne des branchies | 600 | 500 mg/L |
| `pilot.tss_gill_alert`, alerte du pilote | 700 | 500 mg/L |
| Alerte terrain et app mobile sur les MES | 550 | 500 mg/L |
| Calculatrice « MES et purge », cible | 550 | 400 mg/L |
| `bio.k_light_tss`, lumière arrêtée par les MES | 0,005 | 0,174 m²/g |
| `bio.K_CO2_ALG` | 0,5 | 0,03 g C/m³ |
| `bio.K_N_ALG` | 0,5 | 0,02 mg N/L |
| `fish.ADC_phos` | 0,75 | 0,45 |
| `fish.d_floc_um` | 400 | 74 µm |
| `fish.a_ES` et `fish.b_ES` | 124 et 0,2 | 40 et 0 |
| `fish.W_vis` | 100 | 25 g |

- **Scénarios enregistrés** : ils gardent leur MES cible (550, par exemple) et prennent les autres valeurs. Pour eux, le pilote n'agit qu'au-dessus de 1,2 × leur MES cible ; sinon il couperait la ration en continu.
- **Estomac (`fish.R_stom_max`)** : essayé à 0,02, puis remis à 0,06. Avec 0,02, l'essai publié en nurserie (0,66 g au départ) finit 53 % trop bas, au lieu de 21 % trop haut ; les six autres essais ne changent pas. La mesure publiée va de 10 à 200 g, pas en dessous.
- **Effet mesuré** (contrôle du 29 décembre 2026, estomac à 0,06) : écart moyen avec 7 essais publiés 18 %, comme avant ; scénario par défaut 433 → 430 g à 28 °C. Ces valeurs suivent les publications, elles ne rendent pas le poids plus précis.

## Changement de modèle : appétit en eau chaude

`fish.b_T_high` passe de 4 à **1**. L'app coupait trop l'appétit au-dessus de 28,5 °C, alors que les essais publiés donnent à 32 °C une croissance au moins égale à celle de 28 °C (`REFERENCES.md` n° 31).

| Température du bassin | 28,5 °C ou moins | 30 °C | 32 °C | 34 °C |
|---|---|---|---|---|
| Appétit avant | inchangé | 95 % | 69 % | 32 % |
| Appétit maintenant | inchangé | 99 % | 91 % | 75 % |

La valeur 1 est calée sur ces essais (poissons de moins de 140 g), elle n'est pas publiée.

Effet mesuré (`python outils/controle_croissance.py`, 29 décembre 2026), scénario par défaut : 257 → 312 g à 32 °C ; rien ne change à 23 °C (350 g) et à 28 °C (430 g).

**Reste à 32 °C** : 314 g contre 383 g à 28 °C (1er janvier 2027). D'après un calcul à la main, cet écart vient de l'entretien, plus fort de 27 % à 32 °C, alors que la ration de la table ne change pas avec la température. Aucun essai trouvé à 32 °C sur des poissons de plus de 140 g ; chez les petits, les essais ne montrent pas cette baisse. Au-dessus de 30 °C, le poids calculé est donc probablement trop bas : l'app affiche un avertissement (Simulation, page Croissance et plan de la ferme ; `REFERENCES.md` n° 33).

## Changement de modèle : eau claire

- **Carbone de l'eau neuve** : 12 g C par équivalent d'alcalinité (24 g C/m³ par défaut) au lieu de 5 (10 g C/m³). L'ancienne valeur donnait un pH voisin de 10,8, impossible pour une eau de puits. Avec un pH mesuré (« Mon eau »), le carbone vient de l'équation du pH.
- **`makeup` incomplet dans un YAML** : ce qui manque prend la valeur par défaut (alcalinité 2 éq/m³, O₂ 7 mg/L, nitrate 0,5 mg N/L) au lieu de zéro.
- **Alcalinité de départ donnée sans `water.co2`** : le carbone de départ suit l'alcalinité au lieu de rester à 48 g C/m³.
- **Évaporation** : sans eau d'appoint décrite dans `env.makeup_*`, elle est remplacée par la même eau neuve que les purges.
- **Azote dissous** : la courbe et la colonne du CSV ne comptent plus le diazote (N₂), un gaz inerte.
- **Marge** : le premier remplissage du bassin est payé (volume × prix de l'eau, poste à part). Il ne l'est pas pour un bassin de ferme qui démarre avec l'eau d'un bassin en marche.

Les résultats enregistrés avant ce changement sont marqués « ancien modèle ». L'effet sur le poids n'a pas encore été mesuré.

## Changement de modèle : nombre de repas selon le poids

`fish.meals_per_day` vaut désormais **0**, « selon le poids », au lieu de 3 repas à tous les poids. Source : FAO, table 26b (`REFERENCES.md` n° 49).

| Poids moyen | moins de 2 g | 2 à 30 g | 30 à 175 g | 175 g et plus |
|---|---|---|---|---|
| Repas par jour | 6 | 5 | 4 | 3 |

- **La ration du jour ne change pas** : elle est répartie en plus ou moins de repas. Le nombre est choisi une fois par jour, à 6 h.
- **Nombre fixe** : `meals_per_day` de 2 à 6, dans le YAML ou sur la page Croissance. Un scénario qui fixe déjà ce nombre le garde.
- **Plans de ferme** : le nombre de repas et leurs heures changent au fil du cycle, sauf si la fiche du bassin impose un nombre (« Repas par jour », 2 à 6). Les plans déjà calculés ne changent pas.
- **Premier repas à 7 h 30** avec 5 ou 6 repas (avant : 6 h avec 5), après les mesures de 7 h. Heures : choix du projet.

Effet mesuré le 1er janvier 2027, scénario par défaut à 28 °C : 374 g avec 3 repas, 383 g selon le poids.

## Changement de modèle : poisson à jeun

Un poisson sans aliment perd désormais `k_g` × entretien, soit 45 kJ/kg⁰·⁸ par jour à 28 °C en eau claire (49 s'il y a du floc à filtrer), au lieu de 83. Mesuré : 25 à 44 vers 28 °C (`REFERENCES.md` n° 50). Le diviseur 0,85, sans source, est retiré.

Effet attendu : environ moitié moins de poids perdu quand l'aliment est arrêté, ou quand il ne couvre pas l'entretien. L'effet de cette formule seule n'est pas mesuré. Dans l'essai à jeun de Nawwab 1987, la perte de l'app reste 3,5 fois trop forte (14,1 → 5,4 g ; mesuré 11,6 g).

## Changement de modèle : appétit, énergie et protéine du poisson

Appétit et énergie d'après Nawwab 1987 (`REFERENCES.md` n° 51) :

| Valeur | Avant | Maintenant |
|---|---|---|
| Appétit maximal sous 5 g | ancienne courbe | inchangé |
| Appétit maximal à 10,5 g (% du poids par jour) | 5,9 | 8,8 |
| Appétit maximal à 200 g | 2,3 | 2,4 |
| Énergie du gain `ed_inc_const` (kJ/g) | 6,5 | 6,3 |
| Protéine du poisson `PD_fish` | 0,149 | 0,15 |

Au-dessus d'environ 280 g, l'appétit ne change pas. Protéine : 15 % est la valeur conseillée en biofloc ; Nawwab donne plus (16,6 à 18,7 %). Effet attendu : faible, −0,7 % de gain par jour quand la protéine limite la croissance, jusqu'à +3,2 % quand c'est l'énergie. Mesuré à 28 °C : même poids avec les anciennes valeurs (383 g), mais écart moyen avec 7 essais publiés de 11 % au lieu de 15 %, surtout à cause de la nurserie. La courbe de Nawwab est limitée depuis aux poids qu'il a mesurés (à partir de 10,5 g, raccord dès 5 g) : aucun effet sur les essais, la nurserie reste à +31 %. Explication : référentiel, partie 2.11.

## Changement de modèle : floc mangé au maximum

`fish.f_floc_diet_max` passe de 0,40 à 0,18 (référentiel du projet : 0,15 à 0,21 ; `REFERENCES.md` n° 52). Écart moyen avec 7 essais publiés : 20 → 15 %. Scénario par défaut, aliment du modèle, 28 °C : 448 → 383 g. Le curseur du plafond du floc avance maintenant de 1 en 1 %. Un scénario enregistré avec 0,40 garde 0,40 ; un YAML qui ne donne pas cette valeur prend 0,18.

Chiffres remesurés depuis avec 0,24 : voir la partie suivante.

## Changement de modèle : protéine du floc (2 janvier 2027)

Les protéines du floc mangé sont limitées à 34 % de sa matière sèche (`fish.prot_floc_max`), le haut de la plage mesurée (22 à 34 %). Le plafond `fish.f_floc_diet_max` passe de 0,18 à 0,24. Sources : `REFERENCES.md` n° 54. Un scénario enregistré avec 0,18 garde 0,18. Scénario « Chercheur 7 » : FCR 1,173 → 1,150. Écart moyen avec les essais publiés : 15 → 16 %. Scénario par défaut : 403 g avec l'aliment du modèle (FCR 1,29), 356 g avec le programme FAO (FCR 1,36). La page Stratégie, le Catalogue et `SCENARIOS_EXEMPLES.md` sont remesurés, comme `CRIBLE_BIOFLOC.md`, `guide/` et `rapport/`.

## Ration et plafond du floc : qui règle quoi

| Réglage (page Simulation, « Conduite ») | Plage publiée | Qui le change |
|---|---|---|
| Ration (part de la table) | 0,75 à 1,00, soit 0 à 25 % d'aliment en moins | chercheur et administrateur |
| Floc mangé au maximum | 15 à 60 % de la ration (24 % par défaut) | chercheur et administrateur |
| Protéines du floc | 22 à 34 % de la matière sèche (34 % par défaut) | chercheur et administrateur |

Sources : `REFERENCES.md` n° 52 à 54. Un scénario enregistré hors de ces plages garde sa valeur tant que le curseur ne bouge pas.

## Changement de modèle : plafond du floc sur la ration complète

Le floc mangé au maximum était une part de l'aliment **donné** : réduire la ration réduisait aussi le floc permis. C'est maintenant une part de la ration **complète** de la table (`REFERENCES.md` n° 53). À ration 0,82, le plafond monte de 22 % ; à ration 1,00, rien ne change.

Conséquences : aux rations réduites, le poids calculé monte et l'indice baisse un peu. Le plafond ne baisse plus quand le pilote coupe l'aliment. Avec un aliment noté jour par jour (calage, ferme), il suit aussi la table, pas l'aliment noté : une fiche de calage du floc faite avant est à refaire. La page Stratégie et l'étude de sensibilité sont remesurées ; d'autres chiffres de ce fichier et du référentiel datent d'avant ce changement.

## Changements à connaître pour un scénario existant

- **Pression atmosphérique** : 101,325 kPa par défaut (niveau de la mer). Indiquer l'altitude du site
  avec `altitude_m` à la racine du YAML ; `altitude_m: 650` redonne l'ancien défaut (93,76 kPa).
- **Alcalinité de terrain** : la saisir dans `init` avec `water.alk_mg_caco3` (mg CaCO3/L) ou
  `water.alk_titree` (meq/L). `water.alk` reste l'alcalinité interne du modèle, qui inclut le phosphate.
- **Paramètres supprimés** : `theta_H`, `T_ref_H` et `TAN_seuil` n'avaient aucun effet ; un YAML qui
  les donne reçoit un avertissement « clé ignorée ».
- **Nouvel état XF** (fibre, état n° 40) : la vitesse d'hydrolyse `bio.k_H_XF` (5,2/j par défaut)
  est à caler sur des données de terrain.
- **Marge** : `net_margin` n'est une marge nette que si le prix des alevins et les frais fixes
  sont renseignés ; sinon le libellé affiché est « Marge sur coûts variables ».

Il n'est pas mis à jour automatiquement.
