"""Draws twenty rows by lot from those called plain mechanics, to be tried harder.   python validation/whys/lot.py [seed]
First lot: seed 19011896, before the second reading. Second lot: seed 25122026, after it. Third lot: seed 1250, after the third reading."""
import json, glob, os, random, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 19011896
P = [(os.path.basename(g)[:-5], i, r) for g in sorted(glob.glob(R + '/dense/know/*.json')) if 'gallery' not in g for d in [json.load(open(g))] if isinstance(d, list) for i, r in enumerate(d) if str(r.get('why_kind', '')).startswith('plain')]
print(len(P), 'rows, seed', SEED)
for g, i, r in random.Random(SEED).sample(P, 20): print(f'{g} {i} | {r["name"]} | {r["kinds"]}\n   D {r["does"]}\n   W {r["without"]}\n   MADE {r["made"]}\n   FROM {r["size"]["from"]}\n   REF {r["why_ref"]}')
