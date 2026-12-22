# 06 — Données typées et API

<context>
`src/api.ts` : `appel()` (fetch, délai 15 s, `ErreurApi` / `HorsLigne`), `lireAvecCache()`, types
écrits à la main (`ResumeBassin`, `Moi`, `ChampFiche`, `Message`, `Prelevement`, `Journee`, `Plan`,
`Comparaison`) avec trois `any` (lignes 50, 101, 131). Le serveur FastAPI publie un schéma OpenAPI
(`/openapi.json`) ; les routes : `/api/sante`, `/api/moi`, `/api/lier`, `/api/fiche`, `/api/mesures`,
`/api/bassins` (GET/POST), `/api/bassins/{b}`, `/plan` (GET/POST), `/jour/{j}` (GET/PUT),
`/aujourdhui`, `/messages` (GET, POST `/{mid}`), `/comparaison`, `/api/aujourdhui`.
</context>

<read_first>`src/api.ts`, `bftsim3/api.py`, `bftsim3/ferme.py` (`journee`, `construire_plan`, `comparaison`, `schema_fiche`), `bftsim3/terrain.py` (`MESURES`, `REPERES`).</read_first>

<task>
Typer de bout en bout : modèles Pydantic de réponse côté serveur, types TS générés depuis OpenAPI,
plus aucun `any`, et une couche `src/lib/` de fonctions pures testées.
</task>

<constraints>
- Côté serveur, ajouter `response_model` sans changer le JSON renvoyé (les tests existants doivent passer).
- Générer avec `openapi-typescript` (dev dependency) vers `src/types/api.gen.ts` ; script `npm run types`.
- Le fichier généré est commité ; ne jamais l'éditer à la main.
</constraints>

<steps>
1. `bftsim3/api.py` : modèles Pydantic pour chaque réponse ; test pytest qui compare au JSON actuel.
2. Exporter `openapi.json` dans `app-mobile/` via un petit script Python (sans lancer de serveur).
3. Générer les types ; remplacer les types écrits à la main par des alias des types générés.
4. Supprimer les `any` ; `ChampFiche.defaut` devient `number | string | boolean | null`.
5. Mettre `format.ts` et les validations min/max dans `src/lib/` avec tests jest.
</steps>

<verification>`npm run verifier` ; `npm test` ; `python -m pytest tests/test_ferme.py tests/test_terrain.py -q`.</verification>
<done_when>Tâches E01–E06 cochées.</done_when>
<out_of_scope>Changer les routes ou leurs réponses.</out_of_scope>
