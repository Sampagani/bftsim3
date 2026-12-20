/* Stockage local : le code d'accès dans le trousseau du téléphone (SecureStore),
 * le reste (adresse du serveur, saisies en attente) dans AsyncStorage.
 * Sur le web, SecureStore n'existe pas : tout passe par AsyncStorage. */
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';

const secret = Platform.OS !== 'web';

export async function lire(cle: string): Promise<string | null> {
  if (secret && cle === CLES.code) return SecureStore.getItemAsync(cle);
  return AsyncStorage.getItem(cle);
}

export async function ecrire(cle: string, valeur: string | null): Promise<void> {
  if (secret && cle === CLES.code) {
    if (valeur === null) await SecureStore.deleteItemAsync(cle);
    else await SecureStore.setItemAsync(cle, valeur);
    return;
  }
  if (valeur === null) await AsyncStorage.removeItem(cle);
  else await AsyncStorage.setItem(cle, valeur);
}

export const CLES = {
  code: 'bftsim.code',
  serveur: 'bftsim.serveur',
  mode: 'bftsim.mode',
  accueil: 'bftsim.accueil',
  file: 'bftsim.file',
  cache: 'bftsim.cache.',
} as const;
