/* V04 : export par l'éleveur de ses propres données (mesures, tâches, bilans, messages), en CSV. */
import type { Ligne } from './historique';

const COLONNES = ['bassin', 'jour', 'date', 'type', 'saisie', 'detail', 'par', 'etat'] as const;

/** Un champ CSV : entre guillemets s'il contient « ; », un guillemet ou un retour à la ligne. Séparateur « ; »
 * (Excel en français). Une cellule qui commence par = + - @ est préfixée d'une apostrophe (injection de formule). */
export function champ(v: unknown): string {
  let t = v === null || v === undefined ? '' : String(v);
  if (/^[=+\-@]/.test(t)) t = `'${t}`;
  return /[;"\n\r]/.test(t) ? `"${t.replace(/"/g, '""')}"` : t;
}

const STATUTS: Record<Ligne['statut'], string> = { serveur: 'reçue', envoyee: 'envoyée', attente: 'en attente', refusee: 'refusée' };

export function csvMesDonnees(parBassin: { bassin: string; lignes: Ligne[] }[]): string {
  const lignes = parBassin.flatMap(({ bassin, lignes: ls }) =>
    [...ls].sort((a, b) => a.jour - b.jour || a.quand - b.quand).map((l) =>
      [bassin, l.jour, l.quand ? new Date(l.quand).toISOString() : '', l.type, l.titre, l.detail, l.par || 'ce téléphone', STATUTS[l.statut]].map(champ).join(';')),
  );
  return '\uFEFF' + [COLONNES.join(';'), ...lignes].join('\r\n') + '\r\n'; // BOM : accents lus par Excel
}
