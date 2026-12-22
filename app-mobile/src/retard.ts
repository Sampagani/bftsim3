/* Relevés de la veille de chaque bassin pour le badge « en retard » (G04).
 * Relus par le cache des requêtes (F01) : au retour du réseau, au retour au premier plan et toutes
 * les 10 minutes ; recalculés dès qu'une saisie entre au journal. Hors ligne : derniers relevés connus. */
import { useQueries } from '@tanstack/react-query';
import { useMemo } from 'react';

import { appel, Journee, ResumeBassin } from './api';
import { useLecture } from './lecture';
import { aEnvoyer, corpsMesures } from './lib/journal';
import { manquants, Veille } from './lib/retard';
import { cleLecture } from './requetes';
import { useSession } from './session';

const PERIODE_MS = 10 * 60 * 1000;

/** Bassins dont le relevé d'hier est incomplet (identifiant → mesures manquantes). */
export type Retard = { bassin: string; nom: string; manquants: string[] }[];

export function useEnRetard(actif: boolean): Retard {
  const { cfg, journal } = useSession();
  const liste = useLecture<ResumeBassin[]>('/bassins', { actif, refetchInterval: () => PERIODE_MS }).donnees;
  const avecPlan = useMemo(() => (actif && liste ? liste.filter((b) => b.plan && b.jour >= 1) : []), [actif, liste]);
  const veilles = useQueries({
    queries: avecPlan.map((b) => {
      const chemin = `/bassins/${encodeURIComponent(b.bassin)}/jour/${b.jour - 1}`;
      return {
        queryKey: cleLecture(cfg?.serveur ?? '', chemin),
        queryFn: () => appel<Journee>(cfg!, chemin),
        enabled: !!cfg,
        refetchInterval: PERIODE_MS,
      };
    }),
  });

  // Un bassin illisible ne cache pas le retard des autres.
  const lues: (Veille & { nom: string })[] = [];
  veilles.forEach((q, i) => {
    const d = q.data;
    if (d) lues.push({ bassin: avecPlan[i].bassin, nom: avecPlan[i].nom, j: d.j, hors_cycle: d.hors_cycle, prelevements: d.prelevements, saisi: d.saisi });
  });
  const attente = aEnvoyer(journal).map((e) => ({ bassin: e.bassin, j: e.jour, corps: corpsMesures(e) }));

  return lues
    .map((v) => ({
      bassin: v.bassin,
      nom: v.nom,
      manquants: manquants(v, attente).map((k) => v.prelevements.find((p) => p.cle === k)?.libelle ?? k),
    }))
    .filter((r) => r.manquants.length > 0);
}
