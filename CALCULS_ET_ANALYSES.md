# BFTSim3 : calculs, entrées, sorties et analyses

Inventaire tiré du code (décembre 2026), pour les chercheurs et les techniciens. Il suit le
chemin du calcul : ce qu'on entre, ce que le modèle calcule, ce qui sort, les analyses possibles
et les précautions pour interpréter.

---

## 1. Les entrées

### A. Bassin et cycle
- Volume et profondeur d'eau
- Durée du cycle (30 à 365 j)
- Température de l'eau, constante ou imposée jour par jour
- Altitude (elle change la pression, donc la saturation en O₂)
- Lumière, utile seulement si des algues sont modélisées

### B. Poissons et aliment
- Nombre de poissons et poids au jour 0
- Ration en % de la table d'alimentation
- Nombre et heures des repas
- Composition de l'aliment : protéine, lipides, cendres, fibres, humidité, énergie. Plusieurs
  aliments peuvent se succéder selon le poids des poissons : à l'écran, « Mes aliments » et
  « Tranches » (aliment par défaut ou un des siens pour chaque tranche). Énergie digestible non
  donnée : 23,6 × 0,88 × protéine + 39,5 × 0,90 × lipides + 17,2 × 0,73 × glucides (MJ/kg).
- Plafond de floc dans la ration (part du floc broutée par rapport au granulé)
- Paramètres de croissance (bioénergétique) et seuils de mortalité :
  - O₂ critique ;
  - NH₃ libre : 0,15 mg N/L ;
  - NO₂ : 10 mg N/L, seuil relevé par le chlorure ;
  - H₂S libre : 0,03 mg S/L ;
  - températures minimale et maximale.

