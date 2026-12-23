# Accessibilité (étape 15, P01–P06)

## Audit
- Statique : chaque `Pressable`, image et champ a un rôle et un libellé (relu à la main). Corrigé : la case du code SMS.
- axe-core (WCAG 2.1 A et AA), version web : `CAPTURES_AXE=1 npm run captures -- <dossier>` écrit `axe.md`.
  Premier passage : `docs/captures/etape-15/axe-avant.md`. Après corrections : **aucune violation** sur
  bienvenue, connexion, journée, bassins, outils, profil, bassin (aujourd'hui, plan), bilan, historique, rappels,
  nouvelle simulation, quiz de l'académie, outil NH₃, À propos.

## Corrections faites
| Problème trouvé | Correction |
|---|---|
| Cases, puces, choix : `aria-checked` absent quand la valeur est fausse (RN-web) | `aria-checked` explicite, `checked` au lieu de `selected` |
| Interrupteur : bouton « switch » contenant un 2e interrupteur sans nom | le `Switch` porte le libellé ; le texte reste touchable |
| Barres de progression sans nom | `libelle` (« Tâches du jour faites », « Calcul du plan »…) |
| Pagination de l'accueil | `adjustable` (P02) avec valeur « 2 sur 3 » |
| Tableau du plan, accueil : zone défilable inaccessible au clavier | `focusable` |
| Police à 200 % : onglets coupés, « Historique » débordait | libellés d'onglets non agrandis (comme iOS) ; boutons l'un sous l'autre (`useGrandePolice`) |
| Contrastes sous AA | `docs/CONTRASTES.md` |

## Reste à vérifier sur téléphone
- Parcours TalkBack réel (ordre de lecture, annonces des Toasts, bouton retour Android).
- Police système au maximum sur un vrai Android (le web ne fait qu'imiter `fontScale`).
- Mode plein soleil dehors.
