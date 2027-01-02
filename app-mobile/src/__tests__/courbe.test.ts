import { describe, expect, it } from '@jest/globals';

import { echelle, fenetre, graduations, resumeCourbe, sousEchantillon } from '@/lib/courbe';

const DIM = { W: 340, H: 200, gauche: 40, droite: 10, bas: 22, haut: 10 };

describe('échelle de la courbe', () => {
  it('bornes des données, marge de 8 %, pixels aux bords', () => {
    const e = echelle([10, 20, 30], [[1, 25]], null, DIM)!;
    expect(e.x0).toBe(0);
    expect(e.x1).toBe(2);
    expect(e.y0).toBeCloseTo(10 - 1.6);
    expect(e.y1).toBeCloseTo(30 + 1.6);
    expect(e.X(0)).toBe(40);
    expect(e.X(2)).toBe(330);
    expect(e.Y(e.y0)).toBe(178);
    expect(e.Y(e.y1)).toBe(10);
  });
  it('le seuil de la bande entre dans l’axe pour rester visible', () => {
    const e = echelle([6, 7, 6.5], [], { bas: 3 }, DIM)!;
    expect(e.y0).toBeLessThan(3);
    expect(e.Y(3)).toBeLessThan(178);
  });
  it('axe jamais sous zéro ; valeur constante élargie', () => {
    const e = echelle([0.1, 0.1], [], null, DIM)!;
    expect(e.y0).toBe(0);
    expect(e.y1).toBeGreaterThan(1);
  });
  it('rien à tracer : null', () => {
    expect(echelle([null, null], [], { haut: 2 }, DIM)).toBeNull();
  });
});

describe('graduations', () => {
  it('valeurs rondes, entre les bornes', () => {
    expect(graduations(0, 560)).toEqual([0, 200, 400]);
    expect(graduations(4.6, 6.2)).toEqual([5, 5.5, 6]);
    expect(graduations(0, 0.43)).toEqual([0, 0.2, 0.4]);
    expect(graduations(0, 179, 3)).toEqual([0, 100]);
    expect(graduations(3, 3)).toEqual([]);
  });
});

describe('période', () => {
  const prevu = Array.from({ length: 60 }, (_, j) => j);
  const reel: [number, number][] = [[2, 1], [20, 2], [38, 3], [40, 4]];
  it('7 jours finissant au jour 40 : jours 34 à 40, axe recalculé', () => {
    const f = fenetre(prevu, reel, '7', 40);
    expect(f.debut).toBe(34);
    expect(f.reel).toEqual([[38, 3], [40, 4]]);
    const e = echelle(f.prevu, f.reel, null, DIM)!;
    expect(e.x0).toBe(34);
    expect(e.x1).toBe(40);
  });
  it('30 jours et tout', () => {
    expect(fenetre(prevu, reel, '30', 40).reel).toHaveLength(3);
    const t = fenetre(prevu, reel, 'tout', 40);
    expect(t.reel).toHaveLength(4);
    expect(echelle(t.prevu, t.reel, null, DIM)!.x1).toBe(59);
  });
});

describe('P06 et Q04', () => {
  it('résumé lu par TalkBack : bornes, dernière mesure, prévu', () => {
    const lu = resumeCourbe([5, 6, null, 7], [[1, 5.5], [3, 4.25], [2, 6]], 'mg/L').replace(/\s/g, ' ');
    expect(lu).toBe('3 mesures, de 4,25 mg/L à 6 mg/L ; dernière : 4,25 mg/L le jour 3 ; prévu de 5 mg/L à 7 mg/L.');
    expect(resumeCourbe(null, [], '')).toBe('aucune mesure.');
  });
  it('sous-échantillon : rien à faire sous 300 points', () => {
    expect(sousEchantillon([1, null, 3])).toEqual([[0, 1], [2, 3]]);
  });
  it('sous-échantillon : ≤ 300 points, garde les pics, le premier et le dernier, jours croissants', () => {
    const prevu = Array.from({ length: 2000 }, (_, j) => Math.sin(j / 50) * 10 + (j === 777 ? 100 : 0));
    const r = sousEchantillon(prevu);
    expect(r.length).toBeLessThanOrEqual(302);
    expect(r[0]).toEqual([0, prevu[0]]);
    expect(r[r.length - 1]).toEqual([1999, prevu[1999]]);
    expect(r).toContainEqual([777, prevu[777]]);
    for (let i = 1; i < r.length; i++) expect(r[i][0]).toBeGreaterThan(r[i - 1][0]);
  });
});
