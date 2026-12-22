import { router } from 'expo-router';
import { Text, View } from 'react-native';

import { ErreurApi, Moi, ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { messageErreur } from '@/lib/erreurs';
import { useSession } from '@/session';
import { texte } from '@/theme';
import { Button, Card, Discret, ErreurEcran, Squelette, StatusChip, Vide, Vigilance } from '@/ui/composants';
import { BadgeCalage, texteCalage } from '@/ui/badgeCalage';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

function etatBassin(b: ResumeBassin): { texte: string; etat?: 'stable' | 'vigilance' | 'urgence'; puce?: string } {
  const d = b.fiche.duree_j;
  const quand = b.jour < 0 ? `démarre dans ${-b.jour} j` : b.jour >= d ? 'cycle terminé' : `jour ${b.jour} sur ${d}`;
  const st = b.plan?.statut;
  if (st === 'calcul' || !st) return { texte: quand, etat: 'vigilance', puce: 'plan en calcul' };
  if (st === 'echec') return { texte: quand, etat: 'urgence', puce: 'plan en échec' };
  return { texte: quand, etat: 'stable', puce: 'plan prêt' };
}

export default function Bassins() {
  const c = useCouleurs();
  const { cfg } = useSession();
  // Relu au retour du réseau, au retour au premier plan et en tirant l'écran (F01).
  const moi = useLecture<Moi>('/moi');
  const bassins = useLecture<ResumeBassin[]>('/bassins');
  const liste = bassins.donnees ?? null;
  const e0 = bassins.erreur ?? moi.erreur;
  // 401 et 403 « non relié » : la session et la garde de routes s'en chargent (B04).
  const erreur = e0 ? (e0 instanceof ErreurApi ? messageErreur(e0) : 'Pas de réseau, et rien n’est encore gardé sur ce téléphone.') : null;
  const ancien = bassins.ancien || moi.ancien;
  const charger = () => Promise.all([moi.rafraichir(), bassins.rafraichir()]);

  if (!cfg) return null; // la garde de routes mène à la connexion

  return (
    <Ecran
      titre={moi.donnees?.ferme ?? 'Vos bassins'}
      rafraichir={charger}
      enRafraichissement={bassins.enRafraichissement}>
      {erreur && liste === null ? <ErreurEcran onReessayer={charger}>{erreur}</ErreurEcran> : null}
      {erreur && liste !== null ? <Vigilance titre="Mise à jour impossible">{erreur}</Vigilance> : null}
      {ancien ? <Vigilance titre="Données du téléphone">Pas de réseau : voici les dernières données connues.</Vigilance> : null}
      {liste === null && !erreur ? <Squelette /> : null}
      {liste?.length === 0 ? (
        <Vide
          titre="Aucun bassin pour l’instant"
          action={<Button testID="bassins-premier" titre="Créer mon premier bassin" icone={<I.Plus couleur={c.onAccent} taille={18} />} onPress={() => router.push('/nouveau')} />}>
          Décrivez votre bassin et vos poissons : le serveur calculera le plan complet du cycle, jour par jour.
        </Vide>
      ) : null}
      {liste?.map((b) => {
        const e = etatBassin(b);
        return (
          <Card key={b.bassin} onPress={() => router.push({ pathname: '/bassin/[id]', params: { id: b.bassin } })} libelle={`${b.nom}, ${e.texte}, ${e.puce}${b.plan?.statut === 'pret' ? ', ' + texteCalage(b.plan.fiche_calage) : ''}`}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
              <View style={{ flex: 1 }}>
                <Text style={[texte.titleLg, { color: c.onSurface }]}>{b.nom}</Text>
                <Discret>{e.texte}</Discret>
              </View>
              {e.etat ? <StatusChip etat={e.etat}>{e.puce}</StatusChip> : null}
            </View>
            <View style={{ flexDirection: 'row', marginTop: 8 }}>
              <BadgeCalage seul plan={b.plan} testID={`calage-${b.bassin}`} />
            </View>
          </Card>
        );
      })}
      {liste?.length ? <Button titre="Nouveau bassin" icone={<I.Plus couleur={c.onAccent} taille={18} />} onPress={() => router.push('/nouveau')} /> : null}
    </Ecran>
  );
}
