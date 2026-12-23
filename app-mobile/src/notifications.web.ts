/* Version web de src/notifications.ts : le navigateur ne planifie pas de rappel local.
 * Mêmes signatures, sans effet ; l'écran des réglages le dit (« sur le téléphone seulement »). */
import type { Rappel } from './lib/rappels';

export type EtatPermission = 'accordee' | 'refusee' | 'a_demander' | 'indisponible';

export const NOTIFICATIONS_DISPONIBLES = false;

export async function etatPermission(): Promise<EtatPermission> {
  return 'indisponible';
}

export async function demanderPermission(_force = false): Promise<EtatPermission> {
  return 'indisponible';
}

export async function replanifier(_voulus: Rappel[]): Promise<void> {}

export async function toutAnnuler(): Promise<void> {}

export function useOuvrirDepuisNotification(_pret: boolean): void {}
export async function notifierMaintenant(_titre: string, _corps: string, _url?: string): Promise<void> {}
