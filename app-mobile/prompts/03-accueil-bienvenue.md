# 03 — Accueil (`src/app/bienvenue.tsx`)

<context>
Trois pages défilantes (`Animated` de React Native, pas Reanimated), points de pagination, images
synthétiques de `assets/images/accueil/`, chiffres marqués « EXEMPLE ». Le bouton « Calculer » de
la page 2 est décoratif (décision). `accueilVu` est gardé dans AsyncStorage (`CLES.accueil`).
</context>

<read_first>`src/app/bienvenue.tsx`, `src/ui/marque.tsx`, `src/session.tsx`, `src/stockage.ts`.</read_first>

<task>
Passer l'accueil sur Reanimated 4 (scroll handler), rendre la pagination accessible, préparer les
textes pour la traduction et le RTL, et ajouter un choix de langue sur la première page.
</task>

<constraints>
- Garder les trois messages actuels et le « Passer » (Pilule).
- Le défilement doit s'inverser en RTL.
- Les textes passent par `t('accueil.…')` (prompt i18n : tâche O01) ; si i18n n'existe pas encore,
  regrouper les textes dans un objet `TEXTES` en tête de fichier.
</constraints>

<steps>
1. `useAnimatedScrollHandler` + `useSharedValue` pour les points ; supprimer `Animated` de RN.
2. Points : `accessibilityRole="adjustable"` et actions précédent/suivant.
3. Respecter « réduire les animations » (`useReducedMotion`).
4. Choix de langue fr / ar / darja (puces `Choix`) mémorisé dans le stockage.
</steps>

<verification>`npm run verifier` ; parcours au lecteur d'écran décrit dans `progress.txt` si essayé sur téléphone.</verification>
<done_when>Tâches C08, O03, P02 cochées.</done_when>
<out_of_scope>Nouvelles illustrations, vidéo.</out_of_scope>
