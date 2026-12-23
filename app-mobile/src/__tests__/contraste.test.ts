import { describe, expect, it } from '@jest/globals';

import { contraste, PAIRES } from '@/lib/contraste';
import { couleurs } from '@/theme';

describe('P04 : contrastes AA du thème', () => {
  it('calcule les extrêmes connus', () => {
    expect(contraste('#000000', '#ffffff')).toBeCloseTo(21, 5);
    expect(contraste('#777777', '#777777')).toBeCloseTo(1, 5);
  });
  for (const nom of ['light', 'dark'] as const) {
    const t: Record<string, string> = couleurs[nom];
    for (const [texte, fond, seuil, usage] of PAIRES) {
      it(`${nom} : ${usage} (${texte} sur ${fond}) ≥ ${seuil}`, () => {
        expect(contraste(t[texte], t[fond])).toBeGreaterThanOrEqual(seuil);
      });
    }
  }
  for (const [texte, fond, seuil, usage] of PAIRES) {
    const vise = seuil >= 4.5 ? 7 : 4.5;
    it(`plein soleil : ${usage} (${texte} sur ${fond}) ≥ ${vise}`, () => {
      const t: Record<string, string> = couleurs.soleil;
      expect(contraste(t[texte], t[fond])).toBeGreaterThanOrEqual(vise);
    });
  }
});
