# 13 — Alertes et notifications locales (au lieu de Stream)

<context>
Les alertes sont aujourd'hui calculées par le serveur (`terrain.alertes`, seuils `REPERES` : O₂ < 3,
NO₂ > 2, MES > 550, alcalinité basse, PO₄ < 0,05, NH₃ libre > 0,08, pH hors 6,5–8,5) et affichées
dans l'onglet Jour. Il n'y a ni notifications ni rappels. Pas de chat temps réel : les messages du
conseiller passent par `/messages`.
</context>

<read_first>`bftsim3/terrain.py` (`REPERES`, `alertes`, `nh3_libre`), `bftsim3/advisor.py` (`PilotConfig`), `src/app/bassin/[id].tsx`, doc expo-notifications v58.</read_first>

<task>
1) Porter les alertes à seuils en TypeScript, testées contre le Python, pour alerter dès la saisie
hors ligne. 2) Rappels par notifications **locales** (heures des repas, mesures, probiotique,
tâches reportées, bilan du soir).
</task>

<constraints>
- Les seuils viennent du serveur (`/api/mesures` enrichi, R07) ; le TS ne garde qu'une copie de secours datée.
- Jeu de cas de test exporté par un script Python (`tests/cas_alertes.json`) et relu par jest : mêmes entrées, mêmes alertes.
- `EXPO_OFFLINE=1 npx expo install expo-notifications` ; demander la permission au bon moment (après la première tâche « Plus tard »), pas au démarrage.
- Pas de notifications distantes (push serveur) dans ce prompt.
</constraints>

<steps>
1. `src/lib/alertes.ts` + `nh3Libre()` ; script Python qui exporte les cas ; test jest comparatif.
2. Alerte immédiate dans la saisie et dans Ma journée.
3. `src/lib/rappels.ts` : planifier / annuler les notifications à partir du plan du jour ; replanifier chaque jour à l'ouverture.
4. Réglages : heures de rappel, silencieux la nuit, activer/désactiver par type.
5. Toucher une notification ouvre le bon écran (lien profond).
</steps>

<verification>`npm run verifier` ; `npm test` (cas Python = cas TS) ; notifications essayées sur téléphone ou dit « non essayé ».</verification>
<done_when>Tâches K01–K10 cochées.</done_when>
<out_of_scope>Push serveur (U-tâche future), SMS de secours (R14).</out_of_scope>
