# 11 — Détail du bassin, plan et courbes (`src/app/bassin/[id].tsx`)

<context>
Écran de 423 lignes à trois onglets. **Jour** : DayNav, alertes, rappels, messages (`POST
messages/{mid}`), consignes (aliment, repas, heures, carbone, purge, échange, curage, sel, phosphore),
valeurs prévues, saisie des mesures (min/max, file hors ligne). **Plan** : résumé (survie, FCR, poids
final, biomasse, aliment, marge avec monnaie) et tableau par semaine. **Courbes** : `/comparaison`,
choix de la grandeur, écart à la dernière mesure, composant `Courbe` (SVG).
</context>

<read_first>`src/app/bassin/[id].tsx`, `src/ui/courbe.tsx`, `src/ui/composants.tsx` (DayNav, ValueGrid, MessageCard), `bftsim3/ferme.py` (`journee`, `comparaison`, `contenu_plan`).</read_first>

<task>
Découper l'écran en composants, ajouter l'écran « Résultat prévu », la saisie de mesures par
groupe avec contrôle, et des courbes lisibles (zoom, repères d'alerte).
</task>

<constraints>
- Un fichier par onglet : `src/ui/bassin/OngletJour.tsx`, `OngletPlan.tsx`, `OngletCourbes.tsx`.
- Les seuils d'alerte des courbes viennent du serveur (`/api/mesures` ou plan enrichi), pas de constantes TS.
- Le bouton « Relancer le plan » demande confirmation (il remplace le plan de référence).
</constraints>

<steps>
1. Découpage sans changement de rendu ; vérifier à l'identique.
2. Écran `bassin/[id]/resultat.tsx` : récolte prévue, date, poids, marge, hypothèses (fiche de calage).
3. Saisie : groupes de `/api/mesures`, NH₃ libre calculé à l'affichage (calculatrice M01), alerte immédiate si hors seuil.
4. Courbes : bande des seuils, toucher un point pour lire la valeur, sélecteur de période.
5. Tableau du plan : semaine en cours mise en avant, défilement horizontal propre.
</steps>

<verification>`npm run verifier` ; tests de `Courbe` (échelles) et de la validation des mesures.</verification>
<done_when>Tâches I05–I12 cochées.</done_when>
<out_of_scope>Modifier le calcul du plan.</out_of_scope>
