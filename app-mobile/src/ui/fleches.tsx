/* Flèches rondes des pages successives : posées sur les deux bords de l'écran, à mi-hauteur, elles restent
 * en place quand le contenu défile. Première page : pas de flèche à gauche ; dernière : pas à droite. */
import { Pressable, View } from 'react-native';

import { rayon, tapMin } from '../theme';
import * as I from './icones';
import { s } from './styles';
import { useCouleurs } from './theme';

export type Fleche = { testID: string; libelle: string; onPress: () => void };

/** Rond visible : il tient entre le bord de l'écran et le contenu d'une carte, sans cacher un champ. */
const ROND = 36;

export function Fleches({ precedent, suivant, hauteur = '50%' }: {
  precedent: Fleche | null; suivant: Fleche | null;
  /** Place des flèches, depuis le haut de la zone. */
  hauteur?: `${number}%`;
}) {
  return (
    <>
      {precedent ? <Bouton fleche={precedent} sens="precedent" hauteur={hauteur} /> : null}
      {suivant ? <Bouton fleche={suivant} sens="suivant" hauteur={hauteur} /> : null}
    </>
  );
}

function Bouton({ fleche, sens, hauteur }: { fleche: Fleche; sens: 'precedent' | 'suivant'; hauteur: `${number}%` }) {
  const c = useCouleurs();
  const Icone = sens === 'precedent' ? I.Retour : I.Suivant;
  return (
    <Pressable
      testID={fleche.testID}
      onPress={fleche.onPress}
      accessibilityRole="button"
      accessibilityLabel={fleche.libelle}
      hitSlop={{ top: 12, bottom: 12 }}
      style={({ pressed }) => [
        { position: 'absolute', top: hauteur, marginTop: -tapMin / 2, width: tapMin, height: tapMin, alignItems: 'center', justifyContent: 'center', opacity: pressed ? 0.6 : 1 },
        sens === 'precedent' ? { start: 0 } : { end: 0 },
      ]}>
      <View style={[s.ombre, { width: ROND, height: ROND, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center', backgroundColor: c.surfaceContainer, borderWidth: 1, borderColor: c.outlineVariant }]}>
        <Icone couleur={c.onSurface} taille={20} />
      </View>
    </Pressable>
  );
}
