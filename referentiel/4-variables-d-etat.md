## 4. Variables d'état

Ce sont les grandeurs que l'app calcule à chaque pas. On n'y fixe qu'une valeur de départ (section `init:` du scénario). Elles sont définies dans `states.py`.

| Variable | Unité | Sens | Départ | Repère | Si trop bas | Si trop haut | Code |
|---|---|---|---|---|---|---|---|
| `TAN` | mg N/L | Azote ammoniacal total (NH₄⁺ + NH₃) | 0,5 | Agir sur le NH₃ libre, pas sur le TAN seul | bon signe ; les algues et le floc peuvent manquer d'azote | le NH₃ libre monte, surtout si le pH est haut : appétit puis mortalité | `states.py:19` |
| `NO2` | mg N/L | Nitrite | 0,1 | Alerte 2 ; LC50 8 mg N/L (91 g) | bon signe | sang brun, appétit réduit ; le sel protège | `states.py:20` |
| `NO3` | mg N/L | Nitrate | 5 | Ne pas dépasser 500 | normal avec beaucoup de carbone | stress chronique ; il faut renouveler l'eau. **Aucun effet sur le poisson dans le modèle**, seulement une alerte | `states.py:21` |
| `O2` | mg O₂/L | Oxygène dissous | 6 | > 5 conseillé ; gêne < 3 ; danger < 1 | appétit réduit, puis mort ; nitrification freinée | aucun gain au-delà de 5–6, électricité perdue | `states.py:22` |
| `ALK` | meq/L (modèle) | Alcalinité, phosphore compris ; × 50 ≈ mg CaCO₃/L | 4 | 100 à 250 mg CaCO₃/L | pH instable, nitrification bloquée | bicarbonate gaspillé, pH plus haut donc plus de NH₃ | `states.py:23` |
| `DIC` | g C/m³ | Carbone minéral dissous (CO₂ + bicarbonates) | 48 | — | pH haut, algues et nitrifiantes freinées | CO₂ élevé et pH bas | `states.py:24` |
| `SS` | g DCO/m³ | Matière organique dissoute, vite consommée | 0 | — | bactéries affamées | consomme l'oxygène | `states.py:25` |
| `SMEL` | g DCO/m³ | Mélasse dissoute pas encore consommée | 0 | — | normal | forte baisse d'oxygène à prévoir | `states.py:26` |
| `XH` | g DCO/m³ | Bactéries vivantes du floc | 425 | — | peu d'ammoniac capté | plus d'oxygène consommé, plus de MES | `states.py:27` |
| `XS` | g DCO/m³ | Matière organique en particules (fèces, bactéries mortes) | 110 | — | peu de réserve | boues, oxygène consommé | `states.py:28` |
| `XF` | g DCO/m³ | Partie fibreuse des fèces, sans azote ni phosphore | 0 | — | — | MES plus hautes | `states.py:62` |
| `XALG` | g DCO/m³ | Algues | 35 | Alerte au-delà de 45 % du floc | peu d'effet sous serre | pH et oxygène varient beaucoup entre jour et nuit | `states.py:29` |
| `XAOB` | g DCO/m³ | Bactéries ammoniac → nitrite | 10 | — | eau neuve : pic d'ammoniac | nitrification rapide, alcalinité consommée | `states.py:30` |
| `XNOB` | g DCO/m³ | Bactéries nitrite → nitrate | 10 | — | eau neuve : pic de nitrite | nitrite bas | `states.py:31` |
| `XI` | g DCO/m³ | Matière inerte, jamais dégradée | 0 | — | — | s'accumule jusqu'à la purge | `states.py:32` |
| `XEPS` | g DCO/m³ | Colle du floc (exopolymères) | 140 | 7 à 40 % de la matière volatile | floc qui se défait | floc visqueux | `states.py:49` |
| `XMIN` | g/m³ | Matière minérale (cendres) dans l'eau | 0 | 15 % du floc dans une étude | — | MES plus hautes sans valeur nutritive | `states.py:38` |
| `N2` | mg N/L | Azote gazeux dissous | 0 | Saturation | — | sursaturation (maladie des bulles) | `states.py:33` |
| `UREA` | mg N/L | Urée | 0 | — | — | réserve d'ammoniac à venir | `states.py:34` |
| `PO4` | mg P/L | Phosphate | 1 | Minimum du projet 0,05 | bactéries et nitrification bloquées | rejets plus polluants | `states.py:35` |
| `SAL` | g/m³ | Salinité (1 000 = 1 g/L) | 0 | — | peu de protection contre le nitrite | moins d'oxygène dissous | `states.py:36` |
| `CL` | mg/L | Chlorure | 0 | 9 à 10 fois le nitrite (N) | nitrite plus toxique | — | `states.py:37` |
| `SO4` | mg S/L | Sulfate | 6,676 | — | peu de H₂S | H₂S possible si le fond manque d'oxygène | `states.py:47` |
| `H2S` | mg S/L | Sulfure total ; la forme libre est toxique | 0 | Limite 0,002 ; LC50 0,02–0,05 mg/L libre | bon signe | mort rapide, surtout à pH bas | `states.py:48` |
| `XSED` | g DCO/m³ | Boue organique au fond (par m³ d'eau) | 0 | 60 g DCO/m² (projet) | fond propre | fond sans oxygène, H₂S | `states.py:45` |
| `XSED_MIN` | g/m³ | Boue minérale au fond | 0 | 200 g/m² au total (projet) | — | volume perdu, curage | `states.py:46` |
| `DEPTH` | m | Profondeur d'eau | 1,2 | — | dépôts plus concentrés | échanges avec l'air plus faibles | `states.py:40` |
| `HOUR` | h | Heure du jour | 6 | — | — | — | `states.py:41` |
| `TEMP` | °C | Température de l'eau | 28 | 26–32, bornes de l'app 23–32 | appétit et digestion lents | moins d'oxygène, NH₃ plus toxique | `states.py:42` |
| `PAR` | W/m² | Lumière utile aux algues | 0 | 125 : saturation publiée | pas d'algues | plus d'algues | `states.py:43` |
| `AER_MULT` | — | Marche de l'aération (1 = normal, 0 = panne) | 1 | 1 | panne : oxygène à zéro en peu de temps | aération renforcée | `states.py:59` |
| `CXH` | g DCO/m³ | Bactéries dans le décanteur | 0 | — | — | décanteur plein | `states.py:51` |
| `CXS` | g DCO/m³ | Matière organique dans le décanteur | 0 | — | — | décanteur plein | `states.py:52` |
| `CXALG` | g DCO/m³ | Algues dans le décanteur | 0 | — | — | décanteur plein | `states.py:53` |
| `CXI` | g DCO/m³ | Matière inerte dans le décanteur | 0 | — | — | décanteur plein | `states.py:54` |
| `CXMIN` | g/m³ | Matière minérale dans le décanteur | 0 | — | — | décanteur plein | `states.py:55` |
| `DFLOC` | µm | **Réservé** : taille du floc. Lue par aucun calcul (le calcul utilise `fish.d_floc_um`) | 200 | 74–119 publié | aucun | aucun | `states.py:50` |
| `TAIR` | °C | **Réservé** : température de l'air. Aucun calcul ne la lit | 26 | — | aucun | aucun | `states.py:56` |
| `SOLAR` | W/m² | **Réservé** : soleil. Aucun calcul ne le lit | 0 | — | aucun | aucun | `states.py:57` |
| `WIND` | m/s | **Réservé** : vent. Aucun calcul ne le lit | 1 | — | aucun | aucun | `states.py:58` |

Grandeurs déduites : le pH et le CO₂ libre viennent de ALK, DIC, PO₄, SAL et TEMP ; le NH₃ libre vient du TAN et du pH ; les MES additionnent toutes les particules (`XH`, `XS`, `XALG`, `XAOB`, `XNOB`, `XI`, `XEPS`, `XF`, `XMIN`).
