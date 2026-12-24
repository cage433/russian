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

- theory: author corrections from title pages — *Beyond Capital* is Lebowitz (file said Clarke); *Nkrumah* (James)
  is C. L. R. James's *Nkrumah and the Ghana Revolution*; *The Case against the PMC* is Catherine Liu's *Virtue Hoarders*;
  *Black Women's Lives in Britain* is *The Heart of the Race* (Bryan, Dadzie, Scafe). Draper volumes renamed
  `Karl Marx's Theory of Revolution N - <subtitle> - Draper.pdf`. Catalyst issues renamed `Catalyst Vol N No M.epub`
  (name rule exempted: a journal has no author). *Bringing It All Back Home* attributed to Fraad, Resnick, Wolff — check.
- Auto TOCs applied (verified against the pages): Grohmann *Ethics of Space*, Postone *Time, Labor…*, Cohen
  *On the Currency of Egalitarian Justice*; hand-built: *The Essential Rosa Luxemburg*.

## Progress
- russian, philosophy, fiction (bar Spin), texts (bar Essential Rosa Luxemburg: OCR done, TOC pending): clean, mirrored to Dropbox.
- Next: theory → history → economics → maths. TOCs for these are built by `scripts/auto_toc.py` (printed contents
  page parsed, entries verified against the target pages); books it can't do confidently are listed below.

## Books still needing a TOC (auto_toc couldn't do them confidently)

### theory (107 clean, 29 not clean yet)
- anarchism/The Tyranny of Structurelessness - Freeman.pdf: toc
- class/The Professional-Managerial Class - Ehrenreich.pdf: toc; labels
- class/Understanding Class - Wright.pdf: toc
- colonialism/Handbook of Revolutionary Warfare - Nkrumah.pdf: labels
- colonialism/Neo-Colonialism - The Last Stage of Imperialism - Nkrumah.pdf: toc; labels
- colonialism/Nkrumah and the Ghana Revolution - James.pdf: toc; labels
- draper/Karl Marx's Theory of Revolution 1 - The State and Bureaucracy - Draper.pdf: toc
- draper/Karl Marx's Theory of Revolution 2 - The Politics of Social Classes - Draper.pdf: toc
- draper/Karl Marx's Theory of Revolution 3 - The Dictatorship of the Proletariat - Draper.pdf: toc
- draper/Karl Marx's Theory of Revolution 4 - Critique of Other Socialisms - Draper.pdf: toc
- draper/Karl Marx's Theory of Revolution 5 - War and Revolution - Draper.pdf: toc
- macnair/Intersectionalism - Macnair.pdf: labels
- macnair/Revolutionary Strategy - Macnair.pdf: toc
- marxism/Historical Materialism - Cornforth.pdf: toc
- marxism/History, Labour, and Freedom - Cohen.pdf: toc
- marxism/Marx, Marginalism and Modern Sociology - Clarke.pdf: toc
- marxism/Materialism and the Dialectical Method - Cornforth.pdf: toc
- marxism/The Logic of Imperialism - Szymanski.pdf: toc; labels (0% match the printed numbers)
- marxism/The Political Ideas of Marx and Engels I - Hunt.pdf: toc
- marxism/The Political Ideas of Marx and Engels II - Hunt.pdf: toc
- milliband/Marxism and Politics - Miliband.pdf: toc; labels (47% match the printed numbers)
- milliband/Parliamentary Socialism - Miliband.pdf: toc
- milliband/The State in Capitalist Society - Miliband.pdf: toc
- other/Global Gamble - Washington's World Dominance - Gowan.pdf: toc; labels
- other/When China Rules the World - Jacques.pdf: toc; labels
- poulantzas/Fascism and Dictatorship - Poulantzas.pdf: toc; labels
- poulantzas/Political Power and Social Classes - Poulantzas.pdf: toc
- race/Bordering Britain - El-Enany.pdf: toc; labels
- race/Whiteness as Property - Harris.pdf: toc; labels
- **history: 3 broken files** (same in Dropbox): *Civilization and Capitalism I* (Braudel) and *Settler Colonialism in the
  Twentieth Century* (Elkins) open with zero pages; *November 1918* (Gerwarth) EPUB isn't a valid zip. Need fresh copies.
- theory/activism/*Non-Violence* (Losurdo) was an EPUB named `.pdf` — extension corrected.
