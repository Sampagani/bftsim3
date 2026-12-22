/* « / » : ouvre le premier onglet du rôle (Ma journée ou Projets). */
import { Redirect } from 'expo-router';

import { ongletDeDepart } from '@/lib/navigation';
import { useSession } from '@/session';

export default function Depart() {
  const { role } = useSession();
  return <Redirect href={ongletDeDepart(role)} />;
}
