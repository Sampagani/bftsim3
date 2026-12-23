/* global jest */
// Reanimated 4 (et Worklets) ne démarrent pas sous Jest, même avec leurs doublures officielles.
// Doublure minimale : seulement ce que l'app utilise. À compléter si un écran testé en a besoin.
jest.mock('react-native-reanimated', () => {
  const { View, ScrollView, Text } = require('react-native');
  const entree = () => {
    const e = { duration: () => e, delay: () => e, springify: () => e };
    return e;
  };
  return {
    __esModule: true,
    default: { View, ScrollView, Text },
    FadeInDown: entree(),
    FadeOutDown: entree(),
    Extrapolation: { CLAMP: 'clamp' },
    interpolate: (v) => v,
    useSharedValue: (v) => ({ value: v }),
    useAnimatedStyle: (f) => f(),
    useAnimatedRef: () => ({ current: null }),
    useAnimatedScrollHandler: () => () => {},
    useReducedMotion: () => false,
    withTiming: (v) => v,
    withRepeat: (v) => v,
  };
});

// Le thème lit le mode plein soleil (P05) dans AsyncStorage : module natif absent sous jest.
jest.mock('@react-native-async-storage/async-storage', () => require('@react-native-async-storage/async-storage/jest/async-storage-mock'));
