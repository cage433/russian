# Book-cleaning: questions and decisions for Alex

Running log while cleaning the library unattended (started 2026-12-24). Each item says what was done
(or not) and what needs your call. Everything changed is reversible: renames via
`scripts/book_clean_plan.tsv`, pre-change copies in `~/Proton Drive/book-originals/`.

## Open questions
- **fiction/sci fi/other/Spin (Wilson).epub** is truncated (213 KB, no zip directory) in both Proton and
  Dropbox; salvage failed. Needs a fresh download. Left in place, not synced.
- **Duplicate:** *Iron Gold* (Pierce Brown) is in both `fiction/` and `fiction/sci fi/other/`. Delete one?
- **Sophist - Plato, White.epub** contains Jowett's translation, not White's: rename?
- **A Basic Russian Cursive Method - Préposition**: "Préposition" (from the page footer) may be the publisher.

## Decisions taken without you (check when back)
- Fiction TOCs applied as proposed: Stapledon ×2 (chapters), Starfish (3 levels), Wizard of the Crow
  (NCX made visible: spine toc attr + front matter regrouped + section labels tidied).
- **comics/Asterix**: 39 `.cbz` comic archives — outside the PDF/EPUB definition, not synced. Want them on
  the Boox (NeoReader opens CBZ)?
- texts: Lenin/MECW/Stalin/Mao volumes renamed `Collected Works NN - Lenin.pdf`, `Collected Works NN - Marx,
  Engels.pdf`, `Works NN - Stalin.pdf`, `Selected Works N - Mao.pdf`. MECW 8/11/31/35/36/37 had wrong page
  labels (≈1% match) — regenerated (96–100%). *Accumulation of Capital* labels had a literal "<FEFF>" prefix — stripped.

## Progress
- russian, philosophy, fiction (bar Spin), texts (bar Essential Rosa Luxemburg: OCR done, TOC pending): clean, mirrored to Dropbox.
- Next: theory → history → economics → maths. TOCs for these are built by `scripts/auto_toc.py` (printed contents
  page parsed, entries verified against the target pages); books it can't do confidently are listed below.

## Books still needing a TOC (auto_toc couldn't do them confidently)
