import { describe, expect, it } from '@jest/globals';

import { depassements, nh3Libre, Repere } from '@/lib/seuils';

// Valeurs de `bftsim3.terrain.nh3_libre` (Python), à 1 % près (tâches I07, M01).
const PYTHON: [number, number, number, number][] = [
  [1.0, 7.0, 25.0, 0.00563855384336188],
  [2.5, 8.2, 30.0, 0.28220369812650486],
  [0.5, 6.5, 18.0, 0.0005394931455159034],
  [4.0, 8.8, 32.0, 1.468856009459469],
];

// Copie de `GET /api/reperes` (terrain.reperes) pour le test.
const REPERES: Record<string, Repere> = {
  o2: { libelle: 'Oxygène dissous', unite: 'mg/L', bas: 3, haut: null, texte: 'hypoxie (seuil du pilote)' },
  no2: { libelle: 'Nitrite', unite: 'mg N/L', bas: null, haut: 2, texte: 'nitrite chronique' },
  nh3_libre: { libelle: 'NH₃ libre', unite: 'mg N/L', bas: null, haut: 0.08, texte: 'NH₃ libre toxique' },
  ph: { libelle: 'pH', unite: '', bas: 6.5, haut: 8.5, texte: 'hors de 6,5–8,5' },
};

describe('NH₃ libre', () => {
  it.each(PYTHON)('TAN %p, pH %p, %p °C = Python à 1 %%', (tan, ph, t, attendu) => {
    expect(Math.abs(nh3Libre(tan, ph, t) - attendu) / attendu).toBeLessThan(0.01);
  });
});

describe('dépassements', () => {
  it('O₂ 2,5 donne une alerte, 3,5 aucune', () => {
    const d = depassements({ o2: 2.5 }, REPERES);
    expect(d).toHaveLength(1);
    expect(d[0].texte).toBe('Oxygène dissous 2,5\u202fmg/L < 3 : hypoxie (seuil du pilote)');
    expect(depassements({ o2: 3.5 }, REPERES)).toEqual([]);
  });
  it('NH₃ libre calculé quand TAN, pH et T sont saisis', () => {
    const d = depassements({ tan: 2.5, ph: 8.2, temp: 30 }, REPERES);
    expect(d.map((x) => x.cle)).toEqual(['nh3_libre']);
  });
  it('plage du pH des deux côtés', () => {
    expect(depassements({ ph: 6.2 }, REPERES)[0].texte).toContain('hors de 6,5–8,5');
    expect(depassements({ ph: 9 }, REPERES)).toHaveLength(1);
    expect(depassements({ ph: 7.4 }, REPERES)).toEqual([]);
  });
  it('sans repère, rien', () => {
    expect(depassements({ o2: 0.5 }, {})).toEqual([]);
  });
});
