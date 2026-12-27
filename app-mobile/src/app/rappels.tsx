/* K07 : réglages des rappels (types, heures, nuit silencieuse) et aperçu des rappels de la journée.
 * Désactiver un type annule ses rappels au prochain passage du planificateur (immédiat). */
import { router } from 'expo-router';
import { useEffect, useState } from 'react';
import { Linking, View } from 'react-native';

import { hhmm, heureSaisie, rappelsDuJour, Reglages, TYPES_RAPPEL, TypeRappel } from '@/lib/rappels';
import { retourOu } from '@/lib/navigation';
import { useMaJournee } from '@/maJournee';
import { demanderPermission, EtatPermission, etatPermission, NOTIFICATIONS_DISPONIBLES } from '@/notifications';
import { changerReglages, useReglagesRappels } from '@/reglagesRappels';
import { texte } from '@/theme';
import { Button, Card, Discret, Field, Info, Interrupteur, Section, T, Vide, Vigilance } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useToast } from '@/ui/toast';

type ChampHeure = 'heureMesures' | 'heureProbiotique' | 'heureBilan';
const HEURES: { cle: ChampHeure; type: TypeRappel; libelle: string }[] = [
  { cle: 'heureMesures', type: 'mesures', libelle: 'Heure des mesures' },
  { cle: 'heureProbiotique', type: 'probiotique', libelle: 'Heure du probiotique' },
  { cle: 'heureBilan', type: 'bilan', libelle: 'Heure du bilan du soir' },
];

/** Champ d'heure : la valeur n'est gardée que si elle se lit comme une heure. L'appelant passe
 * `key={valeur}` pour repartir de la valeur enregistrée quand elle change. */
function Heure({ libelle, valeur, onChange, testID }: { libelle: string; valeur: string; onChange: (v: string) => void; testID: string }) {
  const [t, setT] = useState(valeur);
  const lue = heureSaisie(t);
  return (
    <Field
      testID={testID}
      libelle={libelle}
      value={t}
      onChangeText={setT}
      onBlur={() => (lue ? onChange(lue) : setT(valeur))}
      onSubmitEditing={() => lue && onChange(lue)}
      keyboardType="numbers-and-punctuation"
      nombreSaisi
      maxLength={5}
      placeholder="18:30"
      erreur={t && !lue ? 'Écrivez une heure, par exemple 18:30.' : null}
    />
  );
}

export default function Rappels() {
  const { reglages } = useReglagesRappels();
  const mj = useMaJournee();
  const toast = useToast();
  const [permission, setPermission] = useState<EtatPermission | null>(null);
  useEffect(() => {
    void etatPermission().then(setPermission);
  }, []);
  const maj = (r: Reglages, message?: string) => {
    void changerReglages(r);
    if (message) toast(message, { genre: 'info' });
  };
  const prevus = rappelsDuJour(mj, reglages, new Date()).filter((r) => r.type !== 'urgence');

  return (
    <Ecran titre="Rappels" retour={() => retourOu(router)}>
      {!NOTIFICATIONS_DISPONIBLES ? (
        <Info>Les rappels sonnent sur le téléphone seulement. Ici, vous pouvez les régler et voir ceux de la journée.</Info>
      ) : permission === 'refusee' ? (
        <Vigilance titre="Rappels bloqués">
          Le téléphone refuse les notifications de BFTSim. Ouvrez les réglages du téléphone pour les autoriser.
        </Vigilance>
      ) : null}
      {permission === 'refusee' ? <Button testID="rappels-reglages-tel" genre="secondaire" titre="Ouvrir les réglages du téléphone" onPress={() => Linking.openSettings()} /> : null}
      {permission === 'a_demander' ? (
        <Button
          testID="rappels-autoriser"
          titre="Autoriser les rappels"
          onPress={async () => {
            const p = await demanderPermission(true);
            setPermission(p);
            toast(p === 'accordee' ? 'Rappels autorisés' : 'Rappels non autorisés', { genre: p === 'accordee' ? 'succes' : 'info' });
          }}
        />
      ) : null}

      <Section>Aujourd’hui</Section>
      {prevus.length ? (
        <View testID="rappels-prevus"><Card style={{ gap: 10 }}>
          {prevus.map((r) => (
            <View key={r.id} style={{ flexDirection: 'row', gap: 12 }}>
              <T style={[texte.monoMd, { width: 52 }]}>{hhmm(r.quand)}</T>
              <View style={{ flex: 1, gap: 2 }}>
                <T style={texte.labelLg}>{r.titre}</T>
                <Discret>{r.corps}</Discret>
              </View>
            </View>
          ))}
        </Card></View>
      ) : (
        <Vide titre="Plus de rappel aujourd’hui">Les tâches restantes sont faites, passées ou leurs rappels sont coupés.</Vide>
      )}

      <Discret>Les rappels des 3 jours suivants sont déjà programmés. Ouvrez l’app au moins une fois tous les 3 jours pour programmer la suite.</Discret>

      <Section>Quels rappels</Section>
      <Card style={{ gap: 4 }}>
        {TYPES_RAPPEL.map((t) => (
          <View key={t.cle} testID={`rappels-type-${t.cle}`}>
            <Interrupteur
              libelle={t.titre}
              valeur={reglages.actifs[t.cle]}
              onChange={(v) => maj({ ...reglages, actifs: { ...reglages.actifs, [t.cle]: v } }, `${t.titre} : rappels ${v ? 'activés' : 'coupés'}`)}
            />
            <Discret>{t.aide}</Discret>
          </View>
        ))}
      </Card>

      <Section>À quelle heure</Section>
      <Card style={{ gap: 14 }}>
        <Discret>Les repas sonnent à l’heure du plan.</Discret>
        {HEURES.filter((h) => reglages.actifs[h.type]).map((h) => (
          <Heure key={h.cle + reglages[h.cle]} testID={`rappels-${h.cle}`} libelle={h.libelle} valeur={reglages[h.cle]} onChange={(v) => maj({ ...reglages, [h.cle]: v }, `${h.libelle} : ${v}`)} />
        ))}
      </Card>

      <Section>Nuit silencieuse</Section>
      <Card style={{ gap: 14 }}>
        <View testID="rappels-nuit">
          <Interrupteur libelle="Pas de rappel la nuit" valeur={reglages.nuit.active} onChange={(v) => maj({ ...reglages, nuit: { ...reglages.nuit, active: v } })} />
        </View>
        {reglages.nuit.active ? (
          <>
            <Heure key={'d' + reglages.nuit.debut} testID="rappels-nuit-debut" libelle="De" valeur={reglages.nuit.debut} onChange={(v) => maj({ ...reglages, nuit: { ...reglages.nuit, debut: v } })} />
            <Heure key={'f' + reglages.nuit.fin} testID="rappels-nuit-fin" libelle="À" valeur={reglages.nuit.fin} onChange={(v) => maj({ ...reglages, nuit: { ...reglages.nuit, fin: v } })} />
            <Discret>Un rappel tombé la nuit sonne à la fin de la nuit. Les urgences sonnent toujours.</Discret>
          </>
        ) : null}
      </Card>
    </Ecran>
  );
}
