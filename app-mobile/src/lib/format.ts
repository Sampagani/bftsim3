/* Nombres et dates en français, sans dépendre d'Intl (absent ou partiel selon le moteur JS). */

const ESPACE = '\u202f'; // espace fine insécable : milliers, avant %, unités

export function nombre(x: number | null | undefined, decimales = 1): string {
  if (x === null || x === undefined || Number.isNaN(Number(x))) return '—';
  const n = Number(x);
  const arrondi = n.toFixed(decimales);
  let [ent, dec] = arrondi.split('.');
  const signe = ent.startsWith('-') ? '-' : '';
  ent = ent.replace('-', '').replace(/\B(?=(\d{3})+(?!\d))/g, ESPACE);
  if (dec) dec = dec.replace(/0+$/, '');
  return signe + ent + (dec ? ',' + dec : '');
}

export function avecUnite(x: number | null | undefined, unite: string, decimales = 1): string {
  const v = nombre(x, decimales);
  return unite ? v + ESPACE + unite : v;
}

/** « 12,5 » ou « 12.5 » → 12.5 ; vide ou illisible → null. */
export function lireNombre(s: string): number | null {
  const t = s.trim().replace(/\s/g, '').replace(',', '.');
  if (t === '') return null;
  const n = Number(t);
  return Number.isFinite(n) ? n : null;
}

const JOURS = ['dimanche', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'];
const MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
const MOIS_COURT = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];

/** « 2026-12-19 » → « samedi 19 décembre ». */
export function dateLongue(iso: string): string {
  const [a, m, j] = iso.slice(0, 10).split('-').map(Number);
  const d = new Date(a, m - 1, j, 12);
  return `${JOURS[d.getDay()]} ${j} ${MOIS[m - 1]}`;
}

/** Date du jour `j` du cycle, « AAAA-MM-JJ » (calcul en UTC : pas de décalage d'heure d'été). */
export function dateDuJour(miseEnEau: string, j: number): string {
  const d = new Date(`${miseEnEau.slice(0, 10)}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + j);
  return d.toISOString().slice(0, 10);
}

/** Horodatage du serveur → « 19 déc., 20:10 ». */
export function quand(iso: string): string {
  const d = new Date(iso.includes('T') || iso.includes(' ') ? iso.replace(' ', 'T') : iso + 'T12:00:00');
  if (Number.isNaN(d.getTime())) return iso;
  const h = String(d.getHours()).padStart(2, '0');
  const mn = String(d.getMinutes()).padStart(2, '0');
  return `${d.getDate()} ${MOIS_COURT[d.getMonth()]}, ${h}:${mn}`;
}

/** Millisecondes → « 19:05 » (heure du téléphone). */
export function quandHeure(ms: number): string {
  const d = new Date(ms);
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
}
