/* T03 : l'écran « Bassins » rendu sans réseau, avec un faux serveur branché à la place des lectures. */
import { describe, expect, it, jest } from '@jest/globals';
import { render, screen } from '@testing-library/react-native';

const FAUX_SERVEUR: Record<string, unknown> = {
  '/moi': { ferme: 'Ferme des Oasis' },
  '/bassins': [
    { bassin: 'N1', nom: 'Nord', jour: 12, fiche: { duree_j: 120 }, plan: { statut: 'pret', fiche_calage: null } },
    { bassin: 'S1', nom: 'Sud', jour: -3, fiche: { duree_j: 90 }, plan: { statut: 'calcul' } },
  ],
};

jest.mock('@/lecture', () => ({
  useLecture: (chemin: string) => ({
    donnees: FAUX_SERVEUR[chemin],
    ancien: false,
    erreur: null,
    chargement: false,
    enRafraichissement: false,
    rafraichir: async () => undefined,
  }),
}));
jest.mock('@/session', () => ({ useSession: () => ({ cfg: { serveur: 'http://essai', code: 'x' } }) }));
jest.mock('@/ui/ecran', () => {
  const { View } = jest.requireActual<typeof import('react-native')>('react-native');
  return { Ecran: ({ children }: { children: React.ReactNode }) => <View>{children}</View> };
});
jest.mock('@/supabase', () => ({ supabase: null, jetonGoogle: async () => null }));
jest.mock('expo-router', () => ({ router: { push: jest.fn() } }));

import Bassins from '@/app/(onglets)/bassins';

describe('écran Bassins (T03)', () => {
  it('affiche chaque bassin du faux serveur avec son état', async () => {
    await render(<Bassins />);
    expect(screen.getByText('Nord')).toBeTruthy();
    expect(screen.getByText('jour 12 sur 120')).toBeTruthy();
    expect(screen.getByText('plan prêt')).toBeTruthy();
    expect(screen.getByText('Sud')).toBeTruthy();
    expect(screen.getByText('démarre dans 3 j')).toBeTruthy();
    expect(screen.getByText('plan en calcul')).toBeTruthy();
    expect(screen.getByText('Nouveau bassin')).toBeTruthy();
  });
});
