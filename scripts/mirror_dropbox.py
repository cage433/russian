#!/usr/bin/env python3
"""Mirror ~/Proton Drive/books/<folder> to ~/Dropbox/books/<folder> (Proton = source of truth).

Refuses (prints and exits 1) if Dropbox holds a file that would be deleted but is not an old
name in scripts/book_clean_plan.tsv (or the same file moved to another subfolder), or a file newer than Proton's copy — those are
discrepancies for Alex. Names are compared NFC (macOS stores them decomposed).

  scripts/mirror_dropbox.py <folder> [--apply]
"""
import filecmp, os, subprocess, sys, unicodedata
N = lambda s: unicodedata.normalize('NFC', s)
folder = sys.argv[1].strip('/'); apply = '--apply' in sys.argv
P = os.path.expanduser(f'~/Proton Drive/books/{folder}/'); D = os.path.expanduser(f'~/Dropbox/books/{folder}/')
plan = os.path.join(os.path.dirname(__file__), 'book_clean_plan.tsv')
old = {N(l.split('\t')[0]) for l in open(plan, encoding='utf-8') if not l.startswith('#')}
out = subprocess.run(['rsync', '-ani', '--omit-dir-times', '--delete', '--exclude', '.DS_Store', P, D], capture_output=True, text=True).stdout.splitlines()
problems = []
# a file moved within the folder: same name and contents somewhere else in Proton
moved = {}
for r, _, fs in os.walk(P):
    for f in fs: moved.setdefault(N(f), []).append(os.path.join(r, f))
is_moved = lambda rel: any(filecmp.cmp(os.path.join(D, rel), q, shallow=False) for q in moved.get(N(os.path.basename(rel)), []))
for l in out:
    if l.startswith('*deleting'):
        rel = l[len('*deleting'):].lstrip(' ')
        if not rel.endswith('/') and N(f'{folder}/{rel}') not in old and not is_moved(rel):
            problems.append(f'only in Dropbox: {folder}/{rel}')
    elif l.startswith('>f') and 't' in l[2:11]:
        rel = l[12:]; dp, pp = os.path.join(D, rel), os.path.join(P, rel)
        if os.path.exists(dp) and os.path.getmtime(dp) > os.path.getmtime(pp) + 2 and not filecmp.cmp(dp, pp, shallow=False):
            problems.append(f'newer in Dropbox: {folder}/{rel}')
print(f'{folder}: {len(out)} changes')
if problems:
    print('\n'.join(problems)); sys.exit(1)
if apply:
    subprocess.run(['rsync', '-a', '--omit-dir-times', '--delete', '--exclude', '.DS_Store', P, D], check=True)
    left = subprocess.run(['rsync', '-ani', '--omit-dir-times', '--delete', '--exclude', '.DS_Store', P, D], capture_output=True, text=True).stdout.strip()
    print('mirrored;', 'in sync' if not left else 'DIFFERENCES REMAIN')
