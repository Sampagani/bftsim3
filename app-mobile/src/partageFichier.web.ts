/* Version web de src/partageFichier.ts : le navigateur télécharge le fichier. */
export async function partagerTexte(nom: string, contenu: string, type = 'text/csv'): Promise<void> {
  // « \uFEFF » : Excel reconnaît l'UTF-8 (accents, °C, m³).
  const url = URL.createObjectURL(new Blob(['\uFEFF' + contenu], { type: type + ';charset=utf-8' }));
  const a = document.createElement('a');
  a.href = url;
  a.download = nom;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
