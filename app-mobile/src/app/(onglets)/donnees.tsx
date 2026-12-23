/* Données des fermes consentantes (X05–X07) : choisir un projet, lire le résumé, comparer une
 * grandeur entre bassins (courbes empilées, même échelle), exporter en CSV avec le dictionnaire.
 * Chaque lecture et chaque export sont notés au journal des accès des fermes : rien n'est relu
 * tout seul, et rien n'est gardé sur le téléphone. */
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { bassinsParDefaut, bornesCommunes, nomFichier, resumeDonnees, series, variablesMesurees } from '@/lib/recherche';
import { partagerTexte } from '@/partageFichier';
import { lireCsv, rechercheDispo, useDictionnaire, useDonnees, useProjets } from '@/recherche';
import { useCfg } from '@/session';
import { texte } from '@/theme';
import { Button, Card, Discret, ErreurEcran, Info, Section, Squelette, T, ValueGrid, Vide } from '@/ui/composants';
import { Courbe } from '@/ui/courbe';
import { Ecran } from '@/ui/ecran';
import { Puce } from '@/ui/puce';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

export default function Donnees() {
  const c = useCouleurs();
  const cfg = useCfg();
  const toast = useToast();
  const params = useLocalSearchParams<{ projet?: string }>();
  const projets = useProjets();
  const ouverts = (projets.data ?? []).filter((p) => !p.clos_le);
  const [choix, setChoix] = useState<string | null>(null);
  // Sans Supabase (banc d'essai), un projet fictif : le serveur rend toutes les fermes du code d'accès.
  const projet = choix ?? params.projet ?? (rechercheDispo ? ouverts[0]?.id ?? null : '00000000-0000-4000-8000-000000000000');
  const [lire, setLire] = useState<string | null>(null);
  const donnees = useDonnees(lire === projet ? projet : null);
  const dico = useDictionnaire();
  const [variable, setVariable] = useState<string | null>(null);
  const [visibles, setVisibles] = useState<string[] | null>(null);
  const [export_, setExport] = useState<'donnees' | 'dico' | null>(null);

  const d = donnees.data;
  const mesurees = d && dico.data ? variablesMesurees(d, dico.data) : [];
  const v = variable && mesurees.some((m) => m.variable.variable === variable) ? variable : mesurees[0]?.variable.variable ?? null;
  const info = mesurees.find((m) => m.variable.variable === v)?.variable;
  const toutes = d && v ? series(d, v) : [];
  const choisis = visibles ?? bassinsParDefaut(toutes);
  const montrees = toutes.filter((s) => choisis.includes(s.bassin));
  const bornes = bornesCommunes(montrees);
  const resume = d ? resumeDonnees(d) : null;
  const jour = new Date().toISOString().slice(0, 10);

  const exporter = async (quoi: 'donnees' | 'dico') => {
    if (!cfg || !projet) return;
    setExport(quoi);
    try {
      const chemin = quoi === 'donnees' ? `/recherche/donnees.csv?projet=${encodeURIComponent(projet)}` : '/recherche/dictionnaire.csv';
      const csv = await lireCsv(cfg, chemin);
      await partagerTexte(nomFichier(quoi === 'donnees' ? 'bftsim-donnees' : 'bftsim-dictionnaire', jour), csv, 'text/csv', 'Exporter en CSV');
      toast(quoi === 'donnees' ? 'Export prêt (noté au journal des accès)' : 'Dictionnaire prêt');
    } catch (e) {
      toast(messageErreur(e), { genre: 'erreur' });
    } finally {
      setExport(null);
    }
  };

  return (
    <Ecran titre="Données">
      <Discret>Mesures des bassins des fermes qui ont accepté, sans nom, ni téléphone, ni position.</Discret>

      {rechercheDispo ? (
        projets.isPending ? (
          <Squelette lignes={2} />
        ) : projets.error ? (
          <ErreurEcran onReessayer={() => void projets.refetch()}>{messageErreur(projets.error)}</ErreurEcran>
        ) : !ouverts.length ? (
          <Vide titre="Aucun projet ouvert" action={<Button titre="Voir les projets" genre="secondaire" onPress={() => router.navigate('/projets')} />}>
            Les données arrivent par un projet : créez-le, puis donnez son code aux éleveurs.
          </Vide>
        ) : (
          <>
            <Section>Projet</Section>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
              {ouverts.map((p) => (
                <Puce key={p.id} testID={`donnees-projet-${p.id}`} titre={p.titre} choisie={p.id === projet} onPress={() => { setChoix(p.id); setVariable(null); setVisibles(null); }} />
              ))}
            </View>
          </>
        )
      ) : (
        <Info>Mode d’essai (sans Supabase) : toutes les fermes du code d’accès, avec des alias.</Info>
      )}

      {projet && lire !== projet ? (
        <Card style={{ gap: 10 }}>
          <T>Ouvrir les données notera votre nom, l’heure et le projet dans le journal des accès de chaque ferme concernée.</T>
          <Button testID="donnees-ouvrir" titre="Ouvrir les données" onPress={() => { setLire(projet); setVariable(null); setVisibles(null); }} />
        </Card>
      ) : null}

      {lire === projet && donnees.isPending ? <Squelette lignes={4} /> : null}
      {lire === projet && donnees.error ? (
        <ErreurEcran onReessayer={() => void donnees.refetch()}>{messageErreur(donnees.error)}</ErreurEcran>
      ) : null}

      {d && resume ? (
        <>
          <Card style={{ gap: 8 }}>
            <Text testID="donnees-resume" style={[texte.titleLg, { color: c.onSurface }]}>
              {resume.fermes} ferme{resume.fermes > 1 ? 's' : ''} · {resume.bassins} bassin{resume.bassins > 1 ? 's' : ''}
            </Text>
            <ValueGrid lignes={[['Jours mesurés', String(resume.jours)], ['Valeurs', String(resume.valeurs)], ['Grandeurs mesurées', String(mesurees.length)]]} />
          </Card>

          {!resume.fermes ? (
            <Info>Aucune ferme ne partage ses données dans ce projet pour l’instant.</Info>
          ) : (
            <>
              <Section>Comparer une grandeur</Section>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                {mesurees.map(({ variable: x }) => (
                  <Puce key={x.variable} testID={`donnees-variable-${x.variable}`} titre={x.libelle} choisie={x.variable === v} onPress={() => { setVariable(x.variable); setVisibles(null); }} />
                ))}
              </View>
              {toutes.length > 1 ? (
                <>
                  <Discret>Bassins montrés ({montrees.length} sur {toutes.length}) :</Discret>
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                    {toutes.map((s) => (
                      <Puce
                        key={s.bassin}
                        testID={`donnees-bassin-${s.bassin}`}
                        titre={s.bassin}
                        choisie={choisis.includes(s.bassin)}
                        onPress={() => setVisibles(choisis.includes(s.bassin) ? choisis.filter((b) => b !== s.bassin) : [...choisis, s.bassin])}
                      />
                    ))}
                  </View>
                </>
              ) : null}
              {montrees.map((s) => (
                <Card key={s.bassin} style={{ gap: 6 }}>
                  <Text style={[texte.monoMd, { color: c.onSurface, fontSize: 15 }]}>{s.bassin}</Text>
                  <Discret>{info?.libelle}{info?.unite ? ` (${info.unite})` : ''} · {s.points.length} mesure{s.points.length > 1 ? 's' : ''}</Discret>
                  <Courbe
                    prevu={null}
                    reel={s.points}
                    bornes={bornes}
                    hauteur={160}
                    unite={info?.unite ?? ''}
                    description={`${info?.libelle ?? ''}, bassin ${s.bassin}, ${s.points.length} mesures, du jour ${s.points[0][0]} au jour ${s.points[s.points.length - 1][0]}`}
                  />
                </Card>
              ))}
              {montrees.length ? <Discret>Même échelle pour tous les bassins : on compare d’un coup d’œil.</Discret> : null}
            </>
          )}

          <Section>Exporter</Section>
          <Button testID="donnees-export" titre="Exporter les données (CSV)" onPress={() => exporter('donnees')} chargement={export_ === 'donnees'} desactive={!resume.fermes || export_ !== null} />
          <Button testID="donnees-dictionnaire" genre="secondaire" titre="Dictionnaire des variables (CSV)" onPress={() => exporter('dico')} chargement={export_ === 'dico'} desactive={export_ !== null} />
          <Discret>Format long : une ligne par ferme, bassin, jour et variable. L’export est noté au journal des accès des fermes.</Discret>
        </>
      ) : null}
    </Ecran>
  );
}
