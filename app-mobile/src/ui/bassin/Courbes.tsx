/* Courbes d'un bassin : une page par grandeur, la période en haut, ce que le plan prévoit et ce que le fermier a mesuré. */
import { router } from 'expo-router';
import { useState } from 'react';
import { Pressable, Text, useWindowDimensions, View } from 'react-native';

import { Comparaison, ErreurApi, RepereSeuil, ResumeBassin } from '@/api';
import { useLecture, useReperes } from '@/lecture';
import { fenetre, Periode } from '@/lib/courbe';
import { avecUnite, dateDuJour, dateLongue, nombre } from '@/lib/format';
import { depassements } from '@/lib/seuils';
import { retourOu } from '@/lib/navigation';
import { Couleurs, rayon, tapMin, texte } from '@/theme';
import { Button, Card, Chargement, Discret, Urgence } from '@/ui/composants';
import { CourbeSuivi } from '@/ui/bassin/CourbeSuivi';
import { Ecran } from '@/ui/ecran';
import { EnteteFixe } from '@/ui/enteteFixe';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

type Grandeur = { cle: string; nom: string; unite: string; dec: number; couleur: keyof Couleurs };
/** Une page par grandeur, dans cet ordre. */
const GRANDEURS: Grandeur[] = [
  { cle: 'poids_moyen', nom: 'Poids des poissons', unite: 'g', dec: 1, couleur: 'chartPlanned' },
  { cle: 'aliment_kg', nom: 'Aliment par jour', unite: 'kg', dec: 2, couleur: 'courbeAmbre' },
  { cle: 'o2', nom: 'Oxygène', unite: 'mg/L', dec: 1, couleur: 'courbeBleu' },
  { cle: 'temp', nom: 'Température', unite: '°C', dec: 1, couleur: 'courbeRose' },
  { cle: 'ph', nom: 'pH', unite: '', dec: 2, couleur: 'courbeViolet' },
  { cle: 'tan', nom: 'Azote ammoniacal (TAN)', unite: 'mg N/L', dec: 2, couleur: 'courbeAmbre' },
  { cle: 'no2', nom: 'Nitrite', unite: 'mg N/L', dec: 2, couleur: 'courbeRose' },
  { cle: 'no3', nom: 'Nitrate', unite: 'mg N/L', dec: 0, couleur: 'courbeViolet' },
  { cle: 'imhoff', nom: 'Cône Imhoff', unite: 'mL/L', dec: 0, couleur: 'courbeOlive' },
  { cle: 'tss', nom: 'Matières en suspension (MES)', unite: 'mg/L', dec: 0, couleur: 'courbeAmbre' },
  { cle: 'alk', nom: 'Alcalinité', unite: 'mg CaCO₃/L', dec: 0, couleur: 'courbeBleu' },
  { cle: 'po4', nom: 'Phosphate', unite: 'mg P/L', dec: 1, couleur: 'chartPlanned' },
];
/** Hauteur visible de la barre des périodes. */
const BARRE = 32;
const PERIODES: [Periode, string][] = [['7', '7 j'], ['15', '15 j'], ['30', '30 j'], ['tout', 'Tout']];

