// Hull Breaker's service worker: the game page works offline once it has loaded, and can be added to the Home Screen.
// The page's own files are fetched fresh when the network is there (so an update shows on the next visit) and
// come from this cache when it isn't. The deck packs are cached by the page itself (shell.js, cache "hb-packs").
const CACHE = 'hb-shell-v2';
const SHELL = ['./', 'index.html', 'shell.js', 'hb.js', 'store.js', 'trailer.js', 'music.js', 'hullbreaker.wasm', 'manifest.webmanifest',
  'fonts/Silkscreen-Regular.ttf', 'fonts/Teko.ttf', 'fonts/VT323-Regular.ttf', 'icon-192.png', 'icon-512.png', 'icon-180.png'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).catch(() => {}).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith('hb-shell-') && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  // only the page's own folder: packs are handled by the page, other pages on the site are left alone
  const base = new URL('./', self.registration.scope).pathname;
  if (!u.pathname.startsWith(base) || u.pathname.slice(base.length).includes('/') && !u.pathname.slice(base.length).startsWith('fonts/')) return;
  e.respondWith(fetch(e.request).then((r) => {
    if (r.ok) { const copy = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, copy)); }
    return r;
  }).catch(() => caches.match(e.request, { ignoreSearch: true }).then((r) => r || Response.error())));
});
