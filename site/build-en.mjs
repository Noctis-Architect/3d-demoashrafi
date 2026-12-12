/* نسخهٔ انگلیسی سایت در en/ (آدرس‌ها: /en/، /en/chester.html …) از روی همان صفحه‌های فارسی ریشه.
   متن انگلیسی خود صفحه‌ها در data-en است و layout.js جایش می‌گذارد؛ این‌جا فقط زبان صفحه و مسیر فایل‌ها عوض می‌شود.
   بعد از هر تغییر در صفحه‌های ریشه:  node site/build-en.mjs
   en/ و fa/ را دستی ویرایش نکن. */
import { readdirSync, readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const out = join(root, 'en');
rmSync(out, { recursive: true, force: true }); mkdirSync(out);

const pages = readdirSync(root).filter(f => f.endsWith('.html'));
for (const f of pages) {
  let s = readFileSync(join(root, f), 'utf8');
  const html = '<html lang="fa" dir="rtl">';
  if (!s.includes(html)) throw new Error(`${f}: تگ <html> فارسی پیدا نشد`);
  s = s.replace(html, '<html lang="en" dir="ltr" data-root="../">')
    .replace('<!doctype html>', `<!doctype html>\n<!-- ساخته‌شده از ../${f} با site/build-en.mjs؛ دستی ویرایش نکن -->`)
    .replace(/(href|src)="(site|engine|products)\//g, '$1="../$2/')
    .replace(/from '\.\/engine\//g, "from '../engine/")
    /* عنوان، توضیح و پیش‌نمایش لینک (og:) همین‌جا انگلیسی می‌شوند: پیش‌نمایش اینستاگرام و تلگرام جاوااسکریپت اجرا نمی‌کند */
    .replace(/<title data-en="([^"]*)">[^<]*<\/title>/, '<title>$1</title>')
    .replace(/<meta\b[^>]*\bdata-en-content="[^"]*"[^>]*>/g, tag => {
      const en = tag.match(/data-en-content="([^"]*)"/)[1];
      return tag.replace(/\sdata-en-content="[^"]*"/, '').replace(/\scontent="[^"]*"/, ` content="${en}"`);
    });
  writeFileSync(join(out, f), s);
}

/* /fa/ ← همان صفحه‌های فارسی ریشه */
mkdirSync(join(root, 'fa'), { recursive: true });
writeFileSync(join(root, 'fa', 'index.html'), `<!doctype html>
<html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>دکورا</title>
<meta http-equiv="refresh" content="0;url=../"><link rel="canonical" href="../">
<script>location.replace('../'+location.search+location.hash)</script></head>
<body><a href="../">دکورا</a></body></html>
`);
console.log('en/:', pages.join('، '), '· fa/ → ریشه');
