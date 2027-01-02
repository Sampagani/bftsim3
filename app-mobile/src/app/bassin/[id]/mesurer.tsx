/* Mesurer : les mesures d'un jour. `j` absent = aujourd'hui. */
import { useLocalSearchParams } from 'expo-router';

import { ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { Mesures } from '@/ui/bassin/Mesures';
import { PageBassin } from '@/ui/bassin/PageBassin';

export default function Mesurer() {
  const { id, j } = useLocalSearchParams<{ id: string; j?: string }>();
  const info = useLecture<ResumeBassin>(`/bassins/${encodeURIComponent(id)}`).donnees;
  if (!info) return <PageBassin titre="Mesurer">{() => null}</PageBassin>;
  const jour = j !== undefined && /^\d+$/.test(j) ? Number(j) : Math.max(0, Math.min(info.jour, info.fiche.duree_j - 1));
  return <Mesures key={jour} info={info} j={jour} />;
}
