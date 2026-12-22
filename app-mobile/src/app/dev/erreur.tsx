/* Banc de vérification (B05) : écran qui plante exprès, seulement en développement. */
import { Redirect } from 'expo-router';

export default function ErreurExpres() {
  if (!__DEV__) return <Redirect href="/" />;
  throw new Error('Erreur lancée exprès pour vérifier l’écran de secours.');
}
