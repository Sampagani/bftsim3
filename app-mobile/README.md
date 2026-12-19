# BFTSim — app mobile (Expo)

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
5. **Serveur** : régler `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` et
   `SUPABASE_SECRET_KEY` (voir `MISE_EN_SERVICE.md`). La clé secrète reste sur le serveur :
   jamais dans l'app, jamais dans le dépôt.

Sans réglage Supabase, l'app se comporte comme avant (code d'accès seulement).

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
Apple Developer (99 $ par an). Ne donnez jamais ces identifiants à personne.

1. Choisir l'identifiant définitif de l'app dans `app.json` (`ios.bundleIdentifier` et
   `android.package`). `fr.bftsim.eleveur` est provisoire : il ne pourra plus changer une
   fois l'app publiée.
2. Lancer :

   ```bash
   npx eas-cli login
   ```

   ```bash
   npx eas-cli build:configure
   ```

   ```bash
   npx eas-cli build --platform android --profile preview
   ```

   Le profil `preview` donne un fichier `.apk` à installer directement sur les téléphones
   de test, sans passer par le Play Store.

3. Pour le magasin : `npx eas-cli build --platform android` (ou `ios`), puis
   `npx eas-cli submit`.

## Développement

- `src/app` : les écrans (expo-router) ;
- `src/ui` : les composants Marée ;
- `src/theme.ts` : les jetons du référentiel de design (couleurs claires et sombres,
  espacements, typographie) ;
- `src/api.ts`, `src/session.tsx`, `src/stockage.ts` : l'accès au serveur, la session, le
  cache et la file d'envoi.

Vérifications :

```bash
npx tsc --noEmit
```

```bash
npx expo lint
```
