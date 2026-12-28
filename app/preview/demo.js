// Stands in for the server, the address bar and phone storage, so the real screens run inside one shared page.
const net = { saved: false };
class Offline extends Error { constructor() { super('مافي نت'); } }
const memory = () => new Proxy({}, { get: (o, k) => k === 'removeItem' ? x => { delete o[x]; } : o[k], deleteProperty: (o, k) => delete o[k], set: (o, k, v) => (o[k] = String(v), true) });
const ls_ = memory(), ss_ = memory(), kv_ = new Map();
const load = async k => kv_.get(k), save = async (k, v) => { kv_.set(k, v); }, drop = async k => { kv_.delete(k); }, wipe = async () => kv_.clear();
const trail = ['#/home'], place = {
  get hash() { return trail.at(-1); }, set hash(v) { if (v !== trail.at(-1)) { trail.push(v); render(); } },
  replace(v) { trail.pop(); if (v !== trail.at(-1)) trail.push(v); render(); },
  back() { if (trail.length > 1) trail.pop(); render(); },
};
document.addEventListener('click', e => { const a = e.target.closest('a[href^="#/"]'); if (a) { e.preventDefault(); place.hash = a.getAttribute('href'); } });

const M = 6e4, H = 60 * M, T0 = Date.now(), ago_ = m => T0 - m * M; let serial = 100; const uid = () => 'x' + ++serial;
const U = {}; const addUser = (id, name, city, skills, bio) => { U[id] = { id, name, city, skills, bio }; };
addUser('isra', 'إسراء عثمان', 'كسلا', ['رسم', 'تصميم'], 'برسم الستات الربّوني.'); addUser('tayeb', 'محمد الطيب', 'أم درمان', ['تصوير'], 'النيل، والمراكب، والناس الراجعة بيوتها.');
addUser('razan', 'رزان بابكر', 'لندن', ['كتابة'], 'بكتب عن البيوت السبناها.'); addUser('waleed', 'وليد حسن', 'الأبيّض', ['رسم'], 'لسه مبتدئ، وداير أتعلّم.');
addUser('hiba', 'هبة إدريس', 'بورتسودان', ['أفكار ومشاريع', 'تصميم'], 'بلمّ الناس حوالين فكرة.'); addUser('mazin', 'مازن صالح', 'مدني', ['رسم', 'برمجة'], '');
const D = { me: 'isra', users: U, posts: [], replies: [], sits: [], lines: [], threads: [], msgs: [], notices: [], follows: new Set(['isra>tayeb', 'isra>hiba', 'tayeb>isra', 'razan>isra', 'mazin>isra']), blocks: {}, marks: new Set(), cheers: { jab: 14, toub: 31, tex: 8 }, privacy: { vis: 'all', dm: 'all' }, ready: true };
const addPost = (id, by, min, need, skill, title, body, w) => D.posts.push({ n: ++serial, id, by, created: ago_(min), need, skill, title, body, kind: w ? 'image' : 'text', w: w || null, h: w ? (id === 'toub' || id === 'door' ? 660 : 560) : null });
addPost('tex', 'isra', 9000, 'ard', 'تصميم', 'نقشة سعف', 'من شغل السعف في كسلا.', 560); addPost('door', 'tayeb', 7000, 'ard', 'تصوير', 'باب الجيران', 'باب في الموردة.', 560); addPost('toub', 'isra', 5200, 'rai', 'رسم', 'توب أمي', 'أول لوحة في السلسلة.', 560);
addPost('pos', 'mazin', 1700, 'tal', 'رسم', 'توازن الألوان', 'داير أعرف أوازن الألوان كيف لما تكون كتيرة.', 560); addPost('radio', 'razan', 1500, 'rai', 'كتابة', 'راديو حبوبتي', 'كان الراديو في الشباك، وصوته بيصل الشارع قبل الشاي.\nحبوبتي ما كانت بتسمع الأخبار، كانت بتسمع الناس وهي بتسكت عشانها.', 0);
addPost('aca', 'waleed', 1300, 'rai', 'رسم', 'سنطة بيتنا', 'أول رسمة أكمّلها. الشجرة القدّام بيتنا في الأبيّض.', 560); addPost('jab', 'isra', 300, 'rai', 'رسم', 'جَبَنة العصر', 'رسمتها من الذاكرة، بألوان بيت حبوبتي.', 560);
addPost('wall', 'hiba', 180, 'shr', 'أفكار ومشاريع', 'لو كل حي عنده حيطة واحدة للرسم، حنشوف شنو؟', 'داير زول بيرسم حيطان، نبدا بحيطة واحدة في بورتسودان.', 0); addPost('nile', 'tayeb', 60, 'rai', 'تصوير', 'آخر مركب', 'وقفت على الشط ساعة كاملة منتظر الشمس تنزل ورا الشراع.', 560);
const addReply = (post, by, min, a, b, helped) => { const id = uid(); D.replies.push({ id, post, by, need: D.posts.find(p => p.id === post).need, a, b: b ?? '', helped: !!helped, created: ago_(min) }); return id; };
addReply('nile', 'razan', 40, 'انعكاس الضو في الموية.', 'لو نزّلت الأفق شوية، الشراع بياخد مساحته.', true); addReply('jab', 'mazin', 200, 'الخطوط الفي الجَبَنة.', 'جرّب خلفية أفتح، بتبرّز الشكل.', true); addReply('jab', 'razan', 5, 'الألوان دافية، حسّيت بريحة البن.', 'الفناجين محتاجة ضُل تحتها عشان ما تطير.'); addReply('radio', 'isra', 1400, 'السطر الأخير.', '', true); addReply('toub', 'tayeb', 5000, 'النظرة، فيها كلام كتير.', '', true);
const addSit = (id, by, q, from, to, writers, summary = []) => D.sits.push({ id, by, q, starts: T0 + from * M, ends: T0 + to * M, writers, summary });
const addLine = (sit, by, min, body) => D.lines.push({ n: ++serial, id: uid(), sit, by, body, created: ago_(min) });
addSit('light', 'tayeb', 'نصوّر الضو كيف وقت العصر؟', -35, 25, ['tayeb', 'waleed', 'hiba', 'razan']); addLine('light', 'tayeb', 30, 'أنا بخت الشمس على جنب، ما وراي ولا قدّامي.'); addLine('light', 'waleed', 22, 'يعني الوش بيطلع نصه ضُل؟'); addLine('light', 'hiba', 12, 'جرّبت قدّامي، والوش طلع ضلمة.');
addSit('story', 'waleed', 'أول قصة كتبتها', -20, 60, ['waleed', 'hiba', 'mazin']); addLine('story', 'waleed', 18, 'أول قصة لي كانت عن حبوبتي والراديو. وإنتو؟'); addLine('story', 'hiba', 9, 'كتبتها في كراسة الحساب، وخفت أوريها لزول.');
addSit('cheap', 'mazin', 'خامات رخيصة للرسم', 2880, 2940, ['mazin']); addSit('expo', 'hiba', 'نبدأ معرض صغير كيف؟', -1600, -1500, ['hiba', 'mazin', 'razan'], ['ابدوا بحوش بيت، قبل ما تفتشوا عن صالة.', 'عشرة أعمال كفاية، وكل عمل جنبه سطرين عنه.', 'صوّروا المعرض كله للناس البعيدة.']); addLine('expo', 'razan', 1590, 'الصالة غالية. ليه ما في حوش؟'); addLine('expo', 'hiba', 1580, 'فكرة. وكم عمل كفاية؟');
const addThread = (id, a, b, state, list) => { D.threads.push({ id, a, b, state }); list.forEach(([by, min, body]) => D.msgs.push({ n: ++serial, id: uid(), thread: id, by, body, created: ago_(min) })); };
addThread('t1', 'waleed', 'isra', 'asked', [['waleed', 90, 'سلام، شفت «جَبَنة العصر». ممكن أسألك عن الألوان؟']]); addThread('t2', 'razan', 'isra', 'open', [['isra', 200, 'كيف ماشة القصة؟'], ['razan', 30, 'قرّبت أخلّصها. رسلت ليك فكرة الغلاف.']]);
const notice = (by, min, text, link, seen) => D.notices.push({ by, text, link, seen: !!seen, created: ago_(min) });
notice('razan', 5, 'قال رأيه في «جَبَنة العصر»', 'work/jab'); notice('tayeb', 35, 'فتح قعدة: نصوّر الضو كيف وقت العصر؟', 'sit/light'); notice('waleed', 90, 'رسل ليك طلب رسالة', 'msgs'); notice('razan', 1390, 'رأيك فاد في «راديو حبوبتي»', 'work/radio', 1); notice('mazin', 1450, 'بدا يتابعك', 'person/mazin', 1);

