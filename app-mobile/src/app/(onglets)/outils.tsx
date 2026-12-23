/* Onglet Outils : calculatrices hors ligne (M01–M06). */
import { router } from 'expo-router';
import { Text, View } from 'react-native';

import { OUTILS } from '@/lib/outils';
import { texte } from '@/theme';
import { Card } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

export default function Outils() {
  const c = useCouleurs();
  return (
    <Ecran titre="Outils">
      {OUTILS.map((o) => (
        <Card key={o.cle} onPress={() => router.push({ pathname: '/outil/[cle]', params: { cle: o.cle } })} libelle={o.titre} style={{ gap: 4 }}>
          <View testID={`outils-${o.cle}`} style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
            <I.Calcul couleur={c.primary} />
            <Text style={[texte.titleMd, { color: c.onSurface, flex: 1 }]}>{o.titre}</Text>
            <I.Fleche couleur={c.onSurfaceVariant} />
          </View>
          <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{o.resume}</Text>
        </Card>
      ))}
    </Ecran>
  );
}
