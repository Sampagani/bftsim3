import { describe, expect, it } from '@jest/globals';

import { chiffresFinCycle, dateRecolte, hypotheses, semaineDuJour, semaines } from '@/lib/resumePlan';

describe('résumé du plan', () => {
  it('chiffres de fin de cycle avec monnaie', () => {
    const r = chiffresFinCycle({ survie_pct: 91.24, fcr: 1.384, poids_final_g: 412.6, biomasse_finale_kg: 1650, aliment_total_kg: 2283, marge: 125000, libelle_marge: 'Marge nette', monnaie: 'DZD' });
    expect(r.grands[0][0]).toBe('Survie');
    expect(r.grands[1][1]).toBe('1,38');
    expect(r.lignes[3][0]).toBe('Marge nette');
    expect(r.lignes[3][1]).toContain('DZD');
  });
  it('date de récolte = mise en charge + durée, passage de mois et d’année', () => {
    expect(dateRecolte('2026-11-20', 180)).toBe('2027-05-19');
    expect(dateRecolte('2026-02-27', 2)).toBe('2026-03-01');
    expect(dateRecolte('pas une date', 10)).toBeNull();
  });
  it('semaines : sommes, poids de fin de semaine, dernière semaine incomplète', () => {
    const cs = Array.from({ length: 10 }, () => ({ aliment_kg: 1, carbone_kg: 0.5 }));
    const poids = Array.from({ length: 11 }, (_, j) => 10 + j);
    const s = semaines(cs, poids, []);
    expect(s).toHaveLength(2);
    expect(s[0]).toMatchObject({ n: 1, debut: 0, fin: 6, aliment: 7, carbone: 3.5, poids: 17, biomasse: null });
    expect(s[1]).toMatchObject({ n: 2, debut: 7, fin: 9, aliment: 3, poids: 20 });
  });
  it('semaine du jour', () => {
    expect(semaineDuJour(0, 180)).toBe(1);
    expect(semaineDuJour(13, 180)).toBe(2);
    expect(semaineDuJour(14, 180)).toBe(3);
    expect(semaineDuJour(180, 180)).toBeNull();
    expect(semaineDuJour(-1, 180)).toBeNull();
  });
  it('hypothèses lisibles', () => {
    const schema = [
      { cle: 'n_poissons', libelle: 'Poissons', unite: 'poissons', type: 'entier' },
      { cle: 'monnaie', libelle: 'Monnaie', unite: '', type: 'choix', choix: [['', 'Non précisée'], ['DZD', 'Dinar algérien (DZD)']] as const },
      { cle: 'curage', libelle: 'Curage', unite: '', type: 'booleen' },
    ];
    expect(hypotheses(schema, { n_poissons: 2000, monnaie: 'DZD', curage: false }, ['n_poissons', 'monnaie', 'curage', 'absent'])).toEqual([
      ['Poissons', '2\u202f000\u202fpoissons'],
      ['Monnaie', 'Dinar algérien (DZD)'],
      ['Curage', 'Non'],
    ]);
  });
});
