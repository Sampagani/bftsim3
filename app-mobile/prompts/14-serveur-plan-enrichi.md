# 14 — Serveur : plan enrichi et API des tâches (au lieu de Vision Agents)

<context>
Côté `bftsim3/` (Python) : `api.py` (273 lignes) expose les routes de l'app ; `ferme.py` construit le
plan (`construire_plan`, `demander_plan`, `calculer`, `journee`, `enregistrer_journee`,
`comparaison`) ; `terrain.py` gère mesures et alertes ; `comptes.py` vérifie les jetons Supabase.
Le plan est calculé en tâche de fond (statut `calcul` puis `pret`). Il ne contient ni le « pourquoi »
des actions, ni l'O₂ horaire, ni de version.
</context>

<read_first>`bftsim3/api.py`, `bftsim3/ferme.py`, `bftsim3/terrain.py`, `bftsim3/advisor.py`, `tests/test_ferme.py`, `tests/test_terrain.py`, `tests/test_acces.py`.</read_first>

<task>
Enrichir le plan et ajouter l'API dont l'app a besoin : version du plan, tâches du jour structurées
(identifiant stable, moment, quantité, unité, pourquoi), envoi du journal en lot avec dédoublonnage,
journée de tous les bassins, seuils d'alerte.
</task>

<constraints>
- Ne pas casser les routes existantes (l'app actuelle les utilise) ; ajouter des champs, pas en retirer.
- Chaque nouvelle route : test pytest (accès refusé sans jeton, accès à un autre bassin refusé, cas nominal).
- Pas de calcul nouveau inventé : le « pourquoi » reprend les raisons du pilote (`advisor`).
- Lancer seulement les fichiers de test touchés (la suite complète prend ~6 min).
</constraints>

<steps>
1. `plan.version` (entier) et `plan.taches[j]` : `{id, moment, type, quantite, unite, pourquoi}`.
2. `GET /api/journee` : journée du jour de tous les bassins de la ferme.
3. `POST /api/journal` : lot d'entrées `{uuid, type, bassin, jour, corps}` ; idempotent par `uuid` ; renvoie acceptées / refusées avec motif.
4. `GET /api/mesures` enrichi des seuils (`REPERES`) et de leur source.
5. `GET /api/bassins/{b}/plan?depuis_version=` pour n'envoyer le plan que s'il a changé.
6. Recalage : déclencher `demander_plan` quand assez de mesures réelles (option, R10).
</steps>

<verification>`python -m pytest tests/test_ferme.py tests/test_terrain.py tests/test_acces.py -q` ; `openapi.json` régénéré et types TS régénérés (`npm run types`).</verification>
<done_when>Tâches R01–R14 cochées (ou dites non faites avec la raison).</done_when>
<out_of_scope>Vision par ordinateur, agents vocaux, chat temps réel.</out_of_scope>
