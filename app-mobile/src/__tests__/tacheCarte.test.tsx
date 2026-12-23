import { describe, expect, it, jest } from '@jest/globals';
import { fireEvent, render, screen } from '@testing-library/react-native';

import type { Tache } from '@/lib/maJournee';
import { TacheCarte } from '@/ui/tacheCarte';

const repas: Tache = {
  id: 'repas-08:00', bassin: 'B1', nom: 'Bassin 1', jour: 14, moment: 'matin', heure: '08:00', genre: 'repas',
  titre: 'Repas de 08:00', detail: '1,2 kg d’aliment', faite: false, cochable: true, cles: [],
  etat: 'a_faire', suite: null, quantite: 1.2, unite: 'kg', pourquoi: '',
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

describe('carte de tâche (J01–J10)', () => {
  it('montre la suite notée et le retard', async () => {
    const suite = { etat: 'fait' as const, quantite: 1.5, unite: 'kg', motif: '', jusqu_a: null, par: 'Karim', quand: 1 };
    await render(<TacheCarte tache={{ ...repas, faite: true, etat: 'fait', suite }} onCocher={() => undefined} onOuvrir={() => undefined} />);
    expect(screen.getByText('Fait · 1,5 kg · Karim')).toBeTruthy();
    await render(<TacheCarte tache={repas} enRetard onCocher={() => undefined} onOuvrir={() => undefined} onActions={() => undefined} />);
    expect(screen.getByText('En retard')).toBeTruthy();
    expect(screen.getByLabelText('Autres actions : Repas de 08:00, Bassin 1')).toBeTruthy();
  });

  it('une tâche annulée ne se coche plus', async () => {
    const suite = { etat: 'annule' as const, quantite: null, unite: '', motif: 'Panne', jusqu_a: null, par: '', quand: 1 };
    await render(<TacheCarte tache={{ ...repas, etat: 'annule', suite }} onCocher={() => undefined} onOuvrir={() => undefined} />);
    expect(screen.queryByTestId('fait-B1-repas-08:00')).toBeNull();
    expect(screen.getByText('Annulée : Panne')).toBeTruthy();
  });
});
