// The page is one file under 7 MB, asks the network for nothing, and says what the notes say today.   node page/app/check.mjs [FILE.html]
import fs from 'fs'; import zlib from 'zlib'; import { fileURLToPath } from 'url';
const at = f => fileURLToPath(new URL(f, import.meta.url)), h = fs.readFileSync(process.argv[2] ?? at('../index.html'), 'utf8'); let bad = 0;
const t = (n, ok) => { console.log(ok ? 'ok  ' : 'FAIL', n); if (!ok) bad++; };
t('under the 7 MiB Disco allows: ' + (Buffer.byteLength(h) / 1e6).toFixed(2), Buffer.byteLength(h) <= 7340032);
// the program is packed in the file as text: unpack it the way the page does
const s = h.match(/id="code">([^<]*)</)?.[1] ?? '', T = new Uint8Array(128); { let k = 0; for(let c=33;c<127;c++)if(![34,45,47,58,60,61,64,92,95,126].includes(c)) T[c] = k++; }
const o = Buffer.alloc(s.length); let b = 0, n = 0, p = 0, i = 0; for (; i + 1 < s.length; i += 2) { const v = T[s.charCodeAt(i)] + T[s.charCodeAt(i + 1)]*84; b |= v << n; n += (v&4095)>=2960?12:13; while (n > 7) { o[p++] = b & 255; b >>>= 8; n -= 8; } } if (i < s.length) o[p++] = (b | T[s.charCodeAt(i)] << n) & 255;
const L = +(h.match(/subarray\(0,(\d+)\)/)?.[1] ?? 0); let js = ''; try { js = zlib.gunzipSync(o.subarray(0, L)).toString(); } catch (e) { } t('the program inside unpacks', js.length > 1e5);
const outside = /(?:src|srcset|href)=["']?https?:|url\(["']?https?:|import\(["']https?:|fetch\(["'`]https?:|new WebSocket|XMLHttpRequest|sendBeacon/i; t('nothing is loaded from outside', !outside.test(h.replace(s, '')) && !outside.test(js));
t('no path of a home folder', !/\/(home|Users|root)\/\w/.test(h.replace(s, '')) && !/\/(home|Users|root)\/\w/.test(js));
const flat = x => x.replace(/\\u([0-9a-f]{4})/gi, (_, c) => String.fromCharCode(parseInt(c, 16))).replace(/\\(.)/g, '$1'), all = flat(js); let miss = [], N = 0;
const used = at('out/notes.json'); /* those whose piece is on the machine, counts filled in: written by the build */
for (const q of fs.existsSync(used) ? JSON.parse(fs.readFileSync(used, 'utf8')) : []) { N++; if (!all.includes(flat(q.first).slice(0, 60))) miss.push(q.id); }
if (!N) console.log('     notes not compared: no build here'); else t(`all ${N} notes are in the page as the build took them from notes/*.json` + (miss.length ? ', missing: ' + miss.slice(0, 8).join(' ') : ''), !miss.length);
if (/Content-Security-Policy/.test(h)) { // the page for a post on Disco: what its frame refuses may stand nowhere, not even unused, neither in the file nor in the packed program
  const no = /fetch\(|XMLHttpRequest|WebSocket|EventSource|importScripts|\bimport\(|localStorage|sessionStorage|indexedDB|<form|<iframe|<object|<base|window\.open|(?:src|href)=["'`]?http|new Worker\(|WebAssembly|\beval\(|new Function/g;
  t('nothing in it that a post refuses: ' + ([...h.matchAll(no), ...js.matchAll(no)].map(m => m[0]).join(' ') || 'none'), !no.test(h) && !(no.lastIndex = 0, no.test(js))); t('under 7 340 032 bytes', Buffer.byteLength(h) < 7340032); }
process.exit(bad ? 1 : 0);
