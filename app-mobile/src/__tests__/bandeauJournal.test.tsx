import { describe, expect, it, jest } from '@jest/globals';
import { fireEvent, render, screen } from '@testing-library/react-native';

import { BandeauJournal, texteAttente } from '@/ui/bandeauJournal';

const rien = () => undefined;

describe('bandeau du journal (F08)', () => {
  it('nombres justes hors ligne et en ligne', () => {
    expect(texteAttente(false, 0)).toBe('Hors ligne : les saisies sont gardées sur le téléphone.');
    expect(texteAttente(false, 1)).toBe('Hors ligne : 1 saisie attend le réseau.');
    expect(texteAttente(false, 3)).toBe('Hors ligne : 3 saisies attendent le réseau.');
    expect(texteAttente(true, 0)).toBeNull(); // rien à dire : pas de bandeau
    expect(texteAttente(true, 2)).toBe('2 saisies pas encore envoyées.');
  });

  it('« Envoyer maintenant » lance l’envoi (F06)', async () => {
    const envoyer = jest.fn();
    await render(<BandeauJournal enLigne attente={2} refus={[]} onEnvoyer={envoyer} onCorriger={rien} onAbandonner={rien} />);
    await fireEvent.press(screen.getByTestId('journal-envoyer'));
    expect(envoyer).toHaveBeenCalledTimes(1);
  });

  it('« Voir » ouvre les données en attente (F12)', async () => {
    const details = jest.fn();
    await render(<BandeauJournal enLigne={false} attente={3} refus={[]} onEnvoyer={rien} onCorriger={rien} onAbandonner={rien} onDetails={details} />);
    expect(screen.queryByTestId('journal-envoyer')).toBeNull(); // hors ligne : pas d'envoi
    await fireEvent.press(screen.getByTestId('journal-details'));
    expect(details).toHaveBeenCalledTimes(1);
  });
});

describe('refus du serveur (F07)', () => {
  it('un refus 422 apparaît avec son motif, « corriger » et « abandonner »', async () => {
    const corriger = jest.fn(), abandonner = jest.fn();
    const refus = [{ uuid: 'u1', titre: 'Bassin Nord, jour 26', motif: 'impossible de saisir des mesures pour un jour futur' }];
    await render(<BandeauJournal enLigne attente={0} refus={refus} onEnvoyer={rien} onCorriger={corriger} onAbandonner={abandonner} />);
    expect(screen.getByText('Saisie refusée · Bassin Nord, jour 26')).toBeTruthy();
    expect(screen.getByText('impossible de saisir des mesures pour un jour futur')).toBeTruthy();
    expect(screen.queryByTestId('journal-attente')).toBeNull();
    await fireEvent.press(screen.getByTestId('journal-corriger'));
    await fireEvent.press(screen.getByTestId('journal-abandonner'));
    expect(corriger).toHaveBeenCalledWith('u1');
    expect(abandonner).toHaveBeenCalledWith('u1');
  });

  it('au-delà de 3 refus, un résumé', async () => {
    const refus = [1, 2, 3, 4, 5].map((i) => ({ uuid: `u${i}`, titre: `B${i}, jour 1`, motif: 'non' }));
    await render(<BandeauJournal enLigne attente={0} refus={refus} onEnvoyer={rien} onCorriger={rien} onAbandonner={rien} />);
    expect(screen.getAllByTestId('journal-refus')).toHaveLength(3);
    expect(screen.getByText('Et 2 autres saisies refusées.')).toBeTruthy();
  });
});
