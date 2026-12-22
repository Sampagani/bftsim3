# 07 — Ferme et bassins (`index`, `nouveau`, `profil`)

<context>
`index.tsx` liste les bassins (`lireAvecCache('/moi', '/bassins')`, puces d'état du plan, « Nouveau
bassin »). `nouveau.tsx` construit le formulaire depuis `/api/fiche` (prix et monnaie du
responsable) et envoie `POST /bassins`. `profil.tsx` gère avatar, nom, téléphone, position, carte de
la ferme (repère déplaçable), photos de la ferme. Le résumé de bassin contient `plan.fiche_calage`,
pas encore affiché.
</context>

<read_first>`src/app/index.tsx`, `src/app/nouveau.tsx`, `src/app/profil.tsx`, `src/ui/carte.tsx`, `bftsim3/api.py` (`_resume_bassin`), `bftsim3/ferme.py` (`schema_fiche`, `valider_fiche`).</read_first>

<task>
Améliorer la liste et la création de bassins : badge « calé / non calé », état vide, recherche si
beaucoup de bassins, formulaire en étapes, brouillon gardé hors ligne.
</task>

<constraints>
- Le formulaire reste piloté par `/api/fiche` (aucun champ codé en dur).
- Brouillon dans le stockage local, effacé après création réussie.
- Liste en FlashList seulement si la tâche Q02 est faite ; sinon FlatList.
</constraints>

<steps>
1. Badge calé / non calé depuis `plan.fiche_calage` (+ explication en feuille du bas).
2. État vide illustré avec bouton « Créer mon premier bassin ».
3. `nouveau.tsx` en étapes par `groupe` de champ, barre de progression, brouillon auto-enregistré.
4. Erreurs de validation serveur (422) affichées sous chaque champ.
</steps>

<verification>`npm run verifier` ; test du brouillon (fonction pure).</verification>
<done_when>Tâches I01–I04 cochées.</done_when>
<out_of_scope>Gestion multi-fermes, suppression de bassin côté serveur (R12).</out_of_scope>
