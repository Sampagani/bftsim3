/* K04, K06, K08, K09 : notifications locales (expo-notifications, SDK 58), téléphone seulement.
 * La version web (notifications.web.ts) ne fait rien : le navigateur ne planifie pas de rappel.
 * Ce module ne calcule rien : la liste vient de src/lib/rappels.ts. */
import * as Notifications from 'expo-notifications';
import { router } from 'expo-router';
import { useEffect } from 'react';
import { Platform } from 'react-native';

import { difference, empreinte, Rappel } from './lib/rappels';
import { CLES, ecrire, lire } from './stockage';

export type EtatPermission = 'accordee' | 'refusee' | 'a_demander' | 'indisponible';

export const NOTIFICATIONS_DISPONIBLES = true;

Notifications.setNotificationHandler({
  handleNotification: async () => ({ shouldShowBanner: true, shouldShowList: true, shouldPlaySound: true, shouldSetBadge: false }),
});

let canaux: Promise<unknown> | null = null;
/** K09 : deux canaux Android. « Urgences » passe en priorité maximale (son, bandeau, vibration). */
function creerCanaux(): Promise<unknown> {
  if (Platform.OS !== 'android') return Promise.resolve();
  canaux ??= Promise.all([
    Notifications.setNotificationChannelAsync('rappels', {
      name: 'Rappels du jour',
      description: 'Repas, mesures, probiotique, bilan du soir',
      // eslint-disable-next-line import/namespace -- l'énumération est compilée en IIFE, que le plugin ne lit pas
      importance: Notifications.AndroidImportance.DEFAULT,
    }),
    Notifications.setNotificationChannelAsync('urgences', {
      name: 'Urgences',
      description: 'Oxygène bas, ammoniac, mortalité, température, floc qui s’effondre',
      // eslint-disable-next-line import/namespace -- idem
      importance: Notifications.AndroidImportance.MAX,
      vibrationPattern: [0, 400, 200, 400],
      enableVibrate: true,
    }),
  ]);
  return canaux;
}

export async function etatPermission(): Promise<EtatPermission> {
  const p = await Notifications.getPermissionsAsync();
  if (p.granted) return 'accordee';
  return p.canAskAgain ? 'a_demander' : 'refusee';
}

/** K04 : la permission n'est demandée qu'une fois, au premier « Plus tard » (ou depuis les réglages),
 * jamais au démarrage. `force` : demande venue des réglages, même si elle a déjà été posée. */
export async function demanderPermission(force = false): Promise<EtatPermission> {
  const etat = await etatPermission();
  if (etat !== 'a_demander') return etat;
  if (!force && (await lire(CLES.permissionDemandee))) return etat;
  await ecrire(CLES.permissionDemandee, '1');
  await creerCanaux(); // Android 13 : le canal doit exister avant la demande.
  const r = await Notifications.requestPermissionsAsync({ ios: { allowAlert: true, allowSound: true, allowBadge: false } });
  return r.granted ? 'accordee' : r.canAskAgain ? 'a_demander' : 'refusee';
}

function aujourdhui(): string {
  const d = new Date();
  return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`;
}

/** K06 : remet les rappels planifiés d'accord avec la liste voulue, sans doublon (identifiants stables).
 * Rien ne se passe sans la permission. */
export async function replanifier(voulus: Rappel[]): Promise<void> {
  if ((await etatPermission()) !== 'accordee') return;
  await creerCanaux();
  const planifies = (await Notifications.getAllScheduledNotificationsAsync()).map((n) => ({
    id: n.identifier,
    empreinte: typeof n.content.data?.empreinte === 'string' ? n.content.data.empreinte : null,
  }));
  const vues = JSON.parse((await lire(CLES.urgencesVues)) ?? '{}') as { jour?: string; ids?: string[] };
  const ids = new Set(vues.jour === aujourdhui() ? vues.ids : []);
  const d = difference(planifies, voulus, ids);
  await Promise.all(d.annuler.map((id) => Notifications.cancelScheduledNotificationAsync(id)));
  for (const r of d.planifier) {
    await Notifications.scheduleNotificationAsync({
      identifier: r.id,
      content: { title: r.titre, body: r.corps, data: { url: r.url, empreinte: empreinte(r) }, sound: true },
      trigger: r.type === 'urgence'
        ? { channelId: 'urgences' }
        : { type: Notifications.SchedulableTriggerInputTypes.DATE, date: r.quand, channelId: r.canal },
    });
    if (r.type === 'urgence') ids.add(r.id);
  }
  await ecrire(CLES.urgencesVues, JSON.stringify({ jour: aujourdhui(), ids: [...ids] }));
}

/** Tout annuler (tous les types désactivés, ou sortie du compte). */
export async function toutAnnuler(): Promise<void> {
  const tous = await Notifications.getAllScheduledNotificationsAsync();
  await Promise.all(tous.filter((n) => n.identifier.startsWith('bftsim-')).map((n) => Notifications.cancelScheduledNotificationAsync(n.identifier)));
}

/** K08 : toucher une notification ouvre l'écran qu'elle désigne (application fermée ou ouverte). */
export function useOuvrirDepuisNotification(pret: boolean): void {
  useEffect(() => {
    if (!pret) return;
    function ouvrir(n: Notifications.Notification) {
      const url = n.request.content.data?.url;
      if (typeof url === 'string' && url.startsWith('/')) {
        router.push(url as Parameters<typeof router.push>[0]);
        Notifications.clearLastNotificationResponse();
      }
    }
    const derniere = Notifications.getLastNotificationResponse();
    if (derniere?.notification) ouvrir(derniere.notification);
    const abo = Notifications.addNotificationResponseReceivedListener((r) => ouvrir(r.notification));
    return () => abo.remove();
  }, [pret]);
}

/** Message tout de suite dans la barre du téléphone (ex. plan prêt), si la permission est donnée. */
export async function notifierMaintenant(titre: string, corps: string, url?: string): Promise<void> {
  if ((await etatPermission()) !== 'accordee') return;
  await creerCanaux();
  await Notifications.scheduleNotificationAsync({
    content: { title: titre, body: corps, data: url ? { url } : {}, sound: true },
    trigger: { channelId: 'rappels' },
  });
}
