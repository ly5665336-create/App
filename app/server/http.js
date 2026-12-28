import { createServer } from 'node:http';
import { createReadStream, readFileSync, readdirSync, statSync } from 'node:fs';
import { join, extname, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { brotliCompressSync, gzipSync } from 'node:zlib';
import { Fail, esc, sha } from './util.js';

const PUBLIC = join(dirname(fileURLToPath(import.meta.url)), '../public');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json' };
const CSP = "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; font-src 'self'; connect-src 'self'; manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'";

function loadStatic() {
  const names = readdirSync(PUBLIC), version = sha(names.map(n => sha(readFileSync(join(PUBLIC, n)))).join('')).slice(0, 12), files = new Map();
  for (const n of names) {
    let data = readFileSync(join(PUBLIC, n)); if (n === 'sw.js') data = Buffer.from(data.toString().replace('__VERSION__', version));
    const zip = !['.png', '.woff2'].includes(extname(n));
    files.set('/' + n, { type: TYPES[extname(n)], etag: `"${sha(data).slice(0, 16)}"`, data, br: zip && brotliCompressSync(data), gz: zip && gzipSync(data) });
  }
  files.set('/', files.get('/index.html'));
  return files;
}

async function read(req, max) {
  const parts = []; let n = 0;
  for await (const c of req) { n += c.length; if (n > max) throw new Fail(413, 'الحجم أكبر من المسموح'); parts.push(c); }
  return Buffer.concat(parts);
}

// A page of a few kilobytes that opens from a chat link with no app and no script.
function sharePage(kind, x, base) {
  const title = kind === 'w' ? x.title : x.q, text = kind === 'w' ? x.body : x.summary.join(' · ') || 'قعدة في ضُلّنا';
  const pic = kind === 'w' && x.kind === 'image' ? `/i/${x.id}/t` : '';
  return `<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(title)} | ضُلّنا</title><meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(text.slice(0, 180))}">${pic ? `<meta property="og:image" content="${esc(base + pic)}">` : ''}<style>body{margin:0;background:#fff7ee;color:#14312a;font:17px/1.8 Tahoma,sans-serif}main{max-width:480px;margin:auto;padding:20px}img{width:100%;height:auto;border-radius:20px}h1{font-size:24px;line-height:1.5;margin:14px 0 4px}p{white-space:pre-line;margin:8px 0}a{display:block;text-align:center;background:#0f4137;color:#fff3e2;padding:14px;border-radius:26px;text-decoration:none;font-weight:700;margin-top:24px}small{color:#5b6d65}</style></head><body><main>${pic ? `<img src="${pic}" alt="${esc(title)}">` : ''}<h1>${esc(title)}</h1><small>${esc(x.by.name)}</small>${kind === 'w' ? `<p>${esc(x.body)}</p>` : x.summary.length ? `<ol>${x.summary.map(l => `<li>${esc(l)}</li>`).join('')}</ol>` : '<p>لسه مافي خلاصة.</p>'}<a href="/#/${kind === 'w' ? 'work' : 'sit'}/${x.id}">افتح في ضُلّنا</a></main></body></html>`;
}

export function serve({ api, base = '', secure = false, trustProxy = false }) {
  const files = loadStatic();
  return createServer(async (req, res) => {
    const url = new URL(req.url, 'http://x'), path = url.pathname, get = req.method === 'GET' || req.method === 'HEAD';
    res.setHeader('X-Content-Type-Options', 'nosniff'); res.setHeader('Referrer-Policy', 'same-origin'); res.setHeader('Content-Security-Policy', CSP);
    if (secure) res.setHeader('Strict-Transport-Security', 'max-age=31536000');
    const token = /(?:^|;\s*)s=([\w-]+)/.exec(req.headers.cookie ?? '')?.[1];
    const pack = (type, data, extra = {}) => {
      const zip = data.length > 900 && /\bgzip\b/.test(req.headers['accept-encoding'] ?? '');
      const body = zip ? gzipSync(data) : data;
      res.writeHead(res.statusCode, { 'Content-Type': type, 'Content-Length': body.length, ...(zip && { 'Content-Encoding': 'gzip' }), ...extra }); res.end(req.method === 'HEAD' ? undefined : body);
    };
    const json = x => pack('application/json; charset=utf-8', Buffer.from(JSON.stringify(x)), { 'Cache-Control': 'no-store' });
    try {
      if (path.startsWith('/api/')) {
        const post = req.method === 'POST'; if (!get && !post) throw new Fail(405, 'الطلب ما مظبوط');
        // A custom header cannot be sent by a form or link on another site.
        if (post && req.headers['x-dullna'] !== '1') throw new Fail(403, 'الطلب ما مظبوط');
        let raw, body; const upload = post && path === '/api/posts';
        if (post) { if (upload && !token) throw new Fail(401, 'ادخل بحسابك أول'); raw = await read(req, upload ? 6.5e6 : 20e3); if (!upload) try { body = raw.length ? JSON.parse(raw) : {}; } catch { throw new Fail(400, 'الطلب ما مظبوط'); } }
        if (body !== undefined && (body === null || typeof body !== 'object')) throw new Fail(400, 'الطلب ما مظبوط');
        const ip = (trustProxy && req.headers['x-forwarded-for']?.split(',').at(-1).trim()) || req.socket.remoteAddress;
        const session = t => res.setHeader('Set-Cookie', `s=${t ?? ''}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${t ? 180 * 86400 : 0}${secure ? '; Secure' : ''}`);
        return json(await api.handle({ method: post ? 'POST' : 'GET', path: path.slice(4), query: Object.fromEntries(url.searchParams), body, raw, token, ip, session }));
      }
      if (!get) throw new Fail(405, 'الطلب ما مظبوط');
      let m = /^\/i\/([\w-]+)\/([tmo])$/.exec(path);
      if (m) {
        const file = api.image(m[1], m[2], token); let size; try { size = statSync(file).size; } catch { throw new Fail(404, 'الصورة ما موجودة'); }
        res.writeHead(200, { 'Content-Type': 'image/jpeg', 'Content-Length': size, 'Cache-Control': 'private, max-age=2592000' });
        return req.method === 'HEAD' ? res.end() : createReadStream(file).on('error', () => res.destroy()).pipe(res);
      }
      m = /^\/([wq])\/([\w-]+)$/.exec(path);
      if (m) return pack(TYPES['.html'], Buffer.from(sharePage(m[1], api.share(m[1], m[2]), base)), { 'Cache-Control': 'no-cache' });
      const f = files.get(path); if (!f) throw new Fail(404, 'الصفحة دي ما موجودة');
      const head = { 'Content-Type': f.type, ETag: f.etag, 'Cache-Control': 'no-cache', Vary: 'Accept-Encoding' };
      if (req.headers['if-none-match'] === f.etag) return res.writeHead(304, head).end();
      const ae = req.headers['accept-encoding'] ?? '', [enc, data] = f.br && /\bbr\b/.test(ae) ? ['br', f.br] : f.gz && /\bgzip\b/.test(ae) ? ['gzip', f.gz] : ['', f.data];
      res.writeHead(200, { ...head, 'Content-Length': data.length, ...(enc && { 'Content-Encoding': enc }) }); res.end(req.method === 'HEAD' ? undefined : data);
    } catch (e) {
      if (!(e instanceof Fail)) console.error(e);
      if (res.headersSent) return res.destroy();
      if (e.status === 413) res.setHeader('Connection', 'close');
      res.statusCode = e instanceof Fail ? e.status : 500; const error = e instanceof Fail ? e.message : 'حصلت مشكلة عندنا. جرّب تاني';
      if (path.startsWith('/api/')) json({ error }); else pack(TYPES['.html'], Buffer.from(`<!DOCTYPE html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>ضُلّنا</title><body style="font:18px/1.8 Tahoma;text-align:center;padding:60px 20px;background:#fff7ee;color:#14312a"><p>${esc(error)}</p><a href="/" style="color:#0f4137">افتح ضُلّنا</a>`));
    }
  });
}
