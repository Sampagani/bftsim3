export const nombre = (x: number | null, chiffres: number): string =>
  x === null ? '–' : x.toLocaleString('fr-FR', { minimumFractionDigits: chiffres, maximumFractionDigits: chiffres });

export const pourcent = (x: number): string =>
  `${x.toLocaleString('fr-FR', { minimumFractionDigits: 1, maximumFractionDigits: 1, signDisplay: 'exceptZero' })} %`;

export const court = (x: number): string => x.toLocaleString('fr-FR', { maximumSignificantDigits: 3 });

/** Date du serveur (UTC, sans fuseau dans le texte) à l'heure de la personne. */
export function date(iso: string): string {
  const d = new Date(/Z|[+-]\d\d:?\d\d$/.test(iso) ? iso : `${iso.replace(' ', 'T')}Z`);
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' });
}
