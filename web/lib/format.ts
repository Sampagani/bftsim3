export const nombre = (x: number | null, chiffres: number): string =>
  x === null ? '–' : x.toLocaleString('fr-FR', { minimumFractionDigits: chiffres, maximumFractionDigits: chiffres });

export const pourcent = (x: number): string =>
  `${x.toLocaleString('fr-FR', { minimumFractionDigits: 1, maximumFractionDigits: 1, signDisplay: 'exceptZero' })} %`;

export const court = (x: number): string => x.toLocaleString('fr-FR', { maximumSignificantDigits: 3 });

/** 0,004 comme 1 500 : assez de chiffres pour reconnaître le prix saisi (comme dans Streamlit). */
export const prix = (x: number): string =>
  Math.abs(x) >= 1000 ? nombre(x, 0) : Math.abs(x) >= 0.01 || x === 0 ? nombre(x, 2) : court(x);

export function heure(iso: string): string {
  const d = new Date(iso);
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleString('fr-FR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
}

/** Date du serveur (UTC, sans fuseau dans le texte) à l'heure de la personne. */
export function date(iso: string): string {
  const d = new Date(/Z|[+-]\d\d:?\d\d$/.test(iso) ? iso : `${iso.replace(' ', 'T')}Z`);
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' });
}
