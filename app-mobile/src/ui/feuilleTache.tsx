/* Feuille « Autres actions » d'une tâche (J02–J05, J07) : pourquoi, fait avec la quantité réelle,
 * plus tard (1 h, 3 h, ce soir), annuler avec un motif, remettre à faire. Chaque choix devient une
 * nouvelle entrée du journal : rien n'est effacé. */
import { useState } from 'react';
import { Text, View } from 'react-native';

import { lireNombre, nombre } from '../lib/format';
import { choixPlusTard, MOTIFS_ANNULATION, PlusTard, type Tache } from '../lib/maJournee';
import { texte } from '../theme';
import { Button } from './boutons';
import { Field } from './champs';
import { FeuilleBas } from './dialogues';
import { useCouleurs } from './theme';

export type Reponse =
  | { etat: 'fait'; quantite: number | null }
  | { etat: 'defait' }
  | { etat: 'plus_tard'; choix: PlusTard }
  | { etat: 'annule'; motif: string };

export function FeuilleTache({ tache, maintenant, onRepondre, onSaisir, onFermer }: {
  tache: Tache | null; maintenant: Date; onRepondre: (t: Tache, r: Reponse) => void; onSaisir: (t: Tache) => void; onFermer: () => void;
}) {
  return (
    <FeuilleBas visible={!!tache} titre={tache ? `${tache.titre} · ${tache.nom}` : ''} onFermer={onFermer}>
      {tache ? <Contenu key={`${tache.bassin}-${tache.id}`} tache={tache} maintenant={maintenant} onRepondre={(r) => onRepondre(tache, r)} onSaisir={() => onSaisir(tache)} /> : null}
    </FeuilleBas>
  );
}

function Contenu({ tache, maintenant, onRepondre, onSaisir }: { tache: Tache; maintenant: Date; onRepondre: (r: Reponse) => void; onSaisir: () => void }) {
  const c = useCouleurs();
  const [qte, setQte] = useState(tache.quantite != null ? nombre(tache.quantite, 2) : '');
  const [annuler, setAnnuler] = useState(false);
  const [motif, setMotif] = useState<string | null>(null);
  const [autre, setAutre] = useState('');
  const lue = qte.trim() ? lireNombre(qte) : null;
  const fauteQte = qte.trim() && (lue === null || lue < 0) ? 'Nombre positif attendu' : null;
  const close = tache.faite || tache.etat === 'annule' || tache.etat === 'plus_tard';

  return (
    <View style={{ gap: 14 }}>
      {tache.pourquoi ? (
        <View testID="feuille-pourquoi" style={{ gap: 4 }}>
          <Text style={[texte.labelLg, { color: c.secondary }]}>Pourquoi ?</Text>
          <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{tache.pourquoi}</Text>
        </View>
      ) : null}

      {close ? (
        <Button testID="feuille-defaire" titre="Remettre à faire" genre="secondaire" onPress={() => onRepondre({ etat: 'defait' })} />
      ) : null}

      {!tache.faite && tache.etat !== 'annule' && !annuler ? (
        <>
          {tache.cochable ? (
            <View style={{ gap: 8 }}>
              {tache.quantite != null ? (
                <Field
                  testID="feuille-quantite" libelle="Quantité donnée" aide={`prévu ${nombre(tache.quantite, 2)} ${tache.unite}`}
                  unite={tache.unite} nombreSaisi keyboardType="decimal-pad" value={qte} onChangeText={setQte} erreur={fauteQte}
                />
              ) : null}
              <Button testID="feuille-fait" titre="Fait" genre="fonce" desactive={!!fauteQte} onPress={() => onRepondre({ etat: 'fait', quantite: lue })} />
            </View>
          ) : (
            <Button testID="feuille-saisir" titre="Saisir les mesures" genre="fonce" onPress={onSaisir} />
          )}
          <View style={{ gap: 6 }}>
            <Text style={[texte.labelLg, { color: c.onSurface }]}>Plus tard</Text>
            <View style={{ flexDirection: 'row', gap: 8, flexWrap: 'wrap' }}>
              {choixPlusTard(maintenant).map((p) => (
                <Button key={p.cle} testID={`feuille-plus-tard-${p.cle}`} titre={p.titre} genre="secondaire" style={{ flexGrow: 1 }} onPress={() => onRepondre({ etat: 'plus_tard', choix: p.cle })} />
              ))}
            </View>
          </View>
          <Button testID="feuille-annuler" titre="Annuler la tâche" genre="tertiaire" onPress={() => setAnnuler(true)} />
        </>
      ) : null}

      {annuler ? (
        <View style={{ gap: 8 }}>
          <Text style={[texte.labelLg, { color: c.onSurface }]}>Pourquoi l’annuler ?</Text>
          <View style={{ flexDirection: 'row', gap: 8, flexWrap: 'wrap' }}>
            {MOTIFS_ANNULATION.map((m) => (
              <Button key={m} testID={`motif-${m}`} titre={m} genre={motif === m ? 'fonce' : 'secondaire'} style={{ flexGrow: 1 }} onPress={() => setMotif(m)} />
            ))}
          </View>
          {motif === 'Autre' ? <Field testID="motif-autre" libelle="Motif" value={autre} onChangeText={setAutre} maxLength={120} /> : null}
          <Button
            testID="feuille-annuler-confirmer" titre="Annuler la tâche" genre="principal"
            desactive={!motif || (motif === 'Autre' && !autre.trim())}
            onPress={() => motif && onRepondre({ etat: 'annule', motif: motif === 'Autre' ? autre.trim() : motif })}
          />
          <Button titre="Retour" genre="tertiaire" onPress={() => setAnnuler(false)} />
        </View>
      ) : null}
    </View>
  );
}
