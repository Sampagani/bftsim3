/* Un bassin dans la liste « Mes bassins » : photo, jour du cycle avec son avancement, tâches qui restent, état. */
import { Image } from 'expo-image';
import { StyleSheet, Text, View } from 'react-native';

import type { CarteBassin } from '@/cartesBassins';
import { photoDuBassin } from '@/images';
import { texteReste } from '@/lib/accueil';
import { rayon, texte } from '@/theme';
import { Card, StatusChip } from '@/ui/composants';
import { useCouleurs } from '@/ui/theme';

export function LigneBassin({ carte: { b, etat, reste }, onPress }: { carte: CarteBassin; onPress: () => void }) {
  const c = useCouleurs();
  const part = Math.max(0, Math.min(1, b.jour / b.fiche.duree_j));
  const taches = reste === null ? null : texteReste(reste);
  return (
    <Card onPress={onPress} libelle={[b.nom, etat.quand, taches, etat.puce?.texte].filter(Boolean).join(', ')} style={styles.carte}>
      <View testID={`bassin-${b.bassin}`} style={styles.ligne}>
        <Image source={photoDuBassin(b.bassin)} style={styles.photo} contentFit="cover" transition={200} accessible={false} />
        <View style={styles.corps}>
          <Text numberOfLines={2} style={[texte.titleLg, { color: c.onSurface }]}>{b.nom}</Text>
          <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{etat.quand}</Text>
          <View style={[styles.rail, { backgroundColor: c.surfaceContainerHigh }]}>
            <View style={{ width: `${part * 100}%`, height: '100%', borderRadius: rayon.radiusFull, backgroundColor: c.secondary }} />
          </View>
          {taches ? <Text style={[texte.labelMd, { color: c.onSurface }]}>{taches}</Text> : null}
          {etat.puce ? <View style={styles.puce}><StatusChip etat={etat.puce.etat}>{etat.puce.texte}</StatusChip></View> : null}
        </View>
      </View>
    </Card>
  );
}

const styles = StyleSheet.create({
  carte: { paddingVertical: 10, paddingHorizontal: 10 },
  ligne: { flexDirection: 'row', gap: 14 },
  photo: { width: 104, borderRadius: rayon.radiusMd },
  corps: { flex: 1, minHeight: 112, justifyContent: 'center', paddingVertical: 2 },
  rail: { height: 4, borderRadius: rayon.radiusFull, overflow: 'hidden', marginVertical: 8 },
  puce: { marginTop: 6 },
});
