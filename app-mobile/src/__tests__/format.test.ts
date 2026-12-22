import { describe, expect, it } from '@jest/globals';

import { avecUnite, dateLongue, lireNombre, nombre, quand } from '../format';

const F = '\u202f'; // espace fine insécable

describe('nombre', () => {
  it('écrit les décimales avec une virgule et retire les zéros inutiles', () => {
    expect(nombre(12.5)).toBe('12,5');
    expect(nombre(12.0)).toBe('12');
    expect(nombre(3.14159, 2)).toBe('3,14');
  });
  it('sépare les milliers par une espace fine', () => {
    expect(nombre(1234567, 0)).toBe(`1${F}234${F}567`);
    expect(nombre(-2500.5)).toBe(`-2${F}500,5`);
  });
  it('affiche un tiret pour une valeur absente', () => {
    expect(nombre(null)).toBe('—');
    expect(nombre(undefined)).toBe('—');
    expect(nombre(Number.NaN)).toBe('—');
  });
});

describe('avecUnite', () => {
  it('colle l’unité avec une espace fine', () => {
    expect(avecUnite(5.25, 'mg/L', 2)).toBe(`5,25${F}mg/L`);
    expect(avecUnite(5, '')).toBe('5');
  });
});

describe('lireNombre', () => {
  it('accepte la virgule, le point et les espaces', () => {
    expect(lireNombre('12,5')).toBe(12.5);
    expect(lireNombre(' 12.5 ')).toBe(12.5);
    expect(lireNombre('1 250')).toBe(1250);
  });
  it('renvoie null pour une saisie vide ou illisible', () => {
    expect(lireNombre('')).toBeNull();
    expect(lireNombre('   ')).toBeNull();
    expect(lireNombre('abc')).toBeNull();
  });
});

describe('dates', () => {
  it('dateLongue donne le jour de la semaine et le mois en toutes lettres', () => {
    expect(dateLongue('2026-12-19')).toBe('samedi 19 décembre');
    expect(dateLongue('2026-02-01T08:00:00')).toBe('dimanche 1 février');
  });
  it('quand donne la date courte et l’heure', () => {
    expect(quand('2026-12-19 20:10:00')).toBe('19 déc., 20:10');
    expect(quand('2026-12-19')).toBe('19 déc., 12:00');
    expect(quand('pas une date')).toBe('pas une date');
  });
});
