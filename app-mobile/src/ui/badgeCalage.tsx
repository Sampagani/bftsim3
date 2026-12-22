/* Badge « calé / non calé » (I01) : le plan a-t-il été calculé avec une fiche de calage de la
 * ferme ? Sur le détail du bassin, toucher ouvre une feuille qui explique ce que cela change. */
import { useState } from 'react';
import { Pressable, View } from 'react-native';

import type { ResumeBassin } from '../api';
import { Badge } from './cartes';
import { FeuilleBas } from './dialogues';
import { Button } from './boutons';
import { T } from './textes';

type Calage = NonNullable<NonNullable<ResumeBassin['plan']>['fiche_calage']>;

export function texteCalage(fc: Calage | null | undefined): string {
  return fc ? `calé · ${fc.nom} v${fc.version}` : 'non calé';
}

/** `seul` : badge sans feuille, quand il est déjà dans une carte qu'on touche (liste des bassins). */
export function BadgeCalage({ plan, testID, seul }: { plan: ResumeBassin['plan']; testID?: string; seul?: boolean }) {
  const [ouvert, setOuvert] = useState(false);
  if (!plan || plan.statut !== 'pret') return null; // pas de plan prêt : rien à dire du calage
  const fc = plan.fiche_calage ?? null;
  if (seul)
    return (
      <View testID={testID}>
        <Badge ton={fc ? 'stable' : 'neutre'}>{fc ? 'calé' : 'non calé'}</Badge>
      </View>
    );
  return (
    <>
      <Pressable
        testID={testID}
        onPress={() => setOuvert(true)}
        hitSlop={12}
        accessibilityRole="button"
        accessibilityLabel={`Plan ${texteCalage(fc)}. Explication`}>
        <Badge ton={fc ? 'stable' : 'neutre'}>{fc ? 'calé' : 'non calé'}</Badge>
      </Pressable>
      <FeuilleBas visible={ouvert} titre={fc ? 'Plan calé' : 'Plan non calé'} onFermer={() => setOuvert(false)}>
        {fc ? (
          <T>
            Ce plan a été calculé avec la fiche de calage « {fc.nom} » (version {fc.version}) : les réglages du modèle viennent
            des mesures de vos cycles passés. Ses prévisions collent mieux à votre ferme.
          </T>
        ) : (
          <T>
            Ce plan utilise les réglages par défaut du modèle, publiés dans la littérature. Ils valent pour un bassin moyen ; votre
            ferme peut s’en écarter. Après un cycle complet avec des mesures régulières, un calage adapte le modèle à vos bassins.
          </T>
        )}
        <T style={{ marginTop: 8 }}>Un plan déjà calculé ne change pas : le calage sert aux plans suivants.</T>
        <Button genre="secondaire" titre="Compris" onPress={() => setOuvert(false)} />
      </FeuilleBas>
    </>
  );
}
