# AGENTS.md — app mobile BFTSim (éleveur)

Application Expo de l'éleveur de tilapia en biofloc. Elle **affiche et collecte** ; tout calcul
scientifique (simulation, plan, calage, économie) se fait sur le serveur Python `bftsim3/`
(FastAPI, `bftsim3/api.py`). Ce fichier vaut pour tout agent (Claude Code, Codex, Cursor…).
Les consignes détaillées pour Claude sont dans `CLAUDE.md` ; l'état du projet dans
`POINT_D_ANCRAGE.md` ; le travail restant dans `TACHES_200.md` ; les prompts de travail dans `prompts/`.

## État réel (22/12/2026)

- Expo SDK 58 (`expo ~58.1.4`), React 19.3, React Native 0.88.2, TypeScript strict, expo-router
  (`typedRoutes`, `reactCompiler`), alias `@/*` → `src/*`.
- 9 écrans dans `src/app/` : `bienvenue`, `connexion`, `completer`, `lier`, `index` (bassins),
  `nouveau`, `bassin/[id]` (onglets Jour / Plan / Courbes), `profil`, `_layout`.
- Composants maison dans `src/ui/` (style « Marée », StyleSheet + `src/theme.ts`). Pas de NativeWind.
- Données : `src/api.ts` (fetch + cache AsyncStorage), `src/session.tsx` (contexte, file hors ligne),
  `src/supabase.ts` (Google PKCE, profil, ferme, SMS, photos), `src/stockage.ts`.
- `npx tsc --noEmit` et `npx expo lint` passent. **Aucun test, aucun `eas.json`, aucune CI.**
- Jamais lancée sur un vrai téléphone ; connexion Google et SMS réels non essayés.

## Commandes (depuis `app-mobile/`, npm)

```bash
npm install
EXPO_OFFLINE=1 npx expo install <paquet>   # toujours, jamais npm add (api.expo.dev bloqué dans le cloud)
npx expo start                              # serveur de dev (téléphone)
npx expo start --web                        # version web (vérification possible dans le cloud)
npx tsc --noEmit                            # types
EXPO_OFFLINE=1 npx expo lint                # lint
npx expo-doctor                             # demande le réseau Expo : peut échouer dans le cloud, le dire
```

Côté serveur (racine du dépôt) : `python -m pytest tests/ -q` (long : viser le fichier touché),
`uvicorn bftsim3.api:app --reload`.

## Règles d'architecture

1. Aucun calcul de simulation dans l'app. Exceptions validées : alertes simples (seuils de
   `bftsim3/terrain.py` `REPERES` / `advisor.PilotConfig`) et calculatrices (NH₃ libre, sel,
   ration, carbone, MES), **portées en TypeScript et testées contre le Python**.
2. Deux sources : Supabase = comptes, profils, fermes, photos ; serveur BFTSim = bassins, plans,
   mesures, messages. Un compte Google est lié une fois à sa ferme (`POST /api/lier`).
3. Routes uniquement dans `src/app/` ; composants dans `src/ui/` ; logique pure dans `src/` hors `app/`.
4. Style : jetons de `src/theme.ts` seulement (couleurs via `useCouleurs()`), pas de couleur en dur
   sauf le bouton Google. Cartes « galet ». Cible tactile ≥ 48 (`tapMin`).
5. Interface en français simple (éleveurs), préparée pour l'arabe et la darja (RTL).
6. Hors ligne d'abord : toute saisie est gardée sur le téléphone puis envoyée.
7. Pas de dossier `ios/` ni `android/` (CNG) : tout passe par `app.json` / `app.config.js`.
8. Un seul code pour mobile et web : pas d'élément HTML dans le code partagé ; une version web
   différente va dans un fichier `.web.tsx`. Ce qui est vérifié en web doit être confirmé sur
   téléphone de l'utilisateur.

## Sécurité

- Ne jamais écrire de secret dans le code ni dans le chat (`sb_secret_…`, mot de passe de base,
  secret OAuth Google, jeton Expo). Seules les clés `EXPO_PUBLIC_*` publiques vont dans `.env`.
- Code d'accès dans SecureStore ; positions lues une seule fois au premier plan.
- Push sur GitHub : seulement une étape vérifiée visuellement (voir `PLAN.md`). Build EAS,
  `expo publish`, boutique : jamais sans demande explicite.
- Ne pas utiliser le connecteur Supabase MCP : le projet est sur un autre compte.

## Fini veut dire

`npx tsc --noEmit` et `EXPO_OFFLINE=1 npx expo lint` passent, les tests touchés passent, les
écrans touchés sont regardés en web (360 × 800, clair et sombre), le comportement est décrit honnêtement (ce qui n'a pas été essayé sur téléphone est dit), et
`progress.txt` est à jour.
