import type { FontVariant } from 'react-native';

// Mode clair : planche docs/maquettes/00-design-maree.png. Modes sombre et plein soleil : ancien référentiel,
// à refaire avec l'utilisateur. Ne pas changer une valeur sans changer la planche.

const light = {
  abysse: '#123f49',
  lagon: '#0c717a',
  braise: '#ce4705',
  floc: '#d8c79a',
  algue: '#5c6b2a',
  ecume: '#fbf8f0',
  fond: '#f9f6ee',
  surface: '#f9f6ee',
  surfaceContainer: '#ffffff',
  surfaceContainerHigh: '#dfe5de',
  surfaceField: '#ffffff',
  onSurface: '#123f49',
  onSurfaceVariant: '#47666c',
  outline: '#5d7b80',
  outlineVariant: '#dfe5de',
  primary: '#0c717a',
  onPrimary: '#ffffff',
  onPrimaryVariant: '#d6ece7',
  secondary: '#0c717a',
  secondaryContainer: '#d6ece7',
  onSecondaryContainer: '#123f49',
  accent: '#ce4705',
  onAccent: '#ffffff',
  stable: '#14837f',
  stableContainer: '#e2f4f0',
  onStableContainer: '#123f49',
  vigilance: '#8a5200',
  vigilanceContainer: '#fde6b0',
  onVigilanceContainer: '#123f49',
  urgence: '#a81c17',
  onUrgence: '#ffffff',
  chartPlanned: '#14837f',
  chartMeasured: '#123f49',
  /** Barre de commande des courbes (pages et zoom), et le creux de ses pastilles. */
  barre: '#0d2f37',
  barreCreux: '#051a1f',
  /** Une couleur par grandeur sur l'écran Courbes ; jamais le rouge (alerte) ni l'orange (action). */
  courbeBleu: '#2372c9',
  courbeAmbre: '#a86a00',
  courbeRose: '#c23a7c',
  courbeViolet: '#6b4fc2',
  courbeOlive: '#5d7a1e',
  // Ajouts de l'app
  /** Texte d'une faute sous un champ : lisible sur le fond (l'urgence sombre ne l'est pas). */
  texteErreur: '#a81c17',
  pastilleLogo: '#ffffff',
  pastilleIcone: 'rgba(216, 199, 154, 0.16)',
  voile: 'rgba(18, 63, 73, 0.78)',
  onVoile: '#ffffff',
  ombre: '#123f49',
  /** Décor et icônes, jamais un petit texte : barre, vagues, mesures. */
  turquoise: '#15908c',
  vague: '#a9ddd6',
  mesure: '#1787b0',
} as const;

const dark = {
  abysse: '#0b2b2e',
  lagon: '#1f7a74',
  braise: '#c2410c',
  floc: '#d8c79a',
  algue: '#5c6b2a',
  ecume: '#fbf8f0',
  fond: '#f4efe3',
  surface: '#071e20',
  surfaceContainer: '#0f3236',
  surfaceContainerHigh: '#1a4145',
  surfaceField: '#0b2b2e',
  onSurface: '#f4efe3',
  onSurfaceVariant: '#c9c4b6',
  outline: '#8a9c98',
  outlineVariant: '#24484c',
  primary: '#d1eae8',
  onPrimary: '#0b2b2e',
  onPrimaryVariant: '#1f5b57',
  secondary: '#7fd0c7',
  secondaryContainer: '#12403d',
  onSecondaryContainer: '#d1eae8',
  accent: '#c2410c',
  onAccent: '#ffffff',
  stable: '#7fd0c7',
  stableContainer: '#12403d',
  onStableContainer: '#d1eae8',
  vigilance: '#e9a64a',
  vigilanceContainer: '#3d2e0a',
  onVigilanceContainer: '#f3e1b3',
  urgence: '#a3321a',
  onUrgence: '#ffffff',
  chartPlanned: '#7fd0c7',
  chartMeasured: '#f4efe3',
  barre: '#123d42',
  barreCreux: '#06191b',
  courbeBleu: '#7db6f5',
  courbeAmbre: '#e8b450',
  courbeRose: '#f090ba',
  courbeViolet: '#b9a8f5',
  courbeOlive: '#b5d06c',
  // Ajouts de l'app
  texteErreur: '#ffb4a1',
  pastilleLogo: '#f2ecdb',
  pastilleIcone: 'rgba(216, 199, 154, 0.16)',
  voile: 'rgba(11, 43, 46, 0.72)',
  onVoile: '#fbf8f0',
  ombre: '#000000',
  /** Décor et icônes, jamais un petit texte : barre, vagues, mesures. */
  turquoise: '#15908c',
  vague: '#a9ddd6',
  mesure: '#1787b0',
} as const;

