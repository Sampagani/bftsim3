/* Onglet « Courbes » du détail d'un bassin : prévu contre mesuré, grandeur au choix. */
import { useState } from 'react';
import { Text, View } from 'react-native';

import { Comparaison, ErreurApi, RepereSeuil } from '@/api';
import { useLecture } from '@/lecture';
import { fenetre, Periode } from '@/lib/courbe';
import { avecUnite, nombre } from '@/lib/format';
import { texte } from '@/theme';
import { Card, Chargement, Choix, Discret, StatusChip, Urgence } from '@/ui/composants';
import { Courbe } from '@/ui/courbe';
import { useCouleurs } from '@/ui/theme';

const COURBES: [string, string][] = [
  ['poids_moyen', 'Poids'], ['aliment_kg', 'Aliment'], ['o2', 'O₂'], ['tan', 'TAN'], ['no2', 'Nitrite'],
  ['no3', 'Nitrate'], ['tss', 'MES'], ['alk', 'Alcalinité'], ['ph', 'pH'], ['temp', 'Temp.'],
];
const UNITES: Record<string, string> = {
  poids_moyen: 'g', aliment_kg: 'kg/j', o2: 'mg/L', tan: 'mg N/L', no2: 'mg N/L', no3: 'mg N/L', tss: 'mg/L', alk: 'mg CaCO₃/L', ph: '', temp: '°C',
};

const PERIODES: [Periode, string][] = [['7', '7 jours'], ['30', '30 jours'], ['tout', 'Tout le cycle']];

export function OngletCourbes({ bassin, jour }: { bassin: string; jour: number }) {
  const c = useCouleurs();
  const lecture = useLecture<Comparaison>(`/bassins/${encodeURIComponent(bassin)}/comparaison`);
  const r = lecture.donnees ?? null;
  const [choix, setChoix] = useState('poids_moyen');
  const [periode, setPeriode] = useState<Periode>('tout');
  // Seuils d'alerte du serveur (`/api/reperes`) : bande ombrée sur la courbe.
  const reperes = useLecture<Record<string, RepereSeuil>>('/reperes').donnees ?? {};
  const erreur = lecture.erreur ? (lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau.') : null;
  if (erreur) return <Urgence titre="Chargement impossible">{erreur}</Urgence>;
  if (!r) return <Chargement />;
  const reelTout = (r.reel[choix] ?? []) as [number, number][];
  // La période finit aujourd'hui (ou à la dernière mesure si elle est plus tard).
  const fin = Math.max(jour, ...reelTout.map(([j]) => j));
  const vue = fenetre(r.prevu ? r.prevu[choix] ?? null : null, reelTout, periode, fin);
  const prevu = vue.prevu, reel = vue.reel;
  const rep = reperes[choix];
  const u = UNITES[choix];
  let ecart: string | null = null;
  if (prevu && reel.length) {
    const [jr, v] = reel[reel.length - 1];
    const pv = prevu[jr];
    if (pv !== null && pv !== undefined && Math.abs(pv) > 1e-9) {
      const e = (100 * (v - pv)) / pv;
      ecart = `Dernière mesure (jour ${jr}) : ${avecUnite(v, u, 2)} contre ${nombre(pv, 2)} prévu, soit ${e > 0 ? '+' : ''}${nombre(e, 0)}\u202f%.`;
    }
  }
  const libelle = COURBES.find(([k]) => k === choix)?.[1] ?? choix;
  return (
    <>
      <Choix libelle="Grandeur" options={COURBES} valeur={choix} onChange={setChoix} />
      <Choix libelle="Période" options={PERIODES} valeur={periode} onChange={(k) => setPeriode(k as Periode)} testID="courbes-periode" />
      <Card>
        {prevu || reel.length ? (
          <>
            <Courbe
              key={`${choix}-${periode}`}
              prevu={prevu}
              reel={reel}
              unite={u}
              bande={rep ? { bas: rep.bas, haut: rep.haut } : null}
              description={`${libelle} : courbe prévue et ${reel.length} mesure(s)${rep ? ', zone d’alerte ombrée' : ''}`}
            />
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 16, marginTop: 6 }}>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                <View style={{ width: 16, height: 3, borderRadius: 2, backgroundColor: c.chartPlanned }} />
                <Discret>prévu (plan du jour 0)</Discret>
              </View>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                <View style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: c.chartMeasured }} />
                <Discret>mesuré</Discret>
              </View>
              {rep ? (
                <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                  <View style={{ width: 16, height: 9, backgroundColor: c.texteErreur, opacity: 0.25 }} />
                  <Discret>{texteBande(rep)}</Discret>
                </View>
              ) : null}
            </View>
            {ecart ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant, marginTop: 8 }]}>{ecart}</Text> : null}
          </>
        ) : (
          <Discret>Rien à afficher pour l’instant.</Discret>
        )}
      </Card>
      {reel.length ? <StatusChip etat="stable">{reel.length} mesure{reel.length > 1 ? 's' : ''} saisie{reel.length > 1 ? 's' : ''}</StatusChip> : null}
    </>
  );
}

/** Légende de la zone d'alerte : « alerte < 3 », « alerte > 550 », « alerte hors 6,5–8,5 ». */
function texteBande(r: RepereSeuil): string {
  const f = (x: number) => nombre(x, x < 10 ? 2 : 0).replace(/,00$/, '').replace(/(,\d)0$/, '$1');
  const bas = r.bas ?? null, haut = r.haut ?? null;
  if (bas !== null && haut !== null) return `alerte hors ${f(bas)}–${f(haut)}`;
  return bas !== null ? `alerte < ${f(bas)}` : haut !== null ? `alerte > ${f(haut)}` : 'alerte';
}
