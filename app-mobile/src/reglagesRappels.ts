/* K07 : réglages des rappels, gardés dans le téléphone et partagés entre l'écran des réglages et le
 * planificateur (src/rappels.tsx) sans passer par la session. */
import { useSyncExternalStore } from 'react';

import { lireReglages, Reglages, REGLAGES_DEFAUT } from './lib/rappels';
import { CLES, ecrire, lire } from './stockage';

let courant: Reglages = REGLAGES_DEFAUT;
let charge = false;
const abonnes = new Set<() => void>();

function prevenir() {
  for (const f of abonnes) f();
}

void lire(CLES.rappels).then((t) => {
  courant = lireReglages(t);
  charge = true;
  prevenir();
});

export async function changerReglages(r: Reglages): Promise<void> {
  courant = r;
  prevenir();
  await ecrire(CLES.rappels, JSON.stringify(r));
}

function abonner(f: () => void) {
  abonnes.add(f);
  return () => abonnes.delete(f);
}

/** Réglages courants ; `charge` reste faux tant que le stockage n'a pas été lu (ne rien planifier avant). */
export function useReglagesRappels(): { reglages: Reglages; charge: boolean } {
  const reglages = useSyncExternalStore(abonner, () => courant, () => courant);
  const ok = useSyncExternalStore(abonner, () => charge, () => charge);
  return { reglages, charge: ok };
}
