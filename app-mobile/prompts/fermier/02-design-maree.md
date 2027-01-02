Lis d'abord `AGENTS.md` et suis-le strictement.

Applique le style Marée aux composants communs, d'après la planche jointe. Les jetons existent déjà
dans `src/theme.ts` : utilise-les, n'en crée pas un deuxième jeu et ne change pas leurs valeurs.

1. Compare la planche avec `src/app/dev/catalogue.tsx` : couleurs, textes, arrondis, espaces,
   boutons, pastilles d'état, cartes. Écris la liste des écarts.
2. Corrige ces écarts dans les fichiers directement dans `src/ui/`.
3. Dans ces mêmes fichiers, remplace les tailles de texte écrites à la main (`fontSize: 15`…) par un
   style de `texte`. Si aucun ne convient, ne force pas : note-le et demande.
4. Ajoute en haut du catalogue une partie « Marque, couleurs et textes » qui montre la planche.

Ne touche pas aux écrans : ce sera l'étape suivante.

À la fin : lance `npm run typecheck` et `npm run lint`, montre le catalogue en clair, en sombre et en
plein soleil, puis arrête-toi.

@docs/maquettes/00-design-maree.png
