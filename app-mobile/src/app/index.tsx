import { router, useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { Pressable, Text, View } from 'react-native';

import { ErreurApi, lireAvecCache, Moi, ResumeBassin } from '@/api';
import { messageErreur } from '@/lib/erreurs';
import { useSession } from '@/session';
import { texte } from '@/theme';
import { Button, Card, Discret, ErreurEcran, Squelette, StatusChip, Vide, Vigilance } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { ConfirmerSortie } from '@/ui/sortie';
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
  const { cfg, attente, deconnecter } = useSession();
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
      // 401 et 403 « non relié » : la session et la garde de routes s'en chargent (B04).
      setErreur(e instanceof ErreurApi ? messageErreur(e) : 'Pas de réseau, et rien n’est encore gardé sur ce téléphone.');
    }
  }, [cfg]);

  useFocusEffect(
    useCallback(() => {
      charger();
    }, [charger]),
  );

  if (!cfg) return null; // la garde de routes mène à la connexion

  const quitter = async () => {
    setConfirmerSortie(false);
    await deconnecter();
  };

  return (
    <Ecran
      titre={moi?.ferme ?? 'Vos bassins'}
      rafraichir={async () => { setRafraichi(true); await charger(); setRafraichi(false); }}
      enRafraichissement={rafraichi}
      droite={
        cfg.google ? (
          <Pressable testID="accueil-profil" onPress={() => router.push('/profil')} accessibilityRole="button" accessibilityLabel="Mon profil et ma ferme" hitSlop={8} style={{ width: 48, height: 48, alignItems: 'center', justifyContent: 'center' }}>
            <I.Personne couleur={c.onSurfaceVariant} />
          </Pressable>
        ) : (
          <Pressable testID="accueil-sortie" onPress={() => setConfirmerSortie(true)} accessibilityRole="button" accessibilityLabel="Changer de code d’accès" hitSlop={8} style={{ width: 48, height: 48, alignItems: 'center', justifyContent: 'center' }}>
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
      <ConfirmerSortie visible={confirmerSortie} attente={attente.length} google={false} onConfirmer={quitter} onAnnuler={() => setConfirmerSortie(false)} />
    </Ecran>
  );
}
