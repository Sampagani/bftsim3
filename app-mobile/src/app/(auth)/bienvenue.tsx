/* Accueil : trois écrans de présentation, montrés une seule fois avant la connexion.
 * Les photos sont des images de synthèse et les chiffres des exemples : ils ne décrivent
 * aucune vraie ferme (règle du référentiel, dossier Photos). */
import { Image } from 'expo-image';
import { router } from 'expo-router';
import { ReactNode, useState } from 'react';
import { NativeScrollEvent, NativeSyntheticEvent, ScrollView, Text, useWindowDimensions, View } from 'react-native';
import Animated, {
  Extrapolation,
  interpolate,
  SharedValue,
  useAnimatedRef,
  useAnimatedScrollHandler,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
} from 'react-native-reanimated';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { useSession } from '@/session';
import { espace, police, rayon, texte } from '@/theme';
import { Fleches } from '@/ui/fleches';
import { Button } from '@/ui/composants';
import * as I from '@/ui/icones';
import { CartePhoto, LogoNu, MotMarque, Pilule } from '@/ui/marque';
import { useCouleurs } from '@/ui/theme';

const LARGEUR_MAX = 480;

/** Écrans courts (iPhone SE, petits Android) : logo plus petit, titres plus serrés,
 * pour que la photo reste visible sans défiler. */
function useCompact(): boolean {
  return useWindowDimensions().height < 760;
}

export default function Bienvenue() {
  const c = useCouleurs();
  const { top: haut, bottom: bas } = useSafeAreaInsets();
  const { width } = useWindowDimensions();
  const { marquerAccueilVu } = useSession();
  const defile = useAnimatedRef<Animated.ScrollView>();
  const x = useSharedValue(0);
  const reduit = useReducedMotion();
  const suivre = useAnimatedScrollHandler((e) => {
    x.value = e.contentOffset.x;
  });
  const [page, setPage] = useState(0);

  const pages = [<Anticiper key="a" />, <Apprendre key="b" />, <ZeroOubli key="c" />];
  const derniere = page === pages.length - 1;

  const aller = (p: number) => {
    defile.current?.scrollTo({ x: p * width, animated: !reduit });
    setPage(p);
  };
  const terminer = async () => {
    await marquerAccueilVu();
    router.replace('/connexion');
  };
  const fin = (e: NativeSyntheticEvent<NativeScrollEvent>) => setPage(Math.round(e.nativeEvent.contentOffset.x / width));

  return (
    <View style={{ flex: 1, backgroundColor: c.surface, paddingTop: haut }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'flex-end', paddingHorizontal: espace.pageMargin, height: 56, width: '100%', maxWidth: LARGEUR_MAX, alignSelf: 'center' }}>
        {!derniere ? <Pilule titre="Passer" onPress={terminer} /> : null}
      </View>

      <View style={{ flex: 1 }}>
        <Animated.ScrollView
          ref={defile}
          horizontal
          focusable
          pagingEnabled
          showsHorizontalScrollIndicator={false}
          onMomentumScrollEnd={fin}
          onScroll={suivre}
          scrollEventThrottle={16}
          style={{ flex: 1 }}>
          {pages.map((p, i) => (
            <ScrollView
              key={i}
              style={{ width }}
              showsVerticalScrollIndicator={false}
              accessibilityLabel={`Présentation, écran ${i + 1} sur ${pages.length}`}
              contentContainerStyle={{ paddingHorizontal: espace.pageMargin, paddingBottom: 16, gap: 16, width: '100%', maxWidth: LARGEUR_MAX, alignSelf: 'center', flexGrow: 1, justifyContent: 'center' }}>
              {p}
            </ScrollView>
          ))}
        </Animated.ScrollView>
        <Fleches
        hauteur="67%" // sur la photo, sans toucher le texte
          precedent={page > 0 ? { testID: 'bienvenue-precedent', libelle: 'Page précédente', onPress: () => aller(page - 1) } : null}
          suivant={derniere ? null : { testID: 'bienvenue-suivant', libelle: 'Page suivante', onPress: () => aller(page + 1) }}
        />
      </View>

      <View style={{ paddingHorizontal: espace.pageMargin, paddingBottom: bas + 16, paddingTop: 8, gap: 18, width: '100%', maxWidth: LARGEUR_MAX, alignSelf: 'center' }}>
        <View
          testID="bienvenue-pagination"
          accessible
          accessibilityRole="adjustable"
          accessibilityLabel="Page de la présentation"
          accessibilityValue={{ min: 1, max: pages.length, now: page + 1, text: `${page + 1} sur ${pages.length}` }}
          aria-valuemin={1}
          aria-valuemax={pages.length}
          aria-valuenow={page + 1}
          aria-valuetext={`${page + 1} sur ${pages.length}`}
          accessibilityActions={[{ name: 'increment' }, { name: 'decrement' }]}
          onAccessibilityAction={(e) => {
            if (e.nativeEvent.actionName === 'increment' && !derniere) aller(page + 1);
            if (e.nativeEvent.actionName === 'decrement' && page > 0) aller(page - 1);
          }}>
          <Points nombre={pages.length} x={x} largeur={width} />
        </View>
        {/* Même hauteur sur chaque page : la photo ne bouge pas quand le bouton apparaît. */}
        {derniere ? <Button titre="Commencer" onPress={terminer} icone={<I.Fleche couleur={c.onAccent} taille={18} />} /> : <View style={{ height: 52 }} />}
      </View>
    </View>
  );
}

