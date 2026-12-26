"""How stiff the frame is between the nuts of one pair of tie rods, from slices of the dense solids; writes tie.json.   . ~/shop/env.sh; python analysis/engine/tie.py
Upright stiffness only: every piece in one bay (half a pitch each side of plane 4) that runs through a slice carries its share. So the frame comes out at its stiffest; the report also gives half of it."""
import sys, os, json, math
import numpy as np
from stiffness import grid, H, ROOT, L, npz
def tris(sub, want, y0, y1):
    d = np.load(npz(sub)); m = [q['name'] for q in json.loads(str(d['meta']))]; o = []
    for p, T in zip(d['part'], d['T'].astype(float)):
        if m[p] not in want: continue
        v = d[f'v{p}'].astype(float)@T[:3, :3].T+T[:3, 3]
        if v[:, 1].max() > y0 and v[:, 1].min() < y1: f = d[f'f{p}']; o.append((v/1e3)[f[:, ::-1] if np.linalg.det(T[:3, :3]) < 0 else f])
    return o
if __name__ == '__main__':
    y = L.PLANES[4]; a, b = y-840, y+840; F = tris('frame', ('column_leg_plate', 'column_web_panel', 'column_edge_flange', 'column_edge_flange_fuel_side', 'wall_panel', 'wall_panel_fuel_side', 'tie_rod_tube'), a, b); B = tris('block', ('cylinder_block',), a, b); G = tris('bedplate', ('bearing_girder', 'cross_girder_plate', 'inner_wall_1680_fuel', 'inner_wall_1680_exhaust'), a, b)
    z0, z1 = L.TIE_Z[0]/1e3, L.TIE_Z[1]/1e3; h = .05; c = 0.; out = {}
    for n, t, lo, hi, E in (('bedplate', G, z0, .424, 206e9), ('columns', F, .424, 4.77, 206e9), ('cylinder block', B, 4.77, 7.02, 110e9)):
        k = max(1, round((hi-lo)/h)); hz = (hi-lo)/k; D = grid(t, (-1.3, a/1e3, lo), (1.3, b/1e3, hi), hz); S = D.sum((0, 1))*hz*hz; S = S[S > .02]; q = float((hi-lo)*np.mean(1/S)/E); c += q; out[n] = dict(area_m2=[round(float(S.min()), 3), round(float(S.mean()), 3)], compliance=q)
    At = math.pi*(L.TIE_D/2e3)**2; kt = 2*206e9*At/(z1-z0); out.update(rods_N_per_m=kt, frame_N_per_m=1/c, share=kt/(kt+1/c), share_soft=kt/(kt+.5/c)); P = tris('bedplate', ('thrust_pad_white_metal',), 0, 1e6); out['thrust_pads'] = dict(n=len(P), area_m2=float(np.mean([abs(np.einsum('i,i->', np.maximum(0, (n := np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]))[:, 1]), np.ones(len(q)))/2) for q in P])))
    json.dump(out, open(H+'/tie.json', 'w'), indent=1); print(json.dumps(out, indent=1))
