import { describe, expect, it } from '@jest/globals';

import { outil, OUTILS, valeursDeDepart, type Resultat } from '@/lib/outils';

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
    expect(res(calc('nh3', { tan: '2', ph: '8,2', temp: '30' })).ton).toBe('attention');
    expect(res(calc('nh3', { tan: '0,5', ph: '7', temp: '28' })).ton).toBe('ok');
  });
  it('ration : virgule acceptée, 4 repas', () => {
    const r = res(calc('ration', { nombre: '2000', poids: '120', repas: '4' }));
    expect(r.chiffre).toBe('6,72');
    expect(r.phrase).toContain('4 repas');
  });
  it('carbone : pas de carbone sous 2,5 mg/L d’O₂', () => {
    expect(res(calc('carbone', { aliment: '6', o2: '2' })).chiffre).toBe('0');
    expect(res(calc('carbone', { aliment: '6' })).chiffre).not.toBe('0');
  });
  it('sel et MES donnent un résultat avec source', () => {
    expect(res(calc('sel', { volume: '30', no2: '3' })).source).toBeTruthy();
    expect(res(calc('mes', { volume: '30', mes: '800' })).chiffre).toBe('2,1');
  });
});
