import { describe, expect, it, jest } from '@jest/globals';
import { act, fireEvent, render, screen } from '@testing-library/react-native';
import { Text } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { TacheCarte } from '../ui/cartes';
import { ToastProvider, useToast } from '../ui/toast';

const zone = { frame: { x: 0, y: 0, width: 360, height: 800 }, insets: { top: 0, left: 0, right: 0, bottom: 0 } };

describe('TacheCarte', () => {
  it('appelle la bonne action pour Fait, Plus tard et Annuler', async () => {
    const fait = jest.fn();
    const tard = jest.fn();
    const annule = jest.fn();
    await render(<TacheCarte titre="Distribuer l’aliment" quantite="1,79 kg" onFait={fait} onPlusTard={tard} onAnnuler={annule} />);
    await fireEvent.press(screen.getByText('Fait'));
    await fireEvent.press(screen.getByText('Plus tard'));
    await fireEvent.press(screen.getByText('Annuler'));
    expect(fait).toHaveBeenCalledTimes(1);
    expect(tard).toHaveBeenCalledTimes(1);
    expect(annule).toHaveBeenCalledTimes(1);
  });

  it('montre le pourquoi seulement quand on le demande', async () => {
    await render(<TacheCarte titre="Mélasse" pourquoi="Pour garder le rapport C/N." onFait={() => {}} onPlusTard={() => {}} onAnnuler={() => {}} />);
    expect(screen.queryByText('Pour garder le rapport C/N.')).toBeNull();
    await fireEvent.press(screen.getByText('Pourquoi ?'));
    expect(screen.getByText('Pour garder le rapport C/N.')).toBeTruthy();
  });

  it('cache les boutons une fois la tâche faite', async () => {
    await render(<TacheCarte titre="Mesurer" etat="fait" onFait={() => {}} onPlusTard={() => {}} onAnnuler={() => {}} />);
    expect(screen.queryByText('Plus tard')).toBeNull();
  });
});

function Declencheur() {
  const toast = useToast();
  return <Text onPress={() => { toast('Premier', { duree: 1000 }); toast('Second', { duree: 1000 }); }}>go</Text>;
}

describe('ToastProvider', () => {
  it('affiche deux toasts l’un après l’autre', async () => {
    jest.useFakeTimers();
    await render(
      <SafeAreaProvider initialMetrics={zone}>
        <ToastProvider>
          <Declencheur />
        </ToastProvider>
      </SafeAreaProvider>,
    );
    await fireEvent.press(screen.getByText('go'));
    expect(screen.getByText('Premier')).toBeTruthy();
    expect(screen.queryByText('Second')).toBeNull();
    await act(async () => { jest.advanceTimersByTime(1100); });
    expect(screen.getByText('Second')).toBeTruthy();
    await act(async () => { jest.advanceTimersByTime(1100); });
    expect(screen.queryByText('Second')).toBeNull();
    jest.useRealTimers();
  });
});
