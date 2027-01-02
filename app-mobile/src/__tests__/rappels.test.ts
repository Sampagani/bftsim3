import { describe, expect, it } from '@jest/globals';

import { creuxNocturne, type Tache } from '@/lib/maJournee';
import { dansLaNuit, difference, empreinte, heureSaisie, hhmm, lireReglages, rappelsDuJour, REGLAGES_DEFAUT, Reglages } from '@/lib/rappels';

function tache(p: Partial<Tache> & Pick<Tache, 'id' | 'bassin' | 'genre'>): Tache {
  return {
    nom: p.bassin === 'B1' ? 'Bassin 1' : 'Bassin Nord', jour: 14, moment: 'matin', heure: null, titre: p.id, detail: '',
    faite: false, etat: 'a_faire', suite: null, quantite: null, unite: '', pourquoi: '', cochable: true, cles: [], ...p,
  };
}

const T = [
  tache({ id: 'mesures-matin', bassin: 'B1', genre: 'mesures', cochable: false }),
  tache({ id: 'repas-08:00', bassin: 'B1', genre: 'repas', heure: '08:00', quantite: 0.75, unite: 'kg', titre: 'Repas de 08:00' }),
  tache({ id: 'repas-08:00', bassin: 'NORD', genre: 'repas', heure: '08:00', quantite: 1.79, unite: 'kg', titre: 'Repas de 08:00' }),
  tache({ id: 'repas-12:30', bassin: 'NORD', genre: 'repas', heure: '12:30', quantite: 1.79, unite: 'kg' }),
  tache({ id: 'apport-probiotique', bassin: 'NORD', genre: 'apport' }),
  tache({ id: 'releve-soir', bassin: 'NORD', genre: 'releve', cochable: false }),
];
const matin = new Date(2026, 11, 23, 6, 30);
const mj = { taches: T, urgences: [] };

describe('rappels du jour (K05)', () => {
  it('heures calculées et regroupées par heure', () => {
    const r = rappelsDuJour(mj, REGLAGES_DEFAUT, matin);
    expect(r.map((x) => `${x.type}@${hhmm(x.quand)}`)).toEqual(['mesures@07:00', 'repas@08:00', 'probiotique@12:00', 'repas@12:30', 'bilan@18:30']);
    const repas = r.find((x) => x.type === 'repas')!;
    expect(repas.titre).toBe('Repas de 08:00');
    expect(repas.corps).toBe('Bassin 1 : 0,75 kg · Bassin Nord : 1,79 kg');
    expect(repas.id).toBe('bftsim-repas-2026-12-23-0800');
  });
  it('liens profonds (K08) : un bassin → son écran, plusieurs → Ma journée', () => {
    const r = rappelsDuJour(mj, REGLAGES_DEFAUT, matin);
    expect(r.find((x) => x.type === 'bilan')!.url).toBe('/bassin/NORD/bilan?j=14');
    expect(r.find((x) => x.type === 'mesures')!.url).toBe('/bassin/B1/mesurer?j=14');
    expect(r.find((x) => x.type === 'repas')!.url).toBe('/journee');
  });
  it('rien pour le passé, ni pour une tâche faite ou annulée', () => {
    const faites = T.map((t) => (t.id === 'repas-12:30' ? { ...t, etat: 'fait' as const } : t.id === 'releve-soir' ? { ...t, etat: 'annule' as const } : t));
    const r = rappelsDuJour({ taches: faites, urgences: [] }, REGLAGES_DEFAUT, new Date(2026, 11, 23, 9, 0));
    expect(r.map((x) => x.type)).toEqual(['probiotique']);
  });
  it('« Plus tard » (J04) : rappel à l’heure choisie', () => {
    const jusqu = new Date(2026, 11, 23, 10, 15).getTime();
    const reportee = { ...T[1], etat: 'plus_tard' as const, suite: { etat: 'plus_tard' as const, quantite: null, unite: '', motif: '', jusqu_a: jusqu, par: '', quand: 0 } };
    const r = rappelsDuJour({ taches: [reportee], urgences: [] }, REGLAGES_DEFAUT, new Date(2026, 11, 23, 9, 15));
    expect(r).toHaveLength(1);
    expect(r[0]).toMatchObject({ type: 'plus_tard', quand: jusqu, titre: 'À faire maintenant : Repas de 08:00', url: '/journee' });
  });
  it('un type désactivé (K07) ne donne plus de rappel', () => {
    const reg: Reglages = { ...REGLAGES_DEFAUT, actifs: { ...REGLAGES_DEFAUT.actifs, repas: false } };
    expect(rappelsDuJour(mj, reg, matin).some((x) => x.type === 'repas')).toBe(false);
  });
  it('nuit silencieuse : glisse à la fin de la nuit, ou saute', () => {
    const reg: Reglages = { ...REGLAGES_DEFAUT, heureMesures: '05:00', heureBilan: '22:00' };
    const r = rappelsDuJour(mj, reg, new Date(2026, 11, 23, 4, 0));
    expect(hhmm(r.find((x) => x.type === 'mesures')!.quand)).toBe('06:00');
    expect(r.some((x) => x.type === 'bilan')).toBe(false);
    expect(dansLaNuit(new Date(2026, 11, 23, 23, 0).getTime(), REGLAGES_DEFAUT.nuit)).toBe(true);
    expect(dansLaNuit(new Date(2026, 11, 23, 12, 0).getTime(), REGLAGES_DEFAUT.nuit)).toBe(false);
    expect(dansLaNuit(new Date(2026, 11, 23, 23, 0).getTime(), { ...REGLAGES_DEFAUT.nuit, active: false })).toBe(false);
  });
  it('urgence : canal « urgences », tout de suite', () => {
    const r = rappelsDuJour({ taches: [], urgences: [{ bassin: 'NORD', nom: 'Bassin Nord', titre: 'x', texte: 'Oxygène bas' }] }, REGLAGES_DEFAUT, matin);
    expect(r[0]).toMatchObject({ type: 'urgence', canal: 'urgences', corps: 'Oxygène bas', url: '/bassin/NORD' });
  });
  it('réglages lus avec les valeurs par défaut', () => {
    expect(lireReglages(null)).toEqual(REGLAGES_DEFAUT);
    expect(lireReglages('pas du json')).toEqual(REGLAGES_DEFAUT);
    expect(lireReglages('{"actifs":{"repas":false}}').actifs).toEqual({ ...REGLAGES_DEFAUT.actifs, repas: false });
  });
});

