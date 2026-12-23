/* P04 : rapport de contraste WCAG 2.2 entre deux couleurs #rrggbb (1 à 21). */
function luminance(hex: string): number {
  const v = hex.replace('#', '');
  const [r, g, b] = [0, 2, 4].map((i) => {
    const c = parseInt(v.slice(i, i + 2), 16) / 255;
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

export function contraste(a: string, b: string): number {
  const [x, y] = [luminance(a), luminance(b)].sort((m, n) => n - m);
  return (x + 0.05) / (y + 0.05);
}

/** Paires texte/fond utilisées par l'app, et le seuil visé (4,5 texte courant, 3 gros texte ou trait). */
export const PAIRES: [texte: string, fond: string, seuil: number, usage: string][] = [
  ['onSurface', 'surface', 4.5, 'texte de page'],
  ['onSurface', 'surfaceContainer', 4.5, 'texte de carte'],
  ['onSurface', 'surfaceContainerHigh', 4.5, 'texte sur fond renforcé'],
  ['onSurfaceVariant', 'surface', 4.5, 'texte discret'],
  ['onSurfaceVariant', 'surfaceContainer', 4.5, 'texte discret de carte'],
  ['onPrimary', 'primary', 4.5, 'bouton principal'],
  ['onSecondaryContainer', 'secondaryContainer', 4.5, 'pastille, info'],
  ['secondary', 'surface', 4.5, 'lien, texte d’accent'],
  ['secondary', 'surfaceContainer', 4.5, 'lien dans une carte'],
  ['onAccent', 'accent', 4.5, 'bouton d’action (braise)'],
  ['onStableContainer', 'stableContainer', 4.5, 'état stable'],
  ['onVigilanceContainer', 'vigilanceContainer', 4.5, 'vigilance'],
  ['onUrgence', 'urgence', 4.5, 'urgence'],
  ['texteErreur', 'surface', 4.5, 'faute sous un champ'],
  ['texteErreur', 'surfaceField', 4.5, 'faute dans un champ'],
  ['onSurface', 'surfaceField', 4.5, 'saisie'],
  ['outline', 'surface', 3, 'bord de champ (trait)'],
  ['vigilance', 'surface', 3, 'icône de vigilance (trait)'],
  ['stable', 'surface', 3, 'icône stable (trait)'],
  ['chartPlanned', 'surfaceContainer', 3, 'courbe prévue'],
  ['chartMeasured', 'surfaceContainer', 3, 'courbe mesurée'],
];
