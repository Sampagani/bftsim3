## 5. Constantes et tables écrites dans le code

Elles ne sont pas réglables dans l'app.

| Constante | Valeur | Place | Origine |
|---|---|---|---|
| Masses molaires C, CO₂, P, N₂ | 12,011 ; 44,01 ; 30,974 ; 28,013 | `chemistry.py:10` | physique |
| Équilibres du CO₂ (K1, K2) et de l'eau | formules | `chemistry.py:50` | Millero 1995 et 2010 |
| Équilibres du phosphate | formules | `chemistry.py:70` | Dickson et al. 2007 |
| Équilibre du borate ; bore 432,6 µmol/kg à 35 g/L | formules | `chemistry.py:86` | Dickson 1990 ; Lee et al. 2010 |
| Densité de l'eau | formules | `chemistry.py:35` | Millero et Poisson 1981 |
| pKa de NH₄⁺ (part de NH₃ libre) | 0,09018 + 2729,92/T | `chemistry.py:229` | formule d'Emerson et al. 1975 (source non écrite dans le code) |
| pKa de l'acide nitreux | 2300/T | `chemistry.py:239` | Anthonisen et al. 1976 (source non écrite dans le code) |
| pKa du H₂S | 7,04 − 0,012 (T − 25) | `chemistry.py:246` | Millero et al. 1988 |
| Oxygène à saturation | formules | `chemistry.py:257` | Benson et Krause 1984 |
| CO₂ à saturation | formules | `chemistry.py:272` | Weiss 1974 |
| Azote à saturation | formules | `chemistry.py:287` | Hamme et Emerson 2004 |
| mg CaCO₃ par équivalent ; NaHCO₃ | 50,04 ; 84,007 g/mol | `engine.py:27` | physique |
| Alcalinité par g d'azote | 1/14 eq, soit 3,57 g CaCO₃ | `fish.py:44` | stœchiométrie ; 3,57 et 7,05 g/g chez Ebeling 2006 |
| Azote des bactéries | 0,0875 g N/g DCO | `states.py:95` | biomasse C₅H₇O₂N |
| Azote des algues | 0,10 g N/g DCO | `states.py:97` | aucune référence écrite |
| Azote du substrat et des EPS | 0,04 g N/g DCO | `states.py:96` | aucune référence écrite |
| Phosphore des bactéries, du substrat, des algues, des EPS | 0,02 ; 0,01 ; 0,0138 ; 0,005 g P/g DCO | `states.py:95` | valeurs courantes des modèles ASM ; aucune référence écrite |
| Carbone de toute matière organique | 0,375 g C/g DCO | `states.py:93` | valeur du glucose (12/32) |
| Table de ration (% du poids par jour) | 1 g : 10 % ; 20 g : 4 % ; 100 g : 3 % ; 250 g : 2 % ; 500 g : 1,5 % | `fish.py:13` | proche de la FAO : 3–5 % à 30 g ; 1,5–2 % au-delà de 250 g |
| Table de protéines | 1 g : 44 % ; 5 g : 40 % ; 20 g : 36 % ; 100 g : 31 % ; 250 g : 28 % | `fish.py:15` | dans les plages publiées (45 % ; 35 % ; 25–32 %) |
| Heures des repas | 2 à 6 repas | `fish.py:19` | choix du projet |
| DCO des sources de carbone | mélasse 0,70 ; farine de blé 1,05 ; son de blé 0,95 ; son de riz 1,15 g/g | `biology.py:26` | aucune DCO publiée trouvée. Par le carbone publié : mélasse 0,6 à 1,0 ; farine 1,2 ; sons 1,15 (calcul : carbone × 2,67) |
| Heure de départ du calcul | 6 h | `engine.py:256` | choix du projet |
| Phosphate de départ | 1,0 mg P/L | `scenario.py:25` | choix du projet |
| Eau neuve (plans de ferme) | bactéries et algues presque nulles | `ferme.py:660` | choix du projet |
| Alcalinité minimum des plans | 100 mg CaCO₃/L | `ferme.py:627` | SRAC 282 : 100 à 250 |
| Plus petite dose de bicarbonate montrée | 5 g/m³ | `ferme.py:628` | choix du projet |
| Oxygène de danger immédiat | 1,0 mg/L | `ferme.py:692` | 0,7–1,6 : gêne forte puis mort |
| Densité « très chargée » | 40 kg/m³ | `ferme.py:693` | maximum 37 à 45 kg/m³ en biofloc |
| Croissance maximale crédible | racine cubique du poids, d'après 79,2 → 813,8 g et 73,6 → 678 g en 24 semaines | `ferme.py:727` | essais des Îles Vierges (SRAC 454 ; USDA-NIFA 0179067) |
| Marges prudente et bonne | −15 % / +5 % de récolte | `ferme.py:696` | exemples, pas des mesures |
| Chute de floc | 50 % | `ferme.py:1011` | choix du projet |
| Boue du fond | 20 kg/m³ | `ferme.py:1410` | choix du projet |
| Mortalité d'alerte | 0,5 % par jour, au moins 5 poissons | `ferme.py:1608` | choix du projet |
| Alerte MES | 1,2 × la cible | `ferme.py:1610` | choix du projet |
| Repères de terrain : O₂ 3 ; NO₂ 2 ; MES 550 ; Imhoff 50 ; CO₂ 20 ; NH₃ 0,08 ; NO₃ 300 ; PO₄ 0,05 | voir ci-contre | `terrain.py:113` | voir les fiches du pilote et `REFERENCES.md` |
| pH et température acceptés | 6,5–8,5 ; 23–32 °C | `terrain.py:126` | pH 6–9 (SRAC 282) ; température 26–32 (optimum) |
| Part de l'azote de l'aliment rejetée | 50 % | `calculatrices.py:24` | Avnimelech 1999 |
| Azote → protéine | 6,25 | `calculatrices.py:26` | convention |
| Chlorure dans la salinité | 0,55 | `calculatrices.py:22` | eau de mer : 0,55 ; sel de cuisine pur : 0,61 |
| Conversion Imhoff → MES | au moins 3 couples, écart ≤ 35 % | `calage.py:84` | choix du projet |

Limites cachées dans les formules :

| Limite | Place | Rôle |
|---|---|---|
| Gaspillage d'aliment limité à 25 % | `fish.py:505` | le gaspillage ne peut jamais dépasser 25 % |
| Digestibilité limitée à 97 % | `fish.py:496` | borne l'effet du probiotique |
| Broutage limité à la moitié du floc par pas de calcul | `fish.py:572` | évite de vider le floc d'un coup |
| Rendement 0,85 à jeun | `fish.py:619` | un poisson qui maigrit perd son énergie à 85 % |
| Mortalité de stress limitée à 1 par jour | `fish.py:671` | borne hors manque total d'oxygène |
| Mort de choc thermique : écart de 4 °C | `fish.py:668` | forme choisie par le projet |
| Ration coupée à 30 % si H₂S haut | `advisor.py:206` | choix du projet |
| Ration réduite de 100 % à 30 % entre 5 et 12 mg/L de nitrite | `advisor.py:204` | choix du projet |
| Ration réduite jusqu'à 50 % si MES hautes | `advisor.py:208` | choix du projet |
| Freins de la nitrification au carré au-delà de la température optimale | `biology.py:371` | forme choisie par le projet |
