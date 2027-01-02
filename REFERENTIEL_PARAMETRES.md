# Référentiel des paramètres de BFTSim

Ce fichier faisait 5 170 lignes et personne ne le lisait en entier. Son contenu est découpé,
sans rien changer, dans le dossier [`referentiel/`](referentiel/index.md) : un fichier par
chapitre. Rien n'a été retiré ; la somme des chapitres est mot pour mot l'ancien fichier.

Les programmes qui construisent le guide et le rapport le relisent comme un tout, par
`outils/referentiel.py`. Pour obtenir le référentiel entier en une fois :

```bash
python -c "from outils import referentiel; print(referentiel.texte())" > /tmp/referentiel.md
```

## Les chapitres

| Chapitre | Lignes | Fichier |
|---|---|---|
| 1. Comment lire | 33 | [`referentiel/1-comment-lire.md`](referentiel/1-comment-lire.md) |
| 2. À retenir | 377 | [`referentiel/2-a-retenir.md`](referentiel/2-a-retenir.md) |
| 3. Fiches des paramètres | 1 | [`referentiel/3-fiches-des-parametres.md`](referentiel/3-fiches-des-parametres.md) |
| 3.1 Le bassin et sa conduite | 319 | [`referentiel/3-1-le-bassin-et-sa-conduite.md`](referentiel/3-1-le-bassin-et-sa-conduite.md) |
| 3.2 Aération, gaz et pression | 136 | [`referentiel/3-2-aeration-gaz-et-pression.md`](referentiel/3-2-aeration-gaz-et-pression.md) |
| 3.3 Bactéries du floc (hétérotrophes) | 312 | [`referentiel/3-3-bacteries-du-floc-heterotrophes.md`](referentiel/3-3-bacteries-du-floc-heterotrophes.md) |
| 3.4 Bactéries nitrifiantes | 272 | [`referentiel/3-4-bacteries-nitrifiantes.md`](referentiel/3-4-bacteries-nitrifiantes.md) |
| 3.5 Algues et lumière | 132 | [`referentiel/3-5-algues-et-lumiere.md`](referentiel/3-5-algues-et-lumiere.md) |
| 3.6 Carbone, alcalinité et probiotique ajoutés | 163 | [`referentiel/3-6-carbone-alcalinite-et-probiotique-ajoute.md`](referentiel/3-6-carbone-alcalinite-et-probiotique-ajoute.md) |
| 3.7 Boues du fond, soufre et décanteur | 512 | [`referentiel/3-7-boues-du-fond-soufre-et-decanteur.md`](referentiel/3-7-boues-du-fond-soufre-et-decanteur.md) |
| 3.8 Poisson : appétit et table de ration | 418 | [`referentiel/3-8-poisson-appetit-et-table-de-ration.md`](referentiel/3-8-poisson-appetit-et-table-de-ration.md) |
| 3.9 Poisson : aliment et digestion | 277 | [`referentiel/3-9-poisson-aliment-et-digestion.md`](referentiel/3-9-poisson-aliment-et-digestion.md) |
| 3.10 Poisson : énergie, protéines et croissance | 283 | [`referentiel/3-10-poisson-energie-proteines-et-croissance.md`](referentiel/3-10-poisson-energie-proteines-et-croissance.md) |
| 3.11 Poisson : floc mangé | 337 | [`referentiel/3-11-poisson-floc-mange.md`](referentiel/3-11-poisson-floc-mange.md) |
| 3.12 Poisson : mortalité, urée et stress | 180 | [`referentiel/3-12-poisson-mortalite-uree-et-stress.md`](referentiel/3-12-poisson-mortalite-uree-et-stress.md) |
| 3.13 Aliments par tranche de poids | 156 | [`referentiel/3-13-aliments-par-tranche-de-poids.md`](referentiel/3-13-aliments-par-tranche-de-poids.md) |
| 3.14 Pilote automatique et alertes | 345 | [`referentiel/3-14-pilote-automatique-et-alertes.md`](referentiel/3-14-pilote-automatique-et-alertes.md) |
| 3.15 Prix et énergie | 120 | [`referentiel/3-15-prix-et-energie.md`](referentiel/3-15-prix-et-energie.md) |
| 3.16 Contrôles de terrain (cases à cocher) | 167 | [`referentiel/3-16-controles-de-terrain-cases-a-cocher.md`](referentiel/3-16-controles-de-terrain-cases-a-cocher.md) |
| 4. Variables d'état | 48 | [`referentiel/4-variables-d-etat.md`](referentiel/4-variables-d-etat.md) |
| 5. Constantes et tables écrites dans le code | 62 | [`referentiel/5-constantes-et-tables-ecrites-dans-le-cod.md`](referentiel/5-constantes-et-tables-ecrites-dans-le-cod.md) |
| 6. Comparaison des systèmes (RAS, étangs) | 244 | [`referentiel/6-comparaison-des-systemes-ras-etangs.md`](referentiel/6-comparaison-des-systemes-ras-etangs.md) |
| 6 bis. Les 43 champs du code qui n'ont pas de fiche, et pourquoi | 18 | [`referentiel/6-bis-les-43-champs-du-code-qui-n-ont-pas-.md`](referentiel/6-bis-les-43-champs-du-code-qui-n-ont-pas-.md) |
| 7. Page Stratégie | 23 | [`referentiel/7-page-strategie.md`](referentiel/7-page-strategie.md) |
| 8. Champs de la fiche bassin (app mobile et site) | 44 | [`referentiel/8-champs-de-la-fiche-bassin-app-mobile-et-.md`](referentiel/8-champs-de-la-fiche-bassin-app-mobile-et-.md) |
| 9. Résultats et actions calculés | 47 | [`referentiel/9-resultats-et-actions-calcules.md`](referentiel/9-resultats-et-actions-calcules.md) |
| 10. Liste des références | 204 | [`referentiel/10-liste-des-references.md`](referentiel/10-liste-des-references.md) |

## Les contrôles

Trois outils relisent le code sans le lancer et doivent tous répondre zéro :

```bash
python outils/inventaire.py
```

```bash
python outils/lignes_calcul.py
```

```bash
python outils/verifier_fiches.py
```

Le découpage lui-même se refait avec `python outils/decouper.py`.
