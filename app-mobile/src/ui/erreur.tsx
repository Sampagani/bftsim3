/* Écran affiché quand un écran plante (tâche B05) : expo-router le montre à la place de la
 * route fautive grâce à l'export `ErrorBoundary` de `src/app/_layout.tsx`. */
import type { ErrorBoundaryProps } from 'expo-router';
import { router } from 'expo-router';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { espace, texte } from '../theme';
import { Button } from './composants';
import { useCouleurs } from './theme';

export function EcranErreur({ error, retry }: ErrorBoundaryProps) {
  const c = useCouleurs();
  return (
    <SafeAreaView style={[s.page, { backgroundColor: c.surface }]}>
      <ScrollView contentContainerStyle={s.contenu}>
        <View accessibilityRole="alert">
          <Text style={[texte.headlineLgMobile, { color: c.onSurface }]}>Quelque chose s’est mal passé</Text>
          <Text style={[texte.bodyLg, { color: c.onSurfaceVariant, marginTop: espace.gutterMd }]}>
            Cet écran n’a pas pu s’afficher. Vos saisies déjà faites sont gardées sur le téléphone.
            Recommencez ; si le problème revient, montrez ce message à votre conseiller.
          </Text>
          <Text selectable style={[texte.monoMd, { color: c.onSurfaceVariant, marginTop: espace.gutterLg }]}>
            {error.message}
          </Text>
        </View>
        <Button titre="Recommencer" onPress={() => { void retry(); }} style={{ marginTop: espace.gutterXl }} />
        <Button titre="Retour à l’accueil" genre="tertiaire" onPress={() => router.replace('/')} style={{ marginTop: espace.gutterSm }} />
      </ScrollView>
    </SafeAreaView>
  );
}

const s = StyleSheet.create({
  page: { flex: 1 },
  contenu: { padding: espace.pageMargin, paddingTop: espace.section },
});
