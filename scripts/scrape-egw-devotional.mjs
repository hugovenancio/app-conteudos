#!/usr/bin/env node
// Devocional de Ellen G. White (365/366 leituras) a partir de
// https://m.egwwritings.org, no formato DevotionalData da app
// (src/data/devotionals/types.ts): leituras com a chave "MM-DD".
//
// Adaptado de scripts/scrape-egw-devotional.mjs da app, com:
//   - --lang=es|pt|en (meses nessa língua);
//   - percorre o livro inteiro pela ligação «Next», desde o início (no
//     catálogo espanhol os meses do índice têm ids fora de ordem);
//   - --out=<caminho>; pedidos em série com pausa e novas tentativas.
//
// Uso:
//   node scripts/scrape-egw-devotional.mjs <bookId> <slug> <abbrev> <year> \
//        --lang=es --title="Hijos e Hijas de Dios" --out=devocionais/x-es/es-v1.json

import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const UA = 'AdventistaApp-ContentSeed/1.0 (+https://github.com/hugovenancio/app-conteudos)';
const HOST = 'https://m.egwwritings.org';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const MONTHS = {
  // pt
  janeiro: '01', fevereiro: '02', marco: '03', abril: '04', maio: '05', junho: '06',
  julho: '07', agosto: '08', setembro: '09', outubro: '10', novembro: '11', dezembro: '12',
  // es
  enero: '01', febrero: '02', marzo: '03', mayo: '05', junio: '06', julio: '07',
  septiembre: '09', setiembre: '09', octubre: '10', noviembre: '11', diciembre: '12',
  // en
  january: '01', february: '02', march: '03', april: '04', may: '05', june: '06',
  july: '07', august: '08', september: '09', october: '10', november: '11', december: '12',
};
const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');

async function fetchHtml(url, attempt = 0) {
  try {
    const r = await fetch(url, { headers: { 'User-Agent': UA, Accept: 'text/html' } });
    if (!r.ok) {
      if ([429, 500, 502, 503, 504].includes(r.status) && attempt < 5) throw new Error(`status ${r.status}`);
      throw Object.assign(new Error(`${r.status} ${r.statusText} ${url}`), { fatal: true });
    }
    return await r.text();
  } catch (e) {
    if (e.fatal || attempt >= 5) throw e;
    const wait = 3000 * (attempt + 1);
    console.error(`  nova tentativa ${attempt + 1} daqui a ${wait}ms (${e.message}) — ${url}`);
    await sleep(wait);
    return fetchHtml(url, attempt + 1);
  }
}

function decodeEntities(s) {
  return s
    .replace(/&nbsp;/g, ' ')
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&mdash;/g, '—')
    .replace(/&ndash;/g, '–')
    .replace(/&hellip;/g, '…')
    .replace(/&laquo;/g, '«')
    .replace(/&raquo;/g, '»')
    .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n)))
    .replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)));
}
const stripTags = (s) => decodeEntities(s.replace(/<[^>]+>/g, '')).replace(/\s+/g, ' ').trim();
const visibleOf = (block) => {
  const m = block.match(/<span[^>]*\begw_content\b[^>]*>([\s\S]*?)<\/span>\s*<span\s+class="egw_refcode"/);
  return m ? m[1] : block;
};

const DATE = /^(.*?)[\s,;:—–-]*\b(\d{1,2})\s*[º°]?\s*(?:de\s+)?([A-Za-zÀ-ÿ]+)\s*\.?$/i;
const DATE_EN = /^(.*?)[\s,;:—–-]*\b([A-Za-z]+)\s+(\d{1,2})\s*\.?$/;

function parseDate(text) {
  let m = text.match(DATE);
  if (m && MONTHS[norm(m[3])]) {
    return { title: m[1].replace(/[\s,;:—–-]+$/, '').trim(), mm: MONTHS[norm(m[3])], day: String(Number(m[2])).padStart(2, '0') };
  }
  m = text.match(DATE_EN);
  if (m && MONTHS[norm(m[2])]) {
    return { title: m[1].replace(/[\s,;:—–-]+$/, '').trim(), mm: MONTHS[norm(m[2])], day: String(Number(m[3])).padStart(2, '0') };
  }
  return null;
}

