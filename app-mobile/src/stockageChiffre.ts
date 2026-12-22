/* Stockage de la session Supabase (D07) : le jeton est chiffré (AES-256-GCM) dans AsyncStorage,
 * la clé de chiffrement est dans le trousseau du téléphone (SecureStore, limité à ~2 Ko : d'où
 * ce partage, la session entière est trop grosse pour lui). Une nouvelle clé à chaque écriture.
 * Sur le web, SecureStore n'existe pas : la session reste dans le stockage du navigateur. */
import AsyncStorage from '@react-native-async-storage/async-storage';
import { getRandomBytes } from 'expo-crypto';
import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';

import { bytesToHex, chiffrer, dechiffrer, hexToBytes, TAILLE_CLE, TAILLE_NONCE } from './lib/chiffre';

/** SecureStore n'accepte que [A-Za-z0-9._-] dans le nom d'une clé. */
const nomCle = (cle: string) => 'cle.' + cle.replace(/[^A-Za-z0-9._-]/g, '_');

export const stockageChiffre = {
  async getItem(cle: string): Promise<string | null> {
    const scelle = await AsyncStorage.getItem(cle);
    if (scelle === null) return null;
    const hex = await SecureStore.getItemAsync(nomCle(cle));
    if (!hex) return null; // clé perdue (téléphone restauré) : session à rouvrir
    try {
      return dechiffrer(hexToBytes(hex), scelle);
    } catch {
      return null;
    }
  },
  async setItem(cle: string, valeur: string): Promise<void> {
    const k = getRandomBytes(TAILLE_CLE);
    const scelle = chiffrer(k, getRandomBytes(TAILLE_NONCE), valeur);
    await SecureStore.setItemAsync(nomCle(cle), bytesToHex(k));
    await AsyncStorage.setItem(cle, scelle);
  },
  async removeItem(cle: string): Promise<void> {
    await AsyncStorage.removeItem(cle);
    await SecureStore.deleteItemAsync(nomCle(cle));
  },
};

export const stockageSession = Platform.OS === 'web' ? AsyncStorage : stockageChiffre;
