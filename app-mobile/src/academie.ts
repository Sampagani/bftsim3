/* N08 : progression de l'académie sur le téléphone (AsyncStorage), lue par l'onglet Outils. */
import { useCallback, useEffect, useState } from 'react';

import { lireProgression, noter, type Progression, VIDE } from './lib/academie/progression';
import { CLES, ecrire, lire } from './stockage';

let abonnes: ((p: Progression) => void)[] = [];

export async function noterAcademie(id: string, n: { partie?: number; quiz?: number }) {
  const p = noter(lireProgression(await lire(CLES.academie)), id, n, new Date().toISOString().slice(0, 10));
  await ecrire(CLES.academie, JSON.stringify(p));
  abonnes.forEach((f) => f(p));
}

export function useProgression(): Progression {
  const [p, setP] = useState<Progression>(VIDE);
  const maj = useCallback((x: Progression) => setP(x), []);
  useEffect(() => {
    let vivant = true;
    void lire(CLES.academie).then((t) => vivant && setP(lireProgression(t)));
    abonnes.push(maj);
    return () => { vivant = false; abonnes = abonnes.filter((f) => f !== maj); };
  }, [maj]);
  return p;
}
