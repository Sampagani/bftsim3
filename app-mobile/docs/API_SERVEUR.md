# API du serveur BFTSim pour l'app (étape 8)

Toutes les routes sont sous `/api`. Elles demandent `Authorization: Bearer <code ou jeton Supabase>`.
Un bassin d'une autre ferme répond 404 (ou « bassin inconnu » dans le journal), comme s'il n'existait pas.
Les types TS viennent de `openapi.json` (`npm run types`). Leurs alias sont dans `src/api.ts`.

## Plan versionné

- `GET /bassins/{b}/plan` → `{plan, contenu, mise_en_eau}` :
  - `plan.version` est le rang du plan parmi ceux du bassin (1, 2…). Il augmente à chaque nouveau plan, par exemple une relance après échec.
  - Un plan prêt est figé : même version, même contenu.
- `GET /bassins/{b}/plan?depuis_version=N` → **304 sans corps** si le plan prêt est toujours la version N.
- `contenu.taches[j]` donne les tâches du jour `j`. Elles sont dérivées des consignes à la lecture et ne sont pas stockées.

## Tâche

```json
{"id": "repas-08:00", "moment": "matin", "heure": "08:00", "type": "repas",
 "titre": "Repas de 08:00", "quantite": 1.79, "unite": "kg",
 "pourquoi": "Ration du plan : le pilote l'ajuste…", "cles": []}
```

- `type` vaut `mesures`, `repas`, `apport` ou `releve`. `moment` vaut `matin`, `midi` ou `soir`.
- `cles` liste les mesures qui disent que la tâche est faite.
- L'`id` est stable et identique à celui de `src/lib/maJournee.ts`. Les valeurs possibles sont :
  - `mesures-matin`, `pesee` et `releve-soir` ;
  - `repas-HH:MM` ;
  - `apport-<quantité de la consigne>` ;
  - `apport-probiotique`.
- `pourquoi` reprend les déclencheurs du pilote et des régulateurs (`ferme.POURQUOI`, d'après `catalogue.ACTIONS`). Il n'ajoute aucun calcul.
- La journée d'un bassin (`/bassins/{b}/jour/{j}`, `/bassins/{b}/aujourdhui`) porte aussi `taches` et `plan.version`.

## Journée de la ferme

`GET /journee` → `{date, bassins: [{bassin, nom, journee}]}`, avec la journée du jour de chaque bassin et ses messages.

## Journal par lots

`POST /journal` avec `{"entrees": [{uuid, type, bassin, jour, corps}]}` (200 entrées au plus) :

| type | corps | effet |
|------|-------|-------|
| `mesure` | `{valeurs: {cle: nombre\|null}, remarque?}` | tables terrain (tableau de bord, calage) |
| `tache` | `{tache: id, etat: fait\|defait\|plus_tard\|annule, quantite?, unite?, motif?, jusqu_a?, par?}` | gardée au journal (« defait » : retour à « à faire », J02) |
| `bilan` | `{morts?, observations?}` | mesure `morts` + remarque « Bilan du soir : … » (ajoutée, sans écraser) |
| `message` | `{message: id, statut: lu\|fait, reponse?}` | suite au message du conseiller (`jour` facultatif) |

La réponse est `{acceptees: [uuid], doublons: n, refusees: [{uuid, motif}]}` :

- Chaque entrée est jugée seule.
- Un `uuid` déjà reçu n'est pas rejoué. Il figure quand même dans `acceptees`, pour que le téléphone le retire de sa file, et il est compté dans `doublons`.
- Une entrée refusée n'est pas gardée. Une fois corrigée, elle peut être renvoyée avec le même `uuid`.
- Les motifs possibles sont :
  - valeur hors bornes physiques ;
  - bassin inconnu ;
  - jour hors cycle ou futur ;
  - type ou état inconnu ;
  - bilan vide ;
  - jour manquant.

## Historique d'un bassin

`GET /bassins/{bassin}/journal?type=&jour=` : entrées reçues par le serveur pour ce bassin (tous les téléphones
de la ferme), les plus récentes d'abord, 500 au plus. Chaque entrée : `{uuid, type, bassin, jour, corps, par, recu_le}`
(modèle `EntreeRecue`). Type inconnu → 422 ; bassin d'une autre ferme → 404. L'app y ajoute les entrées de ce
téléphone pas encore envoyées (`src/lib/historique.ts`).

## Seuils

- `GET /mesures` : chaque grandeur qui a un repère porte `seuil: {bas, haut, texte, source}`.
- `GET /reperes` : les repères seuls, avec leur `source`.
- La source unique est `terrain.REPERES`, `PH_PLAGE` et `SOURCES_REPERES`. Ce sont les mêmes seuils que les alertes du serveur.

## Tests

- `tests/test_api_journal.py` couvre :
  - accès refusé sans jeton ;
  - autre ferme ;
  - cas nominal ;
  - doublons ;
  - motifs de refus ;
  - 304 ;
  - version.
- `tests/test_modeles_api.py` vérifie que le JSON est le même avec et sans modèles.
