"""The proved moves as motion data for page and film.     python dense/order/paths.py [--order dense/order/order.json] [--out dense/order/paths.json]
For every step, move by move in the order of order.json:  m = kg, s = second in the step at which it starts, w = waypoints [[t, x, y, z], ...]: seconds after s, and millimetres from the place where the piece stands in the engine (or from where a hoist left it).
A move with `axis` and `pivot` also turns: its waypoints have a fifth number, degrees about that axis through that point (workshop frame, where the piece stands before the move); turn first, then shift.
Taking apart as written; putting together = the list backwards, each move from its last waypoint to its first. The legs are exactly those that prove.py sweeps; between two waypoints the way is straight.
Frame: the WORKSHOP frame of dense/layout.py, a mirror image of the real engine. Publish through dense/real.py (real.point of the piece's place plus the waypoint).
Speeds. Hoist: 6.0 m a minute, and 0.6 to 1.5 slow (published: Sulzer RTA96C Marine Installation Manual V.04, crane requirements, section H); the first 300 mm of a lift go at 1.0 (ASSUMED share). Crane sideways 20 m a minute, a hand 0.3 m a second, a screw or nut 4 s and 2 s more for each 10 mm of its way: all ASSUMED.
Moves follow one another; how many hands work at once is not said here."""
import os, sys, json, argparse
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
FAST_LIFT, SLOW_LIFT, SIDE, HAND_V, HAND = 100., 1000/60, 1000/3, 300., 25.          # mm a second; kg
def way(legs, kg, screw):
    """waypoints of one move"""
    t = 0.; p = np.zeros(3); W = [[0, 0, 0, 0]]
    for x, y, z, L in legs:
        d = np.array((x, y, z), float); d /= np.linalg.norm(d)
        cut = [(min(300., L), SLOW_LIFT), (max(0., L-300.), FAST_LIFT)] if kg > HAND and abs(z) > .3 and not screw else [(L, SIDE if kg > HAND else HAND_V)]
        for l, v in cut:
            if l <= 0: continue
            t += 4+l/5. if screw and len(W) == 1 else l/v; p = p+d*l; W.append([round(t, 1), *np.round(p, 1).tolist()])
    return W
def main():
    from engine import Engine; from order import RHO, FAST
    a = argparse.ArgumentParser(); a.add_argument('--order', default=HERE+'/order.json'); a.add_argument('--out', default=HERE+'/paths.json'); a.add_argument('--folder'); a = a.parse_args(); E = Engine(a.folder, 1); O = json.load(open(a.order)); kg = np.array([E.vol[k]*RHO.get(E.mat[k], 7850)*1e-9 for k in range(len(E.name))]); out = []; n = 0
    for st in O['steps']:
        t = 0.; L = []
        for m in st['moves']:
            i, _ = E.unpack(m['pieces'])
            if not i: L.append(None); continue
            w = float(kg[E.k[i]].sum()); W = way(m['out'], w, bool(FAST.search(E.name[E.k[i[0]]].split('.')[1])) and w <= HAND); G = m.get('guide')
            C = []
            if G:                                                            # ways that turn: a fifth number, degrees about the axis through the pivot; the slowest hoist speed at the farthest point (ASSUMED). `crank` = angle of the crank at each waypoint while the piece rides on its pin
                R = float(np.linalg.norm(E.hi[i].max(0)-E.lo[i].min(0)))/2; W = [q+[0.] for q in W]; C = [None]*len(W); hoist = SLOW_LIFT
                for g in G:
                    for k, (a, b) in enumerate(zip(g['way'][:-1], g['way'][1:])): W.append([round(W[-1][0]+(np.linalg.norm(np.array(b[:3])-a[:3])+np.radians(abs(b[3]-a[3]))*R)/hoist, 1), *b]); C.append(g['crank'][k+1] if g.get('crank') else C[-1])
                    for x, y, z, l in g.get('then', ()): W.append([round(W[-1][0]+l/hoist, 1), *np.round(np.array(W[-1][1:4])+np.array((x, y, z))*l, 1).tolist(), W[-1][4]]); C.append(C[-1])
            L.append(dict(m=round(w, 2), s=round(t, 1), w=W, **({'stays': 1} if m.get('stays') else {}), **({'axis': G[0]['axis'], 'pivot': G[0]['pivot'], **({'crank': C} if any(c is not None for c in C) else {})} if G else {}), **({'blocked': 1} if m.get('blocked') else {}))); t += W[-1][0]; n += 1
        out.append(dict(id=st['id'], seconds=round(t), moves=L))
    json.dump(dict(about=__doc__, frame='workshop', assumed=['share of slow lift', 'crane sideways', 'hand', 'screws', 'one move after another'], steps=out), open(a.out, 'w'), separators=(',', ':')); print(f'{n} moves in {len(out)} steps, {sum(s["seconds"] for s in out)/3600:.0f} hours one after another, {os.path.getsize(a.out)/1e6:.1f} MB')
if __name__ == '__main__': main()
