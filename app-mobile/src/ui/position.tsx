/* Carte « Ma position » : état de la détection automatique (recherche, trouvée, refusée). */
import { ActivityIndicator, Platform, View } from 'react-native';

import { EtatPosition, fx, PositionLue } from '../position';
import { Button, Card, Discret, StatusChip, T } from './composants';
import * as I from './icones';
import { useCouleurs } from './theme';

export function CartePosition({ etat, lue, enregistree, message, autoriser, relire, redemander }: {
  etat: EtatPosition;
  lue: PositionLue | null;
  /** Dernière position déjà gardée dans le profil, montrée en attendant la nouvelle. */
  enregistree?: { lat: number; lng: number } | null;
  message: string | null;
  autoriser: () => void;
  relire: () => void;
  redemander: boolean;
}) {
  const c = useCouleurs();
  const point = lue ?? enregistree ?? null;
  return (
    <Card style={{ gap: 12 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
        <I.Cible couleur={c.secondary} taille={20} />
        <T style={{ flex: 1 }}>
          {etat === 'ok' ? 'Position détectée automatiquement.' : etat === 'refusee' ? 'Position non autorisée.' : etat === 'erreur' ? 'Position introuvable pour le moment.' : 'Recherche de votre position…'}
        </T>
        {etat === 'lecture' || etat === 'attente' ? <ActivityIndicator color={c.secondary} /> : null}
        {etat === 'ok' ? <StatusChip etat="stable">à jour</StatusChip> : null}
      </View>
      {point ? (
        <Discret>
          {fx(point.lat)}, {fx(point.lng)}
          {lue?.precision ? ` · précision ± ${Math.round(lue.precision)} m` : ''}
          {lue?.adresse ? `\n${lue.adresse}` : ''}
        </Discret>
      ) : null}
      {etat === 'refusee' ? (
        <>
          <Discret>
            BFTSim s’en sert pour situer votre ferme. Elle est lue une seule fois à l’ouverture de cet écran, jamais en continu ni en arrière-plan.
            {!redemander && Platform.OS !== 'web' ? ' Le téléphone ne la redemande plus : autorisez-la dans ses réglages.' : ''}
          </Discret>
          <Button genre="secondaire" titre={!redemander && Platform.OS !== 'web' ? 'Ouvrir les réglages' : 'Autoriser la position'} onPress={autoriser} />
        </>
      ) : null}
      {etat === 'erreur' ? (
        <>
          {message ? <Discret>{message}</Discret> : null}
          <Button genre="secondaire" titre="Réessayer" onPress={relire} />
        </>
      ) : null}
    </Card>
  );
}
