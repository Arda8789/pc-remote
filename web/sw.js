// Uygulama kabuğu: önce ağ (her zaman en güncel sürüm), internet yoksa önbellek (ana ekrandan çevrimdışı açılır).
const CACHE = 'tactpad-v88';
const FILES = ['./', 'index.html', 'style.css?v=88', 'style2.css?v=88', 'themes.css?v=88', 'themes.js?v=88', 'app.js?v=88', 'wheel.js?v=88', 'qrcode.js', 'icon.svg?v=6', 'hub-logo.svg', 'wheel-tactpad.webp', 'icon-180.png?v=6', 'manifest.webmanifest'];
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).catch(() => {}).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  if (u.pathname.includes('/themes/') || u.pathname.endsWith('version.json') || u.pathname.endsWith('env.js')) return; // her zaman ağdan
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    try {
      const ctl = new AbortController(); const to = setTimeout(() => ctl.abort(), 4000);
      const r = await fetch(e.request, { cache: 'no-cache', signal: ctl.signal }); clearTimeout(to);
      if (r.ok) c.put(e.request, r.clone());
      return r;
    } catch (err) {
      return (await c.match(e.request)) || (await c.match('index.html')) || Response.error();
    }
  })());
});
