# BFTSim — app mobile (Expo)

> Où en est l'app, décisions, idées et suite : voir [`POINT_D_ANCRAGE.md`](POINT_D_ANCRAGE.md).

L'app des éleveurs, au style « Marée » du référentiel de design. Elle parle à l'API du
serveur BFTSim (`uvicorn bftsim3.api:app`) avec le code d'accès que vous créez pour chaque
personne de la ferme dans le tableau de bord.

Écrans :

- **Connexion** : adresse du serveur, puis compte **Google** ou code d'accès. Le code est
  gardé dans le coffre sécurisé du téléphone.
- **Relier votre ferme** : après la première connexion Google, l'éleveur saisit une seule
  fois le code d'accès de sa ferme ; ensuite Google suffit.
- **Profil et ferme** (connexion Google) : nom, téléphone, photo de profil, position détectée
  à la demande, emplacement de la ferme sur la carte (Google Maps sur Android), adresse,
  photos de la ferme. Tout est gardé dans Supabase.
- **Bassins** : la liste des bassins de la ferme et l'état de leur plan.
- **Nouveau bassin** : la fiche du bassin, construite à partir de `/api/fiche`.
- **Bassin**, en trois onglets :
  - *Aujourd'hui* : ce qu'il faut faire, ce que le modèle prévoit, les alertes, les messages
    du conseiller et la saisie des mesures du jour ;
  - *Plan* : la prévision de fin de cycle et le tableau semaine par semaine ;
  - *Courbes* : le prévu comparé au mesuré, grandeur par grandeur.

Hors réseau, l'app affiche la dernière version connue de chaque écran. Les mesures saisies
sont mises en attente et partent toutes seules au retour du réseau.

## Essayer sur un téléphone (Expo Go)

1. Installer Node.js 20 ou plus récent sur le PC.
2. Dans ce dossier, lancer :

   ```bash
   npm install
   ```

   ```bash
   npx expo start
   ```

3. Installer **Expo Go** sur le téléphone, puis scanner le QR code affiché. Le téléphone et
   le PC doivent être sur le même Wi-Fi.
4. Dans l'app, entrer l'adresse du serveur et un code d'accès.

Le téléphone doit pouvoir joindre le serveur :

- sur le même Wi-Fi : `http://192.168.x.x:8000` (l'adresse du PC) ;
- depuis la ferme : une adresse **https** publique (voir `MISE_EN_SERVICE.md`). Si
  l'adresse est saisie sans `http`, l'app ajoute `https://`.

## Essayer dans un navigateur

```bash
npx expo start --web
```

Le navigateur bloque les appels vers une autre adresse : lancer l'API avec
`BFTSIM_CORS=http://localhost:8081`.

## Connexion Google, profil et carte (Supabase)

Répartition : Supabase garde les comptes, les profils, les fermes (position, adresse) et les
photos ; le serveur BFTSim garde les bassins, les plans et les mesures. Le serveur vérifie le
jeton Google auprès de Supabase.

1. **Projet Supabase** : créer un projet, puis appliquer le schéma
   `supabase/migrations/20261219000000_profils_fermes.sql` (éditeur SQL du tableau de bord
   Supabase, ou `npx supabase db push`). Il crée les tables `profils`, `fermes`, `membres`,
   les espaces photos privés `avatars` et `fermes`, et les règles d'accès (chacun ne voit que
   son profil et sa ferme).
2. **Google** : dans Google Cloud, créer un identifiant OAuth « Application Web » ; y mettre
   comme adresse de redirection celle que Supabase indique dans Authentication → Sign In /
   Providers → Google. Coller l'identifiant et le secret dans Supabase, et activer Google.
3. **Adresses de retour** : Supabase → Authentication → URL Configuration → Redirect URLs :
   ajouter `bftsim://auth` (app installée) et, pour Expo Go, `exp://**`.
4. **App** : copier `.env.example` en `.env` et remplir l'adresse et la clé **publique** du
   projet, et la clé Google Maps.
5. **Téléphone vérifié par SMS** : Supabase → Authentication → Sign In / Providers → Phone :
   activer, choisir un fournisseur de SMS (Twilio, MessageBird, Vonage ou Textlocal : compte
   **payant** à ouvrir, quelques centimes par SMS) et coller ses identifiants. Laisser
   « Confirm phone » activé. Supabase envoie alors un code à 6 chiffres (6 au minimum : on ne
   peut pas descendre à 4) et, une fois le code vérifié, le numéro est recopié dans le profil.
   Pour essayer sans payer de SMS : « Test phone numbers » dans ce même écran (un numéro et
   son code fixe, sans envoi réel). Sans fournisseur, l'écran « Votre profil » affiche que
   l'envoi de SMS n'est pas réglé, et l'éleveur peut passer avec « Plus tard ».
6. **Serveur** : régler `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` et
   `SUPABASE_SECRET_KEY` (voir `MISE_EN_SERVICE.md`). La clé secrète reste sur le serveur :
   jamais dans l'app, jamais dans le dépôt.

