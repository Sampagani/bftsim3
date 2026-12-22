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

/** Garde de routes unique (B04) : sans session, seuls l'accueil et la connexion s'ouvrent ;
 * un compte Google pas encore relié va sur « Relier » ; sinon les écrans de la ferme. Les écrans
 * ne redirigent plus eux-mêmes : un 401 ou un 403 « non relié » change la session (session.tsx),
 * et cette garde fait le reste. Les écrans dev/ ne sont pas gardés (ils se cachent hors __DEV__). */
function Pile() {
  const { pret, cfg, relie, accueilVu } = useSession();
  const c = useCouleurs();
  const sombre = useSombre();
  if (!pret) return null;
  const connecte = !!cfg;
  const aRelier = connecte && !!cfg.google && relie === false;
  const depart = !connecte ? (accueilVu ? 'connexion' : 'bienvenue') : aRelier ? 'lier' : 'index';
  return (
    <>
      <StatusBar style={sombre ? 'light' : 'dark'} />
      <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: c.surface }, animation: 'fade' }}>
        <Stack.Protected guard={!connecte} redirectTo={depart}>
          <Stack.Screen name="bienvenue" />
          <Stack.Screen name="connexion" />
        </Stack.Protected>
        <Stack.Protected guard={aRelier} redirectTo={depart}>
          <Stack.Screen name="lier" />
        </Stack.Protected>
        <Stack.Protected guard={connecte && !!cfg.google} redirectTo={depart}>
          <Stack.Screen name="completer" />
          <Stack.Screen name="profil" />
        </Stack.Protected>
        <Stack.Protected guard={connecte && !aRelier} redirectTo={depart}>
          <Stack.Screen name="index" />
          <Stack.Screen name="bassin/[id]" />
          <Stack.Screen name="nouveau" />
        </Stack.Protected>
      </Stack>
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
