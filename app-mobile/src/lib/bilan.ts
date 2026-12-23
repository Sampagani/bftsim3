/* Bilan du soir (L01–L05) : choix proposés, brouillon, compression des photos et file d'envoi.
 * Sans React ni module natif : testé dans src/__tests__/bilan.test.ts. */
import type { CorpsBilan, Entree } from './journal';
import { lireNombre } from './format';

export const COMPORTEMENTS = ['Calmes', 'Mangent bien', 'Mangent peu', 'Agités', 'En surface', 'Au fond'] as const;
export const COULEURS_EAU = ['Marron', 'Verte', 'Claire', 'Laiteuse', 'Noire'] as const;

/** Brouillon tel que le formulaire le tient (textes saisis), gardé à chaque frappe (L04). */
export type Brouillon = { morts: string; comportement: string[]; eau: string | null; note: string; photo: string | null };
export const BROUILLON_VIDE: Brouillon = { morts: '', comportement: [], eau: null, note: '', photo: null };

export function lireBrouillon(t: string | null): Brouillon {
  if (!t) return BROUILLON_VIDE;
  try {
    const b = JSON.parse(t) as Partial<Brouillon>;
    return {
      morts: typeof b.morts === 'string' ? b.morts : '',
      comportement: Array.isArray(b.comportement) ? b.comportement.filter((x): x is string => typeof x === 'string') : [],
      eau: typeof b.eau === 'string' ? b.eau : null,
      note: typeof b.note === 'string' ? b.note : '',
      photo: typeof b.photo === 'string' ? b.photo : null,
    };
  } catch {
    return BROUILLON_VIDE;
  }
}

export function brouillonVide(b: Brouillon): boolean {
  return !b.morts.trim() && !b.comportement.length && !b.eau && !b.note.trim() && !b.photo;
}

/** Faute du nombre de morts, ou null. Vide = pas compté (accepté). */
export function fauteMorts(t: string): string | null {
  if (!t.trim()) return null;
  const n = lireNombre(t);
  if (n === null || !Number.isInteger(n) || n < 0) return 'Nombre entier, 0 ou plus';
  if (n > 100000) return 'Nombre trop grand';
  return null;
}

/** Brouillon → corps de l'entrée « bilan », ou un motif de refus (bilan vide, nombre faux). */
export function corpsBilan(b: Brouillon, photo: string | null): CorpsBilan | { faute: string } {
  const f = fauteMorts(b.morts);
  if (f) return { faute: f };
  const vide = !b.morts.trim() && !b.comportement.length && !b.eau && !b.note.trim() && !photo;
  if (vide) return { faute: 'Notez au moins les morts, le comportement, l’eau, une photo ou une note.' };
  return { morts: b.morts.trim() ? lireNombre(b.morts) : null, comportement: b.comportement, eau: b.eau, note: b.note.trim(), photo };
}

/** Bilans déjà notés pour ce bassin et ce jour, du plus récent au plus ancien. */
export function bilansDuJour(journal: Entree[], bassin: string, jour: number): (CorpsBilan & { quand: number; envoye: boolean })[] {
  const out: (CorpsBilan & { quand: number; envoye: boolean })[] = [];
  for (const e of journal) {
    if (e.type !== 'bilan' || e.bassin !== bassin || e.jour !== jour) continue;
    try {
      out.push({ ...(JSON.parse(e.corps) as CorpsBilan), quand: e.cree_le, envoye: e.envoye_le !== null });
    } catch {
      /* entrée illisible : ignorée */
    }
  }
  return out.sort((a, b) => b.quand - a.quand);
}

// ------------------------------------------------------------------ photos (L02, L03)

export const POIDS_MAX_PHOTO = 300 * 1024;

/** Essais de compression, du plus fin au plus grossier : on garde le premier sous 300 Ko. */
export const ESSAIS_COMPRESSION: { largeur: number; qualite: number }[] = [
  { largeur: 1280, qualite: 0.6 },
  { largeur: 1024, qualite: 0.5 },
  { largeur: 800, qualite: 0.45 },
  { largeur: 640, qualite: 0.35 },
];

/** Photo en attente : prise sur le téléphone, envoyée quand le réseau le permet (L03). `chemin` est
 * relatif au dossier de la ferme : `bilans/<bassin>/j<jour>-<uuid>.jpg`. */
export type PhotoEnAttente = { uri: string; chemin: string; essais: number; derniere_faute?: string };

export function cheminPhotoBilan(bassin: string, jour: number, uuid: string): string {
  return `bilans/${bassin.replace(/[^A-Za-z0-9_-]/g, '_')}/j${jour}-${uuid}.jpg`;
}

export function lireFilePhotos(t: string | null): PhotoEnAttente[] {
  try {
    const f = JSON.parse(t ?? '[]') as PhotoEnAttente[];
    return Array.isArray(f) ? f.filter((p) => typeof p.uri === 'string' && typeof p.chemin === 'string') : [];
  } catch {
    return [];
  }
}

/** Envoie les photos une par une ; garde celles qui échouent (avec le nombre d'essais) pour plus tard.
 * Une photo déjà présente côté serveur (doublon) compte comme envoyée : l'envoi reprend sans doublon. */
export async function viderFile(
  file: PhotoEnAttente[],
  envoyer: (p: PhotoEnAttente) => Promise<'ok' | 'deja' | { faute: string }>,
): Promise<{ reste: PhotoEnAttente[]; envoyees: number }> {
  const reste: PhotoEnAttente[] = [];
  let envoyees = 0;
  for (const p of file) {
    let r: Awaited<ReturnType<typeof envoyer>>;
    try {
      r = await envoyer(p);
    } catch (e) {
      r = { faute: e instanceof Error ? e.message : String(e) };
    }
    if (r === 'ok' || r === 'deja') envoyees++;
    else reste.push({ ...p, essais: p.essais + 1, derniere_faute: r.faute });
  }
  return { reste, envoyees };
}