const pics_ = PICTURES, src = id => pics_[id] ?? '';
const P = id => ({ id: U[id].id, name: U[id].name, city: U[id].city }), clear = id => !D.blocks[id];
const postOut = p => ({ ...p, by: P(p.by), orig: 0, hidden: 0, answered: D.replies.some(r => r.post === p.id), cheered: D.marks.has('cheer' + p.id), saved: D.marks.has('save' + p.id) });
const sitOut = s => ({ ...s, by: P(s.by), writers: s.writers.map(P), state: Date.now() < s.starts ? 'soon' : Date.now() < s.ends ? 'live' : 'done', remind: D.marks.has('remind' + s.id) });
const lineOut = l => ({ ...l, by: P(l.by) }), replyOut = r => ({ ...r, by: P(r.by) });
const meOut = () => D.me && ({ ...U[D.me], ...D.privacy, ready: D.ready, mod: false, until: 0 });
const no = (status, m) => { throw Object.assign(new Error(m), { status }); };
const news_ = () => D.posts.filter(p => clear(p.by)).sort((a, b) => b.n - a.n), waits = l => l.filter(p => p.by !== D.me && p.need !== 'ard' && !D.replies.some(r => r.post === p.id));
const find = (l, id) => l.find(x => x.id === id) ?? no(404, 'ده ما موجود');
async function api(path, body) {
  await new Promise(r => setTimeout(r, 60)); const u = new URL('http://x' + path), q = Object.fromEntries(u.searchParams), [a, id, act] = u.pathname.slice(1).split('/'), me = D.me;
  if (body && a !== 'login' && !me) no(401, 'ادخل بحسابك أول');
  if (!body) {
    if (a === 'me') return { me: meOut() || null, news: D.notices.filter(n => !n.seen).length, mail: D.threads.filter(t => t.state === 'asked' && t.b === me).length };
    if (a === 'feed') { const l = news_().filter(p => !q.follow || D.follows.has(`${me}>${p.by}`)); return { list: l.map(p => ({ ...postOut(p), waiting: !q.follow && waits([p]).length > 0 })), next: 0 }; }
    if (a === 'explore') { const t = s => s.replace(/[\u064b-\u0652]/g, '').replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه'), k = t(q.q ?? ''), l = news_().filter(p => (!q.skill || p.skill === q.skill) && t(p.title + p.body + U[p.by].name).includes(k)); const w = k ? null : waits(l).at(0); return { list: l.map(postOut), next: 0, waiting: w ? postOut(w) : null, people: k ? Object.values(U).filter(x => t(x.name).includes(k)) : [] }; }
    if (a === 'posts') { const p = find(D.posts, id), own = p.by === me; return { post: postOut(p), replies: D.replies.filter(r => r.post === id && clear(r.by)).sort((x, y) => y.created - x.created).map(replyOut), follows: D.follows.has(`${me}>${p.by}`), ...(own && { cheers: D.cheers[id] ?? 0 }) }; }
    if (a === 'saved') return { list: news_().filter(p => D.marks.has('save' + p.id)).map(postOut) };
    if (a === 'users') { const own = id === me, l = news_().filter(p => p.by === id); if (!U[id]) no(404, 'الحساب ده ما موجود'); return { user: U[id], own, works: l.length, sits: D.sits.filter(s => s.writers.includes(id)).length, list: l.map(postOut), ...(own ? { followers: [...D.follows].filter(f => f.endsWith('>' + id)).length, helped: new Set(D.replies.filter(r => r.by === id && r.helped).map(r => find(D.posts, r.post).by)).size } : { follows: D.follows.has(`${me}>${id}`) }) }; }
    if (a === 'notices') { const list = D.notices.filter(n => clear(n.by)).sort((x, y) => y.created - x.created).map(n => ({ ...n, by: P(n.by) })); D.notices.forEach(n => { n.seen = true; }); return { list }; }
    if (a === 'sits' && !id) { const l = D.sits.filter(s => clear(s.by)).map(sitOut); return { live: l.filter(s => s.state === 'live').sort((x, y) => x.ends - y.ends), soon: l.filter(s => s.state === 'soon'), done: l.filter(s => s.state === 'done' && (s.summary.length || s.by.id === me)) }; }
    if (a === 'sits') { const s = find(D.sits, id); return { sit: sitOut(s), lines: D.lines.filter(l => l.sit === id && l.n > (+q.after || 0) && clear(l.by) && (s.writers.includes(l.by))).map(lineOut), own: s.by === me, out: false, seats: 12 }; }
    if (a === 'threads') { const row = t => { const m = D.msgs.filter(m => m.thread === t.id).at(-1), o = t.a === me ? t.b : t.a; return { id: t.id, with: P(o), last: m.body, updated: m.created, ask: t.state === 'asked' && t.b === me, wait: t.state !== 'open' && t.a === me }; }; if (!id) { const l = D.threads.filter(t => t.state !== 'no' && clear(t.a) && clear(t.b)).map(row).sort((x, y) => y.updated - x.updated); return { asks: l.filter(t => t.ask), list: l.filter(t => !t.ask) }; } return { ...row(find(D.threads, id)), list: D.msgs.filter(m => m.thread === id && m.n > (+q.after || 0)).map(m => ({ ...m, me: m.by === me })) }; }
    if (a === 'blocks') return { list: Object.entries(D.blocks).map(([k, kind]) => ({ ...P(k), kind })) };
    if (a === 'cases') return { list: [] };
    no(404, 'الصفحة دي ما موجودة');
  }
  const flag = k => { body.on === false ? D.marks.delete(k) : D.marks.add(k); return {}; };
  if (a === 'login') { if (id === 'code') { if (!String(body.contact).trim()) no(400, 'اكتب رقمك أو إيميلك'); setTimeout(() => toast('للتجربة: اكتب أي ٦ أرقام'), 300); return { to: body.contact, channel: /@/.test(body.contact) ? 'email' : 'sms' }; } if (!/^[\d٠-٩]{6}$/.test(body.code)) no(400, 'اكتب ٦ أرقام'); U.new = { id: 'new', name: '', city: '', skills: [], bio: '' }; D.me = 'new'; D.ready = false; return { me: meOut() }; }
  if (a === 'logout') { D.me = ''; return {}; }
  if (a === 'me') { if (id === 'delete') { D.me = ''; return {}; } if (id === 'privacy') D.privacy = { vis: body.vis, dm: body.dm }; else { if (!body.skills.length) no(400, 'اختار موهبة واحدة على الأقل'); Object.assign(U[me], { name: body.name.trim(), city: body.city, bio: body.bio, skills: body.skills }); D.ready = true; } return { me: meOut() }; }
  if (a === 'posts') { const p = find(D.posts, id); if (act === 'cheer' || act === 'save') return flag(act + id); if (act === 'need') { p.need = body.need; return {}; } if (act === 'delete') { D.posts.splice(D.posts.indexOf(p), 1); D.replies = D.replies.filter(r => r.post !== id); return {}; } if (!body.a.trim()) no(400, 'اكتب العجبك في العمل أول'); const r = { id: uid(), post: id, by: me, need: p.need, a: body.a.trim(), b: body.b.trim(), helped: false, created: Date.now() }; D.replies.push(r); return { reply: replyOut(r) }; }
  if (a === 'replies') { const r = find(D.replies, id); if (act === 'delete') D.replies.splice(D.replies.indexOf(r), 1); else r.helped = body.on !== false; return {}; }
  if (a === 'users') { if (act === 'follow') body.on === false ? D.follows.delete(`${me}>${id}`) : D.follows.add(`${me}>${id}`); else if (body.kind) D.blocks[id] = body.kind; else delete D.blocks[id]; return {}; }
  if (a === 'sits' && !id) { const s = Math.max(Date.now(), body.starts || 0), n = { id: uid(), by: me, q: body.q.trim(), starts: s, ends: s + body.minutes * M, writers: [me], summary: [] }; D.sits.push(n); return { id: n.id }; }
  if (a === 'sits') { const s = find(D.sits, id); if (act === 'remind') return flag('remind' + id); if (act === 'say') { if (!s.writers.includes(me)) s.writers.push(me); D.lines.push({ n: ++serial, id: uid(), sit: id, by: me, body: body.body.trim(), created: Date.now() }); } if (act === 'out') s.writers = s.writers.filter(w => w !== body.user); if (act === 'summary') s.summary = body.summary.split('\n').map(x => x.trim()).filter(Boolean); if (act === 'end') { if (Date.now() < s.starts) { D.sits.splice(D.sits.indexOf(s), 1); return { gone: true }; } s.ends = Date.now(); } return {}; }
  if (a === 'threads' && !id) { let t = D.threads.find(t => [t.a, t.b].includes(me) && [t.a, t.b].includes(body.to)); if (t && t.state !== 'open' && t.a === me) no(409, 'طلبك وصل. انتظر الرد'); const asked = !t && !D.follows.has(`${body.to}>${me}`); if (!t) D.threads.push(t = { id: uid(), a: me, b: body.to, state: asked ? 'asked' : 'open' }); D.msgs.push({ n: ++serial, id: uid(), thread: t.id, by: me, body: body.body.trim(), created: Date.now() }); return { id: t.id, asked }; }
  if (a === 'threads') { find(D.threads, id).state = body.ok ? 'open' : 'no'; return {}; }
  if (a === 'reports') { if (!body.reason) no(400, 'اختار الحاصل شنو'); return {}; }
  no(404, 'ده ما موجود');
}
const outbox = async () => kv_.get('outbox') ?? [], queue = async x => { kv_.set('outbox', [...await outbox(), x]); }, unqueue = async c => { kv_.set('outbox', (await outbox()).filter(x => x.client !== c)); };
async function flush() { const done = {}; for (const x of await outbox()) { const id = uid(); if (x.thumb) { const b = await createImageBitmap(x.mid); pics_[id] = URL.createObjectURL(x.mid); x.w = b.width; x.h = b.height; } D.posts.push({ n: ++serial, id, by: D.me, created: Date.now(), need: x.need, skill: x.skill, title: x.title.trim(), body: x.body.trim(), kind: x.kind, w: x.w ?? null, h: x.h ?? null }); done[x.client] = id; await unqueue(x.client); } return done; }
