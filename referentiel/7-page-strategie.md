## 7. Page Stratégie

Paramètres nationaux et économiques, sans effet sur la simulation du bassin.

| Paramètre | Valeur | Unité | Source |
|---|---|---|---|
| `production_actuelle_t` : Production actuelle | 7 000 | t/an | Ministère, tilapia 2023 (d'autres articles : 250 à 500 t) |
| `annee_actuelle` : Année de ce chiffre de production | 2023 | — | Chiffre du ministère pour 2023 ; la trajectoire part de cette année |
| `objectif_court_t` : Objectif à court terme | 20 000 | t/an | APS, mai 2026 : plus de 20 000 t en 2027 |
| `annee_court` : Année de l'objectif court | 2027 | — | APS, mai 2026 |
| `objectif_long_t` : Objectif à long terme | 40 000 | t/an | Ministre, oct. 2024 : 40 000 t en eau douce en 2030 |
| `annee_long` : Année de l'objectif long | 2030 | — | Ministre, oct. 2024 |
| `prix_vente_da_kg` : Prix de vente | 650 | DA/kg | Ministère 2024 : 600 à 700 DA/kg |
| `prime_da_kg` : Prime à la production | 50 | DA/kg | Prime tilapia depuis janvier 2024 |
| `capacite_usine_t` : Capacité d'une usine d'aliment | 6 000 | t/an | Usine d'Aïn Oussara, 6 000 t/an annoncées |
| `habitants_m` : Population | 47 | millions | Hypothèse (ordre de grandeur) |
| `taux_interet_pct` : Taux d'intérêt du crédit d'investissement | 6 | %/an | Hypothèse (taux bancaire courant ; 0 pour un prêt ANADE non rémunéré) |
| `entretien_pct` : Entretien et réparations | 2 | % de l'investissement par an | Hypothèse (valeur courante des budgets d'élevage) |
| `salaire_mensuel_da` : Salaire mensuel d'un ouvrier | 36 000 | DA/mois | Hypothèse : 1,5 × SNMG ; SNMG 24 000 DA depuis janvier 2026 (décret 26-01) |
| `charges_sociales_pct` : Charges sociales de l'employeur | 26 | % du salaire | CNAS, part patronale |
| `jours_vide` : Jours de vide entre deux cycles | 15 | jours | Hypothèse : vidange, nettoyage, désinfection et remise en eau. Les cycles par an sont limités à 365 / (durée du cycle + jours de vide) |

Les prix détaillés des intrants et de l'investissement sont dans `strategie.py` (`INTRANTS_DEFAUT`, `FIXES_DEFAUT`, `AUTRES_INVEST_DEFAUT`), chacun avec sa source ou la mention « hypothèse ».
