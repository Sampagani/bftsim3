/* N03–N06 : une mission de l'académie, jouée hors ligne : situation, choix, retour, débrief
 * comparé au pilote fantôme, puis quiz de 5 questions. Rien ne touche la vraie ferme. */
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Pressable, Text, View } from 'react-native';

import { noterAcademie } from '@/academie';
import { mission } from '@/lib/academie/missions';
import { bilan, choisir, demarrer, etapeCourante, finie, scoreQuiz, VARIABLES, type ChoixMission, type Etat, type Mission, type Session, type Variable } from '@/lib/academie/moteur';
import { nombre } from '@/lib/format';
import { retourOu } from '@/lib/navigation';
import { texte, tapMin } from '@/theme';
import { Button, Card, Discret, Filet, Info, Section, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';

type Phase = 'intro' | 'jeu' | 'debrief' | 'quiz' | 'fini';
const unite = (u: string) => (!u ? '' : u.startsWith('/') ? u : ` ${u}`);
const heure = (h: number) => `${Math.floor(h)} h ${String(Math.round((h % 1) * 60)).padStart(2, '0')}`;

export default function MissionEcran() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const m = mission(String(id));
  const retour = () => retourOu(router, '/outils');
  if (!m) return <Ecran titre="Académie" retour={retour}><Vide titre="Mission introuvable" /></Ecran>;
  return <Jeu key={m.id} m={m} retour={retour} />;
}

function Jeu({ m, retour }: { m: Mission; retour: () => void }) {
  const [phase, setPhase] = useState<Phase>('intro');
  const [s, setS] = useState<Session>(() => demarrer(m));
  const [dernier, setDernier] = useState<ChoixMission | null>(null);
  const [reponses, setReponses] = useState<(number | null)[]>(m.quiz.map(() => null));

  const c = useCouleurs();
  const recommencer = () => { setS(demarrer(m)); setDernier(null); setReponses(m.quiz.map(() => null)); setPhase('jeu'); };
  const suite = () => {
    setDernier(null);
    if (finie(s)) { void noterAcademie(m.id, { partie: bilan(s).pourcent }); setPhase('debrief'); }
  };

  return (
    <Ecran titre={`Mission ${m.numero}`} retour={retour}>
      <Text style={[texte.titleLg, { color: c.onSurface }]}>{m.titre}</Text>
      {phase === 'intro' ? (
        <>
          <Text style={[texte.bodyLg, { color: c.onSurface }]}>{m.resume}</Text>
          <EtatBassin etat={s.etat} variables={Object.keys(m.depart).filter((k) => k !== 'heure') as Variable[]} />
          <Info>Une situation d’entraînement : rien n’est envoyé à votre ferme. À chaque étape, choisissez ce que vous feriez ; à la fin, vos choix sont comparés à ceux du pilote de BFTSim.</Info>
          <Button testID="mission-commencer" titre="Commencer" onPress={() => setPhase('jeu')} />
        </>
      ) : null}

      {phase === 'jeu' ? <Etape s={s} dernier={dernier} onChoisir={(c) => { setS(choisir(s, c.id)); setDernier(c); }} onSuite={suite} /> : null}

      {phase === 'debrief' ? <Debrief s={s} onQuiz={() => setPhase('quiz')} onRejouer={recommencer} /> : null}

      {phase === 'quiz' || phase === 'fini' ? (
        <Quiz m={m} reponses={reponses} fini={phase === 'fini'}
          onRepondre={(i, r) => setReponses(reponses.map((x, j) => (j === i ? r : x)))}
          onValider={() => { void noterAcademie(m.id, { quiz: scoreQuiz(m.quiz, reponses) }); setPhase('fini'); }}
          onRetour={retour} onRejouer={recommencer} />
      ) : null}
    </Ecran>
  );
}

function EtatBassin({ etat, variables }: { etat: Etat; variables: Variable[] }) {
  return (
    <View testID="mission-etat" style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
      <Mesure libelle="Heure" valeur={heure(etat.heure)} />
      {variables.map((v) => (
        <Mesure key={v} libelle={VARIABLES[v].libelle} valeur={`${nombre(etat[v] ?? 0, VARIABLES[v].chiffres)}${unite(VARIABLES[v].unite)}`} />
      ))}
    </View>
  );
}

