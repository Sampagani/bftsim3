/* Q05 : durée pendant laquelle une lecture reste fraîche (pas relue au retour sur l'écran ni au retour
 * dans l'app). Ce qui bouge dans la journée reste à 30 s ; ce qui change rarement est gardé plus
 * longtemps, pour moins de données mobiles et des écrans qui s'ouvrent sans attendre. */
const MINUTE = 60 * 1000;

export function fraicheur(chemin: string): number {
  const c = chemin.split('?')[0];
  if (c === '/reperes' || c === '/fiche') return 24 * 60 * MINUTE; // seuils et fiche technique : changent avec une version du serveur
  if (c === '/moi') return 10 * MINUTE;
  if (/\/plan$/.test(c) || /\/comparaison$/.test(c)) return 5 * MINUTE; // recalculés après une saisie, qui invalide la clé
  return 30 * 1000; // journée, bassins, journal, mesures
}
