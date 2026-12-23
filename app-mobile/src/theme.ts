// Généré depuis le référentiel « BFTSim » (style Marée) : tokens.json. Ne pas modifier à la main,
// sauf la section « Ajouts de l'app » de chaque thème.

const light = {
  abysse: '#0b2b2e',
  lagon: '#1f7a74',
  braise: '#c2410c',
  floc: '#d8c79a',
  algue: '#5c6b2a',
  ecume: '#fbf8f0',
  fond: '#f4efe3',
  surface: '#f4efe3',
  surfaceContainer: '#fbf8f0',
  surfaceContainerHigh: '#e7e2d6',
  surfaceField: '#ffffff',
  onSurface: '#0b2b2e',
  onSurfaceVariant: '#49473e',
  outline: '#857f70',
  outlineVariant: '#e7e2d6',
  primary: '#0b2b2e',
  onPrimary: '#fbf8f0',
  onPrimaryVariant: '#d8c79a',
  /** Écart au référentiel (P04) : #1f7a74 donnait 4,47:1 sur le fond, sous le seuil AA de 4,5 ; #1d746f donne 4,84. */
  secondary: '#1d746f',
  secondaryContainer: '#d1eae8',
  onSecondaryContainer: '#0b2b2e',
  accent: '#c2410c',
  onAccent: '#ffffff',
  stable: '#1f7a74',
  stableContainer: '#d1eae8',
  onStableContainer: '#0b2b2e',
  vigilance: '#b4690e',
  vigilanceContainer: '#f3e1b3',
  onVigilanceContainer: '#231b00',
  urgence: '#8c2812',
  onUrgence: '#ffffff',
  chartPlanned: '#1f7a74',
  chartMeasured: '#0b2b2e',
  // Ajouts de l'app (pas dans tokens.json)
  /** Texte d'une faute sous un champ : lisible sur le fond (l'urgence sombre ne l'est pas). */
  texteErreur: '#8c2812',
  pastilleLogo: 'rgba(216, 199, 154, 0.22)',
  pastilleIcone: 'rgba(216, 199, 154, 0.16)',
  voile: 'rgba(11, 43, 46, 0.72)',
  onVoile: '#fbf8f0',
  ombre: '#0b2b2e',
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
  // Ajouts de l'app (pas dans tokens.json)
  texteErreur: '#ffb4a1',
  pastilleLogo: '#f2ecdb',
  pastilleIcone: 'rgba(216, 199, 154, 0.16)',
  voile: 'rgba(11, 43, 46, 0.72)',
  onVoile: '#fbf8f0',
  ombre: '#000000',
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
export const rayon = {radiusSm: 6, radiusMd: 16, radiusLg: 20, radiusCard: 28, radiusFull: 9999} as const;
export const tapMin = 48;

/** Carte « galet » : trois coins à 28, le coin bas gauche à 6. */
export const galet = {
  borderTopLeftRadius: rayon.radiusCard,
  borderTopRightRadius: rayon.radiusCard,
  borderBottomRightRadius: rayon.radiusCard,
  borderBottomLeftRadius: rayon.radiusSm,
} as const;

/** Noms des fontes chargées dans _layout.tsx. */
export const police = {
  serif: 'Fraunces_600SemiBold',
  serifItalique: 'Fraunces_600SemiBold_Italic',
  sans: 'DMSans_400Regular',
  sansMoyen: 'DMSans_500Medium',
  sansDemi: 'DMSans_600SemiBold',
  sansGras: 'DMSans_700Bold',
  mono: 'DMMono_400Regular',
  monoMoyen: 'DMMono_500Medium',
} as const;

export const texte = {
  displayLg: { fontFamily: police.serif, fontSize: 40, lineHeight: 46, letterSpacing: -0.5 },
  displayLgMobile: { fontFamily: police.serif, fontSize: 32, lineHeight: 38, letterSpacing: -0.25 },
  headlineLg: { fontFamily: police.serif, fontSize: 34, lineHeight: 40, letterSpacing: -0.3 },
  headlineLgMobile: { fontFamily: police.serif, fontSize: 26, lineHeight: 32, letterSpacing: -0.2 },
  headlineMd: { fontFamily: police.serif, fontSize: 22, lineHeight: 28, letterSpacing: -0.15 },
  bigNumber: { fontFamily: police.serif, fontSize: 44, lineHeight: 50, letterSpacing: -0.5 },
  message: { fontFamily: police.serifItalique, fontSize: 19, lineHeight: 26, letterSpacing: 0.0 },
  titleLg: { fontFamily: police.sansDemi, fontSize: 18, lineHeight: 24, letterSpacing: 0.0 },
  titleMd: { fontFamily: police.sansDemi, fontSize: 15, lineHeight: 21, letterSpacing: 0.0 },
  bodyLg: { fontFamily: police.sans, fontSize: 16, lineHeight: 24, letterSpacing: 0.0 },
  bodyMd: { fontFamily: police.sans, fontSize: 14, lineHeight: 21, letterSpacing: 0.0 },
  labelLg: { fontFamily: police.sansDemi, fontSize: 15, lineHeight: 20, letterSpacing: 0.0 },
  labelMd: { fontFamily: police.sansMoyen, fontSize: 13, lineHeight: 18, letterSpacing: 0.1 },
  labelSm: { fontFamily: police.monoMoyen, fontSize: 11, lineHeight: 16, letterSpacing: 0.8 },
  monoMd: { fontFamily: police.mono, fontSize: 13, lineHeight: 18, letterSpacing: 0.0 },
  monoInput: { fontFamily: police.mono, fontSize: 17, lineHeight: 24, letterSpacing: 0.0 },
} as const;

export const mouvement = { etat: 150, entree: 280, sortie: 180 } as const;
