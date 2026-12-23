/* Réglages (roue dentée du Profil) : rappels, partage, affichage, à propos, compte.
 * Le Profil ne garde que la fiche de la personne. */
import { router } from 'expo-router';
import { useState } from 'react';

import { messageErreur } from '@/lib/erreurs';
import { espaceDuRole, retourOu } from '@/lib/navigation';
import { useSession } from '@/session';
import { reglerSoleil, useSoleil } from '@/soleil';
import { Button, Card, Confirmer, Discret, Interrupteur, Section, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { ConfirmerSortie } from '@/ui/sortie';
import { useCouleurs } from '@/ui/theme';

export default function Reglages() {
  const c = useCouleurs();
  const { cfg, role, compteJournal, deconnecter, supprimerCompte } = useSession();
  const soleil = useSoleil();
  const attente = compteJournal.attente + compteJournal.refus;
  const [dialogue, setDialogue] = useState<'sortie' | 'suppression' | null>(null);
  const [occupe, setOccupe] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);
  const google = !!cfg?.google;
  const eleveur = espaceDuRole(role) !== 'chercheur';

  return (
    <Ecran titre="Réglages" retour={() => retourOu(router)}>
      {erreur ? <Urgence titre="Pas fait">{erreur}</Urgence> : null}
      {eleveur ? (
        <>
          <Section>Rappels</Section>
          <Button testID="profil-rappels" genre="secondaire" titre="Rappels et notifications" icone={<I.Cloche couleur={c.onSurface} taille={18} />} onPress={() => router.push('/rappels')} />
          <Section>Recherche</Section>
          <Button testID="profil-partage" genre="secondaire" titre="Partage avec la recherche" icone={<I.Dossier couleur={c.onSurface} taille={18} />} onPress={() => router.push('/partage')} />
        </>
      ) : null}

      <Section>Affichage</Section>
      <Card style={{ gap: 6 }}>
        <Interrupteur libelle="Mode plein soleil" valeur={soleil} onChange={(v) => void reglerSoleil(v)} />
        <Discret>Fond blanc, textes noirs et traits plus épais : plus lisible dehors.</Discret>
      </Card>
      <Button testID="profil-apropos" genre="secondaire" titre="À propos, mes données" icone={<I.Livre couleur={c.onSurface} taille={18} />} onPress={() => router.push('/a-propos')} />

      <Section>Compte</Section>
      <Button testID="profil-sortie" genre="secondaire" titre={google ? 'Se déconnecter' : 'Changer de code d’accès'} icone={<I.Sortie couleur={c.onSurface} taille={18} />} onPress={() => setDialogue('sortie')} />
      {google ? (
        <Button testID="profil-supprimer" genre="tertiaire" titre="Supprimer mon compte" icone={<I.Poubelle couleur={c.secondary} taille={18} />} onPress={() => setDialogue('suppression')} />
      ) : null}

      <ConfirmerSortie
        visible={dialogue === 'sortie'}
        attente={attente}
        google={google}
        onAnnuler={() => setDialogue(null)}
        onConfirmer={async () => {
          setDialogue(null);
          await deconnecter();
        }}
      />
      <Confirmer
        visible={dialogue === 'suppression'}
        titre="Supprimer votre compte ?"
        confirmer="Supprimer définitivement"
        danger
        chargement={occupe}
        testID="suppression"
        onAnnuler={() => setDialogue(null)}
        onConfirmer={async () => {
          setOccupe(true);
          try {
            await supprimerCompte();
          } catch (e) {
            setErreur(messageErreur(e));
          } finally {
            setOccupe(false);
            setDialogue(null);
          }
        }}>
        {`Votre profil, votre téléphone, votre photo et votre lien avec la ferme seront effacés. Les bassins, les mesures et les photos de la ferme restent à la ferme.${attente ? ` ${attente} saisie(s) pas encore envoyée(s) seront perdues.` : ''} Cette action ne peut pas être annulée.`}
      </Confirmer>
    </Ecran>
  );
}
