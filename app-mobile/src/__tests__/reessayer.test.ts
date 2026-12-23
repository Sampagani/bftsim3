import { describe, expect, it } from '@jest/globals';

import { ErreurApi, HorsLigne } from '@/lib/erreurs';
import { reessayer } from '@/lib/reessayer';

describe('E07 : réessais des lectures', () => {
  it('coupure réseau : relancé 2 fois, pas 3', () => {
    expect(reessayer(0, new HorsLigne('x'))).toBe(true);
    expect(reessayer(1, new HorsLigne('x'))).toBe(true);
    expect(reessayer(2, new HorsLigne('x'))).toBe(false);
  });
  it('réponse du serveur : pas relancé', () => expect(reessayer(0, new ErreurApi(404, 'x'))).toBe(false));
});
