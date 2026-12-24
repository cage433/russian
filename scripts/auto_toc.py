#!/usr/bin/env python3
"""Build a bookmark TOC for a PDF from its printed contents page, unattended.

  scripts/auto_toc.py <relpath under ~/Proton Drive/books> [...] [--apply]

1. Find the contents page(s) in the first 30 pages ("Contents" / "Table of Contents" /
   "Оглавление" / "Содержание") and parse "title …… 123" entries (the number may sit on its
   own line; titles may wrap over several lines).
2. Map each printed page number to a PDF page: the book's page labels if it has them, else
   the dominant printed-number offset (book_clean.label_plan).
3. Verify: an entry counts as found if the first significant words of its title appear on the
   target page (or within 2 pages, which then becomes its page).
4. Accept only if >= 60% of >= 4 entries verify; levels: Part/Book entries level 1 with the
   rest under them, otherwise flat; front matter (Preface, Foreword, Acknowledgements, List
   of …, Note on …) grouped under "Front Matter" as /book-toc does; a bare Introduction
   stays a chapter.
Dry run by default (prints verdict and the TOC); --apply writes it with saveIncr and checks
the page count is unchanged.
"""
import os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(__file__)); import anki_utils as a; a.use_venv()
import fitz
fitz.TOOLS.mupdf_display_errors(False)
import book_clean as bc

TOLERANT = '--tolerant' in sys.argv
CONTENTS = re.compile(r'^\s*(table of\s+)?contents\s*$|^\s*(оглавление|содержание)\s*$', re.I)
ROMAN = re.compile(r'^[ivxlcdm]+$', re.I)
FRONT = re.compile(r'^(preface|foreword|acknowledg|list of|note on|notes on|abbreviations|'
                   r'translator|editor|series|dedication|epigraph|chronology|maps?\b|'
                   r'introduction to the|introduction by|general introduction)', re.I)
PART = re.compile(r'^(part|book|section)\s+([ivxlc\d]+|one|two|three|four|five|six|seven|eight|nine|ten)\b', re.I)


def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', ' ', s)).strip().lower()


def contents_pages(doc):
    for i in range(min(30, len(doc))):
        lines = [l for l in doc[i].get_text().splitlines() if l.strip()]
        if any(CONTENTS.match(l) or CONTENTS.match(l.replace(' ', '')) or
               (len(l.strip()) <= 25 and re.match(r'(?i)\s*(table of\s+)?c\s*o\s*n\s*t\s*e\s*n\s*t\s*s\b', l))
               for l in lines[:8]):
            pages = [i]
            for j in range(i + 1, min(i + 8, len(doc))):     # continuation pages full of entries
                if len(parse(doc[j].get_text())) >= 3:
                    pages.append(j)
                else:
                    break
            return pages
    return []


def parse(text):
    """-> [(title, printed page str)]"""
    out, buf = [], []
    for raw in text.splitlines():
        s = raw.strip().replace('\t', ' ')
        if not s:
            continue
        if CONTENTS.match(s):
            buf = []; continue
        m = re.match(r'^(.*?)[\s.·…_]*\s(\d{1,4}|[ivxlc]{1,7})$', s, re.I)
        if re.fullmatch(r'\d{1,4}|[ivxlc]{1,7}', s, re.I) and buf:
            title, num = ' '.join(buf), s
        elif m and m.group(1).strip(' .·…'):
            title, num = ' '.join(buf + [m.group(1)]), m.group(2)
        else:
            buf.append(s)
            if len(buf) > 4:
                buf = buf[-4:]
            continue
        title = unicodedata.normalize('NFKC', title)      # ﬁ ﬂ ligatures -> fi fl
        title = re.sub(r'[\s.·…_]{3,}$', '', title)
        title = re.sub(r'\s+', ' ', title).strip(' .·…-–—')
        if 2 <= len(title) <= 160 and not re.fullmatch(r'[\d\W]+', title):
            out.append((title, num))
        buf = []
    return out


