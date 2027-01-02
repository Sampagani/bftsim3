Lis d'abord `AGENTS.md` et suis-le strictement.

Passe l'app au nouveau style clair et aquatique, d'après la planche jointe. La planche fait foi :
elle remplace les anciennes couleurs et les anciennes polices.

1. **Couleurs.** Dans `src/theme.ts`, mets à jour le mode clair en gardant les noms existants :

   | Jeton | Valeur |
   |---|---|
   | `abysse`, `onSurface`, `onSecondaryContainer`, `onStableContainer`, `chartMeasured`, `ombre` | `#123f49` |
   | `primary`, `secondary`, `lagon` | `#0c717a` |
   | `onPrimary`, `surfaceContainer`, `surfaceField` | `#ffffff` |
   | `fond`, `surface` | `#f9f6ee` |
   | `secondaryContainer` | `#d6ece7` |
   | `braise`, `accent` | `#ce4705` |
   | `stable`, `chartPlanned` | `#14837f` |
   | `stableContainer` | `#e2f4f0` |
   | `vigilance` | `#8a5200` |
   | `vigilanceContainer` | `#fde6b0` |
   | `urgence`, `texteErreur` | `#a81c17` |
   | `onSurfaceVariant` | `#47666c` |
   | `outline` | `#5d7b80` |
   | `outlineVariant` | `#dfe5de` |

   Ajoute `turquoise` `#15908c`, `vague` `#a9ddd6` et `mesure` `#1787b0`, dans tous les modes.
   Ne touche pas encore aux couleurs des modes sombre et plein soleil : propose-les à la fin.

2. **Polices.** Bitter 700 pour les titres, Fira Sans 400, 500 et 600 pour tout le reste, chiffres
   compris. L'utilisateur a validé l'ajout de `@expo-google-fonts/bitter` et
   `@expo-google-fonts/fira-sans`, avec `npx expo install`. Mets à jour `police` et `texte` dans
   `src/theme.ts`, et le chargement dans `src/app/_layout.tsx`. Retire les anciennes polices
   seulement quand plus rien ne les utilise.

   Dans `app.json`, mets le fond clair de l'écran de démarrage et de l'icône Android à `#F9F6EE`.

3. **Formes.** Cartes à 22 sur les quatre coins (plus de coin à 6), champs à 16, cases à 8, boutons
   complètement ronds.

4. **Composants.** Dans `src/ui/`, rends les boutons, pastilles et cartes fidèles à la planche.
   Remplace les tailles de texte écrites à la main (`fontSize: 15`…) par un style de `texte`. Si aucun
   ne convient, note-le et demande.

5. Vérifie que chaque texte garde un contraste d'au moins 4,5 sur son fond. S'il y a un test de
   contraste, il doit passer sans être assoupli.

Ne refais pas la mise en page des écrans : ce sera l'étape suivante.

À la fin : lance `npm run typecheck`, `npm run lint` et `npm test`, montre le catalogue
(`src/app/dev/catalogue.tsx`) en mode clair, puis arrête-toi.

@docs/maquettes/00-design-maree.png
