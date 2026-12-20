/* Marque BFTSim : logo sur pastille, mot « BFTSim » (« Sim » en italique lagon),
 * et quelques pièces partagées par l'accueil et la connexion. */
import { Image } from 'expo-image';
import { ReactNode } from 'react';
import { Pressable, StyleProp, Text, View, ViewStyle } from 'react-native';

import { galet, police, rayon, texte } from '../theme';
import * as I from './icones';
import { useCouleurs, useSombre } from './theme';

/** Logo sur une pastille crème : en thème sombre, le poisson vert foncé reste lisible. */
export function Logo({ taille = 104 }: { taille?: number }) {
  const sombre = useSombre();
  return (
    <View
      style={{
        width: taille,
        height: taille,
        borderRadius: taille / 2,
        alignItems: 'center',
        justifyContent: 'center',
        backgroundColor: sombre ? '#F2ECDB' : 'rgba(216, 199, 154, 0.22)',
      }}>
      <Image
        source={require('@/assets/images/logo-maree.png')}
        style={{ width: taille * 0.9, height: taille * 0.9 }}
        contentFit="contain"
        accessibilityLabel="Logo BFTSim : un tilapia qui saute d’une vague"
      />
    </View>
  );
}

/** Le mot « BFTSim » : « BFT » droit, « Sim » en italique couleur lagon. */
export function MotMarque({ taille = 28 }: { taille?: number }) {
  const c = useCouleurs();
  return (
    <Text accessibilityRole="header" style={{ fontFamily: police.serif, fontSize: taille, lineHeight: taille * 1.2, color: c.onSurface, letterSpacing: -0.4 }}>
      BFT<Text style={{ fontFamily: police.serifItalique, color: c.secondary }}>Sim</Text>
    </Text>
  );
}

/** Photo cadrée dans une carte galet, avec un pied optionnel (chiffres, alerte…). */
export function CartePhoto({ source, description, ratio = 16 / 10, pied, badge, style }: {
  source: number;
  description: string;
  ratio?: number;
  pied?: ReactNode;
  badge?: string;
  style?: StyleProp<ViewStyle>;
}) {
  const c = useCouleurs();
  return (
    <View style={[galet, { overflow: 'hidden', backgroundColor: c.surfaceContainer, borderWidth: 1, borderColor: c.outlineVariant }, style]}>
      <View>
        <Image source={source} style={{ width: '100%', aspectRatio: ratio }} contentFit="cover" transition={200} accessibilityLabel={description} />
        {badge ? (
          <View style={{ position: 'absolute', top: 12, left: 12, paddingHorizontal: 10, paddingVertical: 4, borderRadius: rayon.radiusFull, backgroundColor: 'rgba(11, 43, 46, 0.72)' }}>
            <Text style={[texte.labelSm, { color: '#FBF8F0' }]}>{badge}</Text>
          </View>
        ) : null}
      </View>
      {pied}
    </View>
  );
}

/** Petite pilule « Passer ». */
export function Pilule({ titre, onPress }: { titre: string; onPress: () => void }) {
  const c = useCouleurs();
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      hitSlop={10}
      style={({ pressed }) => ({
        paddingHorizontal: 14,
        paddingVertical: 6,
        borderRadius: rayon.radiusFull,
        borderWidth: 1,
        borderColor: c.outline,
        backgroundColor: c.surfaceContainer,
        opacity: pressed ? 0.7 : 1,
      })}>
      <Text style={[texte.labelMd, { color: c.secondary }]}>{titre}</Text>
    </Pressable>
  );
}

/** Bouton rond « retour ». */
export function RondRetour({ onPress }: { onPress: () => void }) {
  const c = useCouleurs();
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel="Retour"
      hitSlop={6}
      style={({ pressed }) => ({
        width: 40,
        height: 40,
        borderRadius: 20,
        alignItems: 'center',
        justifyContent: 'center',
        borderWidth: 1,
        borderColor: c.outlineVariant,
        backgroundColor: c.surfaceContainer,
        opacity: pressed ? 0.7 : 1,
      })}>
      <I.Retour couleur={c.onSurface} taille={18} />
    </Pressable>
  );
}