def page_map(doc):
    """printed page string -> 0-based index"""
    m = {}
    if doc.get_page_labels():
        for i in range(len(doc)):
            lab = doc[i].get_label().strip().lower()
            if lab and lab not in m:
                m[lab] = i
        return m
    plan, _ = bc.label_plan(doc)
    if plan:
        for start, style, first in plan:
            if style == 'D':
                for k in range(start, len(doc)):
                    m.setdefault(str(first + k - start), k)
    return m


def junk(title):
    """Titles that would make a bad bookmark: printer files, ISBNs, bare 'Chapter', OCR damage."""
    t = title.strip()
    if re.search(r'\.indd|isbn|\d{8,}|[\\|<>{}~^]|[^\x00-\u024f\u0370-\u03ff\u0400-\u04ff\u2010-\u206f]', t, re.I):
        return True
    if re.fullmatch(r'(?i)\W*(chapter|part|section|book|c\s?hapter)\W*[ivxlc\d]*\W*', t):
        return True
    letters = sum(c.isalpha() for c in t)
    if letters < 3 or letters / max(len(t), 1) < 0.6:
        return True
    if re.match(r'^\d+\s+[IVX]+\.', t) or re.match(r'^[a-z]\.\s', t):     # "66 V. Class", "n. Class" (OCR)
        return True
    if re.search(r'(\.\s?){3,}|…', t):                                    # dot leaders left in: merged lines
        return True
    if re.search(r'\S\s+(§\s?\w+\.|\d+\.\s+[A-Z]|CHAPTER\s+[IVXLC\d]+|SECTION\s+\d+)', t[3:]):   # two entries run together
        return True
    return False


def found_near(doc, idx, title):
    words = [w for w in norm(title).split() if len(w) > 2 and not w.isdigit()][:4]
    if not words:
        return None
    needle = ' '.join(words)
    for d in (0, 1, -1, 2, -2):
        j = idx + d
        if 0 <= j < len(doc) and needle in norm(doc[j].get_text()):
            return j
    # looser: all words present on the page
    for d in (0, 1, -1):
        j = idx + d
        if 0 <= j < len(doc):
            t = norm(doc[j].get_text())
            if all(w in t for w in words):
                return j
    return None


def clean_title(t):
    t = re.sub(r'(\s*[.·…]){2,}.*$', '', t)                       # dot leaders and whatever follows
    t = re.sub(r'\s+\d{1,4}$', '', t)                              # a page number glued on the end
    t = re.sub(r'^[\W_]+(?=\w)', '', t)                             # stray leading punctuation (":35.B")
    t = re.sub(r'\bC\s(hapter|HAPTER)\b', r'C\1', t)                # OCR "C hapter"
    t = re.sub(r'^(chapter\s+)?(\d+)\s*[—–\-.:]\s*', r'\2 ', t, flags=re.I)
    return re.sub(r'\s+', ' ', t).strip(' ,;:-')


