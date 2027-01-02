# Contrastes des couleurs (P04)

Seuils WCAG 2.2 niveau AA : **4,5:1** pour le texte courant, **3:1** pour le gros texte, les traits
et les icônes. Calcul : `src/lib/contraste.ts`. Le test `src/__tests__/contraste.test.ts` vérifie
chaque paire en clair et en sombre : une couleur du thème qui casse un seuil fait échouer `npm run verifier`.

| Usage | Paire | Seuil | Clair | Sombre |
|---|---|---|---|---|
| texte de page | `onSurface` sur `surface` | 4,5 | 13,08 | 15,06 |
| texte de carte | `onSurface` sur `surfaceContainer` | 4,5 | 14,14 | 11,96 |
| texte sur fond renforcé | `onSurface` sur `surfaceContainerHigh` | 4,5 | 11,61 | 9,70 |
| texte discret | `onSurfaceVariant` sur `surface` | 4,5 | 8,12 | 9,92 |
| texte discret de carte | `onSurfaceVariant` sur `surfaceContainer` | 4,5 | 8,78 | 7,88 |
| bouton principal | `onPrimary` sur `primary` | 4,5 | 14,14 | 11,90 |
| pastille, info | `onSecondaryContainer` sur `secondaryContainer` | 4,5 | 11,90 | 9,11 |
| lien, texte d’accent | `secondary` sur `surface` | 4,5 | 4,84 | 9,67 |
| lien dans une carte | `secondary` sur `surfaceContainer` | 4,5 | 5,23 | 7,68 |
| bouton d’action (braise) | `onAccent` sur `accent` | 4,5 | 5,18 | 5,18 |
| état stable | `onStableContainer` sur `stableContainer` | 4,5 | 11,90 | 9,11 |
| vigilance | `onVigilanceContainer` sur `vigilanceContainer` | 4,5 | 13,22 | 10,19 |
| urgence | `onUrgence` sur `urgence` | 4,5 | 8,65 | 6,93 |
| faute sous un champ | `texteErreur` sur `surface` | 4,5 | 7,54 | 10,11 |
| faute dans un champ | `texteErreur` sur `surfaceField` | 4,5 | 8,65 | 8,79 |
| saisie | `onSurface` sur `surfaceField` | 4,5 | 15,01 | 13,08 |
| bord de champ (trait) | `outline` sur `surface` | 3 | 3,47 | 6,00 |
| icône de vigilance (trait) | `vigilance` sur `surface` | 3 | 3,68 | 8,24 |
| icône stable (trait) | `stable` sur `surface` | 3 | 4,47 | 9,67 |
| courbe prévue | `chartPlanned` sur `surfaceContainer` | 3 | 4,83 | 7,68 |
| courbe mesurée | `chartMeasured` sur `surfaceContainer` | 3 | 14,14 | 11,96 |
| courbeBleu | `courbeBleu` sur `surfaceContainer` | 3 | 4,86 | 6,46 |
| courbeAmbre | `courbeAmbre` sur `surfaceContainer` | 3 | 4,44 | 7,24 |
| courbeRose | `courbeRose` sur `surfaceContainer` | 3 | 5,01 | 6,15 |
| courbeViolet | `courbeViolet` sur `surfaceContainer` | 3 | 5,96 | 6,53 |
| courbeOlive | `courbeOlive` sur `surfaceContainer` | 3 | 4,92 | 7,98 |

## Corrections faites (23/12/2026)

- `secondary` en clair : **#1f7a74 → #1d746f**. L'ancienne valeur donnait 4,47:1 sur le fond de page
  (liens, titres de section, textes d'accent), juste sous 4,5. C'est un écart au référentiel Marée
  (`tokens.json`), noté dans `src/theme.ts`, à reporter dans le référentiel.
- Devise « Aquaculture · Innovation · Réussite » (connexion) : braise → `secondary`. La braise en petit
  texte donnait 3,34:1 sur le fond sombre.

## Couleurs de marque gardées

- `floc` sur `abysse` (bloc du code d'accès, formule de l'accueil) : 8,97:1.
- `braise` reste réservée aux fonds de boutons d'action (texte blanc, 5,18:1) et aux icônes.
