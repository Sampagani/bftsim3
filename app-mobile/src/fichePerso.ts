/* Fiche de la personne gardée sur le téléphone (connexion par code : pas de compte Supabase). */
import { ImageManipulator, SaveFormat } from 'expo-image-manipulator';

import { FICHE_VIDE, type FichePerso } from './lib/fichePerso';
import { CLES, ecrire, lire } from './stockage';

export async function lireFichePerso(): Promise<FichePerso> {
  try {
    const t = await lire(CLES.fichePerso);
    const v: unknown = t ? JSON.parse(t) : null;
    return v && typeof v === 'object' ? { ...FICHE_VIDE, ...(v as Partial<FichePerso>) } : FICHE_VIDE;
  } catch {
    return FICHE_VIDE;
  }
}

export async function ecrireFichePerso(f: FichePerso): Promise<void> {
  await ecrire(CLES.fichePerso, JSON.stringify(f));
}

/** Petite photo carrée (256 px), gardée dans la fiche elle-même : pas de fichier à perdre. */
export async function petitePhoto(uri: string): Promise<string> {
  const ref = await ImageManipulator.manipulate(uri).resize({ width: 256 }).renderAsync();
  const r = await ref.saveAsync({ compress: 0.7, format: SaveFormat.JPEG, base64: true });
  return r.base64 ? `data:image/jpeg;base64,${r.base64}` : r.uri;
}
