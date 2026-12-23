import { describe, expect, it } from '@jest/globals';

import { carbone, purge, ration, selNitrite, selSalinite, type SourceCarbone } from '@/lib/calculatrices';
import cas from '@/lib/calculatricesCas.json';

type Cas = { in: unknown[]; out: unknown };
const proche = (a: unknown, b: unknown) => {
  if (typeof b === 'number') expect(a as number).toBeCloseTo(b, 3);
  else if (Array.isArray(b)) (b as unknown[]).forEach((x, i) => proche((a as unknown[])[i], x));
  else if (b && typeof b === 'object') Object.entries(b).forEach(([k, v]) => proche((a as Record<string, unknown>)[k], v));
  else expect(a).toBe(b);
};

describe('calculatrices = Python', () => {
  it('sel pour une salinité', () => (cas.sel_salinite as Cas[]).forEach((c) => { const [v, a, b] = c.in as number[]; proche(selSalinite(v, a, b), c.out); }));
  it('sel contre le nitrite', () => (cas.sel_nitrite as Cas[]).forEach((c) => { const [v, n, s, r] = c.in as number[]; proche(selNitrite(v, n, s, r), c.out); }));
  it('ration', () => (cas.ration as Cas[]).forEach((c) => { const [n, w, r, p] = c.in as number[]; proche(ration(n, w, r, p), c.out); }));
  it('carbone', () => (cas.carbone as Cas[]).forEach((c) => { const [a, p, s, o] = c.in as [number, number, SourceCarbone?, number?]; proche(carbone(a, p, s, o), c.out); }));
  it('purge', () => (cas.purge as Cas[]).forEach((c) => { const [v, m, i] = c.in as (number | null)[]; proche(purge(v as number, m, i), c.out); }));
  it('cas nombreux', () => expect(Object.values(cas).flat().length).toBe(22));
});
