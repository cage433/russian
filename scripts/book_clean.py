#!/usr/bin/env python3
"""Apply scripts/book_clean_plan.tsv to the books library (Proton = source of truth):
set title/author metadata, add page labels where the printed page numbers give a
consistent offset, and rename to "Title - Author.ext".

  scripts/book_clean.py [--apply] [--only <substring>]

Dry run by default: prints what it would do, including each label plan.
PDF changes are written with saveIncr (pages untouched); EPUB metadata by
editing dc:title / dc:creator in the OPF inside the zip. After writing, the page
count and TOC length must be unchanged. Exempt criteria in
scripts/boox_clean_exempt.tsv are honoured (no labels where 'labels' is exempt),
and exemption keys follow a rename.
"""
import argparse, collections, os, re, shutil, sys, tempfile, unicodedata, zipfile
sys.path.insert(0, os.path.dirname(__file__)); import anki_utils as a; a.use_venv()
import fitz
fitz.TOOLS.mupdf_display_errors(False)

HERE = os.path.dirname(__file__)
PLAN = os.path.join(HERE, 'book_clean_plan.tsv')
EXEMPT = os.path.join(HERE, 'boox_clean_exempt.tsv')
SRC = os.path.expanduser('~/Proton Drive/books')


def nfc(s):
    return unicodedata.normalize('NFC', s)      # macOS stores names decomposed (й = и + ̆)


def load_plan():
    rows = []
    for line in open(PLAN, encoding='utf-8'):
        if line.startswith('#') or not line.strip():
            continue
        old, new, title, author = (line.rstrip('\n').split('\t') + ['', '', ''])[:4]
        rows.append((old, new, title, author))
    return rows


def load_exempt():
    ex = {}
    for line in open(EXEMPT, encoding='utf-8'):
        body = line.split('#', 1)[0].rstrip()
        if '\t' in body:
            rel, crits = body.split('\t', 1)
            ex[rel] = {c.strip() for c in crits.split(',')}
    return ex


# ---------- page labels from printed page numbers ----------
def detected(doc):
    out = {}
    for i in range(len(doc)):
        pg = doc[i]; h = pg.rect.height
        for b in pg.get_text('blocks'):
            if not b[4].strip() or not (b[1] < 0.12 * h or b[3] > 0.88 * h):
                continue
            for tok in re.findall(r'(?<![\d.,])(\d{1,4})(?![\d.,])', b[4]):
                n = int(tok)
                if 0 < n <= len(doc) + 50 and abs(i - n) < 80:
                    out.setdefault(i, set()).add(i - n)          # offset candidates
    return out


def label_plan(doc):
    """-> (segments [(startpage, style, firstnum)], hit fraction) or (None, 0).

    Only 'major' offsets count (>= max(8, 5% of pages) pages carry them), so
    stray numbers in tables, footnotes and indexes can't start a segment. A
    switch to another major offset (plates shift the numbering) needs 3 of the
    next 6 numbered pages to agree. (Tried 2026-12-24: following every drift
    with "two consecutive pages agree" made bogus segments in ~30 books from
    footnote numbers; a book whose numbering drifts in small steps — The
    Serpent Power, plates throughout — ends up up to 2 pages out at the back.)"""
    det = detected(doc)
    if not det:
        return None, 0.0
    count = collections.Counter(o for c in det.values() for o in c)
    major = {o for o, c in count.items() if c >= max(8, 0.05 * len(doc))}
    det = {i: c & major for i, c in det.items() if c & major}
    if not det:
        return None, 0.0
    idx = sorted(det)
    segs, cur, hits = [], None, 0
    for k, i in enumerate(idx):
        if cur in det[i]:
            hits += 1
            continue
        ahead = idx[k:k + 6]
        for off in sorted(det[i], key=lambda o: -count[o]):
            if sum(off in det[j] for j in ahead) >= min(3, len(ahead)):
                start = max(0, off + 1) if not segs else max(i, off + 1)
                if segs and segs[-1][0] >= start:
                    segs.pop()
                segs.append((start, 'D', start - off))
                cur = off; hits += 1
                break
    if not segs:
        return None, 0.0
    plan = ([(0, 'r', 1)] if segs[0][0] > 0 else []) + segs
    return plan, hits / len(doc)


