#!/usr/bin/env node
// Livro de Ellen G. White a partir de https://m.egwwritings.org, em qualquer
// língua do site, no formato BookData da app (src/data/books/types.ts).
//
// Adaptado de scripts/scrape-egw-book.mjs da app. Diferenças:
//   - --lang=es (ou pt, en, …): catálogo da língua.
//   - --out=<caminho>: ficheiro de saída (ex.: livros/x-es/es-v1.json).
//   - --toc: só mostra o índice, não descarrega capítulos.
//   - Ignora a entrada «Índice»/«Contenido» do sumário.
//   - Pedidos em série, com pausa entre páginas e novas tentativas.
//
// Uso:
//   node scripts/scrape-egw-book.mjs <bookId> <slug> <abbrev> <year> \
//        --lang=es --title="El Camino a Cristo" --out=livros/caminho-a-cristo-es/es-v1.json

import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const UA = 'AdventistaApp-ContentSeed/1.0 (+https://github.com/hugovenancio/app-conteudos)';
const HOST = 'https://m.egwwritings.org';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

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

const SKIP_LABEL = /^(Read|[ÍI]ndice|Contenido|Contenidos|Sum[áa]rio|Contents)$/i;
const HEADED = /^(?:Cap[íi]tulo|Se[çc][ãa]o|Secci[óo]n|Parte|Part|Section|Lesson|Lecci[óo]n|Li[çc][ãa]o)\s+(\d+)\s*[-—–:.]\s*(.+)$/i;
const FRONT = /pref[áa]cio|prefacio|pr[óo]logo|introdu[çc][ãa]o|introducci[óo]n|prefa[cç]e|al lector|nota de los editores|presentaci[óo]n/i;

async function getToc(bookId, lang) {
  const html = await fetchHtml(`${HOST}/${lang}/book/${bookId}/toc`);
  const re = new RegExp(`href=['"]/${lang}/book/${bookId}\\.(\\d+)['"][^>]*>([^<]+)<`, 'g');
  const out = [];
  let m;
  while ((m = re.exec(html))) {
    const cid = Number(m[1]);
    const label = decodeEntities(m[2]).replace(/\s+/g, ' ').trim();
    if (cid === 0 || SKIP_LABEL.test(label)) continue;
    if (out.some((x) => x.chapterId === cid)) continue;
    const cap = label.match(HEADED);
    if (cap) {
      out.push({ chapterId: cid, number: Number(cap[1]), title: cap[2].trim() });
    } else if (out.length || FRONT.test(label)) {
      out.push({ chapterId: cid, number: out.length + 1, title: label });
    } else {
      // Primeira entrada sem número nem cara de prefácio: guarda-a na mesma.
      out.push({ chapterId: cid, number: 1, title: label });
    }
  }
  return out;
}

function parsePageParagraphs(html) {
  const out = [];
  const re = /<p\b[^>]*\bclass="[^"]*\begw_content_wrapper\b[^"]*\b(indented|noindent)\b[^"]*"[^>]*\bdata-para-id="([^"]+)"[\s\S]*?<\/p>/g;
  let m;
  while ((m = re.exec(html))) {
    const block = m[0];
    const spanM = block.match(/<span[^>]*\begw_content\b[^>]*>([\s\S]*?)<\/span>\s*<span\s+class="egw_refcode"/);
    const text = stripTags(spanM ? spanM[1] : block);
    if (text) out.push({ paraId: m[2], text });
  }
  return out;
}

function nextHref(html) {
  const m = html.match(/<li class="next">[\s\S]*?<a[^>]*href="([^"#]+)"/);
  return m ? m[1] : null;
}

async function walkChapter(bookId, lang, fromParaId, stopAtParaId, delay) {
  let url = `${HOST}/${lang}/book/${bookId}.${fromParaId}`;
  const seen = new Set();
  const paragraphs = [];
  let pages = 0;
  while (url) {
    pages++;
    const html = await fetchHtml(url);
    for (const p of parsePageParagraphs(html)) {
      const n = Number(p.paraId.split('.').pop());
      if (!Number.isFinite(n) || n < fromParaId || n >= stopAtParaId) continue;
      if (seen.has(p.paraId)) continue;
      seen.add(p.paraId);
      paragraphs.push(p.text);
    }
    const next = nextHref(html);
    if (!next) break;
    const nm = next.match(/\.(\d+)(?:[#?]|$)/);
    const nextId = nm ? Number(nm[1]) : null;
    if (nextId === null || nextId >= stopAtParaId) break;
    url = `${HOST}${next}`;
    await sleep(delay);
  }
  return { paragraphs, pages };
}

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

const toc = await getToc(bookId, lang);
console.log(`[${slug}] ${lang}/${bookId}: ${toc.length} capítulos`);
if (flags.toc) {
  for (const c of toc) console.log(`  ${c.number}@${c.chapterId}: ${c.title}`);
  process.exit(0);
}
if (!toc.length || !flags.out) {
  console.error('sem índice, ou falta --out');
  process.exit(1);
}
const chapters = [];
for (let i = 0; i < toc.length; i++) {
  const ch = toc[i];
  const stopAt = i + 1 < toc.length ? toc[i + 1].chapterId : Number.POSITIVE_INFINITY;
  const { paragraphs, pages } = await walkChapter(bookId, lang, ch.chapterId, stopAt, delay);
  console.log(`  ${ch.number}. ${ch.title} — ${paragraphs.length} parágrafos (${pages} páginas)`);
  chapters.push({ number: ch.number, title: ch.title, paragraphs });
  await sleep(delay);
}
const data = { id: slug, title: flags.title || slug, author: 'Ellen G. White', abbrev, year: Number(year), chapters };
const outPath = resolve(flags.out);
mkdirSync(dirname(outPath), { recursive: true });
writeFileSync(outPath, JSON.stringify(data, null, 1) + '\n');
console.log(`[${slug}] ${outPath}: ${chapters.length} capítulos, ${chapters.reduce((s, c) => s + c.paragraphs.length, 0)} parágrafos`);
