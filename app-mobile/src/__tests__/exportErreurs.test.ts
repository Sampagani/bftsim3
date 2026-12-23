import { describe, expect, it } from '@jest/globals';

import { champ, csvMesDonnees } from '@/lib/exportDonnees';
import { ajouterErreur, lireErreurs } from '@/lib/journalErreurs';

describe('V04 : export CSV', () => {
  it('protège séparateur, guillemets et formules', () => {
    expect(champ('a;b')).toBe('"a;b"');
    expect(champ('dit "oui"')).toBe('"dit ""oui"""');
    expect(champ('=1+1')).toBe("'=1+1");
    expect(champ(null)).toBe('');
  });
  it('une ligne par saisie, triées par jour', () => {
    const csv = csvMesDonnees([{ bassin: 'B1', lignes: [
      { uuid: '2', type: 'mesure', jour: 3, quand: 0, titre: 'Mesures', detail: 'O2 5', par: '', statut: 'attente' },
      { uuid: '1', type: 'bilan', jour: 1, quand: Date.UTC(2026, 0, 1), titre: 'Bilan', detail: 'ok', par: 'Ali', statut: 'serveur' },
    ] }]);
    const l = csv.replace('\uFEFF', '').trim().split('\r\n');
    expect(l[0]).toBe('bassin;jour;date;type;saisie;detail;par;etat');
    expect(l[1]).toBe('B1;1;2026-01-01T00:00:00.000Z;bilan;Bilan;ok;Ali;reçue');
    expect(l[2]).toBe('B1;3;;mesure;Mesures;O2 5;ce téléphone;en attente');
  });
});

describe('B09 : journal des erreurs', () => {
  it('garde les 200 dernières, la plus récente en tête', () => {
    let l = lireErreurs(null);
    for (let i = 0; i < 205; i++) l = ajouterErreur(l, { quand: String(i), source: 's', message: 'm' + i });
    expect(l).toHaveLength(200);
    expect(l[0].message).toBe('m204');
  });
  it('masque un code ou un jeton', () => {
    expect(ajouterErreur([], { quand: '', source: '', message: 'refus code=ABC123 ici' })[0].message).toBe('refus code=… ici');
  });
  it('texte abîmé : liste vide', () => expect(lireErreurs('{x')).toEqual([]));
});
