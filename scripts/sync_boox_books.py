#!/usr/bin/env python3
"""Mirror part of the books library onto the Boox over adb, keeping the folder
structure:  <source>/<sub>/…  ->  <dest>/<sub>/…  (default /sdcard/Books).

Only *clean* books are synced. Definition (Alex, 2026-12-24):
  toc     an embedded TOC (the /book-toc process)
  meta    a real title and author in the metadata (not empty, not "test",
          not ALL CAPS, no "(Author)" or trailing ";")
  text    PDF only: a text layer (OCR) on most pages
  labels  PDF only: page labels, so the reader's page numbers match the print
  name    file named "Title - Author.ext"
Documents of <= 30 pages (pamphlets, single chapters) don't need a TOC or labels.
Originals never sync: anything under an `Originals/` folder or named
`…-original.ext`. Per-book exemptions from a criterion (copybooks have nothing
to OCR, …) live in scripts/boox_clean_exempt.tsv:  <relpath>\\t<crit>,<crit>  # why

  scripts/sync_boox_books.py russian --audit       # what fails, no device needed
  scripts/sync_boox_books.py russian [--dry-run] [--delete]

A clean book is pushed when missing on the device or its size differs. With
--delete, device files under <dest>/<sub> that are not clean books in the
source are removed; nothing outside <dest>/<sub> is touched.
Needs USB debug mode on the Boox (Settings: a direct "USB debug mode" toggle).
"""
import argparse, os, re, shlex, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__)); import anki_utils as a; a.use_venv()
import fitz
fitz.TOOLS.mupdf_display_errors(False)          # EPUB font warnings, harmless

BOOK_EXT = ('.pdf', '.epub')
CRITERIA = ('toc', 'meta', 'text', 'labels', 'name')
EXEMPT_FILE = os.path.join(os.path.dirname(__file__), 'boox_clean_exempt.tsv')
JUNK = {'', 'test', 'untitled', 'unknown', 'none', 'title', 'author', 'anonymous'}


def exemptions():
    ex = {}
    if os.path.exists(EXEMPT_FILE):
        for line in open(EXEMPT_FILE, encoding='utf-8'):
            line = line.split('#', 1)[0].rstrip()
            if '\t' in line:
                rel, crits = line.split('\t', 1)
                ex[rel.strip()] = {c.strip() for c in crits.split(',') if c.strip()}
    return ex


def is_original(rel):
    return 'Originals' in rel.split(os.sep) or os.path.splitext(rel)[0].lower().endswith('-original')


def bad_meta(m):
    t, au = (m.get('title') or '').strip(), (m.get('author') or '').strip()
    why = []
    if t.lower() in JUNK:
        why.append('no title' if not t else f'junk title "{t}"')
    elif sum(c.isalpha() for c in t) > 4 and t.upper() == t:
        why.append('title in capitals')
    if au.lower() in JUNK:
        why.append('no author' if not au else f'junk author "{au}"')
    elif re.search(r'\(author\)|[;,]\s*$', au, re.I):
        why.append(f'messy author "{au}"')
    return why


def text_fraction(doc):
    n = len(doc)
    if n == 0:
        return 0.0
    idx = sorted({int(i * (n - 1) / 29) for i in range(30)}) if n > 30 else range(n)
    return sum(len(doc[i].get_text().strip()) > 50 for i in idx) / len(idx)


def label_agreement(doc):
    """Fraction of pages whose label equals a number printed at the page's top or
    bottom edge, over pages where such a number exists; None if too few."""
    seen = agree = 0
    for i in range(len(doc)):
        pg = doc[i]; h = pg.rect.height
        edge = ' '.join(b[4] for b in pg.get_text('blocks') if b[4].strip() and (b[1] < 0.12 * h or b[3] > 0.88 * h))
        nums = {t for t in re.findall(r'(?<![\d.,])(\d{1,4})(?![\d.,])', edge) if abs(int(t) - i) < 80}
        if not nums:
            continue
        seen += 1
        # OCR spaces digits out ("1 8 5") or glues them to the running head
        # ("32|ГЛАВА 1" -> "З21ГЛАВА1"), so look for the label in the squashed edge too
        lab = pg.get_label()
        squashed = re.sub(r'\s', '', edge).replace('З', '3').replace('О', '0').replace('s', '5')
        # two-up scans carry one label per spread, "42-43": either half may be the printed one
        parts = lab.split('-') if re.fullmatch(r'\d+-\d+', lab) else [lab]
        agree += any(p in nums or (p.isdigit() and p in squashed) for p in parts)
    return agree / seen if seen >= 10 else None


