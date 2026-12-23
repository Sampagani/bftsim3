/* Les missions livrées avec l'app (assets/academie/*.json), validées au chargement : une mission
 * invalide n'est pas proposée (son erreur reste visible en développement). */
import m1 from '../../../assets/academie/01-o2-matin.json';
import m2 from '../../../assets/academie/02-nitrite.json';
import m3 from '../../../assets/academie/03-floc-dense.json';
import m4 from '../../../assets/academie/04-alcalinite.json';
import m5 from '../../../assets/academie/05-panne-air.json';
import type { Mission } from './moteur';
import { validerMission } from './valider';

const lues = [m1, m2, m3, m4, m5].map((x) => validerMission(x));

export const MISSIONS: Mission[] = lues.flatMap((l) => (l.mission ? [l.mission] : [])).sort((a, b) => a.numero - b.numero);
export const ERREURS_MISSIONS: string[] = lues.flatMap((l, i) => l.erreurs.map((e) => `mission ${i + 1} : ${e}`));
export const mission = (id: string) => MISSIONS.find((m) => m.id === id);
