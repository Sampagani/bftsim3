/* Journal des saisies sur le téléphone : base SQLite « journal.db » (expo-sqlite), migrée au
 * premier accès. La version web est dans depotJournal.web.ts. */
import * as SQLite from 'expo-sqlite';

import { Depot, depotSql, migrer } from './lib/journal';
import { DepotPlans, depotPlansSql } from './lib/planLocal';

let ouverture: Promise<SQLite.SQLiteDatabase> | null = null;

function ouvrirBase(): Promise<SQLite.SQLiteDatabase> {
  ouverture ??= (async () => {
    const base = await SQLite.openDatabaseAsync('journal.db');
    await base.execAsync('PRAGMA journal_mode = WAL;');
    await migrer(base);
    return base;
  })();
  return ouverture;
}

export async function ouvrirJournal(): Promise<Depot> {
  return depotSql(await ouvrirBase());
}

/** F09 : plans gardés, dans la même base que le journal. */
export async function ouvrirPlans(): Promise<DepotPlans> {
  return depotPlansSql(await ouvrirBase());
}
