# 01 — Fondations du style (au lieu de NativeWind)

<context>
L'app utilise StyleSheet et les jetons de `src/theme.ts` (générés depuis le référentiel Marée) via
`useCouleurs()` / `useSombre()` (`src/ui/theme.ts`). NativeWind n'est pas installé. Décision : on
**n'ajoute pas** NativeWind ; il doublerait les jetons et ajouterait un plugin Babel/Metro pour rien.
</context>

<read_first>
`src/theme.ts`, `src/ui/theme.ts`, `src/ui/composants.tsx`, `eslint.config.js`, `package.json`, `tsconfig.json`.
</read_first>

<task>
Poser les fondations d'outillage et de style : scripts npm, règles de lint, styles compatibles RTL,
couleurs en dur supprimées, et un écran « catalogue » de développement.
</task>

<constraints>
- Ne changer aucune valeur de jeton (couleurs, rayons) sans demande.
- Remplacer `left/right/marginLeft/marginRight` par `start/end/marginStart/marginEnd` partout.
- Les seules couleurs en dur permises : bouton Google (`#FFFFFF`, `#1F1F1F`).
</constraints>

<steps>
1. `package.json` : supprimer `reset-project` (le script n'existe pas) ; ajouter `typecheck`
   (`tsc --noEmit`) et `verifier` (`tsc --noEmit && expo lint`).
2. Déplacer les couleurs en dur de `marque.tsx` (pastille du logo) et `connexion.tsx` dans
   `src/theme.ts` (ex. `couleurs.clair.pastille`).
3. Passer les styles en propriétés logiques (RTL) dans `src/ui/` et `src/app/`.
4. Ajouter une règle ESLint `no-restricted-syntax` contre les littéraux `#xxxxxx` hors `theme.ts`.
5. Créer `src/app/dev/catalogue.tsx` (visible seulement si `__DEV__`) montrant tous les composants
   en clair et en sombre.
</steps>

<verification>
`npm run verifier` passe ; `grep -rn "#[0-9a-fA-F]\{6\}" src --include=*.tsx` ne renvoie que theme.ts et BoutonGoogle.
</verification>

<done_when>Tâches A01–A03, C01–C03 cochées ; `progress.txt` à jour.</done_when>
<out_of_scope>Nouvelle palette, NativeWind, Tamagui, refonte d'écrans.</out_of_scope>