/** P05 : mode plein soleil. Clair, fond blanc, textes et traits plus sombres : chaque texte passe 7:1
 * (AAA), chaque trait 4,5:1 (test contraste.test.ts). Choisi dans Profil. */
const soleil = {
  ...light,
  surface: '#ffffff',
  surfaceContainer: '#f3f0e8',
  surfaceContainerHigh: '#e2ddd0',
  surfaceField: '#ffffff',
  onSurface: '#000000',
  onSurfaceVariant: '#2b2924',
  outline: '#4a463c',
  outlineVariant: '#b8b2a3',
  primary: '#000000',
  onPrimary: '#ffffff',
  secondary: '#0b4a46',
  onSecondaryContainer: '#000000',
  accent: '#9a3309',
  stable: '#0b4a46',
  onStableContainer: '#000000',
  vigilance: '#7a4500',
  onVigilanceContainer: '#000000',
  urgence: '#7a1f0c',
  chartPlanned: '#0b4a46',
  chartMeasured: '#000000',
  barre: '#000000',
  barreCreux: '#2b2924',
  courbeBleu: '#0b3f86',
  courbeAmbre: '#6b4300',
  courbeRose: '#7d1550',
  courbeViolet: '#3d2596',
  courbeOlive: '#354a08',
  texteErreur: '#7a1f0c',
} as const;

export const couleurs = { light, dark, soleil };

/** Couleurs imposées par la charte Google pour le bouton « Se connecter avec Google ». */
export const google = {
  fond: '#ffffff',
  texte: '#1f1f1f',
  rouge: '#ea4335',
  bleu: '#4285f4',
  jaune: '#fbbc05',
  vert: '#34a853',
} as const;
export type Couleurs = { [K in keyof typeof light]: string };

export const espace = {gutterXs: 4, gutterSm: 8, gutterMd: 12, gutterLg: 16, gutterXl: 24, section: 32, pageMargin: 24} as const;
export const rayon = {radiusSm: 8, radiusMd: 16, radiusLg: 22, radiusCard: 22, radiusFull: 9999} as const;
export const tapMin = 48;

/** Carte « galet » : quatre coins ronds. */
export const galet = { borderRadius: rayon.radiusCard } as const;

/** Noms des fontes chargées dans _layout.tsx. Bitter pour les titres, Fira Sans pour le reste ;
 * `mono` et `monoMoyen` servent aux chiffres (alignés en colonne par `CHIFFRES`). */
export const police = {
  serif: 'Bitter_700Bold',
  /** Encore demandée par l'écran de bienvenue ; à retirer quand on refera cet écran. */
  serifItalique: 'Bitter_700Bold',
  sans: 'FiraSans_400Regular',
  sansMoyen: 'FiraSans_500Medium',
  sansDemi: 'FiraSans_600SemiBold',
  mono: 'FiraSans_400Regular',
  monoMoyen: 'FiraSans_600SemiBold',
} as const;

/** Chiffres de même largeur. */
const CHIFFRES: FontVariant[] = ['tabular-nums'];

export const texte = {
  displayLg: { fontFamily: police.serif, fontSize: 40, lineHeight: 46 },
  displayLgMobile: { fontFamily: police.serif, fontSize: 32, lineHeight: 38 },
  headlineLg: { fontFamily: police.serif, fontSize: 34, lineHeight: 40 },
  headlineLgMobile: { fontFamily: police.serif, fontSize: 24, lineHeight: 30 },
  headlineMd: { fontFamily: police.serif, fontSize: 20, lineHeight: 26 },
  bigNumber: { fontFamily: police.sansDemi, fontSize: 40, lineHeight: 46 },
  message: { fontFamily: police.sansMoyen, fontSize: 18, lineHeight: 24 },
  titleLg: { fontFamily: police.sansDemi, fontSize: 18, lineHeight: 24 },
  titleMd: { fontFamily: police.sansDemi, fontSize: 16, lineHeight: 22 },
  bodyLg: { fontFamily: police.sans, fontSize: 16, lineHeight: 22 },
  bodyMd: { fontFamily: police.sans, fontSize: 14, lineHeight: 19 },
  labelLg: { fontFamily: police.sansDemi, fontSize: 17, lineHeight: 22 },
  labelMd: { fontFamily: police.sansMoyen, fontSize: 14, lineHeight: 18 },
  labelSm: { fontFamily: police.sansDemi, fontSize: 14, lineHeight: 18 },
  monoMd: { fontFamily: police.mono, fontSize: 15, lineHeight: 20, fontVariant: CHIFFRES },
  monoInput: { fontFamily: police.mono, fontSize: 17, lineHeight: 24, fontVariant: CHIFFRES },
} as const;

export const mouvement = { etat: 150, entree: 280, sortie: 180 } as const;
