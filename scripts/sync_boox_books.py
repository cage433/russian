#!/usr/bin/env python3
"""Mirror part of the books library onto the Boox over adb, keeping the folder
structure:  <source>/<sub>/…  ->  <dest>/<sub>/…  (default /sdcard/Books).

Only *cleaned* books are synced (Alex, 2026-12-24): a .pdf / .epub that is not
under an `Originals/` folder, not named `…-original.pdf`, and has an embedded TOC (i.e. has been through the
/book-toc process). Everything else (audio, originals, TOC-less PDFs) is
reported and skipped.

A file is pushed when it is missing on the device or its size differs. With
--delete, device files under <dest>/<sub> that are not in the synced set are
removed — nothing outside <dest>/<sub> is ever touched.

  scripts/sync_boox_books.py russian [--dry-run] [--delete]
  scripts/sync_boox_books.py russian/grammar --dry-run

Needs USB debug mode on the Boox (Settings: a direct "USB debug mode" toggle).
"""
import argparse, os, shlex, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__)); import anki_utils as a; a.use_venv()
import fitz
fitz.TOOLS.mupdf_display_errors(False)          # EPUB font warnings, harmless

BOOK_EXT = ('.pdf', '.epub')


def adb_shell(cmd):
    r = subprocess.run(['adb', 'shell', cmd], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def has_toc(path):
    try:
        with fitz.open(path) as d:
            return bool(d.get_toc())
    except Exception:
        return False


def local_set(src_root, sub):
    keep, skipped = {}, []
    for root, dirs, files in os.walk(os.path.join(src_root, sub)):
        dirs[:] = sorted(d for d in dirs if d != 'Originals')
        for f in sorted(files):
            if f.startswith('.'):
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, src_root)
            if os.path.splitext(f)[0].lower().endswith('-original'):
                continue                       # 'Mao Works 1-original.pdf': an original, like Originals/
            if not f.lower().endswith(BOOK_EXT):
                skipped.append((rel, 'not a book file'))
            elif not has_toc(p):
                skipped.append((rel, 'no TOC (not cleaned yet)'))
            else:
                keep[rel] = os.path.getsize(p)
    return keep, skipped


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
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--delete', action='store_true', help='remove device files under dest/sub not in the synced set')
    a_ = ap.parse_args()
    sub = a_.sub.strip('/')

    r = subprocess.run(['adb', 'get-state'], capture_output=True, text=True)
    if r.stdout.strip() != 'device':
        sys.exit('No Boox over adb: plug it in and turn on USB debug mode.')

    keep, skipped = local_set(a_.source, sub)
    have = device_set(a_.dest, sub)
    push = [rel for rel, sz in keep.items() if have.get(rel) != sz]
    extra = sorted(set(have) - set(keep))

    nonbook = {}
    for rel, why in skipped:
        if why == 'not a book file':           # one line per folder (audio etc.)
            nonbook[os.path.dirname(rel)] = nonbook.get(os.path.dirname(rel), 0) + 1
        else:
            print(f'skip   {rel}  ({why})')
    for d, n in nonbook.items():
        print(f'skip   {d}/  ({n} non-book files)')
    for rel in push:
        print(f"{'update' if rel in have else 'new   '} {rel}  ({keep[rel] / 1048576:.1f} MB)")
    for rel in extra:
        print(f"{'delete' if a_.delete else 'extra '} {rel}" + ('' if a_.delete else '  (on device only; --delete removes)'))
    print(f'{len(keep)} cleaned books, {len(keep) - len(push)} already current, {len(push)} to push, '
          f'{len(extra)} extra on device, {len(skipped)} skipped')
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
    bad = [rel for rel, sz in keep.items() if after.get(rel) != sz]
    if bad:
        sys.exit('size mismatch after push: ' + ', '.join(bad))
    print('verified: every cleaned book is on the device at the right size')


if __name__ == '__main__':
    main()
