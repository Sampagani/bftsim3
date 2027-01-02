/* « Mes bassins » de l'accueil : une carte avec photo par bassin, à faire glisser de côté. */
import { Image } from 'expo-image';
import { router } from 'expo-router';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import type { ResumeBassin } from '@/api';
import { photosBassin } from '@/images';
import type { EtatBassin } from '@/lib/accueil';
import { espace, rayon, tapMin, texte } from '@/theme';
import { Card, StatusChip } from '@/ui/composants';
import { useCouleurs } from '@/ui/theme';

/** Photo choisie par l'identifiant : un bassin garde la sienne, même quand l'ordre change. */
const PHOTOS = [photosBassin.bassin, photosBassin.serre] as const;
const photo = (b: ResumeBassin) => PHOTOS[[...b.bassin].reduce((n, x) => n + x.charCodeAt(0), 0) % PHOTOS.length];

export function MesBassins({ cartes, onOuvrir }: { cartes: { b: ResumeBassin; etat: EtatBassin }[]; onOuvrir: (id: string) => void }) {
  const c = useCouleurs();
  const seul = cartes.length === 1;
  const liste = cartes.map(({ b, etat }) => (
    <Card key={b.bassin} onPress={() => onOuvrir(b.bassin)} libelle={`${b.nom}, ${etat.quand}${etat.puce ? `, ${etat.puce.texte}` : ''}`} style={[styles.carte, !seul && styles.etroite]}>
      <View testID={`accueil-bassin-${b.bassin}`}>
        <Image source={photo(b)} style={styles.photo} contentFit="cover" transition={200} accessible={false} />
        <View style={styles.corps}>
          <Text numberOfLines={1} style={[texte.titleLg, { color: c.onSurface }]}>{b.nom}</Text>
          <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{etat.quand}</Text>
          {etat.puce ? <View style={{ marginTop: 6 }}><StatusChip etat={etat.puce.etat}>{etat.puce.texte}</StatusChip></View> : null}
        </View>
      </View>
    </Card>
  ));
  return (
    <View style={styles.bloc}>
      <View style={styles.titre}>
        <Text accessibilityRole="header" style={[texte.headlineMd, { flex: 1, color: c.onSurface }]}>Mes bassins</Text>
        <Pressable testID="accueil-voir-tout" onPress={() => router.navigate('/bassins')} accessibilityRole="button" accessibilityLabel="Voir tous mes bassins" style={({ pressed }) => [styles.tout, { opacity: pressed ? 0.6 : 1 }]}>
          <Text style={[texte.labelSm, { color: c.secondary }]}>Voir tout</Text>
        </Pressable>
      </View>
      {seul ? liste : (
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.bande} contentContainerStyle={styles.defile}>{liste}</ScrollView>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  bloc: { marginBottom: -16 },
  titre: { flexDirection: 'row', alignItems: 'center' },
  tout: { minHeight: tapMin, justifyContent: 'center', paddingStart: 16 },
  bande: { marginHorizontal: -espace.pageMargin, flexGrow: 0 },
  defile: { paddingHorizontal: espace.pageMargin, paddingBottom: 16, gap: 12 },
  carte: { paddingVertical: 0, paddingHorizontal: 0 },
  etroite: { width: 214 },
  photo: { height: 116, width: '100%', borderTopStartRadius: rayon.radiusCard, borderTopEndRadius: rayon.radiusCard },
  corps: { paddingHorizontal: 14, paddingTop: 10, paddingBottom: 12 },
});
