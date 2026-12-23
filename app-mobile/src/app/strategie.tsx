/* Stratégie (X17) : coût par kilo de poisson selon le système d'élevage, calculé par le serveur
 * avec les mêmes données que la page Stratégie du tableau de bord. Un système par carte, rangées
 * du moins cher au plus cher ; chaque poste est une barre (part du total). */
import { router } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { dateLongue, nombre } from '@/lib/format';
import { partPoste } from '@/lib/simulations';
import { useStrategie } from '@/simulations';
import { rayon, texte } from '@/theme';
import { Badge, Button, Card, Discret, ErreurEcran, Section, Squelette, ValueGrid } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';

export default function StrategieEcran() {
  const c = useCouleurs();
  const q = useStrategie();
  const [ouvert, setOuvert] = useState<string | null>(null);
  const fermer = () => (router.canGoBack() ? router.back() : router.replace('/simulations'));

  if (q.isPending) return <Ecran titre="Stratégie" retour={fermer}><Squelette lignes={5} /></Ecran>;
  if (q.error) return <Ecran titre="Stratégie" retour={fermer}><ErreurEcran onReessayer={() => void q.refetch()}>{messageErreur(q.error)}</ErreurEcran></Ecran>;
  const d = q.data;
  const tries = [...d.systemes].sort((x, y) => x.total - y.total);
  const max = Math.max(...tries.map((s) => s.total), 1);
  const m = d.monnaie;

  return (
    <Ecran titre="Stratégie" retour={fermer} rafraichir={() => void q.refetch()} enRafraichissement={q.isRefetching}>
      <Discret>
        Coût de production d’un kilo de tilapia, pour un bassin de {nombre(d.reference.volume_m3, 0)} m³, un cycle de {nombre(d.reference.duree_j, 0)} jours et des alevins de {nombre(d.reference.poids_initial_g, 0)} g.
        {d.mis_a_jour ? ` Prix mis à jour le ${dateLongue(d.mis_a_jour)}.` : ' Prix par défaut du modèle.'}
      </Discret>

      <Section>Du moins cher au plus cher</Section>
      {tries.map((s, i) => {
        const ouvre = ouvert === s.systeme;
        return (
          <Card key={s.systeme} style={{ gap: 10 }}>
            <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: 10 }}>
              <Text testID={`strategie-${s.systeme}`} style={[texte.titleMd, { color: c.onSurface, flex: 1 }]}>{s.nom}</Text>
              {i === 0 ? <Badge ton="stable">Le moins cher</Badge> : null}
            </View>
            <Text style={[texte.monoMd, { color: c.onSurface, fontSize: 24, lineHeight: 30 }]}>
              {nombre(s.total, 0)} <Text style={[texte.labelLg, { color: c.onSurfaceVariant }]}>{m}/kg</Text>
            </Text>
            <Barre part={s.total / max} couleur={i === 0 ? c.stable : c.secondary} libelle={`${nombre(s.total, 0)} ${m} par kilo`} />
            <ValueGrid
              lignes={[
                ['Indice de conversion (FCR)', s.fcr !== null && s.fcr !== undefined ? nombre(s.fcr, 2) : '—'],
                ['Survie', s.survie !== null && s.survie !== undefined ? `${nombre(s.survie * 100, 0)} %` : '—'],
                ['Production par cycle', s.kg_m3_cycle !== null && s.kg_m3_cycle !== undefined ? `${nombre(s.kg_m3_cycle, 1)} kg/m³` : '—'],
                ['Investissement', `${nombre(s.invest_kg_an, 0)} ${m} par kg/an`],
              ]}
            />
            <Button
              testID={`strategie-postes-${s.systeme}`}
              titre={ouvre ? 'Masquer le détail' : `Détail des ${s.postes.length} postes`}
              genre="tertiaire"
              onPress={() => setOuvert(ouvre ? null : s.systeme)}
            />
            {ouvre ? (
              <View style={{ gap: 10 }}>
                {s.postes.map((p) => (
                  <View key={p.poste} style={{ gap: 4 }}>
                    <View style={{ flexDirection: 'row', gap: 8 }}>
                      <Text style={[texte.bodyMd, { color: c.onSurface, flex: 1 }]}>{p.poste}</Text>
                      <Text style={[texte.monoMd, { color: c.onSurface }]}>{nombre(p.montant, 0)} {m}/kg</Text>
                    </View>
                    <Barre part={partPoste(p.montant, s.total)} couleur={c.secondary} libelle={`${p.poste} : ${nombre(partPoste(p.montant, s.total) * 100, 0)} % du coût`} fine />
                  </View>
                ))}
              </View>
            ) : null}
          </Card>
        );
      })}
      <Discret>Les prix se changent dans la page Stratégie du tableau de bord ; l’app les relit.</Discret>
    </Ecran>
  );
}

function Barre({ part, couleur, libelle, fine }: { part: number; couleur: string; libelle: string; fine?: boolean }) {
  const c = useCouleurs();
  const p = Math.max(0.02, Math.min(1, part));
  return (
    <View accessible accessibilityLabel={libelle} style={{ height: fine ? 6 : 10, borderRadius: rayon.radiusSm, backgroundColor: c.surfaceContainerHigh }}>
      <View style={{ width: `${p * 100}%`, height: '100%', borderRadius: rayon.radiusSm, backgroundColor: couleur }} />
    </View>
  );
}
