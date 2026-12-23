/* Journal des saisies en web : une clé AsyncStorage (localStorage). expo-sqlite marche en web
 * mais demande les en-têtes COOP/COEP, qui gêneraient la connexion Google en fenêtre et la carte ;
 * le web sert à l'aperçu et aux captures, pas au terrain (docs/HORS_LIGNE.md). */
import AsyncStorage from '@react-native-async-storage/async-storage';

import { CLES } from './lib/cles';
import { Depot, depotTexte } from './lib/journal';
import { DepotPlans, depotPlansTexte } from './lib/planLocal';

const depot = depotTexte(
  () => AsyncStorage.getItem(CLES.journalWeb),
  (t) => AsyncStorage.setItem(CLES.journalWeb, t),
);

export function ouvrirJournal(): Promise<Depot> {
  return Promise.resolve(depot);
}

const prefixe = `${CLES.planWeb}.`;
const plans = depotPlansTexte(
  (b) => AsyncStorage.getItem(prefixe + b),
  (b, v) => AsyncStorage.setItem(prefixe + b, v),
  async () => AsyncStorage.multiRemove((await AsyncStorage.getAllKeys()).filter((k) => k.startsWith(prefixe))),
);

export function ouvrirPlans(): Promise<DepotPlans> {
  return Promise.resolve(plans);
}
