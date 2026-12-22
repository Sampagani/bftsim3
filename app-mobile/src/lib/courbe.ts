/* Échelles et fenêtre d'une courbe prévu / mesuré (I10, I11). Pur, sans React : testé à part. */

export type Bande = { bas?: number | null; haut?: number | null };
export type Periode = '7' | '30' | 'tout';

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
