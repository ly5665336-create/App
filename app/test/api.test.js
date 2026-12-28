import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, existsSync, readdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { openDb } from '../server/db.js';
import { createApi } from '../server/api.js';
import { serve } from '../server/http.js';
import { cleanJpeg, contact } from '../server/util.js';

const seg = (m, d) => Buffer.concat([Buffer.from([0xff, m, (d.length + 2) >> 8, (d.length + 2) & 255]), d]);
const jpeg = Buffer.concat([Buffer.from([0xff, 0xd8]), seg(0xe1, Buffer.from('Exif GPS 15.5 32.5')), seg(0xc0, Buffer.from([8, 0, 40, 0, 60, 1, 1, 0x11, 0])), seg(0xda, Buffer.from([1, 1, 0, 0, 63, 0])), Buffer.from([1, 2, 3, 0xff, 0xd9])]);
const HOUR = 36e5;

async function world() {
  let t = Date.UTC(2027, 0, 1), code = ''; const dir = mkdtempSync(join(tmpdir(), 'dullna-')), db = openDb(':memory:');
  const api = createApi({ db, dir, secret: 'x', now: () => t, send: async m => { code = m.code; }, mods: ['mod1@a.sd', 'mod2@a.sd'] });
  const server = serve({ api, base: 'https://d.example' }); await new Promise(r => server.listen(0, r)); const url = `http://localhost:${server.address().port}`;
  const client = () => { let cookie = ''; return async (path, body, headers = {}) => {
    const bin = Buffer.isBuffer(body), r = await fetch(url + path, { method: body ? 'POST' : 'GET', headers: { cookie, ...(body && { 'x-dullna': '1' }), ...headers }, body: body && (bin ? body : JSON.stringify(body)) });
    const c = r.headers.getSetCookie()[0]; if (c) cookie = c.split(';')[0];
    const s = await r.text(); let j; try { j = JSON.parse(s); } catch { j = { html: s }; } return { status: r.status, ...j };
  }; };
  const join_ = async (name, to = `${name}@a.sd`) => { const c = client(); await c('/api/login/code', { contact: to }); const v = await c('/api/login/verify', { contact: to, code }); assert.equal(v.status, 200); const m = await c('/api/me', { name, skills: ['رسم'], agree: true }); c.id = m.me.id; return c; };
  return { db, dir, api, client, join: join_, url, code: () => code, go: ms => { t += ms; }, now: () => t, end: () => { server.close(); server.closeAllConnections(); } };
}
const frame = (o, ...files) => { const j = Buffer.from(JSON.stringify(o)), n = Buffer.alloc(4); n.writeUInt32BE(j.length); return Buffer.concat([n, j, ...files]); };
const write = (c, need = 'rai', extra = {}) => c('/api/posts', frame({ client: Math.random() + '', kind: 'text', title: 'عنوان', body: 'كلام', skill: 'كتابة', need, ...extra }));

test('contacts and photo metadata', () => {
  assert.equal(contact('٠٩١٢٣٤٥٦٧٨').to, '+249912345678'); assert.equal(contact('+44 7700 900123').to, '+447700900123'); assert.throws(() => contact('12'));
  const c = cleanJpeg(jpeg); assert.deepEqual([c.w, c.h], [60, 40]); assert.ok(!c.data.includes('GPS')); assert.throws(() => cleanJpeg(Buffer.from('<svg onload=1></svg>........')));
});

test('login codes: wrong guesses, expiry, reuse, resend wait', async () => {
  const w = await world(), c = w.client(), to = 'a@a.sd';
  assert.equal((await c('/api/login/code', { contact: to })).status, 200); assert.equal((await c('/api/login/code', { contact: to })).status, 429);
  const good = w.code(), bad = good === '000000' ? '000001' : '000000';
  for (let i = 0; i < 5; i++) assert.equal((await c('/api/login/verify', { contact: to, code: bad })).status, 400);
  assert.equal((await c('/api/login/verify', { contact: to, code: good })).status, 400, 'locked after five tries');
  w.go(6e4); await c('/api/login/code', { contact: to }); w.go(11 * 6e4); assert.equal((await c('/api/login/verify', { contact: to, code: w.code() })).status, 400, 'expired');
  await c('/api/login/code', { contact: to }); assert.equal((await c('/api/login/verify', { contact: to, code: w.code() })).status, 200); assert.equal((await c('/api/login/verify', { contact: to, code: w.code() })).status, 400, 'single use');
  assert.equal((await write(c)).status, 403, 'needs a finished profile'); assert.equal((await c('/api/me', { name: 'س', skills: ['رسم'] })).status, 400, 'must agree to rules and age');
  w.end();
});

