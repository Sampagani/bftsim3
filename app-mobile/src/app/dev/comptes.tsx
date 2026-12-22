/* Aperçu de l'étape 3 (comptes et rôles) : les morceaux des écrans Google (compléter, profil),
 * qui ne s'ouvrent pas en web sans projet Supabase réglé. Seulement en développement. */
import { Redirect, router } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { exemple, numeroInternational, numeroLisible, Pays, PAYS } from '@/lib/telephone';
import { Role, ROLES } from '@/supabase';
import { texte } from '@/theme';
import { Button, Card, Choix, Confirmer, Discret, Field, Section, StatusChip, T, Vigilance } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { ConfirmerSortie } from '@/ui/sortie';
import { useCouleurs } from '@/ui/theme';

const CHOIX_PAYS: [Pays, string][] = [['DZ', `${PAYS.DZ.nom} +${PAYS.DZ.indicatif}`], ['TN', `${PAYS.TN.nom} +${PAYS.TN.indicatif}`], ['autre', 'Autre pays']];
const CHOIX_ROLES: [Exclude<Role, 'admin'>, string][] = [['eleveur', ROLES.eleveur], ['technicien', ROLES.technicien], ['chercheur', ROLES.chercheur]];

export default function ApercuComptes() {
  const c = useCouleurs();
  const [pays, setPays] = useState<Pays>('DZ');
  const [saisie, setSaisie] = useState('0551 23 45 67');
  const [role, setRole] = useState<Exclude<Role, 'admin'>>('chercheur');
  const [dialogue, setDialogue] = useState<'sortie' | 'suppression' | null>(null);
  if (!__DEV__) return <Redirect href="/" />;

  let lu: string;
  try {
    lu = numeroLisible(numeroInternational(saisie, pays));
  } catch (e) {
    lu = e instanceof Error ? e.message : String(e);
  }

  return (
    <Ecran titre="Comptes et rôles" retour={() => router.back()} repere="DEV">
      <Vigilance titre="Vous avez été déconnecté">Ce code d’accès n’est plus valable. Demandez-en un nouveau à votre conseiller.</Vigilance>

      <Section>Compléter : téléphone</Section>
      <Card style={{ gap: 14 }}>
        <Choix libelle="Pays" options={CHOIX_PAYS} valeur={pays} onChange={(k) => setPays(k as Pays)} />
        <Field libelle="Numéro de téléphone" aide="un code vous sera envoyé par SMS" placeholder={exemple(pays)} value={saisie} onChangeText={setSaisie} keyboardType="phone-pad" />
        <Text style={[texte.monoMd, { color: c.onSurface }]}>{lu}</Text>
        <Button genre="fonce" titre="Recevoir le code par SMS" onPress={() => undefined} />
      </Card>

      <Section>Profil : rôle</Section>
      <Card style={{ flexDirection: 'row', alignItems: 'center', gap: 14 }}>
        <View style={{ width: 56, height: 56, borderRadius: 28, backgroundColor: c.secondaryContainer, alignItems: 'center', justifyContent: 'center' }}>
          <Text style={[texte.headlineMd, { color: c.secondary }]}>A</Text>
        </View>
        <View style={{ flex: 1, gap: 2 }}>
          <T style={texte.titleMd}>Amina Ben Salah</T>
          <Discret>Ferme des Oliviers</Discret>
        </View>
        <StatusChip etat="stable">{ROLES[role]}</StatusChip>
      </Card>
      <Card style={{ gap: 12 }}>
        <Choix libelle="Je suis" options={CHOIX_ROLES} valeur={role} onChange={(k) => setRole(k as Exclude<Role, 'admin'>)} />
        <Discret>Le rôle chercheur ouvre les outils de recherche. Il ne donne accès aux données d’une ferme qu’avec l’accord de cette ferme.</Discret>
      </Card>

      <Section>Compte</Section>
      <Button genre="secondaire" titre="Se déconnecter" icone={<I.Sortie couleur={c.onSurface} taille={18} />} onPress={() => setDialogue('sortie')} />
      <Button genre="tertiaire" titre="Supprimer mon compte" icone={<I.Poubelle couleur={c.secondary} taille={18} />} onPress={() => setDialogue('suppression')} />

      <ConfirmerSortie visible={dialogue === 'sortie'} attente={3} google onConfirmer={() => setDialogue(null)} onAnnuler={() => setDialogue(null)} />
      <Confirmer visible={dialogue === 'suppression'} titre="Supprimer votre compte ?" confirmer="Supprimer définitivement" danger onConfirmer={() => setDialogue(null)} onAnnuler={() => setDialogue(null)}>
        Votre profil, votre téléphone, votre photo et votre lien avec la ferme seront effacés. Les bassins, les mesures et les photos de la ferme restent à la ferme. Cette action ne peut pas être annulée.
      </Confirmer>
    </Ecran>
  );
}
