import { randomInt, randomBytes, timingSafeEqual } from 'node:crypto';
import { mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { Fail, id, sha, norm, text, contact, cleanJpeg } from './util.js';

const MIN = 60e3, HOUR = 60 * MIN, DAY = 24 * HOUR;
export const SKILLS = ['رسم', 'تصوير', 'كتابة', 'تصميم', 'برمجة', 'حِرف يدوية', 'أفكار ومشاريع', 'صوت وإلقاء'];
const NEEDS = ['rai', 'shr', 'tal', 'ard'];
export const SEATS = 12;
const REASONS = { danger: 2, hate: 12, bully: 24, theft: 48 }; // hours allowed for review
const TABLES = { post: 'posts', reply: 'replies', sit: 'sits', line: 'lines', msg: 'msgs' };
const LIMITS = { thumb: 80e3, mid: 300e3, orig: 6e6 };

export function createApi({ db, dir, send, secret, mods = [], now = Date.now }) {
  const img = join(dir, 'img'); mkdirSync(img, { recursive: true });
  const hits = new Map();
  function limit(key, max, ms) {
    const t = now(), a = (hits.get(key) ?? []).filter(x => x > t - ms);
    if (a.length >= max) throw new Fail(429, 'بالراحة شوية، وجرّب تاني بعد شوية');
    a.push(t); hits.set(key, a);
  }
  const tell = (user, actor, body, link) => { if (user !== actor) db.run('INSERT INTO notices(user,actor,text,link,created) VALUES(?,?,?,?,?)', user, actor, body, link, now()); };

  // ---- who may see what. `v` is the viewer's id, or '' without an account.
  const open = (col, v) => `NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.user=${v} AND b.target=${col}) OR (b.user=${col} AND b.target=${v} AND b.kind='block'))`;
  const PUBLIC = `u.ready=1 AND (u.vis='all' OR :v<>'')`;
  const POST = `SELECT p.*, u.name, u.city, (SELECT count(*) FROM replies r WHERE r.post=p.id AND r.hidden=0) AS answers,
    EXISTS(SELECT 1 FROM marks m WHERE m.post=p.id AND m.user=:v AND m.kind='cheer') AS cheered, EXISTS(SELECT 1 FROM marks m WHERE m.post=p.id AND m.user=:v AND m.kind='save') AS saved
    FROM posts p JOIN users u ON u.id=p.user WHERE ${PUBLIC} AND ${open('p.user', ':v')}`;
  const person = u => ({ id: u.user ?? u.id, name: u.name, city: u.city });
  // Like and follower totals are never part of what other people receive.
  const post = p => ({ n: p.n, id: p.id, by: person(p), kind: p.kind, title: p.title, body: p.body, skill: p.skill, need: p.need, w: p.w, h: p.h, orig: p.orig, created: p.created, answered: p.answers > 0, cheered: !!p.cheered, saved: !!p.saved, hidden: p.hidden });
  const seePost = (pid, v) => {
    const p = db.get(`${POST} AND p.id=:id`, { v, id: pid });
    if (!p || (p.hidden && p.user !== v)) throw new Fail(404, 'العمل ده ما موجود');
    return p;
  };
  const seeUser = (uid, v) => {
    const u = db.get(`SELECT u.* FROM users u WHERE u.id=:id AND u.ready=1 AND NOT EXISTS(SELECT 1 FROM blocks b WHERE b.user=u.id AND b.target=:v AND b.kind='block')`, { v, id: uid });
    if (!u) throw new Fail(404, 'الحساب ده ما موجود');
    return u;
  };
  const seeSit = (sid, v) => {
    const s = db.get(`SELECT s.*, u.name, u.city FROM sits s JOIN users u ON u.id=s.user WHERE s.id=:id AND s.hidden=0 AND ${PUBLIC} AND ${open('s.user', ':v')}`, { v, id: sid });
    if (!s) throw new Fail(404, 'القعدة دي ما موجودة');
    return s;
  };
  const writers = sid => db.all(`SELECT u.id, u.name FROM sitters x JOIN users u ON u.id=x.user WHERE x.sit=? AND x.kind='write' ORDER BY u.id=(SELECT user FROM sits WHERE id=x.sit) DESC`, sid);
  const sit = s => ({ id: s.id, by: person(s), q: s.q, starts: s.starts, ends: s.ends, state: now() < s.starts ? 'soon' : now() < s.ends ? 'live' : 'done', writers: writers(s.id), summary: s.summary ? s.summary.split('\n') : [] });
  const reply = r => ({ id: r.id, by: person(r), need: r.need, a: r.a, b: r.b, helped: !!r.helped, created: r.created });
  const seeThread = (tid, v) => {
    const t = db.get('SELECT * FROM threads WHERE id=? AND ? IN (a,b)', tid, v);
    if (!t) throw new Fail(404, 'الرسالة دي ما موجودة');
    return t;
  };
  const blocked = (x, y) => !!db.get(`SELECT 1 FROM blocks WHERE kind='block' AND ((user=? AND target=?) OR (user=? AND target=?))`, x, y, y, x);
  const mine = u => ({ id: u.id, name: u.name, skills: JSON.parse(u.skills), bio: u.bio, city: u.city, vis: u.vis, dm: u.dm, ready: !!u.ready, mod: !!u.mod, until: u.until > now() ? u.until : 0 });
  const wipe = pid => { for (const s of ['t', 'm', 'o']) rmSync(join(img, `${pid}-${s}.jpg`), { force: true }); };

  // ---- accounts
  const R = {};
  R['GET /me'] = ({ me }) => me ? { me: mine(me), news: db.get('SELECT count(*) c FROM notices WHERE user=? AND seen=0', me.id).c, mail: db.get(`SELECT count(*) c FROM threads WHERE b=? AND state='asked'`, me.id).c } : { me: null };
  R['POST /login/code'] = async ({ body, ip }) => {
    const { to, channel } = contact(body.contact), t = now();
    const last = db.get('SELECT sent FROM codes WHERE contact=?', to);
    if (last && last.sent > t - 40e3) throw new Fail(429, 'رسلنا ليك رمز قبل شوية. انتظر ٤٠ ثانية');
    limit('code:' + to, 5, HOUR); limit('codeip:' + ip, 30, HOUR);
    const code = String(randomInt(1e6)).padStart(6, '0');
    try { await send({ to, channel, code }); } catch (e) { console.error('code delivery failed:', e.message); throw new Fail(502, 'ما قدرنا نرسل الرمز. جرّب بالإيميل'); }
    db.run('INSERT OR REPLACE INTO codes(contact,hash,expires,sent) VALUES(?,?,?,?)', to, sha(secret + to + code), t + 10 * MIN, t);
    return { to, channel };
  };
  R['POST /login/verify'] = ({ body, ip, session }) => {
    limit('verify:' + ip, 60, HOUR);
    const { to } = contact(body.contact), c = db.get('SELECT * FROM codes WHERE contact=?', to);
    if (!c || c.expires < now() || c.tries >= 5) throw new Fail(400, 'الرمز انتهى. اطلب رمز جديد');
    const code = String(body.code ?? '').replace(/[٠-٩]/g, d => d.charCodeAt(0) - 0x660);
    if (!timingSafeEqual(Buffer.from(c.hash), Buffer.from(sha(secret + to + code)))) {
      db.run('UPDATE codes SET tries=tries+1 WHERE contact=?', to); throw new Fail(400, 'الرمز ما صحيح');
    }
    db.run('DELETE FROM codes WHERE contact=?', to);
    db.run('INSERT OR IGNORE INTO users(id,contact,until,created) VALUES(?,?,?,?)', id(), to, db.get('SELECT until FROM bans WHERE hash=?', sha(secret + to))?.until ?? 0, now());
    db.run('UPDATE users SET mod=? WHERE contact=?', mods.includes(to) ? 1 : 0, to);
    const u = db.get('SELECT * FROM users WHERE contact=?', to), token = randomBytes(32).toString('base64url');
    db.run('INSERT INTO sessions VALUES(?,?,?)', sha(token), u.id, now() + 180 * DAY);
    session(token);
    return { me: mine(u) };
  };
  R['POST /logout'] = ({ token, session }) => { if (token) db.run('DELETE FROM sessions WHERE hash=?', sha(token)); session(null); return {}; };
  R['POST /me'] = ({ user, body }) => {
    const me = user({ setup: true }), name = text(body.name, 40, 'الاسم');
    const skills = Array.isArray(body.skills) ? SKILLS.filter(s => body.skills.includes(s)) : [];
    if (!skills.length) throw new Fail(400, 'اختار موهبة واحدة على الأقل');
    if (!me.ready && body.agree !== true) throw new Fail(400, 'لازم توافق على القواعد، وتكون ١٦ سنة أو أكتر');
    db.run('UPDATE users SET name=?,norm=?,skills=?,bio=?,city=?,ready=1 WHERE id=?', name, norm(name), JSON.stringify(skills), text(body.bio, 160, 'النبذة', false), text(body.city, 40, 'المدينة', false), me.id);
    return { me: mine(db.get('SELECT * FROM users WHERE id=?', me.id)) };
  };
  R['POST /me/privacy'] = ({ user, body }) => {
    const me = user({ setup: true });
    db.run('UPDATE users SET vis=?,dm=? WHERE id=?', body.vis === 'members' ? 'members' : 'all', body.dm === 'follows' ? 'follows' : 'all', me.id);
    return { me: mine(db.get('SELECT * FROM users WHERE id=?', me.id)) };
  };
  R['POST /me/delete'] = ({ user, session }) => {
    const me = user({ setup: true, suspended: true }), posts = db.all('SELECT id FROM posts WHERE user=?', me.id);
    if (me.until > now()) db.run('INSERT OR REPLACE INTO bans VALUES(?,?)', sha(secret + me.contact), me.until); // a new account does not lift a suspension
    db.run('DELETE FROM users WHERE id=?', me.id);
    posts.forEach(p => wipe(p.id)); session(null);
    return {};
  };

  // ---- works. In every five, one is waiting for its first answer, and the least shown goes first.
  R['GET /feed'] = ({ v, q }) => {
    const before = Number(q.before) || 1e15, follow = q.follow && v ? 'AND p.user IN (SELECT target FROM follows WHERE user=:v)' : '';
    const main = db.all(`${POST} AND p.hidden=0 AND p.n<:before ${follow} ORDER BY p.n DESC LIMIT 8`, { v, before });
    const next = main.length === 8 ? main.at(-1).n : 0;
    const skip = new Set(main.map(p => p.id));
    const wait = follow ? [] : db.all(`SELECT * FROM (${POST} AND p.hidden=0 AND p.need<>'ard' AND p.user<>:v) WHERE answers=0 ORDER BY shown, n LIMIT 12`, { v }).filter(p => !skip.has(p.id)).slice(0, 2);
    wait.forEach(p => db.run('UPDATE posts SET shown=shown+1 WHERE id=?', p.id));
    const list = main.map(post);
    wait.forEach((p, i) => { if (list.length >= 4) list.splice(i * 5 + 4, 0, { ...post(p), waiting: true }); else list.push({ ...post(p), waiting: true }); });
    return { list, next };
  };
  R['GET /explore'] = ({ v, q }) => {
    const before = Number(q.before) || 1e15, skill = SKILLS.includes(q.skill) ? q.skill : '', term = norm(String(q.q ?? '').slice(0, 60)), like = `%${term.replace(/[\\%_]/g, '\\$&')}%`;
    const where = `AND p.hidden=0 AND (:skill='' OR p.skill=:skill) AND (p.norm LIKE :like ESCAPE '\\' OR u.norm LIKE :like ESCAPE '\\')`;
    const list = db.all(`${POST} ${where} AND p.n<:before ORDER BY p.n DESC LIMIT 16`, { v, skill, like, before });
    const wait = term || q.before ? null : db.get(`SELECT * FROM (${POST} ${where} AND p.need<>'ard' AND p.user<>:v) WHERE answers=0 ORDER BY shown, n LIMIT 1`, { v, skill, like });
    if (wait) db.run('UPDATE posts SET shown=shown+1 WHERE id=?', wait.id);
    const people = term && !q.before ? db.all(`SELECT u.id,u.name,u.city,u.skills FROM users u WHERE ${PUBLIC} AND ${open('u.id', ':v')} AND u.norm LIKE :like ESCAPE '\\' LIMIT 8`, { v, like }).map(u => ({ ...person(u), skills: JSON.parse(u.skills) })) : [];
    return { list: list.map(post), next: list.length === 16 ? list.at(-1).n : 0, waiting: wait ? post(wait) : null, people };
  };
  R['GET /saved'] = ({ user, v }) => { user({ setup: true, suspended: true }); return { list: db.all(`${POST} AND p.hidden=0 AND p.id IN (SELECT post FROM marks WHERE user=:v AND kind='save') ORDER BY p.n DESC LIMIT 60`, { v }).map(post) }; };
  R['GET /posts/:id'] = ({ v, p: { id: pid } }) => {
    const p = seePost(pid, v), own = p.user === v;
    const replies = db.all(`SELECT r.*, u.name, u.city FROM replies r JOIN users u ON u.id=r.user WHERE r.post=:id AND r.hidden=0 AND ${open('r.user', ':v')} ORDER BY r.n DESC LIMIT 100`, { v, id: pid }).map(reply);
    return { post: post(p), replies, follows: !!db.get('SELECT 1 FROM follows WHERE user=? AND target=?', v, p.user), ...(own && { cheers: db.get(`SELECT count(*) c FROM marks WHERE post=? AND kind='cheer'`, pid).c }) };
  };
  // Body: 4-byte length, JSON, then the thumb, mid and optional original JPEG, so a weak link sends one request.
  R['POST /posts'] = ({ user, raw }) => {
    const me = user(); let body, rest;
    try { const n = raw.readUInt32BE(0); if (n > 40e3) throw 0; body = JSON.parse(raw.subarray(4, 4 + n).toString()); rest = raw.subarray(4 + n); } catch { throw new Fail(400, 'الطلب ما مظبوط'); }
    const client = text(body?.client, 40, 'رقم العمل'), old = db.get('SELECT id FROM posts WHERE user=? AND client=?', me.id, client);
    if (old) return { id: old.id };
    limit('post:' + me.id, 20, DAY);
    const kind = body.kind === 'text' ? 'text' : 'image', title = text(body.title, 80, 'العنوان'), words = text(body.body, 4000, 'الكلام', kind === 'text');
    if (!SKILLS.includes(body.skill)) throw new Fail(400, 'اختار الموهبة');
    if (!NEEDS.includes(body.need)) throw new Fail(400, 'اختار محتاج شنو');
    const pid = id(), files = {}; let w = null, h = null;
    if (kind === 'image') {
      let at = 0;
      for (const [key, tag] of [['thumb', 't'], ['mid', 'm'], ['orig', 'o']]) {
        const size = body.sizes?.[key] ?? 0;
        if (!Number.isInteger(size) || size < 0 || size > LIMITS[key] || at + size > rest.length || (!size && key !== 'orig')) throw new Fail(400, 'الصورة أكبر من المسموح أو ما كاملة');
        if (size) { const j = cleanJpeg(rest.subarray(at, at + size)); files[tag] = j.data; if (key === 'mid') { w = j.w; h = j.h; } }
        at += size;
      }
    }
    try {
      for (const [t, d] of Object.entries(files)) writeFileSync(join(img, `${pid}-${t}.jpg`), d);
      db.run('INSERT INTO posts(id,user,client,kind,title,body,norm,skill,need,w,h,orig,created) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)', pid, me.id, client, kind, title, words, norm(title + ' ' + words), body.skill, body.need, w, h, files.o?.length ?? 0, now());
    } catch (e) { wipe(pid); throw e; }
    return { id: pid };
  };
  const ownPost = (pid, u) => { const p = db.get('SELECT * FROM posts WHERE id=? AND user=?', pid, u.id); if (!p) throw new Fail(404, 'العمل ده ما موجود'); return p; };
  R['POST /posts/:id/need'] = ({ user, body, p }) => { ownPost(p.id, user()); if (!NEEDS.includes(body.need)) throw new Fail(400, 'اختار محتاج شنو'); db.run('UPDATE posts SET need=? WHERE id=?', body.need, p.id); return {}; };
  R['POST /posts/:id/delete'] = ({ user, p }) => { ownPost(p.id, user({ suspended: true })); db.run('DELETE FROM posts WHERE id=?', p.id); wipe(p.id); return {}; };
  const mark = kind => ({ user, body, p }) => {
    const me = user(), w = seePost(p.id, me.id);
    if (body.on === false) db.run('DELETE FROM marks WHERE post=? AND user=? AND kind=?', p.id, me.id, kind);
    else if (db.run('INSERT OR IGNORE INTO marks VALUES(?,?,?,?)', me.id, p.id, kind, now()).changes && kind === 'cheer') tell(w.user, me.id, `شجّع «${w.title}»`, `work/${p.id}`);
    return {};
  };
  R['POST /posts/:id/cheer'] = mark('cheer');
  R['POST /posts/:id/save'] = mark('save');
  R['POST /posts/:id/reply'] = ({ user, body, p }) => {
    const me = user(), w = seePost(p.id, me.id);
    if (w.user === me.id) throw new Fail(400, 'ده عملك إنت');
    if (w.need === 'ard') throw new Fail(400, 'صاحب العمل داير يعرض بس. شجّعه');
    const a = text(body.a, 1000, w.need === 'rai' ? 'العجبك في العمل أول' : w.need === 'tal' ? 'الشرح' : 'رسالة قصيرة'), b = w.need === 'rai' ? text(body.b, 1000, 'الممكن يتحسّن', false) : '';
    limit('reply:' + me.id, 60, HOUR);
    const rid = id();
    db.run('INSERT INTO replies(id,post,user,need,a,b,created) VALUES(?,?,?,?,?,?,?)', rid, p.id, me.id, w.need, a, b, now());
    tell(w.user, me.id, { rai: `قال رأيه في «${w.title}»`, tal: `شرح ليك في «${w.title}»`, shr: `داير يكمّل معاك «${w.title}»` }[w.need], `work/${p.id}`);
    return { reply: reply({ ...db.get('SELECT * FROM replies WHERE id=?', rid), name: me.name, city: me.city }) };
  };
  R['POST /replies/:id/help'] = ({ user, body, p }) => {
    const me = user(), r = db.get('SELECT r.*, p.title FROM replies r JOIN posts p ON p.id=r.post WHERE r.id=? AND p.user=?', p.id, me.id);
    if (!r) throw new Fail(404, 'الرأي ده ما موجود');
    const on = body.on === false ? 0 : 1;
    if (db.run('UPDATE replies SET helped=? WHERE id=? AND helped<>?', on, p.id, on).changes && on) tell(r.user, me.id, `رأيك فاد في «${r.title}»`, `work/${r.post}`);
    return {};
  };
  R['POST /replies/:id/delete'] = ({ user, p }) => { if (!db.run('DELETE FROM replies WHERE id=? AND user=?', p.id, user({ suspended: true }).id).changes) throw new Fail(404, 'الرأي ده ما موجود'); return {}; };

  // ---- people
  R['GET /users/:id'] = ({ v, p }) => {
    const u = seeUser(p.id, v), own = u.id === v, c = (s, ...a) => db.get(s, ...a).c;
    if (u.vis === 'members' && !v) throw new Fail(401, 'صاحب الحساب داير أعماله للأعضاء بس');
    return {
      user: { ...person(u), bio: u.bio, skills: JSON.parse(u.skills) }, own,
      works: c('SELECT count(*) c FROM posts WHERE user=? AND hidden=0', u.id), sits: c(`SELECT count(*) c FROM sitters WHERE user=? AND kind='write'`, u.id),
      ...(own ? { followers: c('SELECT count(*) c FROM follows WHERE target=?', v), helped: c('SELECT count(DISTINCT p.user) c FROM replies r JOIN posts p ON p.id=r.post WHERE r.user=? AND r.helped=1', v) }
        : { follows: !!db.get('SELECT 1 FROM follows WHERE user=? AND target=?', v, u.id), block: db.get('SELECT kind FROM blocks WHERE user=? AND target=?', v, u.id)?.kind ?? '' }),
      list: db.all(`${POST} AND p.user=:u AND (p.hidden=0 OR p.user=:v) ORDER BY p.n DESC LIMIT 60`, { v, u: u.id }).map(post),
    };
  };
  R['POST /users/:id/follow'] = ({ user, body, p }) => {
    const me = user(), u = seeUser(p.id, me.id); if (u.id === me.id) throw new Fail(400, 'ده حسابك إنت');
    if (body.on === false) db.run('DELETE FROM follows WHERE user=? AND target=?', me.id, u.id);
    else if (db.run('INSERT OR IGNORE INTO follows VALUES(?,?)', me.id, u.id).changes) { limit('follow:' + me.id, 100, DAY); tell(u.id, me.id, 'بدا يتابعك', `person/${me.id}`); }
    return {};
  };
  R['POST /users/:id/block'] = ({ user, body, p }) => {
    const me = user({ suspended: true }), kind = body.kind; if (p.id === me.id || !db.get('SELECT 1 FROM users WHERE id=?', p.id)) throw new Fail(404, 'الحساب ده ما موجود');
    if (kind !== 'block' && kind !== 'mute') db.run('DELETE FROM blocks WHERE user=? AND target=?', me.id, p.id);
    else {
      db.run('INSERT OR REPLACE INTO blocks VALUES(?,?,?)', me.id, p.id, kind);
      if (kind === 'block') db.run('DELETE FROM follows WHERE (user=? AND target=?) OR (user=? AND target=?)', me.id, p.id, p.id, me.id);
    }
    return {};
  };
  R['GET /blocks'] = ({ user }) => ({ list: db.all('SELECT u.id,u.name,u.city,b.kind FROM blocks b JOIN users u ON u.id=b.target WHERE b.user=?', user({ suspended: true }).id).map(u => ({ ...person(u), kind: u.kind })) });
  R['GET /notices'] = ({ user }) => {
    const me = user({ suspended: true });
    const list = db.all(`SELECT n.*, u.name FROM notices n LEFT JOIN users u ON u.id=n.actor WHERE n.user=:v AND (n.actor IS NULL OR ${open('n.actor', ':v')}) ORDER BY n.n DESC LIMIT 60`, { v: me.id }).map(n => ({ by: n.actor ? { id: n.actor, name: n.name } : null, text: n.text, link: n.link, seen: !!n.seen, created: n.created }));
    db.run('UPDATE notices SET seen=1 WHERE user=? AND seen=0', me.id);
    return { list };
  };

  // ---- sittings: one question, a start, an end, twelve people writing
  const SITS = `SELECT s.*, u.name, u.city FROM sits s JOIN users u ON u.id=s.user WHERE s.hidden=0 AND ${PUBLIC} AND ${open('s.user', ':v')}`;
  R['GET /sits'] = ({ v }) => {
    const t = now(), out = (w, o) => db.all(`${SITS} AND ${w} ORDER BY ${o} LIMIT 20`, { v, t }).map(sit);
    return { live: out('s.starts<=:t AND s.ends>:t', 's.ends'), soon: out('s.starts>:t', 's.starts').map(s => ({ ...s, remind: !!db.get(`SELECT 1 FROM sitters WHERE sit=? AND user=? AND kind='remind'`, s.id, v) })), done: out(`s.ends<=:t AND (s.summary<>'' OR s.user=:v)`, 's.ends DESC') };
  };
  R['POST /sits'] = ({ user, body }) => {
    const me = user(), t = now(), q = text(body.q, 120, 'سؤال القعدة'), starts = Math.max(t, Number(body.starts) || t), len = Number(body.minutes) * MIN;
    if (!(len >= 30 * MIN && len <= DAY)) throw new Fail(400, 'اختار مدة القعدة');
    if (starts > t + 30 * DAY) throw new Fail(400, 'الموعد بعيد شديد. اختار يوم خلال شهر');
    limit('sit:' + me.id, 5, DAY);
    const sid = id();
    db.tx(() => {
      db.run('INSERT INTO sits(id,user,q,starts,ends,created) VALUES(?,?,?,?,?,?)', sid, me.id, q, starts, starts + len, t);
      db.run(`INSERT INTO sitters VALUES(?,?,'write')`, sid, me.id);
      for (const f of db.all('SELECT user FROM follows WHERE target=?', me.id)) tell(f.user, me.id, `فتح قعدة: ${q}`, `sit/${sid}`);
    });
    return { id: sid };
  };
  R['GET /sits/:id'] = ({ v, p, q }) => {
    const s = seeSit(p.id, v), after = Number(q.after) || 0;
    const lines = db.all(`SELECT l.*, u.name, u.city FROM lines l JOIN users u ON u.id=l.user WHERE l.sit=:id AND l.n>:after AND l.hidden=0 AND ${open('l.user', ':v')} AND NOT EXISTS(SELECT 1 FROM sitters k WHERE k.sit=l.sit AND k.user=l.user AND k.kind='out') ORDER BY l.n LIMIT 300`, { v, id: s.id, after }).map(l => ({ n: l.n, id: l.id, by: person(l), body: l.body, created: l.created }));
    return { sit: sit(s), lines, own: s.user === v, out: !!db.get(`SELECT 1 FROM sitters WHERE sit=? AND user=? AND kind='out'`, s.id, v), seats: SEATS };
  };
  R['POST /sits/:id/say'] = ({ user, body, p }) => {
    const me = user(), s = seeSit(p.id, me.id), t = now(), words = text(body.body, 600, 'كلامك');
    if (t < s.starts) throw new Fail(400, 'القعدة لسه ما بدت'); if (t >= s.ends) throw new Fail(400, 'القعدة انتهت');
    limit('say:' + me.id, 20, MIN);
    db.tx(() => {
      if (db.get(`SELECT 1 FROM sitters WHERE sit=? AND user=? AND kind='out'`, s.id, me.id)) throw new Fail(403, 'فاتح القعدة طلّعك منها. تقدر تقرا بس');
      if (!db.get(`SELECT 1 FROM sitters WHERE sit=? AND user=? AND kind='write'`, s.id, me.id)) {
        if (writers(s.id).length >= SEATS) throw new Fail(409, 'العدد اكتمل، تقدر تقرا بس');
        db.run(`INSERT INTO sitters VALUES(?,?,'write')`, s.id, me.id);
      }
      db.run('INSERT INTO lines(id,sit,user,body,created) VALUES(?,?,?,?,?)', id(), s.id, me.id, words, t);
    });
    return {};
  };
  const ownSit = (sid, me) => { const s = seeSit(sid, me.id); if (s.user !== me.id) throw new Fail(403, 'دي لفاتح القعدة بس'); return s; };
  R['POST /sits/:id/end'] = ({ user, p }) => { const s = ownSit(p.id, user()), t = now(); if (t < s.starts) db.run('DELETE FROM sits WHERE id=?', s.id); else if (t < s.ends) db.run('UPDATE sits SET ends=?,told=2 WHERE id=?', t, s.id); return { gone: t < s.starts }; };
  R['POST /sits/:id/out'] = ({ user, body, p }) => {
    const me = user(), s = ownSit(p.id, me), who = String(body.user ?? ''); if (who === me.id || !db.get(`SELECT 1 FROM sitters WHERE sit=? AND user=?`, s.id, who)) throw new Fail(404, 'الزول ده ما في القعدة');
    db.tx(() => { db.run(`DELETE FROM sitters WHERE sit=? AND user=? AND kind='write'`, s.id, who); db.run(`INSERT OR IGNORE INTO sitters VALUES(?,?,'out')`, s.id, who); });
    return {};
  };
  R['POST /sits/:id/summary'] = ({ user, body, p }) => {
    const me = user(), s = ownSit(p.id, me); if (now() < s.ends) throw new Fail(400, 'أنهِ القعدة أول');
    const list = text(body.summary, 1000, 'الخلاصة').split('\n').map(x => x.trim()).filter(Boolean); if (list.length > 7) throw new Fail(400, 'سبعة سطور كفاية');
    db.run('UPDATE sits SET summary=? WHERE id=?', list.join('\n'), s.id);
    if (!s.summary) writers(s.id).forEach(w => tell(w.id, me.id, `كتب ملخص: ${s.q}`, `sit/${s.id}`));
    return {};
  };
  R['POST /sits/:id/remind'] = ({ user, body, p }) => { const me = user(), s = seeSit(p.id, me.id); db.run(body.on === false ? `DELETE FROM sitters WHERE sit=? AND user=? AND kind='remind'` : `INSERT OR IGNORE INTO sitters VALUES(?,?,'remind')`, s.id, me.id); return {}; };

  // ---- messages. A stranger gets one text without links until the other person accepts.
  R['GET /threads'] = ({ user }) => {
    const me = user({ suspended: true });
    const rows = db.all(`SELECT t.*, u.id AS uid, u.name, u.city, (SELECT body FROM msgs m WHERE m.thread=t.id AND m.hidden=0 ORDER BY n DESC LIMIT 1) AS last FROM threads t JOIN users u ON u.id=CASE WHEN t.a=:v THEN t.b ELSE t.a END
      WHERE :v IN (t.a,t.b) AND NOT (t.state='no' AND t.b=:v) AND ${open('u.id', ':v')} ORDER BY t.updated DESC LIMIT 100`, { v: me.id }).map(t => ({ id: t.id, with: { id: t.uid, name: t.name, city: t.city }, last: t.last ?? '', updated: t.updated, ask: t.state === 'asked' && t.b === me.id, wait: t.state !== 'open' && t.a === me.id }));
    return { asks: rows.filter(t => t.ask), list: rows.filter(t => !t.ask) };
  };
  const put = (tid, me, words) => { db.run('INSERT INTO msgs(id,thread,user,body,created) VALUES(?,?,?,?,?)', id(), tid, me.id, words, now()); db.run('UPDATE threads SET updated=? WHERE id=?', now(), tid); };
  R['POST /threads'] = ({ user, body }) => {
    const me = user(), u = seeUser(String(body.to ?? ''), me.id), words = text(body.body, 1000, 'الرسالة');
    if (u.id === me.id) throw new Fail(400, 'ده حسابك إنت'); if (blocked(me.id, u.id)) throw new Fail(403, 'ما بتقدر تراسل الحساب ده');
    limit('msg:' + me.id, 30, MIN);
    const old = db.get('SELECT * FROM threads WHERE (a=? AND b=?) OR (a=? AND b=?)', me.id, u.id, u.id, me.id);
    if (old) {
      if (old.state !== 'open' && old.a === me.id) throw new Fail(409, 'طلبك وصل. انتظر الرد');
      if (old.state !== 'open') db.run(`UPDATE threads SET state='open' WHERE id=?`, old.id);
      put(old.id, me, words); return { id: old.id };
    }
    const known = !!db.get('SELECT 1 FROM follows WHERE user=? AND target=?', u.id, me.id);
    if (!known && u.dm === 'follows') throw new Fail(403, 'الزول ده بيستقبل رسائل من البيتابعهم بس');
    if (!known && /(https?:|www\.|\b[a-z0-9-]+\.[a-z]{2,}\b)/i.test(words)) throw new Fail(400, 'أول رسالة من غير روابط');
    if (!known) limit('ask:' + me.id, 10, DAY);
    const tid = id();
    db.tx(() => { db.run('INSERT INTO threads VALUES(?,?,?,?,?)', tid, me.id, u.id, known ? 'open' : 'asked', now()); put(tid, me, words); if (!known) tell(u.id, me.id, 'رسل ليك طلب رسالة', 'msgs'); });
    return { id: tid, asked: !known };
  };
  R['GET /threads/:id'] = ({ user, p, q }) => {
    const me = user({ suspended: true }), t = seeThread(p.id, me.id), o = db.get('SELECT id,name,city FROM users WHERE id=?', t.a === me.id ? t.b : t.a);
    return { id: t.id, with: person(o), ask: t.state === 'asked' && t.b === me.id, wait: t.state !== 'open' && t.a === me.id, list: db.all('SELECT * FROM msgs WHERE thread=? AND n>? AND hidden=0 ORDER BY n DESC LIMIT 200', t.id, Number(q.after) || 0).reverse().map(m => ({ n: m.n, id: m.id, me: m.user === me.id, body: m.body, created: m.created })) };
  };
  R['POST /threads/:id/answer'] = ({ user, body, p }) => { const me = user(); if (!db.run(`UPDATE threads SET state=? WHERE id=? AND b=? AND state='asked'`, body.ok === true ? 'open' : 'no', p.id, me.id).changes) throw new Fail(404, 'الطلب ده ما موجود'); return {}; };

  // ---- safety
  const snap = (type, tid, v) => {
    if (type === 'post') { const p = seePost(tid, v); return [p.user, `${p.title}\n${p.body}`]; }
    if (type === 'user') { const u = seeUser(tid, v); return [u.id, `${u.name}\n${u.bio}`]; }
    if (type === 'sit') { const s = seeSit(tid, v); return [s.user, [s.q, s.summary].join('\n')]; }
    if (type === 'reply') { const r = db.get('SELECT * FROM replies WHERE id=?', tid); if (r) { seePost(r.post, v); return [r.user, `${r.a}\n${r.b}`]; } }
    if (type === 'line') { const l = db.get('SELECT * FROM lines WHERE id=?', tid); if (l) { seeSit(l.sit, v); return [l.user, l.body]; } }
    if (type === 'msg') { const m = db.get('SELECT * FROM msgs WHERE id=?', tid); if (m) { seeThread(m.thread, v); return [m.user, m.body]; } }
    throw new Fail(404, 'المحتوى ده ما موجود');
  };
  const hide = (type, tid, n) => { if (TABLES[type]) db.run(`UPDATE ${TABLES[type]} SET hidden=? WHERE id=?`, n, tid); };
  R['POST /reports'] = ({ user, body }) => {
    const me = user({ suspended: true }), hours = Object.hasOwn(REASONS, body.reason) ? REASONS[body.reason] : 0;
    if (!hours) throw new Fail(400, 'اختار الحاصل شنو');
    const [owner, words] = snap(String(body.type), String(body.id ?? ''), me.id);
    if (owner === me.id) throw new Fail(400, 'ده حقّك إنت');
    if (db.get('SELECT 1 FROM reports WHERE user=? AND type=? AND target=? AND done=0', me.id, body.type, body.id)) return {};
    limit('report:' + me.id, 20, DAY);
    db.run('INSERT INTO reports(id,user,type,target,owner,snap,reason,note,created,due) VALUES(?,?,?,?,?,?,?,?,?,?)', id(), me.id, body.type, body.id, owner, words, body.reason, text(body.note, 500, 'التوضيح', false), now(), now() + hours * HOUR);
    if (body.reason === 'danger') hide(body.type, body.id, 1); // out of sight until someone looks
    return {};
  };
  R['GET /cases'] = ({ user }) => ({ list: db.all(`SELECT id,snap,action,appeal,appeal_ok,done FROM reports WHERE owner=? AND done>0 AND action<>'keep' ORDER BY done DESC LIMIT 30`, user({ setup: true, suspended: true }).id) });
  R['POST /cases/:id/appeal'] = ({ user, body, p }) => {
    const words = text(body.text, 500, 'سبب الاعتراض');
    if (!db.run(`UPDATE reports SET appeal=? WHERE id=? AND owner=? AND done>0 AND action<>'keep' AND appeal=''`, words, p.id, user({ setup: true, suspended: true }).id).changes) throw new Fail(400, 'الاعتراض مرة واحدة بس');
    return {};
  };
  const modOnly = user => { const me = user({ setup: true }); if (!me.mod) throw new Fail(403, 'دي للمشرفين بس'); return me; };
  const pct = r => r.n ? Math.round(100 * r.k / r.n) : null;
  R['GET /mod'] = ({ user }) => {
    const me = modOnly(user), t = now(), row = `SELECT r.id,r.type,r.target,r.snap,r.reason,r.note,r.created,r.due,r.action,r.appeal,r.mod,u.name,u.id AS uid,(SELECT count(*) FROM reports x WHERE x.owner=r.owner AND x.done>0 AND x.action<>'keep' AND x.appeal_ok IS NOT 1) AS past FROM reports r JOIN users u ON u.id=r.owner`;
    return {
      open: db.all(`${row} WHERE r.done=0 ORDER BY r.due LIMIT 50`),
      appeals: db.all(`${row} WHERE r.appeal<>'' AND r.appeal_ok IS NULL ORDER BY r.done LIMIT 50`).map(({ mod, ...r }) => ({ ...r, mine: mod === me.id })),
      stats: {
        answered: pct(db.get(`SELECT count(*) n, sum(EXISTS(SELECT 1 FROM replies r WHERE r.post=p.id AND r.created<p.created+${DAY})) k FROM posts p WHERE p.need='rai' AND p.created<?`, t - DAY)),
        helped: pct(db.get(`SELECT count(*) n, sum(helped) k FROM replies WHERE need='rai'`)),
        returned: pct(db.get(`SELECT count(*) n, sum(EXISTS(SELECT 1 FROM days d WHERE d.user=u.id AND d.day BETWEEN u.created/${DAY}+21 AND u.created/${DAY}+27)) k FROM users u WHERE u.ready=1 AND u.created<?`, t - 28 * DAY)),
        summed: pct(db.get(`SELECT count(*) n, sum(summary<>'') k FROM sits WHERE ends<?`, t)),
        ontime: pct(db.get(`SELECT count(*) n, sum(done>0 AND done<=due) k FROM reports WHERE done>0 OR due<?`, t)),
        weekly: db.get('SELECT count(DISTINCT p.user) c FROM replies r JOIN posts p ON p.id=r.post WHERE r.helped=1 AND r.created>?', t - 7 * DAY).c,
      },
    };
  };
  R['POST /mod/reports/:id'] = ({ user, body, p }) => {
    const me = modOnly(user), r = db.get('SELECT * FROM reports WHERE id=? AND done=0', p.id); if (!r) throw new Fail(404, 'البلاغ ده اتراجع');
    if (r.owner === me.id) throw new Fail(403, 'البلاغ ده عليك. يراجعه مشرف تاني');
    const act = body.action; if (!['keep', 'remove', 'week', 'ban'].includes(act)) throw new Fail(400, 'اختار الإجراء');
    const u = db.get('SELECT until FROM users WHERE id=?', r.owner);
    db.tx(() => {
      db.run('UPDATE reports SET action=?,mod=?,done=?,prev=? WHERE id=?', act, me.id, now(), u.until, r.id);
      hide(r.type, r.target, act === 'keep' ? 0 : 2);
      if (act !== 'keep') db.run(`UPDATE reports SET action=?,mod=?,done=?,prev=? WHERE type=? AND target=? AND done=0`, 'keep', me.id, now(), u.until, r.type, r.target);
      if (act === 'week') db.run('UPDATE users SET until=max(until,?) WHERE id=?', now() + 7 * DAY, r.owner);
      if (act === 'ban') db.run('UPDATE users SET until=? WHERE id=?', now() + 36500 * DAY, r.owner);
      if (act !== 'keep') tell(r.owner, null, { remove: 'شلنا محتوى ليك مخالف للقواعد', week: 'وقفنا حسابك أسبوع', ban: 'وقفنا حسابك' }[act] + '. تقدر تعترض', 'cases');
    });
    return {};
  };
  R['POST /mod/appeals/:id'] = ({ user, body, p }) => {
    const me = modOnly(user), r = db.get(`SELECT * FROM reports WHERE id=? AND appeal<>'' AND appeal_ok IS NULL`, p.id); if (!r) throw new Fail(404, 'الاعتراض ده اتراجع');
    if (r.mod === me.id || r.owner === me.id) throw new Fail(403, 'الاعتراض يراجعه مشرف تاني');
    db.tx(() => {
      db.run('UPDATE reports SET appeal_ok=?,appeal_by=? WHERE id=?', body.ok === true ? 1 : 0, me.id, r.id);
      if (body.ok === true) { hide(r.type, r.target, 0); if (r.action !== 'remove') db.run('UPDATE users SET until=? WHERE id=?', r.prev, r.owner); }
      tell(r.owner, null, body.ok === true ? 'قبلنا اعتراضك، ورجّعنا كل شي' : 'راجعنا اعتراضك، والقرار زي ما هو', 'cases');
    });
    return {};
  };

  // ---- routing
  const routes = Object.entries(R).map(([k, fn]) => { const [method, path] = k.split(' '); return { method, fn, re: new RegExp('^' + path.replace(/:(\w+)/g, '(?<$1>[\\w-]+)') + '$') }; });
  return {
    async handle({ method, path, query, body, raw, token, ip, session }) {
      const me = token ? db.get('SELECT u.* FROM sessions s JOIN users u ON u.id=s.user WHERE s.hash=? AND s.expires>?', sha(token), now()) : null;
      if (me) db.run('INSERT OR IGNORE INTO days VALUES(?,?)', me.id, Math.floor(now() / DAY));
      const user = ({ setup, suspended } = {}) => {
        if (!me) throw new Fail(401, 'ادخل بحسابك أول');
        if (!suspended && me.until > now()) throw new Fail(403, 'حسابك موقوف. تقدر تعترض من التنبيهات');
        if (!setup && !me.ready) throw new Fail(403, 'كمّل حسابك أول');
        return me;
      };
      for (const r of routes) { const m = r.method === method && r.re.exec(path); if (m) return r.fn({ me, v: me?.id ?? '', user, body: body ?? {}, raw, q: query, p: m.groups ?? {}, token, ip, session }); }
      throw new Fail(404, 'الصفحة دي ما موجودة');
    },
    image(pid, size, token) {
      const me = token ? db.get('SELECT u.* FROM sessions s JOIN users u ON u.id=s.user WHERE s.hash=? AND s.expires>?', sha(token), now()) : null;
      if (!me?.mod) seePost(pid, me?.id ?? '');
      return join(img, `${pid}-${size}.jpg`);
    },
    share(type, sid) { return type === 'w' ? post(seePost(sid, '')) : sit(seeSit(sid, '')); },
    // Runs every minute: start reminders, end-of-sitting nudges, clean-up.
    sweep() {
      const t = now();
      for (const s of db.all('SELECT * FROM sits WHERE told=0 AND starts<=?', t)) { db.run('UPDATE sits SET told=1 WHERE id=?', s.id); for (const r of db.all(`SELECT user FROM sitters WHERE sit=? AND kind='remind'`, s.id)) tell(r.user, s.user, `بدت القعدة: ${s.q}`, `sit/${s.id}`); }
      for (const s of db.all('SELECT * FROM sits WHERE told=1 AND ends<=?', t)) { db.run('UPDATE sits SET told=2 WHERE id=?', s.id); if (!s.summary) tell(s.user, null, `انتهت قعدتك. اكتب الخلاصة: ${s.q}`, `sit/${s.id}`); }
      db.run('DELETE FROM codes WHERE expires<?', t); db.run('DELETE FROM sessions WHERE expires<?', t);
      for (const [k, a] of hits) if (!a.length || a.at(-1) < t - DAY) hits.delete(k);
    },
  };
}