export function Courbes({ info }: { info: ResumeBassin }) {
  const c = useCouleurs();
  const petit = useWindowDimensions().height < 700;
  const lecture = useLecture<Comparaison>(`/bassins/${encodeURIComponent(info.bassin)}/comparaison`);
  const { reperes } = useReperes(); // seuils d'alerte du serveur : zone ombrée sur la courbe
  const [page, setPage] = useState(0);
  const [periode, setPeriode] = useState<Periode>('tout');
  const [touche, setTouche] = useState<number | null>(null);
  const r = lecture.donnees ?? null;
  const entete = (
    <EnteteFixe titre="Courbes" repere={info.nom} retour={() => retourOu(router)}>
      <Periodes valeur={periode} onChange={(p) => { setPeriode(p); setTouche(null); }} />
    </EnteteFixe>
  );
  if (!r)
    return (
      <Ecran titre="Courbes" entete={entete}>
        {lecture.erreur ? (
          <Urgence titre="Chargement impossible">{lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau, et ces courbes n’ont pas encore été ouvertes sur ce téléphone.'}</Urgence>
        ) : <Chargement />}
      </Ecran>
    );

  const { cle, nom, unite, dec, couleur } = GRANDEURS[page];
  const teinte = c[couleur];
  const allerA = (i: number) => { setPage(i); setTouche(null); };
  const aujourdhui = Math.max(0, Math.min(info.jour, info.fiche.duree_j - 1));
  const toutes = ([...(r.reel[cle] ?? [])] as [number, number][]).sort((a, b) => a[0] - b[0]);
  const derniere = toutes.at(-1) ?? null;
  const prevuTout = r.prevu?.[cle] ?? null;
  // La période finit aujourd'hui (ou à la dernière mesure si elle est plus tard).
  const { prevu, reel } = fenetre(prevuTout, toutes, periode, Math.max(aujourdhui, derniere?.[0] ?? 0));
  const rien = !reel.length && !prevu?.some((v) => v !== null);
  const rep = r.reperes?.[cle] ?? reperes[cle] ?? null;

  // Jour lu en haut de la carte : celui qu'on touche, sinon la dernière mesure, sinon aujourd'hui.
  const j = touche ?? derniere?.[0] ?? aujourdhui;
  const mesure = toutes.find(([k]) => k === j)?.[1] ?? null;
  const pv = prevuTout?.[j] ?? null;
  const ecart = mesure !== null && pv !== null && Math.abs(pv) > 1e-9 ? mesure - pv : null;
  const alerte = derniere && rep ? depassements({ [cle]: derniere[1] }, { [cle]: rep })[0] : undefined;

  const valeur = (titre: string, x: number | null, marque: 'trait' | 'point') => (
    <View style={{ flex: 1, gap: 2 }} accessible accessibilityLabel={`${titre} : ${x === null ? 'pas de valeur' : avecUnite(x, unite, dec)}`}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        {marque === 'trait' ? <View style={{ width: 18, height: 3, borderRadius: 2, backgroundColor: teinte }} /> : <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: c.chartMeasured }} />}
        <Text style={[texte.labelLg, { color: c.onSurfaceVariant }]}>{titre}</Text>
      </View>
      <Text numberOfLines={1} adjustsFontSizeToFit style={[texte.headlineLgMobile, { color: c.onSurface }]}>
        {nombre(x, dec)}
        {x !== null && unite ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{`\u202f${unite}`}</Text> : null}
      </Text>
    </View>
  );

  return (
    <Ecran
      titre="Courbes"
      page={cle}
      entete={entete}
      pied={
        <>
          {page > 0 ? <Button testID="courbes-precedent" genre="secondaire" titre="Précédent" onPress={() => allerA(page - 1)} style={{ flex: 1 }} /> : null}
          {page < GRANDEURS.length - 1 ? <Button testID="courbes-suivant" titre="Suivant" onPress={() => allerA(page + 1)} style={{ flex: 1.3 }} /> : null}
        </>
      }>
      {alerte ? <Urgence titre={`Seuil dépassé, jour ${derniere?.[0]}`}>{alerte.texte}</Urgence> : null}
      <Card style={{ gap: 12 }}>
        <View>
          <View style={{ flexDirection: 'row', alignItems: 'baseline', gap: 12 }}>
            <Text testID="courbes-titre" accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface, flex: 1 }]}>{nom}</Text>
            <Text accessibilityLabel={`Courbe ${page + 1} sur ${GRANDEURS.length}`} style={[texte.labelMd, { color: c.onSurfaceVariant }]}>{`${page + 1} sur ${GRANDEURS.length}`}</Text>
          </View>
          <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{`${touche === null && derniere ? 'Dernière mesure : jour' : j === aujourdhui ? 'Aujourd’hui : jour' : 'Jour'} ${j}, ${dateLongue(dateDuJour(info.fiche.mise_en_eau, j)).replace(/^\S+ /, '')}`}</Text>
        </View>
        <View testID="courbe-valeur" accessibilityLiveRegion="polite" style={{ flexDirection: 'row', gap: 16 }}>
          {valeur('Mesuré', mesure, 'point')}
          {prevuTout ? valeur('Prévu', pv, 'trait') : null}
        </View>
        {prevuTout ? <Text style={[texte.bodyMd, { color: c.onSurface }]}>{phraseEcart(mesure, ecart, unite, dec)}</Text> : null}
        {rien ? (
          <Discret>{periode === 'tout' ? 'Aucune valeur pour l’instant.' : 'Aucune valeur sur cette période.'}</Discret>
        ) : (
          <CourbeSuivi
            key={`${cle}-${periode}`}
            prevu={prevu}
            reel={reel}
            aujourdhui={aujourdhui}
            choisi={j}
            onChoisir={setTouche}
            unite={unite}
            couleur={teinte}
            nom={cle}
            bande={rep}
            hauteur={petit ? 170 : 220}
            description={`${nom} : prévu et mesuré`}
          />
        )}
        {rep && !rien ? (
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
            <View style={{ width: 18, height: 12, borderWidth: 1, borderStyle: 'dashed', borderColor: c.texteErreur }} />
            <Discret>{texteBande(rep, unite)}</Discret>
          </View>
        ) : null}
      </Card>
      {derniere ? (
        <Discret>Touchez la courbe pour lire un autre jour.</Discret>
      ) : (
        <Card variante="info" style={{ gap: 10 }}>
          <Text style={[texte.bodyLg, { color: c.onSecondaryContainer }]}>Pas encore de mesure ici. Notez-en une pour la comparer au plan.</Text>
          <Button testID="courbes-mesurer" genre="fonce" titre="Mesurer" icone={<I.Goutte couleur={c.onAccent} taille={20} />} onPress={() => router.push({ pathname: '/bassin/[id]/mesurer', params: { id: info.bassin } })} />
        </Card>
      )}
    </Ecran>
  );
}

