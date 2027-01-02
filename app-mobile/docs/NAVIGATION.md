# Navigation (étape 4)

## Arborescence

```
src/app/
  _layout.tsx          pile racine + garde unique (Stack.Protected)
  (auth)/              bienvenue, connexion, lier, completer (hors onglets)
  (onglets)/_layout    barre d'onglets selon le rôle (Tabs, expo-router/js-tabs)
  (onglets)/index      « / » : ouvre le premier onglet du rôle
  bassin/[id] (index, resultat), nouveau écrans de pile, au-dessus des onglets
  dev/                 écrans de développement (catalogue, comptes, erreur)
```

Les groupes `(auth)` et `(onglets)` ne changent pas les adresses : `/connexion`, `/bassins`,
`/bassin/<id>` restent les mêmes, et `bftsim://connexion?serveur=…&code=…` reste valable.

## Onglets selon le rôle (G02, X01)

| Rôle | Onglets |
|---|---|
| éleveur, technicien, connexion par code | Ma journée · Bassins · Accueil (rond du milieu) · Outils · Profil |
| chercheur, administrateur | Projets · Données · Simulations · Profil |

`src/lib/navigation.ts` (`espaceDuRole`, `ongletDeDepart`) décide, avec des tests. Les onglets de
l'autre rôle sont retirés par `Tabs.Protected` : un éleveur qui ouvre `/projets` n'y arrive pas.
Outils, Projets, Données et Simulations sont **provisoires** : ils disent ce qui arrive
et à quelle étape (12, 13, 14). Ma journée (tâches du jour de tous les bassins) a son onglet, et s'ouvre aussi depuis l'accueil.

En développement seulement, la clé `bftsim.dev.role` (AsyncStorage, `localStorage` en web) force un
rôle : c'est ainsi que les captures montrent les onglets chercheur sans compte Google.

## Badge « en retard » (G04)

Un bassin est en retard quand le relevé **d'hier** n'est pas complet : un prélèvement obligatoire
de la veille (liste du serveur, sans les « si fait ») n'a de valeur ni sur le serveur ni dans la file
d'attente. Le badge compte les **bassins** (pas les mesures), affiche « 9+ » au-delà de 9, et Ma
journée liste ce qui manque. Calcul dans `src/lib/retard.ts` (tests), chargement dans
`src/retard.ts` : à l'ouverture, au retour au premier plan, toutes les 10 minutes ; recalcul dès
qu'une saisie entre dans la file. Hors ligne : dernières données en cache.

## Pile et retour (G03, G05)

`bassin/[id]` et `nouveau` sont dans la pile racine : le retour Android revient à l'onglet d'où on
vient. Ouvert directement par `bftsim://bassin/<id>` (ou plus tard une notification), il n'y a pas
d'écran d'avant : le bouton retour ouvre alors l'onglet Bassins (`retourOu`, testé ; capture 03h).
`bftsim://journee` ouvre Ma journée.

**À confirmer sur téléphone** : bouton retour Android matériel, `npx uri-scheme open
bftsim://bassin/F1-BASSIN-NORD --android`, zone sûre du bas (barre gestuelle), flux Maestro
`onglets.yaml` (écrit, non lancé : pas d'émulateur dans le cloud).
