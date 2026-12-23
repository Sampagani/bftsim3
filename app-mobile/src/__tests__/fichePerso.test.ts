import { describe, expect, it } from '@jest/globals';

import { initiale, lireNaissance, naissanceLisible } from '@/lib/fichePerso';

const ref = new Date(2026, 11, 24);

describe('fiche de la personne', () => {
  it('date de naissance : formats acceptés', () => {
    expect(lireNaissance('7/3/1990', ref)).toEqual({ iso: '1990-03-07' });
    expect(lireNaissance('07-03-1990', ref)).toEqual({ iso: '1990-03-07' });
    expect(lireNaissance('', ref)).toEqual({ iso: null });
  });
  it('date de naissance : dates impossibles refusées', () => {
    expect(lireNaissance('31/02/1990', ref)).toHaveProperty('erreur');
    expect(lireNaissance('1990', ref)).toHaveProperty('erreur');
    expect(lireNaissance('01/01/2024', ref)).toHaveProperty('erreur');
  });
  it('aller-retour et initiale', () => {
    expect(naissanceLisible('1990-03-07')).toBe('07/03/1990');
    expect(naissanceLisible(null)).toBe('');
    expect(initiale({ nom: 'Ben Ali', prenom: 'sami' })).toBe('S');
  });
});
