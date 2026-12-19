/* Service worker : l'app s'ouvre sans réseau ; les données affichées sont les dernières reçues. */
const VERSION = "bftsim-v2";
const COQUILLE = ["/", "/app/app.js", "/app/style.css", "/app/manifest.webmanifest",
  "/app/icone-192.png", "/app/icone-512.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(COQUILLE)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const r = e.request, url = new URL(r.url);
  if (url.origin !== location.origin || r.method !== "GET") return;   // PUT/POST : jamais en cache
  // Réseau d'abord (données à jour), cache si hors ligne.
  e.respondWith(fetch(r).then((rep) => {
    if (rep.ok) { const copie = rep.clone(); caches.open(VERSION).then((c) => c.put(r, copie)); }
    return rep;
  }).catch(() => caches.match(r).then((m) => m || (r.mode === "navigate" ? caches.match("/") : Response.error()))));
});
