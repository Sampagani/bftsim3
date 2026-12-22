/* Journal local des saisies (F03–F08) : en ajout seul. Une saisie n'est jamais effacée ni
 * modifiée ; on la marque envoyée ou refusée, et l'éleveur l'abandonne par une nouvelle entrée
 * « annulation ». Chaque entrée porte un uuid créé sur le téléphone : le serveur pourra rejeter un
 * doublon (R05).
 *
 * Ce fichier est sans React ni module natif : la logique et le SQL sont testés sous Node
 * (node:sqlite). Le téléphone ouvre la base avec expo-sqlite (`src/depotJournal.ts`), le web garde
 * les entrées dans AsyncStorage (`src/depotJournal.web.ts`, voir docs/HORS_LIGNE.md). */

export type TypeEntree = 'mesures' | 'annulation' | 'tache';

/** « tache » (étape 6) : une tâche du plan cochée ou décochée. Gardée sur le téléphone ; envoyée au
 * serveur quand sa route existera (prompt 14). Décocher = nouvelle entrée, jamais d'effacement. */
export type CorpsTache = { tache: string; fait: boolean };

export type CorpsMesures = { valeurs: Record<string, number>; remarque: string };

export type Entree = {
  uuid: string;
  type: TypeEntree;
  bassin: string;
  jour: number;
  /** JSON : CorpsMesures pour « mesures », { cible: uuid } pour « annulation », CorpsTache pour « tache ». */
  corps: string;
  /** Millisecondes depuis 1970 (horloge du téléphone). */
  cree_le: number;
  envoye_le: number | null;
  refus: string | null;
};

// ------------------------------------------------------------------ état calculé

function cibleAnnulee(e: Entree): string | null {
  if (e.type !== 'annulation') return null;
  try {
    const c = JSON.parse(e.corps) as { cible?: unknown };
    return typeof c.cible === 'string' ? c.cible : null;
  } catch {
    return null;
  }
}

export function corpsMesures(e: Entree): CorpsMesures {
  try {
    const c = JSON.parse(e.corps) as Partial<CorpsMesures>;
    return { valeurs: c.valeurs ?? {}, remarque: c.remarque ?? '' };
  } catch {
    return { valeurs: {}, remarque: '' };
  }
}

/** Entrées encore « vivantes » : pour chaque bassin et chaque jour, la dernière saisie non annulée.
 * Elle remplace les précédentes : l'écran du jour les reprend toutes dans le formulaire, et le serveur
 * garde la dernière valeur de chaque mesure. Annuler la dernière redonne vie à celle d'avant. */
function vivantes(entrees: Entree[]): Entree[] {
  const annulees = new Set(entrees.map(cibleAnnulee).filter((x): x is string => x !== null));
  const derniere = new Map<string, Entree>();
  for (const e of entrees) {
    if (e.type !== 'mesures' || annulees.has(e.uuid)) continue;
    const k = `${e.bassin}\u0000${e.jour}`;
    const d = derniere.get(k);
    if (!d || e.cree_le >= d.cree_le) derniere.set(k, e);
  }
  return [...derniere.values()];
}

/** Saisies à envoyer, dans l'ordre où elles ont été faites. */
export function aEnvoyer(entrees: Entree[]): Entree[] {
  return vivantes(entrees)
    .filter((e) => e.envoye_le === null && e.refus === null)
    .sort((a, b) => a.cree_le - b.cree_le);
}

/** Saisies refusées par le serveur, que l'éleveur doit corriger ou abandonner. */
export function refusees(entrees: Entree[]): Entree[] {
  return vivantes(entrees).filter((e) => e.envoye_le === null && e.refus !== null);
}

export function compter(entrees: Entree[]): { attente: number; refus: number } {
  return { attente: aEnvoyer(entrees).length, refus: refusees(entrees).length };
}

/** La saisie locale la plus récente d'un jour, pas encore acceptée par le serveur : elle l'emporte
 * sur ce que le serveur connaît quand l'écran du jour s'ouvre. */
