import type { Metadata, Viewport } from 'next';
import localFont from 'next/font/local';
import type { ReactNode } from 'react';

import { Cadre } from '@/ui/cadre';
import './maree.css';

const serif = localFont({
  src: [
    { path: './fonts/Fraunces-SemiBold.woff2', weight: '600', style: 'normal' },
    { path: './fonts/Fraunces-SemiBoldItalic.woff2', weight: '600', style: 'italic' },
  ],
  variable: '--f-serif',
});
const sans = localFont({ src: './fonts/DMSans-Variable.woff2', weight: '400 700', variable: '--f-sans' });
const mono = localFont({
  src: [
    { path: './fonts/DMMono-Regular.woff2', weight: '400' },
    { path: './fonts/DMMono-Medium.woff2', weight: '500' },
  ],
  variable: '--f-mono',
});

export const metadata: Metadata = {
  title: 'BFTSim · Résultats',
  description: 'Résultats de simulation d’élevage de tilapia en biofloc',
  robots: { index: false },
};
export const viewport: Viewport = {
  themeColor: [
    { media: '(prefers-color-scheme: light)', color: '#f4efe3' },
    { media: '(prefers-color-scheme: dark)', color: '#071e20' },
  ],
};

export default function Racine({ children }: { children: ReactNode }) {
  return (
    <html lang="fr" className={`${serif.variable} ${sans.variable} ${mono.variable}`}>
      <body><Cadre>{children}</Cadre></body>
    </html>
  );
}
