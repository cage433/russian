#!/usr/bin/env python3
"""Regenerate page labels from the printed page numbers (book_clean.label_plan) for books whose
existing labels fail the agreement check; apply only if the new labels reach >= 80% agreement.

  scripts/relabel.py <relpath> [<relpath> …] [--apply]
"""
import os, sys, shutil
sys.path.insert(0, os.path.dirname(__file__)); import anki_utils as a; a.use_venv()
import fitz
fitz.TOOLS.mupdf_display_errors(False)
import book_clean as bc, sync_boox_books as sb

args = [x for x in sys.argv[1:] if not x.startswith('--')]
apply = '--apply' in sys.argv
tmp = '/tmp/relabel-check.pdf'
for rel in args:
    p = os.path.join(bc.SRC, rel)
    d = fitz.open(p); before = sb.label_agreement(d); plan, frac = bc.label_plan(d); d.close()
    if not plan:
        print(f'no plan        {rel}'); continue
    shutil.copy(p, tmp); t = fitz.open(tmp)
    t.set_page_labels([{'startpage': s, 'style': st, 'firstpagenum': f, 'prefix': ''} for s, st, f in plan])
    after = sb.label_agreement(t); t.close(); os.remove(tmp)
    ok = after is not None and after >= 0.8
    print(f"{'APPLY' if ok and apply else ('ok   ' if ok else 'POOR ')} {before if before is None else round(before,2)} -> {after if after is None else round(after,2)}  {rel}  {plan}")
    if ok and apply:
        d = fitz.open(p); n = len(d); toc = len(d.get_toc())
        d.set_page_labels([{'startpage': s, 'style': st, 'firstpagenum': f, 'prefix': ''} for s, st, f in plan])
        d.saveIncr(); d.close()
        d = fitz.open(p); assert len(d) == n and len(d.get_toc()) == toc; d.close()
