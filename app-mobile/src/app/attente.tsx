/* F12 : « Données en attente » — chaque saisie de ce téléphone pas encore acceptée par le serveur,
 * par bassin, dans l'ordre où elle partira ; les refusées avec leur motif, « Corriger » et
 * « Abandonner » ; un bouton d'envoi ; l'heure du dernier envoi réussi. Ouvert depuis le bandeau. */
import { router } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { quand, quandHeure } from '@/lib/format';
import { donneesEnAttente, LigneAttente } from '@/lib/historique';
import { retourOu } from '@/lib/navigation';
import { useSession } from '@/session';
import { texte } from '@/theme';
import { Badge, Button, Card, Discret, Info, Section, Vide } from '@/ui/composants';
import { Ecran, useNomBassin } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

export default function Attente() {
  const c = useCouleurs();
  const { journal, enLigne, envoyerJournal, abandonner } = useSession();
  const nom = useNomBassin();
  const toast = useToast();
  const [envoi, setEnvoi] = useState(false);
  const d = donneesEnAttente(journal);
  const parBassin = new Map<string, LigneAttente[]>();
  for (const l of d.lignes) parBassin.set(l.bassin, [...(parBassin.get(l.bassin) ?? []), l]);

  const envoyer = async () => {
    setEnvoi(true);
    try {
      await envoyerJournal();
    } finally {
      setEnvoi(false);
    }
  };

  return (
    <Ecran titre="Données en attente" retour={() => retourOu(router)}>
      <Card variante="info" style={{ gap: 4 }}>
        <Text testID="attente-resume" style={[texte.titleLg, { color: c.onSecondaryContainer }]}>
          {d.attente ? `${d.attente} saisie${d.attente > 1 ? 's' : ''} à envoyer` : 'Tout est envoyé'}
          {d.refus ? ` · ${d.refus} refusée${d.refus > 1 ? 's' : ''}` : ''}
        </Text>
        <Text style={[texte.bodyMd, { color: c.onSecondaryContainer }]}>
          {enLigne ? 'Réseau disponible.' : 'Pas de réseau : tout est gardé sur ce téléphone et partira seul au retour du réseau.'}
        </Text>
        <Text testID="attente-dernier-envoi" style={[texte.bodyMd, { color: c.onSecondaryContainer }]}>
          {d.dernierEnvoi ? `Dernier envoi réussi : ${quand(new Date(d.dernierEnvoi).toISOString())}.` : 'Aucun envoi réussi depuis ce téléphone.'}
        </Text>
      </Card>
      {d.attente ? (
        <Button
          testID="attente-envoyer"
          titre={enLigne ? 'Envoyer maintenant' : 'En attente du réseau'}
          desactive={!enLigne}
          chargement={envoi}
          onPress={envoyer}
        />
      ) : null}

      {!d.lignes.length ? (
        <Vide titre="Rien en attente" action={<Button genre="secondaire" titre="Retour à ma journée" onPress={() => router.replace('/journee')} />}>
          Toutes les saisies de ce téléphone sont arrivées sur le serveur.
        </Vide>
      ) : null}

      {[...parBassin].map(([bassin, lignes]) => (
        <View key={bassin} style={{ gap: 8 }}>
          <Section>{nom(bassin)}</Section>
          {lignes.map((l) => (
            <View key={l.uuid} testID={`attente-${l.uuid}`} style={{ backgroundColor: l.statut === 'refusee' ? c.vigilanceContainer : c.surfaceContainer, borderRadius: 16, padding: 14, gap: 4 }}>
              <View style={{ flexDirection: 'row', justifyContent: 'space-between', gap: 8 }}>
                <Text style={[texte.titleLg, { color: c.onSurface, flex: 1 }]}>{l.titre}</Text>
                <Text style={[texte.monoMd, { color: c.onSurfaceVariant }]}>J{l.jour} · {quandHeure(l.quand)}</Text>
              </View>
              <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{l.detail}</Text>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                <Badge ton={l.statut === 'refusee' ? 'vigilance' : 'neutre'}>{l.statut === 'refusee' ? 'Refusée' : 'En attente'}</Badge>
              </View>
              {l.motif ? (
                <>
                  <Text style={[texte.bodyMd, { color: c.onVigilanceContainer }]}>Motif du serveur : {l.motif}</Text>
                  <View style={{ flexDirection: 'row', gap: 8, flexWrap: 'wrap' }}>
                    <Button
                      genre="secondaire"
                      titre="Corriger"
                      testID={`attente-corriger-${l.uuid}`}
                      onPress={() => router.push({ pathname: '/bassin/[id]/mesurer', params: { id: l.bassin, j: String(l.jour) } })}
                    />
                    <Button
                      genre="tertiaire"
                      titre="Abandonner"
                      testID={`attente-abandonner-${l.uuid}`}
                      onPress={async () => {
                        await abandonner(l.uuid);
                        toast('Saisie abandonnée', { genre: 'info' });
                      }}
                    />
                  </View>
                </>
              ) : null}
            </View>
          ))}
        </View>
      ))}
      {d.lignes.length ? <Info>Les saisies partent par lots de 50, dans l’ordre. Une coupure arrête l’envoi ; il reprend là où il s’était arrêté, sans rien envoyer deux fois.</Info> : null}
      <Discret>Les saisies acceptées par le serveur sont dans l’historique de chaque bassin.</Discret>
    </Ecran>
  );
}
