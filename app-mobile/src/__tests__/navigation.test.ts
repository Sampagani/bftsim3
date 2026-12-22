import { describe, expect, it } from '@jest/globals';

import { espaceDuRole, ongletDeDepart, retourOu } from '@/lib/navigation';

describe('onglets par rôle', () => {
  it('éleveur et technicien ont les onglets de la ferme', () => {
    expect(espaceDuRole('eleveur')).toBe('eleveur');
    expect(espaceDuRole('technicien')).toBe('eleveur');
    expect(ongletDeDepart('eleveur')).toBe('/journee');
  });
  it('chercheur et administrateur ont les onglets de recherche', () => {
    expect(espaceDuRole('chercheur')).toBe('chercheur');
    expect(espaceDuRole('admin')).toBe('chercheur');
    expect(ongletDeDepart('chercheur')).toBe('/projets');
  });
});

describe('retour depuis un lien profond (G05)', () => {
  it('revient en arrière s’il y a un écran d’avant, sinon ouvre Bassins', () => {
    const appels: string[] = [];
    const r = (peut: boolean) => ({ canGoBack: () => peut, back: () => appels.push('back'), replace: (h: string) => appels.push(h) });
    retourOu(r(true));
    retourOu(r(false));
    expect(appels).toEqual(['back', '/bassins']);
  });
});
