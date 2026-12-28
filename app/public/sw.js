const V = 'app-__VERSION__', DATA = 'data', IMG = 'img';
const SHELL = ['/', '/app.css', '/app.js', '/store.js', '/icons.js', '/alexandria.woff2', '/dullna.webmanifest', '/icon-192.png'];
const PRIVATE = /^\/api\/(threads|mod|cases|blocks)/; // never kept on the phone

self.addEventListener('install', e => e.waitUntil(caches.open(V).then(c => c.addAll(SHELL.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => ![V, DATA, IMG].includes(k)).map(k => caches.delete(k)))).then(() => self.clients.claim())));

async function trim(cache, max) { const ks = await cache.keys(); await Promise.all(ks.slice(0, Math.max(0, ks.length - max)).map(k => cache.delete(k))); }
async function data(e) {
  const cache = await caches.open(DATA);
  try {
    const r = await fetch(e.request, { signal: AbortSignal.timeout(9000) });
    if (r.ok && !PRIVATE.test(new URL(e.request.url).pathname)) { const copy = r.clone(); e.waitUntil(cache.delete(e.request).then(() => cache.put(e.request, copy)).then(() => trim(cache, 80))); }
    return r;
  } catch (err) {
    const old = await cache.match(e.request); if (!old) throw err;
    const h = new Headers(old.headers); h.set('x-saved', '1'); h.delete('content-encoding'); h.delete('content-length');
    return new Response(await old.blob(), { headers: h });
  }
}
async function image(e) {
  const cache = await caches.open(IMG), old = await cache.match(e.request); if (old) return old;
  const r = await fetch(e.request); if (r.ok) { const copy = r.clone(); e.waitUntil(cache.put(e.request, copy).then(() => trim(cache, 150))); }
  return r;
}
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  if (u.pathname.startsWith('/api/')) e.respondWith(data(e));
  else if (/^\/i\/[\w-]+\/[tm]$/.test(u.pathname)) e.respondWith(image(e));
  else if (SHELL.includes(u.pathname)) e.respondWith(caches.open(V).then(c => c.match(u.pathname)).then(r => r ?? fetch(e.request)));
});
