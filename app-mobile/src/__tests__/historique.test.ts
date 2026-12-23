import { describe, expect, it } from '@jest/globals';

import type { EntreeRecue } from '@/api';
import { filtrer, fusionner, resumeSemaine, titreTache } from '@/lib/historique';
import { marqueTache, nouveauBilan, nouvelleSaisie } from '@/lib/journal';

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
