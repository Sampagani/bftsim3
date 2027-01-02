/* Une fiche par mesure demandée par le serveur. Chaque texte vient d'une source du dépôt ou d'une page lue
 * (docs/SOURCES_MESURES.md) ; ce qui n'a pas de source est signalé dans `aCompleter`. */
import type { FicheMesure } from '@/types/contenu';

const AIDES = 'bftsim3/terrain.py (aides)';
const GUIDE = 'guide/construire.py (Quoi mesurer)';
const SONDES = 'guide/donnees.json (Les sondes)';
const MOTS = 'bftsim3/GUIDE.md (Mots techniques)';
const LEXIQUE = 'guide/donnees.json (lexique)';
const FICHES = 'guide/fiches.py';

const SRAC = 'Hargreaves 2013, SRAC 4503';
const FAO_PESEE = 'FAO, Management for freshwater fish culture, 8.6';
const FAO_SEAU = 'FAO, Water for freshwater fish culture, 3.2 (méthode du seau)';
const VERSER = 'The Fish Site, Marine shrimp biofloc systems (diluer, verser peu à peu : carbone et bicarbonate)';
const PRELEVER = 'PMC12254265 (tilapia en biofloc, prélèvement à 15 cm)';
const FILTRER = 'PMC9391239 (eau filtrée avant nitrate et phosphate ; filtre en fibre de verre, 103 à 105 °C, 1 h)';

const PLACER_LA_SONDE = 'Placez la sonde à mi-profondeur, loin des bulles.';
const SONDE_PROPRE = 'Vérifiez que la sonde est propre et étalonnée.';
const PRELEVER_L_EAU = 'Prélevez l’eau à 15 cm environ sous la surface.';
const FILTRER_L_EAU = 'Le floc trouble l’eau : filtrez-la si la notice le permet.';
const NOTICE_DU_KIT = 'Faites le dosage en suivant la notice de votre kit.';
const MANQUE_KIT = 'Gestes précis du dosage : ils dépendent de la marque du kit.';
const REMPLIR_UN_SEAU = 'Au tuyau de sortie, chronométrez le remplissage d’un seau de 10 litres.';
const CALCULER_LE_VOLUME = 'Litres sortis = 10 × durée totale ÷ durée pour remplir le seau (les deux en secondes).';
const NOTER_M3 = 'Divisez par 1 000 et notez le total de la journée, en m³.';
const DILUER = 'Diluez-le dans un seau d’eau du bassin.';
const VERSER_PEU_A_PEU = 'Versez peu à peu, à plusieurs endroits, aération en marche.';

