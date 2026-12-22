/* Bloc « à venir » des onglets provisoires : dit ce qui arrive et à quelle étape du plan. */
import { View } from 'react-native';

import { texte } from '../theme';
import { Card, Discret, T } from './composants';
import { useCouleurs } from './theme';

export function AVenir({ titre, etape, points, icone }: {
  titre: string;
  etape: number;
  points: string[];
  icone: (p: { couleur: string; taille?: number }) => React.JSX.Element;
}) {
  const c = useCouleurs();
  const Ic = icone;
  return (
    <Card style={{ gap: 12 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
        <View style={{ width: 44, height: 44, borderRadius: 22, backgroundColor: c.secondaryContainer, alignItems: 'center', justifyContent: 'center' }}>
          <Ic couleur={c.secondary} taille={22} />
        </View>
        <View style={{ flex: 1 }}>
          <T style={texte.titleMd}>{titre}</T>
          <Discret>Arrive à l’étape {etape} du plan</Discret>
        </View>
      </View>
      {points.map((p) => (
        <T key={p}>• {p}</T>
      ))}
    </Card>
  );
}
