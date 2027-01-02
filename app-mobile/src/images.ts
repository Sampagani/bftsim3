/* Photos de l'app, à un seul endroit (AGENTS.md). Elles viennent des photos du guide (`guide/images/`). */
export const photosBassin = {
  bassin: require('@/assets/images/bassin/bassin.webp'),
  serre: require('@/assets/images/bassin/serre.webp'),
  poissons: require('@/assets/images/bassin/poissons.webp'),
  eau: require('@/assets/images/bassin/eau.webp'),
  aliment: require('@/assets/images/bassin/aliment.webp'),
  entretien: require('@/assets/images/bassin/entretien.webp'),
  vente: require('@/assets/images/bassin/vente.webp'),
  energie: require('@/assets/images/bassin/energie.webp'),
  produits: require('@/assets/images/bassin/produits.webp'),
  charges: require('@/assets/images/bassin/charges.webp'),
} as const;

/** Photo d'exemple d'un bassin, choisie par son identifiant : il garde la sienne, même quand l'ordre change. */
const PHOTOS = [photosBassin.bassin, photosBassin.serre] as const;
export const photoDuBassin = (id: string) => PHOTOS[[...id].reduce((n, x) => n + x.charCodeAt(0), 0) % PHOTOS.length];
