import { describe, expect, it } from '@jest/globals';

import { CLES, etapesStockage, VERSION_STOCKAGE } from '../lib/cles';
import {
  aEnvoyer, annulation, BaseSql, compter, Depot, depotSql, depotTexte, Entree, envoyerJournal, Issue, IssueLot, MIGRATIONS, migrer,
  marqueTache, nouvelleSaisie, refusees, saisieLocale,
} from '../lib/journal';
import { migrerStockage, OutilsStockage } from '../lib/versionStockage';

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

let n = 0;
const uuid = () => `u${++n}`;
const corps = (o2: number) => ({ valeurs: { o2 }, remarque: '' });

async function depotSqlNeuf(): Promise<Depot> {
  const b = baseMemoire();
  await migrer(b);
  return depotSql(b);
}

function depotTexteNeuf(): Depot {
  let t: string | null = null;
  return depotTexte(async () => t, async (v) => void (t = v));
}

describe('migrations SQLite (F03)', () => {
  it('crée la table puis ne rejoue rien', async () => {
    const b = baseMemoire();
    expect(await migrer(b)).toBe(MIGRATIONS.length);
    expect((await b.getFirstAsync<{ user_version: number }>('PRAGMA user_version'))?.user_version).toBe(MIGRATIONS.length);
    await depotSql(b).ajouter(nouvelleSaisie('a', 'B1', 3, corps(5), 1));
    // Une nouvelle migration ne joue qu'elle-même et garde les données.
    await migrer(b, [...MIGRATIONS, 'ALTER TABLE entrees ADD COLUMN essai TEXT;']);
    expect((await b.getFirstAsync<{ user_version: number }>('PRAGMA user_version'))?.user_version).toBe(MIGRATIONS.length + 1);
    expect(await depotSql(b).toutes()).toHaveLength(1);
  });

  it('refuse un uuid en double', async () => {
    const d = await depotSqlNeuf();
    await d.ajouter(nouvelleSaisie('a', 'B1', 3, corps(5), 1));
    await expect(d.ajouter(nouvelleSaisie('a', 'B1', 4, corps(6), 2))).rejects.toThrow();
    const t = depotTexteNeuf();
    await t.ajouter(nouvelleSaisie('a', 'B1', 3, corps(5), 1));
    await expect(t.ajouter(nouvelleSaisie('a', 'B1', 4, corps(6), 2))).rejects.toThrow();
  });
});

describe.each([['SQLite', depotSqlNeuf], ['texte (web)', async () => depotTexteNeuf()]])('journal en ajout seul (%s)', (_nom, neuf) => {
  it('annuler ajoute une entrée et n’efface rien (F04)', async () => {
    const d = await neuf();
    const s = nouvelleSaisie(uuid(), 'B1', 3, corps(5), 10);
    await d.ajouter(s);
    await d.marquer(s.uuid, { refus: 'o2 hors limites' });
    expect(refusees(await d.toutes())).toHaveLength(1);
    await d.ajouter(annulation(uuid(), s, 20));
    const t = await d.toutes();
    expect(t).toHaveLength(2);
    expect(compter(t)).toEqual({ attente: 0, refus: 0 });
  });

  it('hors ligne : 3 saisies, puis en ligne : 0 en attente (F06)', async () => {
    const d = await neuf();
    for (const [i, b] of ['B1', 'B2', 'B3'].entries()) await d.ajouter(nouvelleSaisie(uuid(), b, 4, corps(5 + i), 100 + i));
    let reseau = false;
    const envoyer = async (): Promise<Issue> => (reseau ? { ok: true } : { plusTard: true });
    expect((await envoyerJournal(d, envoyer, () => 200)).reste).toBe(3);
    expect(compter(await d.toutes()).attente).toBe(3);
    reseau = true;
    const r = await envoyerJournal(d, envoyer, () => 300);
    expect(r.envoyees.map((e) => e.bassin)).toEqual(['B1', 'B2', 'B3']); // dans l'ordre de saisie
    expect(compter(await d.toutes())).toEqual({ attente: 0, refus: 0 });
  });

  it('un refus 422 est gardé avec son motif (F07)', async () => {
    const d = await neuf();
    await d.ajouter(nouvelleSaisie(uuid(), 'B1', 4, corps(5), 1));
    await d.ajouter(nouvelleSaisie(uuid(), 'B2', 4, corps(5), 2));
    const r = await envoyerJournal(d, async (e) => (e.bassin === 'B1' ? { refus: 'impossible de saisir des mesures pour un jour futur' } : { ok: true }), () => 9);
    expect(r).toMatchObject({ refusees: 1, reste: 0 });
    const ref = refusees(await d.toutes());
    expect(ref.map((e) => [e.bassin, e.refus])).toEqual([['B1', 'impossible de saisir des mesures pour un jour futur']]);
  });
});

