import { describe, expect, it } from '@jest/globals';

import { API_APP, compatibilite } from '@/lib/versionApi';

describe('E08 : compatibilité de version', () => {
  it('même version : ok', () => expect(compatibilite({ api: API_APP, app_min: 1 })).toBe('ok'));
  it("le serveur exige une app plus récente", () => expect(compatibilite({ api: API_APP + 1, app_min: API_APP + 1 })).toBe('app-ancienne'));
  it("serveur d'avant la version (pas de champ api)", () => expect(compatibilite({})).toBe('serveur-ancien'));
  it('réponse vide', () => expect(compatibilite(null)).toBe('serveur-ancien'));
});
