#!/usr/bin/env python3
"""Draft book_clean_plan.tsv rows for a library folder.

  scripts/gen_plan.py <folder> > rows.tsv

For every PDF/EPUB that is not already planned and whose name or metadata needs work:
  - author from "Title (Author)" or "Title - Author" in the file name, else the metadata;
  - title from good metadata, else the file name;
  - new name "Title - Surname[, Surname…].ext".
Rows needing a human (no author anywhere, junk title) start with "#CHECK" and are not applied
until edited. Title case is left as found.
"""
import os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(__file__)); import anki_utils as a; a.use_venv()
import fitz
fitz.TOOLS.mupdf_display_errors(False)
import sync_boox_books as sb

SRC = os.path.expanduser('~/Proton Drive/books/')
PLAN = os.path.join(os.path.dirname(__file__), 'book_clean_plan.tsv')
N = lambda s: unicodedata.normalize('NFC', s)


def clean_author(a):
    a = re.sub(r'\(author\)|\(ed(itor)?s?\.?\)|\d{4}-(\d{4})?', '', a, flags=re.I).strip().rstrip(';,').strip()
    parts = [p.strip() for p in re.split(r';|&| and ', a) if p.strip()]
    out = []
    for p in parts:
        m = re.match(r'^([^,]+),\s*([^,]+)$', p)          # "Smith, Murray" -> "Murray Smith"
        out.append(f'{m.group(2).strip()} {m.group(1).strip()}' if m else p)
    return ', '.join(dict.fromkeys(out))


def surnames(a):
    return ', '.join(n.split()[-1] for n in [x.strip() for x in a.split(',') if x.strip()][:3])


def good_title(t):
    return t and t.lower() not in sb.JUNK and not re.search(r'\.(pdf|epub|indd|docx?)$|^\d{6,}|untitled|microsoft word', t, re.I) \
        and not (t.upper() == t and sum(c.isalpha() for c in t) > 4)


def main():
    folder = sys.argv[1].strip('/')
    planned = {N(l.split('\t')[0].lstrip('#CHECK')) for l in open(PLAN, encoding='utf-8') if not l.startswith('# ')}
    for root, dirs, files in sorted(os.walk(SRC + folder)):
        dirs.sort()
        for f in sorted(files):
            if not f.lower().endswith(('.pdf', '.epub')):
                continue
            rel = N(os.path.relpath(os.path.join(root, f), SRC))
            if rel in planned or sb.is_original(rel):
                continue
            stem, ext = os.path.splitext(N(f))
            stem = stem.strip()
            try:
                m = fitz.open(os.path.join(root, f)).metadata or {}
            except Exception:
                print(f'#CHECK{rel}\t\t\t\t# unreadable'); continue
            mt, ma = (m.get('title') or '').strip(), (m.get('author') or '').strip()
            pm = re.match(r'^(.*?)\s*\(([^()]+)\)\s*$', stem)
            if pm:
                ftitle, fauth = pm.group(1).strip(), pm.group(2).strip()
            elif ' - ' in stem:
                ftitle, fauth = stem.rsplit(' - ', 1)
                if re.fullmatch(r'[\dIVXivx.\s]+', fauth):        # "Works - 09": a number, not an author
                    ftitle, fauth = stem, ''
            else:
                ftitle, fauth = stem, ''
            author = clean_author(ma) if ma.lower() not in sb.JUNK else ''
            if not author and fauth:
                author = fauth
            title = mt if good_title(mt) else ftitle
            if not fauth and author:
                fauth = surnames(author)
            new = f'{ftitle} - {fauth}{ext}' if fauth else ''
            if new == N(f):
                new = ''
            needs = bool(new) or not good_title(mt) or ma.lower() in sb.JUNK or clean_author(ma) != ma
            if not needs:
                continue
            flag = '' if (fauth and author and title) else '#CHECK'
            print(f'{flag}{rel}\t{new}\t{title}\t{author}')


if __name__ == '__main__':
    main()
