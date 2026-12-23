# App mobile BFTSim (Expo) : point d'ancrage

*État au 20 décembre 2026. À relire au début de la prochaine session sur l'app mobile.*

Ce document résume tout ce qui a été fait, décidé et proposé pour l'app Expo des éleveurs :
ce qui existe, pourquoi, ce qui n'est pas vérifié, les idées validées, et la suite.

---

## 0. Pour reprendre

1. Lire ce document, puis `app-mobile/README.md` (installation, Supabase, Google, EAS).
2. Vérifier l'état : `git log --oneline -10` (dernier commit de cette période : `3ef553e`).
3. Contrôles avant de dire « fini » :
   ```bash
   cd app-mobile && npx tsc --noEmit && EXPO_OFFLINE=1 npx expo lint
   ```
   et, côté serveur : `python -m pytest -q` (74 tests passaient, environ 3 min).
4. **Règle de publication** : ne rien pousser sur GitHub, ne créer aucun artefact et ne lancer
   aucun build de magasin sans une demande explicite de l'utilisateur.
5. Installer un module Expo : `EXPO_OFFLINE=1 npx expo install <module>` (api.expo.dev est
   bloqué dans l'environnement cloud).

---

## 1. Décisions prises (et pourquoi)

| Sujet | Décision | Raison |
|---|---|---|
| Type d'app | App **Expo** (SDK 58, expo-router, TypeScript), pas la PWA | App installable, notifications, position, appareil photo |
| Calcul | **Tout le calcul scientifique sur le serveur** ; l'app affiche et collecte | Le moteur Python est lourd ; une seule source de vérité |
| Design | Référentiel **« Marée »** (artefact « BFTSim » sur claude.ai) : Fraunces, DM Sans, DM Mono ; couleurs abysse, lagon, braise, floc, écume ; cartes « galet » | Choisi parmi plusieurs styles proposés |
| Connexion | **Google (Supabase) et code d'accès**, les deux | Le code reste pour les éleveurs sans compte Google |
| Répartition des données | **Supabase** : comptes, profils, fermes (position, adresse), photos. **Serveur BFTSim** : bassins, plans, mesures, messages | Supabase gère bien l'authentification et les fichiers ; le métier reste sur le serveur |
| Liaison compte et ferme | Un compte Google se relie **une fois** à sa ferme en saisissant le code d'accès du conseiller | Pas de création de ferme depuis l'app |
| Téléphone | Vérifié par **code SMS à 6 chiffres envoyé par Supabase** (`updateUser` puis `verifyOtp` de type `phone_change`) | Supabase impose 6 chiffres minimum ; une version à 4 chiffres avec serveur SMS maison a été écartée |
| Écriture du téléphone | L'app **ne peut pas** écrire `profils.telephone` : seul un déclencheur sur la confirmation Supabase le remplit | « Vérifié » doit vouloir dire vérifié |
| Position | **Détectée automatiquement** à l'ouverture de « Votre profil » et de « Profil », après demande d'autorisation ; jamais en continu ni en arrière-plan | Demande de l'utilisateur (bouton « Détecter » retiré) |
| Projet Supabase | Créé **par l'utilisateur, sur un autre compte** que celui du connecteur Supabase de Claude | Ne pas utiliser le connecteur Supabase pour ce projet : donner les étapes à faire soi-même |
| Ancienne PWA (`bftsim3/mobile/`, servie sous `/app`) — B10, 23/12/2026 | **Gardée, marquée « ancienne version »** (bandeau en haut) ; à retirer (dossier, montage `/app` dans `api.py`, mention du README racine) quand tous les éleveurs ont l'APK | Aucun APK n'est encore distribué : la retirer maintenant laisserait les éleveurs sans rien |
| Prettier (A06) — 23/12/2026 | **Reporté** | Le formatage sur tout le code donnerait un diff énorme sans gain ; ESLint (expo) et la largeur 160 suffisent pour l'instant. À faire en un seul commit isolé, plus tard |
| zod (E10) — 23/12/2026 | **Reporté, pas de nouvelle bibliothèque** | Les réponses sont typées depuis OpenAPI et contrôlées côté serveur par `tests/test_modeles_api.py` ; `versionApi.ts` refuse un serveur trop ancien. Une réponse mal formée tombe dans la limite d'erreur de l'écran (pas de plantage de l'app) |
| Langue — 23/12/2026 | **Français seulement**, aucune traduction | Demande de l'utilisateur |
| Bouton « Calculer » (accueil, écran 2) | **Décoratif** pour l'instant | Les calculateurs n'existent pas encore |

---

## 2. Ce qui est fait

### Commits (du plus ancien au plus récent)
- `254b3f0` App mobile Expo des éleveurs (style Marée) : bassins, jour, plan, courbes, mesures hors-ligne, messages du conseiller ; CORS facultatif côté API.
- `ae509e2` Connexion Google (Supabase), profil, ferme sur la carte et photos.
- `60b37fe` Logo vectoriel : icônes de l'app régénérées depuis le SVG.
- `0b5c067` Logo : viewBox rétabli ; bouclier vectoriel ajouté.
- `4ec8762` Écrans d'accueil (3 écrans) et nouvel écran de connexion.
- `f3ddc1a` « Votre profil » : téléphone vérifié par SMS et position.
- `3ef553e` Position détectée automatiquement, après demande d'autorisation.

### Écrans (`src/app/`)
| Fichier | Rôle |
|---|---|
| `bienvenue.tsx` | Accueil, montré une seule fois. Écran 1 : « Anticipez votre récolte » (photo, chiffres marqués « EXEMPLE »). Écran 2 : « Apprenez en pratiquant » (cône d'Imhoff, formule TSS). Écran 3 : « Zéro oubli » (bouclier, alerte ammoniac). Points animés, Passer, Suivant, Commencer. Mise en page compacte sous 760 px de haut |
| `connexion.tsx` | Logo, photo de la ferme, adresse du serveur (une ligne + « Modifier » si connue), « Se connecter avec Google », « OU », carte foncée « Code d'accès » repliable, pied « BFTSim Farm & Academy » |
| `completer.tsx` | « Votre profil » après la 1re connexion Google : nom, e-mail et photo repris de Google ; téléphone avec code à 6 chiffres (6 cases, remplissage par SMS, renvoi après 60 s) ; position automatique ; « Continuer » (téléphone vérifié) ou « Plus tard » |
| `lier.tsx` | Relier le compte Google à la ferme avec le code d'accès |
| `index.tsx` | Liste des bassins (état du plan) |
| `nouveau.tsx` | Créer un bassin (fiche) ; le serveur calcule le plan |
| `bassin/[id].tsx` | Onglets **Aujourd'hui** (urgences, messages, vigilance, consignes, valeurs prévues, mesures à saisir + remarque), **Plan**, **Courbes** (prévu contre mesuré) |
| `profil.tsx` | Photo (appareil ou galerie), nom, téléphone (vérifié ou à vérifier, « Changer »), position automatique, ferme sur la carte (repère déplaçable, adresse, « Ouvrir dans Google Maps »), photos de la ferme, déconnexion |

### Autres pièces
- `src/session.tsx` : session (code ou Google), file des saisies hors-ligne, indicateur « accueil vu ».
- `src/supabase.ts` : client Supabase, connexion Google (PKCE), profil, ferme, photos, téléphone (`numeroInternational`, `numeroLisible`, `demanderCodeTelephone`, `verifierCodeTelephone`).
- `src/position.ts` : `usePositionAuto` (autorisation, puis lecture unique, puis enregistrement), `adresseDe`.
- `src/ui/` : composants Marée, `marque.tsx` (logo, mot BFTSim, carte photo), `code.tsx` (cases du code SMS), `position.tsx` (carte d'état de la position), `carte.tsx` / `carte.web.tsx`.
- `assets/images/accueil/` : photos recadrées, faux texte flouté, compressées (environ 400 Ko au total). Ce sont des **images de synthèse** : ne jamais les présenter comme une vraie ferme.
- `assets/logo/` : logo et bouclier en SVG (avec viewBox).

### Serveur et Supabase
- `bftsim3/comptes.py` : vérifie le jeton Google auprès de Supabase (cache 5 min), table `comptes_ferme`, recopie la ferme et le membre dans Supabase (clé secrète).
- `bftsim3/api.py` : `POST /api/lier` ; accès par code ou par compte Google relié (403 « compte non relié à une ferme »).
- `supabase/migrations/20261219000000_profils_fermes.sql` :
  - tables `profils` (avec email, téléphone, téléphone vérifié le, position), `fermes`, `membres` ;
  - règles d'accès par ligne et par colonne ; espaces photos privés `avatars` et `fermes` ;
  - déclencheurs : profil créé à l'inscription, téléphone recopié à la confirmation.

  Testée sur un Postgres local jetable : droits, refus de l'écriture directe du téléphone, recopie après confirmation.

### Réglages (fichiers `.env`, jamais dans le dépôt)
- App (`app-mobile/.env`) : `EXPO_PUBLIC_SUPABASE_URL`, `EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY`, `GOOGLE_MAPS_API_KEY` ; facultatifs : `EXPO_PUBLIC_BFTSIM_SERVEUR`, `EXPO_PUBLIC_INDICATIF` (216 par défaut).
- Serveur (`.env` à la racine) : `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SECRET_KEY` (secrète, sur le serveur seulement), `BFTSIM_CORS`.

---

## 3. Configuration Supabase et Google (faite par l'utilisateur)

L'utilisateur a indiqué avoir suivi les étapes. **Rien n'a encore été vérifié de bout en bout.**
Rappel des étapes :
1. Projet `bftsim`, région Frankfurt ; appliquer le SQL de la migration dans le SQL Editor.
2. Google Cloud : écran de consentement (External, « Test users »), ID client OAuth « Web », URI de redirection `https://<projet>.supabase.co/auth/v1/callback` ; ID et secret collés dans Supabase → Google.
3. Redirect URLs Supabase : `bftsim://auth` et `exp://**`.
4. Phone : activé avec un fournisseur **Twilio rempli de valeurs bidon** (pas de compte Twilio) et un numéro de test `21620123456=123456`. Seuls les numéros de test marchent tant qu'il n'y a pas de vrai fournisseur.
5. Les `.env` de l'app et du serveur, puis l'essai : accueil, Google, « Votre profil », code 123456, Continuer, code d'accès de la ferme.

Secrets à **ne jamais** faire passer par le chat : mot de passe de la base, `sb_secret_…`, secret
Google. L'URL du projet et la clé publishable sont publiques.

---

## 4. Ce qui n'est pas vérifié (honnêtement)

- **Rien n'a tourné sur un vrai téléphone** : seulement des rendus web (Playwright, Pixel 7 et iPhone SE) avec Supabase simulé.
- **La connexion Google n'a jamais été essayée pour de vrai** (premier essai à faire avec le projet de l'utilisateur).
- **Aucun vrai SMS** : il faut un fournisseur (Twilio, Vonage, MessageBird) ou un relais vers un fournisseur tunisien (« hook d'envoi de SMS » Supabase, environ ½ jour).
- La proposition du numéro par le clavier ou par Google n'a pas été vérifiée sur un appareil.
- iPhone : la carte est Plans d'Apple, pas Google Maps. Web : la carte est en lecture seule. Expo Go : l'adresse de retour Google est fragile, une version de développement est plus fiable.
- Le bundle id `fr.bftsim.eleveur` est provisoire : il faut choisir le définitif avant tout build de magasin.

---

## 5. La journée de l'éleveur

### Aujourd'hui
Ouvrir l'app, puis un bassin, puis l'onglet « Aujourd'hui » : urgences, messages, vigilance, puis
« Ce qu'il faut faire » (aliment, nombre et heures des repas, mélasse, purge…), « Ce que le modèle
prévoit », « À mesurer et à noter » (seulement les mesures du jour), Enregistrer (marche hors-ligne).

### Manques relevés
1. Aucun rappel aux heures des repas et des mesures.
2. **On ne note pas ce qui a été réellement fait** (repas donné, quantité réelle, mélasse, aérateur) : c'est le plus gros trou pour la recherche.
3. Pas de mortalité ni d'observations rapides (couleur de l'eau, mousse, appétit, photo).
4. Rien sur l'O₂ et l'aération dans la journée (heures à risque, nuit).
5. Pas de vue « Ma journée » qui regroupe tous les bassins.

### Journée proposée (validée dans l'idée, à confirmer avec de vrais éleveurs)
| Moment | Dans l'app |
|---|---|
| 06:30 | Rappel « Mesures du matin » : O₂ et température ; alerte immédiate si l'O₂ est bas |
| 08:00, 12:00, 16:00 | Rappel de repas, puis Fait / Plus tard / Annuler, avec la quantité réelle |
| Journée | « Ma journée » : tous les bassins, fait et reste |
| Soir | Bilan : morts, couleur de l'eau, mousse, appétit, photo ; « Journée terminée » |
| Nuit | Conseil d'aération si le modèle prévoit une chute d'O₂ |

---

## 6. Ce que le serveur envoie, ou pas

**Envoyé** :
- par jour : consignes (aliment, repas, heures, carbone, purge, renouvellement, curage, sel, phosphore) ;
- valeurs prévues (poids, biomasse, survie, température, O₂ minimum du jour, pH, TAN, NO₂, NO₃, PO₄, alcalinité, MES, NH₃ libre) ;
- mesures à faire, alertes sur les mesures saisies, messages ;
- plan complet et courbes ;
- résumé : poids final, biomasse finale, survie, aliment total, FCR, marge.

**Calculé mais pas envoyé** :
- le détail heure par heure ;
- l'O₂ consommé, produit et apporté par l'aération ;
- les pics et creux avec leur heure ;
- **le « pourquoi » des actions** du pilote (par ex. purge parce que les MES vont dépasser un seuil).

**Calage** (ajouté le 20/12/2026) : un administrateur peut choisir, ferme par ferme, une fiche de
calage **validée** (page Fermes et app mobile). Elle est appliquée aux plans calculés ensuite, et
l'API renvoie `plan.fiche_calage` = `{nom, version}` ou `null` (non calé). L'app ne l'affiche pas
encore : idée, un badge « calé » / « non calé » sur l'écran du bassin.

**Pas fait** : le plan est **figé**. Un plan déjà prêt ne change pas quand on choisit une fiche, et il
ne se recale pas tout seul sur les vraies mesures du bassin.

Les alertes théoriques existent déjà en partie : le pilote du modèle réagit aux dangers prévus
en programmant des actions, qui sont dans les consignes. Les alertes sur les **vraies** mesures
restent indispensables.

---

## 7. Idées validées pour la suite (architecture)

### 7.1 Le plan complet envoyé une fois
- À la création du bassin, le serveur envoie **tout** le plan (avec un numéro de version).
- L'app le garde et construit chaque journée **sur le téléphone** : hors-ligne complet, un seul téléchargement.
- Écran **« Résultat prévu »** : poids final, biomasse, survie, FCR, aliment total, marge estimée, date de récolte, courbes ; avec la mention « estimation du modèle, à vérifier avec vos mesures ».
- Si le conseiller recalcule, l'app détecte la nouvelle version et la télécharge, en gardant les saisies.
- Ajouter au plan : l'O₂ heure par heure (au moins), les heures à risque, la date de récolte et le « pourquoi » des actions. Poids estimé : 100 à 300 Ko compressé pour 180 jours.
- Le jour du cycle est calculé sur le téléphone à partir de la mise en eau (attention au fuseau horaire).

### 7.2 Liste de tâches du jour, avec tout enregistré
- Sources : le plan (repas, mélasse, purge…), les mesures demandées, les alertes, le conseiller.
- Chaque tâche a trois boutons :
  - **Fait** : quantité pré-remplie et modifiable, heure réelle ;
  - **Plus tard** : +30 min, +1 h ou une heure choisie ; nouveau rappel ; compteur de reports ;
  - **Annuler** : motif en un toucher (poissons ne mangent pas, alerte O₂, produit manquant, autre) et une note.
- **Journal en ajout seul** : chaque toucher devient une ligne datée qu'on ne modifie jamais (une correction ajoute une ligne). Le journal marche hors-ligne et se synchronise ensuite.
- Résumé en haut : « 5/8 faites · 1 reportée · 1 annulée » ; les tâches oubliées passent « en retard », jamais effacées.

### 7.3 Alertes calculées sur le téléphone
Recopier en TypeScript les seuils d'alerte (O₂, NH₃, NO₂, MES, pH, alcalinité), testés contre
la version Python (`terrain.alertes`, `advisor.PilotConfig`), pour une réaction immédiate même hors-ligne.

---

## 8. Plan de travail proposé (rien n'est commencé)

| # | Tâche | Durée |
|---|---|---|
| 1 | Serveur : plan enrichi (le « pourquoi » des actions, dangers prévus par jour, O₂ heure par heure, version, date de récolte) | 1,5 j |
| 2 | Serveur : journal des tâches en ajout seul, réception hors-ligne, tests | 1,5 j |
| 3 | App : plan complet gardé sur le téléphone, journée construite localement, écran « Résultat prévu » | 2 j |
| 4 | App : liste de tâches Fait / Plus tard / Annuler, rappels (notifications locales), file hors-ligne | 2 j |
| 5 | App : alertes immédiates sur le téléphone, testées contre Python | 1 j |
| 6 | App : bilan du soir (mortalité, observations, photo) | 1 j |
| 7 | App : « Ma journée » qui regroupe tous les bassins | 1 j |

Ordre conseillé : 1 et 2 (serveur), puis 3, 4, 5, 6, 7.

### Autres idées en attente
- **Fenêtre « choisissez votre numéro »** (Android, Phone Number Hint) : environ 1 j, demande un module natif et une version de développement. Sur iPhone, seule la proposition du clavier existe.
- **Relais SMS** vers un fournisseur tunisien (hook d'envoi Supabase) : environ ½ j, quand le compte existe.
- **Calculateurs hors-ligne** (NH₃, sel, ration, carbone, TSS) : 2 à 3 j ; ils rendraient le bouton « Calculer » de l'accueil réel.
- **Langues** fr / ar / darja avec affichage de droite à gauche : 2 à 3 j, à faire tôt.
- **Socle technique** : TanStack Query, expo-sqlite pour la file hors-ligne, types générés depuis OpenAPI : 2 j.
- **Plan qui se recale sur les mesures** : 3 à 5 j, quand il y aura assez de vraies mesures.

---

## 9. Comparaison avec le PDF « Architecture de l'app mobile BFTSim »

- Le PDF décrit surtout un **jeu de formation** : parcours, missions de crise, bassin du jour, débrief contre un pilote fantôme, quiz terrain, calculateurs, « Mon projet ». Le carnet de bord n'y arrive qu'en **phase 2**.
- L'app construite correspond surtout au **carnet de bord (phase 2)**, plus Google, le profil et la carte, que le PDF ne prévoit pas (il prévoit une connexion par SMS ou e-mail).
- Conforme au PDF : Expo + TypeScript, expo-router, Supabase (comptes, fichiers), calcul côté serveur, saisie hors-ligne.
- Écarts : pas de Zustand ni de TanStack Query, AsyncStorage au lieu d'expo-sqlite, pas d'i18n ni d'arabe, pas de bassin dessiné, pas de missions, de débrief ni de calculateurs, types écrits à la main.
- Le jeu demande d'abord un **moteur pas à pas** côté serveur : `FarmSession` (avancer d'un jour, photographier, restaurer), mesures « achetées » avec erreur réaliste, pilote fantôme (à partir de `AdaptivePilot`), caisse journalière. C'est le plus gros chantier : 5 à 7 j, plus 3 j pour l'API des sessions, 5 à 7 j pour les écrans, et le contenu pédagogique à rédiger par l'utilisateur.

---

## 10. Questions ouvertes

1. La journée proposée (heures, nombre de repas, observations) correspond-elle aux vrais éleveurs ?
2. Par quoi commencer : plan enrichi et journal des tâches (section 8), ou autre chose ?
3. Ajouter la fenêtre « choisissez votre numéro » sur Android ?
4. Quel fournisseur pour les vrais SMS (Twilio ou un fournisseur tunisien) ?
5. Quel bundle id définitif à la place de `fr.bftsim.eleveur` ?
6. Ordre entre le carnet (phase 2, en cours) et le jeu de formation du PDF ?
