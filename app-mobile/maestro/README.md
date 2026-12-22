# Flux Maestro

Essais de bout en bout sur Android (tâche D05). Ils ne tournent pas dans le cloud de Claude
(pas d'émulateur) : à lancer sur la machine de l'utilisateur, avec Maestro installé
(https://maestro.dev) et un build de développement de l'app.

| Flux | Ce qu'il vérifie |
|---|---|
| `connexion-code.yaml` | adresse du serveur, code d'accès, onglets, liste des bassins, déconnexion confirmée |
| `onglets.yaml` | les quatre onglets éleveur, un bassin en pile et le retour Android, lien `bftsim://journee` |
| `connexion-code-seule.yaml` | sous-flux de connexion (utilisé par `onglets.yaml`) |

Les `testID` des écrans de connexion sont listés dans `docs/TESTID.md`.
