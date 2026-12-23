# BFTSim mobile : ce que chaque écran doit afficher

Document pour le dessinateur. Il décrit, écran par écran, **ce qui doit apparaître et dans quel ordre**.
Le style proposé est décrit au §0.1 et rappelé par une ligne **Dessin** dans chaque section.

---

## 0. Règles générales (valables partout)

**Qui utilise l'app**
- Des éleveurs et des ouvriers de tilapia en biofloc, en Algérie et en Tunisie.
- Ils ont des téléphones Android modestes et un réseau qui coupe souvent.
- Ils lisent dehors, en plein soleil, souvent avec les mains mouillées.
- L'app est en **français simple seulement**.

**Format**
- Écran de référence : **360 × 800** (Android). Prévoir aussi un mode **clair** et un mode **sombre**.
- Prévoir un mode **« plein soleil »** : fond blanc, texte noir et traits plus épais.
- Zone à toucher d'au moins **48 × 48**. Gros boutons arrondis, pleine largeur pour l'action principale.
- Chiffres importants en **gros**, avec une police à chasse fixe (aujourd'hui DM Mono).
- **Jamais deux graphiques côte à côte** : toujours l'un sous l'autre.

**Couleurs de sens (à garder d'un écran à l'autre)**

| Sens | Usage | Aujourd'hui |
|---|---|---|
| Danger / urgence | à faire tout de suite, valeur dangereuse | rouge brique, texte blanc |
| Attention | à surveiller, retard, valeur limite | ambre clair, bordure ambre |
| Bien | valeur correcte, tâche faite | vert sombre, texte clair |
| Information | consigne, rappel, calcul | bleu-vert pâle |
| Action principale | bouton « Enregistrer », « Créer »… | orange (braise) |

**États à dessiner pour chaque écran qui lit des données**
1. Chargement (squelette ou roue).
2. Vide (illustration + phrase + bouton d'action).
3. Erreur (bandeau rouge « Chargement impossible » + « Réessayer »).
4. Hors ligne (bandeau discret « Données du téléphone, mises à jour il y a … »).

**Éléments communs**
- **Barre du haut** : flèche retour (rond) + titre en grand. À droite, parfois un ou deux boutons ronds.
- **Toast** : petit message en bas après une action (« Profil enregistré. »).
- **Bandeau d'envoi** : « 3 saisies en attente d'envoi » quand le réseau manque, il ouvre l'écran Données en attente.
- **Dialogue de confirmation** : titre, phrase, bouton « Annuler » et bouton de confirmation (rouge si l'action efface).

**Barre d'onglets en bas (4 onglets, selon le rôle)**

| Rôle | Onglets |
|---|---|
| Éleveur, technicien, connexion par code | Ma journée · Bassins · Outils · Profil |
| Chercheur | Projets · Données · Simulations · Profil |

- Pastille rouge sur « Ma journée » : nombre de bassins en retard (« 9+ » au-delà de 9).

### 0.1 Style proposé « Marée » (maquette du 23/12, à valider avant de l'appliquer)

**Ne change pas** : logo, nom « BFTSim Marée », bouclier, écrans d'accueil et leurs photos,
couleurs actuelles (abysse #0b2b2e, lagon #1f7a74, braise #c2410c, floc #d8c79a, algue #5c6b2a,
fond crème #f4efe3, cartes écume #fbf8f0), polices (Fraunces pour les titres, DM Sans pour le texte,
DM Mono pour les chiffres).

**Change** :
- **Cartes** très arrondies (rayon ≈ 22), ombre légère, fond écume sur fond crème.
- **Icônes partout** à côté des mots : soleil (moment de la journée), goutte (pH), thermomètre
  (température), fiole (TAN, ammoniac), poisson (aliment), bocal (mélasse, carbone), cône (MES),
  salière (sel), horloge (prévision de nuit), liste (saisie en retard), triangle (alerte).
- **Barre d'onglets** : icône + nom ; l'onglet actif a une pilule bleu-vert pâle derrière l'icône.
  Icônes : soleil (Ma journée), vagues (Bassins), calculatrice (Outils), personne (Profil) ;
  chercheur : dossier (Projets), tableau (Données), courbe (Simulations), personne (Profil).
- **Vague légère** (deux couches lagon transparentes) en bas des écrans principaux, au-dessus des onglets.
- **Bandeau vague** foncé (abysse) en haut du Profil, la photo ronde à cheval sur la vague.
- **Boutons ronds** (46) clairs pour retour, cloche et roue dentée ; pastille orange du nombre d'avis.
- **Pastilles d'état** : point + mot (● Urgence rouge pâle, ● Vigilance ambre pâle, ● Stable vert pâle).
- **Progrès** : barre arrondie lagon (tâches) ou braise (calcul), anneau circulaire pour le calcul du plan.
- **Photos des pages** : en dehors de l'accueil, la photo d'un bassin est **la dernière photo de son
  bilan du soir** ; sans photo, un dessin de poisson sur fond bleu-vert pâle.
- **Mode sombre** : fond #071e20, cartes #0f3236, les cartes rouges restent rouges, les cartes ambre
  deviennent sombres avec une bordure ambre.
- **Plein soleil** : même mise en page, sans vague ni ombre, fond blanc, traits épais.

Chaque section ci-dessous se termine par une ligne **Dessin** qui applique ce style à l'écran.

---

## 1. Entrée dans l'app

### 1.1 Bienvenue (3 pages qui défilent, vues une seule fois)
- Grande photo ou illustration d'un bassin de biofloc.
- Titre court et une phrase par page (le plan du jour, les mesures, le suivi).
- Sur une page : deux chiffres d'exemple en cartes (« BIOMASSE CIBLE », « FCR ESTIMÉ »).
- Points de pagination.
- Boutons « Passer » (discret, en haut), « Suivant », puis « Commencer » sur la dernière page.
- **Dessin** : inchangé (photos et textes actuels gardés).

### 1.2 Connexion
- Logo / nom de l'app.
- Bouton « Continuer avec Google ».
- Séparateur « ou ».
- Champ « Code d'accès » (format XXXXXX-XXXXXX-XXXXXX-XXXXXX, accepté avec ou sans tirets).
- Bouton « Se connecter avec le code ».
- Lien discret : adresse du serveur + « Modifier ».
- États : erreur « Connexion impossible » ; message « Vous avez été déconnecté ».
- **Dessin** : inchangé (photo de la ferme en haut, logo). Champ code en DM Mono, bouton Google blanc bordé, bouton code orange.

### 1.3 Relier votre ferme (après la 1re connexion Google)
- Phrase : entrez le code donné par votre conseiller.
- Champ « Code d'accès » + bouton « Relier ma ferme ».
- Lien « Je suis chercheur (sans ferme) ».
- Lien « Utiliser un autre compte ».
- **Dessin** : petite illustration du bouclier, carte écume avec le champ, bouton orange pleine largeur.

### 1.4 Compléter mon profil (après la 1re connexion Google)
- Section **Compte Google** : photo, nom, e-mail (lus de Google).
- Section **Téléphone** : choix du pays, numéro, « Recevoir le code par SMS », puis champ code à 6 chiffres + « Vérifier ».
- Section **Ma position** : lue automatiquement, adresse approchée.
- Boutons « Continuer » et « Plus tard ».
- **Dessin** : une carte par section avec icône en tête (personne, téléphone, épingle) ; pastille « vérifié » verte.

---

## 2. Onglet Ma journée (écran d'accueil de l'éleveur)

But : en un coup d'œil, savoir quoi faire aujourd'hui sur toute la ferme.

1. Titre « Ma journée » + date du jour.
2. **Urgences en tête** (cartes rouges), une par problème et par bassin : titre, consigne, bouton vers le bassin.
3. **Oxygène bas cette nuit** (carte ambre) : bassin, valeur prévue, heure.
4. **Saisies en retard** (carte ambre) : bassin + liste de ce qui manque.
5. **Barre de progression** : « 7 tâches sur 12 faites ».
6. **Tâches du jour rangées par moment** (Matin, Midi, Après-midi, Soir), puis par bassin :
   - chaque tâche : case à cocher, verbe + quantité (« Donner 1,7 kg d'aliment »), heure ;
   - tâche faite : cochée, grisée, avec le nom de qui l'a faite ;
   - bouton « Plus tard » sur un rappel.
7. Vide : « Aucune tâche aujourd'hui » + « Voir mes bassins ».

**Dessin** : titre en Fraunces + date en petit, cloche ronde à droite. Urgences en grandes cartes
rouges (triangle blanc, valeur en DM Mono, bouton translucide « Voir le bassin → »). Cartes ambre
avec icône horloge ou liste. Barre de progression lagon avec « 58 % » à droite. Chaque moment a son
icône (soleil levant, soleil, soleil bas, lune). Tâche = carte écume avec case carrée arrondie ;
faite = case lagon cochée, texte barré, carte pâlie. Vague en bas. Vide : dessin de poisson + vague.

---

## 3. Onglet Bassins

1. Titre « Bassins » + bouton « Nouveau bassin ».
2. Une carte par bassin :
   - nom du bassin, jour du cycle (« Jour 24 / 180 ») ;
   - état en pastille (Stable / Vigilance / Urgence) ;
   - deux ou trois chiffres clés (poids moyen, O₂ dernier, biomasse) ;
   - si le plan se calcule : petite barre de progression et « Calcul du plan 45 % ».
3. Bassins archivés repliés en bas.
4. Vide : illustration + « Aucun bassin pour l'instant » + « Créer mon premier bassin ».

**Dessin** : bouton « + Nouveau » orange en pilule à droite du titre. Carte bassin : vignette photo
(96 × 78, coins arrondis, dernière photo du bilan du soir, sinon poisson dessiné) à gauche ; nom en
Fraunces, « Jour 24 / 180 », pastille d'état ; en dessous trois chiffres en DM Mono avec leur libellé
(la valeur hors seuil en rouge). Bassin en calcul : barre braise + pourcentage. Archivés : carte repliée
avec chevron. Vide : grand poisson dessiné sur vague + bouton orange.

### 3.1 Nouveau bassin (formulaire en étapes)
- Indicateur d'étapes en haut (1 · 2 · 3 · 4 · 5).
- Une étape par groupe, champs avec unité à droite :
  1. **Bassin** : nom, date de mise en charge, durée du cycle, volume d'eau (m³), profondeur (m).
  2. **Poissons** : nombre de poissons, poids moyen au jour 0 (g).
  3. **Eau** : température moyenne attendue (°C).
  4. **Alimentation et floc** : ration (% de la table), source de carbone, rapport C:N, rappel probiotique (jours), MES visées, oxygène visé, capacité d'aération.
  5. **Prix** : monnaie, aliment, poisson, électricité, eau, alevin.
- Faute affichée en rouge sous le bon champ.
- Boutons « Précédent » / « Suivant », puis « Créer le bassin et calculer le plan ».
- **Dessin** : indicateur d'étapes en pastilles rondes reliées (faites en lagon, en cours en braise) ; une icône par étape (bassin, poisson, thermomètre, bocal, pièce) ; champs blancs arrondis, unité en gris à droite ; boutons Précédent (bordé) et Suivant (orange) côte à côte en bas.

### 3.2 Détail d'un bassin
En haut : nom du bassin, jour du cycle, pastille d'état. Menu ou boutons : Historique, Bilan du soir, Problème, Demander le recalage, Fin du cycle.

**Pendant le calcul du plan** (au lieu du contenu) :
- gros pourcentage (« 45 % ») ;
- étape en cours (« Simulation du jour 82 ») ;
- barre de progression ;
- phrase « Un message s'affiche quand le plan est prêt. »

**Plan en échec** : carte rouge + « Relancer le plan ».

**Dessin du calcul** : grand **anneau** lagon (≈ 230) avec « 45 % » au centre en DM Mono, titre
« Calcul du plan du cycle », « Simulation du jour 82 / 180 », puis carte bleu-vert pâle avec cloche :
« Vous pouvez fermer l'app. Une notification arrive quand le plan est prêt. » Vague en bas.

**Dessin du haut** : bouton rond retour, nom en Fraunces, jour en petit, pastille d'état pleine à droite.
Les trois onglets en **segments** : fond gris clair, onglet choisi en pilule abysse texte crème.

**Trois onglets** : Aujourd'hui · Plan · Courbes.

#### Onglet Aujourd'hui
1. Alertes du bassin (Urgence rouge, Vigilance ambre, Seuil dépassé, Rappel bleu).
2. **Ce qu'il faut faire** : consignes du jour (aliment par repas, carbone, purge, sel…).
3. **Ce que le modèle prévoit** : petits chiffres (O₂, TAN, poids, biomasse prévus).
4. **À mesurer et à noter** : champs groupés :
   - Eau : température, oxygène, pH, alcalinité, phosphate, salinité, CO₂ ;
   - Azote : TAN, nitrite, nitrate ;
   - Floc : MES, cône Imhoff ;
   - Poissons : poids moyen (pesée), poissons pesés, morts du jour ;
   - Conduite : aliment distribué, carbone ajouté, bicarbonate, purge, renouvellement d'eau, sel, phosphore.
   - Une valeur hors seuil apparaît en ambre ou en rouge à côté du champ.
5. Champ « Remarque » + bouton « Enregistrer ».

**Dessin** : en tête, carte « tableau de bord » : **jauge d'oxygène** en arc (valeur au centre en
DM Mono, « mg/L O₂ », trait du seuil, arc rouge / ambre / lagon selon l'état) et à droite trois lignes
icône + valeur (thermomètre °C, goutte pH, fiole TAN). Alertes en cartes pleines. « Ce qu'il faut faire » :
cartes bleu-vert pâle avec icône (poisson = aliment avec horaires, bocal = carbone, cône = purge,
salière = sel). « Ce que le modèle prévoit » : petites tuiles de chiffres sur deux colonnes.
« À mesurer » : un groupe repliable par thème avec son icône (goutte Eau, fiole Azote, cône Floc,
poisson Poissons, outil Conduite). Bouton orange « Saisir les mesures » / « Enregistrer » pleine largeur.

#### Onglet Plan
1. **Prévision de fin de cycle** : récolte (kg), survie (%), FCR, marge.
2. Bouton « Voir le résultat prévu ».
3. **Semaine par semaine** : tableau qui défile à l'horizontale. Colonnes : Sem. · Jours · Aliment kg · Carbone kg · Poids g · Biomasse kg. La semaine en cours est mise en avant.

**Dessin** : quatre tuiles de fin de cycle en 2 × 2 (icône + gros chiffre DM Mono + libellé) ; récolte
en tuile abysse texte crème, les autres écume. Tableau : lignes alternées crème / écume, semaine en
cours surlignée bleu-vert pâle avec un point braise.

#### Onglet Courbes
1. Choix de la grandeur (puces) : Poids, Aliment, O₂, TAN, Nitrite, Nitrate, MES, Alcalinité, pH, Temp.
2. Choix de la période : 7 jours · 30 jours · Tout le cycle.
3. Une courbe : ligne « prévu » + points « mesuré », seuils en bande colorée.

**Dessin** : puces de grandeur avec icône, défilant à l'horizontale ; période en segments (même
style que les onglets). Courbe dans une carte écume : ligne lagon « prévu », points abysse « mesuré »,
bande ambre pâle pour la zone limite, rouge pâle pour la zone dangereuse ; légende sous la courbe.

### 3.3 Résultat prévu
- **Prévision de fin de cycle** : récolte, survie, FCR, marge, en grosses cartes.
- **Hypothèses du plan** : liste (température, ration, prix…).
- **Dessin** : même tuiles 2 × 2 que l'onglet Plan ; hypothèses en liste à icônes dans une carte.

### 3.4 Bilan du soir
1. « Poissons morts aujourd'hui » (gros champ numérique).
2. **Comportement** (puces, plusieurs choix) : Calmes, Mangent bien, Mangent peu, Agités, En surface, Au fond.
3. **Couleur de l'eau** (pastilles de couleur + nom) : Marron, Verte, Claire, Laiteuse, Noire.
4. **Photo (facultative)** : « Prendre », « Galerie », aperçu, « Retirer la photo ».
5. Champ « Note ».
6. Bouton « Envoyer le bilan ».
- **Dessin** : morts du jour en très gros champ centré avec boutons − / +. Comportement en puces avec petite icône. Couleur de l'eau en ronds de couleur (48) avec le nom dessous, coché quand choisi. Photo : grand cadre pointillé arrondi avec appareil photo ; une fois prise, aperçu arrondi. Bouton orange pleine largeur.

### 3.5 Historique du bassin
1. Filtres : **Jour** (puces de dates) et **Type** (Tout, Tâches, Mesures, Bilans, Messages).
2. Résumé des 7 derniers jours.
3. Liste chronologique : heure, type (icône), contenu, nom de qui l'a fait.
4. Vide : « Rien à montrer ».
- **Dessin** : filtres en puces ; ligne du temps verticale à gauche (trait lagon), une pastille-icône par type (coche tâche, goutte mesure, lune bilan, bulle message), heure en DM Mono.

### 3.6 Données en attente
- Par bassin : saisies pas encore envoyées, dans l'ordre d'envoi.
- Les refusées : en rouge avec le motif, boutons « Corriger » et « Abandonner ».
- Heure du dernier envoi réussi, bouton d'envoi.
- Vide : « Rien en attente » + « Retour à ma journée ».
- **Dessin** : carte par bassin avec nuage barré en tête ; refusées en carte rouge pâle ; bouton orange « Envoyer maintenant ». Vide : nuage coché + vague.

---

## 4. Onglet Outils (calculatrices, marchent sans réseau)

### 4.1 Liste des outils
Une carte par outil (icône + titre + une phrase) : Ammoniac libre (NH₃) · Ration du jour · Carbone · Sel (NaCl) · MES et purge.
En dernier, une carte **Références** (icône livre) : « Explications et sources des outils », ouvre l'écran Références sur l'onglet Outils.

**Dessin** : « Marchent sans réseau. » en petit sous le titre. **Tuiles** sur deux colonnes (hauteur ≈ 118),
une couleur pâle par outil, grande icône en haut, nom en bas : Ammoniac (rouge pâle, fiole), Ration
(bleu-vert pâle, poisson), Carbone (orange pâle, bocal), Sel (vert olive pâle, salière), MES (sable, cône),
Références (tuile abysse, livre floc, texte crème). Vague en bas.

### 4.2 Écran d'une calculatrice (même modèle pour les 5)
Ordre :
1. (Carbone seulement) **Quatre boutons de source** en haut, deux par ligne, chacun de sa couleur : Mélasse, Farine de blé, Son de blé, Son de riz. Le bouton choisi est plein et coché.
2. **Fenêtre du résultat** : très gros chiffre + unité, une phrase courte, puis une à trois lignes de détail. Sa couleur dépend du résultat (rouge, ambre, vert ou bleu, voir §0).
   - Valeur impossible (ex. 90 °C) : fenêtre rouge « Température : entre 5 et 40 °C ».
   - Champs vides : fenêtre grise neutre « Remplissez … ».
3. (Sel, MES) **Choix du bassin** en puces, qui remplit le volume d'eau.
4. **Carte des champs** : libellé au-dessus, valeur, unité à droite.
5. (Ration) Puces « Repas par jour » : 2 · 3 · 4 · 5.
6. Bouton secondaire **« Effacer les valeurs »** avec icône poubelle.

**Dessin** : boutons de source en pilules bordées de leur couleur (choisi = plein + coche). Fenêtre du
résultat en grande carte arrondie (très gros chiffre DM Mono ≈ 52, unité à côté, phrase dessous), fond selon
le sens (abysse pour un résultat neutre, rouge, ambre, lagon). Champs dans une carte écume. « Effacer les
valeurs » en bouton bordé pleine largeur.

Champs de chaque outil :

| Outil | Champs | Résultat |
|---|---|---|
| Ammoniac libre | TAN mesuré, pH, Température | mg N/L de NH₃ ; lignes Seuil et Part libre |
| Ration du jour | Poissons dans le bassin, Poids moyen, Part de la table, Repas par jour | kg / jour ; horaires « 7 h · 11 h · 15 h · 19 h » ; par repas, biomasse, taux |
| Carbone | Source, Aliment donné aujourd'hui, Protéine de l'aliment, O₂ mesuré (facultatif) | kg ; « Mélasse, après le repas de midi. » |
| Sel | Volume d'eau, Nitrite mesuré, Salinité actuelle, Salinité visée (facultatif) | kg ; « Dissoudre dans un seau d'eau du bassin… » |
| MES et purge | Volume d'eau, Cône Imhoff, MES mesurées | purger ou non, m³ à retirer |

---

## 5. Onglet Profil (la personne seulement)

Barre du haut : titre « Profil » ; à droite deux boutons ronds :
- 🔔 **cloche** avec pastille du nombre d'avis importants, ouvre Notifications ;
- ⚙️ **roue dentée**, ouvre Réglages.

Contenu :
1. Carte centrée : **photo ronde** (ou initiale si pas de photo), nom complet, qualification, et pour un compte Google l'e-mail et le rôle en pastille. Boutons « Photo » et « Galerie », lien « Retirer la photo ».
2. **Mes informations** : Prénom, Nom, Date de naissance (JJ/MM/AAAA), Qualification (champ libre + puces : Éleveur, Ouvrier, Technicien, Ingénieur, Vétérinaire, Chercheur).
3. Bouton principal **« Enregistrer »**.

En plus, seulement pour un compte Google :
4. **Téléphone** : numéro, pastille « vérifié » ou « à vérifier », lien « Changer de numéro ».
5. **Mon rôle** : choix Éleveur / Technicien / Chercheur.
6. **Ma position** : adresse approchée.
7. **Ma ferme sur la carte** : carte avec épingle, « Adresse ou repère », latitude, longitude, « Enregistrer l'emplacement », « Ouvrir dans Google Maps ».
8. **Photos de la ferme** : grille de vignettes + « Photographier » / « Galerie ».

**Dessin** : **bandeau abysse** en haut terminé par une vague crème ; titre « Profil » crème ; cloche et roue
dentée en ronds translucides. Photo ronde (104) bordée crème, à cheval sur la vague. Nom en Fraunces, rôle
en pastille, liens « Photo » / « Galerie » en lagon. Champs dans une carte écume, bouton orange. Sections
Google en cartes avec icône en tête ; carte de la ferme aux coins arrondis ; photos en grille 3 colonnes.

### 5.1 Notifications (cloche)
- Liste de cartes colorées selon l'importance, chacune avec icône, titre, phrase et flèche vers le bassin :
  - rouge : urgence (« Bassin Nord : oxygène bas »), plan en échec ;
  - ambre : oxygène bas cette nuit, saisie en retard ;
  - bleu : plan en calcul (avec %), rappels (probiotique…).
- Bouton en bas « Régler les rappels ».
- Vide : « Rien à signaler ».
- **Dessin** : cartes pleines (rouge) ou pâles (ambre, bleu-vert) avec icône ronde à gauche, flèche à droite ; une ligne d'heure en petit. Vide : bouclier coché + « Rien à signaler ».

### 5.2 Réglages (roue dentée)
1. **Rappels** : « Rappels et notifications ».
2. **Recherche** : « Partage avec la recherche ».
3. **Affichage** : interrupteur « Mode plein soleil » + phrase d'explication ; « À propos, mes données ».
4. **Compte** : « Changer de code d'accès » (par code) ou « Se déconnecter » + « Supprimer mon compte » (Google, en rouge discret, avec dialogue de confirmation).
- **Dessin** : liste groupée façon réglages du téléphone : une carte écume par groupe, lignes avec icône ronde à gauche et chevron à droite ; interrupteur lagon pour le plein soleil ; « Supprimer mon compte » en texte rouge.

### 5.3 Rappels
1. Bandeau si les notifications sont bloquées : « Autoriser les rappels » / « Ouvrir les réglages du téléphone ».
2. **Quels rappels** : interrupteurs par type : Repas, Mesures du matin, Probiotique, Bilan du soir, Tâches reportées, Aération de nuit.
3. **À quelle heure** : heure pour chaque type.
4. **Nuit silencieuse** : « Pas de rappel la nuit », De … À …
5. **Aujourd'hui** : liste des rappels prévus, « Plus de rappel aujourd'hui ».
- **Dessin** : chaque type de rappel en ligne avec icône, interrupteur et heure en DM Mono dans une pilule ; nuit silencieuse avec icône lune.

### 5.4 Partage avec la recherche (éleveur)
1. **Rejoindre un projet** : champ « Code du projet » + « Rejoindre ».
2. **Mes projets** : carte par projet, accord en pastille, « Accepter le partage » / « Retirer mon accord » / « Quitter le projet ».
3. **Ce qui est partagé** (liste avec coches) et **Ce qui n'est jamais partagé** (liste avec croix : nom, téléphone, position exacte…).
4. **Qui a consulté mes données** : journal (date, projet, action).
- **Dessin** : champ code en DM Mono + bouton orange ; cartes projet avec pastille d'accord ; listes avec coches lagon et croix rouges.

### 5.5 À propos
- **Ce que fait l'app** : quelques phrases, limites du plan.
- **Vos données** : export.
- **Erreurs récentes** : liste + « Effacer la liste ».
- Version de l'app en bas.
- **Dessin** : logo en petit en haut, cartes simples, version en DM Mono discret.

---

## 6. Espace chercheur

### 6.1 Onglet Projets
- Titre + « Nouveau projet ».
- Carte par projet : titre, nombre de fermes, nombre d'accords.
- Vide : « Aucun projet pour l'instant ».
- **Dessin** : même barre d'onglets (dossier, tableau, courbe, personne) et même vague. Carte projet avec icône dossier, deux chiffres en DM Mono (fermes, accords).

### 6.2 Nouveau projet
- Champs « Titre » et « Objet (facultatif) », bouton « Créer le projet ».
- **Dessin** : une carte écume avec les deux champs, bouton orange pleine largeur.

### 6.3 Un projet
1. Code à donner aux éleveurs (gros, copiable) + « Envoyer le code ».
2. **Fermes** : alias seulement + accord (pastille).
3. **Chercheurs** : liste + champ « Ajouter un chercheur ».
4. **Essais** : liste + « Nouvel essai ».
5. **Journal des accès**.
6. **Fin du projet** : « Clore le projet » (dialogue).
- **Dessin** : code du projet en grande carte abysse, chiffres DM Mono crème, bouton « Copier ».

### 6.4 Nouvel essai
- Titre, traitement.
- **Bassins** : témoins et traités (cases à cocher, alias).
- **Grandeur suivie** (puces).
- **Fenêtre et mesures** : du jour … au jour …, mesures prévues.
- « Enregistrer l'essai ».
- **Dessin** : une carte par groupe avec icône en tête ; témoins et traités en deux listes l'une sous l'autre, cases lagon ; bouton orange.

### 6.5 Un essai
- Protocole (résumé).
- « Analyser l'essai ».
- **Analyse** : différence traité − témoin, intervalle de confiance à 95 %, en grande carte.
- **Moyenne par bassin** : liste.
- **Dessin** : analyse en grande carte (différence en gros DM Mono, intervalle en barre horizontale avec le zéro marqué).
- « Supprimer l'essai ».

### 6.6 Onglet Données
1. **Projet** : choix du projet + « Ouvrir les données ».
2. Résumé (nombre de fermes, bassins, mesures).
3. **Comparer une grandeur** : choix de la grandeur, puis une courbe par bassin, **empilées**, même échelle.
4. **Exporter** : « Exporter les données (CSV) », « Dictionnaire des variables (CSV) ».
- **Dessin** : résumé en trois tuiles chiffrées ; courbes **empilées** dans des cartes, jamais côte à côte.

### 6.7 Onglet Simulations
1. « Nouvelle simulation ».
2. **Mes simulations** : carte par simulation (nom, date, état ; barre de progression si en calcul).
3. « Voir la comparaison » quand deux sont choisies.
4. **Pour aller plus loin** : cartes « Stratégie : coûts par kilo selon le système » et « Références scientifiques du modèle ».
- **Dessin** : carte simulation avec pastille d'état et barre braise si en calcul ; « Pour aller plus loin » en tuiles comme dans Outils.

### 6.8 Nouvelle simulation
- **1. Scénario** : cartes de scénarios d'exemple.
- **2. Réglages** : durée, température, densité (boutons − / + à pas fixe).
- « Lancer le calcul ».
- **Dessin** : scénarios en cartes avec illustration ; réglages en gros chiffres DM Mono entre deux boutons ronds − / +.

### 6.9 Résultat d'une simulation
1. Progression du calcul (si en cours) + « Annuler le calcul ».
2. **Fin de cycle** : récolte, survie, FCR, marge en cartes.
3. **Au fil des jours** : choix de la grandeur, une courbe à la fois.
4. **Traçabilité** : empreinte du modèle, version, réglages.
5. « Exporter en CSV », « Comparer avec une autre », « Publications du modèle ».
- **Dessin** : progression en anneau comme le plan d'un bassin ; fin de cycle en tuiles 2 × 2 ; une courbe à la fois.

### 6.10 Comparaison
- Tableau A / B / écart pour chaque indicateur, le meilleur mis en avant.
- **Au fil des jours** : courbe A puis courbe B, l'une sous l'autre, même échelle.
- **Dessin** : colonnes A (lagon) et B (braise), le meilleur avec une coche.

### 6.11 Stratégie
- **Du moins cher au plus cher** : une carte par système d'élevage, coût par kilo en gros, chaque poste (aliment, énergie, alevins…) en barre horizontale de sa part du total.
- **Dessin** : coût par kilo en DM Mono très gros, barres arrondies d'une couleur par poste.

### 6.12 Références (ouvert depuis Outils pour l'éleveur, depuis Simulations pour le chercheur)
Deux onglets en haut : **Outils** · **Modèle**.
- **Outils** (marche sans réseau) : une carte par calculatrice, avec son titre, les explications en puces (seuils, conseils, exemple « 6 mg N/L de nitrite → 36 mg/L de chlorure »), puis un petit titre « Sources » et les sources en texte discret.
- **Modèle** : champ « Chercher », puis les publications groupées par section : titre, précision, ce qu'elle apporte (puces), pastille « À vérifier » si besoin, « Ouvrir la publication ».
- **Dessin** : onglets en segments ; une carte par outil avec la couleur et l'icône de sa tuile ; publications en cartes écume.

---

## 7. Ce qui n'est plus dans l'app (ne pas dessiner)
- Académie (missions, badges).
- Carte « ferme / connecté avec un code / Éleveur » et carte « Serveur » dans le Profil.
- Sources et commentaires **dans les écrans des calculatrices** (ils sont dans Références, onglet Outils).
- Toute traduction (arabe, darja) : français seulement.
- Repris de l'image d'inspiration mais **à ne pas dessiner** : menu à trois traits, « Calculateur FCR », « Guide techniques », « Paramètres » dans Outils, adresse du serveur affichée en grand.
