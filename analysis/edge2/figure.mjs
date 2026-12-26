// The speed band to avoid, drawn from result.json. node figure.mjs > band.svg
import {readFileSync} from 'node:fs';
const B = JSON.parse(readFileSync(new URL('./result.json', import.meta.url))).band, W = 760, H = 460, l = 64, r = 170, t = 74, b = 56, X = v => l + (v - 48) / (102 - 48) * (W - l - r), Y = v => H - b - v / 1.9 * (H - t - b);
const area = a => 'M' + [...a.map((q, i) => [X(B.speeds[i]), Y(q[2])]), ...a.map((q, i) => [X(B.speeds[i]), Y(q[0])]).reverse()].map(p => p.map(v => v.toFixed(1)).join(',')).join('L') + 'Z', line = a => 'M' + a.map((q, i) => X(B.speeds[i]).toFixed(1) + ',' + Y(q[1]).toFixed(1)).join('L');
const g = B.one_gap, p = B.two_gaps_7_8, tx = (x, y, s, o = '') => `<text x="${x}" y="${y}" ${o}>${s}</text>`, end = a => Y(a.at(-1)[1]);
console.log(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Shaft stress over its continuous limit against speed, with one cylinder's gear out and with cylinders 7 and 8 out" font-family="system-ui, sans-serif" font-size="13" fill="#666">
<rect width="${W}" height="${H}" fill="#fff"/>
${tx(l, 28, 'One gap can overload the shaft near full speed. Two opposite gaps do not.', 'font-size="17" font-weight="600" fill="#191919"')}
${tx(l, 50, 'Computed twist in 40 imagined propeller shafts, as a share of what each may carry day after day')}
${[0, .5, 1.5].map(v => `<path d="M${l} ${Y(v)}H${W - r}" stroke="#e6e6e6"/>${tx(l - 10, Y(v) + 4, v, 'text-anchor="end"')}`).join('\n')}
<path d="M${l} ${Y(1)}H${W - r}" stroke="#191919" stroke-width="1.5"/>${tx(l - 10, Y(1) + 4, 1, 'text-anchor="end" fill="#191919"')}${tx(l + 6, Y(1) - 7, 'limit', 'fill="#191919"')}
${[50, 60, 70, 80, 90, 100].map(v => tx(X(v), H - b + 20, v, 'text-anchor="middle"')).join('')}${tx((l + W - r) / 2, H - 12, 'revolutions per minute', 'text-anchor="middle"')}
<path d="${area(g)}" fill="#257de0" fill-opacity=".2"/><path d="${line(g)}" fill="none" stroke="#257de0" stroke-width="2"/>
<path d="${area(p)}" fill="#f47230" fill-opacity=".25"/><path d="${line(p)}" fill="none" stroke="#f47230" stroke-width="2"/>
${tx(W - r + 10, end(g) - 2, 'one cylinder out', 'fill="#191919" font-weight="600"')}${tx(W - r + 10, end(g) + 15, 'line: middle shaft')}${tx(W - r + 10, end(g) + 31, `band: 8 of 10 shafts`)}
${tx(W - r + 10, end(p) - 2, '7 and 8 both out', 'fill="#191919" font-weight="600"')}
</svg>`);
