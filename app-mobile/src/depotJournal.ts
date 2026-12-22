/* Journal des saisies sur le téléphone : base SQLite « journal.db » (expo-sqlite), migrée au
 * premier accès. La version web est dans depotJournal.web.ts. */
import * as SQLite from 'expo-sqlite';

import { Depot, depotSql, migrer } from './lib/journal';

let ouverture: Promise<Depot> | null = null;

export function ouvrirJournal(): Promise<Depot> {
  ouverture ??= (async () => {
    const base = await SQLite.openDatabaseAsync('journal.db');
    await base.execAsync('PRAGMA journal_mode = WAL;');
    await migrer(base);
    return depotSql(base);
  })();
  return ouverture;
}
