"""Numbers written into the rows of dense/know beside how often the pieces stand in the solids.   . ~/shop/env.sh; python validation/whys/count.py
Reading aid: which piece a number means has to be judged by eye."""
import json, os, re, glob, fnmatch, collections, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W = r'\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|sixteen|seventeen|eighteen|twenty(?:-\w+)?|twenty|thirty(?:-\w+)?|\d+)\b [a-z-]+(?: [a-z-]+)?'
for g in sorted(glob.glob(R + '/dense/know/*.json')):
    s = os.path.basename(g)[:-5]; d = json.load(open(g))
    if not isinstance(d, list): continue
    z = np.load(f'{R}/dense/out/{s}.npz'); M = [q['name'] for q in json.loads(str(z['meta']))]; c = collections.Counter(z['part'].tolist())
    for i, r in enumerate(d):
        t = r['does'] + ' ' + r['without']; n = [m[0] for m in re.finditer(W, t, re.I) if not re.search(r'\d+ (mm|cm|m|bar|degrees|tonnes|litres|kg|kilo|cubic|kN|kilowatt|metres)', m[0])]
        if n: print(f'{s} {i} {r["name"]} :: {n} :: ' + ', '.join(f'{M[k]} {v}' for k, v in sorted(c.items(), key=lambda x: -x[1]) if any(fnmatch.fnmatch(M[k], p) for p in r['kinds']))[:260])
