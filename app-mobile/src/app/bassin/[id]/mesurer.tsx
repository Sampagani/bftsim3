/* Mesurer : les mesures d'un jour. `j` absent = aujourd'hui. */
import { useLocalSearchParams } from 'expo-router';
import { useState } from 'react';

import { Mesures } from '@/ui/bassin/Mesures';
import { PageBassin } from '@/ui/bassin/PageBassin';

export default function Mesurer() {
  const { j } = useLocalSearchParams<{ j?: string }>();
  const [choisi, setJ] = useState<number | null>(j !== undefined && /^\d+$/.test(j) ? Number(j) : null);
  return (
    <PageBassin titre="Mesurer">
      {(info) => {
        const jour = choisi ?? Math.max(0, Math.min(info.jour, info.fiche.duree_j - 1));
        return <Mesures key={`${jour}-${info.plan?.statut ?? 'aucun'}`} info={info} j={jour} setJ={setJ} />;
      }}
    </PageBassin>
  );
}
