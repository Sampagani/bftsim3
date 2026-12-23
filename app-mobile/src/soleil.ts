/* P05 : mode plein soleil, gardé sur le téléphone. Lu par useCouleurs dans tous les composants. */
import { useSyncExternalStore } from 'react';

import { CLES, ecrire, lire } from './stockage';

let actif = false;
const abonnes = new Set<() => void>();
const prevenir = () => abonnes.forEach((f) => f());

void lire(CLES.soleil).then((v) => {
  if (v === '1' && !actif) { actif = true; prevenir(); }
}).catch(() => undefined);

export async function reglerSoleil(v: boolean): Promise<void> {
  actif = v;
  prevenir();
  await ecrire(CLES.soleil, v ? '1' : null);
}

const abonner = (f: () => void) => { abonnes.add(f); return () => { abonnes.delete(f); }; };
export const useSoleil = () => useSyncExternalStore(abonner, () => actif, () => actif);
