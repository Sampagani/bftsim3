/* Confirmation de déconnexion (D09). Si des saisies attendent encore le réseau, on le dit : elles
 * sont effacées de ce téléphone et ne passent pas sur un autre (D11). */
import { Confirmer } from './dialogues';

export function texteSortie(attente: number, google: boolean): { titre: string; corps: string; bouton: string } {
  if (attente > 0) {
    const n = attente === 1 ? '1 saisie n’est pas encore envoyée' : `${attente} saisies ne sont pas encore envoyées`;
    return {
      titre: 'Des saisies attendent encore',
      corps: `${n} au serveur. En vous déconnectant, elles seront perdues : elles ne sont que sur ce téléphone et ne passent pas sur un autre. Attendez le réseau pour qu’elles partent.`,
      bouton: 'Me déconnecter quand même',
    };
  }
  return google
    ? { titre: 'Se déconnecter ?', corps: 'Vous pourrez vous reconnecter avec Google, sur ce téléphone ou un autre.', bouton: 'Me déconnecter' }
    : { titre: 'Changer de code d’accès ?', corps: 'Il faudra entrer à nouveau un code d’accès.', bouton: 'Changer de code' };
}

export function ConfirmerSortie({ visible, attente, google, onConfirmer, onAnnuler, chargement }: {
  visible: boolean; attente: number; google: boolean; onConfirmer: () => void; onAnnuler: () => void; chargement?: boolean;
}) {
  const t = texteSortie(attente, google);
  return (
    <Confirmer visible={visible} titre={t.titre} confirmer={t.bouton} danger onConfirmer={onConfirmer} onAnnuler={onAnnuler} chargement={chargement} testID="sortie">
      {t.corps}
    </Confirmer>
  );
}
