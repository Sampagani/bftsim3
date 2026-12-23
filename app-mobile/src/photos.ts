/* Photos du bilan du soir (L02, L03) : compressées sous 300 Ko sur le téléphone, puis gardées dans
 * une file locale et envoyées vers Supabase Storage (espace `fermes`, dossier de la ferme) dès que le
 * réseau le permet. Le bilan part au serveur sans attendre la photo. */
import { ImageManipulator, SaveFormat } from 'expo-image-manipulator';

import { ESSAIS_COMPRESSION, lireFilePhotos, POIDS_MAX_PHOTO, PhotoEnAttente, viderFile } from './lib/bilan';
import { CLES, ecrire, lire } from './stockage';
import { envoyerPhotoA, lireFerme } from './supabase';

async function poids(uri: string): Promise<number> {
  return (await (await fetch(uri)).blob()).size;
}

/** Réduit la photo jusqu'à passer sous 300 Ko (dernier essai gardé de toute façon). */
export async function compresser(uri: string): Promise<{ uri: string; octets: number }> {
  let dernier = { uri, octets: Number.POSITIVE_INFINITY };
  for (const e of ESSAIS_COMPRESSION) {
    const ref = await ImageManipulator.manipulate(uri).resize({ width: e.largeur }).renderAsync();
    const r = await ref.saveAsync({ compress: e.qualite, format: SaveFormat.JPEG });
    dernier = { uri: r.uri, octets: await poids(r.uri) };
    if (dernier.octets <= POIDS_MAX_PHOTO) break;
  }
  return dernier;
}

export async function ajouterPhoto(p: Omit<PhotoEnAttente, 'essais'>): Promise<void> {
  const file = lireFilePhotos(await lire(CLES.photos));
  if (!file.some((x) => x.chemin === p.chemin)) await ecrire(CLES.photos, JSON.stringify([...file, { ...p, essais: 0 }]));
}

export async function photosEnAttente(): Promise<number> {
  return lireFilePhotos(await lire(CLES.photos)).length;
}

let envoi: Promise<number> | null = null;

/** Envoie les photos en attente (une seule passe à la fois). Renvoie le nombre restant. */
export function envoyerPhotos(): Promise<number> {
  if (envoi) return envoi;
  envoi = (async () => {
    try {
      const file = lireFilePhotos(await lire(CLES.photos));
      if (!file.length) return 0;
      const ferme = await lireFerme();
      if (!ferme) return file.length;
      const { reste } = await viderFile(file, (p) => envoyerPhotoA('fermes', `${ferme.id}/${p.chemin}`, p.uri));
      // Une photo ajoutée pendant l'envoi est gardée.
      const maintenant = lireFilePhotos(await lire(CLES.photos));
      const faits = new Set(file.map((p) => p.chemin));
      const gardes = [...reste, ...maintenant.filter((p) => !faits.has(p.chemin))];
      await ecrire(CLES.photos, JSON.stringify(gardes));
      return gardes.length;
    } finally {
      envoi = null;
    }
  })();
  return envoi;
}
