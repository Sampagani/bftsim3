# 09 — Navigation par onglets

<context>
`_layout.tsx` est une seule pile (`Stack`, en-tête masqué, fondu). L'écran d'entrée est la liste des
bassins ; le profil s'ouvre depuis elle. Les plans validés (POINT_D_ANCRAGE §7) demandent une vue
« Ma journée » sur tous les bassins, l'accès rapide aux calculatrices et à l'académie.
</context>

<read_first>`src/app/_layout.tsx`, tous les écrans de `src/app/`, doc expo-router v58 (onglets, groupes, `Redirect`).</read_first>

<task>
Passer à une barre d'onglets : **Ma journée**, **Bassins**, **Outils** (calculatrices + académie),
**Profil**. Les écrans hors connexion (`bienvenue`, `connexion`, `completer`, `lier`) restent hors onglets.
</task>

<constraints>
- Structure : `src/app/(auth)/…` et `src/app/(onglets)/_layout.tsx` (Tabs) ; `bassin/[id]` et `nouveau` restent des écrans de pile au-dessus des onglets.
- Liens profonds existants (`bftsim://connexion?...`) toujours valables ; ajouter `bftsim://bassin/<id>`.
- Icônes de `src/ui/icones.tsx` ; libellés courts ; badge sur « Ma journée » (tâches en retard).
- Barre d'onglets ≥ 56 de haut, respecte la zone sûre du bas.
</constraints>

<steps>
1. Créer les groupes et déplacer les fichiers (garder l'historique git : `git mv`).
2. Garde d'auth unique dans le layout racine (voir prompt 05).
3. Écrans provisoires « Ma journée » et « Outils » (contenu aux prompts 10 et 15).
4. Mettre à jour les `router.push`/`replace` et les types de routes (`typedRoutes`).
</steps>

<verification>`npm run verifier` ; flux Maestro `maestro/onglets.yaml` qui visite les quatre onglets.</verification>
<done_when>Tâches G01–G06 cochées.</done_when>
<out_of_scope>Tiroir latéral, navigation tablette à deux volets (Q06).</out_of_scope>
