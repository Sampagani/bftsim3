import type { Metadata } from 'next';

import { Calculs } from '@/ui/calculs';

export const metadata: Metadata = { title: 'BFTSim · Calculs' };

export default function Page() {
  return <Calculs />;
}
