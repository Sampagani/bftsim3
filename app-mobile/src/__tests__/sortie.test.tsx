import { describe, expect, it, jest } from '@jest/globals';
import { fireEvent, render, screen } from '@testing-library/react-native';

import { ConfirmerSortie, texteSortie } from '@/ui/sortie';

describe('déconnexion (D09)', () => {
  it('file non vide : le dialogue prévient que les saisies seront perdues', async () => {
    const ok = jest.fn();
    await render(<ConfirmerSortie visible attente={2} google onConfirmer={ok} onAnnuler={() => undefined} />);
    expect(screen.getByText('Des saisies attendent encore')).toBeTruthy();
    expect(screen.getByText(/2 saisies ne sont pas encore envoyées/)).toBeTruthy();
    await fireEvent.press(screen.getByTestId('sortie-confirmer'));
    expect(ok).toHaveBeenCalledTimes(1);
  });

  it('file vide : simple confirmation', () => {
    expect(texteSortie(0, true).titre).toBe('Se déconnecter ?');
    expect(texteSortie(0, false).bouton).toBe('Changer de code');
    expect(texteSortie(1, false).corps).toContain('1 saisie n’est pas encore envoyée');
  });
});
