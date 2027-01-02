/* Toasts en file (C07) : un message à la fois, en bas de l'écran, lu par le lecteur d'écran. */
import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { Text, View } from 'react-native';
import Animated, { FadeInDown, FadeOutDown } from 'react-native-reanimated';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { mouvement, texte } from '../theme';
import * as I from './icones';
import { s } from './styles';
import { useCouleurs } from './theme';

type Genre = 'succes' | 'info' | 'erreur';
type Message = { id: number; texte: string; genre: Genre; duree: number };
type Afficher = (texte: string, options?: { genre?: Genre; duree?: number }) => void;

const Contexte = createContext<Afficher | null>(null);
let suivant = 1;

export function ToastProvider({ children }: { children: ReactNode }) {
  const [file, setFile] = useState<Message[]>([]);
  const afficher = useCallback<Afficher>((t, o) => {
    setFile((f) => [...f, { id: suivant++, texte: t, genre: o?.genre ?? 'succes', duree: o?.duree ?? 3000 }]);
  }, []);
  const courant = file[0];
  useEffect(() => {
    if (!courant) return;
    const minuteur = setTimeout(() => setFile((f) => f.slice(1)), courant.duree);
    return () => clearTimeout(minuteur);
  }, [courant]);
  const valeur = useMemo(() => afficher, [afficher]);
  return (
    <Contexte.Provider value={valeur}>
      {children}
      {courant ? <Bulle key={courant.id} message={courant} /> : null}
    </Contexte.Provider>
  );
}

function Bulle({ message }: { message: Message }) {
  const c = useCouleurs();
  const bas = useSafeAreaInsets().bottom;
  const v = {
    succes: { fond: c.stableContainer, texte: c.onStableContainer, icone: <I.Coche couleur={c.stable} /> },
    info: { fond: c.primary, texte: c.onPrimary, icone: <I.Cloche couleur={c.onPrimary} /> },
    erreur: { fond: c.urgence, texte: c.onUrgence, icone: <I.Croix couleur={c.onUrgence} /> },
  }[message.genre];
  // 108 : au-dessus de la barre d'onglets et des boutons fixes du bas, sans les cacher.
  return (
    <View pointerEvents="none" style={{ position: 'absolute', start: 16, end: 16, bottom: bas + 108 }}>
      <Animated.View entering={FadeInDown.duration(mouvement.entree)} exiting={FadeOutDown.duration(mouvement.sortie)}>
        <View accessibilityRole="alert" accessibilityLiveRegion="polite" style={[s.toast, { backgroundColor: v.fond }]}>
          {v.icone}
          <Text style={[texte.labelLg, { color: v.texte, flex: 1 }]}>{message.texte}</Text>
        </View>
      </Animated.View>
    </View>
  );
}

/** `const toast = useToast(); toast('Mesure enregistrée')`. */
export function useToast(): Afficher {
  const f = useContext(Contexte);
  if (!f) throw new Error('useToast doit être utilisé sous <ToastProvider>.');
  return f;
}
