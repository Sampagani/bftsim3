import { describe, expect, it } from '@jest/globals';

import { evaluer, outil, OUTILS, valeursDeDepart, type Resultat } from '@/lib/outils';

const calc = (cle: Parameters<typeof outil>[0], v: Record<string, string>) => {
  const o = outil(cle)!;
  return o.calculer({ ...valeursDeDepart(o, null), ...v });
};
const res = (x: Resultat | string) => { if (typeof x === 'string') throw new Error(x); return x; };

describe('calculatrices de l’onglet Outils', () => {
  it('cinq outils, clés uniques', () => {
    expect(OUTILS.map((o) => o.cle)).toEqual(['nh3', 'ration', 'carbone', 'sel', 'mes']);
  });
  it('un champ vide donne un message, pas un chiffre', () => {
    for (const o of OUTILS) expect(typeof o.calculer(valeursDeDepart(o, null))).toBe('string');
  });
  it('NH₃ : au-dessus du seuil = attention, en dessous = ok', () => {
    expect(res(calc('nh3', { tan: '2', ph: '7,9', temp: '30' })).ton).toBe('attention');
    expect(res(calc('nh3', { tan: '0,5', ph: '7', temp: '28' })).ton).toBe('ok');
  });
  it('ration : virgule acceptée, 4 repas', () => {
    const r = res(calc('ration', { nombre: '2000', poids: '120', repas: '4' }));
    expect(r.chiffre).toBe('6,72');
    expect(r.phrase.split(' · ')).toHaveLength(4);
  });
  it('carbone : pas de carbone sous 2,5 mg/L d’O₂', () => {
    expect(res(calc('carbone', { aliment: '6', o2: '2' })).chiffre).toBe('0');
    expect(res(calc('carbone', { aliment: '6' })).chiffre).not.toBe('0');
  });
  it('NH₃ : danger au-delà du double du seuil, pH bas = attention', () => {
    expect(res(calc('nh3', { tan: '5', ph: '8,5', temp: '30' })).ton).toBe('danger');
    expect(res(calc('nh3', { tan: '0,5', ph: '6', temp: '28' })).ton).toBe('attention');
  });
  it('valeur impossible : message rouge, pas de calcul', () => {
    const o = outil('nh3')!;
    const r = evaluer(o, { tan: '1', ph: '7', temp: '90' });
    expect(r).toMatchObject({ ton: 'danger' });
    expect('message' in r && r.message).toContain('Température');
  });
  it('sel et MES donnent un résultat', () => {
    expect(res(calc('sel', { volume: '30', no2: '3' })).ton).toBe('attention');
    expect(res(calc('mes', { volume: '30', mes: '800' })).chiffre).toBe('2,1');
  });
});

describe('notes des outils (Références)', () => {
  it('chaque outil a une explication et une source', () => {
    const { NOTES_OUTILS, OUTILS } = jest.requireActual<typeof import('@/lib/outils')>('@/lib/outils');
    for (const o of OUTILS) {
      expect(NOTES_OUTILS[o.cle].explications.length).toBeGreaterThan(0);
      expect(NOTES_OUTILS[o.cle].sources.length).toBeGreaterThan(0);
    }
    expect(NOTES_OUTILS.sel.explications.join(' ')).toContain('36 mg/L');
  });
});
