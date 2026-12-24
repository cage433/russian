#!/usr/bin/env python3
"""Make an EPUB's existing table of contents visible to readers (no new TOC is invented).

  scripts/epub_toc_fix.py <relpath> [...] [--apply]

Fixes, in order, until PyMuPDF sees a TOC:
  1. spine lacks toc="ncx" although the manifest has an NCX (Wizard of the Crow);
  2. NCX tags lower-cased (navmap/navpoint/navlabel… — XML is case-sensitive);
  3. an EPUB3 nav document (<nav epub:type="toc">) exists but the NCX is empty: build the
     NCX's navMap from the nav document's links.
The original is copied to ~/Proton Drive/book-originals/pre-toc/<relpath> before writing.
"""
import html, os, re, shutil, sys, zipfile
sys.path.insert(0, os.path.dirname(__file__)); import anki_utils as a; a.use_venv()
import fitz
fitz.TOOLS.mupdf_display_errors(False)

SRC = os.path.expanduser('~/Proton Drive/books')
BAK = os.path.expanduser('~/Proton Drive/book-originals/pre-toc')
CASE = {'navmap': 'navMap', 'navpoint': 'navPoint', 'navlabel': 'navLabel', 'playorder': 'playOrder',
        'doctitle': 'docTitle', 'docauthor': 'docAuthor', 'pagelist': 'pageList', 'pagetarget': 'pageTarget'}


def read(path):
    with zipfile.ZipFile(path) as z:
        return [(i, z.read(i.filename)) for i in z.infolist()]


def write(path, items):
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w') as z:
        for i, d in items:
            z.writestr(i, d, compress_type=zipfile.ZIP_STORED if i.filename == 'mimetype' else zipfile.ZIP_DEFLATED)
    os.replace(tmp, path)


def nav_to_navmap(nav_html, nav_dir, ncx_dir):
    m = re.search(r'<nav[^>]*epub:type="toc"[^>]*>(.*?)</nav>', nav_html, re.S)
    if not m:
        return None
    body = m.group(1); out = []; depth = 0; n = 0
    for tok in re.finditer(r'<(/?)(ol|li)\b[^>]*>|<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', body, re.S):
        close, tag, href, label = tok.groups()
        if tag == 'li' and not close:
            depth += 1
        elif tag == 'li' and close:
            out.append('</navPoint>'); depth -= 1
        elif href:
            n += 1
            text = html.unescape(re.sub(r'<[^>]+>', '', label)).strip() or f'Section {n}'
            target = os.path.normpath(os.path.join(nav_dir, href)); rel = os.path.relpath(target, ncx_dir)
            out.append(f'<navPoint id="np{n}" playOrder="{n}"><navLabel><text>{html.escape(text)}</text></navLabel>'
                       f'<content src="{html.escape(rel)}"/>')
    # every opened navPoint must be closed exactly once: rebuild balance by counting
    opened = sum(1 for x in out if x.startswith('<navPoint')); closed = sum(1 for x in out if x == '</navPoint>')
    if opened != closed or n < 3:
        return None
    return '<navMap>' + ''.join(out) + '</navMap>'


def fix(path):
    items = read(path)
    names = {i.filename: d for i, d in items}
    opfn = next(n for n in names if n.endswith('.opf'))
    opf = names[opfn].decode('utf-8', 'replace')
    ncxn = next((n for n in names if n.endswith('.ncx')), None)
    changes = []
    if ncxn and not re.search(r'<spine[^>]*\btoc=', opf):
        ncx_id = re.search(r'<item[^>]*href="[^"]*\.ncx"[^>]*id="([^"]+)"|<item[^>]*id="([^"]+)"[^>]*href="[^"]*\.ncx"', opf)
        nid = (ncx_id.group(1) or ncx_id.group(2)) if ncx_id else 'ncx'
        opf = re.sub(r'<spine\b', f'<spine toc="{nid}"', opf, count=1); changes.append('spine toc attr')
    ncx = names[ncxn].decode('utf-8', 'replace') if ncxn else None
    if ncx and re.search(r'<navmap|<navpoint', ncx):
        for lo, up in CASE.items():
            ncx = re.sub(rf'(</?){lo}\b', rf'\g<1>{up}', ncx); ncx = re.sub(rf'\b{lo}=', f'{up}=', ncx)
        changes.append('NCX tag case')
    if ncx is not None and '<navPoint' not in ncx:
        navn = next((n for n in names if re.search(r'nav[^/]*\.x?html$', n, re.I)), None)
        if navn:
            nm = nav_to_navmap(names[navn].decode('utf-8', 'replace'), os.path.dirname(navn), os.path.dirname(ncxn))
            if nm:
                ncx = re.sub(r'<navMap\s*/>|<navMap>.*?</navMap>', nm, ncx, flags=re.S) if re.search(r'<navMap', ncx) \
                    else ncx.replace('</ncx>', nm + '</ncx>')
                changes.append('NCX built from nav document')
    if not changes:
        return None, 'nothing to fix'
    new = []
    for i, d in items:
        if i.filename == opfn:
            d = opf.encode('utf-8')
        elif i.filename == ncxn and ncx is not None:
            d = ncx.encode('utf-8')
        new.append((i, d))
    return new, ', '.join(changes)


def main():
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    apply = '--apply' in sys.argv
    for rel in args:
        p = os.path.join(SRC, rel)
        try:
            items, why = fix(p)
        except Exception as err:
            print(f'SKIP   {rel}: {err.__class__.__name__}: {err}'); continue
        if not items:
            print(f'SKIP   {rel}: {why}'); continue
        tmp = p + '.check.epub'; write(tmp, items)
        n = len(fitz.open(tmp).get_toc())
        if n < 3:
            os.remove(tmp); print(f'FAILED {rel}: {why} but still {n} TOC entries'); continue
        if apply:
            b = os.path.join(BAK, rel); os.makedirs(os.path.dirname(b), exist_ok=True)
            if not os.path.exists(b):
                shutil.copy2(p, b)
            os.replace(tmp, p)
        else:
            os.remove(tmp)
        print(f"{'FIXED ' if apply else 'OK    '} {rel}: {why} -> {n} entries")


if __name__ == '__main__':
    main()
