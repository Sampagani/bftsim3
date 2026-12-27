/* À propos (U07, V04, V05, B09) : version, limites du plan, export de ses données, dernières erreurs. */
import Constants from 'expo-constants';
import { router } from 'expo-router';
import { useEffect, useState } from 'react';
import { Platform, Text, View } from 'react-native';

import { appel, EntreeRecue, ResumeBassin } from '@/api';
import { erreursNotees, viderErreurs } from '@/journalErreurs';
import { messageErreur } from '@/lib/erreurs';
import { csvMesDonnees } from '@/lib/exportDonnees';
import { fusionner } from '@/lib/historique';
import type { ErreurNotee } from '@/lib/journalErreurs';
import { retourOu } from '@/lib/navigation';
import { nomFichier } from '@/lib/recherche';
import { API_APP } from '@/lib/versionApi';
import { partagerTexte } from '@/partageFichier';
import { useCfg, useSession } from '@/session';
import { texte } from '@/theme';
import { Button, Card, Discret, Info, Section, T } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

export default function APropos() {
  const c = useCouleurs();
  const cfg = useCfg();
  const { journal } = useSession();
  const toast = useToast();
  const [erreurs, setErreurs] = useState<ErreurNotee[]>([]);
  const [voirErreurs, setVoirErreurs] = useState(false);
  const [export_, setExport] = useState(false);
  useEffect(() => { void erreursNotees().then(setErreurs); }, []);

  const version = Constants.expoConfig?.version ?? '?';

  const exporter = async () => {
    setExport(true);
    try {
      let bassins: string[] = [];
      try {
        bassins = (await appel<ResumeBassin[]>(cfg, '/bassins?archives=true')).map((b) => b.bassin);
      } catch {
        bassins = [...new Set(journal.map((e) => e.bassin))]; // hors ligne : saisies de ce téléphone seulement
      }
      const parBassin = await Promise.all(bassins.map(async (b) => {
        const serveur = await appel<EntreeRecue[]>(cfg, `/bassins/${encodeURIComponent(b)}/journal`).catch(() => []);
        return { bassin: b, lignes: fusionner(serveur, journal, b) };
      }));
      await partagerTexte(nomFichier('bftsim-mes-donnees', new Date().toISOString().slice(0, 10)), csvMesDonnees(parBassin), 'text/csv', 'Exporter mes données');
      toast('Fichier de vos données prêt');
    } catch (e) {
      toast(messageErreur(e), { genre: 'erreur' });
    } finally {
      setExport(false);
    }
  };

  return (
    <Ecran titre="À propos" retour={() => retourOu(router)}>
      <Card style={{ gap: 4 }}>
        <Text testID="apropos-version" style={[texte.titleLg, { color: c.onSurface }]}>BFTSim {version}</Text>
        <Discret>API {API_APP} · {Platform.OS === 'web' ? 'version web' : Platform.OS === 'ios' ? 'iPhone' : 'Android'}</Discret>
      </Card>

      <Section>Ce que fait l’app</Section>
      <Info>
        Le plan d’élevage est une aide, pas une garantie. Il vient d’un modèle (croissance, azote, oxygène, floc) qui n’est
        pas encore validé sur votre ferme : vos mesures servent à le vérifier et à le recaler. En cas de doute, une mesure
        réelle et l’avis de votre conseiller passent avant le plan.
      </Info>
      <T>Des alertes suivent vos mesures : oxygène, ammoniac, nitrite, nitrate, pH, alcalinité, température, MES et morts du jour. Les seuils sont prudents ; celui des morts (0,5 % du stock en un jour) est un repère de ferme.</T>
      <Button testID="apropos-limites" genre="secondaire" titre="Ce que le modèle ne sait pas" onPress={() => router.push('/limites')} />
      <Button testID="apropos-references" genre="secondaire" titre="Sources scientifiques" onPress={() => router.push('/references')} />

      <Section>Vos données</Section>
      <T>Un fichier CSV avec toutes vos saisies : mesures, tâches, bilans et messages, bassin par bassin.</T>
      <Button testID="apropos-exporter" genre="secondaire" titre={export_ ? 'Préparation…' : 'Exporter mes données'} desactive={export_} onPress={() => void exporter()} />

      <Section>Erreurs récentes</Section>
      <Discret>{erreurs.length ? `${erreurs.length} erreur${erreurs.length > 1 ? 's' : ''} gardée${erreurs.length > 1 ? 's' : ''} sur ce téléphone (200 au plus). Utile à votre conseiller en cas de problème.` : 'Aucune erreur notée.'}</Discret>
      {erreurs.length ? (
        <View style={{ gap: 8 }}>
          <Button testID="apropos-voir-erreurs" genre="secondaire" titre={voirErreurs ? 'Masquer' : 'Voir les erreurs'} onPress={() => setVoirErreurs((v) => !v)} />
          {voirErreurs ? erreurs.slice(0, 50).map((e, i) => (
            <View key={i} style={{ backgroundColor: c.surfaceContainer, borderRadius: 12, padding: 12, gap: 2 }}>
              <Text style={[texte.monoMd, { color: c.onSurfaceVariant }]}>{e.quand.slice(0, 16).replace('T', ' ')} · {e.source}</Text>
              <Text style={[texte.bodyMd, { color: c.onSurface }]}>{e.message}</Text>
            </View>
          )) : null}
          <Button testID="apropos-vider-erreurs" genre="tertiaire" titre="Effacer la liste" onPress={() => void viderErreurs().then(() => setErreurs([]))} />
        </View>
      ) : null}
    </Ecran>
  );
}
