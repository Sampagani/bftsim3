/* Partage avec la recherche, côté éleveur (X03, X04, X19) : rejoindre un projet par son code,
 * accepter ou retirer le partage (refusé par défaut), voir ce qui est partagé et ce qui ne l'est
 * jamais, quitter un projet, et le journal de qui a consulté les données de la ferme. */
import { useQueryClient } from '@tanstack/react-query';
import { router } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { quand } from '@/lib/format';
import { codeValide, etatConsentement, LIBELLE_CONSENTEMENT, normaliserCode, phraseAcces } from '@/lib/recherche';
import { deciderConsentement, quitterProjet, rechercheDispo, rejoindreProjet, useAccesAMesFermes, useParticipations, type Participation } from '@/recherche';
import { useSession } from '@/session';
import { lireFerme } from '@/supabase';
import { texte } from '@/theme';
import { Badge, Button, Card, Confirmer, Discret, ErreurEcran, Field, Info, Section, Squelette, T } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

const TON = { accepte: 'stable', attente: 'neutre', retire: 'vigilance' } as const;
const PARTAGE = ['Mesures du jour (oxygène, température, pH, ammoniac, nitrites, MES, poids…)', 'Fiche du bassin (volume, densité, aliment, carbone, probiotique)', 'Nombre de tâches faites, reportées ou annulées'];
const JAMAIS = ['Votre nom, votre téléphone, votre adresse e-mail', 'Le nom et la position de la ferme', 'Les remarques et les photos'];

