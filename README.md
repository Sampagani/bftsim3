# bftsim3

Simulateur de bassin biofloc (BFT) pour le tilapia : chimie de l'eau, floc bactérien,
nitrification, croissance des poissons, pilote adaptatif, diagnostic et économie du cycle.

## Installation

```bash
pip install -r requirements.txt
```

## Utilisation

Simulation en ligne de commande à partir d'un scénario YAML :

```bash
python -m bftsim3.app scenario_bftsim.yaml --pilot
```

Tableau de bord (depuis la racine du dépôt) :

```bash
streamlit run bftsim3/dashboard_advanced.py
```

Le tableau de bord cherche `scenario_bftsim.yaml` à la racine du dépôt puis dans `scenarios/`.

## Tests

```bash
python -m pytest -q tests
```

Les tests tournent aussi à chaque push (GitHub Actions, `.github/workflows/tests.yml`).

## Changements à connaître pour un scénario existant

- **Pression atmosphérique** : 101,325 kPa par défaut (niveau de la mer). Indiquer l'altitude du site
  avec `altitude_m` à la racine du YAML ; `altitude_m: 650` redonne l'ancien défaut (93,76 kPa).
- **Alcalinité de terrain** : la saisir dans `init` avec `water.alk_mg_caco3` (mg CaCO3/L) ou
  `water.alk_titree` (meq/L). `water.alk` reste l'alcalinité interne du modèle, qui inclut le phosphate.
- **Paramètres supprimés** : `theta_H`, `T_ref_H` et `TAN_seuil` n'avaient aucun effet ; un YAML qui
  les donne reçoit un avertissement « clé ignorée ».
- **Nouvel état XF** (fibre, état n° 40) : la vitesse d'hydrolyse `bio.k_H_XF` (5,2/j par défaut)
  est à caler sur des données de terrain.
- **Marge** : `net_margin` n'est une marge nette que si le prix des alevins et les frais fixes
  sont renseignés ; sinon le libellé affiché est « Marge sur coûts variables ».

`projet_corrige.md` regroupe tout le code dans un seul fichier, dans l'état de ces corrections.
Il n'est pas mis à jour automatiquement.
