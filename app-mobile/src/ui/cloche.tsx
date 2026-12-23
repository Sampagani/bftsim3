/* Boutons ronds de l'en-tête du Profil : cloche (avec pastille du nombre d'avis importants) et réglages. */
import { router } from 'expo-router';
import { Pressable, Text, View } from 'react-native';

import { useAvis } from '../avis';
import { tapMin, texte } from '../theme';
import * as I from './icones';
import { useCouleurs } from './theme';

function Rond({ libelle, onPress, children, testID }: { libelle: string; onPress: () => void; children: React.ReactNode; testID?: string }) {
  const c = useCouleurs();
  return (
    <Pressable testID={testID} onPress={onPress} accessibilityRole="button" accessibilityLabel={libelle} hitSlop={4}
      style={({ pressed }) => ({ width: tapMin, height: tapMin, borderRadius: tapMin / 2, alignItems: 'center', justifyContent: 'center', backgroundColor: c.surfaceContainer, opacity: pressed ? 0.7 : 1 })}>
      {children}
    </Pressable>
  );
}

export function Cloche() {
  const c = useCouleurs();
  const { importants } = useAvis(true);
  return (
    <Rond testID="profil-cloche" libelle={importants ? `Notifications, ${importants} importante${importants > 1 ? 's' : ''}` : 'Notifications'} onPress={() => router.push('/notifications')}>
      <I.Cloche couleur={c.onSurface} taille={22} />
      {importants ? (
        <View style={{ position: 'absolute', top: 4, end: 4, minWidth: 20, height: 20, borderRadius: 10, paddingHorizontal: 4, backgroundColor: c.accent, alignItems: 'center', justifyContent: 'center' }}>
          <Text style={[texte.labelSm, { color: c.onAccent }]}>{importants > 9 ? '9+' : importants}</Text>
        </View>
      ) : null}
    </Rond>
  );
}

export function BoutonReglages() {
  const c = useCouleurs();
  return (
    <Rond testID="profil-reglages" libelle="Réglages" onPress={() => router.push('/reglages')}>
      <I.Reglages couleur={c.onSurface} taille={22} />
    </Rond>
  );
}
