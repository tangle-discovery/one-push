// worker.js for a post: the same sum, stopping every few milliseconds so that the page can draw.
import { solve } from './physics.js'; const pause = () => new Promise(r => setTimeout(r, 0));
onmessage = async e => { try { const g = solve(e.data.q); let t = performance.now(), r; while (!(r = g.next()).done) if (performance.now() - t > 5) { await pause(); t = performance.now(); } postMessage({ id: e.data.id, r: r.value }); } catch (x) { postMessage({ id: e.data.id, err: String(x) }); } };
