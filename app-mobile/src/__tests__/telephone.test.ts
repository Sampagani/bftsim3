import { describe, expect, it } from '@jest/globals';

import { numeroInternational, numeroLisible, paysDuNumero, paysParDefaut } from '@/lib/telephone';

describe('téléphone (D01)', () => {
  it('Algérie : mobile avec ou sans 0, avec + ou 00', () => {
    expect(numeroInternational('0551 23 45 67', 'DZ')).toBe('+213551234567');
    expect(numeroInternational('551234567', 'DZ')).toBe('+213551234567');
    expect(numeroInternational('+213 551 23 45 67', 'TN')).toBe('+213551234567');
    expect(numeroInternational('00213-0551-23-45-67', 'autre')).toBe('+213551234567');
    expect(numeroInternational('0770.12.34.56', 'DZ')).toBe('+213770123456');
  });

  it('Algérie : longueur ou premier chiffre faux', () => {
    expect(() => numeroInternational('0551 23 45 6', 'DZ')).toThrow('l’Algérie');
    expect(() => numeroInternational('0951 23 45 67', 'DZ')).toThrow('l’Algérie');
  });

  it('Tunisie : 8 chiffres', () => {
    expect(numeroInternational('20 123 456', 'TN')).toBe('+21620123456');
    expect(numeroInternational('+216 98 765 432', 'DZ')).toBe('+21698765432');
    expect(() => numeroInternational('2012345', 'TN')).toThrow('la Tunisie');
    expect(() => numeroInternational('10 123 456', 'TN')).toThrow('la Tunisie');
  });

  it('autre pays : indicatif obligatoire', () => {
    expect(numeroInternational('+33 6 12 34 56 78', 'autre')).toBe('+33612345678');
    expect(() => numeroInternational('06 12 34 56 78', 'autre')).toThrow('indicatif');
    expect(() => numeroInternational('+33 12', 'autre')).toThrow('non valable');
  });

  it('affichage lisible par pays', () => {
    expect(numeroLisible('+213551234567')).toBe('+213 551 23 45 67');
    expect(numeroLisible('+21620123456')).toBe('+216 20 123 456');
    expect(numeroLisible('+33612345678')).toBe('+33612345678');
    expect(numeroLisible(null)).toBe('—');
  });

  it('pays par défaut et pays d’un numéro', () => {
    expect(paysParDefaut('213')).toBe('DZ');
    expect(paysParDefaut('+216')).toBe('TN');
    expect(paysParDefaut('33')).toBe('autre');
    expect(paysParDefaut('')).toBe('TN');
    expect(paysDuNumero('+213551234567')).toBe('DZ');
    expect(paysDuNumero('+21620123456')).toBe('TN');
  });
});
