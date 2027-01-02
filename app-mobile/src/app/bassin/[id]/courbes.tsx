/* Courbes : le plan calculé et les mesures du fermier. */
import { Courbes } from '@/ui/bassin/Courbes';
import { PageBassin } from '@/ui/bassin/PageBassin';

export default function CourbesBassin() {
  return <PageBassin titre="Courbes">{(info) => <Courbes info={info} />}</PageBassin>;
}
