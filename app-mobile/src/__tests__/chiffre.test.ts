import { describe, expect, it } from '@jest/globals';

import { chiffrer, dechiffrer } from '@/lib/chiffre';

const cle = Uint8Array.from({ length: 32 }, (_, i) => i);
const autre = Uint8Array.from({ length: 32 }, (_, i) => 255 - i);
const nonce = Uint8Array.from({ length: 12 }, (_, i) => i * 7);

describe('session chiffrée (D07)', () => {
  const session = JSON.stringify({ access_token: 'eyJ.aaa.bbb', refresh_token: 'r-123', user: { email: 'a@b.c' } });

  it('aller-retour', () => {
    const s = chiffrer(cle, nonce, session);
    expect(dechiffrer(cle, s)).toBe(session);
  });

  it('plus lisible en clair', () => {
    const s = chiffrer(cle, nonce, session);
    expect(s).not.toContain('access_token');
    expect(s).not.toContain('r-123');
  });

  it('mauvaise clé ou donnée modifiée : refus', () => {
    const s = chiffrer(cle, nonce, session);
    expect(() => dechiffrer(autre, s)).toThrow();
    const abime = s.slice(0, -2) + (s.endsWith('00') ? '11' : '00');
    expect(() => dechiffrer(cle, abime)).toThrow();
    expect(() => dechiffrer(cle, 'n’importe quoi')).toThrow();
  });

  it('tailles vérifiées', () => {
    expect(() => chiffrer(cle.slice(0, 16), nonce, 'x')).toThrow('taille');
  });
});
