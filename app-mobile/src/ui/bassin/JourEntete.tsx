/* Jour du cycle dans l'en-tête vert : jour d'avant, jour d'après, date et avancement du cycle. */
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { dateLongue } from '@/lib/format';
import { rayon, tapMin, texte } from '@/theme';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

/** Date du jour `j` du cycle, « AAAA-MM-JJ » (calcul en UTC : pas de décalage d'heure d'été). */
function dateDuJour(miseEnEau: string, j: number): string {
  const d = new Date(`${miseEnEau.slice(0, 10)}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + j);
  return d.toISOString().slice(0, 10);
}

export function JourEntete({ j, duree, miseEnEau, setJ }: { j: number; duree: number; miseEnEau: string; setJ: (j: number) => void }) {
  const c = useCouleurs();
  const fleche = (vers: number, libelle: string, icone: typeof I.Retour) => {
    const possible = vers >= 0 && vers < duree;
    const Icone = icone;
    return (
      <Pressable
        onPress={() => setJ(vers)}
        disabled={!possible}
        accessibilityRole="button"
        accessibilityLabel={libelle}
        style={({ pressed }) => [styles.fleche, { borderColor: c.onVoile, opacity: !possible ? 0.35 : pressed ? 0.6 : 1 }]}>
        <Icone couleur={c.onVoile} />
      </Pressable>
    );
  };
  return (
    <View style={{ gap: 14 }}>
      <View style={styles.ligne}>
        {fleche(j - 1, 'Jour précédent', I.Retour)}
        <View style={{ flex: 1, alignItems: 'center' }} accessibilityLiveRegion="polite">
          <Text style={[texte.headlineLgMobile, { color: c.onVoile }]}>Jour {j}<Text style={[texte.bodyLg, { color: c.onVoile }]}> sur {duree}</Text></Text>
          <Text style={[texte.bodyLg, { color: c.onVoile, textAlign: 'center' }]}>{dateLongue(dateDuJour(miseEnEau, j))}</Text>
        </View>
        {fleche(j + 1, 'Jour suivant', I.Suivant)}
      </View>
      <View style={styles.rail} accessible={false}>
        <View style={[StyleSheet.absoluteFill, { backgroundColor: c.onVoile, opacity: 0.3 }]} />
        <View style={{ height: 4, width: `${Math.min(100, (100 * (j + 1)) / duree)}%`, borderRadius: 2, backgroundColor: c.onVoile }} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  ligne: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  fleche: { width: tapMin, height: tapMin, borderRadius: rayon.radiusMd, borderWidth: 1, alignItems: 'center', justifyContent: 'center' },
  rail: { height: 4, borderRadius: 2, overflow: 'hidden' },
});
