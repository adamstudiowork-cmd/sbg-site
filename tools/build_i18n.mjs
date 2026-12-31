// Языковые версии сайта: из готовых русских страниц dist/ делает dist/en, dist/de, dist/ky
// и включает переключатель языка на всех страницах. Переводы — tools/i18n.json.
// Нет перевода строки — остаётся русский текст, а в логе сборки появляется предупреждение.
import { readFileSync, writeFileSync, mkdirSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const DIST = join(HERE, '..', 'dist');
const SITE = 'https://sbg.kg';
const DICT = JSON.parse(readFileSync(join(HERE, 'i18n.json'), 'utf8'));
const LANGS = [['ky', 'KG'], ['ru', 'RU'], ['de', 'DE'], ['en', 'EN']];
const CYR = /[А-Яа-яЁё]/;
const TITLE = ' — SBG, Shirin Business Group';
const W = {
  open: { en: 'Open', de: 'Öffnen', ky: 'Ачуу' },
  load: { en: 'Download', de: 'Herunterladen', ky: 'Жүктөө' },
  slide: { en: (a, b) => `Slide ${a} of ${b}`, de: (a, b) => `Folie ${a} von ${b}`, ky: (a, b) => `Слайд ${a} / ${b}` },
};
const missing = new Set();

function look(s, l) {
  if (DICT[s]) return DICT[s][l];
  let m;
  if (s.endsWith(TITLE)) { const t = look(s.slice(0, -TITLE.length), l); return t && t + TITLE; }
  if ((m = /^(Открыть|Скачать): (.+)$/.exec(s))) { const t = look(m[2], l); return t && `${W[m[1] === 'Открыть' ? 'open' : 'load'][l]}: ${t}`; }
  if ((m = /^Скачать, ([\d,]+) МБ$/.exec(s))) return `${W.load[l]}, ${l === 'en' ? m[1].replace(',', '.') : m[1]} ${l === 'ky' ? 'МБ' : 'MB'}`;
  if ((m = /^(.+)\. Слайд (\d+) из (\d+)$/.exec(s))) { const t = look(m[1], l); return t && `${t}. ${W.slide[l](m[2], m[3])}`; }
  if ((m = /^([^:]+): (.+)$/.exec(s))) { const a = look(m[1], l), b = look(m[2], l); return a && b && `${a}: ${b}`; }
}
function tr(raw, l) {
  const key = raw.replace(/&nbsp;|\s/g, ' ').replace(/ +/g, ' ').trim();
  if (/^\d{1,3} \d{3}$/.test(key) && l !== 'ky') return raw.replace(/(\d)(?:&nbsp;|\s)(\d)/, l === 'en' ? '$1,$2' : '$1.$2');
  if (!CYR.test(key)) return raw;
  const t = look(key, l);
  if (t === undefined) { missing.add(key); return raw; }
  const [, a, , z] = /^(\s*)([\s\S]*?)(\s*)$/.exec(raw);
  return (t.startsWith('-') ? '' : a) + t + z; // «2018» + «-жылдан бери» пишется слитно
}
function translate(html, l) {
  return html.replace(/<!--[\s\S]*?-->|<(script|style)\b[\s\S]*?<\/\1>|<[^>]+>|[^<]+/g, (tok) => {
    if (tok.startsWith('<!--')) return '';
    if (/^<(script|style)/.test(tok)) return tok;
    if (tok[0] === '<') return CYR.test(tok) ? tok.replace(/="([^"]*)"/g, (m, v) => (CYR.test(v) ? `="${tr(v, l)}"` : m)) : tok;
    return tr(tok, l);
  });
}
const url = (l, p) => (l === 'ru' ? '/' : `/${l}/`) + p;
function switcher(html, l, p) {
  const a = (cur) => LANGS.map(([c, t]) => `<a href="${url(c, p)}" lang="${c}" hreflang="${c}"${c === l && cur ? ' class="is-on" aria-current="true"' : ''}>${t}</a>`);
  html = html.replace(/(<div class="lang[^>]*>)[\s\S]*?(<\/div>)/g, (m, s, e) => s + a(true).join('') + e);
  html = html.replace(/(<span class="(?:footer|contact)__lang">)[\s\S]*?(<\/span>)/g, (m, s, e) => s + a(false).join('&ensp;') + e);
  if (/name="robots"[^>]*noindex/.test(html)) return html;
  const alt = LANGS.map(([c]) => `  <link rel="alternate" hreflang="${c}" href="${SITE}${url(c, p)}">\n`).join('');
  return html.replace('</head>', `${alt}  <link rel="alternate" hreflang="x-default" href="${SITE}${url('ru', p)}">\n</head>`);
}

const pages = readdirSync(DIST, { recursive: true }).map(String).filter((f) => /(^|[\\/])index\.html$/.test(f) && !/^(en|de|ky|assets)[\\/]/.test(f));
const js = readFileSync(join(DIST, 'v5.js'), 'utf8');
const jsKeys = Object.keys(DICT).filter((k) => js.includes(`'${k}'`));
for (const f of pages) {
  const src = readFileSync(join(DIST, f), 'utf8');
  const p = f.replace(/\\/g, '/').replace(/index\.html$/, '');
  for (const [l] of LANGS) {
    let h = src;
    if (l !== 'ru') {
      h = translate(h, l).replace('<html lang="ru">', `<html lang="${l}">`);
      // Стили и скрипты общие, лежат в корне сайта
      h = h.replace(/(href|src)="(?:\.\.\/)*((?:corp\/)?[\w.-]+\.(?:css|js)\?[^"]*)"/g, '$1="/$2"');
      const t = JSON.stringify(Object.fromEntries(jsKeys.map((k) => [k, DICT[k][l]]))).replace(/</g, '\\u003c');
      h = h.replace(/<script src="\/v5\.js/, `<script>window.SBG_T=${t}</script>\n$&`);
    }
    const out = join(DIST, l === 'ru' ? '' : l, f);
    mkdirSync(dirname(out), { recursive: true });
    writeFileSync(out, switcher(h, l, p));
  }
}
console.log(`i18n: ${pages.length} страниц × ${LANGS.length} языка`);
if (missing.size) console.warn(`i18n: НЕТ ПЕРЕВОДА (${missing.size}):\n` + [...missing].map((s) => '  - ' + s).join('\n'));