function Mesure({ libelle, valeur }: { libelle: string; valeur: string }) {
  const c = useCouleurs();
  return (
    <View style={{ backgroundColor: c.surfaceContainer, borderRadius: 16, paddingHorizontal: 14, paddingVertical: 8, minWidth: 96 }}>
      <Text style={[texte.labelMd, { color: c.onSurfaceVariant }]}>{libelle}</Text>
      <Text style={[texte.monoMd, { color: c.onSurface, fontSize: 18, lineHeight: 24 }]}>{valeur}</Text>
    </View>
  );
}

function Etape({ s, dernier, onChoisir, onSuite }: { s: Session; dernier: ChoixMission | null; onChoisir: (c: ChoixMission) => void; onSuite: () => void }) {
  const c = useCouleurs();
  const e = etapeCourante(s);
  const n = s.pas.length + (dernier ? 0 : 1);
  if (dernier) {
    const ton = dernier.points === 2 ? { f: c.stableContainer, t: c.onStableContainer, m: 'Bonne pratique' } : dernier.points === 1 ? { f: c.surfaceContainerHigh, t: c.onSurface, m: 'Acceptable' } : { f: c.vigilanceContainer, t: c.onVigilanceContainer, m: 'À éviter' };
    return (
      <>
        <View testID="mission-retour" accessibilityLiveRegion="polite" style={{ backgroundColor: ton.f, borderRadius: 24, padding: 20, gap: 6 }}>
          <Text style={[texte.labelLg, { color: ton.t }]}>{ton.m}</Text>
          <Text style={[texte.bodyLg, { color: ton.t }]}>{dernier.retour}</Text>
        </View>
        <EtatBassin etat={s.etat} variables={(Object.keys(dernier.effets ?? {}) as Variable[])} />
        <Button testID="mission-suite" titre={finie(s) ? 'Voir le débrief' : 'Étape suivante'} onPress={onSuite} />
      </>
    );
  }
  if (!e) return null;
  return (
    <>
      <Discret>{`Étape ${n} sur ${s.mission.etapes.length}`}</Discret>
      <EtatBassin etat={s.etat} variables={e.montrer} />
      <Text testID="mission-situation" style={[texte.bodyLg, { color: c.onSurface }]}>{e.texte}</Text>
      <View style={{ gap: 10 }}>
        {e.choix.map((ch) => (
          <Pressable key={ch.id} testID={`mission-choix-${ch.id}`} accessibilityRole="button" onPress={() => onChoisir(ch)}
            style={({ pressed }) => ({ minHeight: tapMin, borderRadius: 20, borderWidth: 1, borderColor: c.outline, backgroundColor: pressed ? c.surfaceContainerHigh : c.surface, paddingHorizontal: 18, paddingVertical: 14, justifyContent: 'center' })}>
            <Text style={[texte.bodyLg, { color: c.onSurface }]}>{ch.texte}</Text>
          </Pressable>
        ))}
      </View>
    </>
  );
}

