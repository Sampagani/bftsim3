/* Une fiche par courbe : ce qu'elle montre, et ce que veut dire une mesure au-dessus ou en dessous du plan.
 * Chaque texte vient d'une source du dépôt. Les gestes reprennent les conseils d'alerte du serveur, sans dose
 * ni seuil : les chiffres viennent toujours de lui. */
import type { FicheCourbe } from '@/types/contenu';

const ALERTES = 'bftsim3/ferme.py (conseils d’alerte : ACTION_… et actions_alerte)';
const REPERES = 'bftsim3/terrain.py (REPERES, PLAGES, SOURCES_REPERES)';
const POURQUOI = 'bftsim3/ferme.py (POURQUOI)';
const CONDUITE = 'bftsim3/GUIDE.md (Bonnes pratiques de conduite)';
const MOTS = 'bftsim3/GUIDE.md (Mots techniques)';
const ACTIONS = 'bftsim3/GUIDE.md (tableau des actions)';
const APPETIT = 'bftsim3/GUIDE.md (Appétit)';
const ZONES = 'guide/donnees.json (zones du bassin)';

const AJOUTER_DU_BICARBONATE = 'Ajoutez du bicarbonate de sodium, en plusieurs petites doses.';
const PURGER = 'Purgez le décanteur aujourd’hui.';
const FLOC_EN_TROP = 'Il y a plus de floc que prévu. En excès, il gêne les branchies et consomme l’oxygène.';
const FLOC_EN_MOINS = 'Il y a moins de floc que prévu. S’il chute d’un coup, l’app vous prévient quand vous notez la mesure.';

/** Mode d'emploi commun à toutes les courbes. */
export const LIRE_UNE_COURBE: readonly string[] = [
  'Le trait de couleur montre ce que le plan prévoit.',
  'Les points montrent ce que vous avez mesuré.',
  'La zone rouge montre les valeurs d’alerte.',
  'Touchez la courbe pour lire un autre jour.',
  'Les boutons + et − montrent moins ou plus de jours.',
];

