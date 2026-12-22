/* Onglet « Plan » du détail d'un bassin : prévision de fin de cycle et tableau par semaine (I12). */
import { router } from 'expo-router';
import { ScrollView, Text, View } from 'react-native';

import { Consigne, ErreurApi, Plan } from '@/api';
import { useLecture } from '@/lecture';
import { nombre } from '@/lib/format';
import { chiffresFinCycle, semaineDuJour, semaines } from '@/lib/resumePlan';
import { texte } from '@/theme';
import { Button, Card, Chargement, Discret, Filet, Info, Section, ValueGrid } from '@/ui/composants';
import { useCouleurs } from '@/ui/theme';

// Colonnes du tableau : largeur fixe, chiffres à droite ; la 1re colonne reste lisible au défilement.
const COLONNES: [string, number][] = [['Sem.', 52], ['Jours', 72], ['Aliment kg', 92], ['Carbone kg', 92], ['Poids g', 76], ['Biomasse kg', 100]];

export function OngletPlan({ bassin, jour, onRelancer }: { bassin: string; jour: number; onRelancer?: () => void }) {
  const c = useCouleurs();
  const lecture = useLecture<Plan>(`/bassins/${encodeURIComponent(bassin)}/plan`);
  const r = lecture.donnees ?? null;
  const erreur = lecture.erreur ? (lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau.') : null;
  if (erreur) return <Info>{erreur === 'pas de plan pour ce bassin' ? 'Le plan n’est pas encore prêt.' : erreur}</Info>;
  if (!r) return <Chargement />;
  if (!r.contenu) return <Info>Le plan n’est pas encore prêt.</Info>;
  const { grands, lignes } = chiffresFinCycle(r.contenu.resume);
  const cs: Consigne[] = r.contenu.consignes; // quantités facultatives typées en nombres
  const tableau = semaines(cs, r.contenu.series.poids_moyen ?? [], r.contenu.series.biomasse ?? []);
  const enCours = semaineDuJour(jour, cs.length);
  const larg = COLONNES.reduce((a, [, w]) => a + w, 0);
  const cell = (w: number, gauche = false) => [texte.monoMd, { color: c.onSurface, width: w, textAlign: gauche ? ('left' as const) : ('right' as const), paddingEnd: 8 }];
  return (
    <>
      <View style={{ gap: 8 }}>
        <Section>Prévision de fin de cycle</Section>
        <Card style={{ gap: 14 }}>
          <View style={{ flexDirection: 'row', gap: 12 }}>
            {grands.map(([k, v], i) => (
              <View key={k} style={[{ flex: 1 }, i ? { borderStartWidth: 1, borderStartColor: c.surfaceContainerHigh, paddingStart: 12 } : null]}>
                <Text style={[texte.labelSm, { color: c.onSurfaceVariant, textTransform: 'uppercase' }]}>{k}</Text>
                <Text style={[texte.displayLgMobile, { color: c.onSurface }]}>{v}</Text>
              </View>
            ))}
          </View>
          <Filet />
          <ValueGrid lignes={lignes} />
        </Card>
        <Discret>
          Plan calculé le {(r.plan.pret_le || '').slice(0, 10)} et figé. Ce sont des valeurs théoriques d’un modèle pas encore validé sur votre ferme : vos mesures servent justement à le vérifier.
        </Discret>
        <Button genre="secondaire" titre="Voir le résultat prévu" testID="plan-resultat" onPress={() => router.push({ pathname: '/bassin/[id]/resultat', params: { id: bassin } })} />
      </View>
      <View style={{ gap: 8 }}>
        <Section>Semaine par semaine</Section>
        <Card style={{ paddingHorizontal: 0 }}>
          <ScrollView horizontal showsHorizontalScrollIndicator accessibilityLabel="Tableau du plan, à faire défiler de côté">
            <View style={{ width: larg + 16, marginHorizontal: 8 }}>
              <View style={{ flexDirection: 'row', paddingBottom: 8, paddingHorizontal: 8, borderBottomWidth: 1, borderBottomColor: c.surfaceContainerHigh }}>
                {COLONNES.map(([t, w], i) => (
                  <Text key={t} style={[texte.labelMd, { color: c.onSurfaceVariant, width: w, textAlign: i < 2 ? 'left' : 'right', paddingEnd: 8 }]}>{t}</Text>
                ))}
              </View>
              {tableau.map((s, i) => {
                const actuelle = s.n === enCours;
                return (
                  <View
                    key={s.n}
                    testID={actuelle ? 'plan-semaine-en-cours' : undefined}
                    accessible
                    accessibilityLabel={`Semaine ${s.n}${actuelle ? ', en cours' : ''} : aliment ${nombre(s.aliment, 1)} kg, carbone ${nombre(s.carbone, 1)} kg, poids ${nombre(s.poids, 0)} g`}
                    style={{
                      flexDirection: 'row', paddingVertical: 8, paddingHorizontal: 8, borderRadius: actuelle ? 8 : 0,
                      backgroundColor: actuelle ? c.secondaryContainer : 'transparent',
                      borderBottomWidth: i < tableau.length - 1 && !actuelle ? 1 : 0, borderBottomColor: c.surfaceContainerHigh,
                    }}>
                    <Text style={[cell(COLONNES[0][1], true), actuelle ? { fontWeight: '700', color: c.onSecondaryContainer } : null]}>{s.n}</Text>
                    <Text style={[cell(COLONNES[1][1], true), { color: actuelle ? c.onSecondaryContainer : c.onSurfaceVariant }]}>{`j${s.debut}–${s.fin}`}</Text>
                    <Text style={[cell(COLONNES[2][1]), actuelle ? { color: c.onSecondaryContainer } : null]}>{nombre(s.aliment, 1)}</Text>
                    <Text style={[cell(COLONNES[3][1]), actuelle ? { color: c.onSecondaryContainer } : null]}>{nombre(s.carbone, 1)}</Text>
                    <Text style={[cell(COLONNES[4][1]), actuelle ? { color: c.onSecondaryContainer } : null]}>{nombre(s.poids, 0)}</Text>
                    <Text style={[cell(COLONNES[5][1]), actuelle ? { color: c.onSecondaryContainer } : null]}>{nombre(s.biomasse, 0)}</Text>
                  </View>
                );
              })}
            </View>
          </ScrollView>
        </Card>
        {enCours ? <Discret>Semaine en cours surlignée (semaine {enCours}). Faites glisser le tableau de côté pour voir la biomasse.</Discret> : null}
      </View>
      {onRelancer ? (
        <View style={{ gap: 8 }}>
          <Button genre="tertiaire" titre="Relancer le plan" testID="plan-relancer" onPress={onRelancer} />
          <Discret>À faire seulement si la fiche du bassin a changé ou si la ferme a un nouveau calage.</Discret>
        </View>
      ) : null}
    </>
  );
}
