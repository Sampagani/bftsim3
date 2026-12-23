/* Onglets selon le rôle (G02, X01). Sans React, testable. */
export type RoleNav = 'eleveur' | 'technicien' | 'chercheur' | 'admin';
export type Espace = 'eleveur' | 'chercheur';

/** Éleveur et technicien : la ferme. Chercheur et administrateur : la recherche. */
export function espaceDuRole(role: RoleNav): Espace {
  return role === 'chercheur' || role === 'admin' ? 'chercheur' : 'eleveur';
}

/** Premier onglet ouvert. */
export function ongletDeDepart(role: RoleNav): '/journee' | '/projets' {
  return espaceDuRole(role) === 'chercheur' ? '/projets' : '/journee';
}

/** Retour d'un écran de pile : vers l'écran d'avant, ou vers l'onglet Bassins s'il a été ouvert
 * directement par un lien (bftsim://bassin/<id>) ou une notification, sans écran d'avant (G05). */
export function retourOu<V extends '/bassins' | '/outils' = '/bassins'>(
  router: { canGoBack: () => boolean; back: () => void; replace: (h: V) => void },
  vers: V = '/bassins' as V,
): void {
  if (router.canGoBack()) router.back();
  else router.replace(vers);
}
