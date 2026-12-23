import { describe, expect, it } from '@jest/globals';

import { bilansDuJour, brouillonVide, BROUILLON_VIDE, cheminPhotoBilan, corpsBilan, fauteMorts, lireBrouillon, viderFile } from '@/lib/bilan';
import { nouveauBilan } from '@/lib/journal';

describe('bilan du soir (L01, L04, L05)', () => {
  it('brouillon : relu tel quel, illisible = vide', () => {
    const b = { morts: '2', comportement: ['Calmes'], eau: 'Marron', note: 'ok', photo: null };
    expect(lireBrouillon(JSON.stringify(b))).toEqual(b);
    expect(lireBrouillon('{pas du json')).toEqual(BROUILLON_VIDE);
    expect(brouillonVide(BROUILLON_VIDE)).toBe(true);
  });

  it('morts : entier positif ou vide', () => {
    expect(fauteMorts('')).toBeNull();
    expect(fauteMorts('0')).toBeNull();
    expect(fauteMorts('2,5')).not.toBeNull();
    expect(fauteMorts('-1')).not.toBeNull();
  });

  it('corps : refuse un bilan vide, garde le chemin de la photo', () => {
    expect(corpsBilan(BROUILLON_VIDE, null)).toHaveProperty('faute');
    expect(corpsBilan({ ...BROUILLON_VIDE, morts: '0' }, null)).toEqual({ morts: 0, comportement: [], eau: null, note: '', photo: null });
    expect(corpsBilan({ ...BROUILLON_VIDE, photo: 'file:///x.jpg' }, 'bilans/B1/j3-u.jpg')).toMatchObject({ morts: null, photo: 'bilans/B1/j3-u.jpg' });
  });

  it('bilans déjà notés du jour, le plus récent d’abord', () => {
    const j = [nouveauBilan('a', 'B1', 3, { morts: 1, comportement: [], eau: null, note: '' }, 1), nouveauBilan('b', 'B1', 3, { morts: 2, comportement: [], eau: null, note: '' }, 2), nouveauBilan('c', 'B1', 4, { morts: 9, comportement: [], eau: null, note: '' }, 3)];
    expect(bilansDuJour(j, 'B1', 3).map((x) => x.morts)).toEqual([2, 1]);
  });
});

describe('photos du bilan (L02, L03)', () => {
  it('chemin sans caractère risqué', () => {
    expect(cheminPhotoBilan('F1 NORD/x', 3, 'u1')).toBe('bilans/F1_NORD_x/j3-u1.jpg');
  });

  it('file : garde ce qui échoue, compte les essais, un doublon vaut envoyé', async () => {
    const file = [{ uri: 'a', chemin: 'c1', essais: 0 }, { uri: 'b', chemin: 'c2', essais: 1 }, { uri: 'c', chemin: 'c3', essais: 0 }];
    const r = await viderFile(file, async (p) => {
      if (p.chemin === 'c1') return 'ok';
      if (p.chemin === 'c2') return 'deja';
      throw new Error('coupure');
    });
    expect(r.envoyees).toBe(2);
    expect(r.reste).toEqual([{ uri: 'c', chemin: 'c3', essais: 1, derniere_faute: 'coupure' }]);
  });
});
