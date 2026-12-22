/* Charge les relevés de la veille de chaque bassin pour le badge « en retard » (G04).
 * Rechargé à l'ouverture, au retour au premier plan et toutes les 10 minutes ; recalculé dès qu'une
 * saisie entre dans la file d'attente. Hors ligne : derniers relevés gardés en cache. */
import { useCallback, useEffect, useMemo, useState } from 'react';
import { AppState } from 'react-native';

import { Journee, lireAvecCache, ResumeBassin } from './api';
import { manquants, Veille } from './lib/retard';
import { useSession } from './session';

const PERIODE_MS = 10 * 60 * 1000;

/** Bassins dont le relevé d'hier est incomplet (identifiant → mesures manquantes). */
export type Retard = { bassin: string; nom: string; manquants: string[] }[];

export function useEnRetard(actif: boolean): Retard {
  const { cfg, attente } = useSession();
  const [veilles, setVeilles] = useState<(Veille & { nom: string })[]>([]);

  type V = Veille & { nom: string };
  const lire = useCallback(async (): Promise<V[] | null> => {
    if (!cfg || !actif) return null;
    try {
      const { donnees: bassins } = await lireAvecCache<ResumeBassin[]>(cfg, '/bassins');
      const avecPlan = bassins.filter((b) => b.plan && b.jour >= 1);
      const lus = await Promise.all(
        avecPlan.map(async (b): Promise<(Veille & { nom: string }) | null> => {
          try {
            const { donnees: d } = await lireAvecCache<Journee>(cfg, `/bassins/${encodeURIComponent(b.bassin)}/jour/${b.jour - 1}`);
            return { bassin: b.bassin, nom: b.nom, j: d.j, hors_cycle: d.hors_cycle, prelevements: d.prelevements, saisi: d.saisi };
          } catch {
            return null; // un bassin illisible ne cache pas le retard des autres
          }
        }),
      );
      return lus.filter((v): v is V => v !== null);
    } catch {
      return null; // pas de réseau et rien en cache : on garde le dernier chiffre
    }
  }, [cfg, actif]);

  useEffect(() => {
    const charger = () => lire().then((v) => v && setVeilles(v));
    charger();
    const t = setInterval(charger, PERIODE_MS);
    const s = AppState.addEventListener('change', (e) => e === 'active' && charger());
    return () => {
      clearInterval(t);
      s.remove();
    };
  }, [lire]);

  return useMemo(
    () =>
      (actif ? veilles : [])
        .map((v) => ({
          bassin: v.bassin,
          nom: v.nom,
          manquants: manquants(v, attente).map((k) => v.prelevements.find((p) => p.cle === k)?.libelle ?? k),
        }))
        .filter((r) => r.manquants.length > 0),
    [veilles, attente, actif],
  );
}
