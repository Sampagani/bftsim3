import { describe, expect, it } from '@jest/globals';

import {
  bassinsParDefaut, bornesCommunes, codeLisible, codeValide, compterConsentements, erreurTitre, etatConsentement,
  normaliserCode, phraseAcces, resumeDonnees, series, variablesMesurees, type DonneesRecherche, type VariableRecherche,
} from '../lib/recherche';

const jour = (j: number, mesures: Record<string, number>) => ({ j, date: `2026-12-${String(j + 1).padStart(2, '0')}`, mesures, taches: {} });
const bassin = (alias: string, jours: ReturnType<typeof jour>[]) => ({ alias, fiche: {}, plan: null, jours });
const D = {
  projet: 'p',
  genere_le: '2026-12-23T10:00:00',
  fermes: [
    { alias: 'F-AAAA', bassins: [bassin('F-AAAA/B1', [jour(0, { o2: 6, temperature: 27 }), jour(2, { o2: 5 }), jour(1, {})])] },
    { alias: 'F-BBBB', bassins: [bassin('F-BBBB/B1', [jour(0, { o2: 7 })]), bassin('F-BBBB/B2', [jour(3, { temperature: 26 })])] },
  ],
} as unknown as DonneesRecherche;
const V = (variable: string): VariableRecherche => ({ variable, libelle: variable, unite: '', groupe: 'mesure', origine: 'terrain' }) as VariableRecherche;

describe('consentement', () => {
  it('refus par défaut, puis accepté ou retiré', () => {
    expect(etatConsentement({ accorde: false, decide_le: null })).toBe('attente');
    expect(etatConsentement({ accorde: true, decide_le: '2026-12-23' })).toBe('accepte');
    expect(etatConsentement({ accorde: false, decide_le: '2026-12-23' })).toBe('retire');
    expect(compterConsentements([
      { alias: 'a', accorde: true, rejoint_le: '', decide_le: 'x' },
      { alias: 'b', accorde: false, rejoint_le: '', decide_le: null },
      { alias: 'c', accorde: false, rejoint_le: '', decide_le: null },
    ])).toEqual({ accepte: 1, attente: 2, retire: 0 });
  });
});

describe('code du projet', () => {
  it('normalise, valide et met en forme', () => {
    expect(normaliserCode(' 3f2a-9c1b ')).toBe('3F2A9C1B');
    expect(codeValide('3f2a 9c1b')).toBe(true);
    expect(codeValide('3F2A9C1')).toBe(false);
    expect(codeValide('ZZZZZZZZ')).toBe(false);
    expect(codeLisible('3f2a9c1b')).toBe('3F2A 9C1B');
  });
  it('titre de 3 à 120 caractères', () => {
    expect(erreurTitre('  ab ')).not.toBeNull();
    expect(erreurTitre('Essai C/N')).toBeNull();
    expect(erreurTitre('x'.repeat(121))).not.toBeNull();
  });
});

describe('données', () => {
  it('résumé : fermes, bassins, jours mesurés, valeurs', () => {
    expect(resumeDonnees(D)).toEqual({ fermes: 2, bassins: 3, jours: 4, valeurs: 5 });
  });
  it('grandeurs mesurées dans l’ordre du dictionnaire', () => {
    const m = variablesMesurees(D, [V('temperature'), V('ph'), V('o2')]);
    expect(m.map((x) => [x.variable.variable, x.n])).toEqual([['temperature', 2], ['o2', 3]]);
  });
  it('une série par bassin, triée par jour, sans bassin vide', () => {
    const s = series(D, 'o2');
    expect(s).toEqual([
      { bassin: 'F-AAAA/B1', points: [[0, 6], [2, 5]] },
      { bassin: 'F-BBBB/B1', points: [[0, 7]] },
    ]);
    expect(bassinsParDefaut(s, 1)).toEqual(['F-AAAA/B1']);
    expect(bornesCommunes(s)).toEqual({ jMin: 0, jMax: 2, min: 5, max: 7 });
    expect(bornesCommunes([])).toBeNull();
  });
  it('phrase du journal', () => {
    expect(phraseAcces({ qui: 'Dr K.', action: 'exporter', quoi: '' })).toBe('Dr K. a exporté les données');
    expect(phraseAcces({ qui: 'Dr K.', action: 'consulter', quoi: 'les mesures' })).toBe('Dr K. a consulté les mesures');
  });
});