describe('règles du journal', () => {
  it('la saisie la plus récente d’un jour remplace les précédentes', () => {
    const a = nouvelleSaisie('a', 'B1', 4, corps(5), 1);
    const b = nouvelleSaisie('b', 'B1', 4, corps(6), 2);
    const c = nouvelleSaisie('c', 'B1', 5, corps(7), 3);
    expect(aEnvoyer([a, b, c]).map((e) => e.uuid)).toEqual(['b', 'c']);
    expect(saisieLocale([a, b, c], 'B1', 4)?.valeurs).toEqual({ o2: 6 });
    // Corriger un refus : la nouvelle saisie remplace la refusée.
    const r: Entree = { ...a, refus: 'faux' };
    expect(compter([r, b])).toEqual({ attente: 1, refus: 0 });
    // Abandonner la dernière redonne vie à la précédente.
    expect(aEnvoyer([a, b, annulation('x', b, 3)]).map((e) => e.uuid)).toEqual(['a']);
    // Une saisie acceptée n'a plus rien de local.
    expect(saisieLocale([{ ...b, envoye_le: 5 }], 'B1', 4)).toBeNull();
  });
});

describe('version du stockage (B06, F05)', () => {
  function outilsMemoire(init: Record<string, string>): OutilsStockage & { m: Map<string, string> } {
    const m = new Map(Object.entries(init));
    return {
      m,
      lire: async (k) => m.get(k) ?? null,
      ecrire: async (k, v) => void (v === null ? m.delete(k) : m.set(k, v)),
      cles: async () => [...m.keys()],
    };
  }

  const ancienneFile = JSON.stringify([
    { bassin: 'B1', j: 3, corps: corps(4.5) },
    { bassin: 'B1', j: 4, corps: corps(5) },
    { bassin: 'B2', j: 4, corps: corps(6), refus: 'o2 hors limites' },
  ]);

  it('migre une ancienne file de 3 saisies sans perte, une seule fois', async () => {
    const o = outilsMemoire({ [CLES.fileV1]: ancienneFile, [CLES.cacheV1 + '/bassins']: '[]', [CLES.serveur]: 'x' });
    const d = await depotSqlNeuf();
    expect(await migrerStockage(o, CLES.version, etapesStockage(d, () => 1000))).toEqual({ avant: 1, apres: VERSION_STOCKAGE });
    const t = await d.toutes();
    expect(t.map((e) => [e.bassin, e.jour, JSON.parse(e.corps).valeurs.o2, e.refus])).toEqual([
      ['B1', 3, 4.5, null], ['B1', 4, 5, null], ['B2', 4, 6, 'o2 hors limites'],
    ]);
    expect(compter(t)).toEqual({ attente: 2, refus: 1 });
    expect([...o.m.keys()].sort()).toEqual([CLES.serveur, CLES.version].sort()); // file et ancien cache effacés
    // Rejouer ne fait rien.
    expect(await migrerStockage(o, CLES.version, etapesStockage(d, () => 2000))).toEqual({ avant: 2, apres: 2 });
    expect(await d.toutes()).toHaveLength(3);
  });

  it('une migration interrompue puis rejouée n’ajoute pas de doublon', async () => {
    const o = outilsMemoire({ [CLES.fileV1]: ancienneFile });
    const d = await depotSqlNeuf();
    const casse = { ...o, ecrire: async (k: string, v: string | null) => { if (k === CLES.fileV1) throw new Error('coupure'); await o.ecrire(k, v); } };
    await expect(migrerStockage(casse, CLES.version, etapesStockage(d, () => 1))).rejects.toThrow('coupure');
    expect(await o.lire(CLES.version)).toBeNull(); // version inchangée : sera rejouée
    await migrerStockage(o, CLES.version, etapesStockage(d, () => 2));
    expect(await d.toutes()).toHaveLength(3);
  });

  it('changer la version joue la nouvelle étape seulement', async () => {
    const o = outilsMemoire({ [CLES.version]: '2' });
    const vu: string[] = [];
    const etapes = [async () => void vu.push('1→2'), async () => void vu.push('2→3')];
    expect(await migrerStockage(o, CLES.version, etapes)).toEqual({ avant: 2, apres: 3 });
    expect(vu).toEqual(['2→3']);
  });
});

