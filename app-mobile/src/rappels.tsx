/* K05, K06 : planificateur des rappels. Monté une fois dans les onglets de l'éleveur.
 * À chaque ouverture de l'app, à chaque nouvelle journée lue du serveur (nouvelle version du plan),
 * à chaque tâche cochée ou reportée et à chaque changement de réglage, la liste des rappels est
 * recalculée puis remise d'accord avec ce qui est planifié dans le téléphone (sans doublon). */
import { useEffect, useMemo, useState } from 'react';
import { AppState } from 'react-native';

import { empreinte, rappelsDuJour } from './lib/rappels';
import { useMaJournee } from './maJournee';
import { replanifier, useOuvrirDepuisNotification } from './notifications';
import { useReglagesRappels } from './reglagesRappels';

export function usePlanificateurRappels(actif: boolean): void {
  const mj = useMaJournee();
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
    () => (actif && charge && !mj.chargement ? rappelsDuJour(mj, reglages, new Date()) : null),
    // `ouverture` force le recalcul à l'heure courante.
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [actif, charge, mj.chargement, mj.taches, mj.urgences, reglages, ouverture],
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
