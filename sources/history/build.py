"""rows.json -> ../../frontier.jsonl, in order of time. Refuses a row whose supporting words are not in its saved excerpt.
Run: python sources/history/build.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); rows = json.load(open(H + '/rows.json'))
norm = lambda s: re.sub(r'[\W_]+', '', s.lower())
kinds = {'craft', 'settled', 'disputed', 'lost', 'open'}; places = set('crown rings liner cover exhaust_valve injector rod stuffing_box crosshead conrod crankshaft main_bearing bedplate column tie_rod scavenge turbocharger common_rail shaft whole'.split())
need = 'id kind claim who when how physics model source place moment page_line'.split(); bad = 0
for r in rows:
    e = [k for k in need if not r.get(k)]
    if r['kind'] not in kinds or r['place'] not in places: e.append('kind/place')
    if len(r['page_line'].split()) > 45: e.append('page_line %d words' % len(r['page_line'].split()))
    if r['kind'] == 'disputed' and not r.get('sides'): e.append('sides')
    f = H + '/' + r['id'] + '.txt'; t = norm(open(f).read()) if os.path.exists(f) else e.append('no excerpt') or ''
    for s in [r['source']] + r.get('second_source', []):
        for w in s['words'].split(' ... '):
            if norm(w) not in t: e.append('words not in excerpt: ' + w[:60])
    if e: bad += 1; print(r['id'], e)
if bad: raise SystemExit('%d rows refused, nothing written' % bad)
rows.sort(key=lambda r: r['when'])
open(H + '/../../frontier.jsonl', 'w').write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)); print(len(rows), 'rows')