/** Points de pagination : le point actif s'allonge en suivant le doigt (Reanimated, fil UI). */
function Points({ nombre, x, largeur }: { nombre: number; x: SharedValue<number>; largeur: number }) {
  return (
    <View style={{ flexDirection: 'row', justifyContent: 'center', gap: 6 }} accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
      {Array.from({ length: nombre }, (_, i) => <Point key={i} i={i} x={x} largeur={largeur} />)}
    </View>
  );
}

function Point({ i, x, largeur }: { i: number; x: SharedValue<number>; largeur: number }) {
  const c = useCouleurs();
  const style = useAnimatedStyle(() => {
    const plage = [(i - 1) * largeur, i * largeur, (i + 1) * largeur];
    return {
      width: interpolate(x.value, plage, [6, 22, 6], Extrapolation.CLAMP),
      opacity: interpolate(x.value, plage, [0.25, 1, 0.25], Extrapolation.CLAMP),
    };
  });
  return <Animated.View style={[{ height: 6, borderRadius: 3, backgroundColor: c.primary }, style]} />;
}

function Titre({ children }: { children: ReactNode }) {
  const c = useCouleurs();
  const compact = useCompact();
  return <Text style={[compact ? texte.headlineMd : texte.headlineLgMobile, { color: c.onSurface, textAlign: 'center' }]}>{children}</Text>;
}

function Corps({ children }: { children: ReactNode }) {
  const c = useCouleurs();
  return <Text style={[texte.bodyMd, { color: c.onSurfaceVariant, textAlign: 'center', paddingHorizontal: 8 }]}>{children}</Text>;
}

function EnTete({ accroche }: { accroche?: string }) {
  const c = useCouleurs();
  const compact = useCompact();
  return (
    <View style={{ alignItems: 'center', gap: compact ? 2 : 6 }}>
      <LogoNu taille={compact ? 77 : 125} />
      <MotMarque taille={compact ? 22 : 28} />
      {accroche && !compact ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant, textAlign: 'center' }]}>{accroche}</Text> : null}
    </View>
  );
}

// ------------------------------------------------------------------ écran 1
function Anticiper() {
  const c = useCouleurs();
  const compact = useCompact();
  return (
    <>
      <EnTete accroche="Pilotez votre biofloc avec précision, de la simulation à la ferme." />
      <View style={{ gap: 6 }}>
        <Titre>Anticipez votre récolte avant la mise en eau</Titre>
        <Corps>Estimez en quelques secondes votre biomasse finale, votre FCR et votre rentabilité.</Corps>
      </View>
      <CartePhoto
        source={require('@/assets/images/accueil/recolte.webp')}
        description="Un tilapia saute d’un bassin aéré sous serre"
        badge="EXEMPLE"
        ratio={compact ? 2 : 16 / 10}
        pied={
          <View style={{ flexDirection: 'row', paddingHorizontal: 18, paddingVertical: 14, gap: 24 }}>
            <Chiffre libelle="BIOMASSE CIBLE" valeur="680" unite="kg" />
            <Chiffre libelle="FCR ESTIMÉ" valeur="1,15" couleur={c.secondary} />
          </View>
        }
      />
    </>
  );
}

