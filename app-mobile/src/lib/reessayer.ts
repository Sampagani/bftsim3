/* E07 : un GET coupé (HorsLigne) est relancé 2 fois, délai exponentiel par défaut de TanStack (1 s, 2 s) ;
 * une réponse du serveur (404, 422…) ne change pas en réessayant. Les envois passent par le journal (F). */
import { HorsLigne } from './erreurs';

export const reessayer = (n: number, e: unknown): boolean => e instanceof HorsLigne && n < 2;
