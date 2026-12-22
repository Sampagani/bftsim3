import { DMMono_400Regular, DMMono_500Medium } from '@expo-google-fonts/dm-mono';
import { DMSans_400Regular, DMSans_500Medium, DMSans_600SemiBold, DMSans_700Bold } from '@expo-google-fonts/dm-sans';
import { Fraunces_600SemiBold, Fraunces_600SemiBold_Italic } from '@expo-google-fonts/fraunces';
import { useFonts } from 'expo-font';
import { Stack } from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import { StatusBar } from 'expo-status-bar';
import { useEffect } from 'react';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { SessionProvider, useSession } from '@/session';
import { EcranErreur } from '@/ui/erreur';
import { ToastProvider } from '@/ui/toast';
import { useCouleurs, useSombre } from '@/ui/theme';

SplashScreen.preventAutoHideAsync();

/** Toute erreur d'affichage d'un écran tombe ici (B05). */
export const ErrorBoundary = EcranErreur;

function Pile() {
  const { pret } = useSession();
  const c = useCouleurs();
  const sombre = useSombre();
  if (!pret) return null;
  return (
    <>
      <StatusBar style={sombre ? 'light' : 'dark'} />
      <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: c.surface }, animation: 'fade' }} />
    </>
  );
}

export default function Racine() {
  const [chargees, erreur] = useFonts({
    Fraunces_600SemiBold,
    Fraunces_600SemiBold_Italic,
    DMSans_400Regular,
    DMSans_500Medium,
    DMSans_600SemiBold,
    DMSans_700Bold,
    DMMono_400Regular,
    DMMono_500Medium,
  });

  useEffect(() => {
    if (chargees || erreur) SplashScreen.hideAsync();
  }, [chargees, erreur]);

  if (!chargees && !erreur) return null;
  return (
    <SafeAreaProvider>
      <SessionProvider>
        <ToastProvider>
          <Pile />
        </ToastProvider>
      </SessionProvider>
    </SafeAreaProvider>
  );
}