function parsePageEvents(html) {
  const all = [];
  let m;
  const hRe = /<h[2-4]\b([^>]*)>([\s\S]*?)<\/h[2-4]>/g;
  while ((m = hRe.exec(html))) {
    const pid = (m[1].match(/data-para-id="([^"]+)"/) || [])[1];
    if (!pid) continue;
    const d = parseDate(stripTags(m[2]));
    if (!d) continue;
    all.push({ pos: m.index, kind: 'date', paraId: pid, ...d });
  }
  const pRe = /<p\b[^>]*\bclass="[^"]*\b(devotionaltext|standard-indented|standard-noindent)\b[^"]*"[^>]*\bdata-para-id="([^"]+)"[\s\S]*?<\/p>/g;
  while ((m = pRe.exec(html))) {
    const visible = visibleOf(m[0]);
    if (m[1] === 'devotionaltext') {
      const refs = [...visible.matchAll(/<a[^>]*\begwlink_bible\b[^>]*>([\s\S]*?)<\/a>/g)].map((x) => stripTags(x[1]));
      const text = stripTags(visible.replace(/<a[^>]*\begwlink_bible\b[^>]*>[\s\S]*?<\/a>/g, '')).replace(/[\s.,;:]+$/, '');
      all.push({ pos: m.index, kind: 'verse', paraId: m[2], text, reference: refs.join('; ') });
    } else {
      const text = stripTags(visible);
      if (text) all.push({ pos: m.index, kind: 'body', paraId: m[2], text });
    }
  }
  return all.sort((a, b) => a.pos - b.pos);
}

const nextHref = (html) => (html.match(/<li class="next">[\s\S]*?<a[^>]*href="([^"#]+)"/) || [])[1] || null;

const args = process.argv.slice(2);
const flags = Object.fromEntries(
  args.filter((a) => a.startsWith('--')).map((a) => {
    const i = a.indexOf('=');
    return i < 0 ? [a.slice(2), true] : [a.slice(2, i), a.slice(i + 1)];
  }),
);
const [bookId, slug, abbrev, year] = args.filter((a) => !a.startsWith('--'));
const lang = flags.lang || 'pt';
const delay = Number(flags.delay || 700);
if (!flags.out) { console.error('falta --out'); process.exit(1); }

let url = `${HOST}/${lang}/book/${bookId}.${flags.start || 0}`;
const seen = new Set();
const events = [];
let pages = 0;
while (url) {
  pages++;
  const html = await fetchHtml(url);
  for (const ev of parsePageEvents(html)) {
    const key = `${ev.kind}:${ev.paraId}`;
    if (seen.has(key)) continue;
    seen.add(key);
    events.push(ev);
  }
  const next = nextHref(html);
  if (!next || pages >= Number(flags['max-pages'] || 1500)) break;
  url = `${HOST}${next}`;
  if (pages % 50 === 0) console.log(`  ${pages} páginas…`);
  await sleep(delay);
}

const readings = {};
const problems = [];
let cur = null;
const flush = () => {
  if (!cur) return;
  const key = `${cur.mm}-${cur.day}`;
  if (readings[key]) problems.push(`${key} repetido («${cur.title}»)`);
  else readings[key] = { title: cur.title, verse: cur.verse, body: cur.body.join('\n\n') };
  cur = null;
};
for (const ev of events) {
  if (ev.kind === 'date') {
    flush();
    cur = { mm: ev.mm, day: ev.day, title: ev.title, verse: { text: '', reference: '' }, body: [] };
  } else if (!cur) {
    continue;
  } else if (ev.kind === 'verse' && !cur.verse.text && !cur.body.length) {
    cur.verse = { text: ev.text, reference: ev.reference };
  } else {
    cur.body.push(ev.text);
  }
}
flush();

const sorted = Object.fromEntries(Object.keys(readings).sort().map((k) => [k, readings[k]]));
for (const [k, r] of Object.entries(sorted)) {
  if (!r.title) problems.push(`${k} sem título`);
  if (!r.verse.text) problems.push(`${k} sem versículo`);
  if (!r.verse.reference) problems.push(`${k} sem referência`);
  if (!r.body) problems.push(`${k} sem texto`);
}
const data = { id: slug, title: flags.title || slug, abbrev, year: Number(year), readings: sorted };
const outPath = resolve(flags.out);
mkdirSync(dirname(outPath), { recursive: true });
writeFileSync(outPath, JSON.stringify(data, null, 1) + '\n');
console.log(`[${slug}] ${pages} páginas, ${Object.keys(sorted).length} leituras → ${outPath}`);
for (const p of problems) console.log(`  PROBLEMA: ${p}`);
