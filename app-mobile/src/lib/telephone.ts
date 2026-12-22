/* Numéros de téléphone : Algérie (+213), Tunisie (+216), ou autre pays (numéro complet avec +).
 * Logique pure (sans React), testée dans src/__tests__/telephone.test.ts (D01). */

export type Pays = 'DZ' | 'TN' | 'autre';

type InfoPays = { indicatif: string; nom: string; exemple: string; national: RegExp };

/** national : numéro sans indicatif ni 0 de tête.
 * DZ : 9 chiffres (mobiles 5, 6, 7 ; fixes 2, 3, 4). TN : 8 chiffres, sans 0 ni 1 en tête. */
export const PAYS: Record<Exclude<Pays, 'autre'>, InfoPays> = {
  DZ: { indicatif: '213', nom: 'Algérie', exemple: '0551 23 45 67', national: /^[2-7]\d{8}$/ },
  TN: { indicatif: '216', nom: 'Tunisie', exemple: '20 123 456', national: /^[2-9]\d{7}$/ },
};

/** Pays proposé d'office, d'après EXPO_PUBLIC_INDICATIF (213 ou 216) ; Tunisie sinon. */
export function paysParDefaut(indicatif: string | undefined = process.env.EXPO_PUBLIC_INDICATIF): Pays {
  const i = (indicatif ?? '').replace(/\D/g, '');
  if (i === '213') return 'DZ';
  if (i === '216') return 'TN';
  return i ? 'autre' : 'TN';
}

export function exemple(pays: Pays): string {
  return pays === 'autre' ? '+33 6 12 34 56 78' : PAYS[pays].exemple;
}

/** Pays d'un numéro international (+213…, +216…, autre). */
export function paysDuNumero(n: string): Pays {
  if (n.startsWith('+213')) return 'DZ';
  if (n.startsWith('+216')) return 'TN';
  return 'autre';
}

/** Numéro au format international (E.164). « 0551 23 45 67 » en Algérie devient +213551234567,
 * « 20 123 456 » en Tunisie +21620123456. Un numéro qui commence par + ou 00 garde son indicatif.
 * Lève une erreur en français si le numéro n'est pas valable. */
export function numeroInternational(saisie: string, pays: Pays): string {
  let s = saisie.replace(/[\s.\-()/]/g, '');
  if (s.startsWith('00')) s = '+' + s.slice(2);
  if (!s.startsWith('+')) {
    if (pays === 'autre') throw new Error('Écrivez le numéro complet avec l’indicatif du pays, par exemple +33 6 12 34 56 78.');
    s = '+' + PAYS[pays].indicatif + s.replace(/^0+/, '');
  }
  const p = paysDuNumero(s);
  if (p !== 'autre') {
    const info = PAYS[p];
    // « +213 0551… » : le 0 de tête ne s'écrit pas après l'indicatif, on l'enlève.
    const national = s.slice(1 + info.indicatif.length).replace(/^0+/, '');
    if (!info.national.test(national)) {
      throw new Error(`Numéro non valable pour ${p === 'DZ' ? 'l’Algérie' : 'la Tunisie'} : vérifiez-le (ex. ${info.exemple}).`);
    }
    return '+' + info.indicatif + national;
  }
  if (!/^\+[1-9]\d{7,14}$/.test(s)) throw new Error('Numéro non valable : vérifiez-le (ex. +33 6 12 34 56 78).');
  return s;
}

/** Pour l'affichage : +213551234567 → +213 551 23 45 67 ; +21620123456 → +216 20 123 456. */
export function numeroLisible(n: string | null | undefined): string {
  if (!n) return '—';
  let m = /^\+213(\d{3})(\d{2})(\d{2})(\d{2})$/.exec(n);
  if (m) return `+213 ${m[1]} ${m[2]} ${m[3]} ${m[4]}`;
  m = /^\+216(\d{2})(\d{3})(\d{3})$/.exec(n);
  if (m) return `+216 ${m[1]} ${m[2]} ${m[3]}`;
  return n;
}
