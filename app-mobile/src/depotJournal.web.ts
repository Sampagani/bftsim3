/* Journal des saisies en web : une clé AsyncStorage (localStorage). expo-sqlite marche en web
 * mais demande les en-têtes COOP/COEP, qui gêneraient la connexion Google en fenêtre et la carte ;
 * le web sert à l'aperçu et aux captures, pas au terrain (docs/HORS_LIGNE.md). */
import AsyncStorage from '@react-native-async-storage/async-storage';

import { CLES } from './lib/cles';
import { Depot, depotTexte } from './lib/journal';

const depot = depotTexte(
  () => AsyncStorage.getItem(CLES.journalWeb),
  (t) => AsyncStorage.setItem(CLES.journalWeb, t),
);

export function ouvrirJournal(): Promise<Depot> {
  return Promise.resolve(depot);
}
