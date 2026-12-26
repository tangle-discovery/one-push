"""Does every kind of part say what it does, what goes wrong without it, how it is made and where its size comes from?   python dense/know/check.py [NAMES]
Fails on a kind without a row, a kind with two, a row that matches nothing, an empty or copied field, a size without its origin."""
import sys, os, json, fnmatch, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..'); from layout import SUBS
def kinds(s): return [q['name'] for q in json.loads(str(np.load(f'{H}/../out/{s}.npz')['meta']))]
def check(s, seen):
    f = f'{H}/{s}.json'; bad = []
    if not os.path.exists(f): return [f'{s}: no file']
    R = json.load(open(f)); n = collections.defaultdict(list); K = kinds(s)
    for i, r in enumerate(R):
        t = r.get('name', f'row {i}')
        for q in ('kinds', 'name', 'does', 'without', 'made', 'size', 'ours'):
            if q not in r or r[q] in ('', [], None): bad.append(f'{s}: {t}: no {q}')
        for q, least in (('does', 25), ('without', 25), ('made', 40)):
            x = str(r.get(q, '')); 
            if len(x) < least: bad.append(f'{s}: {t}: {q} says too little')
            if x in seen: bad.append(f'{s}: {t}: {q} is a copy of {seen[x]}')
            seen[x] = f'{s}/{t}'
        z = r.get('size') or {}
        if z.get('how') not in ('published', 'measured', 'computed', 'assumed') or len(str(z.get('from', ''))) < 12: bad.append(f'{s}: {t}: where does the size come from?')
        hit = [k for k in K if any(fnmatch.fnmatchcase(k, g) for g in r.get('kinds', []))]
        if not hit: bad.append(f'{s}: {t}: matches no kind')
        for k in hit: n[k].append(t)
    return bad+[f'{s}: `{k}` has no row' for k in K if not n[k]]+[f'{s}: `{k}` has {len(v)} rows: {v}' for k, v in n.items() if len(v) > 1]
if __name__ == '__main__':
    seen = {}; bad = []
    for s in sys.argv[1:] or SUBS: b = check(s, seen); print(f'{s}: {"complete" if not b else str(len(b))+" open"}'); bad += b
    print('\n'.join(bad[:80])); print(f'{len(bad)} open in all'); sys.exit(bool(bad))
