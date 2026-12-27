/* Journal local des saisies (F03–F08) : en ajout seul. Une saisie n'est jamais effacée ni
 * modifiée ; on la marque envoyée ou refusée, et l'éleveur l'abandonne par une nouvelle entrée
 * « annulation ». Chaque entrée porte un uuid créé sur le téléphone : le serveur pourra rejeter un
 * doublon (R05).
 *
 * Ce fichier est sans React ni module natif : la logique et le SQL sont testés sous Node
 * (node:sqlite). Le téléphone ouvre la base avec expo-sqlite (`src/depotJournal.ts`), le web garde
 * les entrées dans AsyncStorage (`src/depotJournal.web.ts`, voir docs/HORS_LIGNE.md). */

export type TypeEntree = 'mesures' | 'annulation' | 'tache' | 'bilan' | 'message';

/** Ce que l'éleveur a fait d'une tâche : faite, défaite (retour à « à faire »), reportée, annulée. */
export type EtatTache = 'fait' | 'defait' | 'plus_tard' | 'annule';

/** « tache » : une action sur une tâche du plan (J01–J05). Chaque action est une nouvelle entrée ;
 * la dernière l'emporte, rien n'est effacé. `fait` : forme de l'étape 6 (avant `etat`), encore lue. */
export type CorpsTache = {
  tache: string;
  etat?: EtatTache;
  fait?: boolean;
  /** Quantité réellement donnée (J03), dans l'unité du plan. */
  quantite?: number | null;
  unite?: string;
  /** Motif d'annulation (J05). */
  motif?: string;
  /** « Plus tard » : à refaire à cette heure (ms depuis 1970, J04). */
  jusqu_a?: number | null;
  /** Qui l'a fait (nom du profil, J09). */
  par?: string;
};

/** « bilan » : bilan du soir d'un bassin (L01). */
export type CorpsBilan = { morts: number | null; comportement: string[]; eau: string | null; note: string; photo?: string | null; par?: string };

/** « message » : suite donnée à un message du conseiller (J11). */
export type CorpsMessage = { message: number; statut: 'lu' | 'fait'; reponse: string };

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

/** Types envoyés tels quels au serveur (POST /api/journal), chacun pour lui-même. */
const ENVOYES_TELS_QUELS: TypeEntree[] = ['tache', 'bilan', 'message'];

/** Entrées à envoyer ou refusées : les mesures vivantes, et toutes les entrées tâche, bilan et message
 * non annulées (chacune compte : l'historique du serveur garde chaque action). */
function aSuivre(entrees: Entree[]): Entree[] {
  const annulees = new Set(entrees.map(cibleAnnulee).filter((x): x is string => x !== null));
  const autres = entrees.filter((e) => ENVOYES_TELS_QUELS.includes(e.type) && !annulees.has(e.uuid));
  return [...vivantes(entrees), ...autres];
}

/** Saisies à envoyer, dans l'ordre où elles ont été faites. */
export function aEnvoyer(entrees: Entree[]): Entree[] {
  return aSuivre(entrees)
    .filter((e) => e.envoye_le === null && e.refus === null)
    .sort((a, b) => a.cree_le - b.cree_le);
}