export const FICHES_COURBES: readonly FicheCourbe[] = [
  {
    cle: 'poids_moyen',
    nom: 'Poids des poissons',
    montre: 'La croissance de vos poissons, pesée après pesée.',
    auDessus: { sens: 'Vos poissons grossissent plus vite que prévu.' },
    enDessous: { sens: 'Vos poissons grossissent moins vite que prévu. Ils mangent moins si l’eau est froide, pauvre en oxygène ou trop chargée.' },
    regarderAussi: 'Oxygène, température et aliment.',
    sources: [APPETIT, POURQUOI],
  },
  {
    cle: 'aliment_kg',
    nom: 'Aliment par jour',
    montre: 'L’aliment que vous avez donné chaque jour.',
    auDessus: { sens: 'Vous avez donné plus que le plan. Plus d’aliment, c’est aussi plus d’ammoniac dans l’eau.' },
    enDessous: { sens: 'Vous avez donné moins que le plan. C’est normal si vous avez réduit un repas à cause d’une alerte.' },
    regarderAussi: 'Poids des poissons et ammoniac.',
    sources: [ZONES, ALERTES, CONDUITE],
  },
  {
    cle: 'o2',
    nom: 'Oxygène',
    montre: 'L’oxygène que respirent les poissons et le floc.',
    auDessus: { sens: 'L’eau contient plus d’oxygène que prévu.' },
    enDessous: {
      sens: 'L’eau contient moins d’oxygène que prévu. S’il manque, les poissons mangent moins et sont vite en danger.',
      faire: ['Renforcez l’aération tout de suite.', 'Réduisez ou sautez le prochain repas, même si le plan dit autre chose.'],
    },
    regarderAussi: 'Température et volume de floc.',
    sources: [ALERTES, REPERES, ACTIONS],
  },
  {
    cle: 'temp',
    nom: 'Température',
    montre: 'La chaleur de l’eau.',
    auDessus: {
      sens: 'L’eau est plus chaude que prévu. Elle tient moins d’oxygène, et l’ammoniac devient plus toxique.',
      faire: ['Renforcez l’aération.', 'Ombragez le bassin.', 'Réduisez la ration.'],
    },
    enDessous: {
      sens: 'L’eau est plus froide que prévu. Les poissons mangent et digèrent moins bien.',
      faire: ['Réduisez la ration.', 'Protégez ou chauffez le bassin.'],
    },
    regarderAussi: 'Oxygène.',
    sources: [ALERTES, REPERES, MOTS],
  },
  {
    cle: 'ph',
    nom: 'pH',
    montre: 'Si l’eau est acide (bas) ou basique (haut).',
    auDessus: {
      sens: 'Le pH est plus haut que prévu. L’ammoniac devient plus toxique.',
      faire: ['N’ajoutez ni bicarbonate ni chaux.', 'Mesurez l’ammoniac et réduisez la ration.', 'Mesurez de nouveau le pH demain matin.'],
    },
    enDessous: { sens: 'Le pH est plus bas que prévu. L’alcalinité a peut-être baissé.', faire: [AJOUTER_DU_BICARBONATE] },
    regarderAussi: 'Alcalinité et ammoniac.',
    sources: [ALERTES, REPERES],
  },
  {
    cle: 'tan',
    nom: 'Ammoniac total',
    montre: 'L’ammoniac rejeté par les poissons, toxique ou non.',
    auDessus: { sens: 'Il y a plus d’ammoniac que prévu. Plus le pH est haut et l’eau chaude, plus il est toxique.' },
    enDessous: { sens: 'Il y a moins d’ammoniac que prévu. C’est mieux pour les poissons.' },
    regarderAussi: 'pH, température et nitrite. Cette courbe n’a pas de zone rouge : le danger dépend du pH et de la température.',
    sources: [MOTS, ZONES, REPERES],
  },
  {
    cle: 'no2',
    nom: 'Nitrite',
    montre: 'Le nitrite, qui apparaît quand les bactéries transforment l’ammoniac.',
    auDessus: {
      sens: 'Il y a plus de nitrite que prévu. Dans une eau neuve, il monte souvent les premières semaines. En excès, il est toxique.',
      faire: ['Réduisez la ration et vérifiez l’apport de carbone.', 'Ajoutez du sel : il protège les poissons.', 'Vous pouvez aussi changer une partie de l’eau.'],
    },
    enDessous: { sens: 'Il y a moins de nitrite que prévu. C’est mieux pour les poissons.' },
    regarderAussi: 'Ammoniac.',
    sources: [ALERTES, CONDUITE, POURQUOI, 'bftsim3/ferme.py (eau neuve)'],
  },
  {
    cle: 'no3',
    nom: 'Nitrate',
    montre: 'Le nitrate, peu toxique, qui s’accumule dans l’eau.',
    auDessus: {
      sens: 'Le nitrate s’accumule plus vite que prévu.',
      faire: ['Changez une partie de l’eau, avec une eau saine et à la même température.', 'Mesurez de nouveau dans quelques jours.'],
    },
    enDessous: { sens: 'Le nitrate s’accumule moins vite que prévu.' },
    sources: [ALERTES, MOTS, REPERES],
  },
  {
    cle: 'imhoff',
    nom: 'Volume de floc',
    montre: 'Le floc déposé au fond du cône.',
    auDessus: { sens: FLOC_EN_TROP, faire: [PURGER] },
    enDessous: { sens: FLOC_EN_MOINS },
    regarderAussi: 'Poids du floc et oxygène.',
    sources: [CONDUITE, ACTIONS, 'bftsim3/ferme.py (chute_du_floc)'],
  },
  {
    cle: 'tss',
    nom: 'Poids du floc',
    montre: 'Tout ce qui flotte dans l’eau, séché et pesé.',
    auDessus: { sens: FLOC_EN_TROP, faire: [PURGER] },
    enDessous: { sens: FLOC_EN_MOINS },
    regarderAussi: 'Volume de floc et oxygène.',
    sources: [ALERTES, CONDUITE, ACTIONS, 'bftsim3/ferme.py (chute_du_floc)'],
  },
  {
    cle: 'alk',
    nom: 'Alcalinité',
    montre: 'La force de l’eau pour garder un pH stable.',
    auDessus: { sens: 'L’eau garde mieux son pH que prévu.' },
    enDessous: { sens: 'L’alcalinité baisse plus que prévu. Le pH risque de descendre.', faire: [AJOUTER_DU_BICARBONATE] },
    regarderAussi: 'pH.',
    sources: [ALERTES, MOTS, ZONES],
  },
  {
    cle: 'po4',
    nom: 'Phosphate',
    montre: 'Le phosphore disponible pour le floc.',
    auDessus: { sens: 'Il y a plus de phosphore que prévu. Le floc n’en manque pas.' },
    enDessous: { sens: 'Il y a moins de phosphore que prévu. Le floc peut en manquer.', faire: ['Ajoutez du phosphore, comme le plan le conseille.'] },
    sources: [CONDUITE, POURQUOI, ACTIONS],
  },
];
