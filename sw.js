/* Wakhi Voice offline support.
   After the first visit, the page, the sentences and the fonts are kept on the device,
   so the app opens and records with weak or no internet.
   Change VERSION when you upload a new index.html or sentences.js. */
const VERSION = 'wakhi-voice-v1';
const CORE = ['./', './index.html', './sentences.js', './manifest.webmanifest', './wakhi-serif.woff2',
  './icon-32.png', './icon-64.png', './icon-180.png', './icon-192.png', './icon-512.png', './icon-maskable-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const isFont = url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com';
  if (url.origin !== location.origin && !isFont) return;

  e.respondWith(caches.open(VERSION).then(async cache => {
    const cached = await cache.match(req, { ignoreSearch: !isFont, ignoreVary: true });
    if (isFont && cached) return cached;              // fonts never change
    const fresh = fetch(req).then(res => {             // update the copy in the background
      if (res && (res.ok || res.type === 'opaque')) cache.put(req, res.clone());
      return res;
    }).catch(() => null);
    if (cached) { e.waitUntil(fresh); return cached; }  // show the saved copy at once
    const res = await fresh;
    if (res) return res;
    if (req.mode === 'navigate') return (await cache.match('./index.html')) || Response.error();
    return Response.error();
  }));
});
