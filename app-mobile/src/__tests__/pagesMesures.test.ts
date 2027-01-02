import { describe, expect, it } from '@jest/globals';

import { conseil, pagesDuJour } from '@/lib/pagesMesures';

import journee from './donnees/journee-j14.json';

const m = (cle: string, si_fait = false) => ({ cle, si_fait });

describe('pages de l’écran Mesurer', () => {
  it('range chaque mesure du jour 14 une seule fois, trois au plus par page', () => {
    const pages = pagesDuJour(journee.prelevements);
    expect(pages.map((p) => p.cle)).toEqual(['eau', 'azote', 'mineraux', 'floc', 'pesee', 'journee', 'ajouts']);
    expect(pages.flatMap((p) => p.mesures.map((x) => x.cle)).sort()).toEqual(journee.prelevements.map((x) => x.cle).sort());
    for (const p of pages) if (p.cle !== 'ajouts') expect(p.mesures.length).toBeLessThanOrEqual(3);
  });

  it('saute les pages vides et garde une mesure inconnue', () => {
    expect(pagesDuJour([m('o2'), m('turbidite'), m('sel_kg', true)]).map((p) => p.cle)).toEqual(['eau', 'autres-0', 'ajouts']);
    expect(pagesDuJour([])).toEqual([]);
  });

  it('ne donne un conseil que si le plan demande quelque chose', () => {
    expect(conseil('carbone', { carbone_kg: 1.25 })).toBe(1.25);
    expect(conseil('sel_kg', { sel_kg: 0 })).toBeNull();
    expect(conseil('o2', { o2: 5 })).toBeNull();
    expect(conseil('carbone', null)).toBeNull();
  });
});
