import { describe, expect, it } from '@jest/globals';

import { ErreurApi, ErreurSupabase, HorsLigne, MESSAGES_SUPABASE, messageErreur, versErreurSupabase } from '@/lib/erreurs';

describe('messages d’erreur (D02)', () => {
  it('chaque code Supabase connu a un message français', () => {
    for (const [code, m] of Object.entries(MESSAGES_SUPABASE)) {
      expect(messageErreur(new ErreurSupabase(code, 'english text'))).toBe(m);
    }
  });

  it('code Supabase lu depuis l’objet renvoyé par supabase-js', () => {
    const e = versErreurSupabase({ message: 'Token has expired or is invalid', code: 'otp_expired', status: 403 });
    expect(e.code).toBe('otp_expired');
    expect(e.statut).toBe(403);
    expect(messageErreur(e)).toContain('Code incorrect ou expiré');
    expect(messageErreur(versErreurSupabase({ message: 'x', statusCode: '429' }))).toContain('Trop de demandes');
  });

  it('réseau', () => {
    expect(messageErreur(new HorsLigne())).toContain('Pas de réseau');
    expect(messageErreur(new TypeError('Network request failed'))).toContain('Pas de réseau');
    expect(messageErreur(new TypeError('Failed to fetch'))).toContain('Pas de réseau');
  });

  it('serveur BFTSim', () => {
    expect(messageErreur(new ErreurApi(401, 'code d’accès absent'))).toContain('code d’accès n’est pas reconnu');
    expect(messageErreur(new ErreurApi(503, 'x'))).toContain('comptes Google');
    expect(messageErreur(new ErreurApi(500, 'Traceback'))).toContain('problème');
    expect(messageErreur(new ErreurApi(422, 'code d’accès inconnu ou désactivé'))).toBe('Code d’accès inconnu ou désactivé');
    expect(messageErreur(new ErreurApi(418, 'théière'))).toBe('Théière');
  });

  it('inconnu', () => {
    expect(messageErreur('bizarre')).toBe('Une erreur inattendue est survenue.');
    expect(messageErreur(new Error('déjà en français'))).toBe('Déjà en français');
  });
});
