import { describe, expect, it } from '@jest/globals';

import type { EntreeRecue } from '@/api';
import { donneesEnAttente, filtrer, fusionner, resumeSemaine, titreTache } from '@/lib/historique';
import { annulation, marqueTache, nouveauBilan, nouvelleSaisie } from '@/lib/journal';

const srv = (uuid: string, type: string, jour: number, corps: Record<string, unknown>, recu: string): EntreeRecue =>
  ({ uuid, type, bassin: 'B1', jour, corps, par: 'ferme1:Ali', recu_le: recu });

describe('historique du bassin (J08, J09)', () => {
  it('fusionne serveur et téléphone par uuid, les plus récents d’abord', () => {
    const serveur = [srv('t1', 'tache', 4, { tache: 'repas-08:00', etat: 'fait', quantite: 1.5, unite: 'kg', par: 'Karim' }, '2026-12-22T07:05:00+00:00')];
    const journal = [
      marqueTache('t1', 'B1', 4, { tache: 'repas-08:00', etat: 'fait' }, 1), // déjà au serveur : pas de doublon
      { ...nouvelleSaisie('m1', 'B1', 5, { valeurs: { o2: 5, ph: 7 }, remarque: '' }, 2), envoye_le: 3 },
      marqueTache('t2', 'B2', 5, { tache: 'pesee', etat: 'fait' }, 4), // autre bassin
    ];
    const l = fusionner(serveur, journal, 'B1');
    expect(l.map((x) => x.uuid)).toEqual(['m1', 't1']);
    expect(l[1]).toMatchObject({ titre: 'Repas de 08:00', detail: 'Fait · 1,5 kg', par: 'Karim', statut: 'serveur' });
    expect(l[0]).toMatchObject({ titre: 'Mesures', detail: '2 valeurs', statut: 'envoyee' });
    expect(filtrer(l, 'tache', null).map((x) => x.uuid)).toEqual(['t1']);
    expect(filtrer(l, 'tout', 5).map((x) => x.uuid)).toEqual(['m1']);
  });

  it('nomme les tâches comme le plan', () => {
    expect(titreTache('apport-carbone_kg')).toBe('Carbone');
    expect(titreTache('releve-soir')).toBe('Relevé du soir');
  });
});

describe('résumé de la semaine (J12)', () => {
  it('compte la dernière action de chaque tâche et le dernier bilan de chaque jour', () => {
    const journal = [
      marqueTache('a', 'B1', 10, { tache: 'repas-08:00', etat: 'fait' }, 1),
      marqueTache('b', 'B1', 10, { tache: 'repas-08:00', etat: 'defait' }, 2),
      marqueTache('c', 'B1', 11, { tache: 'repas-08:00', etat: 'fait' }, 3),
      marqueTache('d', 'B1', 11, { tache: 'apport-sel_kg', etat: 'annule', motif: 'Pluie' }, 4),
      marqueTache('e', 'B1', 2, { tache: 'pesee', etat: 'fait' }, 5), // hors semaine
      nouveauBilan('f', 'B1', 11, { morts: 3, comportement: [], eau: null, note: '' }, 6),
      nouveauBilan('g', 'B1', 11, { morts: 4, comportement: [], eau: null, note: '' }, 7),
      nouvelleSaisie('h', 'B1', 12, { valeurs: { o2: 5 }, remarque: '' }, 8),
    ];
    expect(resumeSemaine(fusionner([], journal, 'B1'), 12)).toEqual({ faites: 1, annulees: 1, morts: 4, joursMesures: 1, bilans: 1 });
  });
});

describe('données en attente (F12)', () => {
  it('attente puis refus, sans les annulées ni les envoyées ; dernier envoi', () => {
    const a = marqueTache('a', 'B1', 3, { tache: 'repas-08h', etat: 'fait' }, 10);
    const m = nouvelleSaisie('m', 'B2', 3, { valeurs: { o2: 5, ph: 7 }, remarque: '' }, 20);
    const r = { ...nouvelleSaisie('r', 'B1', 9, { valeurs: { o2: 4 }, remarque: '' }, 5), refus: 'jour futur' };
    const ok = { ...marqueTache('ok', 'B1', 2, { tache: 'pesee', etat: 'fait' }, 1), envoye_le: 99 };
    const x = nouvelleSaisie('x', 'B1', 3, { valeurs: { o2: 6 }, remarque: '' }, 30);
    const d = donneesEnAttente([a, m, r, ok, x, annulation('y', x, 31)]);
    expect(d.lignes.map((l) => [l.uuid, l.statut, l.bassin])).toEqual([['a', 'attente', 'B1'], ['m', 'attente', 'B2'], ['r', 'refusee', 'B1']]);
    expect(d.lignes[2].motif).toBe('jour futur');
    expect(d.lignes[0].titre).toBe('Repas de 08h');
    expect(d.lignes[1].detail).toBe('2 valeurs');
    expect(d).toMatchObject({ attente: 2, refus: 1, dernierEnvoi: 99 });
    expect(donneesEnAttente([]).dernierEnvoi).toBeNull();
  });
});
