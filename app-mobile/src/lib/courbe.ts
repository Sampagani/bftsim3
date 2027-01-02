/* Échelles et fenêtre d'une courbe prévu / mesuré (I10, I11). Pur, sans React : testé à part. */
import { avecUnite } from './format';

export type Bande = { bas?: number | null; haut?: number | null };
export type Periode = '7' | '15' | '30' | 'tout';

/** Garde les jours de la période qui finit à `fin` (inclus) ; « tout » garde tout. */
export function fenetre(prevu: readonly (number | null)[] | null, reel: readonly [number, number][], periode: Periode, fin: number) {
  if (periode === 'tout') return { prevu: prevu ? [...prevu] : null, reel: [...reel], debut: 0 };
  const debut = Math.max(0, fin - Number(periode) + 1);
  return {
    prevu: prevu ? prevu.map((v, j) => (j >= debut && j <= fin ? v : null)) : null,
    reel: reel.filter(([j]) => j >= debut && j <= fin),
    debut,
  };
}

export type Echelle = { x0: number; x1: number; y0: number; y1: number; X: (j: number) => number; Y: (v: number) => number };

/** Bornes des axes (les seuils de la bande y entrent pour rester visibles) et passage en pixels. */
export function echelle(
  prevu: readonly (number | null)[] | null, reel: readonly [number, number][], bande: Bande | null,
  dim: { W: number; H: number; gauche: number; droite: number; bas: number; haut: number },
): Echelle | null {
  const xs: number[] = [], ys: number[] = [];
  (prevu ?? []).forEach((v, j) => { if (v !== null && v !== undefined) { xs.push(j); ys.push(v); } });
  reel.forEach(([j, v]) => { xs.push(j); ys.push(v); });
  if (!ys.length) return null;
  for (const s of [bande?.bas, bande?.haut]) if (s !== null && s !== undefined) ys.push(s);
  let x0 = Math.min(...xs), x1 = Math.max(...xs);
  if (x1 - x0 < 1) { x0 -= 1; x1 += 1; }
  x0 = Math.max(0, x0);
  let y0 = Math.min(...ys), y1 = Math.max(...ys);
  if (y1 - y0 < 1e-9) { y0 -= 1; y1 += 1; }
  const m = (y1 - y0) * 0.08;
  y0 = Math.max(0, y0 - m); y1 += m;
  const { W, H, gauche, droite, bas, haut } = dim;
  return {
    x0, x1, y0, y1,
    X: (j) => gauche + ((j - x0) / (x1 - x0)) * (W - gauche - droite),
    Y: (v) => H - bas - ((v - y0) / (y1 - y0)) * (H - bas - haut),
  };
}

/** P06 : ce que lit TalkBack en plus du titre : bornes et dernière mesure, et l'étendue du prévu. */
export function resumeCourbe(prevu: readonly (number | null)[] | null, reel: readonly [number, number][], unite: string): string {
  const morceaux: string[] = [];
  if (reel.length) {
    const v = reel.map(([, x]) => x);
    const [jDer, vDer] = reel.reduce((a, b) => (b[0] >= a[0] ? b : a));
    morceaux.push(`${reel.length} mesure${reel.length > 1 ? 's' : ''}, de ${avecUnite(Math.min(...v), unite, 2)} à ${avecUnite(Math.max(...v), unite, 2)} ; dernière : ${avecUnite(vDer, unite, 2)} le jour ${jDer}`);
  } else morceaux.push('aucune mesure');
  const p = (prevu ?? []).filter((x): x is number => x !== null && x !== undefined);
  if (p.length) morceaux.push(`prévu de ${avecUnite(Math.min(...p), unite, 2)} à ${avecUnite(Math.max(...p), unite, 2)}`);
  return morceaux.join(' ; ') + '.';
}

/** Q04 : au-delà de max points, garde par paquet le minimum et le maximum (le tracé garde ses pics).
 * Rend des couples [jour, valeur] dans l'ordre des jours. */
export function sousEchantillon(prevu: readonly (number | null)[], max = 300): [number, number][] {
  const tous: [number, number][] = [];
  prevu.forEach((v, j) => { if (v !== null && v !== undefined) tous.push([j, v]); });
  if (tous.length <= max) return tous;
  const paquet = Math.ceil(tous.length / Math.floor(max / 2));
  const out: [number, number][] = [];
  for (let i = 0; i < tous.length; i += paquet) {
    const morceau = tous.slice(i, i + paquet);
    let bas = morceau[0], haut = morceau[0];
    for (const m of morceau) { if (m[1] < bas[1]) bas = m; if (m[1] > haut[1]) haut = m; }
    if (bas === haut) out.push(bas);
    else out.push(...(bas[0] < haut[0] ? [bas, haut] : [haut, bas]));
  }
  if (out[0] !== tous[0]) out.unshift(tous[0]);
  const dernier = tous[tous.length - 1];
  if (out[out.length - 1] !== dernier) out.push(dernier);
  return out;
}

/** Graduations rondes (1, 2, 2,5 ou 5 × 10ⁿ) entre deux bornes, quatre environ. */
export function graduations(min: number, max: number, voulues = 4): number[] {
  const brut = (max - min) / voulues;
  if (!(brut > 0)) return [];
  const base = 10 ** Math.floor(Math.log10(brut));
  const pas = ([1, 2, 2.5, 5].find((k) => k * base >= brut) ?? 10) * base;
  const out: number[] = [];
  for (let k = Math.ceil(min / pas - 1e-9); k * pas <= max + 1e-9 * pas; k++) out.push(Number((k * pas).toPrecision(10)));
  return out;
}
