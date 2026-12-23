import { useColorScheme } from 'react-native';

import { useSoleil } from '../soleil';
import { couleurs, Couleurs } from '../theme';

/** Couleurs du thème courant : clair par défaut (terrain), sombre le soir, plein soleil si choisi dans Profil. */
export function useCouleurs(): Couleurs {
  const soleil = useSoleil();
  const sombre = useColorScheme() === 'dark';
  return soleil ? couleurs.soleil : sombre ? couleurs.dark : couleurs.light;
}

export function useSombre(): boolean {
  const soleil = useSoleil();
  return useColorScheme() === 'dark' && !soleil;
}
