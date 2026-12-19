import { useColorScheme } from 'react-native';

import { couleurs, Couleurs } from '../theme';

/** Couleurs du thème courant : clair par défaut (terrain, plein soleil), sombre le soir. */
export function useCouleurs(): Couleurs {
  return useColorScheme() === 'dark' ? couleurs.dark : couleurs.light;
}

export function useSombre(): boolean {
  return useColorScheme() === 'dark';
}