export function saisieLocale(entrees: Entree[], bassin: string, jour: number): CorpsMesures | null {
  const e = vivantes(entrees)
    .filter((x) => x.bassin === bassin && x.jour === jour && x.envoye_le === null)
    .sort((a, b) => b.cree_le - a.cree_le)[0];
  return e ? corpsMesures(e) : null;
}

/** Tâches cochées d'un bassin un jour donné : pour chaque tâche, la dernière entrée l'emporte. */
export function tachesFaites(entrees: Entree[], bassin: string, jour: number): Set<string> {
  const etat = new Map<string, { fait: boolean; t: number }>();
  for (const e of entrees) {
    if (e.type !== 'tache' || e.bassin !== bassin || e.jour !== jour) continue;
    let c: Partial<CorpsTache>;
    try {
      c = JSON.parse(e.corps) as Partial<CorpsTache>;
    } catch {
      continue;
    }
    if (typeof c.tache !== 'string') continue;
    const d = etat.get(c.tache);
    if (!d || e.cree_le >= d.t) etat.set(c.tache, { fait: c.fait === true, t: e.cree_le });
  }
  return new Set([...etat].filter(([, v]) => v.fait).map(([k]) => k));
}

// ------------------------------------------------------------------ création

export function marqueTache(uuid: string, bassin: string, jour: number, corps: CorpsTache, maintenant: number): Entree {
  return { uuid, type: 'tache', bassin, jour, corps: JSON.stringify(corps), cree_le: maintenant, envoye_le: null, refus: null };
}

export function nouvelleSaisie(uuid: string, bassin: string, jour: number, corps: CorpsMesures, maintenant: number): Entree {
  return { uuid, type: 'mesures', bassin, jour, corps: JSON.stringify(corps), cree_le: maintenant, envoye_le: null, refus: null };
}

export function annulation(uuid: string, cible: Entree, maintenant: number): Entree {
  return {
    uuid, type: 'annulation', bassin: cible.bassin, jour: cible.jour, corps: JSON.stringify({ cible: cible.uuid }),
    cree_le: maintenant, envoye_le: maintenant, refus: null, // rien à envoyer au serveur
  };
}

/** F05 : l'ancienne file JSON (`bftsim.file`, avant l'étape 5) devient des entrées du journal. */
export type AncienneSaisie = { bassin: string; j: number; corps: CorpsMesures; refus?: string };

export function depuisAncienneFile(file: AncienneSaisie[], uuid: () => string, maintenant: number): Entree[] {
  return file.map((s, i) => ({
    ...nouvelleSaisie(uuid(), s.bassin, s.j, s.corps, maintenant + i), // garde l'ordre
    refus: s.refus ?? null,
  }));
}

// ------------------------------------------------------------------ dépôt

export interface Depot {
  toutes(): Promise<Entree[]>;
  ajouter(e: Entree): Promise<void>;
  /** Seul changement permis à une ligne : son sort (envoyée ou refusée). */
  marquer(uuid: string, sort: { envoye_le: number } | { refus: string }): Promise<void>;
}

/** Ce qu'il faut d'une base SQLite : la forme d'expo-sqlite (SQLiteDatabase). */
export interface BaseSql {
  execAsync(sql: string): Promise<void>;
  runAsync(sql: string, ...params: (string | number | null)[]): Promise<unknown>;
  getAllAsync<T>(sql: string, ...params: (string | number | null)[]): Promise<T[]>;
  getFirstAsync<T>(sql: string, ...params: (string | number | null)[]): Promise<T | null>;
}

/** Migrations versionnées : la n-ième amène la base à la version n (PRAGMA user_version).
 * On ajoute à la fin, on ne modifie jamais une migration publiée. */
