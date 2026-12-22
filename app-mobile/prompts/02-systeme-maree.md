# 02 — Système Marée : composants manquants

<context>
`src/ui/composants.tsx` (448 lignes) contient déjà : T, Discret, Section, AppBar, Banner, Card
(galet / urgence / vigilance / accent / info), Urgence, Vigilance, Info, Toast, StatusChip, Button
(6 genres), BoutonGoogle, Ou, Field, Interrupteur, Choix, Tabs, DayNav, ValueGrid, Filet,
ProgressBar, MessageCard, Chargement. Il manque ce que demandent les écrans à venir.
</context>

<read_first>`src/ui/composants.tsx`, `src/ui/ecran.tsx`, `src/ui/icones.tsx`, `src/theme.ts`, `POINT_D_ANCRAGE.md` §7.</read_first>

<task>
Découper `composants.tsx` en fichiers par famille et ajouter : `TacheCarte` (Fait / Plus tard /
Annuler), `ErreurEcran` (avec « Réessayer »), `Vide` (état sans données), `FeuilleBas` (bottom
sheet), `Confirmer` (dialogue), `Badge` (calé / non calé), `Squelette` (chargement), `Toast`
global avec file et durée.
</task>

<constraints>
- Garder les noms et les exports existants (`import { Card } from '@/ui/composants'` doit marcher :
  `composants.tsx` réexporte).
- Animations avec Reanimated 4 (déjà installé), durées de `theme.mouvement`.
- Chaque composant : rôle et libellé d'accessibilité, cible ≥ 48, clair et sombre.
</constraints>

<steps>
1. Créer `src/ui/texte.tsx`, `cartes.tsx`, `boutons.tsx`, `champs.tsx`, `navigation.tsx`, `retours.tsx` ; réexporter.
2. Ajouter les nouveaux composants, chacun dans le catalogue (`src/app/dev/catalogue.tsx`).
3. Ajouter les icônes manquantes dans `icones.tsx` (cloche, horloge, croix, poisson, goutte, livre, calculatrice).
4. Fournisseur `ToastProvider` dans `_layout.tsx` ; hook `useToast()`.
</steps>

<verification>`npm run verifier` ; catalogue regardé en clair et en sombre (capture si simulateur web : `npx expo start --web`).</verification>
<done_when>Tâches C04–C07 cochées.</done_when>
<out_of_scope>Changer le rendu des composants existants.</out_of_scope>
