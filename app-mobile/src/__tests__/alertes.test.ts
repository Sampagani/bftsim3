/* K02, K10 : les alertes de l'app rejouent les cas exportés du serveur
 * (`python app-mobile/outils/cas_alertes.py` → `tests/cas_alertes.json`). */
import { describe, expect, it } from '@jest/globals';

import { CHUTE_FLOC, chuteDuFloc, depassements, flocParJour, nh3Libre, Repere, mesuresParJour, sauts } from '@/lib/seuils';
import { reperesDeSecours } from '@/lib/reperes';

import cas from '../../../tests/cas_alertes.json';

type Journee = { valeurs: Record<string, number>; alertes: string[]; nh3_libre: number | null };
type Chute = { par_jour: Record<string, Record<string, number>>; j: number; texte: string | null };

const reperes = reperesDeSecours().reperes as Record<string, Repere>;

describe('alertes : cas Python = cas TS (K02)', () => {
  const journees = cas.journees as unknown as Journee[];
  it('assez de cas, dont la moitié en alerte', () => {
    expect(journees.length).toBeGreaterThanOrEqual(30);
    expect(journees.filter((j) => j.alertes.length).length).toBeGreaterThanOrEqual(15);
  });
  it.each(journees.map((j, i) => [i, j] as const))('cas %i', (_i, j) => {
    expect(depassements(j.valeurs, reperes).map((d) => d.cle).sort()).toEqual(j.alertes);
    if (j.nh3_libre !== null) expect(nh3Libre(j.valeurs.tan, j.valeurs.ph, j.valeurs.temp)).toBeCloseTo(j.nh3_libre, 10);
  });
});

describe('chute du floc : cas Python = cas TS (K10)', () => {
  it('même ratio que le serveur', () => expect(CHUTE_FLOC).toBe(cas.chute_floc_ratio));
  it.each((cas.chute_floc as unknown as Chute[]).map((c, i) => [i, c] as const))('cas %i', (_i, c) => {
    const parJour = Object.fromEntries(Object.entries(c.par_jour).map(([k, v]) => [Number(k), v]));
    expect(chuteDuFloc(parJour, c.j)).toBe(c.texte);
  });
});

describe('flocParJour (K10)', () => {
  it('séries du serveur + saisie du jour', () => {
    const p = flocParJour({ imhoff: [[3, 20], [5, 24]], tss: [[5, 400]], ph: [[5, 7]] }, 9, { imhoff: 8, ph: 6.9 });
    expect(p).toEqual({ 3: { imhoff: 20 }, 5: { imhoff: 24, tss: 400 }, 9: { imhoff: 8 } });
    expect(chuteDuFloc(p, 9)).toContain('Imhoff 24 → 8 mL/L');
  });
});

describe('mesure étonnante : cas Python = cas TS (point 78)', () => {
  type Saut = { valeurs: Record<string, number>; avant: Record<string, Record<string, number>>; j: number; textes: string[] };
  it.each((cas.sauts as unknown as Saut[]).map((s, i) => [i, s] as const))('cas %i', (_i, s) => {
    expect(sauts(s.valeurs, Object.fromEntries(Object.entries(s.avant).map(([k, v]) => [Number(k), v])), s.j)).toEqual(s.textes);
  });
  it('séries du serveur rangées par jour', () => {
    expect(mesuresParJour({ tan: [[3, 1], [5, 2]], ph: [[5, 7]] })).toEqual({ 3: { tan: 1 }, 5: { tan: 2, ph: 7 } });
  });
});
