# testID stables (D05)

Noms utilisés par les flux Maestro (`maestro/`) et les tests. Les renommer casse les flux.

| Écran | testID |
|---|---|
| Connexion | `connexion-serveur`, `connexion-serveur-modifier`, `connexion-google`, `connexion-code`, `connexion-valider`, `connexion-lien-confirmer`, `connexion-lien-annuler` |
| Compléter le profil | `completer-pays-DZ`, `completer-pays-TN`, `completer-pays-autre`, `completer-numero`, `completer-envoyer`, `code-sms`, `completer-verifier`, `completer-renvoyer`, `completer-continuer`, `completer-plus-tard` |
| Compte pas encore relié | `lier-reessayer`, `lier-autre-compte`, `lier-chercheur` |
| Accueil | `accueil-taches`, `accueil-tache`, `accueil-fait`, `accueil-actions`, `accueil-defaire`, `accueil-urgence`, `accueil-quoi-faire`, `accueil-alertes`, `accueil-mesurer`, `accueil-courbes`, `accueil-plan`, `accueil-nouveau`, `accueil-voir-tout`, `accueil-bassin-<bassin>`, `choix-<bassin>` |
| Ma journée | `journee-progression`, `journee-urgence`, `journee-bilan`, `tache-<bassin>-<id>`, `fait-<bassin>-<id>` (rond « Fait »), `actions-<bassin>-<id>` (autres actions), `suite-<bassin>-<id>` |
| Feuille d'une tâche | `feuille-pourquoi`, `feuille-quantite`, `feuille-fait`, `feuille-defaire`, `feuille-saisir`, `feuille-plus-tard-<1h\|3h\|soir>`, `feuille-annuler`, `motif-<motif>`, `motif-autre`, `feuille-annuler-confirmer` |
| Bilan du soir | `bilan-morts`, `bilan-comportement-<puce>`, `bilan-eau` (ouvre la liste), `bilan-eau-<couleur>`, `bilan-photo-camera`, `bilan-photo-galerie`, `bilan-note`, `bilan-envoyer`, `bilan-deja` |
| Historique | `historique-resume`, `historique-type` et `historique-jour` (ouvrent la liste), `historique-type-<tout\|tache\|mesure\|bilan\|message>`, `historique-jour-<tous\|j>`, `historique-<uuid>` |
| Mes bassins | `bassin-<bassin>`, `bassins-nouveau`, `bassins-premier` (état vide) |
| Bienvenue | `bienvenue-precedent`, `bienvenue-suivant`, `bienvenue-pagination` |
| Nouveau bassin | `nouveau-etape`, `nouveau-suivant`, `nouveau-precedent`, `nouveau-creer`, `fiche-<cle>`, `fiche-<cle>-<option>` |
| En haut de chaque écran du fermier | `haut-alertes`, `haut-reglages` |
| Détail du bassin | `detail-mesurer`, `detail-bilan`, `detail-historique`, `detail-courbes`, `detail-plan`, `detail-resultat`, `detail-archiver`, `bassin-aliment`, `detail-calage` (écran « Le plan »), `plan-resultat`, `plan-relancer` (plan en échec), `relancer-confirmer`, `relancer-annuler`, `plan-semaine-en-cours` |
| Courbes | `courbes-titre`, `courbes-barre`, `courbes-page`, `courbes-precedent`, `courbes-suivant`, `courbes-periode`, `courbes-zoom-plus`, `courbes-zoom-moins`, `courbe-zone`, `courbe-valeur`, `courbes-mesurer`, `courbes-comprendre`, `comprendre-precedent`, `comprendre-suivant`, `comprendre-fermer` |
| Mesurer | `mesurer-etape`, `mesurer-precedent`, `mesurer-suivant`, `mesurer-terminer`, `mesurer-comment`, `comment-page`, `comment-precedent`, `comment-suivant`, `comment-fermer`, `mesurer-ajout` et `mesurer-ajout-<cle>`, `mesurer-remarque`, `mesurer-quitter-confirmer`, `mesurer-quitter-annuler`, `mesure-<cle>`, `jour-nh3`, `jour-alerte-seuil`, `jour-chute-floc`, `jour-doute-confirmer`, `jour-doute-annuler`, `jour-enregistrer` |
| Résultat prévu | `resultat-recolte`, `resultat-survie`, `resultat-fcr` |
| Onglets | `onglet-accueil`, `onglet-journee`, `onglet-bassins`, `onglet-outils`, `onglet-profil` ; chercheur : `onglet-projets`, `onglet-donnees`, `onglet-simulations` |
| Rappels | `profil-rappels`, `rappels-prevus`, `rappels-type-<repas\|mesures\|probiotique\|bilan\|plus_tard>`, `rappels-heureMesures`, `rappels-heureProbiotique`, `rappels-heureBilan`, `rappels-nuit`, `rappels-nuit-debut`, `rappels-nuit-fin`, `rappels-autoriser`, `rappels-reglages-tel` ; détail du bassin : `jour-chute-floc` |
| Profil | `profil-sortie` (code : changer de code), `profil-role-eleveur`, `profil-role-technicien`, `profil-role-chercheur`, `profil-sortie`, `profil-supprimer`, `suppression-confirmer`, `suppression-annuler` |
| Déconnexion | `sortie-confirmer`, `sortie-annuler` |
| Bandeau du journal | `journal-attente`, `journal-envoyer`, `journal-details`, `journal-details-refus`, `journal-refus`, `journal-corriger`, `journal-abandonner` |
| Données en attente | `attente-resume`, `attente-dernier-envoi`, `attente-envoyer`, `attente-<uuid>`, `attente-corriger-<uuid>`, `attente-abandonner-<uuid>` ; Ma journée : `journee-hors-ligne` |
| Bassin, jour | `mesure-<clé>` (un champ par mesure), `jour-enregistrer` |
| Projets (chercheur) | `projets-nouveau`, `projet-code-<id>` ; nouveau : `projet-titre`, `projet-objet`, `projet-creer` ; projet : `projet-code`, `projet-partager-code`, `projet-fermes-resume`, `projet-voir-donnees`, `projet-chercheur-adresse`, `projet-chercheur-ajouter`, `projet-clore`, `projet-clore-dialogue-confirmer`, `projet-clore-dialogue-annuler` |
| Données (chercheur) | `donnees-projet-<id>`, `donnees-ouvrir`, `donnees-resume`, `donnees-variable-<variable>`, `donnees-bassin-<alias>`, `donnees-export`, `donnees-dictionnaire` |
| Partage (éleveur) | `profil-partage`, `partage-code`, `partage-rejoindre`, `partage-etat-<projet>`, `partage-accepter-<projet>`, `partage-retirer-<projet>`, `partage-quitter-<projet>`, `partage-quitter-dialogue-confirmer`, `partage-acces-<id>` ; Relier : `lier-chercheur` |
| Simulations (chercheur) | `simulations-nouvelle`, `simulations-comparer`, `simulations-choix-<id>`, `simulations-voir-comparaison`, `simulation-<id>` ; nouvelle : `scenario-<id>`, `reglage-<clé>`, `reglage-<clé>-moins`, `reglage-<clé>-plus`, `simulation-lancer` ; résultat : `simulation-progression`, `simulation-annuler`, `simulation-tous`, `serie-<clé>`, `simulation-export`, `simulation-comparer`, `simulation-references` ; comparaison : `comparer-ligne-<clé>`, `comparer-serie-<clé>` |
| Stratégie, références | `strategie-postes-<système>` ; `references-cherche` |
| Essais (chercheur) | projet : `projet-nouvel-essai` ; nouveau : `essai-ouvrir`, `essai-temoin-<alias>`, `essai-traite-<alias>`, `essai-variable-<variable>`, `essai-debut`, `essai-fin`, `essai-enregistrer` ; essai : `essai-analyser`, `essai-supprimer` |
| Outils | onglet : `outils-<cle>` (nh3, ration, carbone, sel, mes), `academie-<id>`, `academie-badges` ; calculatrice : `outil-<champ>`, `outil-<choix>-<valeur>`, `outil-resultat`, `outil-chiffre`, `outil-effacer` |
| Académie | `mission-commencer`, `mission-etat`, `mission-situation`, `mission-choix-<id>`, `mission-retour`, `mission-suite`, `mission-score`, `mission-quiz`, `mission-rejouer`, `quiz-<question>-<réponse>`, `quiz-valider`, `quiz-score`, `quiz-fin` |

Règle : `Button`, `Choix` et `Confirmer` acceptent `testID` ; `Choix` et `Confirmer` le
déclinent (`<testID>-<clé>`, `<testID>-confirmer`, `<testID>-annuler`).
