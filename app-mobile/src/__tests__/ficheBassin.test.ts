import { describe, expect, it } from '@jest/globals';

import { ChampGroupe, ecrireBrouillon, etapesDuFormulaire, fautesDesChamps, fautesServeur, lireBrouillon, questionsSimples } from '@/lib/ficheBassin';

// Extrait du vrai schéma (`ferme.schema_fiche()`), même ordre de groupes.
const schema: ChampGroupe[] = [
  { cle: 'nom', libelle: 'Nom du bassin', type: 'texte', groupe: 'Bassin' },
  { cle: 'volume_m3', libelle: "Volume d'eau", type: 'nombre', unite: 'm³', mini: 1, maxi: 1000, groupe: 'Bassin' },
  { cle: 'n_poissons', libelle: 'Nombre de poissons mis en charge', type: 'entier', mini: 10, maxi: 200000, groupe: 'Poissons' },
  { cle: 'poids_initial_g', libelle: 'Poids moyen au jour 0', type: 'nombre', unite: 'g', mini: 0.5, maxi: 500, groupe: 'Poissons' },
  { cle: 'monnaie', libelle: 'Monnaie des prix', type: 'choix', groupe: 'Économie', choix: [['', 'Non précisée'], ['DZD', 'Dinar algérien (DZD)']] },
  { cle: 'curage', libelle: 'Curage des boues du fond', type: 'booleen', groupe: 'Options' },
];

describe('fiche du nouveau bassin (I03–I04)', () => {
  it('écrans courts, trois questions au plus ; un champ inconnu va à la fin', () => {
    const e = etapesDuFormulaire([...schema, { cle: 'nouveau_champ' }]);
    expect(e.map((x) => x.cle)).toEqual(['bassin', 'poissons', 'entretien', 'vente', 'autres-0']);
    expect(e.every((x) => x.champs.length <= 3)).toBe(true);
    expect(e.at(-1)?.champs).toEqual([{ cle: 'nouveau_champ' }]);
  });

  it('les réglages techniques ne sont pas demandés, les prix si', () => {
    const fiche = [{ cle: 'volume_m3' }, { cle: 'kla' }, { cle: 'ratio_cn' }, { cle: 'prix_aliment' }];
    expect(questionsSimples(fiche).map((c) => c.cle)).toEqual(['volume_m3', 'prix_aliment']);
  });

  it('brouillon : écrit puis relu à l’identique', () => {
    const t = ecrireBrouillon({ nom: 'Bassin Est', volume_m3: '12,5', curage: true }, 2);
    expect(lireBrouillon(t, schema)).toEqual({ v: 1, modifs: { nom: 'Bassin Est', volume_m3: '12,5', curage: true }, etape: 2 });
  });

  it('brouillon : rien de changé, rien de gardé', () => {
    expect(ecrireBrouillon({}, 3)).toBeNull();
  });

  it('brouillon : champs disparus, types faux et étape hors bornes écartés', () => {
    const t = JSON.stringify({ v: 1, modifs: { nom: 'A', ancien: 'x', curage: 'oui', volume_m3: 4 }, etape: 99 });
    expect(lireBrouillon(t, schema)).toEqual({ v: 1, modifs: { nom: 'A' }, etape: 3 });
  });

  it('brouillon illisible ou d’une autre version : ignoré', () => {
    expect(lireBrouillon('{', schema)).toBeNull();
    expect(lireBrouillon(JSON.stringify({ v: 2, modifs: {} }), schema)).toBeNull();
    expect(lireBrouillon(null, schema)).toBeNull();
  });

  it('« Suivant » ne contrôle que les champs affichés', () => {
    const v = { nom: '', volume_m3: '0', n_poissons: 'abc' };
    expect(Object.keys(fautesDesChamps(schema.slice(0, 2), v))).toEqual(['nom', 'volume_m3']);
    expect(Object.keys(fautesDesChamps(schema.slice(2, 4), v))).toEqual(['n_poissons', 'poids_initial_g']);
  });

  it('« Non précisée » (clé vide) est un choix valable ; une clé inconnue ne l’est pas', () => {
    expect(fautesDesChamps([schema[4]], { monnaie: '' })).toEqual({});
    expect(Object.keys(fautesDesChamps([schema[4]], { monnaie: 'XYZ' }))).toEqual(['monnaie']);
  });

  it('refus 422 du serveur rangé sous chaque champ', () => {
    // Texte exact de `ferme.valider_fiche` (fautes jointes par « ; »).
    const detail = "Volume d'eau = 0 m³ : hors de [1 ; 1000] ; Monnaie des prix : « XYZ » n'est pas dans ['DZD', 'TND'] ; plan déjà en calcul";
    const r = fautesServeur(schema, detail);
    expect(r.parChamp.volume_m3).toBe('Refusé par le serveur : 0 m³ : hors de [1 ; 1000]');
    expect(r.parChamp.monnaie).toBe("Refusé par le serveur : « XYZ » n'est pas dans ['DZD', 'TND']");
    expect(r.autres).toEqual(['plan déjà en calcul']);
  });
});
