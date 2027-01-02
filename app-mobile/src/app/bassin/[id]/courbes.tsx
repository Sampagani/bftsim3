/* Courbes : le plan calculé et les mesures du fermier. */
import { useLocalSearchParams } from 'expo-router';

import { ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { Courbes } from '@/ui/bassin/Courbes';
import { PageBassin } from '@/ui/bassin/PageBassin';

export default function CourbesBassin() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const info = useLecture<ResumeBassin>(`/bassins/${encodeURIComponent(id)}`).donnees;
  return info ? <Courbes info={info} /> : <PageBassin titre="Courbes">{() => null}</PageBassin>;
}
