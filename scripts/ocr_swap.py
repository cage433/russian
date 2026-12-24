#!/usr/bin/env python3
"""Swap OCR'd copies into the library after checking them against the originals.

  scripts/ocr_swap.py <ocr_dir> <relpath> [...]   # <ocr_dir>/<relpath> is the OCR'd copy

Checks per book: same page count and TOC, every page renders identically at low dpi (mean
grey difference < 1), text on >= 50% of pages. On success the original moves to
~/Proton Drive/book-originals/pre-ocr/<relpath> and the copy takes its place.
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__)); import anki_utils as a; a.use_venv()
import fitz
fitz.TOOLS.mupdf_display_errors(False)

SRC = os.path.expanduser('~/Proton Drive/books')
BAK = os.path.expanduser('~/Proton Drive/book-originals/pre-ocr')


def check(orig, new):
    a_, b_ = fitz.open(orig), fitz.open(new)
    if len(a_) != len(b_) or a_.get_toc() != b_.get_toc():
        return 'page count or TOC changed'
    for i in range(len(a_)):
        pa = a_[i].get_pixmap(dpi=15, colorspace=fitz.csGRAY); pb = b_[i].get_pixmap(dpi=15, colorspace=fitz.csGRAY)
        if (pa.width, pa.height) != (pb.width, pb.height):
            return f'page {i} size changed'
        if sum(abs(x - y) for x, y in zip(pa.samples, pb.samples)) / len(pa.samples) >= 1:
            return f'page {i} renders differently'
    txt = sum(len(b_[i].get_text().strip()) > 50 for i in range(len(b_))) / max(len(b_), 1)
    if txt < 0.5:
        return f'text on only {txt:.0%} of pages'
    return None


def main():
    od, rels = sys.argv[1], sys.argv[2:]
    for rel in rels:
        orig, new = os.path.join(SRC, rel), os.path.join(od, rel)
        if not os.path.exists(new):
            print(f'no OCR copy   {rel}'); continue
        why = check(orig, new)
        if why:
            print(f'REJECT        {rel}: {why}'); continue
        bak = os.path.join(BAK, rel)
        os.makedirs(os.path.dirname(bak), exist_ok=True)
        if not os.path.exists(bak):
            shutil.move(orig, bak)
        shutil.copy2(new, orig)
        # carry over metadata and page labels set on the original after the OCR copy was made
        old = fitz.open(bak); meta, labels = old.metadata or {}, old.get_page_labels(); old.close()
        d = fitz.open(orig)
        d.set_metadata({k: v for k, v in meta.items() if k in ('title', 'author', 'subject', 'keywords', 'creator', 'producer', 'creationDate', 'modDate') and v})
        if labels:
            d.set_page_labels(labels)
        d.saveIncr(); d.close()
        print(f'swapped       {rel}')


if __name__ == '__main__':
    main()