describe('dépôt texte : opérations concurrentes', () => {
  it('un marquage lancé pendant un ajout ne perd pas l’entrée ajoutée', async () => {
    let t: string | null = null;
    // Lecture et écriture lentes, comme AsyncStorage : sans file, « marquer » réécrirait l'ancienne liste.
    const lent = () => new Promise((r) => setTimeout(r, 5));
    const d = depotTexte(async () => (await lent(), t), async (v) => { await lent(); t = v; });
    await d.ajouter(nouvelleSaisie('a', 'B1', 3, corps(5), 1));
    await Promise.all([d.marquer('a', { envoye_le: 10 }), d.ajouter(nouvelleSaisie('b', 'B1', 4, corps(6), 2))]);
    const toutes = await d.toutes();
    expect(toutes.map((e) => e.uuid)).toEqual(['a', 'b']);
    expect(toutes[0].envoye_le).toBe(10);
  });
});

describe('envoi par lots (F11)', () => {
  it('120 entrées → 3 lots ; coupure au 2ᵉ lot, reprise sans renvoi', async () => {
    const d = await depotSqlNeuf();
    for (let k = 0; k < 120; k++) await d.ajouter(marqueTache(`t${k}`, 'B1', 3, { tache: `repas-${k}`, etat: 'fait' }, k));
    const vus: number[] = [];
    let coupe = true;
    const lot = async (l: Entree[]): Promise<IssueLot> => {
      if (vus.length === 1 && coupe) {
        coupe = false;
        return { plusTard: true };
      }
      vus.push(l.length);
      return { refus: l[0].uuid === 't100' ? { t100: 'tâche inconnue' } : ({} as Record<string, string>) };
    };
    const une = async (): Promise<Issue> => ({ ok: true });
    const r1 = await envoyerJournal(d, une, () => 1, lot);
    expect(r1).toMatchObject({ reste: 70, lots: 1 });
    expect(r1.envoyees).toHaveLength(50);
    const r2 = await envoyerJournal(d, une, () => 2, lot);
    expect(r2).toMatchObject({ reste: 0, lots: 2, refusees: 1 });
    expect(vus).toEqual([50, 50, 20]);
    expect(compter(await d.toutes())).toEqual({ attente: 0, refus: 1 });
  });
  it('une mesure coupe le lot et part seule, dans l’ordre', async () => {
    const d = await depotSqlNeuf();
    await d.ajouter(marqueTache('a', 'B1', 3, { tache: 'x', etat: 'fait' }, 1));
    await d.ajouter(nouvelleSaisie('m', 'B1', 3, { valeurs: { o2: 5 }, remarque: '' }, 2));
    await d.ajouter(marqueTache('b', 'B1', 3, { tache: 'y', etat: 'fait' }, 3));
    const ordre: string[] = [];
    await envoyerJournal(d, async (e) => (ordre.push(e.uuid), { ok: true }), () => 1, async (l) => (ordre.push(l.map((e) => e.uuid).join('+')), { refus: {} }));
    expect(ordre).toEqual(['a', 'm', 'b']);
  });
});
