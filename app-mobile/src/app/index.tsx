import { Redirect, router, useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { Pressable, Text, View } from 'react-native';

import { COMPTE_NON_RELIE, ErreurApi, lireAvecCache, Moi, ResumeBassin } from '@/api';
import { useSession } from '@/session';
import { texte } from '@/theme';
import { Button, Card, Confirmer, Discret, ErreurEcran, Squelette, StatusChip, Vide, Vigilance } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

function etatBassin(b: ResumeBassin): { texte: string; etat?: 'stable' | 'vigilance' | 'urgence'; puce?: string } {
  const d = b.fiche.duree_j;
  const quand = b.jour < 0 ? `démarre dans ${-b.jour} j` : b.jour >= d ? 'cycle terminé' : `jour ${b.jour} sur ${d}`;
  const st = b.plan?.statut;
  if (st === 'calcul' || !st) return { texte: quand, etat: 'vigilance', puce: 'plan en calcul' };
  if (st === 'echec') return { texte: quand, etat: 'urgence', puce: 'plan en échec' };
  return { texte: quand, etat: 'stable', puce: 'plan prêt' };
}

export default function Bassins() {
  const c = useCouleurs();
  const { cfg, accueilVu, deconnecter } = useSession();
  const [moi, setMoi] = useState<Moi | null>(null);
  const [liste, setListe] = useState<ResumeBassin[] | null>(null);
  const [ancien, setAncien] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);
  const [rafraichi, setRafraichi] = useState(false);
  const [confirmerSortie, setConfirmerSortie] = useState(false);

  const charger = useCallback(async () => {
    if (!cfg) return;
    setErreur(null);
    try {
      const [m, l] = await Promise.all([lireAvecCache<Moi>(cfg, '/moi'), lireAvecCache<ResumeBassin[]>(cfg, '/bassins')]);
      setMoi(m.donnees);
      setListe(l.donnees);
      setAncien(m.ancien || l.ancien);
    } catch (e) {
      if (e instanceof ErreurApi && e.statut === 401) {
        await deconnecter();
        router.replace('/connexion');
        return;
      }
      if (e instanceof ErreurApi && e.statut === 403 && e.message === COMPTE_NON_RELIE) {
        router.replace('/lier');
        return;
      }
      setErreur(e instanceof ErreurApi ? e.message : 'Pas de réseau, et rien n’est encore gardé sur ce téléphone.');
    }
  }, [cfg, deconnecter]);

  useFocusEffect(
    useCallback(() => {
      charger();
    }, [charger]),
  );

  if (!cfg) return <Redirect href={accueilVu ? '/connexion' : '/bienvenue'} />;

  const quitter = async () => {
    setConfirmerSortie(false);
    await deconnecter();
    router.replace('/connexion');
  };

  return (
    <Ecran
      titre={moi?.ferme ?? 'Vos bassins'}
      rafraichir={async () => { setRafraichi(true); await charger(); setRafraichi(false); }}
      enRafraichissement={rafraichi}
      droite={
        cfg.google ? (
          <Pressable onPress={() => router.push('/profil')} accessibilityRole="button" accessibilityLabel="Mon profil et ma ferme" hitSlop={8} style={{ width: 48, height: 48, alignItems: 'center', justifyContent: 'center' }}>
            <I.Personne couleur={c.onSurfaceVariant} />
          </Pressable>
        ) : (
          <Pressable onPress={() => setConfirmerSortie(true)} accessibilityRole="button" accessibilityLabel="Changer de code d’accès" hitSlop={8} style={{ width: 48, height: 48, alignItems: 'center', justifyContent: 'center' }}>
            <I.Sortie couleur={c.onSurfaceVariant} />
          </Pressable>
        )
      }>
      {erreur && liste === null ? <ErreurEcran onReessayer={charger}>{erreur}</ErreurEcran> : null}
      {erreur && liste !== null ? <Vigilance titre="Mise à jour impossible">{erreur}</Vigilance> : null}
      {ancien ? <Vigilance titre="Données du téléphone">Pas de réseau : voici les dernières données connues.</Vigilance> : null}
      {liste === null && !erreur ? <Squelette /> : null}
      {liste?.length === 0 ? <Vide titre="Aucun bassin pour l’instant">Créez le premier : le serveur calculera le plan complet du cycle.</Vide> : null}
      {liste?.map((b) => {
        const e = etatBassin(b);
        return (
          <Card key={b.bassin} onPress={() => router.push({ pathname: '/bassin/[id]', params: { id: b.bassin } })} libelle={`${b.nom}, ${e.texte}, ${e.puce}`}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
              <View style={{ flex: 1 }}>
                <Text style={[texte.titleLg, { color: c.onSurface }]}>{b.nom}</Text>
                <Discret>{e.texte}</Discret>
              </View>
              {e.etat ? <StatusChip etat={e.etat}>{e.puce}</StatusChip> : null}
            </View>
          </Card>
        );
      })}
      {liste ? <Button titre="Nouveau bassin" icone={<I.Plus couleur={c.onAccent} taille={18} />} onPress={() => router.push('/nouveau')} /> : null}
      <Confirmer
        visible={confirmerSortie}
        titre="Changer de code d’accès ?"
        confirmer="Changer de code"
        danger
        onConfirmer={quitter}
        onAnnuler={() => setConfirmerSortie(false)}>
        Il faudra entrer à nouveau un code. Les saisies pas encore envoyées au serveur seront effacées de ce téléphone.
      </Confirmer>
    </Ecran>
  );
}
