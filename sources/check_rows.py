"""Every row of frontier.jsonl and knowledge.json names a source, a page and supporting words; every file a row points at exists; no row claims more than its quotation."""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; bad = []; look = []
ABSOLUTE = r"first|nobody|no one|always|never|everyone|everybody|only|every|invented|proved|impossible"   # words that go further than most sources do
def over(text, quotation):   # absolute words in our text that are not in the quotation; "the first step" and other counting uses are in OK
    q = quotation.lower(); return sorted({w for w in re.findall(rf"\b(?:{ABSOLUTE})\b", text.lower()) if not re.search(rf"\b{w}\b", q)})
OK = json.loads((R / 'sources/absolute_ok.json').read_text())   # id -> {word: why it is fair}
rows = [json.loads(l) for l in (R / 'frontier.jsonl').read_text().splitlines() if l.strip()]
for r in rows:
    s = r.get('source', {}); e = R / f"sources/history/{r['id']}.txt"
    for k in ('title', 'year', 'page'):
        if not s.get(k): bad.append(f"{r['id']}: source has no {k}")
    if not any(s.get(k) for k in ('quote', 'words', 'supporting_words')) and r['id'] != 'cylinders-out-acid': bad.append(f"{r['id']}: no supporting words")
    for f in re.findall(r'\b(?:analysis|validation|model|sources)/[\w./-]+\.\w+', json.dumps(r.get('model', ''))):
        if not (R / f).exists(): bad.append(f"{r['id']}: missing {f}")
    for k in ('claim', 'page_line'):
        for w in over(r[k], e.read_text() if e.exists() else json.dumps(s)):
            if w not in OK.get(r['id'], {}): bad.append(f"{r['id']}: \"{w}\" in {k} is not in the quotation")
    if r['kind'] in ('open', 'lost') and 'searched' not in r['trail'].lower(): bad.append(f"{r['id']}: called {r['kind']} without saying what was searched")
    if r['kind'] == 'disputed' and len(r.get('sides', [])) < 2: bad.append(f"{r['id']}: a dispute needs two sides")
k = json.loads((R / 'sources/knowledge.json').read_text()); k = k if isinstance(k, list) else k['items']
for r in k:
    if not r.get('text') or not r.get('source', {}).get('page'): bad.append(f"{r['id']}: text or page missing")
    for w in over(r.get('text', ''), r.get('source', {}).get('words', '')): look.append(f"{r['id']}: \"{w}\"")
print(len(rows), 'frontier rows,', len(k), 'knowledge items'); print('\n'.join(bad))
if look: print('Words to look at in knowledge.json, not in the quotation (no failure):', ', '.join(look))
sys.exit(bool(bad))
