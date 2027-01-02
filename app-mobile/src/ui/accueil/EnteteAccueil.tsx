/* Haut de l'accueil, fixe : bonjour, la date, alertes et réglages, et l'avancement du jour (ouvre Ma journée). */
import { router } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { texteTaches } from '@/lib/accueil';
import { dateLongue } from '@/lib/format';
import { espace, rayon, tapMin, texte } from '@/theme';
import { IconesDuHaut } from '@/ui/cloche';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

/** Date du téléphone « AAAA-MM-JJ » (pas l'UTC : juste après minuit, ce serait la veille). */
const isoLocal = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

export function EnteteAccueil({ prenom, maintenant, faites, total }: { prenom?: string | null; maintenant: Date; faites: number; total: number }) {
  const c = useCouleurs();
  const haut = useSafeAreaInsets().top;
  return (
    <View style={{ paddingTop: haut + 12, backgroundColor: c.abysse }}>
      <StatusBar style="light" />
      <View style={styles.contenu}>
        <View style={styles.ligne}>
          <View style={{ flex: 1 }}>
            <Text accessibilityRole="header" numberOfLines={1} style={[texte.headlineLgMobile, { color: c.onVoile }]}>{prenom ? `Bonjour, ${prenom}` : 'Bonjour'}</Text>
            <Text style={[texte.bodyLg, { color: c.onVoile }]}>{dateLongue(isoLocal(maintenant))}</Text>
          </View>
          <View style={{ marginEnd: -10 }}><IconesDuHaut surVert /></View>
        </View>
        {total > 0 ? (
          <Pressable
            testID="accueil-taches"
            onPress={() => router.navigate('/journee')}
            accessibilityRole="button"
            accessibilityLabel={`${texteTaches(faites, total)}. Voir toutes les tâches`}
            style={({ pressed }) => [styles.bandeau, { opacity: pressed ? 0.7 : 1 }]}>
            <View style={[StyleSheet.absoluteFill, { backgroundColor: c.onVoile, opacity: 0.12 }]} />
            <View style={{ flex: 1, gap: 6 }}>
              <Text style={[texte.labelMd, { color: c.onVoile }]}>{texteTaches(faites, total)}</Text>
              <View style={styles.rail}>
                <View style={[StyleSheet.absoluteFill, { backgroundColor: c.onVoile, opacity: 0.3 }]} />
                <View style={{ width: `${(100 * faites) / total}%`, height: 4, borderRadius: 2, backgroundColor: c.onVoile }} />
              </View>
            </View>
            <I.Suivant couleur={c.onVoile} taille={20} />
          </Pressable>
        ) : null}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  contenu: { paddingHorizontal: espace.pageMargin, gap: 12, maxWidth: 640, width: '100%', alignSelf: 'center' },
  ligne: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  bandeau: { flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: tapMin, paddingStart: 16, paddingEnd: 12, paddingVertical: 8, borderRadius: rayon.radiusMd, overflow: 'hidden' },
  rail: { height: 4, borderRadius: 2, overflow: 'hidden' },
});
