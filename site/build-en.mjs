/* سایت انگلیسی در ریشه (/، /chester.html …) از روی صفحه‌های فارسی fa/ (منبع) ساخته می‌شود.
   متن انگلیسی خود صفحه‌ها در data-en است و layout.js جایش می‌گذارد؛ این‌جا زبان صفحه، مسیر فایل‌ها
   و عنوان/پیش‌نمایش لینک (og:) عوض می‌شود. en/ فقط لینک‌های قدیمی /en/… را به ریشه می‌فرستد.
   بعد از هر تغییر در fa/*.html:  node site/build-en.mjs
   صفحه‌های .html ریشه و en/ را دستی ویرایش نکن؛ فقط fa/. */
import { readdirSync, readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const src = join(root, 'fa');
const pages = readdirSync(src).filter(f => f.endsWith('.html'));

for (const f of pages) {
  let s = readFileSync(join(src, f), 'utf8');
  const html = '<html lang="fa" dir="rtl" data-root="../">';
  if (!s.includes(html)) throw new Error(`fa/${f}: تگ <html lang="fa" … data-root="../"> پیدا نشد`);
  s = s.replace(html, '<html lang="en" dir="ltr">')
    .replace('<!doctype html>', `<!doctype html>\n<!-- ساخته‌شده از fa/${f} با site/build-en.mjs؛ دستی ویرایش نکن -->`)
    .replace(/(href|src)="\.\.\/(site|engine|products)\//g, '$1="$2/')
    .replace(/from '\.\.\/engine\//g, "from './engine/")
    /* عنوان، توضیح و پیش‌نمایش لینک همین‌جا انگلیسی می‌شوند: پیش‌نمایش اینستاگرام و iMessage جاوااسکریپت اجرا نمی‌کند */
    .replace(/<title data-en="([^"]*)">[^<]*<\/title>/, '<title>$1</title>')
    .replace(/<meta\b[^>]*\bdata-en-content="[^"]*"[^>]*>/g, tag => {
      const en = tag.match(/data-en-content="([^"]*)"/)[1];
      return tag.replace(/\sdata-en-content="[^"]*"/, '').replace(/\scontent="[^"]*"/, ` content="${en}"`);
    });
  writeFileSync(join(root, f), s);
}

/* لینک‌های قدیمی /en/<صفحه> ← همان صفحه در ریشه (با رنگ‌های طرح) */
const en = join(root, 'en');
rmSync(en, { recursive: true, force: true }); mkdirSync(en);
for (const f of pages) {
  const to = f === 'index.html' ? '../' : '../' + f;
  writeFileSync(join(en, f), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Dekora</title>
<meta http-equiv="refresh" content="0;url=${to}"><link rel="canonical" href="${to}">
<script>location.replace('${to}'+location.search+location.hash)</script></head>
<body><a href="${to}">Dekora</a></body></html>
`);
}
console.log('ریشه (انگلیسی):', pages.join('، '), '· en/ ← ریشه');
