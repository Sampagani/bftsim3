/* Ma journée (étape 6, prompt 10) : urgences de tous les bassins en tête, puis les tâches du jour
 * rangées par moment et par bassin, avec la progression. Hors ligne : dernière journée connue + journal. */
import { router, useLocalSearchParams } from 'expo-router';
import { Pressable, View } from 'react-native';

import { ErreurApi } from '@/api';
import { messageErreur } from '@/lib/erreurs';
import { dateLongue } from '@/lib/format';
import { bilanMisEnAvant, MOMENTS, misAJour, Tache, texteProgression } from '@/lib/maJournee';
import { useMaJournee } from '@/maJournee';
import { useEnRetard } from '@/retard';
import { useSession } from '@/session';
import { texte } from '@/theme';
import { Button, Card, Discret, ErreurEcran, ProgressBar, Section, Squelette, T, Urgence, Vide, Vigilance } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { TacheCarte } from '@/ui/tacheCarte';
import { useCouleurs } from '@/ui/theme';

/** Date du téléphone « AAAA-MM-JJ » (pas l'UTC : juste après minuit, ce serait la veille). */
function isoLocal(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

function ouvrir(bassin: string, j?: number) {
  router.push({ pathname: '/bassin/[id]', params: j === undefined ? { id: bassin } : { id: bassin, j: String(j) } });
}

export default function Journee() {
  const c = useCouleurs();
  const { cfg, cocherTache } = useSession();
  const mj = useMaJournee();
  const retard = useEnRetard(true);
  // Aperçus en dev seulement (H07, H05) : ?apercu=vide|erreur, ?heure=18.
  const p = useLocalSearchParams<{ apercu?: string; heure?: string }>();
  const apercu = __DEV__ ? p.apercu : undefined;
  const maintenant = new Date();
  if (__DEV__ && p.heure) maintenant.setHours(Number(p.heure));

  if (!cfg) return null;

  const erreur = apercu === 'erreur' ? new ErreurApi(500, 'Le serveur ne répond pas.') : mj.erreur;
  const vide = apercu === 'vide' || (!mj.chargement && !erreur && mj.total === 0 && mj.urgences.length === 0);
  const taches = apercu ? [] : mj.taches;
  const soir = bilanMisEnAvant(maintenant);
  // Le bilan du soir (écran complet à l'étape 9) : le relevé du soir du premier bassin pas encore fait.
  const releve = taches.find((t) => t.id === 'releve-soir' && !t.faite) ?? taches.find((t) => t.id === 'releve-soir');
  const bilan = releve ? (
    <Button
      testID="journee-bilan"
      genre={soir ? 'principal' : 'secondaire'}
      titre={releve.faite ? 'Bilan du soir fait' : 'Bilan du soir'}
      onPress={() => ouvrir(releve.bassin, releve.jour)}
    />
  ) : null;
  const action = (t: Tache) => (t.cochable ? () => cocherTache(t.bassin, t.jour, t.id, !t.faite) : () => ouvrir(t.bassin, t.jour));

  return (
    <Ecran titre="Ma journée" rafraichir={mj.rafraichir} enRafraichissement={mj.enRafraichissement}>
      <View style={{ gap: 6 }}>
        <T style={[texte.titleLg, { textTransform: 'capitalize' }]}>{dateLongue(isoLocal(maintenant))}</T>
        {mj.total > 0 && !apercu ? (
          <>
            <View testID="journee-progression">
              <T style={texte.bodyLg}>{texteProgression(mj.faites, mj.total)}</T>
            </View>
            <ProgressBar part={mj.faites / mj.total} />
          </>
        ) : null}
        {mj.majLe && !apercu ? <Discret>{misAJour(mj.majLe, maintenant.getTime())}</Discret> : null}
      </View>

      {/* H02 : urgences en tête, avant tout le reste. */}
      {apercu ? null : mj.urgences.map((u, i) => (
        <Pressable key={`${u.bassin}-${i}`} testID="journee-urgence" onPress={() => ouvrir(u.bassin)} accessibilityRole="button" accessibilityLabel={`Urgence ${u.nom} : ${u.texte}. Ouvrir le bassin`}>
          <Urgence titre={u.nom}>{u.texte}</Urgence>
        </Pressable>
      ))}

      {mj.ancien && !apercu ? <Vigilance titre="Données du téléphone">Pas de réseau : voici la dernière journée connue et vos saisies.</Vigilance> : null}
      {soir ? bilan : null}

      {erreur && (apercu || mj.total === 0) ? (
        <ErreurEcran onReessayer={mj.rafraichir}>
          {erreur instanceof ErreurApi ? messageErreur(erreur) : 'Pas de réseau, et aucune journée n’est encore gardée sur ce téléphone.'}
        </ErreurEcran>
      ) : null}
      {mj.chargement && !apercu ? <Squelette lignes={4} /> : null}
      {vide && !erreur ? (
        <Vide titre="Aucune tâche aujourd’hui" action={<Button genre="secondaire" titre="Voir mes bassins" onPress={() => router.navigate('/bassins')} />}>
          {mj.bassins.length ? 'Aucun bassin n’est en cycle aujourd’hui.' : 'Créez un bassin : son plan donnera les tâches de chaque jour.'}
        </Vide>
      ) : null}

      {retard.length > 0 && !apercu ? (
        <Vigilance titre={`${retard.length} bassin${retard.length > 1 ? 's' : ''} en retard`}>
          Relevé d’hier incomplet : {retard.map((r) => `${r.nom} (${r.manquants.join(', ')})`).join(' ; ')}.
        </Vigilance>
      ) : null}

      {MOMENTS.map((m) => {
        const ts = taches.filter((t) => t.moment === m.cle);
        if (!ts.length) return null;
        const faites = ts.filter((t) => t.faite).length;
        return (
          <View key={m.cle} style={{ gap: 10 }}>
            <View style={{ flexDirection: 'row', alignItems: 'baseline', justifyContent: 'space-between' }}>
              <Section>{m.titre}</Section>
              <Discret>{faites} / {ts.length}</Discret>
            </View>
            {ts.map((t) => (
              <TacheCarte key={`${t.bassin}-${t.id}`} tache={t} onCocher={action(t)} onOuvrir={() => ouvrir(t.bassin, t.jour)} />
            ))}
          </View>
        );
      })}

      {mj.rappels.length > 0 && !apercu ? (
        <Card variante="info">
          {mj.rappels.map((r, i) => (
            <T key={i} style={{ color: c.onSecondaryContainer }}>{r.nom} : {r.texte}</T>
          ))}
        </Card>
      ) : null}
      {!soir ? bilan : null}
    </Ecran>
  );
}
