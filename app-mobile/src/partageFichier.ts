/* Partage d'un fichier texte (export CSV, X06) : écrit dans le cache, puis feuille de partage du
 * système (WhatsApp, e-mail, Drive…). Version web : src/partageFichier.web.ts (téléchargement). */
import { File, Paths } from 'expo-file-system';
import * as Sharing from 'expo-sharing';

export async function partagerTexte(nom: string, contenu: string, type = 'text/csv', titre = 'Partager le fichier'): Promise<void> {
  const f = new File(Paths.cache, nom);
  f.create({ overwrite: true });
  await f.write(contenu);
  if (!(await Sharing.isAvailableAsync())) throw new Error('Le partage de fichiers n’est pas disponible sur ce téléphone.');
  await Sharing.shareAsync(f.uri, { mimeType: type, dialogTitle: titre, UTI: 'public.comma-separated-values-text' });
}
