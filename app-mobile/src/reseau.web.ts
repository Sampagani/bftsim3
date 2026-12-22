/* État du réseau en web. NetInfo web écoute `navigator.connection` quand il existe (Chromium) et
 * ne voit alors pas le passage hors ligne : on suit `navigator.onLine` et ses événements. */
export function ecouterReseau(rappel: (connecte: boolean) => void): () => void {
  const lire = () => rappel(navigator.onLine);
  lire();
  window.addEventListener('online', lire);
  window.addEventListener('offline', lire);
  return () => {
    window.removeEventListener('online', lire);
    window.removeEventListener('offline', lire);
  };
}
