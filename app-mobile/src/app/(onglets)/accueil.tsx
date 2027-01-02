/* Accueil du fermier : ce qu'il faut faire maintenant (ou l'urgence, en rouge), quatre raccourcis et les bassins.
 * La liste complète des tâches est dans Ma journée. Hors ligne : dernière journée connue et journal du téléphone. */
import { router } from 'expo-router';
import { useState } from 'react';
import { StyleSheet, View } from 'react-native';

import { ErreurApi, type Moi, type ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { etatBassin, lireUrgence, momentTache, prochaineTache, urgencesTriees } from '@/lib/accueil';
import { messageErreur } from '@/lib/erreurs';
import { misAJour, type Tache } from '@/lib/maJournee';
import { useMaJournee } from '@/maJournee';
import { useRepondreTache } from '@/repondreTache';
import { useEnRetard } from '@/retard';
import { useSession } from '@/session';
import { espace, rayon } from '@/theme';
import { CarteTache, CarteUrgence, ToutEstFait } from '@/ui/accueil/CarteDuMoment';
import { EnteteAccueil } from '@/ui/accueil/EnteteAccueil';
import { MesBassins } from '@/ui/accueil/MesBassins';
import { Raccourcis } from '@/ui/accueil/Raccourcis';
import { Button, Card, Discret, ErreurEcran, Squelette, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { FeuilleTache, type Reponse } from '@/ui/feuilleTache';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

/** Après une réponse, le bouton attend un peu : un double toucher ne coche pas aussi la tâche suivante. */
const PAUSE_MS = 700;

export default function Accueil() {
  const c = useCouleurs();
  const { cfg } = useSession();
  const moi = useLecture<Moi>('/moi').donnees;
  const mj = useMaJournee();
  const retard = useEnRetard(true);
  const envoyerReponse = useRepondreTache();
  const [feuille, setFeuille] = useState<Tache | null>(null);
  const [faite, setFaite] = useState<Tache | null>(null); // dernière tâche cochée ici : elle peut se défaire
  const [occupe, setOccupe] = useState(false);
  if (!cfg) return null; // la garde de routes mène à la connexion

  const maintenant = new Date();
  const bassins = mj.bassins.filter((b) => !b.archive_le);
  const urgences = urgencesTriees(mj.urgences).map((u) => lireUrgence(u, mj.lus.find((l) => l.bassin === u.bassin)?.journee.saisi));
  const urgence = urgences[0];
  const tache = prochaineTache(mj.taches, maintenant);

  const ouvrir = (id: string) => router.push({ pathname: '/bassin/[id]', params: { id } });
  const saisir = (t: Tache) => {
    setFeuille(null);
    router.push({ pathname: t.id === 'releve-soir' ? '/bassin/[id]/bilan' : '/bassin/[id]/mesurer', params: { id: t.bassin, j: String(t.jour) } });
  };
  const repondre = async (t: Tache, r: Reponse) => {
    setFeuille(null);
    setOccupe(true);
    try {
      await envoyerReponse(t, r);
      setFaite(r.etat === 'fait' ? t : null);
    } finally {
      setTimeout(() => setOccupe(false), PAUSE_MS);
    }
  };

  const cartes = bassins
    .map((b: ResumeBassin) => {
      const u = urgences.find((x) => x.bassin === b.bassin);
      return { b, urgent: !!u, etat: etatBassin(b, u?.titre ?? null, retard.some((r) => r.bassin === b.bassin), mj.lus.some((l) => l.bassin === b.bassin)) };
    })
    .sort((x, y) => Number(y.urgent) - Number(x.urgent));

  const rien = !mj.chargement && !mj.erreur && bassins.length === 0;
  return (
    <Ecran
      titre="Accueil"
      entete={<EnteteAccueil prenom={moi?.nom} maintenant={maintenant} faites={mj.faites} total={mj.total} />}
      rafraichir={mj.rafraichir}
      enRafraichissement={mj.enRafraichissement}>
      <View style={styles.haut}>
        {/* Le vert de l'en-tête continue derrière la carte, et s'en va avec elle quand la page défile. */}
        <View style={[styles.fond, { backgroundColor: c.abysse }]} />
        {urgence ? (
          <CarteUrgence urgence={urgence} autres={urgences.length - 1} onVoir={() => ouvrir(urgence.bassin)} onAlertes={() => router.push('/notifications')} />
        ) : mj.erreur && !bassins.length ? (
          <Card><ErreurEcran onReessayer={mj.rafraichir}>
            {mj.erreur instanceof ErreurApi ? messageErreur(mj.erreur) : 'Pas de réseau, et aucune journée n’est encore gardée sur ce téléphone.'}
          </ErreurEcran></Card>
        ) : mj.chargement ? (
          <Card><Squelette lignes={3} /></Card>
        ) : rien ? (
          <Card><Vide
            titre="Aucun bassin pour l’instant"
            action={<Button testID="accueil-premier" titre="Créer mon bassin" icone={<I.Plus couleur={c.onAccent} taille={18} />} onPress={() => router.push('/nouveau')} />}>
            Décrivez votre bassin et vos poissons : vous recevrez les tâches de chaque jour.
          </Vide></Card>
        ) : tache ? (
          <CarteTache
            tache={tache} moment={momentTache(tache, maintenant)} occupe={occupe}
            onFait={() => (tache.cochable ? repondre(tache, { etat: 'fait', quantite: null }) : saisir(tache))}
            onActions={() => setFeuille(tache)}
          />
        ) : (
          <ToutEstFait total={mj.total} />
        )}
      </View>

      {faite && !urgence ? (
        <Button testID="accueil-defaire" genre="tertiaire" titre={`Annuler « ${faite.titre} »`} onPress={() => repondre(faite, { etat: 'defait' })} style={styles.defaire} />
      ) : null}
      {mj.ancien && mj.majLe ? <Discret>{`Pas de réseau. Données du téléphone, ${misAJour(mj.majLe, maintenant.getTime())}.`}</Discret> : null}
      {bassins.length ? (
        <>
          <Raccourcis bassins={bassins} />
          <MesBassins cartes={cartes} onOuvrir={ouvrir} />
        </>
      ) : null}

      <FeuilleTache tache={feuille} maintenant={maintenant} onRepondre={repondre} onFermer={() => setFeuille(null)} onSaisir={saisir} />
    </Ecran>
  );
}

const styles = StyleSheet.create({
  haut: { marginTop: -8, paddingTop: 16 },
  fond: { position: 'absolute', top: 0, start: -espace.pageMargin, end: -espace.pageMargin, height: 92, borderBottomStartRadius: rayon.radiusLg, borderBottomEndRadius: rayon.radiusLg },
  defaire: { marginVertical: -8, alignSelf: 'center' },
});
