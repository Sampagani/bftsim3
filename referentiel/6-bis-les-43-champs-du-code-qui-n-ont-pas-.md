## 6 bis. Les 43 champs du code qui n'ont pas de fiche, et pourquoi

Le code compte 455 champs de classe. 412 ont une fiche. Les 43 qui n'en ont pas ne sont pas des
réglages : ce sont des boîtes qui transportent un résultat, ou des cases d'écran. Chacun est listé
ici, pour que rien du code ne reste sans décision.

| Classe et fichier | Champs | Pourquoi aucune fiche |
|---|---|---|
| `RunResult` (`engine.py`) | `action_log`, `clipped_fish_flux`, `closure_residual`, `feed_ts`, `gas_flux`, `inputs_used`, `mass_injected`, `n_ts`, `pilot_ts`, `probiotic_ts`, `ration_ts` | **Résultats de la simulation**, pas des entrées. Ce sont les séries que le moteur remplit pendant le calcul : aliment jour par jour, azote, gaz échangés, écart de bilan de masse. Rien à régler, rien à sourcer. |
| `ScenarioConfig` (`scenario.py`) | `bio`, `eco`, `env`, `farm_checks`, `fish`, `init`, `makeup`, `outages`, `pilot`, `warnings` | **Des boîtes qui contiennent d'autres réglages.** `bio` contient les 90 paramètres bactériens, `fish` les 146 du poisson, et ainsi de suite. Les fiches sont sur ce qu'elles contiennent, pas sur la boîte. |
| `Champ` (`ferme.py`, `eaux.py`) | `aide`, `choix`, `dv`, `facteur`, `maxi`, `mini`, `pas`, `unite`, `utilise` | **La description d'une case d'écran** : son unité, son pas, son texte d'aide, ses bornes de saisie. C'est de la présentation, pas du modèle. |
| `Mesure` (`terrain.py`) | `aide`, `cle_calage`, `facteur_calage`, `pas` | Même chose pour les mesures de terrain : comment la case est affichée et à quel paramètre elle se rattache. |
| `CycleDiagnostic` (`advisor.py`) | `max_h2s_free_mgS_L`, `min_alk_titree_eq_m3` | **Deux résultats de diagnostic** : le pire H₂S libre et la plus basse alcalinité titrée du cycle. Le moteur les calcule, personne ne les entre. Les seuils qui servent à les juger, eux, ont leurs fiches. |
| `Resultat`, `Reference` (`systemes.py`) | `bicarbonate_kg`, `details`, `melasse_kg`, `rendement_t_ha` | **Sorties de la page de comparaison** : ce que chaque système consomme et produit, une fois le calcul fait. |
| `FishParams.feeds`, `FishExchange.limiting_nutrient` | | `feeds` est la **liste des aliments** du programme, décrite au chapitre 3.13 ; `limiting_nutrient` dit **lequel des nutriments a limité la croissance** ce jour-là : c'est une réponse du calcul. |
| `Exemple.curseurs` (`scenarios_exemples.py`) | | Les positions de curseur d'un scénario d'exemple, c'est-à-dire des valeurs déjà fichées ailleurs, rangées pour l'affichage. |

**Donc : 455 champs, 412 fiches, 43 décisions écrites, 0 champ laissé sans réponse.**
