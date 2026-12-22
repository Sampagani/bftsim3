import { describe, expect, it, jest } from '@jest/globals';
import { fireEvent, render, screen } from '@testing-library/react-native';

import type { Tache } from '@/lib/maJournee';
import { TacheCarte } from '@/ui/tacheCarte';

const repas: Tache = {
  id: 'repas-08:00', bassin: 'B1', nom: 'Bassin 1', jour: 14, moment: 'matin', heure: '08:00', genre: 'repas',
  titre: 'Repas de 08:00', detail: '1,2 kg d’aliment', faite: false, cochable: true, cles: [],
};

describe('carte de tâche (H04)', () => {
  it('le rond « Fait » coche, la carte ouvre le bassin', async () => {
    const cocher = jest.fn();
    const ouvrir = jest.fn();
    await render(<TacheCarte tache={repas} onCocher={cocher} onOuvrir={ouvrir} />);
    await fireEvent.press(screen.getByLabelText('Fait : Repas de 08:00, Bassin 1'));
    expect(cocher).toHaveBeenCalledTimes(1);
    await fireEvent.press(screen.getByRole('button'));
    expect(ouvrir).toHaveBeenCalledTimes(1);
  });

  it('une tâche faite propose de la défaire', async () => {
    await render(<TacheCarte tache={{ ...repas, faite: true }} onCocher={() => undefined} onOuvrir={() => undefined} />);
    expect(screen.getByLabelText('Défaire : Repas de 08:00, Bassin 1')).toBeTruthy();
  });

  it('une mesure ne se coche pas au doigt', async () => {
    await render(<TacheCarte tache={{ ...repas, id: 'pesee', genre: 'mesures', cochable: false }} onCocher={() => undefined} onOuvrir={() => undefined} />);
    expect(screen.queryByTestId('fait-B1-pesee')).toBeNull();
  });
});
