// Where the time of the start goes:  node page/test/times.mjs FILE.html [size] [bench options]
import { open } from './lib.mjs'; const [, , file, size = 'phone', bench = ''] = process.argv;
const t = await open(file, size, { query: bench && 'bench=' + bench }), show = async () => console.log(await t.p.evaluate(() => performance.getEntriesByType('mark').map(e => e.name + ' ' + (e.startTime / 1000).toFixed(1)).join('  ') + '   ' + JSON.stringify(window.__m.stats))); await show(); await t.fine(); await show(); await t.shot('times_' + size); console.log(t.faults, t.net); await t.close();