Sans réglage Supabase, l'app se comporte comme avant (code d'accès seulement).

Ce qui est recueilli à la première connexion Google (écran « Votre profil ») :

- du compte Google : nom, adresse e-mail et photo (Google ne donne pas le numéro de
  téléphone) ;
- le **téléphone**, vérifié par le code SMS ; l'app ne peut pas l'écrire elle-même, seul un
  code vérifié par Supabase le remplit ;
- la **position** du téléphone, lue une fois quand l'éleveur touche le bouton (jamais en
  continu ni en arrière-plan).

Limites à connaître :

- La connexion Google s'essaie dans Expo Go, mais l'adresse de retour d'Expo Go change
  selon le réseau : une version de développement (`npx expo run:android` ou une version
  EAS « development ») est plus fiable.
- La carte Google Maps s'affiche sur Android ; sur iPhone, c'est Plans d'Apple (le même
  repère, la même position). Dans une app construite, la carte Android demande la clé
  `GOOGLE_MAPS_API_KEY`.
- Dans le navigateur, la carte est en lecture seule ; la position se règle par la détection
  ou par les coordonnées.

## Construire l'app pour les magasins (EAS)

Il faut **votre** compte Expo (gratuit), plus un compte Google Play (25 $ une fois) et/ou
Apple Developer (99 $ par an). Ne donnez jamais ces identifiants à personne. Aucun build
n'est lancé par l'équipe ou par Claude sans votre accord.

`eas.json` est prêt (U01), avec trois profils :

| Profil | Pour quoi | Fichier |
|---|---|---|
| `development` | version de développement (connexion Google fiable, débogage) ; demande `npx expo install expo-dev-client` avant le premier build | `.apk` interne |
| `preview` | téléphones de test, installée sans Play Store | `.apk` interne |
| `production` | Play Store / App Store ; numéro de version monté par EAS | `.aab` |

1. Choisir l'identifiant définitif de l'app dans `app.json` (`ios.bundleIdentifier` et
   `android.package`). `fr.bftsim.eleveur` est provisoire : il ne pourra plus changer une
   fois l'app publiée.
2. Mettre les variables dans les environnements EAS (expo.dev → projet → Environment
   variables, ou `npx eas-cli env:create`) : `EXPO_PUBLIC_SUPABASE_URL`,
   `EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY`, `EXPO_PUBLIC_BFTSIM_SERVEUR` (facultatif),
   `EXPO_PUBLIC_INDICATIF`, et `GOOGLE_MAPS_API_KEY` en visibilité « secret ».
3. Lancer :

   ```bash
   npx eas-cli login
   ```

   ```bash
   npx eas-cli build --platform android --profile preview
   ```

4. Pour le magasin : `npx eas-cli build --platform android --profile production` (ou `ios`),
   puis `npx eas-cli submit`.

## Développement

À lire d'abord : [`CLAUDE.md`](CLAUDE.md) (règles), [`PLAN.md`](PLAN.md) (étapes),
[`TACHES_200.md`](TACHES_200.md) (tâches cochées), [`progress.txt`](progress.txt) (journal),
[`POINT_D_ANCRAGE.md`](POINT_D_ANCRAGE.md) (décisions). Notes techniques dans `docs/` :
hors ligne, navigation, comptes, API, contrastes, accessibilité, testID.

Structure :

- `src/app` : les écrans (expo-router, routes typées) ;
- `src/ui` : les composants Marée ;
- `src/lib` : la logique pure, sans React, testée par jest (formats, validations, journal,
  alertes, rappels, calculatrices) ;
- `src/theme.ts` : les jetons du référentiel de design (clair, sombre, plein soleil) ;
- `src/api.ts`, `src/lecture.ts`, `src/requetes.ts`, `src/session.tsx` : le serveur, les
  lectures en cache (TanStack Query), la session et le journal des saisies ;
- `src/types/api.gen.ts` : types générés depuis le schéma OpenAPI du serveur (ne pas éditer).

Commandes (depuis ce dossier) :

```bash
npm install
```

```bash
npm run verifier
```

`verifier` = `tsc --noEmit` + `expo lint` + `jest`. Autres :

- ajouter un paquet : `EXPO_OFFLINE=1 npx expo install <paquet>` (sans `EXPO_OFFLINE`, la
  commande attend les serveurs d'Expo) ;
- après un changement de `bftsim3/modeles_api.py` : `npm run types` ;
- captures web 360 × 800, clair et sombre (démarre le serveur et Expo web avec une ferme
  d'exemple) : `CAPTURES_FILTRE=04-,05- npm run captures -- <dossier>` ; `CAPTURES_AXE=1`
  ajoute l'audit d'accessibilité axe-core ;
- tests du serveur, depuis la racine du dépôt : `python -m pytest tests -q`.

Le crochet `pre-commit` (vérification des types et lint des fichiers modifiés) s'installe
une fois par clone : `git config core.hooksPath app-mobile/outils/hooks`.
