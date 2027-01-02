Lis d'abord `AGENTS.md` et suis-le strictement.

Vérifie et consolide la base du style de cette app Expo. Elle utilise `StyleSheet` et les jetons de
`src/theme.ts`. **N'installe pas NativeWind ni Tailwind** et ne change pas `src/theme.ts` :
les nouvelles couleurs viennent avec le prompt 02.

1. Lis `package.json`, `src/theme.ts`, `src/ui/theme.ts`, `src/ui/styles.ts` et `src/app/_layout.tsx`.
2. Vérifie que les polices nommées dans `police` sont toutes chargées dans `_layout.tsx`.
3. Vérifie que les trois modes (clair, sombre, plein soleil) passent par `useCouleurs()`.
4. Cherche les couleurs écrites en dur hors de `src/theme.ts`. Seul le bouton Google a ses propres
   couleurs, déjà rangées dans `theme.ts`.
5. Corrige seulement ce qui est faux. Si tout est bon, ne change rien et dis-le.

Suis la documentation de la version d'Expo installée, pas une autre.

À la fin : lance `npm run typecheck` et `npm run lint`, dis ce qui a changé, puis arrête-toi.
