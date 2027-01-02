/* Alertes (cloche, avec le nombre d'avis importants) et réglages : toujours en haut des écrans du fermier. */
import { router, usePathname } from 'expo-router';
import { Pressable, Text, View } from 'react-native';

import { useAvis } from '../avis';
import { espaceDuRole } from '../lib/navigation';
import { useSession } from '../session';
import { tapMin, texte } from '../theme';
import * as I from './icones';
import { useCouleurs } from './theme';

function Rond({ libelle, onPress, children, testID, surVert }: { surVert?: boolean; libelle: string; onPress: () => void; children: React.ReactNode; testID?: string }) {
  const c = useCouleurs();
  return (
    <Pressable testID={testID} onPress={onPress} accessibilityRole="button" accessibilityLabel={libelle} hitSlop={4}
      style={({ pressed }) => ({ width: tapMin, height: tapMin, borderRadius: tapMin / 2, alignItems: 'center', justifyContent: 'center', backgroundColor: surVert ? 'transparent' : c.surfaceContainer, opacity: pressed ? 0.7 : 1 })}>
      {children}
    </Pressable>
  );
}

function Cloche({ surVert }: { surVert?: boolean }) {
  const c = useCouleurs();
  const { importants } = useAvis(true);
  return (
    <Rond surVert={surVert} testID="haut-alertes" libelle={importants ? `Alertes, ${importants} importante${importants > 1 ? 's' : ''}` : 'Alertes'} onPress={() => router.push('/notifications')}>
      <I.Cloche couleur={surVert ? c.onVoile : c.onSurface} taille={24} />
      {importants ? (
        <View style={{ position: 'absolute', top: 4, end: 4, minWidth: 20, height: 20, borderRadius: 10, paddingHorizontal: 4, backgroundColor: c.accent, alignItems: 'center', justifyContent: 'center' }}>
          <Text style={[texte.labelSm, { color: c.onAccent }]}>{importants > 9 ? '9+' : importants}</Text>
        </View>
      ) : null}
    </Rond>
  );
}

function BoutonReglages({ surVert }: { surVert?: boolean }) {
  const c = useCouleurs();
  return (
    <Rond surVert={surVert} testID="haut-reglages" libelle="Réglages" onPress={() => router.push('/reglages')}>
      <I.Reglages couleur={surVert ? c.onVoile : c.onSurface} taille={24} />
    </Rond>
  );
}

/** Les deux boutons du haut. `surVert` : posés sur l'en-tête vert foncé. Le chercheur n'a pas d'alertes de ferme. */
export function IconesDuHaut({ surVert }: { surVert?: boolean }) {
  const { role } = useSession();
  const ici = usePathname();
  return (
    <View style={{ flexDirection: 'row', gap: surVert ? 0 : 8 }}>
      {espaceDuRole(role) !== 'chercheur' && ici !== '/notifications' ? <Cloche surVert={surVert} /> : null}
      {ici !== '/reglages' ? <BoutonReglages surVert={surVert} /> : null}
    </View>
  );
}