function Debrief({ s, onQuiz, onRejouer }: { s: Session; onQuiz: () => void; onRejouer: () => void }) {
  const c = useCouleurs();
  const b = bilan(s);
  const d = s.mission.debrief;
  return (
    <>
      <View testID="mission-score" style={{ backgroundColor: b.pourcent === 100 ? c.stableContainer : c.surfaceContainerHigh, borderRadius: 24, padding: 20, gap: 4 }}>
        <Text style={[texte.monoMd, { fontSize: 40, lineHeight: 48, color: b.pourcent === 100 ? c.onStableContainer : c.onSurface }]}>{b.pourcent} %</Text>
        <Text style={[texte.bodyLg, { color: b.pourcent === 100 ? c.onStableContainer : c.onSurface }]}>
          {b.ecarts.length === 0 ? 'Vous avez fait comme le pilote à chaque étape.' : `${b.ecarts.length} choix différents de ceux du pilote.`}
        </Text>
      </View>

      {b.ecarts.length ? (
        <>
          <Section>Le pilote aurait fait</Section>
          {b.ecarts.map((x) => (
            <Card key={x.etape.id} style={{ gap: 6 }}>
              <Discret>Vous : {x.joueur.texte}</Discret>
              <Text style={[texte.bodyLg, { color: c.onSurface }]}>Pilote : {x.pilote.texte}</Text>
              <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{x.pilote.retour}</Text>
            </Card>
          ))}
        </>
      ) : null}

      <Section>Ce qui s’est passé</Section>
      <Card style={{ gap: 10 }}>
        <Text style={[texte.bodyLg, { color: c.onSurface }]}>{d.quoi}</Text>
        <Filet />
        <Text style={[texte.labelLg, { color: c.onSurface }]}>Pourquoi</Text>
        <Text style={[texte.bodyMd, { color: c.onSurface }]}>{d.pourquoi}</Text>
        <Filet />
        <Text style={[texte.labelLg, { color: c.onSurface }]}>Bonnes pratiques</Text>
        {d.bonnes_pratiques.map((t) => <Text key={t} style={[texte.bodyMd, { color: c.onSurface }]}>• {t}</Text>)}
      </Card>
      {!s.mission.relu ? <Discret>Textes d’entraînement, pas encore relus par un technicien.</Discret> : null}
      <Button testID="mission-quiz" titre="Passer le quiz (5 questions)" onPress={onQuiz} />
      <Button testID="mission-rejouer" titre="Rejouer la mission" genre="secondaire" onPress={onRejouer} />
    </>
  );
}

function Quiz({ m, reponses, fini, onRepondre, onValider, onRetour, onRejouer }: {
  m: Mission; reponses: (number | null)[]; fini: boolean; onRepondre: (i: number, r: number) => void; onValider: () => void; onRetour: () => void; onRejouer: () => void;
}) {
  const c = useCouleurs();
  const score = scoreQuiz(m.quiz, reponses);
  return (
    <>
      <Section>Quiz</Section>
      {m.quiz.map((q, i) => (
        <Card key={q.question} style={{ gap: 8 }}>
          <Text style={[texte.labelLg, { color: c.onSurface }]}>{`${i + 1}. ${q.question}`}</Text>
          {q.reponses.map((r, j) => {
            const choisie = reponses[i] === j;
            const juste = fini && j === q.bonne;
            const faux = fini && choisie && j !== q.bonne;
            return (
              <Pressable key={r} testID={`quiz-${i}-${j}`} disabled={fini} accessibilityRole="radio" accessibilityState={{ checked: choisie }} aria-checked={choisie} onPress={() => onRepondre(i, j)}
                style={{ minHeight: tapMin, borderRadius: 16, paddingHorizontal: 14, paddingVertical: 10, justifyContent: 'center', borderWidth: choisie ? 2 : 1,
                  borderColor: choisie ? c.primary : c.outlineVariant, backgroundColor: juste ? c.stableContainer : faux ? c.vigilanceContainer : c.surface }}>
                <Text style={[texte.bodyLg, { color: juste ? c.onStableContainer : faux ? c.onVigilanceContainer : c.onSurface }]}>{juste ? '✓ ' : faux ? '✗ ' : ''}{r}</Text>
              </Pressable>
            );
          })}
          {fini ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{q.explication}</Text> : null}
        </Card>
      ))}
      {fini ? (
        <>
          <View testID="quiz-score" style={{ backgroundColor: score === 5 ? c.stableContainer : c.surfaceContainerHigh, borderRadius: 24, padding: 20 }}>
            <Text style={[texte.titleLg, { color: score === 5 ? c.onStableContainer : c.onSurface }]}>{`${score} sur 5`}</Text>
          </View>
          <Button testID="quiz-fin" titre="Retour aux outils" onPress={onRetour} />
          <Button titre="Rejouer la mission" genre="secondaire" onPress={onRejouer} />
        </>
      ) : (
        <Button testID="quiz-valider" titre="Voir mes résultats" desactive={reponses.some((r) => r === null)} onPress={onValider} />
      )}
    </>
  );
}
