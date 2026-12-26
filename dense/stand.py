"""The stand on which the piston of cylinder 9 is shown (close_piston), standing on the upper starboard flat of the room, and the piston itself, half cut away, lifted onto it.
   python dense/stand.py   -> out_cut/close_piston/{piston,stand}.npz   Scenery as the room: not part of the engine."""
import subprocess, sys; from kit import *; from layout import *
D = os.path.dirname(os.path.abspath(__file__)); C = 9; F2 = 7900; AT = (10250, 9200, F2+760-6867); d = np.load(D+'/out/piston.npz'); m = json.loads(str(d['meta'])); part, T = d['part'], d['T'].astype(float); os.makedirs(D+'/out_cut/p9', exist_ok=True); os.makedirs(D+'/out_cut/close_piston', exist_ok=True)
z = np.array([(T[i]@np.r_[(d[f'v{p}'].min(0)+d[f'v{p}'].max(0))/2, 1])[2] if d['cyl'][i] == C else 0 for i, p in enumerate(part)]); nm = np.array([q['name'] for q in m])[part]
k = (d['cyl'] == C) & ((z > 6860) | np.isin(nm, ['piston_rod', 'oil_tube'])); use = np.unique(part[k]); new = {int(i): j for j, i in enumerate(use)}
np.savez(D+'/out_cut/p9/piston.npz', meta=json.dumps([m[i] for i in use]), part=np.array([new[int(i)] for i in part[k]]), T=T[k].astype(np.float32), cyl=d['cyl'][k], **{f'v{new[int(i)]}': d[f'v{i}'] for i in use}, **{f'f{new[int(i)]}': d[f'f{i}'] for i in use}, **{f'm{new[int(i)]}': d[f'm{i}'] for i in use if f'm{i}' in d})
print(subprocess.run([sys.executable, D+'/section.py', 'close_piston', '--away', 'x<0', '--subs', 'piston', '--folder', D+'/out_cut/p9', '--cut', 'piston_rod', '--split'], capture_output=True, text=True).stdout[-300:])
p = D+'/out_cut/close_piston/piston.npz'; q = dict(np.load(p)); W = q['T'].copy(); W[:, 0, 3] += AT[0]; W[:, 1, 3] += AT[1]-CYL[C-1]; W[:, 2, 3] += AT[2]; q['T'] = W; np.savez(p, **q)
s = Sub('stand'); K = s.kind; x, y = AT[:2]; b = [(-520, -520), (520, -520), (520, 520), (-520, 520)]
s.put(K('stand_top', lambda: cut(box(1160, 1160, 30, (0, 0, -15), 4), cyl(430, 90, (0, 0, -60)), box(700, 430, 90, (-350, 0, -15))), 'paint_yellow'), at=(x, y, F2+760)); s.put(K('stand_felt', lambda: cut(cyl(1000, 6), cyl(700, 20, (0, 0, -5)), box(700, 1200, 30, (-350, 0, 0))), 'rubber'), at=(x, y, F2+760))
for a, c in b: s.put(K('stand_leg', lambda: union(box(100, 100, 700, (0, 0, 365), 4), box(220, 220, 16, (0, 0, 8), 2)), 'paint_yellow'), at=(x+a, y+c, F2)); s.bolted(20, [mat((x+a+u*80, y+c+v*80, F2+16)) for u in (-1, 1) for v in (-1, 1)])
for r in (0, 90): [s.put(K('stand_rail', lambda: box(940, 80, 80, (0, 520, 0), 3), 'paint_yellow'), at=(x, y, F2+h), rot=(0, 0, r+q)) for q in (0, 180) for h in (230, 690)]
s.label((x-581, y+300, F2+690), (-1, 0, 0), 220, 70)
s.save(); os.replace(D+'/out/stand.npz', D+'/out_cut/close_piston/stand.npz'); [os.remove(f) for f in (D+'/out/stand.ports.json',) if os.path.exists(f)]
h = np.load(D+'/out/hall.npz'); hm = json.loads(str(h['meta'])); print('in the way:', {hm[i]['name'] for i, t in zip(h['part'], h['T']) if 7600 < t[0, 3] < 12000 and 7600 < t[1, 3] < 10900 and F2+20 < t[2, 3] < 10400})
