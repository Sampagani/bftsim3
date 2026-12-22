# testID stables (D05)

Noms utilisés par les flux Maestro (`maestro/`) et les tests. Les renommer casse les flux.

| Écran | testID |
|---|---|
| Connexion | `connexion-serveur`, `connexion-serveur-modifier`, `connexion-google`, `connexion-code-ouvrir`, `connexion-code`, `connexion-valider`, `connexion-lien-confirmer`, `connexion-lien-annuler` |
| Compléter le profil | `completer-pays-DZ`, `completer-pays-TN`, `completer-pays-autre`, `completer-numero`, `completer-envoyer`, `code-sms`, `completer-verifier`, `completer-renvoyer`, `completer-continuer`, `completer-plus-tard` |
| Relier la ferme | `lier-code`, `lier-valider`, `lier-autre-compte` |
| Ma journée | `journee-progression`, `journee-urgence`, `journee-bilan`, `tache-<bassin>-<id>`, `fait-<bassin>-<id>` (rond « Fait ») |
| Bassins | `calage-<bassin>` (badge), `bassins-premier` (état vide) |
| Nouveau bassin | `nouveau-etape`, `nouveau-suivant`, `nouveau-precedent`, `nouveau-creer`, `fiche-<cle>` |
| Détail du bassin | `detail-calage`, `mesure-<cle>`, `jour-nh3`, `jour-alerte-seuil`, `jour-enregistrer`, `plan-resultat`, `plan-relancer` (plan en échec), `relancer-confirmer`, `relancer-annuler`, `plan-semaine-en-cours`, `courbes-periode-<7\|30\|tout>`, `courbe-point-<i>`, `courbe-valeur` |
| Résultat prévu | `resultat-recolte`, `resultat-survie`, `resultat-fcr` |
| Onglets | `onglet-journee`, `onglet-bassins`, `onglet-outils`, `onglet-profil` ; chercheur : `onglet-projets`, `onglet-donnees`, `onglet-simulations` |
| Profil | `profil-sortie` (code : changer de code), `profil-role-eleveur`, `profil-role-technicien`, `profil-role-chercheur`, `profil-sortie`, `profil-supprimer`, `suppression-confirmer`, `suppression-annuler` |
| Déconnexion | `sortie-confirmer`, `sortie-annuler` |
| Bandeau du journal | `journal-attente`, `journal-envoyer`, `journal-refus`, `journal-corriger`, `journal-abandonner` |
| Bassin, jour | `mesure-<clé>` (un champ par mesure), `jour-enregistrer` |

Règle : `Button`, `Choix` et `Confirmer` acceptent `testID` ; `Choix` et `Confirmer` le
déclinent (`<testID>-<clé>`, `<testID>-confirmer`, `<testID>-annuler`).
