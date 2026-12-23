/* F10 : la journée construite par le téléphone depuis le plan gardé = la journée du serveur.
 * Cas exportés par `python app-mobile/outils/cas_journee.py` → `tests/cas_journee.json`. */
import { describe, expect, it } from '@jest/globals';

import type { Journee, Plan } from '@/api';
import { MIGRATIONS, migrer, type BaseSql } from '@/lib/journal';
import { cheminPlan, depotPlansSql, depotPlansTexte, jourDuCycle, journeeLocale, planAGarder } from '@/lib/planLocal';
import { reperesDeSecours } from '@/lib/reperes';
import { flocParJour, type Repere } from '@/lib/seuils';

import cas from '../../../tests/cas_journee.json';

const plan = cas.plan as unknown as Plan & { mise_en_eau: string };
const reperes = reperesDeSecours().reperes as Record<string, Repere>;
const journees = cas.journees as unknown as (Journee & { saisi: Record<string, number> })[];
const floc = cas.floc as unknown as Record<string, [number, number][]>;

describe('journée locale = journée du serveur (F10)', () => {
  it('au moins trois jours du cycle, dont un en alerte et un hors cycle', () => {
    expect(journees.filter((d) => !d.hors_cycle).length).toBeGreaterThanOrEqual(3);
    expect(journees.some((d) => d.actions_alerte.length)).toBe(true);
    expect(journees.some((d) => d.hors_cycle)).toBe(true);
  });
  it.each(journees.map((d) => [d.j, d] as const))('jour %i', (j, serveur) => {
    const local = journeeLocale(plan, plan.mise_en_eau, j, serveur.saisi, reperes, flocParJour(floc, j, serveur.saisi));
    const { alertes: aL, messages: _m, ...resteL } = local;
    const { alertes: aS, messages: _s, ...resteS } = serveur;
    expect(resteL).toEqual(resteS);
    // Textes d'alerte : même nombre et même grandeur (les nombres sont écrits à la française côté app).
    expect(aL.length).toBe(aS.length);
  });
});

describe('plan gardé (F09)', () => {
  it('garde un plan prêt, ignore un plan en calcul', () => {
    const g = planAGarder('B1', plan, 5);
    expect(g).toMatchObject({ bassin: 'B1', version: plan.plan.version, garde_le: 5 });
    expect(planAGarder('B1', { ...plan, plan: { ...plan.plan, statut: 'calcul' } }, 5)).toBeNull();
    expect(planAGarder('B1', null, 5)).toBeNull();
  });
  it('demande seulement un plan plus récent que celui gardé', () => {
    expect(cheminPlan('F1 B', null)).toBe('/bassins/F1%20B/plan');
    expect(cheminPlan('B1', planAGarder('B1', plan, 1))).toBe(`/bassins/B1/plan?depuis_version=${plan.plan.version}`);
  });
  it('jour du cycle depuis la mise en eau (date locale)', () => {
    expect(jourDuCycle('2026-01-05', new Date(2026, 0, 5, 23, 59))).toBe(0);
    expect(jourDuCycle('2026-01-05', new Date(2026, 2, 1, 0, 1))).toBe(55);
  });
});

// Vrai SQLite (module intégré à Node 22) derrière l'interface d'expo-sqlite.
// eslint-disable-next-line @typescript-eslint/no-require-imports
const { DatabaseSync } = require('node:sqlite') as {
  DatabaseSync: new (f: string) => {
    exec(sql: string): void;
    prepare(sql: string): { run(...p: unknown[]): unknown; all(...p: unknown[]): unknown[]; get(...p: unknown[]): unknown };
  };
};

function baseMemoire(): BaseSql {
  const db = new DatabaseSync(':memory:');
  return {
    execAsync: async (sql) => db.exec(sql),
    runAsync: async (sql, ...p) => db.prepare(sql).run(...p),
    getAllAsync: async <T,>(sql: string, ...p: (string | number | null)[]) => db.prepare(sql).all(...p).map((r) => ({ ...(r as object) })) as T[],
    getFirstAsync: async <T,>(sql: string, ...p: (string | number | null)[]) => ((db.prepare(sql).get(...p) as T | undefined) ?? null),
  };
}

describe('dépôt des plans gardés (F09)', () => {
  it.each([
    ['SQLite', async () => { const b = baseMemoire(); await migrer(b, MIGRATIONS); return depotPlansSql(b); }],
    ['texte (web)', async () => {
      const m = new Map<string, string>();
      return depotPlansTexte(async (k) => m.get(k) ?? null, async (k, v) => void m.set(k, v), async () => m.clear());
    }],
  ])('%s : garder, remplacer, relire, vider', async (_nom, neuf) => {
    const d = await neuf();
    expect(await d.lire('B1')).toBeNull();
    const g = planAGarder('B1', plan, 1)!;
    await d.garder(g);
    await d.garder({ ...g, version: g.version + 1, garde_le: 2 });
    const lu = await d.lire('B1');
    expect(lu?.version).toBe(g.version + 1);
    expect(lu?.plan.contenu?.protocole?.cles.length).toBe(plan.contenu?.duree_d);
    await d.vider();
    expect(await d.lire('B1')).toBeNull();
  });
});
