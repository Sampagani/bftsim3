/* Écrans simples d'un bassin (plan, courbes) : en-tête fixe et contenu, une fois la fiche lue. */
import { router, useLocalSearchParams } from 'expo-router';
import { ReactNode } from 'react';

import { ErreurApi, ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { retourOu } from '@/lib/navigation';
import { Chargement, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { EnteteFixe } from '@/ui/enteteFixe';

export function PageBassin({ titre, children }: { titre: string; children: (info: ResumeBassin) => ReactNode }) {
  const { id } = useLocalSearchParams<{ id: string }>();
  const lecture = useLecture<ResumeBassin>(`/bassins/${encodeURIComponent(id)}`);
  const info = lecture.donnees ?? null;
  return (
    <Ecran titre={titre} entete={<EnteteFixe titre={titre} repere={info?.nom} retour={() => retourOu(router)} />}>
      {info ? children(info) : lecture.erreur ? (
        <Urgence titre="Problème">{lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau, et ce bassin n’a pas encore été ouvert sur ce téléphone.'}</Urgence>
      ) : <Chargement />}
    </Ecran>
  );
}