# ---------- writers ----------
def set_pdf(path, title, author, labels):
    doc = fitz.open(path)
    n, toc = len(doc), len(doc.get_toc())
    m = dict(doc.metadata or {})
    m['title'], m['author'] = title, author
    keep = {k: v for k, v in m.items() if k in
            ('title', 'author', 'subject', 'keywords', 'creator', 'producer', 'creationDate', 'modDate')}
    try:
        doc.set_metadata(keep)
    except Exception:                  # corrupt Info dict (Magee): drop it, write a fresh one
        doc.xref_set_key(-1, 'Info', 'null')
        doc.set_metadata({'title': title, 'author': author})
    if labels:
        doc.set_page_labels([{'startpage': s, 'style': st, 'firstpagenum': f, 'prefix': ''} for s, st, f in labels])
    if doc.can_save_incrementally():
        doc.saveIncr()
    else:
        tmp = path + '.tmp'
        doc.save(tmp, garbage=0, deflate=True); doc.close(); os.replace(tmp, path)
        doc = None
    if doc:
        doc.close()
    chk = fitz.open(path)
    assert len(chk) == n and len(chk.get_toc()) == toc, f'page/TOC count changed: {path}'
    assert (chk.metadata or {}).get('title') == title


def xml_escape(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def set_epub(path, title, author):
    with zipfile.ZipFile(path) as z:
        cont = z.read('META-INF/container.xml').decode()
        opf = re.search(r'full-path="([^"]+)"', cont).group(1)
        items = [(i, z.read(i.filename)) for i in z.infolist()]
    out = []
    for info, data in items:
        if info.filename == opf:
            x = data.decode('utf-8')
            x, nt = re.subn(r'(<dc:title[^>]*>).*?(</dc:title>)', lambda m: m.group(1) + xml_escape(title) + m.group(2), x, count=1, flags=re.S)
            # one creator: replace the first, drop any others
            parts = re.split(r'(<dc:creator[^>]*>.*?</dc:creator>\s*)', x, flags=re.S)
            seen, y = False, []
            for p in parts:
                if p.startswith('<dc:creator'):
                    if not seen:
                        y.append(re.sub(r'(<dc:creator[^>]*>).*?(</dc:creator>)', lambda m: m.group(1) + xml_escape(author) + m.group(2), p, flags=re.S))
                        seen = True
                else:
                    y.append(p)
            x = ''.join(y)
            if not seen:
                x = x.replace('</dc:title>', '</dc:title>\n    <dc:creator>' + xml_escape(author) + '</dc:creator>', 1)
            assert nt == 1, f'no dc:title in {path}'
            data = x.encode('utf-8')
        out.append((info, data))
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w') as z:
        for info, data in out:                     # mimetype stays first and stored
            z.writestr(info, data, compress_type=zipfile.ZIP_STORED if info.filename == 'mimetype' else zipfile.ZIP_DEFLATED)
    os.replace(tmp, path)
    m = fitz.open(path).metadata
    assert m.get('title') == title, (path, m)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--only', default='')
    a_ = ap.parse_args()
    ex = load_exempt()
    renames = {}
    for old, new, title, author in load_plan():
        if a_.only and a_.only not in old:
            continue
        p = os.path.join(SRC, old)
        newrel = os.path.join(os.path.dirname(old), new) if new else old
        if not os.path.exists(p) or (new and new != os.path.basename(old)
                                     and nfc(os.path.basename(old)) not in map(nfc, os.listdir(os.path.dirname(p)))):
            if new and os.path.exists(os.path.join(SRC, newrel)):
                renames[old] = newrel              # done on an earlier run
                continue
            print(f'MISSING {old}'); continue
        crit = ex.get(old, set())
        labels = None
        if p.lower().endswith('.pdf'):
            doc = fitz.open(p)
            have = bool(doc.get_page_labels())
            if 'labels' not in crit and not have:
                labels, frac = label_plan(doc)
                if labels and frac < 0.3:
                    print(f'  labels skipped ({frac:.0%} of pages matched): {old}'); labels = None
            doc.close()
        desc = f'{old}\n    title={title!r} author={author!r}'
        if labels:
            desc += f'\n    labels={labels}'
        if new and new != os.path.basename(old):
            desc += f'\n    rename -> {new}'
        print(desc)
        if not a_.apply:
            continue
        try:
            if p.lower().endswith('.pdf'):
                set_pdf(p, title, author, labels)
            else:
                set_epub(p, title, author)
        except Exception as err:                     # broken file: report, leave it alone
            print(f'BROKEN {old}: {err.__class__.__name__}: {err}'); continue
        if new and new != os.path.basename(old):
            q = os.path.join(os.path.dirname(p), new)
            if os.path.exists(q) and not os.path.samefile(p, q):
                sys.exit(f'target exists: {q}')
            if os.path.exists(q):                  # case-only rename on a case-insensitive FS
                os.rename(p, p + '.renaming'); p = p + '.renaming'
            os.rename(p, q)
            renames[old] = os.path.join(os.path.dirname(old), new)
    if a_.apply and renames:                       # keep exemption keys pointing at the files
        lines = open(EXEMPT, encoding='utf-8').read().splitlines(True)
        with open(EXEMPT, 'w', encoding='utf-8') as f:
            for line in lines:
                rel = line.split('\t', 1)[0]
                f.write(line.replace(rel, renames[rel], 1) if rel in renames else line)
        print(f'{len(renames)} renamed')


if __name__ == '__main__':
    main()
