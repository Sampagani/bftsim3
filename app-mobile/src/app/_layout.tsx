import { Bitter_700Bold } from '@expo-google-fonts/bitter';
import { FiraSans_400Regular, FiraSans_500Medium, FiraSans_600SemiBold } from '@expo-google-fonts/fira-sans';
import { useFonts } from 'expo-font';
import { Stack } from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import { StatusBar } from 'expo-status-bar';
import { useEffect } from 'react';
import { PersistQueryClientProvider } from '@tanstack/react-query-persist-client';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { verifierConfig } from '@/config';
import { espaceDuRole } from '@/lib/navigation';
import { clientRequetes, optionsPersistance } from '@/requetes';
import { SessionProvider, useSession } from '@/session';
import { EcranErreur } from '@/ui/erreur';
import { ToastProvider } from '@/ui/toast';
import { useCouleurs, useSombre } from '@/ui/theme';

SplashScreen.preventAutoHideAsync();
verifierConfig(); // B07 : avertit en dev si une variable EXPO_PUBLIC_* est mal réglée

/** Toute erreur d'affichage d'un écran tombe ici (B05). */
export const ErrorBoundary = EcranErreur;

/** Garde de routes unique (B04) : sans session, seuls l'accueil et la connexion s'ouvrent ;
 * un compte Google pas encore relié va sur « Relier » ; sinon les onglets (selon le rôle) et les
 * écrans de pile au-dessus (bassin, nouveau bassin : G03, le retour Android revient à l'onglet).
 * Les écrans ne redirigent plus eux-mêmes : un 401 ou un 403 « non relié » change la session
 * (session.tsx), et cette garde fait le reste. Les groupes (auth) et (onglets) ne changent pas les
 * adresses : bftsim://connexion?… reste valable (G01, G05). Les écrans dev/ ne sont pas gardés. */
function Pile() {
  const { pret, cfg, relie, accueilVu, role } = useSession();
  const c = useCouleurs();
  const sombre = useSombre();
  if (!pret) return null;
  const connecte = !!cfg;
  // Un chercheur n'a pas de ferme : il n'est jamais envoyé sur « Relier » (X02).
  const aRelier = connecte && !!cfg.google && relie === false && espaceDuRole(role) !== 'chercheur';
  // Nom d'une route de ce layout (un lien dans redirectTo est déconseillé par expo-router 58).
  const depart = !connecte ? (accueilVu ? '(auth)/connexion' : '(auth)/bienvenue') : aRelier ? '(auth)/lier' : '(onglets)';
  return (
    <>
      <StatusBar style={sombre ? 'light' : 'dark'} />
      <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: c.surface }, animation: 'fade' }}>
        <Stack.Protected guard={!connecte} redirectTo={depart}>
          <Stack.Screen name="(auth)/bienvenue" />
          <Stack.Screen name="(auth)/connexion" />
        </Stack.Protected>
        <Stack.Protected guard={aRelier} redirectTo={depart}>
          <Stack.Screen name="(auth)/lier" />
        </Stack.Protected>
        <Stack.Protected guard={connecte && !!cfg.google} redirectTo={depart}>
          <Stack.Screen name="(auth)/completer" />
        </Stack.Protected>
        <Stack.Protected guard={connecte && !aRelier} redirectTo={depart}>
          <Stack.Screen name="(onglets)" />
          <Stack.Screen name="bassin/[id]/index" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="bassin/[id]/resultat" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="bassin/[id]/mesurer" options={{ animation: 'slide_from_right', gestureEnabled: false }} />
          <Stack.Screen name="bassin/[id]/plan" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="bassin/[id]/courbes" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="nouveau" options={{ animation: 'slide_from_bottom' }} />
          <Stack.Screen name="rappels" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="reglages" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="notifications" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="attente" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="partage" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="projet/nouveau" options={{ animation: 'slide_from_bottom' }} />
          <Stack.Screen name="projet/[id]" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="simulation/nouvelle" options={{ animation: 'slide_from_bottom' }} />
          <Stack.Screen name="simulation/[id]" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="simulation/comparer" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="strategie" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="limites" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="references" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="outil/[cle]" options={{ animation: 'slide_from_right' }} />
          <Stack.Screen name="essai/nouveau" options={{ animation: 'slide_from_bottom' }} />
          <Stack.Screen name="essai/[id]" options={{ animation: 'slide_from_right' }} />
        </Stack.Protected>
      </Stack>
    </>
  );
}

export default function Racine() {
  const [chargees, erreur] = useFonts({
    Bitter_700Bold,
    FiraSans_400Regular,
    FiraSans_500Medium,
    FiraSans_600SemiBold,
  });

  useEffect(() => {
    if (chargees || erreur) SplashScreen.hideAsync();
  }, [chargees, erreur]);

  if (!chargees && !erreur) return null;
  return (
    <SafeAreaProvider>
      <PersistQueryClientProvider client={clientRequetes} persistOptions={optionsPersistance}>
        <SessionProvider>
          <ToastProvider>
            <Pile />
          </ToastProvider>
        </SessionProvider>
      </PersistQueryClientProvider>
    </SafeAreaProvider>
  );
}
