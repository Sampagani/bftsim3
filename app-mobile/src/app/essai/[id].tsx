/* Un essai contrôlé (X12, X13) : protocole, puis analyse calculée par le serveur sur les mesures des
 * fermes consentantes (moyenne par bassin sur la fenêtre, différence traité − témoin, intervalle de
 * confiance à 95 % de Welch). Chaque analyse est notée au journal des accès des fermes. */
import { useQueryClient } from '@tanstack/react-query';
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { nombre, quand } from '@/lib/format';
import { conclusion, ecartLisible, type AnalyseEssai } from '@/lib/simulations';
import { useDictionnaire } from '@/recherche';
import { supprimerEssai, useAnalyse, useEssai } from '@/simulations';
import { texte } from '@/theme';
import { Button, Card, Confirmer, Discret, ErreurEcran, Filet, Info, Section, Squelette, T, ValueGrid, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

export default function EssaiDetail() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const c = useCouleurs();
  const toast = useToast();
  const client = useQueryClient();
  const essai = useEssai(id);
  const dico = useDictionnaire();
  const [analyser, setAnalyser] = useState(false);
  const analyse = useAnalyse(essai.data, analyser);
  const [suppr, setSuppr] = useState<'non' | 'demande' | 'envoi'>('non');
  const fermer = () => (router.canGoBack() ? router.back() : router.replace('/projets'));

  if (essai.isPending) return <Ecran titre="Essai" retour={fermer}><Squelette lignes={4} /></Ecran>;
  if (essai.error) return <Ecran titre="Essai" retour={fermer}><ErreurEcran onReessayer={() => void essai.refetch()}>{messageErreur(essai.error)}</ErreurEcran></Ecran>;
  const e = essai.data;
  if (!e) return <Ecran titre="Essai" retour={fermer}><Vide titre="Essai introuvable">Il a peut-être été supprimé.</Vide></Ecran>;
  const info = dico.data?.find((x) => x.variable === e.variable);
  const unite = info?.unite ?? '';

  const supprimer = async () => {
    setSuppr('envoi');
    try {
      await supprimerEssai(e.id);
      await client.invalidateQueries({ queryKey: ['recherche', 'essais', e.projet_id] });
      toast('Essai supprimé');
      fermer();
    } catch (x) {
      toast(messageErreur(x), { genre: 'erreur' });
      setSuppr('non');
    }
  };

  return (
    <Ecran titre="Essai" retour={fermer}>
      <Card style={{ gap: 6 }}>
        <Text testID="essai-titre-lu" style={[texte.titleLg, { color: c.onSurface }]}>{e.titre}</Text>
        <Discret>créé {quand(e.cree_le)}</Discret>
        {e.traitement ? <T>{e.traitement}</T> : null}
        <Filet />
        <ValueGrid
          lignes={[
            ['Grandeur', info ? `${info.libelle}${unite ? ` (${unite})` : ''}` : e.variable],
            ['Fenêtre', `jours ${e.j_debut} à ${e.j_fin}`],
            ['Témoins', e.temoins.join(', ')],
            ['Traités', e.traites.join(', ')],
            ...(e.mesures_prevues ? [['Mesures prévues', e.mesures_prevues] as [string, string]] : []),
          ]}
        />
      </Card>

      <Section>Analyse</Section>
      {!analyser ? (
        <Card style={{ gap: 10 }}>
          <T>Le serveur relit les mesures des bassins de l’essai ; l’accès sera noté au journal de chaque ferme.</T>
          <Button testID="essai-analyser" titre="Analyser l’essai" onPress={() => setAnalyser(true)} />
        </Card>
      ) : analyse.isPending ? (
        <Squelette lignes={4} />
      ) : analyse.error ? (
        <ErreurEcran onReessayer={() => void analyse.refetch()}>{messageErreur(analyse.error)}</ErreurEcran>
      ) : (
        <Resultat a={analyse.data} unite={unite} />
      )}

      <Button testID="essai-supprimer" titre="Supprimer l’essai" genre="tertiaire" onPress={() => setSuppr('demande')} />
      <Confirmer
        visible={suppr !== 'non'}
        titre="Supprimer cet essai ?"
        confirmer="Supprimer"
        danger
        chargement={suppr === 'envoi'}
        onConfirmer={() => void supprimer()}
        onAnnuler={() => setSuppr('non')}>
        Le protocole est effacé ; les mesures des fermes ne changent pas.
      </Confirmer>
    </Ecran>
  );
}

function Resultat({ a, unite }: { a: AnalyseEssai; unite: string }) {
  const c = useCouleurs();
  const u = unite ? ` ${unite}` : '';
  const g = (x: AnalyseEssai['temoin']) =>
    x.moyenne === null || x.moyenne === undefined ? '—' : `${nombre(x.moyenne, 2)}${u}${x.ecart_type !== null && x.ecart_type !== undefined ? ` ± ${nombre(x.ecart_type, 2)}` : ''} · ${x.n} bassins`;
  return (
    <>
      <Info>{conclusion(a, unite)}</Info>
      <Card style={{ gap: 4 }}>
        <ValueGrid
          lignes={[
            ['Témoins', g(a.temoin)],
            ['Traités', g(a.traite)],
            ['Différence', a.difference !== null && a.difference !== undefined ? `${a.difference > 0 ? '+' : '−'}${nombre(Math.abs(a.difference), 2)}${u} (${ecartLisible(a.difference_pct)})` : '—'],
            ['Intervalle à 95 %', a.ic95 ? `${nombre(a.ic95[0], 2)} à ${nombre(a.ic95[1], 2)}${u}` : '—'],
            ['p (Welch)', a.p !== null && a.p !== undefined ? (a.p < 0.001 ? '< 0,001' : nombre(a.p, 3)) : '—'],
          ]}
        />
      </Card>
      <Section>Moyenne par bassin</Section>
      <Card style={{ gap: 6 }}>
        {Object.entries(a.bassins).map(([b, m]) => (
          <View key={b} style={{ flexDirection: 'row', gap: 10 }}>
            <Text style={[texte.monoMd, { color: c.onSurface, flex: 1 }]}>{b}</Text>
            <Text style={[texte.monoMd, { color: c.onSurface }]}>{m === null || m === undefined ? 'pas de mesure' : `${nombre(m, 2)}${u}`}</Text>
          </View>
        ))}
        <Discret>Moyenne des mesures de chaque bassin entre les jours {a.j_debut} et {a.j_fin}.</Discret>
      </Card>
    </>
  );
}
