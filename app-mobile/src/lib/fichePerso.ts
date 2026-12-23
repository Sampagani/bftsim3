/* Fiche de la personne (onglet Profil) : nom, prénom, date de naissance, qualification, photo.
 * Sans React : validation de la date et préparation de l'enregistrement. */

export type FichePerso = { nom: string; prenom: string; naissance: string; qualification: string; photo: string | null };

export const FICHE_VIDE: FichePerso = { nom: '', prenom: '', naissance: '', qualification: '', photo: null };

/** Qualifications proposées d'un toucher ; une autre peut être tapée. */
export const QUALIFICATIONS = ['Éleveur', 'Ouvrier', 'Technicien', 'Ingénieur', 'Vétérinaire', 'Chercheur'] as const;

/** « 7/3/1990 » ou « 07-03-1990 » → « 1990-03-07 » ; vide → null ; date impossible → erreur en clair. */
export function lireNaissance(saisie: string, aujourdhui = new Date()): { iso: string | null } | { erreur: string } {
  const t = saisie.trim();
  if (!t) return { iso: null };
  const m = /^(\d{1,2})[/.\- ](\d{1,2})[/.\- ](\d{4})$/.exec(t);
  if (!m) return { erreur: 'Date de naissance : écrivez jour/mois/année, par exemple 07/03/1990.' };
  const [j, mo, a] = [Number(m[1]), Number(m[2]), Number(m[3])];
  const d = new Date(Date.UTC(a, mo - 1, j));
  if (d.getUTCFullYear() !== a || d.getUTCMonth() !== mo - 1 || d.getUTCDate() !== j) return { erreur: 'Date de naissance : ce jour n’existe pas.' };
  const age = aujourdhui.getFullYear() - a;
  if (age < 10 || age > 100) return { erreur: 'Date de naissance : vérifiez l’année.' };
  return { iso: `${a}-${String(mo).padStart(2, '0')}-${String(j).padStart(2, '0')}` };
}

/** « 1990-03-07 » → « 07/03/1990 » (pour le champ). */
export function naissanceLisible(iso: string | null | undefined): string {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso ?? '');
  return m ? `${m[3]}/${m[2]}/${m[1]}` : '';
}

/** Lettre affichée quand il n'y a pas de photo. */
export function initiale(f: Pick<FichePerso, 'nom' | 'prenom'>, repli = '?'): string {
  return (f.prenom || f.nom || repli).trim().charAt(0).toUpperCase() || '?';
}
