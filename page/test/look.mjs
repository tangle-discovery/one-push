// What a person sees while the page opens:  node page/test/look.mjs FILE.html phone|laptop NAME [seconds,seconds...]
import { open, sleep } from './lib.mjs'; const [, , file, size = 'phone', name = 'open', secs = '1,3,6'] = process.argv;
const t = await open(file, size, { wait: false }); for (const s of secs.split(',').map(Number)) { const left = s * 1000 - (Date.now() - t.t0); if (left > 0) await sleep(left); const at = (Date.now() - t.t0) / 1000; await t.shot(`${name}_${size}_${s}s`); console.log(`${s} s: taken at ${at.toFixed(1)}..${((Date.now() - t.t0) / 1000).toFixed(1)}`, JSON.stringify(await t.p.evaluate(() => ({ live: document.body.className, ready: !!window.__ready, ...(window.__m?.stats ?? {}) })))); }
console.log('requests', t.net, 'faults', t.faults); await t.close();
