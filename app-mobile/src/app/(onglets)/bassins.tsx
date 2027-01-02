/* Mes bassins : la liste des bassins de la ferme, celui en urgence en premier, et « Nouveau bassin » toujours visible. */
import { router } from 'expo-router';

import { ErreurApi, type Moi } from '@/api';
import { useCartesBassins } from '@/cartesBassins';
import { useLecture } from '@/lecture';
import { messageErreur } from '@/lib/erreurs';
import { misAJour } from '@/lib/maJournee';
import { useSession } from '@/session';
import { LigneBassin } from '@/ui/bassin/LigneBassin';
import { Button, Discret, ErreurEcran, Squelette, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { EnteteFixe } from '@/ui/enteteFixe';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

export default function Bassins() {
  const c = useCouleurs();
  const { cfg } = useSession();
  const moi = useLecture<Moi>('/moi');
  const { mj, cartes } = useCartesBassins();
  if (!cfg) return null; // la garde de routes mène à la connexion

  const creer = (testID: string, titre: string) => (
    <Button testID={testID} titre={titre} icone={<I.Plus couleur={c.onAccent} taille={18} />} onPress={() => router.push('/nouveau')} style={{ flexGrow: 1 }} />
  );
  const maintenant = new Date();
  // Un bassin illisible ne cache pas la liste : l'erreur ne remplace l'écran que sans aucun bassin.
  const erreur = cartes.length ? null : mj.erreur;
  return (
    <Ecran
      titre="Mes bassins"
      entete={<EnteteFixe titre="Mes bassins" repere={moi.donnees?.ferme} />}
      rafraichir={() => Promise.all([moi.rafraichir(), mj.rafraichir()])}
      enRafraichissement={mj.enRafraichissement}
      onglets
      pied={cartes.length ? creer('bassins-nouveau', 'Nouveau bassin') : undefined}>
      {erreur ? (
        <ErreurEcran onReessayer={mj.rafraichir}>
          {erreur instanceof ErreurApi ? messageErreur(erreur) : 'Pas de réseau, et rien n’est encore gardé sur ce téléphone.'}
        </ErreurEcran>
      ) : mj.chargement && !cartes.length ? (
        <Squelette />
      ) : cartes.length === 0 ? (
        <Vide titre="Aucun bassin pour l’instant" action={creer('bassins-premier', 'Créer mon bassin')}>
          Décrivez votre bassin et vos poissons : vous recevrez les tâches de chaque jour.
        </Vide>
      ) : null}
      {mj.ancien && mj.majLe ? <Discret>{`Pas de réseau. Données du téléphone, ${misAJour(mj.majLe, maintenant.getTime())}.`}</Discret> : null}
      {cartes.map((x) => (
        <LigneBassin key={x.b.bassin} carte={x} onPress={() => router.push({ pathname: '/bassin/[id]', params: { id: x.b.bassin } })} />
      ))}
    </Ecran>
  );
}
