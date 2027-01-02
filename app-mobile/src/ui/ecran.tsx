/* Squelette d'un écran : barre du haut, bandeau du journal (réseau, attente, refus), contenu qui défile. */
import { useQueryClient } from '@tanstack/react-query';
import { router, usePathname } from 'expo-router';
import { ReactNode, useState } from 'react';
import { KeyboardAvoidingView, RefreshControl, ScrollView, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import type { ResumeBassin } from '../api';
import { refusees } from '../lib/journal';
import { cleLecture } from '../requetes';
import { useSession } from '../session';
import { espace } from '../theme';
import { BandeauJournal } from './bandeauJournal';
import { espaceDuRole } from '../lib/navigation';
import { IconesDuHaut } from './cloche';
import { Fleche, Fleches } from './fleches';
import { AppBar } from './composants';
import { useCouleurs } from './theme';

/** Nom d'un bassin d'après le cache des lectures, sans relire le serveur (bandeau, données en attente). */
export function useNomBassin(): (id: string) => string {
  const { cfg } = useSession();
  const client = useQueryClient();
  return (id: string) => {
    const serveur = cfg?.serveur ?? '';
    const liste = client.getQueryData<ResumeBassin[]>(cleLecture(serveur, '/bassins'));
    return liste?.find((b) => b.bassin === id)?.nom ?? client.getQueryData<ResumeBassin>(cleLecture(serveur, `/bassins/${encodeURIComponent(id)}`))?.nom ?? id;
  };
}

export function Ecran({ titre, retour, repere, droite, children, rafraichir, enRafraichissement, large, entete, pied, page, fleches, onglets }: {
  titre: string;
  /** X20 : contenu jusqu'à 1200 de large (deux colonnes sur tablette et web), au lieu de 640. */
  large?: boolean;
  retour?: () => void;
  repere?: string;
  droite?: ReactNode;
  children: ReactNode;
  rafraichir?: () => void;
  enRafraichissement?: boolean;
  /** Remplace la barre du haut (en-tête d'un formulaire par étapes). */
  entete?: ReactNode;
  /** Boutons fixes en bas : toujours visibles, le contenu défile au-dessus. */
  pied?: ReactNode;
  /** Écran d'onglet : la barre du bas réserve déjà la zone sûre, et son rond dépasse de 23 sur le contenu. */
  onglets?: boolean;
  /** Change à chaque étape : le contenu repart du haut. */
  page?: string;
  /** Pages successives : flèches rondes sur les bords, fixes pendant que le contenu défile. */
  fleches?: { precedent: Fleche | null; suivant: Fleche | null };
}) {
  const c = useCouleurs();
  const insets = useSafeAreaInsets();
  const bas = onglets ? 0 : insets.bottom;
  const { cfg, role, enLigne, journal, compteJournal, envoyerJournal, abandonner } = useSession();
  const [envoi, setEnvoi] = useState(false);
  const nom = useNomBassin();
  const ici = usePathname();
  const surAttente = ici === '/attente';
  // Alertes et réglages restent en haut de tous les écrans du fermier, une fois connecté.
  const icones = cfg && espaceDuRole(role) === 'eleveur' && ici !== '/completer' ? <IconesDuHaut /> : undefined;
  const refus = refusees(journal).map((e) => ({
    uuid: e.uuid,
    titre: `${nom(e.bassin)}, jour ${e.jour}`,
    motif: e.refus ?? '',
  }));
  return (
    <View style={{ flex: 1, backgroundColor: c.surface }}>
      {entete ?? <AppBar titre={titre} retour={retour} repere={repere} droite={droite ?? icones} />}
      {cfg ? (
        <BandeauJournal
          enLigne={enLigne}
          attente={compteJournal.attente}
          refus={refus}
          envoiEnCours={envoi}
          onEnvoyer={async () => {
            setEnvoi(true);
            await envoyerJournal().finally(() => setEnvoi(false));
          }}
          onCorriger={(uuid) => {
            const e = journal.find((x) => x.uuid === uuid);
            if (e) router.push({ pathname: '/bassin/[id]/mesurer', params: { id: e.bassin, j: String(e.jour) } });
          }}
          onAbandonner={abandonner}
          onDetails={surAttente ? undefined : () => router.push('/attente')}
        />
      ) : null}
      {/* D04 : « padding » aussi sur Android : l'app est bord à bord, la fenêtre ne se redimensionne plus pour le clavier (guide Expo « Keyboard handling »). */}
      <KeyboardAvoidingView style={{ flex: 1 }} behavior="padding">
        <View style={{ flex: 1 }}>
          <ScrollView
            key={page}
            keyboardShouldPersistTaps="handled"
            refreshControl={rafraichir ? <RefreshControl refreshing={!!enRafraichissement} onRefresh={rafraichir} tintColor={c.secondary} /> : undefined}
            contentContainerStyle={{ paddingHorizontal: espace.pageMargin, paddingTop: 8, paddingBottom: pied ? espace.gutterLg : espace.section + bas, gap: espace.gutterLg, maxWidth: large ? 1200 : 640, width: '100%', alignSelf: 'center' }}>
            {children}
          </ScrollView>
          {fleches ? <Fleches {...fleches} /> : null}
        </View>
        {pied ? (
          <View style={{ flexDirection: 'row', gap: 12, paddingHorizontal: espace.pageMargin, paddingTop: 8, paddingBottom: onglets ? 34 : 12 + bas, maxWidth: 640, width: '100%', alignSelf: 'center' }}>
            {pied}
          </View>
        ) : null}
      </KeyboardAvoidingView>
    </View>
  );
}