export const FICHES_MESURES: readonly FicheMesure[] = [
  // ---------------------------------------------------------------- L'eau
  {
    cle: 'o2',
    famille: 'eau',
    nom: 'Oxygène',
    pourquoi: 'Les poissons et le floc respirent l’oxygène de l’eau. S’il manque, les poissons sont vite en danger.',
    materiel: ['Sonde d’oxygène'],
    gestes: [SONDE_PROPRE, PLACER_LA_SONDE, 'Regardez qu’aucune bulle ne reste collée : elle fausse la mesure.', 'Notez la valeur lue, en mg/L.'],
    sources: [SONDES, GUIDE, AIDES],
  },
  {
    cle: 'temp',
    famille: 'eau',
    nom: 'Température',
    pourquoi: 'Elle se lit avec l’oxygène et le pH. Quand l’eau chauffe, l’ammoniac devient plus toxique.',
    materiel: ['Sonde de température'],
    gestes: [SONDE_PROPRE, PLACER_LA_SONDE, 'Notez la valeur lue, en °C.'],
    sources: [SONDES, GUIDE, MOTS],
  },
  {
    cle: 'ph',
    famille: 'eau',
    nom: 'pH',
    pourquoi: 'Quand le pH monte, l’ammoniac devient plus toxique pour les poissons.',
    materiel: ['Sonde de pH', 'Solution d’étalonnage'],
    gestes: [SONDE_PROPRE, PLACER_LA_SONDE, 'Notez la valeur lue.'],
    mot: { mot: 'pH', sens: 'Dit si l’eau est acide (bas) ou basique (haut).' },
    sources: [SONDES, GUIDE, MOTS],
  },
  // ---------------------------------------------------------------- L'azote
  {
    cle: 'tan',
    famille: 'azote',
    nom: 'Ammoniac total',
    pourquoi: 'Les poissons rejettent de l’ammoniac. Une partie est toxique.',
    materiel: ['Kit de dosage TAN', 'Papier filtre'],
    gestes: [PRELEVER_L_EAU, FILTRER_L_EAU, NOTICE_DU_KIT, 'Résultat en mg NH₄⁺/L ? Divisez-le par 1,29.', 'Notez la valeur, en mg N/L.'],
    mot: { mot: 'TAN', sens: 'Tout l’ammoniac de l’eau, toxique ou non, compté en azote.' },
    sources: [AIDES, MOTS, LEXIQUE, PRELEVER, FILTRER],
    aCompleter: MANQUE_KIT,
  },
  {
    cle: 'no2',
    famille: 'azote',
    nom: 'Nitrite',
    pourquoi: 'Il apparaît quand les bactéries transforment l’ammoniac. En excès, il est toxique.',
    materiel: ['Kit de dosage nitrite', 'Papier filtre'],
    gestes: [PRELEVER_L_EAU, FILTRER_L_EAU, NOTICE_DU_KIT, 'Résultat en mg NO₂⁻/L ? Divisez-le par 3,28.', 'Notez la valeur, en mg N/L.'],
    mot: { mot: 'Nitrite', sens: 'Étape entre l’ammoniac et le nitrate.' },
    sources: [AIDES, MOTS, PRELEVER, FILTRER],
    aCompleter: MANQUE_KIT,
  },
  {
    cle: 'no3',
    famille: 'azote',
    nom: 'Nitrate',
    pourquoi: 'Il est peu toxique, mais il s’accumule. On le retire en changeant une partie de l’eau.',
    materiel: ['Kit de dosage nitrate', 'Papier filtre'],
    gestes: [PRELEVER_L_EAU, FILTRER_L_EAU, NOTICE_DU_KIT, 'Résultat en mg NO₃⁻/L ? Divisez-le par 4,43.', 'Notez la valeur, en mg N/L.'],
    mot: { mot: 'Nitrate', sens: 'Dernière étape de la transformation de l’ammoniac.' },
    sources: [AIDES, MOTS, PRELEVER, FILTRER],
    aCompleter: MANQUE_KIT,
  },
  // ---------------------------------------------------------------- Les minéraux
  {
    cle: 'alk',
    famille: 'mineraux',
    nom: 'Alcalinité',
    pourquoi: 'Elle garde le pH stable. Les bactéries qui transforment l’ammoniac en consomment.',
    materiel: ['Kit de titrage de l’alcalinité'],
    gestes: [PRELEVER_L_EAU, NOTICE_DU_KIT, 'Arrêtez au point de virage, vers pH 4,5.', 'Si le résultat est en degrés français (°f), multipliez par 10.', 'Notez la valeur, en mg CaCO₃/L.'],
    mot: { mot: 'Alcalinité', sens: 'Force de l’eau pour résister à une baisse du pH.' },
    sources: [AIDES, GUIDE, LEXIQUE, PRELEVER],
    aCompleter: MANQUE_KIT,
  },
  {
    cle: 'po4',
    famille: 'mineraux',
    nom: 'Phosphate',
    pourquoi: 'Le floc a besoin de phosphore pour se développer.',
    materiel: ['Kit de dosage phosphate', 'Papier filtre'],
    gestes: [PRELEVER_L_EAU, FILTRER_L_EAU, NOTICE_DU_KIT, 'Résultat en mg PO₄³⁻/L ? Divisez-le par 3,07.', 'Notez la valeur, en mg P/L.'],
    sources: [AIDES, 'bftsim3/terrain.py (repère : phosphore limitant)', PRELEVER, FILTRER],
    aCompleter: MANQUE_KIT,
  },
  // ---------------------------------------------------------------- Le floc
  {
    cle: 'imhoff',
    famille: 'floc',
    nom: 'Volume de floc',
    pourquoi: 'Il montre vite si le floc devient trop épais ou s’il s’effondre.',
    materiel: ['Cône Imhoff d’un litre'],
    gestes: [PRELEVER_L_EAU, 'Remplissez le cône jusqu’à un litre.', 'Laissez reposer 15 minutes, sans bouger. Gardez toujours la même durée.', 'Lisez le volume de floc déposé au fond.', 'Notez la valeur, en mL/L.'],
    mot: { mot: 'Cône Imhoff', sens: 'Cône gradué où le floc se dépose, pour lire son volume.' },
    sources: [LEXIQUE, MOTS, `${SRAC} (10 à 20 min, durée toujours la même)`, 'app-mobile, calculatrice « MES et purge » (15 min)', PRELEVER],
  },
  {
    cle: 'tss',
    famille: 'floc',
    nom: 'Poids du floc',
    pourquoi: 'C’est la mesure la plus sûre du floc : le cône seul ne suffit pas. Trop de floc gêne les branchies.',
    materiel: ['Filtre en fibre de verre', 'Étuve à 105 °C', 'Balance de précision'],
    gestes: ['Pesez le filtre sec.', 'Filtrez un volume d’eau connu.', 'Séchez le filtre au moins 1 heure à 105 °C, puis pesez-le à nouveau.', 'Divisez le poids gagné (mg) par le volume filtré (L).', 'Notez le résultat, en mg/L.'],
    mot: { mot: 'MES', sens: 'Matières en suspension : tout ce qui flotte dans l’eau, séché et pesé.' },
    sources: [GUIDE, LEXIQUE, AIDES, 'app-mobile, bienvenue (formule TSS)', FILTRER],
    aCompleter: 'Volume d’eau à filtrer : à fixer avec le laboratoire.',
  },
  // ---------------------------------------------------------------- La pesée
  {
    cle: 'poids_moyen',
    famille: 'pesee',
    nom: 'Poids moyen',
    pourquoi: 'Il montre si les poissons grossissent comme prévu et sert à revoir la ration.',
    materiel: ['Balance', 'Bac d’eau propre', 'Filet sans nœuds'],
    gestes: [
      'Pesez le bac avec son eau.',
      'Prenez des poissons à jeun, à plusieurs endroits du bassin. Laissez égoutter le filet.',
      'Mettez-les dans le bac, sans trop le remplir, et pesez à nouveau.',
      'Comptez-les en les remettant vite dans le bassin.',
      'Divisez le poids ajouté par leur nombre. Notez le résultat, en grammes.',
    ],
    sources: [FICHES, AIDES, 'guide/contenu.html (Le rythme)', FAO_PESEE, 'PMC10416865 (filet sans nœuds : moins de blessures)'],
  },
  {
    cle: 'n_peses',
    famille: 'pesee',
    nom: 'Poissons pesés',
    pourquoi: 'Avec trop peu de poissons, la moyenne n’est pas fiable.',
    materiel: [],
    gestes: ['Comptez les poissons pendant la pesée.', 'Notez leur nombre.'],
    sources: [AIDES],
  },
  // ---------------------------------------------------------------- Aliment et morts
  {
    cle: 'aliment',
    famille: 'journee',
    nom: 'Aliment donné',
    pourquoi: 'Comparé au poids gagné, il dit si l’aliment est bien utilisé.',
    materiel: ['Balance'],
    gestes: ['Pesez l’aliment vraiment donné à chaque repas.', 'Additionnez tous les repas de la journée.', 'Notez le total, en kg.'],
    sources: [GUIDE, LEXIQUE, 'bftsim3/ferme.py (HEURE)'],
  },
  {
    cle: 'morts',
    famille: 'journee',
    nom: 'Poissons morts',
    pourquoi: 'Ce nombre permet de savoir combien de poissons restent dans le bassin.',
    materiel: [],
    gestes: ['Retirez les poissons morts tout de suite.', 'Comptez-les et regardez leur aspect.', 'Notez le nombre. Aucun mort ? Notez 0.'],
    sources: [GUIDE, FICHES],
  },
  // ---------------------------------------------------------------- Ajouté ou retiré
  {
    cle: 'carbone',
    famille: 'ajouts',
    nom: 'Mélasse ou autre carbone',
    pourquoi: 'Le carbone nourrit les bactéries du floc, qui captent alors l’ammoniac.',
    materiel: ['Balance', 'Seau'],
    gestes: ['Pesez ce que vous ajoutez.', DILUER, VERSER_PEU_A_PEU, 'Notez le total de la journée, en kg.'],
    sources: [AIDES, VERSER, 'guide/donnees.json (Le floc)'],
  },
  {
    cle: 'bicarbonate',
    famille: 'ajouts',
    nom: 'Bicarbonate',
    pourquoi: 'Il remonte l’alcalinité, qui garde le pH stable.',
    materiel: ['Balance', 'Seau'],
    gestes: ['Pesez ce que vous ajoutez.', DILUER, VERSER_PEU_A_PEU, 'Notez le total de la journée, en kg.'],
    sources: [AIDES, VERSER, 'bftsim3/GUIDE.md (Au quotidien)'],
  },
  {
    cle: 'purge_m3',
    famille: 'ajouts',
    nom: 'Purge du floc',
    pourquoi: 'Elle retire le floc en trop.',
    materiel: ['Seau de 10 litres', 'Montre'],
    gestes: ['Sortez les boues déposées dans le décanteur.', REMPLIR_UN_SEAU, CALCULER_LE_VOLUME, NOTER_M3],
    mot: { mot: 'Purge', sens: 'Retirer du floc qui flotte dans l’eau.' },
    sources: [AIDES, MOTS, SRAC, FAO_SEAU],
  },
  {
    cle: 'echange_m3',
    famille: 'ajouts',
    nom: 'Eau changée',
    pourquoi: 'Changer de l’eau retire le nitrate qui s’accumule.',
    materiel: ['Compteur d’eau'],
    gestes: ['Relevez le volume d’eau neuve qui remplace de l’eau du bassin.', 'Ne comptez pas l’eau ajoutée pour l’évaporation.', 'Notez le total de la journée, en m³.'],
    sources: [AIDES, MOTS, FICHES],
  },
  {
    cle: 'curage_m3',
    famille: 'ajouts',
    nom: 'Boue du fond retirée',
    pourquoi: 'Sans oxygène, la boue du fond relâche de l’ammoniac et peut produire un gaz toxique.',
    materiel: ['Pompe ou vidange de fond', 'Seau de 10 litres', 'Montre'],
    gestes: ['Pompez ou vidangez la boue du fond.', REMPLIR_UN_SEAU, CALCULER_LE_VOLUME, NOTER_M3],
    mot: { mot: 'Curage', sens: 'Vider la boue tombée au fond du bassin.' },
    sources: [AIDES, MOTS, 'guide/donnees.json (Le fond du bassin)', SRAC, FAO_SEAU],
  },
  {
    cle: 'sel_kg',
    famille: 'ajouts',
    nom: 'Sel',
    pourquoi: 'Le sel protège les poissons quand le nitrite est trop haut.',
    materiel: ['Balance', 'Seau', 'Sel sans antiagglomérant'],
    gestes: ['Pesez le sel ajouté.', 'Faites-le fondre entièrement dans un seau d’eau.', VERSER_PEU_A_PEU, 'Notez le total de la journée, en kg.'],
    sources: [AIDES, 'The Fish Site, The role of salinity in hard clam aquaculture (saumure versée lentement)', 'The Fish Site, Nitrite guide (sel sans antiagglomérant)', 'bftsim3/GUIDE.md (seuils : nitrite, saler)', 'referentiel/3-12 (Atwood et al. 2001, nitrite et chlorure)'],
  },
  {
    cle: 'phosphore_g',
    famille: 'ajouts',
    nom: 'Phosphore',
    pourquoi: 'Il sert quand le floc manque de phosphore.',
    materiel: ['Balance'],
    gestes: ['Pesez le produit ajouté.', 'Calculez le phosphore (P) qu’il contient : notez le phosphore, pas le produit.', 'Notez le total de la journée, en g P.'],
    sources: [AIDES, 'bftsim3/GUIDE.md (Au quotidien)'],
    aCompleter: 'Produit utilisé, et comment le verser : aucune source trouvée.',
  },
  {
    cle: 'probiotique_g',
    famille: 'ajouts',
    nom: 'Probiotique',
    pourquoi: 'Ces bactéries utiles aident à réensemencer le floc.',
    materiel: ['Balance'],
    gestes: ['Lisez l’étiquette : dose, date limite et mode d’emploi.', 'Pesez le produit.', 'Préparez-le et versez-le comme l’étiquette le dit.', 'Notez le total de la journée, en grammes.'],
    mot: { mot: 'Probiotique', sens: 'Bactéries utiles ajoutées à l’eau.' },
    sources: [AIDES, 'guide/contenu.html (Choisir un produit)', 'PMC11875070 (dose du fabricant)', MOTS, 'bftsim3/ferme.py (rappel du probiotique)'],
    aCompleter: 'Mode d’emploi du produit utilisé : il dépend de la marque.',
  },
];
