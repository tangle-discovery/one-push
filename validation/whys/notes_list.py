"""Adds the reasons of the notes and of the rows to whys.json, read from the files themselves.   python validation/whys/notes_list.py   (then readme.py)
"was" is the sentence before the reasons were tried (commit WAS), "now" what stands there today."""
import json, os, subprocess, glob, collections
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); WAS = '5127aea'; p = R + '/validation/whys/whys.json'; D = json.load(open(p))
old = lambda f: json.loads(subprocess.check_output(['git', '-C', R, 'show', f'{WAS}:{f}']))
WRONG = {'crosshead_pin': 'stops where the load is small', 'cladding': 'the coat hardly helps the turbocharger', 'bellows_blanket': 'the coat hardly helps the turbocharger', 'crank_gear': 'a sister engine has the wheel in one piece'}
out = []
for f in ('upper', 'lower'):
    f = f'page/app/notes/{f}.json'; a = {n['id']: n for n in old(f)}
    for n in json.load(open(f'{R}/{f}')):
        o = a.get(n['id'], {}); ch = [k for k in ('first', 'does', 'why', 'made', 'fails', 'learned') if o.get(k) != n.get(k)]
        k = n['why_kind']; v = 'WRONG CAUSE' if n['id'] in WRONG else 'NOT TESTED' if k.startswith('written') else 'ONLY PARTLY' if 'why' in ch else 'TRUE' if not k.startswith('plain') else 'PLAIN'
        out.append(dict(where=f'{f}, {n["id"]}', verdict=v, test=k, ref=n['why_ref'], **({'what_was_wrong': WRONG[n['id']]} if n['id'] in WRONG else {}), was={x: o.get(x) for x in ch} or ({'why': n['why']} if n.get('why') else {}), now={x: n.get(x) for x in ch}))
D['notes'] = out
rows = collections.Counter(); changed = []
for g in sorted(glob.glob(R + '/dense/know/*.json')):
    f = os.path.relpath(g, R); new = json.load(open(g))
    if not isinstance(new, list): continue
    try: a = old(f)
    except subprocess.CalledProcessError: continue
    a = {tuple(r['kinds']): r for r in a}
    for r in new:
        rows[r.get('why_kind', 'open')] += 1; o = a.get(tuple(r['kinds']), {}); ch = [k for k in ('does', 'without', 'made') if o and o.get(k) != r.get(k)]
        if ch: changed.append(dict(where=f'{f}, {r["name"]}', test=r.get('why_kind'), ref=r.get('why_ref'), was={x: o[x] for x in ch}, now={x: r.get(x) for x in ch}))
D['rows'] = dict(count=dict(rows), changed=changed)
json.dump(D, open(p, 'w'), ensure_ascii=False, indent=1); open(p, 'a').write('\n')
print(collections.Counter(x['verdict'] for x in out), dict(rows), len(changed))
