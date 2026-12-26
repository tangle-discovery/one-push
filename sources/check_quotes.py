"""Check every supporting quotation in sources/knowledge.json against the page it cites.
Usage: python -I sources/check_quotes.py <folder with the downloaded PDFs>   (the PDFs are the makers' and are not in this repository)
Compares letters and digits only, and drops f, i, l and j: some of these PDFs lose their ligatures when text is extracted.
An ellipsis (...) splits a quotation into parts that must all be on the page. Needs PyMuPDF."""
import json, re, sys, os
import pymupdf
here = os.path.dirname(os.path.abspath(__file__))
n = lambda s: re.sub(r'[^a-eghkm-z0-9]', '', s.lower().replace('\u00ad', ''))
bad = 0; docs = {}
for k in json.load(open(here+'/knowledge.json'))['items']:
    for s in [k['source']] + k.get('more_sources', []):
        f = s.get('local'); path = os.path.join(sys.argv[1], f)
        d = docs.setdefault(f, pymupdf.open(path)); pages = s['pdf_page'] if isinstance(s['pdf_page'], list) else [s['pdf_page']]
        t = n(''.join(d[p-1].get_text() for p in pages)) + n(''.join(d[p-1].get_text(sort=True) for p in pages))
        for part in s['words'].split('...'):
            if n(part) not in t: bad += 1; print('NOT FOUND', k['id'], f, pages, '|', part.strip()[:90])
print('quotations not found:', bad)
sys.exit(bad > 0)
