/* État du réseau pour la session et TanStack Query. Téléphone : NetInfo. */
import NetInfo from '@react-native-community/netinfo';

/** Appelle `rappel(connecte)` à chaque changement ; renvoie la fonction qui arrête l'écoute. */
export function ecouterReseau(rappel: (connecte: boolean) => void): () => void {
  return NetInfo.addEventListener((e) => rappel(e.isConnected !== false));
}
