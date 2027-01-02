/* Quatre raccourcis ronds de l'accueil. Avec plusieurs bassins, une feuille demande lequel ouvrir. */
import { router } from 'expo-router';
import { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import type { ResumeBassin } from '@/api';
import { rayon, texte } from '@/theme';
import { Button } from '@/ui/composants';
import { FeuilleBas } from '@/ui/dialogues';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

type Cle = 'mesurer' | 'courbes' | 'plan';
const ROUTES = { mesurer: '/bassin/[id]/mesurer', courbes: '/bassin/[id]/courbes', plan: '/bassin/[id]/plan' } as const;

export function Raccourcis({ bassins }: { bassins: ResumeBassin[] }) {
  const c = useCouleurs();
  const toast = useToast();
  const [choix, setChoix] = useState<Cle | null>(null);
  // On mesure un bassin en cours ; les courbes et le plan demandent un plan calculé.
  const possibles = (k: Cle) => bassins.filter((b) => (k === 'mesurer' ? b.jour >= 0 && b.jour < b.fiche.duree_j : b.plan?.statut === 'pret'));
  const aller = (k: Cle, id: string) => {
    setChoix(null);
    router.push({ pathname: ROUTES[k], params: { id } });
  };
  const ouvrir = (k: Cle) => {
    const l = possibles(k);
    if (l.length === 1) aller(k, l[0].bassin);
    else if (l.length) setChoix(k);
    else toast(k === 'mesurer' ? 'Aucun bassin en cours à mesurer' : 'Le plan n’est pas encore prêt', { genre: 'info' });
  };
  const rond = (cle: string, titre: string, Icone: typeof I.Plus, onPress: () => void, libelle = titre) => (
    <Pressable testID={`accueil-${cle}`} onPress={onPress} accessibilityRole="button" accessibilityLabel={libelle} style={({ pressed }) => [styles.raccourci, { opacity: pressed ? 0.7 : 1 }]}>
      <View style={[styles.rond, { backgroundColor: c.secondaryContainer }]}><Icone couleur={c.secondary} taille={24} /></View>
      <Text style={[texte.labelMd, { color: c.onSurface }]}>{titre}</Text>
    </Pressable>
  );
  return (
    <View style={styles.rangee}>
      {rond('mesurer', 'Mesurer', I.Goutte, () => ouvrir('mesurer'))}
      {rond('courbes', 'Courbes', I.Courbe, () => ouvrir('courbes'))}
      {rond('plan', 'Le plan', I.Livre, () => ouvrir('plan'))}
      {rond('nouveau', 'Nouveau', I.Plus, () => router.push('/nouveau'), 'Nouveau bassin')}
      <FeuilleBas visible={choix !== null} titre="Quel bassin ?" onFermer={() => setChoix(null)}>
        <View style={{ gap: 8 }}>
          {choix ? possibles(choix).map((b) => <Button key={b.bassin} testID={`choix-${b.bassin}`} genre="secondaire" titre={b.nom} onPress={() => aller(choix, b.bassin)} />) : null}
        </View>
      </FeuilleBas>
    </View>
  );
}

const styles = StyleSheet.create({
  rangee: { flexDirection: 'row', marginHorizontal: -8 },
  raccourci: { flex: 1, alignItems: 'center', gap: 6 },
  rond: { width: 52, height: 52, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center' },
});
