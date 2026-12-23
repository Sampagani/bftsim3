/* M06 : dernières valeurs de chaque calculatrice, gardées sur le téléphone (hors ligne). */
import { useEffect, useRef, useState } from 'react';

import type { Valeurs } from './lib/outils';
import { CLES, ecrire, lire } from './stockage';

export async function lireValeurs(cle: string): Promise<Valeurs | null> {
  try {
    const t = await lire(CLES.outils + cle);
    const v: unknown = t ? JSON.parse(t) : null;
    return v && typeof v === 'object' ? (v as Valeurs) : null;
  } catch {
    return null;
  }
}

/** Valeurs de l'outil : `null` pendant la lecture, puis enregistrées à chaque changement. */
export function useValeursGardees(cle: string, depart: (g: Valeurs | null) => Valeurs) {
  const [v, setV] = useState<Valeurs | null>(null);
  const departRef = useRef(depart);
  useEffect(() => {
    let vivant = true;
    void lireValeurs(cle).then((g) => vivant && setV(departRef.current(g)));
    return () => { vivant = false; };
  }, [cle]);
  const changer = (cleChamp: string, valeur: string) =>
    setV((avant) => {
      const apres = { ...(avant ?? {}), [cleChamp]: valeur };
      void ecrire(CLES.outils + cle, JSON.stringify(apres));
      return apres;
    });
  const effacer = (vide: Valeurs) => { setV(vide); void ecrire(CLES.outils + cle, null); };
  return { valeurs: v, changer, effacer };
}
