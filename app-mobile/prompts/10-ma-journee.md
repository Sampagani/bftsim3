# 10 — Ma journée (accueil après connexion)

<context>
L'éleveur fait le tour de plusieurs bassins chaque matin et chaque soir. Aujourd'hui il doit ouvrir
chaque bassin. `GET /api/bassins/{b}/aujourdhui` renvoie la journée du jour d'un bassin (consignes,
prélèvements, rappels, alertes, messages, valeurs prévues) ; il n'existe pas de route « toutes
fermes » (tâche R03).
</context>

<read_first>`src/app/bassin/[id].tsx` (onglet Jour), `src/api.ts` (`Journee`), `bftsim3/ferme.py` (`journee`, `rappels_du_jour`, `prelevements`).</read_first>

<task>
Écran « Ma journée » : en haut les urgences de tous les bassins, puis la liste des tâches du jour
groupées par moment (matin / midi / soir) et par bassin, avec progression « 7 sur 12 faites ».
</task>

<constraints>
- Fonctionne hors ligne avec la dernière journée connue (cache TanStack) et le journal local.
- Les tâches viennent du plan (serveur) ; le téléphone ne les invente pas.
- Une urgence (Card `urgence`) est toujours visible sans défiler.
</constraints>

<steps>
1. Hook `useMaJournee()` : `/aujourdhui` de chaque bassin (ou `/api/journee` quand R03 existe), fusion avec le journal.
2. En-tête : date longue, progression, bouton « Bilan du soir » après 17 h.
3. Sections par moment ; `TacheCarte` avec Fait / Plus tard / Annuler (prompt 12).
4. Tirer pour rafraîchir ; état vide « Aucune tâche aujourd'hui ».
</steps>

<verification>`npm run verifier` ; tests de la fusion plan + journal (fonction pure).</verification>
<done_when>Tâches H01–H08 cochées.</done_when>
<out_of_scope>Calcul de nouvelles tâches sur le téléphone.</out_of_scope>
