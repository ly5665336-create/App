import { createHash, randomBytes } from 'node:crypto';

export class Fail extends Error { constructor(status, message) { super(message); this.status = status; } }
export const id = () => randomBytes(9).toString('base64url');
export const sha = s => createHash('sha256').update(s).digest('hex');
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
export const latin = s => String(s).replace(/[٠-٩]/g, d => d.charCodeAt(0) - 0x660).replace(/[۰-۹]/g, d => d.charCodeAt(0) - 0x6f0);

// Search ignores vowel marks and the common spelling variants.
export const norm = s => latin(s).toLowerCase().replace(/[\u0610-\u061a\u064b-\u065f\u0670\u0640]/g, '').replace(/[أإآٱ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي').replace(/\s+/g, ' ').trim();

export function text(v, max, name, required = true) {
  if (v != null && typeof v !== 'string') throw new Fail(400, 'الطلب ما مظبوط');
  const s = (v ?? '').replace(/\r/g, '').replace(/[\u0000-\u0009\u000b-\u001f\u202a-\u202e\u2066-\u2069]/g, '').trim();
  if (required && !s) throw new Fail(400, `اكتب ${name}`);
  if ([...s].length > max) throw new Fail(400, `${name} أطول من المسموح`);
  return s;
}

// Returns {to, channel}. Local Sudanese numbers become international.
export function contact(raw) {
  const s = latin(raw ?? '').trim().toLowerCase();
  if (s.includes('@')) {
    if (s.length > 200 || !/^[^\s@<>"',;]+@[^\s@<>"',;]+\.[a-z]{2,}$/.test(s)) throw new Fail(400, 'الإيميل ما مظبوط');
    return { to: s, channel: 'email' };
  }
  let p = s.replace(/[\s()\-.]/g, '').replace(/^00/, '+');
  if (/^0\d{9}$/.test(p)) p = '+249' + p.slice(1); else if (/^[19]\d{8}$/.test(p)) p = '+249' + p;
  if (!/^\+[1-9]\d{7,14}$/.test(p)) throw new Fail(400, 'الرقم ما مظبوط. لو برّه السودان ابدا بـ + ورمز البلد');
  return { to: p, channel: 'sms' };
}

// Drops metadata (including GPS position) from a JPEG and reads its size.
export function cleanJpeg(buf) {
  const bad = () => { throw new Fail(400, 'الصورة ما مظبوطة'); };
  if (buf.length < 20 || buf[0] !== 0xff || buf[1] !== 0xd8) bad();
  const out = [buf.subarray(0, 2)]; let i = 2, w = 0, h = 0;
  for (;;) {
    if (i + 4 > buf.length || buf[i] !== 0xff) bad();
    const m = buf[i + 1];
    if (m === 0xff) { i++; continue; }
    const len = buf.readUInt16BE(i + 2);
    if (len < 2 || i + 2 + len > buf.length) bad();
    if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) { h = buf.readUInt16BE(i + 5); w = buf.readUInt16BE(i + 7); }
    if (m === 0xda) { out.push(buf.subarray(i)); break; }
    if (!((m >= 0xe1 && m <= 0xef) || m === 0xfe)) out.push(buf.subarray(i, i + 2 + len));
    i += 2 + len;
  }
  if (!w || !h) bad();
  return { data: Buffer.concat(out), w, h };
}
