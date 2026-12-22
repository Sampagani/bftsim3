/* Badge « en retard » de Ma journée (G04). Sans React, testable.
 *
 * Une tâche en retard = un bassin dont le relevé de la veille n'est pas complet : au moins un
 * prélèvement obligatoire du jour précédent (ceux que le serveur liste pour ce jour, hors « si fait »)
 * n'a pas de valeur, ni sur le serveur, ni dans la file des saisies en attente. Le relevé du jour même
 * n'est pas en retard : il se fait dans la journée. */

export type PrelevementVeille = { cle: string; si_fait: boolean; libelle?: string };
export type Veille = {
  bassin: string;
  j: number;
  hors_cycle: boolean;
  prelevements: PrelevementVeille[];
  saisi: Record<string, number | null | undefined>;
};
export type EnAttente = { bassin: string; j: number; corps: { valeurs: Record<string, number> } };

/** Clés obligatoires de la veille encore vides pour un bassin. */
export function manquants(v: Veille, attente: EnAttente[] = []): string[] {
  if (v.hors_cycle || v.j < 0) return [];
  const file = attente.find((a) => a.bassin === v.bassin && a.j === v.j)?.corps.valeurs ?? {};
  return v.prelevements
    .filter((p) => !p.si_fait)
    .map((p) => p.cle)
    .filter((k) => (v.saisi[k] === null || v.saisi[k] === undefined) && file[k] === undefined);
}

/** Nombre de bassins en retard (le chiffre du badge). */
export function compterEnRetard(veilles: Veille[], attente: EnAttente[] = []): number {
  return veilles.filter((v) => manquants(v, attente).length > 0).length;
}

/** Texte du badge : rien à 0, « 9+ » au-delà de 9. */
export function texteBadge(n: number): string | undefined {
  if (n <= 0) return undefined;
  return n > 9 ? '9+' : String(n);
}
