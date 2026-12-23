/* Bandeau du journal sous la barre du haut (F06–F08) : saisies en attente du réseau, bouton
 * « Envoyer maintenant », et saisies refusées par le serveur avec leur motif et deux actions. */
import { Pressable, Text, View } from 'react-native';

import { espace, tapMin, texte } from '../theme';
import * as I from './icones';
import { s } from './styles';
import { useCouleurs } from './theme';

export type RefusAffiche = { uuid: string; titre: string; motif: string };

const MAX_REFUS = 3;

export function texteAttente(enLigne: boolean, attente: number): string | null {
  const n = attente === 1 ? '1 saisie' : `${attente} saisies`;
  if (!enLigne) return attente ? `Hors ligne : ${n} attend${attente > 1 ? 'ent' : ''} le réseau.` : 'Hors ligne : les saisies sont gardées sur le téléphone.';
  return attente ? `${n} pas encore envoyée${attente > 1 ? 's' : ''}.` : null;
}

function Lien({ titre, onPress, couleur, testID }: { titre: string; onPress: () => void; couleur: string; testID?: string }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button" testID={testID} hitSlop={4} style={{ minHeight: tapMin, justifyContent: 'center', paddingHorizontal: 6 }}>
      <Text style={[texte.labelLg, { color: couleur, textDecorationLine: 'underline' }]}>{titre}</Text>
    </Pressable>
  );
}

export function BandeauJournal({ enLigne, attente, refus, envoiEnCours, onEnvoyer, onCorriger, onAbandonner, onDetails }: {
  enLigne: boolean;
  attente: number;
  refus: RefusAffiche[];
  envoiEnCours?: boolean;
  onEnvoyer: () => void;
  onCorriger: (uuid: string) => void;
  onAbandonner: (uuid: string) => void;
  /** F12 : ouvre « Données en attente » (liste détaillée). */
  onDetails?: () => void;
}) {
  const c = useCouleurs();
  const t = texteAttente(enLigne, attente);
  return (
    <>
      {refus.slice(0, MAX_REFUS).map((r) => (
        <View key={r.uuid} accessibilityRole="alert" testID="journal-refus" style={{ backgroundColor: c.urgence, paddingHorizontal: espace.pageMargin, paddingTop: 10, gap: 2 }}>
          <Text style={[texte.labelLg, { color: c.onUrgence }]}>Saisie refusée · {r.titre}</Text>
          <Text style={[texte.bodyMd, { color: c.onUrgence }]}>{r.motif}</Text>
          <View style={{ flexDirection: 'row', gap: 12, marginStart: -6 }}>
            <Lien titre="Corriger" couleur={c.onUrgence} onPress={() => onCorriger(r.uuid)} testID="journal-corriger" />
            <Lien titre="Abandonner" couleur={c.onUrgence} onPress={() => onAbandonner(r.uuid)} testID="journal-abandonner" />
          </View>
        </View>
      ))}
      {refus.length > MAX_REFUS ? (
        <View style={[s.banner, { backgroundColor: c.urgence }]}>
          <Text style={[texte.bodyMd, { color: c.onUrgence, flex: 1 }]}>Et {refus.length - MAX_REFUS} autre{refus.length - MAX_REFUS > 1 ? 's' : ''} saisie{refus.length - MAX_REFUS > 1 ? 's' : ''} refusée{refus.length - MAX_REFUS > 1 ? 's' : ''}.</Text>
          {onDetails ? <Lien titre="Voir" couleur={c.onUrgence} onPress={onDetails} testID="journal-details-refus" /> : null}
        </View>
      ) : null}
      {t ? (
        <View accessibilityRole="alert" testID="journal-attente" style={[s.banner, { backgroundColor: c.vigilanceContainer, paddingVertical: 0, minHeight: tapMin }]}>
          <I.HorsReseau couleur={c.vigilance} taille={18} />
          <Text style={[texte.bodyMd, { color: c.onVigilanceContainer, flex: 1 }]}>{envoiEnCours ? 'Envoi en cours…' : t}</Text>
          {attente && onDetails ? <Lien titre="Voir" couleur={c.onVigilanceContainer} onPress={onDetails} testID="journal-details" /> : null}
          {attente && enLigne && !envoiEnCours ? <Lien titre="Envoyer" couleur={c.onVigilanceContainer} onPress={onEnvoyer} testID="journal-envoyer" /> : null}
        </View>
      ) : null}
    </>
  );
}
