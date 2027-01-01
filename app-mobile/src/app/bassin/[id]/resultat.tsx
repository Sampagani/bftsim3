/* « Résultat prévu » d'un bassin (I06) : récolte, survie, FCR, marge et hypothèses du plan.
   Mêmes chiffres que l'onglet Plan (`chiffresFinCycle`), lus dans le même plan figé. */
import { router, useLocalSearchParams } from 'expo-router';
import { Text, View } from 'react-native';

import { ChampFiche, ErreurApi, Plan, ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { avecUnite, dateLongue } from '@/lib/format';
import { retourOu } from '@/lib/navigation';
import { chiffresFinCycle, dateRecolte, hypotheses, texteMarges } from '@/lib/resumePlan';
import { texte } from '@/theme';
import { texteCalage } from '@/ui/badgeCalage';
import { AvertissementsPlan } from '@/ui/bassin/AvertissementsPlan';
import { Card, Chargement, Discret, Filet, Info, Section, Urgence, ValueGrid } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';

const HYPOTHESES = ['mise_en_eau', 'duree_j', 'volume_m3', 'eau_depart', 'n_poissons', 'poids_initial_g', 'temperature_c', 'ration_pct', 'repas_j', 'carbone', 'carbone_regle', 'kla', 'o2_cible', 'echange_eau', 'prix_aliment', 'prix_poisson', 'monnaie'];

export default function Resultat() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const c = useCouleurs();
  const chemin = `/bassins/${encodeURIComponent(id)}`;
  const info = useLecture<ResumeBassin>(chemin);
  const plan = useLecture<Plan>(`${chemin}/plan`);
  const schema = useLecture<ChampFiche[]>('/fiche').donnees ?? [];
  const b = info.donnees, r = plan.donnees;
  const erreur = info.erreur ?? plan.erreur;
  const contenu = r?.contenu ?? null;

  let corps;
  if (!b || !r) corps = erreur ? <Urgence titre="Chargement impossible">{erreur instanceof ErreurApi ? erreur.message : 'Pas de réseau, et ce plan n’a pas encore été ouvert sur ce téléphone.'}</Urgence> : <Chargement />;
  else if (!contenu) corps = <Info>Le plan n’est pas encore prêt : le résultat prévu apparaîtra à la fin du calcul.</Info>;
  else {
    const s = contenu.resume;
    const { grands, lignes } = chiffresFinCycle(s);
    const recolte = dateRecolte(b.fiche.mise_en_eau, contenu.duree_d);
    const fc = b.plan?.fiche_calage ?? null;
    corps = (
      <>
        <Card variante="info" style={{ gap: 6 }}>
          <Text style={[texte.labelSm, { color: c.onSecondaryContainer, textTransform: 'uppercase' }]}>Récolte prévue</Text>
          <View testID="resultat-recolte">
            <Text style={[texte.headlineMd, { color: c.onSecondaryContainer }]}>{recolte ? `${dateLongue(recolte)} ${recolte.slice(0, 4)}` : '—'}</Text>
          </View>
          <Text style={[texte.monoMd, { color: c.onSecondaryContainer }]}>
            jour {contenu.duree_d} · {avecUnite(s.poids_final_g, 'g', 0)} par poisson · {avecUnite(s.biomasse_finale_kg, 'kg', 0)}
          </Text>
        </Card>
        <View style={{ gap: 8 }}>
          <Section>Prévision de fin de cycle</Section>
          <Card style={{ gap: 14 }}>
            <View style={{ flexDirection: 'row', gap: 12 }}>
              {grands.map(([k, v], i) => (
                <View key={k} testID={`resultat-${k === 'FCR' ? 'fcr' : 'survie'}`} style={[{ flex: 1 }, i ? { borderStartWidth: 1, borderStartColor: c.surfaceContainerHigh, paddingStart: 12 } : null]}>
                  <Text style={[texte.labelSm, { color: c.onSurfaceVariant, textTransform: 'uppercase' }]}>{k}</Text>
                  <Text style={[texte.displayLgMobile, { color: c.onSurface }]}>{v}</Text>
                </View>
              ))}
            </View>
            <Filet />
            <ValueGrid lignes={lignes} />
          </Card>
          {texteMarges(s) ? <Discret>{texteMarges(s)}</Discret> : null}
        </View>
        <AvertissementsPlan contenu={contenu} />
        <View style={{ gap: 8 }}>
          <Section>Hypothèses du plan</Section>
          <Card style={{ gap: 10 }}>
            <ValueGrid lignes={[['Calage du modèle', texteCalage(fc)], ...hypotheses(schema, b.fiche, HYPOTHESES)]} />
          </Card>
          <Discret>
            {fc
              ? `Réglages du modèle tirés de la fiche de calage « ${fc.nom} » (version ${fc.version}), établie avec les mesures des cycles passés de la ferme.`
              : 'Réglages par défaut du modèle, publiés dans la littérature : ils valent pour un bassin moyen et seront affinés par un calage sur vos cycles.'}{' '}
            Plan calculé le {(r.plan.pret_le || '').slice(0, 10)} et figé : changer la fiche ne le modifie pas.
          </Discret>
        </View>
      </>
    );
  }

  return (
    <Ecran titre="Résultat prévu" repere={b?.nom} retour={() => retourOu(router)}>
      {corps}
    </Ecran>
  );
}