def build(doc):
    cps = contents_pages(doc)
    if not cps:
        return None, 'no contents page'
    entries = []
    for i in cps:
        entries += parse(doc[i].get_text())
    pm = page_map(doc)
    rows, ok = [], 0
    for title, num in entries:
        idx = pm.get(num.lower())
        if idx is None:
            continue
        j = found_near(doc, idx, title)
        mapped = True
        if j is not None:
            ok += 1
            rows.append([title, j])                 # only verified entries are kept: running heads,
                                                    # ISBN lines and OCR junk never verify
    nmapped = sum(1 for t, num in entries if pm.get(num.lower()) is not None)
    if TOLERANT:
        rows = [[clean_title(t), i] for t, i in rows]
    bad = [t for t, _ in rows if junk(t)]
    if TOLERANT and len(rows) - len(bad) >= 5:
        rows = [r for r in rows if not junk(r[0])]; ok -= len(bad); bad = []
    if len(bad) > 0.15 * len(rows):
        return None, f'{ok} verified but {len(bad)} untidy titles (e.g. {bad[0][:40]!r})'
    if bad:                                          # a few junk lines: drop them, keep the rest
        rows = [r for r in rows if not junk(r[0])]; ok -= len(bad)
    if ok < 5:
        return None, f'{len(entries)} entries parsed, {nmapped} mapped, {ok} verified'
    frac = ok / max(nmapped, 1)
    if frac < 0.6:
        return None, f'only {ok}/{nmapped} entries verified'
    rows.sort(key=lambda r: r[1])                      # keep document order
    toc = [[1, 'Front Matter', 1], [2, 'Contents', cps[0] + 1]]
    has_parts = any(PART.match(t) for t, _ in rows)
    in_front = True
    for t, idx in rows:
        t = clean_title(t)
        if in_front and FRONT.match(t):
            toc.append([2, t, idx + 1]); continue
        in_front = False
        lvl = 1 if (not has_parts or PART.match(t) or re.match(r'^(notes|bibliography|references|index|'
                                                               r'glossary|appendix|afterword|epilogue)', t, re.I)) else 2
        if re.match(r'^(\d+[.\s]\d+(\.\d+)*\.?\s|§\s?\d+|[A-Z]\.\d+\s)', t) and toc[-1][1] != 'Contents':
            lvl = min(3, max(e[0] for e in toc[-1:]) + (0 if re.match(r'^(\d+[.\s]\d+|§)', toc[-1][1]) else 1))
        if lvl == 2 and toc[-1][0] == 2 and toc[-1][1] == 'Contents':
            lvl = 1
        toc.append([lvl, t, idx + 1])
    # a level-2 entry needs a level-1 parent before it (outside Front Matter)
    fixed, seen_l1 = [], False
    for e in toc:
        if e[0] == 1 and e[1] != 'Front Matter':
            seen_l1 = True
        if e[0] == 2 and not seen_l1 and fixed and fixed[-1][1] not in ('Front Matter',) and not any(f[1] == 'Front Matter' for f in fixed[-3:]):
            e = [1] + e[1:]
        fixed.append(e)
    prev = 0                                         # a level may rise by at most one step
    for e in fixed:
        e[0] = max(1, min(e[0], prev + 1)); prev = e[0]
    return fixed, f'{ok}/{nmapped} verified'


def main():
    global SAVE
    argv = sys.argv[1:]
    SAVE = argv[argv.index('--save') + 1] if '--save' in argv else None
    args = [x for i, x in enumerate(argv) if not x.startswith('--') and not (i and argv[i-1] == '--save')]
    apply = '--apply' in sys.argv
    for rel in args:
        p = os.path.join(bc.SRC, rel)
        try:
            doc = fitz.open(p)
        except Exception as err:
            print(f'SKIP      {rel}: unreadable ({err.__class__.__name__})'); continue
        if not doc.is_pdf:
            print(f'SKIP      {rel}: not a PDF (EPUB TOCs need the /book-toc EPUB path)'); continue
        if doc.get_toc():
            print(f'has TOC   {rel}'); continue
        try:
            toc, why = build(doc)
        except Exception as err:
            print(f'SKIP      {rel}: error {err.__class__.__name__}: {err}'); continue
        n = len(doc)
        if not toc:
            print(f'SKIP      {rel}: {why}'); continue
        print(f"{'APPLY' if apply else 'OK   '}     {rel}: {why}, {len(toc)} entries; L1: " +
              ' | '.join(t for l, t, _ in toc if l == 1)[:300])
        if SAVE:
            import json
            os.makedirs(SAVE, exist_ok=True)
            json.dump({'rel': rel, 'why': why, 'toc': toc}, open(os.path.join(SAVE, re.sub(r'[/ ]', '_', rel) + '.json'), 'w'), ensure_ascii=False)
        if apply:
            doc.set_toc(toc); doc.saveIncr(); doc.close()
            chk = fitz.open(p); assert len(chk) == n and len(chk.get_toc()) == len(toc); chk.close()


if __name__ == '__main__':
    main()
