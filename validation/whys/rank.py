"""What does a visitor see first? Share of the opening picture taken by each kind of part (wide screen and phone), summed over the kinds of one note.
The same camera and the same drawing routine as page/app/pack.py (front.py). Writes nothing, prints the list.   python validation/whys/rank.py"""
import sys, os, json, re, collections, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); sys.path[:0] = [R+'/dense', R+'/page/app']
from layout import SUBS
import real
from front import front
V, F, K, T, N = [], [], [], [], []
for s in SUBS+['hall']:
    d = real.load(s, f'{R}/dense/out'); meta = json.loads(str(d['meta'])); b = len(N)
    for i, m in enumerate(meta): V.append(d[f'v{i}'].astype(np.float32)); F.append(d[f'f{i}'].astype(np.uint32)); N.append((s, m['name']))
    K.append(d['part'].astype(int)+b); T.append(d['T'].astype(float))
K = np.concatenate(K); T = np.concatenate(T); share = np.zeros((2, len(N)))
for j, (w, h) in enumerate(((1440, 900), (390, 844))):
    ids = front(V, F, K, T, (-3600, 27250, 12600), (400, 16250, 8900), w//4, h//4, 37.); share[j] = np.bincount(K[ids[ids >= 0]], minlength=len(N))/ids.size
notes = [n for f in ('lower', 'upper') for n in json.load(open(f'{R}/page/app/notes/{f}.json'))]; S = collections.defaultdict(lambda: np.zeros(2))
for i, (s, k) in enumerate(N): S[next((n['id'] for n in notes if n['sub'] == s and re.search(n['match'], k)), f'({s}) no note: {k}')] += share[:, i]
for k, v in sorted(S.items(), key=lambda x: -x[1].max())[:60]: print(f'{100*v[0]:5.1f} % wide {100*v[1]:5.1f} % phone  {k}')
