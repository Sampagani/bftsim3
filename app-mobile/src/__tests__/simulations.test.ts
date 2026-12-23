import { describe, expect, it } from '@jest/globals';

import {
  ajuster, bornesSeries, conclusion, deuxColonnes, ecartLisible, erreurEssai, estActive, filtrerReferences,
  parSection, partPoste, reglagesModifies, resumeSerie, serieParJour, tempsCalcul, uniteMonnaie, valeur, type AnalyseEssai, type Reference,
} from '@/lib/simulations';

const analyse = (p: Partial<AnalyseEssai>): AnalyseEssai => ({
  variable: 'o2', j_debut: 2, j_fin: 4, bassins: {}, temoin: { n: 2, moyenne: 5, ecart_type: 0.2 },
  traite: { n: 2, moyenne: 6, ecart_type: 0.2 }, difference: 1, difference_pct: 20, ic95: [0.4, 1.6], p: 0.02, ddl: 2, ...p,
});

describe('simulations : mise en forme', () => {
  it('écarts lisibles', () => {
    expect(ecartLisible(12.34)).toBe('+12 %');
    expect(ecartLisible(-4.06)).toBe('−4,1 %');
    expect(ecartLisible(0.01)).toBe('=');
    expect(ecartLisible(null)).toBe('—');
  });

  it('valeurs avec unité et chiffres', () => {
    expect(valeur(651.4, 0, 'g')).toBe('651 g');
    expect(valeur(1.2345, 3, '')).toBe('1,234');
    expect(valeur(null, 1, 'g')).toBe('—');
  });

  it('curseurs à pas fixe et bornés', () => {
    const r = { mini: 0.5, maxi: 2, pas: 0.1 };
    expect(ajuster(1, r, 1)).toBe(1.1);
    expect(ajuster(0.5, r, -1)).toBe(0.5);
    expect(ajuster(2, r, 1)).toBe(2);
    expect(ajuster(28, { mini: 20, maxi: 34, pas: 0.5 }, -1)).toBe(27.5);
  });

  it('seuls les réglages changés partent', () => {
    expect(reglagesModifies({ duration: 180, t_c: 28, densite: 1 }, { duration: 120, t_c: 28, densite: 1 })).toEqual({ duration: 120 });
  });

  it('série par jour et bornes communes', () => {
    expect(serieParJour([[0, 10], [2, 12]])).toEqual([10, null, 12]);
    expect(bornesSeries([[[0, 10], [2, 12]], [[1, 8]]])).toEqual({ jMin: 0, jMax: 2, min: 8, max: 12 });
    expect(bornesSeries([undefined])).toBeNull();
  });

  it('état du calcul', () => {
    expect(estActive({ statut: 'en_cours' })).toBe(true);
    expect(tempsCalcul({ statut: 'en_cours', progression: 0.42, message: 'Simulation du cycle' })).toBe('42 % · Simulation du cycle');
    expect(deuxColonnes(1280)).toBe(true);
    expect(deuxColonnes(360)).toBe(false);
  });
});

describe('essais', () => {
  it('protocole contrôlé', () => {
    const ok = { titre: 'Probiotique', temoins: ['F-1/B1'], traites: ['F-1/B2'], j_debut: 0, j_fin: 30 };
    expect(erreurEssai(ok)).toBeNull();
    expect(erreurEssai({ ...ok, traites: ['F-1/B1'] })).toMatch(/à la fois/);
    expect(erreurEssai({ ...ok, j_fin: -1 })).toMatch(/après/);
    expect(erreurEssai({ ...ok, temoins: [] })).toMatch(/témoin/);
  });

  it('conclusion selon l’intervalle', () => {
    expect(conclusion(analyse({}), 'mg/L')).toMatch(/écart net/);
    expect(conclusion(analyse({ ic95: [-0.2, 2.2] }), 'mg/L')).toMatch(/pas net/);
    expect(conclusion(analyse({ ic95: null }), '')).toMatch(/deux bassins/);
    expect(conclusion(analyse({ difference: null }), '')).toMatch(/Pas assez/);
  });
});

describe('références et stratégie', () => {
  const r = (id: string, section: string, titre: string): Reference => ({
    id, section, sous_section: '', titre, precision: '', apports: ['TAN plus bas'], lien: null, a_verifier: false,
  });
  it('groupées par section et filtrées', () => {
    const refs = [r('r1', 'Carbone', 'Avnimelech'), r('r2', 'Probiotique', 'Zabidi'), r('r3', 'Carbone', 'FAO')];
    expect(parSection(refs).map(([s, l]) => [s, l.length])).toEqual([['Carbone', 2], ['Probiotique', 1]]);
    expect(filtrerReferences(refs, 'zabi').map((x) => x.id)).toEqual(['r2']);
    expect(filtrerReferences(refs, 'tan')).toHaveLength(3);
  });
  it('part d’un poste', () => {
    expect(partPoste(50, 200)).toBe(0.25);
    expect(partPoste(5, 0)).toBe(0);
  });
});

describe('unités et résumé de série', () => {
  it('monnaie et résumé', () => {
    expect(uniteMonnaie('¤/kg', 'DA')).toBe('DA/kg');
    expect(uniteMonnaie('¤', '')).toBe('monnaie');
    expect(resumeSerie([[0, 3], [1, 1], [2, 5], [3, 4]])).toEqual({ debut: 3, fin: 4, min: 1, max: 5 });
    expect(resumeSerie([])).toBeNull();
  });
});
