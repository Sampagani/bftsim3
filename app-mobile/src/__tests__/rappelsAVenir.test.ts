/* Point 92 : les rappels des jours suivants sont planifiés d'avance, depuis le plan gardé. */
import { describe, expect, it, jest } from '@jest/globals';

import type { Plan } from '@/api';
import { planAGarder } from '@/lib/planLocal';
import { hhmm, RAPPELS_MAX, rappelsAVenir, rappelsDuJour, REGLAGES_DEFAUT } from '@/lib/rappels';
import { journeesSuivantes } from '@/rappels';

import cas from '../../../tests/cas_journee.json';

jest.mock('@/maJournee', () => ({ useMaJournee: jest.fn() }));
jest.mock('@/planGarde', () => ({ usePlansGardes: jest.fn() }));
jest.mock('@/notifications', () => ({ replanifier: jest.fn(), useOuvrirDepuisNotification: jest.fn() }));
jest.mock('@/reglagesRappels', () => ({ useReglagesRappels: jest.fn() }));

const plan = cas.plan as unknown as Plan;
const garde = planAGarder('B1', plan, 1);
const bassins = [{ bassin: 'B1', nom: 'Bassin 1' }];
const vide = { taches: [], urgences: [] };
const jourDe = (t: number) => new Date(t).getDate();

describe('rappels des jours suivants (point 92)', () => {
  // Mise en eau le 05/01/2026 ; on est le 10 au soir, tout est passé pour aujourd'hui.
  const soir = new Date(2026, 0, 10, 22, 0);
  it('app fermée ensuite : repas, mesures et bilan des 3 jours suivants sont programmés', () => {
    const r = rappelsAVenir(vide, journeesSuivantes(bassins, [garde], soir), REGLAGES_DEFAUT, soir);
    expect([...new Set(r.map((x) => jourDe(x.quand)))]).toEqual([11, 12, 13]);
    const demain = r.filter((x) => jourDe(x.quand) === 11);
    expect(demain.filter((x) => x.type === 'repas').length).toBe(plan.contenu!.consignes[6].heures_repas.length);
    expect(demain.some((x) => x.type === 'mesures' && hhmm(x.quand) === '07:00' && x.url === '/bassin/B1/mesurer?j=6')).toBe(true);
    expect(demain.some((x) => x.type === 'bilan')).toBe(true);
    expect(new Set(r.map((x) => x.id)).size).toBe(r.length);
  });
  it('après la fin du cycle ou sans plan gardé : rien', () => {
    expect(rappelsAVenir(vide, journeesSuivantes(bassins, [garde], new Date(2026, 1, 20)), REGLAGES_DEFAUT, new Date(2026, 1, 20))).toEqual([]);
    expect(rappelsAVenir(vide, journeesSuivantes(bassins, [null], soir), REGLAGES_DEFAUT, soir)).toEqual([]);
  });
  it('jamais plus que ce que le téléphone peut garder, les plus proches d’abord', () => {
    const regl = { ...REGLAGES_DEFAUT, nuit: { ...REGLAGES_DEFAUT.nuit, active: false } };
    const mj = { taches: Array.from({ length: 30 }, (_, i) => ({ ...journeesSuivantes(bassins, [garde], soir)[0].taches.find((t) => t.genre === 'repas')!, heure: `${String(7 + Math.floor(i / 4)).padStart(2, '0')}:${String((i % 4) * 15).padStart(2, '0')}` })) };
    const r = rappelsAVenir(vide, [mj, mj, mj], regl, soir);
    expect(r).toHaveLength(RAPPELS_MAX);
    expect(jourDe(r[0].quand)).toBe(11);
  });
  it('deux urgences différentes du même bassin le même jour sonnent toutes les deux', () => {
    const u = (texte: string) => ({ bassin: 'B1', nom: 'Bassin 1', titre: '', texte });
    const r = rappelsDuJour({ taches: [], urgences: [u('Oxygène bas'), u('Mortalité anormale')] }, REGLAGES_DEFAUT, soir);
    expect(new Set(r.map((x) => x.id)).size).toBe(2);
    expect(rappelsDuJour({ taches: [], urgences: [u('Oxygène bas')] }, REGLAGES_DEFAUT, soir)[0].id).toBe(r.find((x) => x.corps === 'Oxygène bas')!.id);
  });
});
