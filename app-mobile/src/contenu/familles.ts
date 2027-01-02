import type { Famille } from '@/types/contenu';

export const FAMILLES: readonly Famille[] = [
  { cle: 'eau', nom: 'L’eau', resume: 'Ce que les poissons respirent et ressentent chaque jour.' },
  { cle: 'azote', nom: 'L’azote', resume: 'Les déchets des poissons, que les bactéries transforment.' },
  { cle: 'mineraux', nom: 'Les minéraux', resume: 'Ce qui garde le pH stable et nourrit le floc.' },
  { cle: 'floc', nom: 'Le floc', resume: 'La quantité de floc dans l’eau.' },
  { cle: 'pesee', nom: 'La pesée', resume: 'La croissance des poissons.' },
  { cle: 'journee', nom: 'Aliment et morts', resume: 'Ce qui a été donné et perdu dans la journée.' },
  { cle: 'ajouts', nom: 'Ajouté ou retiré', resume: 'Tout ce que vous avez mis dans le bassin ou sorti du bassin.' },
];