export const MIGRATIONS: string[] = [
  `CREATE TABLE IF NOT EXISTS entrees (
     uuid TEXT PRIMARY KEY NOT NULL,
     type TEXT NOT NULL,
     bassin TEXT NOT NULL,
     jour INTEGER NOT NULL,
     corps TEXT NOT NULL,
     cree_le INTEGER NOT NULL,
     envoye_le INTEGER,
     refus TEXT
   );
   CREATE INDEX IF NOT EXISTS entrees_attente ON entrees (envoye_le, cree_le);`,
];

export async function migrer(base: BaseSql, migrations: string[] = MIGRATIONS): Promise<number> {
  const v = (await base.getFirstAsync<{ user_version: number }>('PRAGMA user_version'))?.user_version ?? 0;
  for (let i = v; i < migrations.length; i++) {
    await base.execAsync(`BEGIN; ${migrations[i]} PRAGMA user_version = ${i + 1}; COMMIT;`);
  }
  return migrations.length;
}

export function depotSql(base: BaseSql): Depot {
  return {
    toutes: () => base.getAllAsync<Entree>('SELECT * FROM entrees ORDER BY cree_le'),
    async ajouter(e) {
      await base.runAsync(
        'INSERT INTO entrees (uuid, type, bassin, jour, corps, cree_le, envoye_le, refus) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
        e.uuid, e.type, e.bassin, e.jour, e.corps, e.cree_le, e.envoye_le, e.refus,
      );
    },
    async marquer(uuid, sort) {
      if ('envoye_le' in sort) await base.runAsync('UPDATE entrees SET envoye_le = ?, refus = NULL WHERE uuid = ?', sort.envoye_le, uuid);
      else await base.runAsync('UPDATE entrees SET refus = ? WHERE uuid = ?', sort.refus, uuid);
    },
  };
}

/** Dépôt sur un simple stockage clé → texte (web : AsyncStorage, soit localStorage). */
export function depotTexte(lire: () => Promise<string | null>, ecrire: (t: string) => Promise<void>): Depot {
  const charger = async (): Promise<Entree[]> => {
    try {
      return JSON.parse((await lire()) ?? '[]') as Entree[];
    } catch {
      return [];
    }
  };
  return {
    toutes: async () => (await charger()).sort((a, b) => a.cree_le - b.cree_le),
    async ajouter(e) {
      const t = await charger();
      if (t.some((x) => x.uuid === e.uuid)) throw new Error('uuid déjà présent');
      await ecrire(JSON.stringify([...t, e]));
    },
    async marquer(uuid, sort) {
      const t = await charger();
      await ecrire(JSON.stringify(t.map((x) => (x.uuid !== uuid ? x : 'envoye_le' in sort ? { ...x, envoye_le: sort.envoye_le, refus: null } : { ...x, refus: sort.refus }))));
    },
  };
}

// ------------------------------------------------------------------ envoi (F06, F07)

/** Résultat d'un envoi : accepté, refusé par le serveur (motif), ou à retenter plus tard. */
export type Issue = { ok: true } | { refus: string } | { plusTard: true };

/** Envoie les saisies en attente, une par une, dans l'ordre. S'arrête au premier « plus tard »
 * (réseau coupé, session à refaire) : les suivantes attendront le prochain essai. */
export async function envoyerJournal(depot: Depot, envoyer: (e: Entree) => Promise<Issue>, maintenant: () => number): Promise<{ envoyees: Entree[]; refusees: number; reste: number }> {
  const file = aEnvoyer(await depot.toutes());
  const envoyees: Entree[] = [];
  let refus = 0;
  for (let i = 0; i < file.length; i++) {
    const issue = await envoyer(file[i]);
    if ('plusTard' in issue) return { envoyees, refusees: refus, reste: file.length - i };
    if ('ok' in issue) {
      await depot.marquer(file[i].uuid, { envoye_le: maintenant() });
      envoyees.push(file[i]);
    } else {
      await depot.marquer(file[i].uuid, { refus: issue.refus });
      refus++;
    }
  }
  return { envoyees, refusees: refus, reste: 0 };
}
