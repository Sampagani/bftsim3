import { describe, expect, it } from '@jest/globals';

import { fauteNombre, lireFiche, lireMesures } from '../lib/validation';

const F = '\u202f';
const o2 = { cle: 'o2', libelle: 'Oxygène', unite: 'mg/L', mini: 0, maxi: 25 };

describe('fauteNombre', () => {
  it('accepte une valeur dans les bornes, bornes comprises', () => {
    expect(fauteNombre(o2, 6.1)).toBeNull();
    expect(fauteNombre(o2, 0)).toBeNull();
    expect(fauteNombre(o2, 25)).toBeNull();
  });
  it('explique la plage quand la valeur en sort', () => {
    expect(fauteNombre(o2, 99)).toBe('Oxygène : entre 0 et 25 mg/L.');
    expect(fauteNombre({ ...o2, mini: 1000.5 }, 1)).toBe(`Oxygène : entre 1${F}000,5 et 25 mg/L.`);
  });
  it('ne parle que de la borne connue', () => {
    expect(fauteNombre({ libelle: 'Volume', mini: 1, maxi: null }, 0)).toBe('Volume : au moins 1.');
    expect(fauteNombre({ libelle: 'Durée', unite: 'j', maxi: 365 }, 400)).toBe('Durée : au plus 365 j.');
    expect(fauteNombre({ libelle: 'Libre' }, -5)).toBeNull();
  });
  it('signale une saisie illisible', () => {
    expect(fauteNombre(o2, null)).toBe('Oxygène : un nombre est attendu.');
  });
});

describe('lireMesures', () => {
  it('ignore les champs vides et lit la virgule', () => {
    const r = lireMesures([o2, { cle: 'ph', libelle: 'pH', unite: '', mini: 0, maxi: 14 }], { o2: '6,1', ph: '  ' });
    expect(r).toEqual({ valeurs: { o2: 6.1 }, fautes: [] });
  });
  it('n’envoie pas une valeur fautive', () => {
    const r = lireMesures([o2], { o2: '99' });
    expect(r.valeurs).toEqual({});
    expect(r.fautes).toHaveLength(1);
  });
});

describe('lireFiche', () => {
  const schema = [
    { cle: 'nom', libelle: 'Nom', type: 'texte' as const },
    { cle: 'mise_en_eau', libelle: 'Mise en eau', type: 'date' as const },
    { cle: 'n_poissons', libelle: 'Poissons', type: 'entier' as const, mini: 1, maxi: 1e6 },
    { cle: 'volume_m3', libelle: 'Volume', type: 'nombre' as const, unite: 'm³', mini: 1, maxi: 5000 },
    { cle: 'curage', libelle: 'Curage', type: 'booleen' as const },
  ];
  it('convertit les types et arrondit les entiers', () => {
    const r = lireFiche(schema, { nom: ' B1 ', mise_en_eau: '2026-12-19', n_poissons: '2000,4', volume_m3: '50,5', curage: 1 });
    expect(r.fautes).toEqual([]);
    expect(r.fiche).toEqual({ nom: 'B1', mise_en_eau: '2026-12-19', n_poissons: 2000, volume_m3: 50.5, curage: true });
  });
  it('liste toutes les fautes d’un coup', () => {
    const r = lireFiche(schema, { nom: '', mise_en_eau: '19/12/2026', n_poissons: 'x', volume_m3: '0' });
    expect(r.fautes).toEqual([
      'Nom : à remplir.',
      'Mise en eau : au format AAAA-MM-JJ.',
      'Poissons : un nombre est attendu.',
      'Volume : entre 1 et 5' + F + '000 m³.',
    ]);
    expect(r.fiche.curage).toBe(false);
  });
});
