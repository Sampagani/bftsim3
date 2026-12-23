/* Un projet de recherche (X02–X04) : code à donner aux éleveurs, fermes (alias seulement) et
 * leur accord, chercheurs du projet, journal des accès aux données, clôture. */
import { useQueryClient } from '@tanstack/react-query';
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Share, Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { quand } from '@/lib/format';
import { codeLisible, compterConsentements, etatConsentement, LIBELLE_CONSENTEMENT, phraseAcces } from '@/lib/recherche';
import { ajouterChercheur, cloreProjet, useProjet } from '@/recherche';
import { useEssais } from '@/simulations';
import { texte } from '@/theme';
import { Badge, Button, Card, Confirmer, Discret, ErreurEcran, Field, Filet, Info, Section, Squelette, T, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

const TON = { accepte: 'stable', attente: 'neutre', retire: 'vigilance' } as const;

export default function ProjetDetail() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const c = useCouleurs();
  const toast = useToast();
  const client = useQueryClient();
  const { projet, projets, fermes, membres, acces } = useProjet(id);
  const essais = useEssais(id);
  const [adresse, setAdresse] = useState('');
  const [ajout, setAjout] = useState(false);
  const [fauteAjout, setFauteAjout] = useState<string | null>(null);
  const [cloture, setCloture] = useState<'non' | 'demande' | 'envoi'>('non');
  const fermer = () => (router.canGoBack() ? router.back() : router.replace('/projets'));
  const responsable = !!membres.data?.find((m) => m.moi && m.role === 'responsable');
  const n = compterConsentements(fermes.data ?? []);

  const rafraichir = () => {
    void projets.refetch();
    void fermes.refetch();
    void membres.refetch();
    void acces.refetch();
    void essais.refetch();
  };

  if (projets.isPending) return <Ecran titre="Projet" retour={fermer}><Squelette lignes={4} /></Ecran>;
  if (projets.error) return <Ecran titre="Projet" retour={fermer}><ErreurEcran onReessayer={rafraichir}>{messageErreur(projets.error)}</ErreurEcran></Ecran>;
  if (!projet) return <Ecran titre="Projet" retour={fermer}><Vide titre="Projet introuvable">Il a peut-être été supprimé, ou vous n’en êtes plus membre.</Vide></Ecran>;

  const partagerCode = () =>
    Share.share({
      message: `Projet de recherche « ${projet.titre} » : pour y participer, ouvrez BFTSim, Profil, « Partage avec la recherche », et entrez le code ${codeLisible(projet.code)}. Vous choisissez ensuite si les mesures de votre ferme sont partagées, et vous pouvez retirer votre accord à tout moment.`,
    }).catch(() => undefined);

  const ajouter = async () => {
    setFauteAjout(null);
    setAjout(true);
    try {
      await ajouterChercheur(projet.id, adresse.trim());
      setAdresse('');
      await membres.refetch();
      toast('Chercheur ajouté');
    } catch (e) {
      setFauteAjout(messageErreur(e));
    } finally {
      setAjout(false);
    }
  };

  const clore = async () => {
    setCloture('envoi');
    try {
      await cloreProjet(projet.id);
      await client.invalidateQueries({ queryKey: ['recherche', 'projets'] });
      toast('Projet clos');
      setCloture('non');
    } catch (e) {
      setCloture('non');
      toast(messageErreur(e), { genre: 'erreur' });
    }
  };

  return (
    <Ecran titre={projet.titre} retour={fermer} rafraichir={rafraichir} enRafraichissement={projets.isRefetching || fermes.isRefetching}>
      {projet.objet ? <T>{projet.objet}</T> : null}
      {projet.clos_le ? <Info>Projet clos le {quand(projet.clos_le)} : plus aucune donnée ne peut être lue ni exportée.</Info> : null}

      <Card variante="info" style={{ gap: 8 }}>
        <Text style={[texte.labelLg, { color: c.onSecondaryContainer }]}>Code à donner aux éleveurs</Text>
        <Text testID="projet-code" selectable style={[texte.monoInput, { color: c.onSecondaryContainer, fontSize: 30, lineHeight: 38, letterSpacing: 2 }]}>{codeLisible(projet.code)}</Text>
        <Text style={[texte.bodyMd, { color: c.onSecondaryContainer }]}>
          L’éleveur l’entre dans Profil, « Partage avec la recherche ». Rien n’est partagé tant qu’il n’a pas accepté.
        </Text>
        {!projet.clos_le ? <Button testID="projet-partager-code" genre="secondaire" titre="Envoyer le code" onPress={partagerCode} /> : null}
      </Card>

      <Section>Fermes</Section>
      {fermes.isPending ? (
        <Squelette lignes={2} />
      ) : fermes.error ? (
        <ErreurEcran onReessayer={() => void fermes.refetch()}>{messageErreur(fermes.error)}</ErreurEcran>
      ) : !fermes.data?.length ? (
        <Discret>Aucune ferme n’a encore rejoint le projet.</Discret>
      ) : (
        <Card style={{ gap: 10 }}>
          <Text testID="projet-fermes-resume" style={[texte.titleMd, { color: c.onSurface }]}>
            {n.accepte} ferme{n.accepte > 1 ? 's' : ''} partage{n.accepte > 1 ? 'nt' : ''} · {n.attente} en attente · {n.retire} refus ou retrait
          </Text>
          <Filet />
          {fermes.data.map((f) => {
            const e = etatConsentement(f);
            return (
              <View key={f.alias} style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: 40 }} accessible accessibilityLabel={`Ferme ${f.alias} : ${LIBELLE_CONSENTEMENT[e]}`}>
                <Text style={[texte.monoMd, { color: c.onSurface, width: 72 }]}>{f.alias}</Text>
                <View style={{ flex: 1, gap: 2, alignItems: 'flex-start' }}>
                  <Badge ton={TON[e]}>{LIBELLE_CONSENTEMENT[e]}</Badge>
                  <Discret>rejoint le {quand(f.rejoint_le)}{f.decide_le ? ` · décidé le ${quand(f.decide_le)}` : ''}</Discret>
                </View>
              </View>
            );
          })}
          <Discret>Vous ne voyez qu’un alias par ferme : ni nom, ni téléphone, ni position.</Discret>
        </Card>
      )}
      <Button
        testID="projet-voir-donnees"
        titre={n.accepte ? 'Voir les données' : 'Aucune donnée partagée pour l’instant'}
        desactive={!n.accepte || !!projet.clos_le}
        icone={<I.Courbe couleur={n.accepte && !projet.clos_le ? c.onAccent : c.onSurfaceVariant} taille={18} />}
        onPress={() => router.push({ pathname: '/donnees', params: { projet: projet.id } })}
      />

      <Section>Essais</Section>
      {essais.isPending ? (
        <Squelette lignes={1} />
      ) : essais.error ? (
        <ErreurEcran onReessayer={() => void essais.refetch()}>{messageErreur(essais.error)}</ErreurEcran>
      ) : (
        <>
          {!essais.data?.length ? <Discret>Aucun essai : décrivez un protocole témoin / traité, puis analysez-le.</Discret> : null}
          {essais.data?.map((e) => (
            <Card key={e.id} onPress={() => router.push({ pathname: '/essai/[id]', params: { id: e.id } })} libelle={`Essai ${e.titre}`} style={{ gap: 2 }}>
              <Text style={[texte.titleMd, { color: c.onSurface }]}>{e.titre}</Text>
              <Discret>{e.temoins.length} témoin{e.temoins.length > 1 ? 's' : ''} · {e.traites.length} traité{e.traites.length > 1 ? 's' : ''} · jours {e.j_debut} à {e.j_fin}</Discret>
            </Card>
          ))}
          {!projet.clos_le ? (
            <Button testID="projet-nouvel-essai" titre="Nouvel essai" genre="secondaire" onPress={() => router.push({ pathname: '/essai/nouveau', params: { projet: projet.id } })} />
          ) : null}
        </>
      )}

      <Section>Chercheurs</Section>
      <Card style={{ gap: 8 }}>
        {(membres.data ?? []).map((m) => (
          <View key={m.nom + m.ajoute_le} style={{ flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: 36 }}>
            <T style={{ flex: 1 }}>{m.nom}{m.moi ? ' (vous)' : ''}</T>
            <Badge ton={m.role === 'responsable' ? 'stable' : 'neutre'}>{m.role === 'responsable' ? 'Responsable' : 'Chercheur'}</Badge>
          </View>
        ))}
        {membres.isPending ? <Squelette lignes={1} /> : null}
      </Card>
      {responsable && !projet.clos_le ? (
        <Card style={{ gap: 12 }}>
          <Field
            testID="projet-chercheur-adresse"
            libelle="Ajouter un chercheur"
            aide="adresse de son compte Google ; il doit avoir choisi le rôle chercheur"
            value={adresse}
            onChangeText={setAdresse}
            autoCapitalize="none"
            autoCorrect={false}
            keyboardType="email-address"
            erreur={fauteAjout}
          />
          <Button testID="projet-chercheur-ajouter" genre="secondaire" titre="Ajouter" onPress={ajouter} chargement={ajout} desactive={!adresse.includes('@')} />
        </Card>
      ) : null}

      <Section>Journal des accès</Section>
      <Discret>Chaque consultation ou export des données est noté. Les éleveurs voient les lignes qui concernent leur ferme.</Discret>
      {acces.isPending ? (
        <Squelette lignes={2} />
      ) : !acces.data?.length ? (
        <Discret>Aucun accès pour l’instant.</Discret>
      ) : (
        <Card style={{ gap: 8 }} >
          {acces.data.slice(0, 30).map((a, i) => (
            <View key={i} style={{ gap: 2 }}>
              <T>{phraseAcces(a)}</T>
              <Discret>{quand(a.le)} · {a.alias}</Discret>
            </View>
          ))}
        </Card>
      )}

      {responsable && !projet.clos_le ? (
        <>
          <Section>Fin du projet</Section>
          <Button testID="projet-clore" genre="tertiaire" titre="Clore le projet" onPress={() => setCloture('demande')} />
        </>
      ) : null}
      <Confirmer
        testID="projet-clore-dialogue"
        visible={cloture !== 'non'}
        titre="Clore ce projet ?"
        confirmer="Clore le projet"
        danger
        chargement={cloture === 'envoi'}
        onConfirmer={clore}
        onAnnuler={() => setCloture('non')}>
        Plus personne ne pourra lire ni exporter les données des fermes. Le journal des accès reste visible. On ne peut pas rouvrir un projet clos.
      </Confirmer>
    </Ecran>
  );
}
