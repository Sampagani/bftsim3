/* B09 : écrit les erreurs dans AsyncStorage, une écriture à la fois. */
import { ajouterErreur, type ErreurNotee, lireErreurs } from './lib/journalErreurs';
import { CLES, ecrire, lire } from './stockage';

let file: Promise<void> = Promise.resolve();

export function noterErreur(source: string, e: unknown): void {
  const message = e instanceof Error ? `${e.name} : ${e.message}` : String(e);
  file = file
    .then(async () => ecrire(CLES.erreurs, JSON.stringify(ajouterErreur(lireErreurs(await lire(CLES.erreurs)), { quand: new Date().toISOString(), source, message }))))
    .catch(() => undefined);
}

export async function erreursNotees(): Promise<ErreurNotee[]> {
  await file;
  return lireErreurs(await lire(CLES.erreurs));
}

export async function viderErreurs(): Promise<void> {
  await file;
  await ecrire(CLES.erreurs, null);
}
