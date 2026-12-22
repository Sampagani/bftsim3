# 15 — Brancher l'app au plan enrichi, synchro, calculatrices et académie

<context>
Après les prompts 08 (journal + TanStack), 12 (tâches) et 14 (API serveur), l'app doit utiliser
`plan.version`, `plan.taches`, `POST /api/journal` et `GET /api/journee`. L'onglet « Outils »
(prompt 09) attend les calculatrices hors ligne et l'académie (jeu d'apprentissage tiré du PDF de
formation : moteur d'étapes `FarmSession`, pilote fantôme, missions, débrief, quiz).
</context>

<read_first>`src/lib/journal.ts`, `src/lib/requetes.ts`, `src/types/api.gen.ts`, `bftsim3/api.py`, `POINT_D_ANCRAGE.md` §7–9.</read_first>

<task>
1) Synchro : plan entier gardé sur le téléphone avec sa version, journée construite localement,
journal envoyé en lot. 2) Calculatrices : NH₃ libre, sel, ration, carbone (mélasse), MES.
3) Académie : première mission jouable hors ligne.
</task>

<constraints>
- Les formules des calculatrices sont portées depuis le Python et testées contre lui (même méthode que les alertes).
- Les doses affichées rappellent leur source ; la dose de mélasse suit les corrections déjà faites côté serveur (pas de dose exagérée).
- L'académie n'utilise pas la vraie ferme : scénarios fixes dans `assets/academie/*.json`.
</constraints>

<steps>
1. Plan complet en SQLite (`plans(bassin, version, contenu)`) ; mise à jour seulement si `version` change.
2. Journée locale à partir du plan + journal ; comparaison avec `/aujourdhui` en dev (doit être identique).
3. Envoi par lots de 50, reprise après coupure, affichage des refus avec action « corriger ».
4. Écrans `outils/nh3.tsx`, `sel.tsx`, `ration.tsx`, `carbone.tsx`, `mes.tsx`.
5. `src/lib/academie/` : moteur d'étapes, première mission « Matin d'été : O₂ bas », débrief, 5 questions.
</steps>

<verification>`npm run verifier` ; `npm test` (synchro, calculatrices = Python, moteur de l'académie) ; Maestro : hors ligne → 3 tâches → réseau → envoyées.</verification>
<done_when>Tâches F09–F11, M01–M06, N01–N08 cochées.</done_when>
<out_of_scope>Classements en ligne, achats intégrés.</out_of_scope>
