# 12 — Tâches du jour, journal et bilan du soir

<context>
Plan validé (POINT_D_ANCRAGE §7–8) : liste de tâches du jour avec **Fait / Plus tard / Annuler**,
journal hors ligne en ajout seul, bilan du soir (morts, observations, photo). Le journal local
SQLite est créé au prompt 08 ; l'API serveur des tâches au prompt 14.
</context>

<read_first>`src/lib/journal.ts`, `src/app/(onglets)/journee.tsx`, `bftsim3/ferme.py` (`journee`, `enregistrer_journee`), `POINT_D_ANCRAGE.md` §5 (journée de l'éleveur).</read_first>

<task>
Faire vivre les tâches : chaque action devient une entrée du journal, visible tout de suite, envoyée
plus tard ; « Plus tard » propose une heure ; « Annuler » demande un motif court. Puis le bilan du soir.
</task>

<constraints>
- Une tâche faite peut être défaite (nouvelle entrée « défait »), jamais effacée.
- Quantité réelle saisissable (ex. aliment donné ≠ prévu) avec unité du plan.
- Le bilan du soir : morts (nombre), comportement (puces), couleur de l'eau, photo facultative (expo-image-picker déjà installé), note.
- Photos compressées avant envoi (≤ 300 ko) ; envoyées vers Supabase Storage `fermes/` seulement avec réseau.
</constraints>

<steps>
1. `TacheCarte` branchée au journal ; retour haptique (expo-haptics) et Toast.
2. Feuille « Plus tard » (dans 1 h, 3 h, ce soir) → notification locale (prompt 13).
3. Feuille « Annuler » avec motifs (pas d'aliment, panne, pluie, autre).
4. Écran `bilan.tsx` (depuis Ma journée et depuis le bassin) ; brouillon gardé.
5. Historique par bassin : liste du journal filtrable (jour, type).
</steps>

<verification>`npm run verifier` ; tests : fait → défait → fait ; bilan hors ligne puis envoi ; photo trop grande compressée.</verification>
<done_when>Tâches J01–J12 et L01–L06 cochées.</done_when>
<out_of_scope>Rapports PDF, partage WhatsApp (V-tâches plus tard).</out_of_scope>
