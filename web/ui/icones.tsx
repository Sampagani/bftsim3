import type { SVGProps } from 'react';

/** Petites icônes au trait, toujours accompagnées d'un texte (jamais seules). */
const TRACES = {
  recherche: (
    <>
      <circle cx="11" cy="11" r="6.5" />
      <path d="m16 16 4.5 4.5" />
    </>
  ),
  info: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 11v5" />
      <path d="M12 8h.01" />
    </>
  ),
};

export function Icone({ nom, ...reste }: { nom: keyof typeof TRACES } & SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.75"
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" focusable="false" {...reste}>
      {TRACES[nom]}
    </svg>
  );
}
