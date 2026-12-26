"""python page/app/notes/check.py: every note valid, short, sourced, tied to a real kind of the dense machine, and no two for one kind"""
import json, os, re, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, '../../../dense/out/'); N = [(f, n) for f in ('lower', 'upper') for n in json.load(open(f'{H}/{f}.json'))]; bad = []
ids = [n['id'] for _, n in N]; bad += [f'id twice: {i}' for i in set(ids) if ids.count(i) > 1]
for f, n in N:
    for k in ('first', 'does', 'why', 'made', 'fails', 'learned'):
        if len(str(n.get(k, '')).split()) > 45: bad.append(f"{n['id']}.{k}: over 45 words")
    for c in n.get('claims', []):
        if not c.get('text') or c.get('kind') not in ('published', 'calculated', 'assumed') or not c.get('source') or (c['kind'] == 'published' and not str(c.get('url', '')).startswith('http')): bad.append(f"{n['id']}: claim not complete: {str(c)[:90]}")
    bad += [f"{n['id']}: no such note: {s}" for s in n.get('see', []) if s not in ids]
for sub in sorted({n['sub'] for _, n in N}):
    p = f'{O}{sub}.npz'
    if not os.path.exists(p): print('not built, not checked:', sub); continue
    K = [m['name'] for m in json.loads(str(np.load(p)['meta']))]; S = [n for _, n in N if n['sub'] == sub]
    bad += [f"{sub}: {n['id']} meets no kind ({n['match']})" for n in S if not any(re.search(n['match'], k) for k in K)]
    for k in K:
        h = [n['id'] for n in S if re.search(n['match'], k)]
        if len(h) > 1: bad.append(f'{sub}.{k}: two notes: {h}')
print(len(N), 'notes;', len(bad), 'faults'); print('\n'.join(bad)); sys.exit(bool(bad))
