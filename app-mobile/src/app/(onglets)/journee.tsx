/* Ma journée (étape 6, prompt 10) : urgences de tous les bassins en tête, puis les tâches du jour
 * rangées par moment et par bassin, avec la progression. Hors ligne : dernière journée connue + journal. */
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Pressable, View } from 'react-native';

import { ErreurApi } from '@/api';
import { messageErreur } from '@/lib/erreurs';
import { dateLongue } from '@/lib/format';
import { bilanMisEnAvant, enRetard, heurePlusTard, MOMENTS, misAJour, Tache, texteProgression } from '@/lib/maJournee';
import { useMaJournee } from '@/maJournee';
import { useEnRetard } from '@/retard';
import { hhmm } from '@/lib/rappels';
import { demanderPermission } from '@/notifications';
import { useSession } from '@/session';
import { texte } from '@/theme';
import { Button, Card, Discret, ErreurEcran, ProgressBar, Section, Squelette, T, Urgence, Vide, Vigilance } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { FeuilleTache, Reponse } from '@/ui/feuilleTache';
import { TacheCarte } from '@/ui/tacheCarte';
import { useToast } from '@/ui/toast';
import { vibrer } from '@/vibrer';
import { useCouleurs } from '@/ui/theme';

/** Date du téléphone « AAAA-MM-JJ » (pas l'UTC : juste après minuit, ce serait la veille). */
function isoLocal(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

function ouvrir(bassin: string, j?: number) {
  router.push({ pathname: '/bassin/[id]', params: j === undefined ? { id: bassin } : { id: bassin, j: String(j) } });
}

function mesurer(bassin: string, j: number) {
  router.push({ pathname: '/bassin/[id]/mesurer', params: { id: bassin, j: String(j) } });
}

export default function Journee() {
  const c = useCouleurs();
  const { cfg, agirTache } = useSession();
  const toast = useToast();
  const [feuille, setFeuille] = useState<Tache | null>(null);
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
  // Bilan du soir (L01) : celui du premier bassin dont le relevé du soir n'est pas encore fait.
  const releve = taches.find((t) => t.id === 'releve-soir' && !t.faite) ?? taches.find((t) => t.id === 'releve-soir');
  const bilan = releve ? (
    <Button
      testID="journee-bilan"
      genre={soir ? 'principal' : 'secondaire'}
      titre={releve.faite ? 'Bilan du soir fait' : 'Bilan du soir'}
      onPress={() => router.push({ pathname: '/bassin/[id]/bilan', params: { id: releve.bassin, j: String(releve.jour) } })}
    />
  ) : null;
  // J01–J06 : chaque réponse est une nouvelle entrée du journal, suivie d'un retour au toucher et d'un toast.
  const repondre = async (t: Tache, r: Reponse) => {
    setFeuille(null);
    const base = { tache: t.id };
    if (r.etat === 'fait') {
      await agirTache(t.bassin, t.jour, { ...base, etat: 'fait', quantite: r.quantite ?? t.quantite, unite: t.unite });
      vibrer();
      toast(`${t.titre} : fait`);
    } else if (r.etat === 'defait') {
      await agirTache(t.bassin, t.jour, { ...base, etat: 'defait' });
      vibrer('leger');
      toast(`${t.titre} : à faire`, { genre: 'info' });
    } else if (r.etat === 'plus_tard') {
      const jusqu = heurePlusTard(r.choix, new Date());
      await agirTache(t.bassin, t.jour, { ...base, etat: 'plus_tard', jusqu_a: jusqu });
      vibrer('leger');
      toast(`${t.titre} : rappel à ${hhmm(jusqu)}`, { genre: 'info' });
      // K04 : la permission des rappels n'est demandée qu'ici, au premier « Plus tard ».
      void demanderPermission();
    } else {
      await agirTache(t.bassin, t.jour, { ...base, etat: 'annule', motif: r.motif });
      vibrer('leger');
      toast(`${t.titre} : annulée (${r.motif})`, { genre: 'info' });
    }
  };
  const action = (t: Tache) => (t.cochable ? () => repondre(t, t.faite ? { etat: 'defait' } : { etat: 'fait', quantite: null }) : () => mesurer(t.bassin, t.jour));

  return (
    <Ecran titre="Ma journée" rafraichir={mj.rafraichir} enRafraichissement={mj.enRafraichissement}>
      <View style={{ gap: 6 }}>
        <T style={[texte.titleLg, { textTransform: 'capitalize' }]}>{dateLongue(isoLocal(maintenant))}</T>
        {mj.total > 0 && !apercu ? (
          <>
            <View testID="journee-progression">
              <T style={texte.bodyLg}>{texteProgression(mj.faites, mj.total)}</T>
            </View>
            <ProgressBar part={mj.faites / mj.total} libelle="Tâches du jour faites" />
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

      {mj.ancien && !apercu ? (
        <View testID="journee-hors-ligne">
          <Vigilance titre="Données du téléphone">
            {mj.locales.length
              ? 'Pas de réseau : la journée est construite sur le téléphone à partir du plan gardé, avec vos saisies.'
              : 'Pas de réseau : voici la dernière journée connue et vos saisies.'}
          </Vigilance>
        </View>
      ) : null}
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
              <TacheCarte
                key={`${t.bassin}-${t.id}`} tache={t} enRetard={enRetard(t, maintenant)}
                onCocher={action(t)} onOuvrir={() => ouvrir(t.bassin, t.jour)} onActions={() => setFeuille(t)}
              />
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
      <FeuilleTache
        tache={feuille} maintenant={maintenant} onRepondre={repondre} onFermer={() => setFeuille(null)}
        onSaisir={(t) => { setFeuille(null); mesurer(t.bassin, t.jour); }}
      />
    </Ecran>
  );
}