function Chiffre({ libelle, valeur, unite, couleur }: { libelle: string; valeur: string; unite?: string; couleur?: string }) {
  const c = useCouleurs();
  return (
    <View style={{ gap: 2 }}>
      <Text style={[texte.labelSm, { color: c.onSurfaceVariant }]}>{libelle}</Text>
      <Text style={{ fontFamily: police.serifItalique, fontSize: 24, lineHeight: 30, color: couleur ?? c.onSurface }}>
        {valeur}
        {unite ? <Text style={{ fontSize: 18 }}>{' ' + unite}</Text> : null}
      </Text>
    </View>
  );
}

// ------------------------------------------------------------------ écran 2
function Apprendre() {
  const compact = useCompact();
  return (
    <>
      <EnTete />
      <View style={{ gap: 6 }}>
        <Titre>Apprenez en pratiquant chaque jour</Titre>
        <Corps>Observez l’eau, faites vos propres calculs à partir des formules et voyez comment votre bassin réagit.</Corps>
      </View>
      <CartePhoto source={require('@/assets/images/accueil/cone.webp')} description="Cône d’Imhoff d’un litre : le floc s’est déposé au fond" ratio={compact ? 2 : 3 / 2} />
      <Formule />
    </>
  );
}

/** Carte menthe « formule » : illustration de ce que fera le calculateur. */
function Formule() {
  const c = useCouleurs();
  return (
    <View
      style={{ backgroundColor: c.secondaryContainer, borderRadius: rayon.radiusLg, paddingHorizontal: 18, paddingVertical: 16, flexDirection: 'row', alignItems: 'center', gap: 12 }}
      accessible
      accessibilityLabel="Formule des matières en suspension : T S S égale P2 moins P1, divisé par V">
      <View style={{ flex: 1, gap: 4 }}>
        <Text style={[texte.labelSm, { color: c.onSurfaceVariant }]}>FORMULE TSS</Text>
        <Text style={{ fontFamily: police.serifItalique, fontSize: 22, lineHeight: 28, color: c.onSurface }} adjustsFontSizeToFit numberOfLines={1}>
          TSS = (P₂ − P₁) / V
        </Text>
      </View>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6, backgroundColor: c.braise, borderRadius: rayon.radiusFull, paddingHorizontal: 12, paddingVertical: 8 }}>
        <I.Calcul couleur={c.onAccent} taille={16} />
        <Text style={[texte.labelMd, { color: c.onAccent }]}>Calculer</Text>
      </View>
    </View>
  );
}

// ------------------------------------------------------------------ écran 3
function ZeroOubli() {
  const c = useCouleurs();
  const compact = useCompact();
  return (
    <>
      <View style={{ alignItems: 'center' }}>
        <Image
          source={require('@/assets/images/accueil/bouclier.webp')}
          style={compact ? { width: 150, height: 78 } : { width: 220, height: 114 }}
          contentFit="contain"
          accessibilityLabel="Bouclier vert avec une coche, entre deux feuilles"
        />
      </View>
      <View style={{ gap: 6 }}>
        <Titre>Zéro oubli, zéro mauvaise surprise</Titre>
        <Corps>Suivez vos routines quotidiennes et réagissez vite face aux pics d’ammoniac ou de nitrites.</Corps>
      </View>
      <CartePhoto
        source={require('@/assets/images/accueil/station.webp')}
        description="Boîtier de mesure et sondes plongées dans un bassin biofloc"
        ratio={compact ? 2 : 16 / 10}
        pied={
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, backgroundColor: c.urgence, paddingHorizontal: 16, paddingVertical: 12 }}>
            <View style={{ width: 8, height: 8, borderRadius: 1, backgroundColor: c.onUrgence }} />
            <Text style={[texte.labelMd, { color: c.onUrgence, flex: 1 }]}>Pic d’ammoniac. Vérifiez la purge.</Text>
          </View>
        }
      />
    </>
  );
}
