# skill_mastery

Bibliothèque de 21 skills, copiés sans changement le 2 janvier 2027 depuis
https://github.com/adrianhajdin/react-native-lingua (`.agents/skills`, commit `7ddc2029a6051a8e6653b01daae0c29cafdc2a02`, 15 mai 2026).

Ce dossier n'est **pas chargé automatiquement** par Claude. Les skills actifs sont dans `.claude/skills/`.
Pour s'en servir : demander à Claude de lire `skill_mastery/<nom>/SKILL.md`.

| Skills | Origine | Licence | Pour l'app BFTSim |
|---|---|---|---|
| `building-native-ui` | expo/skills | MIT | utile : écrans (version de mai 2026 ; `expo-native-ui`, plus récent, est déjà actif) |
| `native-data-fetching` | expo/skills | MIT | utile : réseau, cache, hors ligne |
| `expo-dev-client`, `expo-deployment`, `expo-cicd-workflows`, `eas-update-insights` | expo/skills | MIT | utile plus tard : APK, publication |
| `upgrading-expo` | expo/skills | MIT | utile lors d'un changement de version d'Expo |
| `expo-api-routes` | expo/skills | MIT | inutile : le serveur est FastAPI |
| `expo-tailwind-setup` | expo/skills | MIT | inutile : l'app n'utilise pas Tailwind |
| `clerk`, `clerk-backend-api`, `clerk-custom-ui`, `clerk-expo-patterns`, `clerk-setup`, `clerk-webhooks` | clerk/skills | MIT (indiquée dans chaque skill) | ne pas suivre : la connexion reste Google par Supabase |
| `stream`, `stream-builder`, `stream-cli`, `stream-docs`, `stream-react-native` | GetStream/agent-skills | Apache 2.0 | service de chat externe, non utilisé |
| `agent` | visionagents.ai | aucune licence trouvée | agents vocaux et vidéo, non utilisé |

`clerk-backend-api` contient des scripts qui lisent une clé secrète Clerk dans `.env` et peuvent
modifier ou supprimer des comptes : ne pas les lancer.
