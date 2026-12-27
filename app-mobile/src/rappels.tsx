/* K05, K06 : planificateur des rappels. Monté une fois dans les onglets de l'éleveur.
 * À chaque ouverture de l'app, à chaque nouvelle journée lue du serveur (nouvelle version du plan),
 * à chaque tâche cochée ou reportée et à chaque changement de réglage, la liste des rappels est
 * recalculée puis remise d'accord avec ce qui est planifié dans le téléphone (sans doublon).
 * Les jours suivants viennent du plan gardé : le téléphone sonne même si l'app reste fermée. */
import { useEffect, useMemo, useState } from 'react';
import { AppState } from 'react-native';

import { construireMaJournee, type MaJournee } from './lib/maJournee';
import { jourDuCycle, journeeLocale, type PlanGarde } from './lib/planLocal';
import { empreinte, JOURS_D_AVANCE, rappelsAVenir } from './lib/rappels';
import { useMaJournee } from './maJournee';
import { replanifier, useOuvrirDepuisNotification } from './notifications';
import { usePlansGardes } from './planGarde';
import { useReglagesRappels } from './reglagesRappels';

/** Ma journée de demain et des jours d'après, construite depuis les plans gardés (rien n'est encore fait). */
export function journeesSuivantes(bassins: readonly { bassin: string; nom: string }[], plans: readonly (PlanGarde | null)[], maintenant: Date): MaJournee[] {
  return Array.from({ length: JOURS_D_AVANCE }, (_, i) => {
    const jour = new Date(maintenant.getFullYear(), maintenant.getMonth(), maintenant.getDate() + i + 1);
    const lus = bassins.flatMap((b, k) => {
      const plan = plans[k]?.plan;
      if (!plan?.mise_en_eau) return [];
      const j = jourDuCycle(plan.mise_en_eau, jour);
      return [{ bassin: b.bassin, nom: b.nom, journee: journeeLocale(plan, plan.mise_en_eau, j, {}, {}, {}) }];
    });
    return construireMaJournee(lus, []);
  });
}

export function usePlanificateurRappels(actif: boolean): void {
  const mj = useMaJournee();
  const plans = usePlansGardes(mj.bassins.map((b) => b.bassin));
  const versions = plans.map((p) => (p ? `${p.bassin}:${p.version}` : '-')).join('|');
  const { reglages, charge } = useReglagesRappels();
  // Le jour change pendant que l'app reste ouverte : l'ouverture suivante recalcule.
  const [ouverture, setOuverture] = useState(0);
  useEffect(() => {
    const abo = AppState.addEventListener('change', (e) => {
      if (e === 'active') setOuverture((n) => n + 1);
    });
    return () => abo.remove();
  }, []);

  const voulus = useMemo(
    () => {
      if (!actif || !charge || mj.chargement) return null;
      const maintenant = new Date();
      return rappelsAVenir(mj, journeesSuivantes(mj.bassins, plans, maintenant), reglages, maintenant);
    },
    // `ouverture` force le recalcul à l'heure courante.
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [actif, charge, mj.chargement, mj.taches, mj.urgences, reglages, ouverture, versions],
  );
  const signature = voulus ? voulus.map(empreinte).join('\n') : null;

  useEffect(() => {
    if (signature === null || !voulus) return;
    replanifier(voulus).catch(() => undefined); // un échec de planification ne doit rien bloquer
    // La signature suffit : la même liste ne replanifie rien.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [signature]);

  useOuvrirDepuisNotification(actif);
}
