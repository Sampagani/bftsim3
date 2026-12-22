import { describe, expect, it } from '@jest/globals';

import { compterEnRetard, manquants, texteBadge, Veille } from '@/lib/retard';

const P = [
  { cle: 'o2', si_fait: false },
  { cle: 'temp', si_fait: false },
  { cle: 'probiotique_g', si_fait: true },
];
const v = (bassin: string, saisi: Veille['saisi'], extra: Partial<Veille> = {}): Veille => ({ bassin, j: 4, hors_cycle: false, prelevements: P, saisi, ...extra });

describe('badge en retard (G04)', () => {
  it('relevé complet : pas en retard ; « si fait » ne compte pas', () => {
    expect(manquants(v('A', { o2: 6.1, temp: 28 }))).toEqual([]);
  });
  it('valeur manquante ou nulle : en retard', () => {
    expect(manquants(v('A', { o2: 6.1, temp: null }))).toEqual(['temp']);
    expect(manquants(v('A', {}))).toEqual(['o2', 'temp']);
  });
  it('une saisie en attente du même bassin et du même jour compte comme faite', () => {
    const attente = [{ bassin: 'A', j: 4, corps: { valeurs: { temp: 27.5 } } }];
    expect(manquants(v('A', { o2: 6 }), attente)).toEqual([]);
    expect(manquants(v('A', { o2: 6 }), [{ ...attente[0], j: 3 }])).toEqual(['temp']);
    expect(manquants(v('A', { o2: 6 }), [{ ...attente[0], bassin: 'B' }])).toEqual(['temp']);
  });
  it('hors cycle ou avant la mise en eau : jamais en retard', () => {
    expect(manquants(v('A', {}, { hors_cycle: true }))).toEqual([]);
    expect(manquants(v('A', {}, { j: -1 }))).toEqual([]);
  });
  it('le badge compte les bassins, pas les mesures', () => {
    expect(compterEnRetard([v('A', {}), v('B', { o2: 1, temp: 2 }), v('C', { o2: 1 })])).toBe(2);
    expect(texteBadge(0)).toBeUndefined();
    expect(texteBadge(3)).toBe('3');
    expect(texteBadge(12)).toBe('9+');
  });
});
