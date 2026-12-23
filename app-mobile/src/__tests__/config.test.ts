import { describe, expect, it } from '@jest/globals';

import { fautesConfig } from '@/lib/config';

describe('B07 : variables publiques', () => {
  it('rien de réglé : pas de faute (code d’accès seulement)', () => expect(fautesConfig({})).toEqual([]));
  it('Supabase complet : pas de faute', () =>
    expect(fautesConfig({ EXPO_PUBLIC_SUPABASE_URL: 'https://abc.supabase.co', EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY: 'sb_publishable_x', EXPO_PUBLIC_INDICATIF: '213' })).toEqual([]));
  it('une des deux manque', () => expect(fautesConfig({ EXPO_PUBLIC_SUPABASE_URL: 'https://abc.supabase.co' })[0]).toMatch(/l’une manque/));
  it('clé secrète refusée', () =>
    expect(fautesConfig({ EXPO_PUBLIC_SUPABASE_URL: 'https://a.supabase.co', EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY: 'sb_secret_x' })[0]).toMatch(/SECRÈTE/));
  it('indicatif faux', () => expect(fautesConfig({ EXPO_PUBLIC_INDICATIF: 'tunisie' })).toHaveLength(1));
});
