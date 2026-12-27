/* « Ce que le modèle ne sait pas » : même liste que le tableau de bord (`bftsim3/limites.py`), lisible hors ligne. */
import { router } from 'expo-router';
import { Text } from 'react-native';

import limites from '@/lib/limites.json';
import { retourOu } from '@/lib/navigation';
import { texte } from '@/theme';
import { Card, Discret, Info } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';

export default function Limites() {
  const c = useCouleurs();
  return (
    <Ecran titre="Limites du modèle" retour={() => retourOu(router)}>
      <Info>Ce que le modèle ne sait pas. À lire avant de décider avec un chiffre du plan.</Info>
      {limites.map((l) => (
        <Card key={l.titre} style={{ gap: 4 }}>
          <Text accessibilityRole="header" style={[texte.labelLg, { color: c.onSurface }]}>{l.titre}</Text>
          <Discret>{l.texte}</Discret>
        </Card>
      ))}
    </Ecran>
  );
}
