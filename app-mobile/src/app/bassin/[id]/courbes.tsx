/* Courbes : le plan calculé et les mesures du fermier. */
import { OngletCourbes } from '@/ui/bassin/OngletCourbes';
import { PageBassin } from '@/ui/bassin/PageBassin';

export default function Courbes() {
  return <PageBassin titre="Courbes">{(info) => <OngletCourbes bassin={info.bassin} jour={info.jour} />}</PageBassin>;
}