### C. Conduite du floc et de l'eau
- Carbone : source (mélasse, farine de blé, son de blé, son de riz) et rapport C:N visé. Trois
  modes d'apport, au choix (barre latérale « Apport du carbone », ou `carbon_dosing` dans le
  scénario) :
  - **Continu, réglé par le pilote** (par défaut) : un apport permanent proportionnel à
    l'ammoniac rejeté par les poissons, réduit par le pilote quand l'O₂ baisse. C'est un
    réglage idéal pour le modèle : aucune ferme ne dose ainsi. `carbon_interval_d` > 1 le
    remplace par un apport tous les N jours.
  - **Une fois par jour (méthode classique d'Avnimelech)** : un apport à l'heure choisie
    (13 h par défaut, après le repas de midi), égal à C:N × ammoniac rejeté depuis l'apport
    précédent.
  - **Seulement quand le TAN dépasse un seuil** (2 mg N/L par défaut) : le TAN est contrôlé
    chaque jour à l'heure choisie ; au-dessus du seuil, un apport de C:N × TAN présent dans
    l'eau, sinon rien.
  Le journal des actions donne pour chaque apport le mode et le TAN au moment de l'apport.
  Sources : REFERENCES.md.
- Bicarbonate : pH visé, ou apport imposé
- Aération : capacité k_La et O₂ visé
- Purge du décanteur (case « Purge active ») : elle se règle sur les **MES (TSS)**, c'est-à-dire
  le floc et la matière minérale en suspension. À chaque intervalle de purge, si les MES
  dépassent la cible, le modèle retire juste le volume d'eau chargée de floc qui les ramène à la
  cible (le floc décanté sort concentré × « concentration du floc purgé ») :
  V = volume × (MES − cible) / (c × MES floc + MES algues). Le même volume d'eau claire est remis
  aussitôt. La Synthèse donne l'eau purgée (m³, nombre de purges, part du volume du bassin),
  l'eau renouvelée et l'eau claire ajoutée au total (payée au prix de l'eau).
- Eau claire (« Mon eau ») : analyse du laboratoire, ou valeurs du modèle si elle n'est pas analysée
- Renouvellement d'eau quand les nitrates montent (interrupteur)
- Curage des boues du fond (actif par défaut : 200 g MS/m², vérifié chaque jour) : il retire le
  **sédiment déposé au fond**, que la purge ne touche pas (elle ne retire que les MES en
  suspension). Sans curage, la charge du fond monte sans arrêt (≈ 1,8 kg MS/m² en 180 j au
  scénario par défaut) ; avec lui, elle reste vers 200 g MS/m², avec un petit dépassement en
  fin de cycle, quand l'aliment est au plus haut.
- Sel pour protéger du nitrite (rapport Cl:NO₂)
- Phosphore, si le PO₄ est trop bas
- Ensemencement de floc au démarrage
- Probiotique « entretenu » (case à cocher : effet maintenu tout le cycle, sans dose à saisir),
  avec trois effets réglables : digestion (+4 % de digestibilité), stress (30 % de stress O₂,
  NH₃ et NO₂ en moins sur l'appétit et la mortalité, 65 % de mortalité NH₃ en moins) et eau
  (+12 % de croissance des hétérotrophes par facteur 10 de dose ; nitrifiantes : 0 % par défaut)
- Pannes d'aération : début, fin, part d'air restante

### D. Pilote adaptatif (interrupteur)
Il corrige seul la ration, l'O₂ visé et l'apport de carbone selon l'état de l'eau. Il a une
trentaine de seuils réglables : hypoxie, NH₃, NO₂, MES, densité de poissons, pH, alcalinité,
H₂S, CO₂, etc.

Réglage par défaut (corrigé en décembre 2026) : il ne baisse plus la ration quand le floc est
riche, coupe la ration au-delà de 500 g MS/m³ de MES (ou 1,2 × la MES cible si elle est plus haute) et ne
freine le carbone qu'au-delà de la MES cible. Avant, ces trois règles cumulées coûtaient
environ 80 g par poisson sur 180 jours.

Comparaison faite à ce moment-là, avec du carbone apporté en continu. Depuis, le carbone n'est
donné que si l'ammoniac dépasse un seuil : le scénario par défaut donne **378 g** avec le programme d'aliments FAO, FCR
distribué 1,34, O₂ minimum 4,83 mg/L et marge 805 (180 jours, mesuré le 29/12/2026). Avec l'aliment du
modèle : 430 g, FCR 1,26 et marge 1317. Aucun de ces chiffres n'a encore
été comparé à un vrai bassin.

| | Pilote avant | Sans pilote | Pilote corrigé |
|---|---|---|---|
| Poids final | 575 g | 656 g | 651 g |
| FCR | 1,05 | 0,92 | 0,94 |
| O₂ minimum | 4,6 mg/L | 3,8 mg/L | 4,2 mg/L |
| Marge | 2539 | 2645 | 2767 |

### E. Économie
Prix de l'aliment (par produit), du carbone, du bicarbonate, du sel, de l'électricité, de l'eau,
des alevins et du poisson vendu. Coût fixe par jour.
Chaque compte a sa monnaie (DZD, TND, EUR, USD ; aucune conversion) et ses prix ; ils sont
montrés avant chaque calcul. Un bassin de ferme part de ceux du responsable de la ferme et
garde ceux de son plan.

### F. Calcul numérique
Précision du solveur, pas de temps, fréquence d'enregistrement.

### G. Terrain : ce qu'on mesure dans le bassin
- **Eau** : température, O₂, pH, salinité, CO₂
- **Azote et phosphore** : TAN, NO₂, NO₃, PO₄, alcalinité
- **Floc** : MES, cône Imhoff
- **Poissons** : pesée (poids moyen), morts, comptage et biomasse à la récolte
- **Conduite** : aliment, carbone, bicarbonate, purge, renouvellement, curage, sel, phosphore,
  probiotique
- **Sondes** : fichier de l'enregistreur (O₂, température, pH, salinité toutes les quelques
  minutes). Par jour : minimum, moyenne, maximum, heure du minimum d'O₂, part de la journée
  couverte ; O₂ du jour = minimum, température et pH = moyenne. Courbes sur 24 h comparables à
  la courbe jour et nuit d'une simulation enregistrée.

---

## 2. Les calculs du modèle

### A. 35 grandeurs suivies en continu dans l'eau et au fond
- **Azote** : TAN, NO₂, NO₃, urée, N₂
- **Gaz et équilibre acide-base** : O₂, carbone inorganique (CO₂), alcalinité
- **Matière organique** : dissoute (dont celle du carbone ajouté) et particulaire
- **Bactéries** :
  - hétérotrophes (le floc) ;
  - nitrifiantes : AOB (TAN → NO₂) et NOB (NO₂ → NO₃) ;
  - algues ;
  - EPS (la « colle » du floc) ;
  - matière inerte et minérale.
- **Fond** : sédiment organique et minéral
- **Autres** : PO₄, sel, chlorure, sulfate, H₂S

### B. Les 32 processus biologiques et physiques
- **Floc** : croissance des hétérotrophes sur la matière dissoute et sur le carbone ajouté, mort
  et décomposition, hydrolyse des particules
- **Nitrification** : croissance et mort des AOB et NOB
- **Dénitrification** dans les zones sans oxygène ; **hydrolyse de l'urée**
- **Algues** : photosynthèse (sur NH₄ ou NO₃), mort
- **Gaz** : apport d'O₂ par l'aération, dégazage de l'O₂, du CO₂, du N₂ et du NH₃, absorption de
  CO₂
- **Apports dosés** : carbone, bicarbonate

Chaque processus a son effet sur la température (θ), le ralentissement quand une ressource
manque (Monod), et un arrêt total de la nitrification à 42 °C.

### C. Chimie
- **pH** calculé à chaque pas en résolvant l'équilibre complet : carbonates, ammoniac,
  phosphates, borates, sulfures. La température et la salinité sont prises en compte.
- **Formes toxiques** : NH₃ libre, HNO₂, H₂S libre, CO₂ libre
- **Saturations** en O₂, CO₂ et N₂, selon la température, la salinité et l'altitude
- **Conversion** de l'alcalinité du modèle en alcalinité titrée, comme au labo

### D. Poissons (bioénergétique)
- Appétit selon le poids, la température et l'O₂, en repas aux heures prévues
- Énergie digestible du granulé et du floc brouté, sous le plafond de floc
- Dépense d'entretien, puis croissance limitée par la **protéine** ou par l'**énergie**. Le
  modèle dit laquelle des deux.
- Excrétion d'azote et de phosphore, et fèces vers le floc
- Mortalité = mortalité de fond + stress dû à :
  - l'O₂ bas ;
  - le NH₃ libre (réduit par le probiotique) ;
  - le NO₂ (réduit par le chlorure et, en partie, par le probiotique) ;
  - le H₂S libre ;
  - une température hors plage.

### E. Actions de conduite (automatiques, ou rejouées depuis le terrain)
- Carbone selon le C:N
- Bicarbonate pour tenir le pH
- Purge du décanteur au-delà des MES visées
- Renouvellement d'eau sur les nitrates
- Curage des boues
- Sel selon le NO₂
- Phosphore si le PO₄ est trop bas
- Pannes d'aération

### F. Contrôles de cohérence
- Bilans de masse pour l'azote, le carbone, la DCO, le phosphore, le soufre et la charge
  électrique. La dérive observée est d'environ 10⁻¹⁵, donc rien ne se crée ni ne se perd.
- Comptage des valeurs impossibles (NaN) et des flux coupés au plancher

### G. Économie
- Coût par poste : aliment (détaillé par aliment), carbone, bicarbonate, électricité, eau ajoutée, premier
  remplissage du bassin, sel, alevins, coût fixe
- Chiffre d'affaires, marge nette, coût par kg produit, kWh par kg produit

---

## 3. Les sorties

### A. Courbes dans le temps (une valeur par pas d'enregistrement)
- **Poissons** : poids moyen, nombre, biomasse, densité, aliment, FCR, ration
- **Eau** : O₂ et % de saturation, pH, température, CO₂ libre et saturation, salinité, chlorure
- **Azote** : TAN, NH₃ libre, NO₂, NO₃, azote dissous sans N₂, PO₄
- **Floc** : MES, part minérale, boue au fond (g/m²), H₂S, sulfate
- Niveau de probiotique
- Consignes du pilote : ration, O₂ visé, carbone autorisé
- Flux de gaz : production, consommation et transfert d'O₂ et de CO₂

### B. Bilan de fin de cycle
- **Production** : poids final, biomasse, survie, morts (kg)
- **Efficacité** :
  - FCR distribué, ingéré et biologique ;
  - floc brouté (kg) ;
  - énergie venue du floc et du granulé ;
  - protéine de l'aliment et protéine utile ;
  - énergie du gain ;
  - azote excrété.
- **Intrants consommés** : aliment par produit, carbone, bicarbonate, sel, phosphore, kWh, eau,
  boues purgées et curées
- **Économie** : coûts par poste, chiffre d'affaires, marge, coût/kg, kWh/kg
- **Diagnostic** :
  - facteur limitant dominant et part de chaque limite ;
  - pires valeurs du cycle (O₂ min, NH₃ max, NO₂ max, H₂S max, alcalinité min) ;
  - recommandations écrites.
- **Probiotique** : protection NH₃, poissons épargnés

### C. Traçabilité
- Journal daté de toutes les actions : carbone, purges, renouvellements, curages, sel,
  phosphate, ensemencement, probiotique, pannes
- Export CSV de toutes les courbes
- **Journal économique** : pour chaque simulation lancée et chaque plan de bassin, la monnaie,
  tous les prix, les aliments par tranche, les coûts par poste, le chiffre d'affaires, la marge
  et le coût par kg ; filtres et export CSV

---

## 4. Les analyses possibles

| Analyse | Où | Question à laquelle elle répond |
|---|---|---|
| **Simulation** (9 onglets : Synthèse, Production, Oxygène, Eau & azote, Floc & solides, Actions, Audit, Terrain, Export) | page Simulation | Que se passe-t-il dans ce bassin avec cette conduite ? |
| **Comparer des scénarios** | Comparer | Quel réglage donne la meilleure marge, le meilleur FCR, la plus forte biomasse ? Le tableau met en couleur le meilleur sur 20 indicateurs, superpose les courbes et liste les réglages qui diffèrent. |
| **Sensibilité (tornade)** | Sensibilité | Quel paramètre pèse le plus sur un résultat ? Chaque paramètre est mis au bas puis au haut de sa plage, un à la fois. |
| **Optimisation** | Optimisation | Quels ration, O₂ visé et MES cible maximisent la marge, sans dépasser les limites sanitaires (O₂ ≥ 3,5, NH₃ ≤ 0,08, NO₂ ≤ 2, H₂S, densité ≤ 35 kg/m³) ? Elle peut partir de plusieurs points de départ. |
| **Calage par blocs** | Calage | Quelles valeurs de paramètres font coller le modèle à vos mesures ? Trois blocs : croissance, nitrification, solides. Le résultat donne l'écart (RMSE) par grandeur et les courbes « modèle contre mesures ». |
| **Expérience jumelle** | Calage | Un paramètre est-il identifiable avec vos mesures ? On cale sur des données inventées dont on connaît la vraie valeur, et on regarde si le calage la retrouve. |
| **Fiche de calage** | Calage, puis Fermes | Garder un calage validé et l'appliquer aux plans d'une ferme |
| **Plan de ferme et suivi** | Fermes, Suivi, app mobile | Le bassin réel suit-il le plan ? Écarts de poids et d'aliment, protocole de mesure respecté, alertes, rappels |
| **Check-list terrain** | Check-list | Audit des observations terrain contre les seuils du pilote |

---

## 5. Pour interpréter honnêtement

1. **Les résultats ne sont pas encore calés.** Tant qu'il n'y a pas de mesures réelles, ils
   montrent des **tendances et des comparaisons**, pas des chiffres à garantir. Comparer deux
   scénarios est plus fiable que lire un chiffre absolu.
2. **La fourchette est grossière.** Les plans de ferme montrent trois marges (prudente, prévue,
   bonne) obtenues en changeant quelques prix et quantités : des exemples, pas une probabilité.
   Voir aussi la page « Ce que le modèle ne sait pas ».
3. **La croissance a une faiblesse connue**, signalée dans les recommandations :
   - l'énergie du gain (6,3 kJ/g) et l'entretien (70 kJ/kg⁰·⁸/j) suivent les valeurs publiées, mais
     le floc mangé reste incertain et peut donner un poids trop élevé ;
   - a_ED se compense avec le plafond de floc et ne peut pas être calé sur des pesées seules.
4. **Le probiotique** a trois effets (digestion, stress, qualité de l'eau). Les études
   montrent des gains réels mais variables selon la souche, la dose et le système ; en biofloc
   à forte densité, un essai n'a vu qu'un meilleur FCR. Les valeurs par défaut sont donc
   prudentes (sur 120 j : poids +6 %, FCR −2,5 %) et réglables dans « Probiotique ».
   « 0 poisson épargné » reste normal dans un bassin bien conduit.
5. **Le diamètre du floc** est réservé dans le modèle, mais aucun calcul ne l'utilise.
6. **La qualité du calage dépend des mesures** : l'aliment noté chaque jour, une vraie MES par
   semaine (l'Imhoff seul ne suffit pas), du TAN et du NO₂ au moins 3 fois par semaine.
