import { mkdirSync } from 'node:fs';
import { randomBytes } from 'node:crypto';
import { join, resolve } from 'node:path';
import { openDb } from './db.js';
import { createApi } from './api.js';
import { serve } from './http.js';
import { contact } from './util.js';

const { PORT = 3000, DATA_DIR = 'data', SECRET, CODE_WEBHOOK, CODE_WEBHOOK_TOKEN, MODS = '', BASE_URL = '', TRUST_PROXY, NODE_ENV } = process.env;
const live = NODE_ENV === 'production';
if (live && !(SECRET?.length >= 32 && CODE_WEBHOOK && BASE_URL.startsWith('https://'))) {
  console.error('Production needs SECRET (32+ characters), CODE_WEBHOOK and an https BASE_URL. See app/README.md.'); process.exit(1);
}
async function webhook(msg) {
  const r = await fetch(CODE_WEBHOOK, { method: 'POST', signal: AbortSignal.timeout(10e3), headers: { 'Content-Type': 'application/json', ...(CODE_WEBHOOK_TOKEN && { Authorization: `Bearer ${CODE_WEBHOOK_TOKEN}` }) }, body: JSON.stringify(msg) });
  if (!r.ok) throw new Error(`webhook answered ${r.status}`);
}
const dir = resolve(DATA_DIR); mkdirSync(dir, { recursive: true });
const db = openDb(join(dir, 'dullna.db'));
const api = createApi({ db, dir, secret: SECRET || randomBytes(32).toString('hex'), send: CODE_WEBHOOK ? webhook : async m => console.log(`[login code] ${m.to}: ${m.code}`), mods: MODS.split(',').filter(Boolean).map(m => contact(m).to) });
const timer = setInterval(() => { try { api.sweep(); } catch (e) { console.error(e); } }, 60e3);
const server = serve({ api, base: BASE_URL.replace(/\/$/, ''), secure: live, trustProxy: !!TRUST_PROXY }).listen(PORT, () => console.log(`Dullna: http://localhost:${PORT}`));
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => { clearInterval(timer); server.close(() => { db.close(); process.exit(0); }); server.closeAllConnections(); });
