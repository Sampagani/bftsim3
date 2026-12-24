# Tableau de bord web BFTSim

Site Next.js statique. Il affiche seulement : les calculs, les droits et les données sont dans
l'API Python (`/api/dashboard`, `bftsim3/api_dashboard.py`). Connexion Google seulement (Supabase).
Style « Marée » (mêmes jetons que `app-mobile/src/theme.ts`), en français.

Écrans : **Calculs** (choisir un scénario, modifier ses réglages, ses aliments et ses prix, lancer, suivre,
annuler) et
**Résultats** (ouvrir un résultat, en comparer jusqu'à 4 : indicateurs, bilans, courbes, décisions du
pilote, flux de gaz).

## Voir l'écran avec des données inventées (sans serveur ni compte)

    npm install
    npm run dev

puis ouvrir http://localhost:3000/?exemple (en développement seulement, absent du site publié).

## Avec les vraies données

1. Copier `.env.example` en `.env.local` et remplir l'adresse et la clé **publique** Supabase.
2. Supabase → Authentication → URL Configuration → Redirect URLs : ajouter `http://localhost:3000/**`.
3. Serveur Python, à la racine du dépôt, avec `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`,
   `BFTSIM_CORS=http://localhost:3000` et `BFTSIM_ADMINS=<votre adresse Google>` :
   `python -m uvicorn bftsim3.api:app --port 8000`.
   Les calculs avancent seulement si un travailleur tourne : Streamlit ouvert sur la même base, ou
   `BFTSIM_TRAVAILLEUR_API=1` si Streamlit est fermé (jamais les deux : un seul par base).
4. `npm run dev`, puis http://localhost:3000

`npm run build` crée le site dans `out/`.
