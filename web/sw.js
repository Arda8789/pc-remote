// Uygulama kabuğunu önbellekte tutar: ana ekrandan anında açılır, arka planda güncellenir.
const CACHE = 'tactpad-v20';
const FILES = ['./', 'index.html', 'style.css?v=20', 'themes.css?v=20', 'themes.js?v=20', 'app.js?v=20', 'qrcode.js', 'env.js', 'icon.svg', 'icon-180.png', 'manifest.webmanifest'];
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(CACHE).then(async (c) => {
    const hit = await c.match(e.request, { ignoreSearch: false });
    const net = fetch(e.request).then((r) => { if (r.ok) c.put(e.request, r.clone()); return r; }).catch(() => hit);
    return hit || net;
  }));
});
