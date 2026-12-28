// Network, the on-phone outbox and draft, and photo shrinking.
export const net = { saved: false };
export class Offline extends Error { constructor() { super('مافي نت. جرّب لما الشبكة ترجع'); } }

export async function api(path, body, { raw, wait = 25e3 } = {}) {
  let r, j;
  try {
    r = await fetch('/api' + path, { method: body ? 'POST' : 'GET', headers: body ? { 'x-dullna': '1', 'content-type': raw ? 'application/octet-stream' : 'application/json' } : {}, body: raw ? body : body && JSON.stringify(body), signal: AbortSignal.timeout(wait) });
    j = await r.json();
  } catch { net.saved = true; throw new Offline(); }
  net.saved = r.headers.has('x-saved');
  if (!r.ok) throw Object.assign(new Error(j.error), { status: r.status });
  return j;
}

const idb = new Promise((ok, no) => { const q = indexedDB.open('dullna', 1); q.onupgradeneeded = () => q.result.createObjectStore('kv'); q.onsuccess = () => ok(q.result); q.onerror = () => no(q.error); });
const kv = async (mode, fn) => { const s = (await idb).transaction('kv', mode).objectStore('kv'), q = fn(s); return new Promise((ok, no) => { q.onsuccess = () => ok(q.result); q.onerror = () => no(q.error); }); };
export const load = k => kv('readonly', s => s.get(k));
export const save = (k, v) => kv('readwrite', s => s.put(v, k));
export const drop = k => kv('readwrite', s => s.delete(k));
export const wipe = async () => { await kv('readwrite', s => s.clear()); await Promise.all(['data', 'img'].map(k => caches.delete(k))); };

let sending = null;
export const outbox = async me => (await load('outbox') ?? []).filter(x => x.user === me);
const change = async fn => save('outbox', fn(await load('outbox') ?? []));
export const queue = item => change(l => [...l, item]);
export const unqueue = client => change(l => l.filter(x => x.client !== client));
// Sends waiting works one by one. The server ignores a repeat of the same `client`.
export function flush(me) {
  return sending ??= (async () => {
    const done = {};
    for (const x of await outbox(me)) {
      if (x.error) continue;
      const files = [x.thumb, x.mid, x.orig].filter(Boolean), meta = { client: x.client, kind: x.kind, title: x.title, body: x.body, skill: x.skill, need: x.need, sizes: { thumb: x.thumb?.size ?? 0, mid: x.mid?.size ?? 0, orig: x.orig?.size ?? 0 } };
      const j = new TextEncoder().encode(JSON.stringify(meta)), n = new DataView(new ArrayBuffer(4)); n.setUint32(0, j.length);
      try { done[x.client] = (await api('/posts', new Blob([n, j, ...files]), { raw: true, wait: 240e3 })).id; await unqueue(x.client); }
      catch (e) { if (e instanceof Offline || e.status >= 500 || e.status === 429 || e.status === 401) break; await change(l => l.map(y => y.client === x.client ? { ...y, error: e.message } : y)); }
    }
    return done;
  })().finally(() => { sending = null; });
}

async function shrink(bmp, side, max) {
  let k = Math.min(1, side / Math.max(bmp.width, bmp.height)), q = .82;
  for (let i = 0; ; i++) {
    const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(bmp.width * k)); c.height = Math.max(1, Math.round(bmp.height * k));
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.imageSmoothingQuality = 'high'; g.drawImage(bmp, 0, 0, c.width, c.height);
    const b = await new Promise(r => c.toBlob(r, 'image/jpeg', q)); if (!b) throw new Error('الصورة كبيرة على التلفون ده');
    if (b.size <= max || i > 9) return b;
    if (q > .55) q -= .09; else k *= .82;
  }
}
// Redrawing also drops hidden details such as the place the photo was taken.
export async function photo(file) {
  let bmp; try { bmp = await createImageBitmap(file, { imageOrientation: 'from-image' }); } catch { throw new Error('ما قدرنا نفتح الصورة دي. جرّب صورة تانية'); }
  const thumb = await shrink(bmp, 560, 58e3), mid = await shrink(bmp, 1280, 245e3);
  return { thumb, mid, bmp };
}
export const original = async bmp => { const b = await shrink(bmp, 4000, 5.8e6); return b; };
