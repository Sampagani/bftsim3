import { describe, expect, it } from '@jest/globals';

import { fraicheur } from '@/lib/fraicheur';

describe('Q05 : fraîcheur par route', () => {
  it('ce qui bouge dans la journée : 30 s', () => {
    expect(fraicheur('/bassins')).toBe(30_000);
    expect(fraicheur('/bassins/B1/journal')).toBe(30_000);
    expect(fraicheur('/bassins/B1/jour/12')).toBe(30_000);
  });
  it('ce qui change rarement : plus longtemps', () => {
    expect(fraicheur('/reperes')).toBe(86_400_000);
    expect(fraicheur('/fiche?espece=tilapia')).toBe(86_400_000);
    expect(fraicheur('/moi')).toBe(600_000);
    expect(fraicheur('/bassins/B1/plan')).toBe(300_000);
  });
});
