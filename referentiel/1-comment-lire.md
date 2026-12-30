## 1. Comment lire

| Signe | Sens | Nombre |
|---|---|---|
| ✅ | Dans la plage publiée | 103 |
| 🟡 | Proche, ou preuve partielle | 105 |
| ❌ | Hors de la plage publiée | 3 |
| ⬜ | Aucune référence trouvée | 23 |
| ⚙️ | Réglage, saisie ou choix | 141 |
| 📐 | Constante ou convention | 14 |

**Ce que valent les références.** Il y en a cinq sortes :

- **Plage publiée** : chiffre venu d'un **résumé de recherche web**, pas de l'article lu. Avant de changer une valeur, il faut ouvrir l'article et vérifier le chiffre et son unité.
- **Articles lus** : 16 articles fournis en décembre 2026. Les méthodes et les tableaux utiles ont été lus directement (les trois revues, 14 à 16, par passages). C'est la preuve la plus sûre de ce document.
- **Livre, thèses et article lus** : le guide d'Avnimelech, la thèse d'Ekasari et le mémoire de Fougeray (17 à 19), lus par passages, un article d'Avnimelech de 2012 (20), lu en entier, Maas 2021 (21), méthodes, résultats et tableaux, et Lorenzen 2000 (22), partie sur la mortalité. Le mémoire porte sur le sandre, pas sur le tilapia. Sept documents reçus le 28 décembre 2026 s'y ajoutent (23 à 29), lus par passages : voir la partie 2.8.
- **Référentiel consolidé** : formules et tableaux de la version 5.3 du référentiel du projet, preuve notée A à D. Voir la partie 2.7.
- **Référentiel du projet** : l'export « Dashboard administrateur » d'une version antérieure de BFTSim (356 paramètres). Preuve notée de A (forte) à D (faible) par ce référentiel. Ses sources n'ont pas été rouvertes ici.

Parmi les paramètres ⬜, 7 n'ont **aucune mesure publiée directe**, ni sur internet, ni dans les documents fournis (certaines fiches donnent une valeur voisine) : `env.f_sed_denit`, `fish.f_waste_dens`, `fish.edibilite_ALG`, `fish.K_refuge_ALG`, `fish.ADC_DM_EPS`, `fish.ADC_E_EPS`, `fish.ADC_P_EPS`. Leur valeur est à mesurer ou à caler.

Le signe ✅ 🟡 ❌ dépend seulement de la plage trouvée sur internet. Il ne dit pas si le référentiel du projet est d'accord : voir la partie 2.3.

**Ce que veulent dire « au minimum » et « au maximum ».** L'app a été lancée une fois à chaque borne, en changeant **un seul paramètre**. Scénario par défaut : 100 m³, 5 600 poissons de 10 g, 28 °C, 180 jours, précision « Rapide ».

| Scénario témoin | Poids final | Survie | FCR | O₂ minimum | Nitrate final | MES moyennes |
|---|---|---|---|---|---|---|
| Par défaut (carbone au besoin) | 498 g | 96,1 % | 1,17 | 4,6 mg/L | 743 mg/L | 240 mg/L |
| Carbone quotidien | 650 g | 96,3 % | 1,05 | 4,4 mg/L | 173 mg/L | 492 mg/L |

- Un écart de poids sous 0,5 % est noté « aucun effet visible ». Dans un autre bassin (eau neuve, froid, forte densité), le même paramètre peut compter.
- Le scénario par défaut n'utilise pas de carbone : les paramètres du carbone y semblent sans effet. Les plus importants ont aussi été essayés avec carbone quotidien.
- Beaucoup de plages de l'app sont « exploratoires » : la valeur × 0,5 et × 1,5. Elles montrent la sensibilité, **pas ce qui est possible dans la nature**.