/** Saisies refusées par le serveur, que l'éleveur doit corriger ou abandonner. */
export function refusees(entrees: Entree[]): Entree[] {
  return aSuivre(entrees).filter((e) => e.envoye_le === null && e.refus !== null);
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

export function lireCorpsTache(e: Entree): CorpsTache | null {
  try {
    const c = JSON.parse(e.corps) as Partial<CorpsTache>;
    return typeof c.tache === 'string' ? (c as CorpsTache) : null;
  } catch {
    return null;
  }
}

/** État d'une action : `etat`, sinon la forme de l'étape 6 (`fait`). */
export function etatDe(c: CorpsTache): EtatTache {
  return c.etat ?? (c.fait === true ? 'fait' : 'defait');
}

export type SuiteTache = { etat: EtatTache; quantite: number | null; unite: string; motif: string; jusqu_a: number | null; par: string; quand: number };

/** Dernière action de chaque tâche d'un bassin un jour donné (la plus récente l'emporte). */
export function suitesTaches(entrees: Entree[], bassin: string, jour: number): Map<string, SuiteTache> {
  const out = new Map<string, SuiteTache>();
  for (const e of entrees) {
    if (e.type !== 'tache' || e.bassin !== bassin || e.jour !== jour) continue;
    const c = lireCorpsTache(e);
    if (!c) continue;
    const d = out.get(c.tache);
    if (d && e.cree_le < d.quand) continue;
    out.set(c.tache, {
      etat: etatDe(c), quantite: c.quantite ?? null, unite: c.unite ?? '', motif: c.motif ?? '',
      jusqu_a: c.jusqu_a ?? null, par: c.par ?? '', quand: e.cree_le,
    });
  }
  return out;
}

/** Tâches faites d'un bassin un jour donné. */
export function tachesFaites(entrees: Entree[], bassin: string, jour: number): Set<string> {
  return new Set([...suitesTaches(entrees, bassin, jour)].filter(([, v]) => v.etat === 'fait').map(([k]) => k));
}

/** Corps envoyé au serveur (POST /api/journal) : la forme de l'étape 6 devient un `etat`, le bilan
 * porte ses observations en une phrase (remarque du jour au serveur). */
/** Secondes écoulées depuis la saisie, à l'horloge du téléphone. Le serveur en déduit l'heure de la
 * saisie avec sa propre horloge : une saisie restée hors ligne n'écrase pas une plus récente. */
export function ageSecondes(e: Pick<Entree, 'cree_le'>, maintenant: number): number {
  return Math.max(0, Math.round((maintenant - e.cree_le) / 1000));
}

export function corpsServeur(e: Entree): Record<string, unknown> {
  let c: Record<string, unknown>;
  try {
    c = JSON.parse(e.corps) as Record<string, unknown>;
  } catch {
    c = {};
  }
  if (e.type === 'tache') {
    const t = lireCorpsTache(e);
    if (t) {
      const { fait: _ancien, ...reste } = t;
      return { ...reste, etat: etatDe(t) };
    }
  }
  if (e.type === 'bilan') return { ...c, observations: observationsBilan(c as Partial<CorpsBilan>) };
  return c;
}

/** « Comportement : calmes, mangent bien. Eau : marron. Note. » */
export function observationsBilan(b: Partial<CorpsBilan>): string {
  const morceaux: string[] = [];
  if (b.comportement?.length) morceaux.push(`Comportement : ${b.comportement.join(', ')}.`);
  if (b.eau) morceaux.push(`Eau : ${b.eau}.`);
  if (b.note?.trim()) morceaux.push(b.note.trim());
  return morceaux.join(' ');
}

/** J11 : réponses aux messages du conseiller notées sur le téléphone (id du message → réponse). */
export function reponsesLocales(entrees: Entree[], bassin: string): Map<number, string> {
  const out = new Map<number, string>();
  for (const e of entrees) {
    if (e.type !== 'message' || e.bassin !== bassin) continue;
    try {
      const c = JSON.parse(e.corps) as Partial<CorpsMessage>;
      if (typeof c.message === 'number') out.set(c.message, c.reponse ?? '');
    } catch {
      /* entrée illisible */
    }
  }
  return out;
}

// ------------------------------------------------------------------ création

export function marqueTache(uuid: string, bassin: string, jour: number, corps: CorpsTache, maintenant: number): Entree {
  return { uuid, type: 'tache', bassin, jour, corps: JSON.stringify(corps), cree_le: maintenant, envoye_le: null, refus: null };
}

export function nouveauBilan(uuid: string, bassin: string, jour: number, corps: CorpsBilan, maintenant: number): Entree {
  return { uuid, type: 'bilan', bassin, jour, corps: JSON.stringify(corps), cree_le: maintenant, envoye_le: null, refus: null };
}

export function suiteMessage(uuid: string, bassin: string, jour: number, corps: CorpsMessage, maintenant: number): Entree {
  return { uuid, type: 'message', bassin, jour, corps: JSON.stringify(corps), cree_le: maintenant, envoye_le: null, refus: null };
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
  // F09 : dernier plan prêt de chaque bassin, pour construire la journée sans réseau.
  `CREATE TABLE IF NOT EXISTS plans (
     bassin TEXT PRIMARY KEY NOT NULL,
     version INTEGER NOT NULL,
     contenu TEXT NOT NULL,
     garde_le INTEGER NOT NULL
   );`,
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

/** Dépôt sur un simple stockage clé → texte (web : AsyncStorage, soit localStorage).
 * Chaque opération lit tout puis réécrit tout : elles passent l'une après l'autre (file), sinon un
 * « marquer » lancé pendant un « ajouter » réécrirait l'ancienne liste et perdrait l'entrée ajoutée. */
export function depotTexte(lire: () => Promise<string | null>, ecrire: (t: string) => Promise<void>): Depot {
  const charger = async (): Promise<Entree[]> => {
    try {
      return JSON.parse((await lire()) ?? '[]') as Entree[];
    } catch {
      return [];
    }
  };
  let file: Promise<unknown> = Promise.resolve();
  const enFile = <T>(f: () => Promise<T>): Promise<T> => {
    const r = file.then(f, f);
    file = r.catch(() => undefined);
    return r;
  };
  return {
    toutes: () => enFile(async () => (await charger()).sort((a, b) => a.cree_le - b.cree_le)),
    ajouter: (e) => enFile(async () => {
      const t = await charger();
      if (t.some((x) => x.uuid === e.uuid)) throw new Error('uuid déjà présent');
      await ecrire(JSON.stringify([...t, e]));
    }),
    marquer: (uuid, sort) => enFile(async () => {
      const t = await charger();
      await ecrire(JSON.stringify(t.map((x) => (x.uuid !== uuid ? x : 'envoye_le' in sort ? { ...x, envoye_le: sort.envoye_le, refus: null } : { ...x, refus: sort.refus }))));
    }),
  };
}

// ------------------------------------------------------------------ envoi (F06, F07)

/** Résultat d'un envoi : accepté, refusé par le serveur (motif), ou à retenter plus tard. */
export type Issue = { ok: true } | { refus: string } | { plusTard: true };

/** F11 : entrées envoyées ensemble (tâches, bilans, messages) ; le serveur en accepte 200 au plus. */
export const TAILLE_LOT = 50;

/** Envoi groupé : refus par uuid (les autres sont acceptées), ou « plus tard » pour tout le lot. */
export type IssueLot = { refus: Record<string, string> } | { plusTard: true };

/** Envoie les saisies en attente dans l'ordre. Les mesures partent une par une (PUT du jour) ; avec
 * `envoyerLot`, les autres entrées partent par lots de TAILLE_LOT (F11). S'arrête au premier
 * « plus tard » (réseau coupé, session à refaire) : ce qui est parti est marqué, la suite reprendra
 * au prochain essai, sans renvoyer ce qui est déjà accepté. */
export async function envoyerJournal(
  depot: Depot,
  envoyer: (e: Entree) => Promise<Issue>,
  maintenant: () => number,
  envoyerLot?: (lot: Entree[]) => Promise<IssueLot>,
): Promise<{ envoyees: Entree[]; refusees: number; reste: number; lots: number }> {
  const file = aEnvoyer(await depot.toutes());
  const envoyees: Entree[] = [];
  let refus = 0, lots = 0;
  let i = 0;
  while (i < file.length) {
    if (envoyerLot && file[i].type !== 'mesures') {
      const lot: Entree[] = [];
      while (i + lot.length < file.length && lot.length < TAILLE_LOT && file[i + lot.length].type !== 'mesures') lot.push(file[i + lot.length]);
      const issue = await envoyerLot(lot);
      if ('plusTard' in issue) return { envoyees, refusees: refus, reste: file.length - i, lots };
      lots++;
      for (const e of lot) {
        const motif = issue.refus[e.uuid];
        if (motif === undefined) {
          await depot.marquer(e.uuid, { envoye_le: maintenant() });
          envoyees.push(e);
        } else {
          await depot.marquer(e.uuid, { refus: motif });
          refus++;
        }
      }
      i += lot.length;
      continue;
    }
    const issue = await envoyer(file[i]);
    if ('plusTard' in issue) return { envoyees, refusees: refus, reste: file.length - i, lots };
    if ('ok' in issue) {
      await depot.marquer(file[i].uuid, { envoye_le: maintenant() });
      envoyees.push(file[i]);
    } else {
      await depot.marquer(file[i].uuid, { refus: issue.refus });
      refus++;
    }
    i++;
  }
  return { envoyees, refusees: refus, reste: 0, lots };
}
