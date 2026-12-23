/* J06 : retour au toucher quand une tâche est notée. Sans effet en web et sur un téléphone sans
 * vibreur : une erreur ici ne doit jamais empêcher la saisie. */
import * as Haptics from 'expo-haptics';

export function vibrer(genre: 'succes' | 'leger' = 'succes'): void {
  const p = genre === 'succes'
    ? Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success)
    : Haptics.selectionAsync();
  p.catch(() => undefined);
}