export default function Partage() {
  const c = useCouleurs();
  const { cfg } = useSession();
  const toast = useToast();
  const client = useQueryClient();
  const google = !!cfg?.google && rechercheDispo;
  const part = useParticipations(google);
  const acces = useAccesAMesFermes(google);
  const [code, setCode] = useState('');
  const [vu, setVu] = useState(false);
  const [faute, setFaute] = useState<string | null>(null);
  const [envoi, setEnvoi] = useState<string | null>(null);
  const [aQuitter, setAQuitter] = useState<Participation | null>(null);
  const fermer = () => (router.canGoBack() ? router.back() : router.replace('/profil'));
  const relire = () => client.invalidateQueries({ queryKey: ['partage'] });

  const rejoindre = async () => {
    setVu(true);
    if (!codeValide(code)) return;
    setFaute(null);
    setEnvoi('rejoindre');
    try {
      const ferme = await lireFerme();
      if (!ferme) throw new Error('Votre compte n’est relié à aucune ferme.');
      await rejoindreProjet(code, ferme.id);
      setCode('');
      setVu(false);
      await relire();
      toast('Projet rejoint : rien n’est partagé tant que vous n’acceptez pas');
    } catch (e) {
      setFaute(messageErreur(e));
    } finally {
      setEnvoi(null);
    }
  };

  const decider = async (p: Participation, oui: boolean) => {
    setEnvoi(p.projet_id + (oui ? ':oui' : ':non'));
    try {
      await deciderConsentement(p.projet_id, p.ferme_id, oui);
      await relire();
      toast(oui ? 'Partage accepté' : 'Partage retiré : plus aucune nouvelle lecture');
    } catch (e) {
      toast(messageErreur(e), { genre: 'erreur' });
    } finally {
      setEnvoi(null);
    }
  };

  const quitter = async () => {
    if (!aQuitter) return;
    setEnvoi('quitter');
    try {
      await quitterProjet(aQuitter.projet_id, aQuitter.ferme_id);
      await relire();
      toast('Vous avez quitté le projet');
      setAQuitter(null);
    } catch (e) {
      toast(messageErreur(e), { genre: 'erreur' });
    } finally {
      setEnvoi(null);
    }
  };

  if (!google) {
    return (
      <Ecran titre="Partage avec la recherche" retour={fermer}>
        <Info>
          {rechercheDispo
            ? 'Le partage avec un projet de recherche demande un compte Google relié à la ferme : il garde la trace de qui accepte, et de qui lit les données.'
            : 'Le partage avec la recherche demande la connexion Google (Supabase), qui n’est pas réglée dans cette version de l’app.'}
        </Info>
        <CeQuiEstPartage />
      </Ecran>
    );
  }

  return (
    <Ecran titre="Partage avec la recherche" retour={fermer} rafraichir={() => void relire()} enRafraichissement={part.isRefetching}>
      <T>Des chercheurs peuvent vous demander de partager les mesures de vos bassins pour un projet. C’est vous qui décidez, projet par projet, et vous pouvez retirer votre accord à tout moment.</T>

      <Section>Rejoindre un projet</Section>
      <Card style={{ gap: 12 }}>
        <Field
          testID="partage-code"
          libelle="Code du projet"
          aide="8 caractères, donnés par le chercheur"
          value={code}
          onChangeText={(t) => setCode(normaliserCode(t).slice(0, 8))}
          autoCapitalize="characters"
          autoCorrect={false}
          placeholder="3F2A9C1B"
          nombreSaisi
          erreur={faute ?? (vu && !codeValide(code) ? 'Le code a 8 caractères (chiffres et lettres A à F).' : null)}
          onSubmitEditing={rejoindre}
        />
        <Button testID="partage-rejoindre" titre="Rejoindre" onPress={rejoindre} chargement={envoi === 'rejoindre'} desactive={!code} />
      </Card>

      <Section>Mes projets</Section>
      {part.isPending ? (
        <Squelette lignes={2} />
      ) : part.error ? (
        <ErreurEcran onReessayer={() => void part.refetch()}>{messageErreur(part.error)}</ErreurEcran>
      ) : !part.data?.length ? (
        <Discret>Votre ferme ne participe à aucun projet.</Discret>
      ) : (
        part.data.map((p) => {
          const e = etatConsentement(p);
          return (
            <Card key={p.projet_id + p.ferme_id} style={{ gap: 8 }}>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                <T style={[texte.titleMd, { flex: 1 }]} lignes={2}>{p.titre}</T>
                {p.clos ? <Badge>Clos</Badge> : null}
              </View>
              <Discret>Responsable : {p.responsable} · {p.ferme}</Discret>
              {p.objet ? <T>{p.objet}</T> : null}
              <View testID={`partage-etat-${p.projet_id}`} style={{ alignItems: 'flex-start' }}>
                <Badge ton={TON[e]}>{LIBELLE_CONSENTEMENT[e]}</Badge>
              </View>
              {p.decide_le ? <Discret>Décidé le {quand(p.decide_le)}</Discret> : null}
              {!p.clos ? (
                p.accorde ? (
                  <Button testID={`partage-retirer-${p.projet_id}`} genre="secondaire" titre="Retirer mon accord" onPress={() => decider(p, false)} chargement={envoi === p.projet_id + ':non'} />
                ) : (
                  <Button testID={`partage-accepter-${p.projet_id}`} titre="Accepter le partage" onPress={() => decider(p, true)} chargement={envoi === p.projet_id + ':oui'} />
                )
              ) : null}
              <Button testID={`partage-quitter-${p.projet_id}`} genre="tertiaire" titre="Quitter le projet" onPress={() => setAQuitter(p)} />
            </Card>
          );
        })
      )}

      <CeQuiEstPartage />

      <Section>Qui a consulté mes données</Section>
      {acces.isPending ? (
        <Squelette lignes={2} />
      ) : acces.error ? (
        <ErreurEcran onReessayer={() => void acces.refetch()}>{messageErreur(acces.error)}</ErreurEcran>
      ) : !acces.data?.length ? (
        <Discret>Personne n’a encore consulté les données de votre ferme.</Discret>
      ) : (
        <Card style={{ gap: 10 }}>
          {acces.data.map((a) => (
            <View key={a.id} style={{ gap: 2 }} testID={`partage-acces-${a.id}`}>
              <Text style={[texte.bodyLg, { color: c.onSurface }]}>{phraseAcces(a)}</Text>
              <Discret>{quand(a.le)} · projet « {a.projet_titre} »</Discret>
            </View>
          ))}
        </Card>
      )}

      <Confirmer
        testID="partage-quitter-dialogue"
        visible={!!aQuitter}
        titre="Quitter ce projet ?"
        confirmer="Quitter le projet"
        danger
        chargement={envoi === 'quitter'}
        onConfirmer={quitter}
        onAnnuler={() => setAQuitter(null)}>
        Le projet ne pourra plus lire les données de votre ferme. Le journal des accès passés reste visible ici.
      </Confirmer>
    </Ecran>
  );
}

function CeQuiEstPartage() {
  return (
    <>
      <Section>Ce qui est partagé</Section>
      <Card style={{ gap: 6 }}>
        {PARTAGE.map((t) => <T key={t}>• {t}</T>)}
        <Discret>Chaque ferme et chaque bassin reçoivent un alias (F-3A2B/B1) : le chercheur ne sait pas qui vous êtes.</Discret>
      </Card>
      <Section>Ce qui n’est jamais partagé</Section>
      <Card style={{ gap: 6 }}>
        {JAMAIS.map((t) => <T key={t}>• {t}</T>)}
      </Card>
    </>
  );
}
