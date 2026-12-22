# Prompts de travail — app mobile BFTSim

Quinze prompts à donner à Claude Code dans l'ordre, un par session. Chacun renvoie aux tâches de
`../TACHES_200.md`. Avant chacun, Claude lit `../CLAUDE.md`, `../POINT_D_ANCRAGE.md` et `../progress.txt`.

| N° | Prompt | Tâches |
|----|--------|--------|
| 01 | Fondations du style (jetons Marée, pas de NativeWind, RTL) | A, C01–C03 |
| 02 | Système Marée : composants manquants | C |
| 03 | Accueil (bienvenue) | C, P, O |
| 04 | Écrans de connexion | D01–D06 |
| 05 | Auth Supabase durcie (au lieu de Clerk) | D07–D12, S |
| 06 | Données typées et API | E |
| 07 | Ferme et bassins | I01–I04 |
| 08 | État et hors ligne | F |
| 09 | Navigation par onglets | G |
| 10 | Ma journée | H |
| 11 | Détail du bassin, plan, courbes | I |
| 12 | Tâches du jour et journal | J, L |
| 13 | Alertes et notifications locales (au lieu de Stream) | K |
| 14 | Serveur : plan enrichi et API des tâches (au lieu de Vision Agents) | R |
| 15 | Brancher l'app au plan enrichi, synchro, calculatrices, académie | F, J, M, N |

Vérification commune à tous les prompts qui touchent un écran : `npx expo start --web`, captures
Playwright 360 × 800 en clair et en sombre (banc de la tâche A09), puis dire ce qui reste à confirmer
sur téléphone (modules natifs, clavier, retour Android, RTL). Aucun élément HTML dans le code partagé.

Modèle de chaque prompt : `<context>`, `<read_first>`, `<task>`, `<constraints>`, `<steps>`,
`<verification>`, `<done_when>`, `<out_of_scope>`.