def check(path, rel, exempt=()):
    """List of failed criteria, e.g. ['meta: no author', 'labels']."""
    fails = []
    try:
        doc = fitz.open(path)
    except Exception as ex:
        return [f'unreadable ({ex.__class__.__name__})']
    if path.lower().endswith('.pdf') and not doc.is_pdf:
        return [f'not really a PDF ({doc.metadata.get("format") or "unknown format"})']
    if len(doc) <= 30:                              # a pamphlet or single chapter: no TOC / labels needed
        exempt = set(exempt) | {'toc', 'labels'}
    with doc:
        if 'toc' not in exempt and not doc.get_toc():
            fails.append('toc')
        if 'meta' not in exempt:
            fails += ['meta: ' + w for w in bad_meta(doc.metadata or {})]
        if path.lower().endswith('.pdf'):
            if 'text' not in exempt and text_fraction(doc) < 0.5:
                fails.append('text (no OCR layer)')
            if 'labels' not in exempt:
                if not doc.get_page_labels():
                    fails.append('labels')
                elif 'labels-check' not in exempt:      # labels verified by eye, detection fooled
                    ag = label_agreement(doc)
                    if ag is not None and ag < 0.8:
                        fails.append(f'labels ({ag:.0%} match the printed numbers)')
    if 'name' not in exempt and ' - ' not in os.path.splitext(os.path.basename(rel))[0]:
        fails.append('name (not "Title - Author")')
    return fails


def local_set(src_root, sub):
    """-> (clean {rel: size}, unclean [(rel, fails)], nonbook {dir: n})"""
    ex = exemptions()
    clean, unclean, nonbook = {}, [], {}
    for root, dirs, files in os.walk(os.path.join(src_root, sub)):
        dirs[:] = sorted(d for d in dirs if d != 'Originals')
        for f in sorted(files):
            if f.startswith('.'):
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, src_root)
            if is_original(rel):
                continue
            if not f.lower().endswith(BOOK_EXT):
                d = os.path.dirname(rel); nonbook[d] = nonbook.get(d, 0) + 1
                continue
            fails = check(p, rel, ex.get(rel, set()))
            if fails:
                unclean.append((rel, fails))
            else:
                clean[rel] = os.path.getsize(p)
    return clean, unclean, nonbook


def adb_shell(cmd):
    r = subprocess.run(['adb', 'shell', cmd], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def device_set(dest, sub):
    base = f'{dest}/{sub}'
    rc, out, _ = adb_shell(f"[ -d {shlex.quote(base)} ] && find {shlex.quote(base)} -type f -exec stat -c '%s|%n' {{}} +")
    have = {}
    for line in out.splitlines():
        if '|' in line:
            size, name = line.split('|', 1)
            have[os.path.relpath(name, dest)] = int(size)
    return have


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sub', help='folder under the books root, e.g. russian')
    ap.add_argument('--source', default=os.path.expanduser('~/Proton Drive/books'))
    ap.add_argument('--dest', default='/sdcard/Books')
    ap.add_argument('--audit', action='store_true', help='report what fails the definition; no device')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--delete', action='store_true', help='remove device files under dest/sub not clean in the source')
    a_ = ap.parse_args()
    sub = a_.sub.strip('/')

    clean, unclean, nonbook = local_set(a_.source, sub)
    for rel, fails in unclean:
        print(f'unclean {rel}: ' + '; '.join(fails))
    for d, n in nonbook.items():
        print(f'skip    {d}/  ({n} non-book files)')
    print(f'{len(clean)} clean, {len(unclean)} not clean yet')
    if a_.audit:
        return

    r = subprocess.run(['adb', 'get-state'], capture_output=True, text=True)
    if r.stdout.strip() != 'device':
        sys.exit('No Boox over adb: plug it in and turn on USB debug mode.')
    have = device_set(a_.dest, sub)
    push = [rel for rel, sz in clean.items() if have.get(rel) != sz]
    # /sdcard is case-insensitive: a case-only rename (spirit -> Spirit) leaves the old
    # spelling listed, and deleting it would delete the new file
    lower_clean = {r.lower() for r in clean}
    extra = sorted(r for r in set(have) - set(clean) if r.lower() not in lower_clean)
    for rel in push:
        print(f"{'update' if rel in have else 'new   '} {rel}  ({clean[rel] / 1048576:.1f} MB)")
    for rel in extra:
        print(f"{'delete' if a_.delete else 'extra '} {rel}" + ('' if a_.delete else '  (--delete removes)'))
    print(f'{len(clean) - len(push)} already current, {len(push)} to push, {len(extra)} on device but not clean/absent')
    if a_.dry_run:
        return

    for rel in push:
        r = subprocess.run(['adb', 'push', os.path.join(a_.source, rel), f'{a_.dest}/{rel}'],
                           capture_output=True, text=True)
        if r.returncode:
            sys.exit(f'push failed: {rel}\n{r.stderr}')
    if a_.delete:
        for rel in extra:
            adb_shell(f'rm {shlex.quote(a_.dest + "/" + rel)}')
        adb_shell(f'find {shlex.quote(a_.dest + "/" + sub)} -type d -empty -delete')
    after = device_set(a_.dest, sub)
    bad = [rel for rel, sz in clean.items() if after.get(rel) != sz]
    if bad:
        sys.exit('size mismatch after push: ' + ', '.join(bad))
    print('verified: every clean book is on the device at the right size')


if __name__ == '__main__':
    main()
