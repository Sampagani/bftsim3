# BFTSim — app mobile (Expo)

L'app des éleveurs, au style « Marée » du référentiel de design. Elle parle à l'API du
serveur BFTSim (`uvicorn bftsim3.api:app`) avec le code d'accès que vous créez pour chaque
personne de la ferme dans le tableau de bord.

Écrans :

- **Connexion** : adresse du serveur et code d'accès, gardés sur le téléphone (le code dans
  le coffre sécurisé du téléphone).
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