describe('replanifier sans doublon (K06)', () => {
  const voulus = rappelsDuJour(mj, REGLAGES_DEFAUT, matin);
  it('première fois : tout est planifié', () => {
    expect(difference([], voulus, new Set()).planifier).toHaveLength(voulus.length);
  });
  it('deuxième fois, rien n’a changé : rien à faire', () => {
    const deja = voulus.map((r) => ({ id: r.id, empreinte: empreinte(r) }));
    expect(difference(deja, voulus, new Set())).toEqual({ annuler: [], planifier: [] });
  });
  it('une tâche faite : son rappel est annulé ; un texte changé est remplacé ; les rappels d’autres apps restent', () => {
    const deja = [...voulus.map((r) => ({ id: r.id, empreinte: empreinte(r) })), { id: 'autre-app', empreinte: null }];
    const sansBilan = voulus.filter((r) => r.type !== 'bilan').map((r) => (r.type === 'probiotique' ? { ...r, corps: 'changé' } : r));
    const d = difference(deja, sansBilan, new Set());
    expect(d.annuler.sort()).toEqual(['bftsim-bilan-2026-12-23-1830', 'bftsim-probiotique-2026-12-23-1200']);
    expect(d.planifier.map((r) => r.type)).toEqual(['probiotique']);
  });
  it('une urgence déjà montrée ne revient pas', () => {
    const u = rappelsDuJour({ taches: [], urgences: [{ bassin: 'N', nom: 'N', titre: '', texte: 'O2' }] }, REGLAGES_DEFAUT, matin);
    expect(difference([], u, new Set([u[0].id])).planifier).toEqual([]);
  });
});

describe('heureSaisie', () => {
  it('lit les formes courantes', () => {
    expect(heureSaisie('7:5')).toBe('07:05');
    expect(heureSaisie('18h30')).toBe('18:30');
    expect(heureSaisie('6')).toBe('06:00');
    expect(heureSaisie('6h')).toBe('06:00');
    expect(heureSaisie('24:00')).toBeNull();
    expect(heureSaisie('midi')).toBeNull();
  });
});

describe('R11 : aération de nuit', () => {
  it('creux sous 4 mg/L entre 0 h et 7 h', () => {
    const o2 = Array.from({ length: 24 }, (_, h) => (h < 7 ? 5 - h * 0.3 : 6));
    expect(creuxNocturne(o2)).toEqual({ heure: 6, valeur: 5 - 6 * 0.3 });
    expect(creuxNocturne(o2.map(() => 5))).toBeNull();
    expect(creuxNocturne(undefined)).toBeNull();
  });
  it('un rappel le soir, 30 min avant la nuit silencieuse', () => {
    const matin = new Date(2026, 11, 23, 9, 0);
    const r = rappelsDuJour({ taches: [], urgences: [], o2Nuit: [{ bassin: 'B1', nom: 'Nord', heure: 5, valeur: 3.4 }] }, REGLAGES_DEFAUT, matin);
    expect(r).toHaveLength(1);
    expect(r[0].type).toBe('aeration');
    expect(hhmm(r[0].quand)).toBe('20:30');
    expect(r[0].corps).toContain('Nord : 3,4 mg/L vers 05 h');
    const coupe = { ...REGLAGES_DEFAUT, actifs: { ...REGLAGES_DEFAUT.actifs, aeration: false } };
    expect(rappelsDuJour({ taches: [], urgences: [], o2Nuit: [{ bassin: 'B1', nom: 'Nord', heure: 5, valeur: 3.4 }] }, coupe, matin)).toHaveLength(0);
  });
});