test('works: photo upload, resend safety, answers shaped by the need, private numbers', async () => {
  const w = await world(), a = await w.join('إسراء'), b = await w.join('محمد'), out = w.client();
  const f = frame({ client: 'k1', kind: 'image', title: 'جَبَنة <b>', skill: 'رسم', need: 'rai', sizes: { thumb: jpeg.length, mid: jpeg.length } }, jpeg, jpeg);
  const p = await a('/api/posts', f); assert.equal((await a('/api/posts', f)).id, p.id, 'a retry makes no second work'); assert.equal(readdirSync(join(w.dir, 'img')).length, 2);
  assert.equal((await b(`/api/posts/${p.id}/reply`, { b: 'نقد بس' })).status, 400, 'praise first');
  const r = await b(`/api/posts/${p.id}/reply`, { a: 'الألوان', b: 'الضل' }); assert.equal(r.status, 200); assert.equal((await a(`/api/posts/${p.id}/reply`, { a: 'x' })).status, 400);
  await b(`/api/posts/${p.id}/cheer`, {});
  assert.equal((await a(`/api/posts/${p.id}`)).cheers, 1); const seen = await b(`/api/posts/${p.id}`); assert.ok(!('cheers' in seen) && !JSON.stringify(seen).includes('cheers'));
  assert.equal((await b(`/api/replies/${r.reply.id}/help`, {})).status, 404, 'only the author marks help'); await a(`/api/replies/${r.reply.id}/help`, {}); assert.equal((await b(`/api/users/${b.id}`)).helped, 1);
  await b(`/api/users/${a.id}/follow`, {}); assert.equal((await a(`/api/users/${a.id}`)).followers, 1); assert.ok(!('followers' in await b(`/api/users/${a.id}`)));
  const show = await write(a, 'ard'); assert.equal((await b(`/api/posts/${show.id}/reply`, { a: 'x' })).status, 400);
  assert.equal((await out('/api/explore?q=' + encodeURIComponent('جبنه'))).list.length, 1, 'search ignores marks'); assert.equal((await out('/api/explore?q=%25')).list.length, 0);
  const page = await out('/w/' + p.id); assert.ok(page.html.includes('&#60;b&#62;') && page.html.includes(`https://d.example/i/${p.id}/t`));
  await a('/api/me/privacy', { vis: 'members', dm: 'all' }); assert.equal((await out(`/api/posts/${p.id}`)).status, 404); assert.equal((await out(`/i/${p.id}/t`)).status, 404); assert.equal((await b(`/api/posts/${p.id}`)).status, 200);
  assert.equal((await b(`/api/posts/${p.id}/delete`, {})).status, 404); await a('/api/me/delete', {}); assert.ok(!existsSync(join(w.dir, 'img', `${p.id}-t.jpg`))); assert.equal((await b(`/api/posts/${p.id}`)).status, 404);
  w.end();
});

test('one of five in the feed is waiting for a first answer', async () => {
  const w = await world(), a = await w.join('a'), b = await w.join('b'), first = await write(a, 'rai', { title: 'قديم' });
  for (let i = 0; i < 12; i++) { w.go(HOUR * 2); await write(a, 'ard'); }
  const { list } = await b('/api/feed'); assert.equal(list[4].id, first.id); assert.equal(list[4].waiting, true); w.end();
});

