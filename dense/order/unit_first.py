"""Has the unit come through the same words (make, prove, home) to its last line, on the solids of now? Leaves with 1 and says why when not. far.sh asks it before the whole engine, a run of hours, is sent."""
import glob, hashlib, json, os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); f = 'dense/order/proof-unit.json'
if not os.path.exists(f): sys.exit('no dense/order/proof-unit.json: the unit has not come through yet')
s = json.load(open(f))['summary']; now = {os.path.basename(q)[:-4]: hashlib.sha256(open(q, 'rb').read()).hexdigest() for q in glob.glob('dense/out/*.npz')}
old = [q for q, h in s['solids'].items() if not now.get(q, '').startswith(h)]
if old or s['part'] or s['not_judged_yet'] or not s['moves']: sys.exit(f"the last proof of the unit does not count: solids changed since: {', '.join(old) or 'none'}; a part only: {bool(s['part'])}; steps not judged: {len(s['not_judged_yet'])}")
