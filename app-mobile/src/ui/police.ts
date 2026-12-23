/* P03 : police système agrandie (Android « Taille de police », fontScale ≥ 1,5). Les rangées de boutons
 * passent alors l'un sous l'autre. En dev web, le banc de captures force ce mode (bftsim.dev.police = 2),
 * car le navigateur garde fontScale à 1. */
import { Platform, useWindowDimensions } from 'react-native';

const forcee = __DEV__ && Platform.OS === 'web' && typeof localStorage !== 'undefined' && localStorage.getItem('bftsim.dev.police') === '2';

export function useGrandePolice(): boolean {
  return useWindowDimensions().fontScale >= 1.5 || forcee;
}
