/* Chiffrement AES-256-GCM (authentifié) d'un texte, pour la session Supabase gardée sur le
 * téléphone (D07). Logique pure : la clé et le nonce sont fournis par l'appelant. */
import { gcm } from '@noble/ciphers/aes.js';
import { bytesToUtf8, hexToBytes, bytesToHex, utf8ToBytes } from '@noble/ciphers/utils.js';

export const TAILLE_CLE = 32;
export const TAILLE_NONCE = 12;

/** Renvoie « nonce:texte chiffré », en hexadécimal. */
export function chiffrer(cle: Uint8Array, nonce: Uint8Array, texte: string): string {
  if (cle.length !== TAILLE_CLE || nonce.length !== TAILLE_NONCE) throw new Error('clé ou nonce de mauvaise taille');
  return bytesToHex(nonce) + ':' + bytesToHex(gcm(cle, nonce).encrypt(utf8ToBytes(texte)));
}

/** Lève une erreur si la clé ne va pas ou si le texte chiffré a été modifié. */
export function dechiffrer(cle: Uint8Array, scelle: string): string {
  const [n, c] = scelle.split(':');
  if (!n || !c) throw new Error('donnée chiffrée illisible');
  return bytesToUtf8(gcm(cle, hexToBytes(n)).decrypt(hexToBytes(c)));
}

export { bytesToHex, hexToBytes };
