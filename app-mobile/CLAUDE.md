# CLAUDE.md — app mobile BFTSim

<project_context>
Application Expo de l'éleveur de tilapia en biofloc (BFTSim). Elle affiche le plan d'élevage
calculé par le serveur Python `bftsim3/` et collecte les mesures, les tâches faites et les photos.
Utilisateurs : éleveurs et ouvriers en Algérie et en Tunisie, téléphones Android modestes, réseau
intermittent, lecture en plein soleil, mains mouillées. Langue : français simple seulement (pas de traduction, décision du 23/12/2026).

Stack : Expo SDK 58, expo-router (typedRoutes, reactCompiler), React 19.3, RN 0.88.2, TypeScript
strict, StyleSheet + jetons `src/theme.ts` (style « Marée »), Supabase (auth Google PKCE, SMS,
profils, fermes, photos), FastAPI `bftsim3/api.py` (bassins, plans, mesures, messages),
TanStack Query, expo-sqlite (journal), AsyncStorage + SecureStore, NetInfo, react-native-maps, react-native-svg, Reanimated 4.
</project_context>

<investigate_before_answering>
Ne jamais parler d'un fichier sans l'avoir ouvert. Avant toute modification :
1. lire `POINT_D_ANCRAGE.md`, `progress.txt` et la tâche visée dans `TACHES_200.md` ;
2. lire les fichiers touchés en entier (écran, `src/api.ts`, `src/session.tsx`, composants) ;
3. pour une route serveur, lire `bftsim3/api.py` puis la fonction de `bftsim3/ferme.py` ;
4. pour une API Expo, lire la doc de la version 58 (https://docs.expo.dev/versions/v58.0.0/) :
   ne pas se fier à la mémoire, Expo change à chaque SDK.
</investigate_before_answering>

<commands>
Depuis `app-mobile/` :
- `EXPO_OFFLINE=1 npx expo install <paquet>` : seule façon d'ajouter un paquet ;
- `npx tsc --noEmit` ; `EXPO_OFFLINE=1 npx expo lint` ;
- `npx expo start --web` : version web, utilisable dans le cloud (captures Playwright au format 360 × 800) ;
- `npx expo start` : téléphone de l'utilisateur seulement ;
- `npm test` (jest) ; `npm run verifier` (tsc + lint + jest) ; `npm run captures [-- nom]` (captures web) ;
- `npm run types` : schéma OpenAPI du serveur → `src/types/api.gen.ts` (après tout changement de `bftsim3/modeles_api.py`).
- Migrations Supabase : `supabase/migrations/` (appliquées par l'utilisateur dans le SQL Editor) ; essais sur Postgres local : `supabase/README.md`.
Depuis la racine : `python -m pytest tests/test_<module>.py -q`.
</commands>

<architecture_rules>
- Le téléphone ne simule pas. Il affiche ce que le serveur envoie. Seules exceptions : alertes à
  seuils et calculatrices, portées en TS avec des tests qui comparent au Python.
- Supabase = qui est l'utilisateur et sa ferme ; serveur BFTSim = l'élevage.
- Toute saisie passe par le journal local : `ajouterSaisie` (session). Toute lecture passe par `useLecture`
  (TanStack Query, cache persistant). Voir `docs/HORS_LIGNE.md`.
- Routes dans `src/app/`, composants dans `src/ui/`, logique pure testable dans `src/lib/` (sans React : format, validations).
- Couleurs uniquement via `useCouleurs()` ; espacements et textes via `src/theme.ts`.
- Pas de `any` (règle ESLint) ; types de l'API générés depuis OpenAPI (`src/types/api.gen.ts`, jamais édité
  à la main), alias dans `src/api.ts`. Côté serveur, chaque route a un modèle dans `bftsim3/modeles_api.py`
  et `tests/test_modeles_api.py` vérifie que le JSON ne change pas.
</architecture_rules>

<web_first_workflow>
Un seul code pour Android, iPhone et web (react-native-web). On avance vite en web, on confirme sur téléphone.
- Dans le cloud : pas d'émulateur (pas de /dev/kvm), pas d'iOS, SDK Android absent (dl.google.com bloqué),
  api.expo.dev bloqué. On vérifie donc en web : `npx expo start --web`, puis Playwright (Chromium
  préinstallé) au format 360 × 800, clair et sombre, captures envoyées à l'utilisateur.
- Jamais d'élément HTML (`div`, `iframe`…) ni de bibliothèque web seulement dans le code partagé :
  une version web différente va dans un fichier `.web.tsx` (exemple : `src/ui/carte.web.tsx`).
- « Marche en web » ne prouve pas « marche sur téléphone » : modules natifs (carte, caméra, position,
  SecureStore, notifications, SQLite), clavier, bouton retour Android, zone sûre, RTL, performances.
  Le dire à chaque fois.
- Vérification native : sur le téléphone de l'utilisateur (`npx expo start` ou `npx expo run:android`).
  Pas de simulateur cloud Expo : la vérification visuelle se fait en web.
- Publier sur GitHub (commit + push sur `main`) une étape seulement quand elle est sûre visuellement
  (captures regardées), comme le demande `PLAN.md`.
</web_first_workflow>

<avoid_overengineering>
Faire ce que la tâche demande, rien de plus. Pas de nouvelle bibliothèque sans raison écrite dans
la tâche (NativeWind, Redux, etc. sont exclus ; Zustand seulement si un état d'UI partagé le
justifie). Pas d'abstraction pour un seul usage. Pas de refonte d'un écran qui marche quand la
tâche n'en parle pas.
</avoid_overengineering>

<ui_rules>
Cible tactile ≥ 48. Contraste fort, gros chiffres en DM Mono. Chaque action importante a un
retour visible (Toast, état du bouton). Libellés d'accessibilité en français. Styles compatibles
RTL (`marginStart`, `paddingEnd`, pas `left/right`). Tester en clair et en sombre.
</ui_rules>

<security>
- Jamais de secret dans le code, les commits ou le chat ; ne jamais en demander un.
- Clés publiques seulement via `EXPO_PUBLIC_*` ; clé Google Maps via `app.config.js`.
- Ne rien publier (push, EAS build/submit/update, boutique) sans demande explicite de l'utilisateur.
- Pas de position en arrière-plan ; pas de micro (`RECORD_AUDIO` bloqué).
</security>

<verification>
Avant de dire « fini » : `npx tsc --noEmit` ; `EXPO_OFFLINE=1 npx expo lint` ; tests touchés ;
pour le serveur, le fichier pytest concerné ; pour un écran, captures web 360 × 800. Dire honnêtement ce qui n'a pas pu être vérifié
(téléphone réel, Google, SMS, notifications, cartes).
</verification>

<progress_tracking>
Tenir `progress.txt` : une ligne par tâche (`A04 fait 22/12 : jest-expo, 3 tests`), les blocages,
la prochaine tâche. Le relire au début de chaque session. Cocher la tâche dans `TACHES_200.md`.
</progress_tracking>

<communication>
Répondre en français, simplement, avec des plans numérotés et concrets. Ne jamais mettre deux
graphiques sur la même ligne (les empiler).
</communication>

## Skills

Quatre skills de design et de code Expo sont dans `.claude/skills/` (voir `SOURCES.md`).
Le style Marée et les règles de ce fichier passent avant eux.