test('sittings: twelve seats, removal, end, summary', async () => {
  const w = await world(), h = await w.join('host'), s = await h('/api/sits', { q: 'سؤال؟', minutes: 60 }), people = [];
  for (let i = 0; i < 12; i++) people.push(await w.join('p' + i));
  for (let i = 0; i < 11; i++) assert.equal((await people[i](`/api/sits/${s.id}/say`, { body: 'سلام' })).status, 200);
  assert.equal((await people[11](`/api/sits/${s.id}/say`, { body: 'سلام' })).status, 409); assert.equal((await people[11](`/api/sits/${s.id}`)).lines.length, 11, 'reading stays open');
  assert.equal((await people[1](`/api/sits/${s.id}/out`, { user: people[0].id })).status, 403); await h(`/api/sits/${s.id}/out`, { user: people[0].id });
  assert.equal((await people[0](`/api/sits/${s.id}/say`, { body: 'تاني' })).status, 403); assert.equal((await h(`/api/sits/${s.id}`)).lines.length, 10); assert.equal((await people[11](`/api/sits/${s.id}/say`, { body: 'أنا' })).status, 200);
  assert.equal((await h(`/api/sits/${s.id}/summary`, { summary: 'x' })).status, 400); w.api.sweep(); w.go(HOUR); w.api.sweep();
  assert.ok((await h('/api/notices')).list.some(n => n.text.startsWith('انتهت قعدتك'))); assert.equal((await people[2](`/api/sits/${s.id}/say`, { body: 'متأخر' })).status, 400);
  await h(`/api/sits/${s.id}/summary`, { summary: 'واحد\n\nاتنين' }); assert.deepEqual((await w.client()(`/api/sits/${s.id}`)).sit.summary, ['واحد', 'اتنين']); w.end();
});

test('messages: a stranger asks once, no links, blocks hold', async () => {
  const w = await world(), a = await w.join('a'), b = await w.join('b'), c = await w.join('c');
  assert.equal((await a('/api/threads', { to: b.id, body: 'شوف evil.com' })).status, 400); const t = await a('/api/threads', { to: b.id, body: 'سلام' }); assert.equal(t.asked, true);
  assert.equal((await a('/api/threads', { to: b.id, body: 'تاني' })).status, 409); assert.equal((await b('/api/threads')).asks.length, 1); assert.equal((await c(`/api/threads/${t.id}`)).status, 404);
  await b(`/api/threads/${t.id}/answer`, { ok: true }); assert.equal((await a('/api/threads', { to: b.id, body: 'تاني' })).status, 200);
  const p = await write(a); await b(`/api/users/${a.id}/block`, { kind: 'block' }); assert.equal((await a('/api/threads', { to: b.id, body: 'x' })).status, 404); assert.equal((await b(`/api/posts/${p.id}`)).status, 404);
  assert.equal((await b('/api/feed')).list.length, 0); w.end();
});

test('reports: hidden at once when dangerous, suspension, appeal by another moderator', async () => {
  const w = await world(), a = await w.join('a'), b = await w.join('b'), m1 = await w.join('mod1'), m2 = await w.join('mod2'), p = await write(a);
  assert.equal((await b('/api/mod')).status, 403); await b('/api/reports', { type: 'post', id: p.id, reason: 'danger' }); assert.equal((await b(`/api/posts/${p.id}`)).status, 404);
  const q = await m1('/api/mod'); assert.equal(q.open.length, 1); assert.equal(q.open[0].due - q.open[0].created, 2 * HOUR); assert.ok(!JSON.stringify(q).includes(b.id), 'the reporter stays secret');
  await m1(`/api/mod/reports/${q.open[0].id}`, { action: 'week' }); assert.equal((await write(a)).status, 403);
  const k = (await a('/api/cases')).list[0]; await a(`/api/cases/${k.id}/appeal`, { text: 'ظلم' }); assert.equal((await a(`/api/cases/${k.id}/appeal`, { text: 'تاني' })).status, 400);
  assert.equal((await m1(`/api/mod/appeals/${k.id}`, { ok: true })).status, 403); await m2(`/api/mod/appeals/${k.id}`, { ok: true }); assert.equal((await b(`/api/posts/${p.id}`)).status, 200); assert.equal((await write(a)).status, 200);
  assert.equal((await m1('/api/mod')).stats.ontime, 100); w.end();
});

test('other sites cannot post, and bad input is refused', async () => {
  const w = await world(), a = await w.join('a');
  assert.equal((await a('/api/me/delete', {}, { 'x-dullna': '' })).status, 403); assert.equal((await a('/api/posts', Buffer.from('zz'))).status, 400); assert.equal((await a('/api/sits', { q: { x: 1 }, minutes: 60 })).status, 400);
  assert.equal((await a('/api/reports', { type: 'constructor', id: 'x', reason: 'toString' })).status, 400); assert.equal((await a('/..%2fserver/main.js')).status, 404); w.end();
});
