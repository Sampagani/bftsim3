import { describe, expect, it } from '@jest/globals';

import { avecUnite, dateLongue, lireNombre, nombre, quand } from '../lib/format';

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

describe('cas limites', () => {
  it('nombre arrondit au plus proche et garde le zéro', () => {
    expect(nombre(0)).toBe('0');
    expect(nombre(0.04)).toBe('0');
    expect(nombre(2.06)).toBe('2,1');
    expect(nombre(999.96)).toBe(`1${F}000`);
  });
  it('nombre accepte zéro décimale et ne sépare pas les centaines', () => {
    expect(nombre(5.6, 0)).toBe('6');
    expect(nombre(950, 0)).toBe('950');
  });
  it('nombre garde le signe moins et tolère une chaîne numérique', () => {
    expect(nombre(-0.5)).toBe('-0,5');
    expect(nombre('12' as unknown as number)).toBe('12');
  });
  it('avecUnite affiche un tiret sans unité quand la valeur manque', () => {
    expect(avecUnite(null, 'kg')).toBe(`—${F}kg`);
  });
  it('lireNombre refuse deux virgules et lit les négatifs', () => {
    expect(lireNombre('1,2,3')).toBeNull();
    expect(lireNombre('-3,5')).toBe(-3.5);
    expect(lireNombre('0')).toBe(0);
  });
  it('dateLongue gère un 29 février et le premier de l’an', () => {
    expect(dateLongue('2028-02-29')).toBe('mardi 29 février');
    expect(dateLongue('2027-01-01')).toBe('vendredi 1 janvier');
  });
  it('quand lit le format ISO avec T et remet les zéros des heures', () => {
    expect(quand('2026-03-05T07:04:00')).toBe('5 mars, 07:04');
  });
});