/** Périodes dans l'en-tête vert : une barre fine à quatre cases. La barre fait 32 de haut, la zone à toucher 48. */
function Periodes({ valeur, onChange }: { valeur: Periode; onChange: (p: Periode) => void }) {
  const c = useCouleurs();
  return (
    <View accessibilityRole="radiogroup" accessibilityLabel="Période" style={{ flexDirection: 'row', marginVertical: (BARRE - tapMin) / 2 }}>
      <View pointerEvents="none" style={{ position: 'absolute', start: 0, end: 0, top: (tapMin - BARRE) / 2, height: BARRE, borderRadius: rayon.radiusFull, backgroundColor: c.onVoile, opacity: 0.14 }} />
      {PERIODES.map(([k, l]) => {
        const on = k === valeur;
        return (
          <Pressable
            key={k}
            testID={`courbes-periode-${k}`}
            onPress={() => onChange(k)}
            accessibilityRole="radio"
            accessibilityLabel={k === 'tout' ? 'Tout le cycle' : `${k} jours`}
            accessibilityState={{ checked: on }}
            aria-checked={on}
            style={({ pressed }) => ({ flex: 1, height: tapMin, justifyContent: 'center', opacity: pressed ? 0.7 : 1 })}>
            <View style={{ height: BARRE, alignItems: 'center', justifyContent: 'center', borderRadius: rayon.radiusFull, backgroundColor: on ? c.onVoile : 'transparent' }}>
              <Text style={[texte.labelMd, { color: on ? c.abysse : c.onVoile }]}>{l}</Text>
            </View>
          </Pressable>
        );
      })}
    </View>
  );
}

/** « 0,3 mg/L de moins que prévu. » L'écart est donné dans l'unité : un pourcentage n'a pas de sens pour le pH ou la température. */
function phraseEcart(mesure: number | null, ecart: number | null, unite: string, dec: number): string {
  if (mesure === null) return 'Pas de mesure ce jour-là.';
  if (ecart === null) return 'Le plan ne prévoit rien ce jour-là.';
  if (Math.abs(ecart) < 0.5 * 10 ** -dec) return 'Comme prévu.';
  return `${avecUnite(Math.abs(ecart), unite, dec)} de ${ecart > 0 ? 'plus' : 'moins'} que prévu.`;
}

/** Légende de la zone d'alerte : « Alerte sous 3 mg/L », « Alerte hors de 6,5 à 8,5 ». */
function texteBande(r: RepereSeuil, unite: string): string {
  const f = (x: number) => avecUnite(x, unite, x < 10 ? 2 : 0);
  const bas = r.bas ?? null, haut = r.haut ?? null;
  if (bas !== null && haut !== null) return `Alerte hors de ${nombre(bas, 2)} à ${f(haut)}`;
  return bas !== null ? `Alerte sous ${f(bas)}` : haut !== null ? `Alerte au-dessus de ${f(haut)}` : 'Alerte';
}
