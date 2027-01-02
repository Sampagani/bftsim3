/* Page d'un bassin : jour du cycle, alertes, consignes et raccourcis. Mesures, plan et courbes ont leur écran. */
import { Image } from 'expo-image';
import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { Text, View } from 'react-native';

import { appel, ErreurApi, Recalage, ResumeBassin } from '@/api';
import { photosBassin } from '@/images';
import { useLecture } from '@/lecture';
import { notifierMaintenant } from '@/notifications';
import { relireBassin } from '@/requetes';
import { retourOu } from '@/lib/navigation';
import { useSession } from '@/session';
import { rayon, texte } from '@/theme';
import { Button, Card, Chargement, Confirmer, Discret, ProgressBar, Urgence, Vigilance } from '@/ui/composants';
import { AFaire } from '@/ui/bassin/AFaire';
import { JourEntete } from '@/ui/bassin/JourEntete';
import { Raccourci, Raccourcis } from '@/ui/bassin/Raccourcis';
import { Ecran } from '@/ui/ecran';
import { EnteteFixe } from '@/ui/enteteFixe';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

export default function Bassin() {
  // j : jour à ouvrir (tâche d'un autre jour).
  const { id, j: jLien } = useLocalSearchParams<{ id: string; j?: string }>();
  const c = useCouleurs();
  const { cfg, role } = useSession();
  const toast = useToast();
  // B08 : tant que le plan est en calcul, relu toutes les 2 s (avancement en direct) (refetchInterval, plus de setTimeout).
  const lecture = useLecture<ResumeBassin>(`/bassins/${encodeURIComponent(id)}`, {
    refetchInterval: (d) => (d && (!d.plan || d.plan.statut === 'calcul') ? 2000 : false),
  });
  const info = lecture.donnees ?? null;
  const [jChoisi, setJ] = useState<number | null>(jLien !== undefined && /^\d+$/.test(jLien) ? Number(jLien) : null);
  const j = jChoisi ?? (info ? Math.max(0, Math.min(info.jour, info.fiche.duree_j - 1)) : null);
  const [faute, setFaute] = useState<string | null>(null);
  const erreur = faute ?? (lecture.erreur ? (lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau, et ce bassin n’a pas encore été ouvert sur ce téléphone.') : null);

  const p = info?.plan;
  // Quand le calcul se termine, relire aussi le plan, le résultat et la journée (gardés en cache sinon).
  const statut = p?.statut;
  const statutAvant = useRef(statut);
  useEffect(() => {
    if (cfg && statutAvant.current === 'calcul' && statut && statut !== 'calcul') {
      void relireBassin(cfg.serveur, id);
      if (statut === 'pret') {
        toast('Plan du cycle prêt.');
        void notifierMaintenant('Plan prêt', `Le plan de ${info?.nom ?? 'votre bassin'} est calculé.`, `/bassin/${encodeURIComponent(id)}`).catch(() => undefined);
      } else if (statut === 'echec') toast('Le calcul du plan a échoué.', { genre: 'erreur' });
    }
    statutAvant.current = statut;
  }, [statut, cfg, id, toast, info?.nom]);
  // I09 : relancer seulement un plan en échec (un plan prêt est figé : le serveur répond 409), après confirmation.
  const [aConfirmer, setAConfirmer] = useState(false);
  const [relance, setRelance] = useState(false);
  const relancer = async () => {
    if (!cfg) return;
    setRelance(true);
    try {
      await appel(cfg, `/bassins/${encodeURIComponent(id)}/plan`, { method: 'POST' });
      setFaute(null);
      await lecture.rafraichir();
    } catch (e) {
      setFaute(e instanceof ErreurApi ? e.message : 'Pas de réseau : réessayez quand le réseau revient.');
    } finally {
      setRelance(false);
      setAConfirmer(false);
    }
  };

  // R12 : fin du cycle. Le serveur archive (n'efface pas) : le bassin quitte la liste, ses données restent.
  const peutArchiver = role === 'eleveur' || role === 'admin';
  const [aArchiver, setAArchiver] = useState(false);
  const [archivage, setArchivage] = useState(false);
  const archiver = async () => {
    if (!cfg) return;
    setArchivage(true);
    try {
      await appel(cfg, `/bassins/${encodeURIComponent(id)}`, { method: 'DELETE' });
      await relireBassin(cfg.serveur, id);
      toast('Bassin archivé : ses données sont gardées', { genre: 'succes' });
      setAArchiver(false);
      retourOu(router);
    } catch (e) {
      setFaute(e instanceof ErreurApi ? e.message : 'Pas de réseau : archivez quand le réseau revient.');
      setAArchiver(false);
    } finally {
      setArchivage(false);
    }
  };

  // R10 : assez de mesures réelles → proposer le recalage ; le responsable donne son accord, l'administrateur cale.
  const recal = useLecture<Recalage>(peutArchiver ? `/bassins/${encodeURIComponent(id)}/recalage` : null);
  const [demande, setDemande] = useState(false);
  const demanderRecalage = async () => {
    if (!cfg) return;
    setDemande(true);
    try {
      await appel(cfg, `/bassins/${encodeURIComponent(id)}/recalage`, { method: 'POST' });
      await recal.rafraichir();
      toast('Demande envoyée : le conseiller va caler le modèle', { genre: 'succes' });
    } catch (e) {
      toast(e instanceof ErreurApi ? e.message : 'Pas de réseau : réessayez plus tard.', { genre: 'erreur' });
    } finally {
      setDemande(false);
    }
  };
  const r = recal.donnees;

  const pret = p?.statut === 'pret';
  const params = { id, ...(j === null ? {} : { j: String(j) }) };
  const ico = (I_: typeof I.Livre) => <I_ couleur={c.secondary} taille={24} />;
  const raccourcis: Raccourci[] = [
    { cle: 'bilan', titre: 'Bilan du soir', icone: ico(I.Livre), onPress: () => router.push({ pathname: '/bassin/[id]/bilan', params }) },
    { cle: 'historique', titre: 'Historique', icone: ico(I.Horloge), onPress: () => router.push({ pathname: '/bassin/[id]/historique', params: { id } }) },
    ...(pret
      ? [
          { cle: 'courbes', titre: 'Courbes', icone: ico(I.Courbe), onPress: () => router.push({ pathname: '/bassin/[id]/courbes', params: { id } }) },
          { cle: 'plan', titre: 'Le plan', icone: ico(I.Cible), onPress: () => router.push({ pathname: '/bassin/[id]/plan', params: { id } }) },
          { cle: 'resultat', titre: 'Résultat prévu', icone: ico(I.Poisson), onPress: () => router.push({ pathname: '/bassin/[id]/resultat', params: { id } }) },
        ]
      : []),
    ...(peutArchiver ? [{ cle: 'archiver', titre: 'Fin du cycle', icone: ico(I.Dossier), onPress: () => setAArchiver(true) }] : []),
  ];
  const duree = info?.fiche.duree_j ?? 0;

  return (
    <Ecran
      titre={info?.nom ?? 'Bassin'}
      entete={
        <EnteteFixe titre={info?.nom ?? 'Bassin'} retour={() => retourOu(router)}>
          {info && j !== null ? (
            <JourEntete j={j} duree={duree} miseEnEau={info.fiche.mise_en_eau} setJ={setJ} />
          ) : null}
        </EnteteFixe>
      }
      pied={info ? <Button testID="detail-mesurer" titre="Mesurer" icone={<I.Goutte couleur={c.onAccent} taille={20} />} onPress={() => router.push({ pathname: '/bassin/[id]/mesurer', params })} style={{ flex: 1 }} /> : undefined}>
      {erreur ? <Urgence titre="Problème">{erreur}</Urgence> : null}
      {!info && !erreur ? <Chargement /> : null}
      {info && (!p || p.statut === 'calcul') ? (
        <Card style={{ gap: 12, paddingTop: 10 }}>
          <Image source={photosBassin.bassin} style={{ height: 130, marginHorizontal: -10, borderRadius: rayon.radiusMd }} contentFit="cover" transition={200} accessible={false} />
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
            <Text accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface, flex: 1 }]}>Votre plan est en calcul</Text>
            <Text testID="plan-avancement" style={[texte.bigNumber, { color: c.onSurface }]}>{`${Math.round((p?.progression ?? 0) * 100)} %`}</Text>
          </View>
          <ProgressBar part={p?.progression ?? 0} libelle="Calcul du plan" />
          <Text style={[texte.bodyLg, { color: c.onSurfaceVariant }]}>{p?.message || 'Simulation du cycle, jour après jour.'}</Text>
          <Discret>Un message s’affiche quand le plan est prêt. Les repas et les consignes arrivent ensuite ici.</Discret>
        </Card>
      ) : null}
      {p?.statut === 'echec' ? (
        <>
          <Vigilance titre="Plan en échec">{p.message ?? 'Le calcul du plan a échoué.'}</Vigilance>
          <Button testID="plan-relancer" genre="fonce" titre="Relancer le calcul" onPress={() => setAConfirmer(true)} />
        </>
      ) : null}
      {info && j !== null ? <AFaire key={`${j}-${statut ?? 'aucun'}`} bassin={info.bassin} j={j} aujourdhui={j === info.jour} planPret={pret} /> : null}
      {info ? <Raccourcis liste={raccourcis} /> : null}
      {info && r?.pret ? (
        <Card variante="info" style={{ gap: 10 }}>
          <Text style={[texte.titleLg, { color: c.onSecondaryContainer }]}>Caler le modèle sur ce bassin</Text>
          <Discret>{r.texte} Le conseiller fait le calage ; le prochain plan en tiendra compte.</Discret>
          {r.demande_le ? (
            <Discret>Demande envoyée le {new Date(r.demande_le).toLocaleDateString('fr-FR')} : en attente du conseiller.</Discret>
          ) : (
            <Button testID="detail-recalage-demander" genre="fonce" titre="Demander le recalage" chargement={demande} onPress={demanderRecalage} />
          )}
        </Card>
      ) : null}
      <Confirmer
        visible={aArchiver}
        titre="Archiver ce bassin ?"
        confirmer="Archiver"
        danger
        chargement={archivage}
        onConfirmer={archiver}
        onAnnuler={() => setAArchiver(false)}
        testID="archiver">
        Le bassin quitte la liste et la journée. Rien n’est effacé : plan, mesures et bilans restent sur le serveur et dans « Exporter mes données ». Le même nom pourra servir au prochain cycle.
      </Confirmer>
      <Confirmer
        visible={aConfirmer}
        titre="Relancer le plan ?"
        confirmer="Relancer le calcul"
        danger
        chargement={relance}
        onConfirmer={relancer}
        onAnnuler={() => setAConfirmer(false)}
        testID="relancer">
        Un nouveau calcul du plan de référence démarre, avec la fiche du bassin et le calage actuel de la ferme. Vos mesures sont gardées. Le calcul prend environ une minute.
      </Confirmer>
    </Ecran>
  );
}
