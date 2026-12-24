# Russian Anki — Точка Ру vocabulary decks

Building and curating Russian Anki vocab decks from the **Точка Ру** (Tochka Ru) textbook
series. Words the textbooks teach that aren't already known get authored as flashcards.

## Environment
- **Anki** must be running with the **AnkiConnect** add-on (localhost:8765). All deck reads/writes go through it.
- **Python venv**: `./.venv/bin/python` — has `pymorphy3` (+`pymorphy3-dicts-ru`) for lemmatisation and `PyMuPDF`(`fitz`) for PDF text. Recreate with `python3 -m venv .venv && .venv/bin/pip install pymorphy3 pymorphy3-dicts-ru PyMuPDF`, or `scripts/anki_doctor.py --bootstrap` (not one of its default fixes — a scheduled run shouldn't start downloading packages). The scripts are executable and call `a.use_venv()` right after importing `anki_utils`, which re-execs them into `.venv`; `./scripts/foo.py` and `./.venv/bin/python scripts/foo.py` are therefore equivalent. `anki_doctor.py` alone doesn't, since it reports on a broken venv.
- **Helpers**: `scripts/anki_utils.py` — `call()`, `destress()`, `norm()`, `lemma()`, `build_known()`, `page_text()`, `add_notes()`, `strip_pos_from_front()`. Import with `sys.path.insert(0,'scripts'); import anki_utils as a`.
- **Machine parity**: `scripts/anki_doctor.py` (system python3, stdlib only — it checks the venv,
  so it can't use it). Fast-forwards the repo, creates the add-on symlink, and reports what needs
  a person: unpushed commits, a diverged branch, an add-on whose source changed after Anki loaded
  it (`addonInfo.stale` — a `git pull` does nothing until Anki restarts), non-default toggles, a
  broken venv, decks with no limit stamped for today, stale drill caches, cloze notes without
  audio, and leeches untagged but not yet released (`leech_release.py`). `--check` reports only;
  `--quiet` prints just problems; exit 1 if any. Never pushes, commits, or merges non-fast-forward
  — unfinished work on the other laptop is normal, not an error. Repairs limits with
  `autoLimitNow(onlyUnstamped=True)` only, never the full pass (which mid-day would recompute
  downward and retire words left for later). **Exit 2 = it pulled a change to itself and stopped**
  — re-run it; the pull happens first and alone so the remaining checks are never the superseded
  copy judging the updated repo. **Run it at session start**, alongside/instead of
  `build_drill_vocab.py` (it rebuilds stale caches itself).
  `launchd/com.cage433.anki-doctor.plist` exists but is **deliberately not installed** (tried
  2026-08-30, backed out): with notifications ruled out, a scheduled run means reading a log,
  which is no less work than running the thing by hand — and its silent fixes aren't worth a
  job whose failures you'd only find by looking.
- **Source PDFs**: `~/Proton Drive/books/russian/courses/Точка Ру/` (mirrored to `~/Dropbox/books/russian/courses/Точка Ру/`; the pre-cleaning originals were moved out of cloud storage to `~/tmp/book-originals/` on 2026-12-24 for Alex to check — they may since have been deleted) → `B1.1/`, `B1.2/`, `B2.1/` each hold `Точка Ру <lvl> учебник - <authors>.pdf` (textbook) + `Точка Ру <lvl> рабочая тетрадь - <authors>.pdf` (workbook) — renamed 2026-12-24 to the library's "Title - Author" rule (were `<lvl> учебник.pdf` / `<lvl> раб-тет.pdf`; old→new in `scripts/book_clean_plan.tsv`); e.g. `B2.1/Точка Ру B2.1 учебник - Dolmatova.pdf`. They carry page labels, so a PDF reader's page numbers match the printed ones (the PDF index is still printed − 1 for B2.1). B1.x textbooks are OCR'd scans (stress letters mangled — use OCR to identify *which* words, author spelling/stress yourself); B2.1 is clean vector text.

## Decks
- Pre-existing (the user's own): `Vocab::10000 words` (the main frequency deck). It has review history — never delete/merge-away history carelessly.
  **`Vocab::RLC` no longer exists** (folded into 10K, 2026-10-07, Alex's call — it was built for one
  textbook and its words were mostly known): duplicates merged with the stronger history and the
  better definition kept on the 10K note (several RLC plurals had wrong stress: гла́за, цве́та,
  го́лоса); RLC words that were rows of 10K near-synonym cloze cards gave those cards their history;
  everything else moved across unchanged. Backups: `tutoring/retired/rlc-*.json`.
- Built here: `Vocab::Tochka Ru::B1.1`, `::B1.2` (each later split into `::Loanwords` + `::Native`), and `Vocab::Tochka Ru::B2.1::1.1 … ::2.2` (6 lesson subdecks).
- `Vocab::Recent::*` is **Alex's to-promote queue**, not a leftover: words he has met and wants
  carded soon. Sitting in that deck *is* the reminder, so **don't clear it out to be tidy** —
  emptying a subdeck is only correct when its notes have actually been promoted (or deduped
  away). He works through it a batch at a time, roughly weekly, and the constraint is how many
  new cards he wants in a day, not whether the words are ready. A subdeck that ends up genuinely
  empty can then be deleted (`Nouns` and `Verbs` went 2026-09-05).
  Checking a subdeck for duplicates is safe any time and promotes nothing — do that first, since
  11 of the 12 notes in `::Nouns`/`::Verbs` turned out to duplicate Точка Ру notes.
- `Vocab::Verb forms` (2026-10-20, `scripts/verb_forms_build.py`): conjugation cards for the verbs the
  rules don't predict, all **Cloze** notes, tag `verb-forms`. `::1 Base verbs` (90) and
  `::2 Consonant change -ать` (30, the писа́ть type): infinitive → я, ты, они, plus past m / f where
  irregular, Back Extra = the whole present; header = infinitive + English. `::3 Prefixed` (91 notes,
  399 cards; `scripts/verb_forms_restructure.py`): header = base infinitive + English **only** (the
  base's conjugation used to sit there and gave the answer away); rows = English | {{cN::prefixed
  infinitive (+gov)}} | я, ты. A card asks **English → prefixed infinitive only** (Alex, 2026-11-01:
  learning the base's conjugation is enough, and more columns don't fit a phone): the forms sit in a
  hidden `td.vff` column behind a "forms" link on the answer side, recordings speak the infinitive,
  and the prefix / prefix-meaning columns (tried 2026-10-30, Roots-style) were dropped. Other rows'
  infinitives show. Glosses and government for all three decks: `scripts/verb_forms_glosses.tsv`
  (its prefix columns are now unused); within a family every gloss is unique.
  Government checked for all of them (2026-10-30). A verb whose senses take different constructions
  keeps one row with the constructions spelled out — «(к +d = bring up to; +a = let down)» — except
  подойти́, порва́ть, отозва́ться and вы́йти (за́муж), split into two rows (`#2` in the TSV); the
  other row's infinitive is hidden on those (`td.vfd`), or it would answer the card.
  Prefixed is for later (Alex). All start paused; parent 9999.
- `Pronunciation` (2026-10-25, `scripts/pronunciation_build.py`): listening cards, note type
  "Pronunciation" — front = the contrast and both words of the pair, alphabetical (Alex, 2026-11-01: to
  know which sound is being tested), then **plays both recordings as one file (`Pair audio`: word, 0.3 s gap, partner, joined by ffmpeg — one play button), and
  asks which order** (Alex, 2026-11-14 — was one recording, "which word?"); back replays both and lists
  them 1, 2 with glosses. A pair's two notes give the two orders; they're separate notes, so Anki won't
  bury one when the other is shown. Subdecks
  `ш vs щ`, `Final ь`, `Hard vs soft`. **Minimal pairs only**: with a single known word its spelling
  gives the answer away. Audio via `generateBasicAudio` (Back preset) with **one fixed voice**, `VOICE` in the script (Alex, 2026-11-02:
  the preset's random choice of four speakers swamped шест / шесть); `--rerecord` redoes them all.
  Add a pair = one line in the script.
- `Vocab::Roots` is a **trial** (started 2026-10-05) of root-family **Cloze** notes: one note per
  root family, one card per word, the rest of the family visible as cues. 2026-10-07: 39 notes /
  205 cards over 24 roots (глас-, каз-, -ста-, -стой-, -став-, -вод-, -мен-, зна-, -лож-, -ход-,
  -пуск-, -бир-, -польз-, -яв-, -говор-, -раз-/-раж-, -блюд-, -част-, -ним-, -держ-, -нос-, -счёт-,
  -след-, -туп-); -меш- I / II added 2026-11-03, replacing four "to mix" Cloze Aspect notes and four
  Basic nouns (меша́ть / помеша́ть kept as Cloze Aspect, reglossed to "get in the way"). -польз- split into I "use" / II "benefit" the same day, and its three Cloze Aspect notes retired at
  Alex's request (regular -ова- verbs: the family card is enough) — an exception to the two-verbs rule below. -мен- regrouped into I "change" / II "replace, exchange" / III "apply, cancel, betray"
  the same day (26 rows), absorbing five loose aspect notes, five Basic nouns and a duplicate меня́ть. **Families over 7 rows are split by sense into I / II, every part keeping the
  root's full original sense in its header** (Alex: the etymological link matters even where a sense
  doesn't fit a part). Family cards teach *which word*; conjugation is the Cloze Aspect job:
  **the two most common verbs of each family also get a Cloze Aspect note** (Alex, 2026-10-08 —
  "that way I should learn how to conjugate all of them"; 99 added that day, tag `aspect`, in 10K;
  selection in the commit message). **AnkiConnect `addNote` rejects a Cloze Aspect note whose Back
  Extra already holds cloze markers** ("cannot create note for unknown reason"): add it with an empty
  Back Extra, then `updateNoteFields`. Each note **replaced** the Basic notes for its
  new / leech / suspended members (155 retired; backups with review history in `tutoring/retired/`);
  healthy anchors were kept as Basic cards. **Don't re-add the retired Basic cards** — if the trial
  works they come back later as *fresh* cards, by Alex's choice. Own preset "Roots", 5 new/day.
  Card layout: header = root + its sense(s); table columns English | prefix | Russian | prefix
  meaning, left-aligned; the prefix and prefix-meaning cells carry classes `pc` / `pm`, hidden by
  the Cloze styling and revealed by "prefixes" / "prefix meanings" links that a script in the
  Cloze template adds (Alex, 2026-10-06 — the four columns were too wide on the phone); prefix
  and word hidden together; meaning column is a standard prefix meaning,
  «(plain)» or «(idiomatic)» only; verbs "to …", adjectives "(adj.)". The gloss index,
  duplicate-headword check and `build_drill_vocab.py` all assume Basic notes and don't see these.
- **Deck options (since 2026-10-08): every deck uses ONE preset, "Shared"** — Alex wants all settings
  identical except new cards/day. Shared: 0 new/day, 9999 reviews/day, FSRS, **leeches suspended at 8
  lapses** (5 would have suspended all 41 leeches that later recovered). A deck's own rate is its
  **"This deck" limit**, set with the add-on action `setDeckNewLimit(deck, n)` (None clears): 10K 10 (cut from 15 on 2026-10-30 to hold ~250 answers/day),
  Roots 15, B2.1 5, B1.1 1, B1.2 1, «shit you need to know» 10, Verbs::3000 Verbs::16::b 2,
  Declensions::Adjectives/Nouns 1, Pronunciation::* 3 each. **Parents are 9999 = the sum of their children** — except a parent
  with new cards of its own (only «shit you need to know»), which keeps a real limit. New decks therefore
  start paused; don't give one a rate unprompted. The old presets (10K-renamed-Shared aside) are unused;
  don't delete them via AnkiConnect (see `removeDeckConfigId`).

## Card conventions (match exactly)
- Note type **"Basic (and reversed card)"**, fields **Front / Back / Example**. Tags = POS (`noun`/`adj`/`verb`/`adv`/…) + `claude`; idioms get `claude` only.
- **Front** = English gloss. The gloss itself is English — but a trailing
  **`(cf. <russian> = <gloss>)`** cross-reference naming a competing Russian word is allowed —
  **but it is now the fallback, not the preferred fix** (Alex, 2026-10-07: "the cf.s are a pale
  imitation of a cloze family"). Where words fight over the same English, put them on one Cloze card:
  a root-family card if they share a root (уч- I/II split learn vs teach; -мен- I/II), else a
  near-synonym card. Keep a `cf.` only where the rival already lives on a family/aspect card and
  folding it in would break that card's etymology, or where the gloss is specific enough on its own
  (преподава́ть lost its cf.). Use **`cf.`**, not
  "synonym of": these are near-neighbours, not synonyms, and the older cards saying "synonym
  of" overstate it (Alex's call, 2026-08-31). This is the *only* way to separate senses that
  Russian distinguishes by construction alone — учи́ть +a = memorise vs учи́ть +a +d = teach;
  относи́ться к = your attitude vs обраща́ться с = your conduct — since an English-only Front
  cannot carry the preposition that does the work. Put the cross-reference **on its own line**
  — `gloss<br>(cf. …)` — so the gloss reads cleanly and the pointer sits under it. Don't add
  one to a card that is already uniquely answerable; it is reading load for nothing.
  **A `cf.` must never contain the answer, or anything close to it** (Alex, 2026-09-05).
  Russian in a `cf.` is fine in general — that is the point of it — but not when it hands the
  target over:
  - **Naming a different card that happens to contain the target** is a free answer. зага́дывать
    glossed `(cf. загада́ть жела́ние = to make a wish)` simply gives away загада́ть; the wish
    sense is its own card and is learned as one, so the cross-reference went.
  - **A near-miss counts as close.** каза́ться's `(cf. оказа́ться = to turn out to be)` was
    dropped: оказа́ться contains каза́ться outright, and the two English glosses already
    separate them.
  - **Same verb, different construction → elide the verb:** `(cf. ***** +a +d = to teach)`,
    `(cf. ***** с +inst = to treat, handle)`, `(cf. ***** +d, without -ся = to refuse someone
    something)`. The construction is what is being contrasted, so it is what the pointer should
    show; the asterisks keep the answer off the Front. Used by учи́ть ×2, учи́ться ×2 and
    отка́зываться. (обраща́ться к / с moved to a constructions Cloze with относи́ться, 2026-10-08.)

  Naming a genuinely different verb stays as it is — приноси́ть ↔ приводи́ть, гляде́ть →
  смотре́ть, выполня́ть ↔ проводи́ть, занима́ться ↔ изуча́ть — since those give nothing away.
- **Before writing any Front, index its English content words against every other Front in the
  collection.** Not optional. Reglossing проводи́ть as "to conduct, carry out (a meeting…)" on
  2026-08-31 collided instantly with выполня́ть ("to carry out, to accomplish", 32 lapses), and
  the first repair — "to conduct, hold…" — collided with держа́ть. Both were caught only by
  running the index afterwards. It also rejected "consult" (сове́товаться) and "manage" (which
  already had four leeches on it) before those reached a card.
- **Senses separated by semicolons go in a left-aligned bullet list** (Alex, 2026-11-03), on Basic
  Fronts and Cloze Aspect English alike: write the gloss with `;` and run `scripts/gloss_bullets.py`
  (idempotent; a trailing `<br>(cf. …)` line stays under the list; semicolons inside brackets don't
  split). Not on family / near-synonym tables — rows there are too long for it. The same goes for
  **" / " between distinct meanings** («time / tense (gram.)», «to bring in / raise»), converted by
  hand-judged list on 2026-11-03 (808 notes); a slash stays where it joins synonyms, an adv. / predicative
  or adj. / noun pair, case pairs («(+pr) in / (+a) into»), or mirrors the impf / pf pair.
- **Grammatical labels: bracketed, no dots, Wiktionary abbreviations** (Alex, 2026-11-16): `(m)` `(f)`
  `(n)` `(pl)` `(m pl)` `(m/f)` `(indecl)`, aspect `(impf)` `(pf)` `(impf/pf)`, register `(coll)` `(very coll)`,
  POS `(adj)` `(adv)` `(noun)`, `(intrans)` / `(trans)`, `(fig)`. **Every soft-sign noun carries its gender**
  (`караме́ль (f)`, on Cloze rows inside the cloze). Government is unchanged: `(+a)` `(+d)` `(+g)` `(+inst)`
  `(+pr)`, prepositions in Cyrillic (`с +inst`, not a Latin c). Brackets also keep labels out of the HyperTTS
  recording. `scripts/normalise_labels.py` (dry run by default, idempotent) fixes strays — `m.`, `(i)`,
  `(coll.)`, `(+i)`, `(+gen)`; 650 notes on 2026-11-16, backup `tutoring/retired/label-normalise-*.json`.
  (The unbracketed Cloze Aspect row labels — `impf ·`, `pf ·`, `i/p ·` — were left as they are.)
- NO POS descriptor `(noun)` unless there's genuine POS ambiguity (then e.g. `chocolate (noun / adj)`). NO `(idiom)`/`(proverb)` markers.
- **Back** = Russian with stress marks (combining U+0301), ending in a trailing `<br><br>` (gap before future audio).
- **Example** = one Russian sentence with stress.
- **When you narrow a Front, re-read the Example.** Dropping a sense can orphan the sentence
  that demonstrated it, leaving a card whose example illustrates the one meaning it no longer
  teaches — зага́дывать kept «Загада́й жела́ние…» after "make a wish" moved to the загада́ть
  жела́ние phrase card (caught by Alex, 2026-09-05). The Example is part of the edit, not
  collateral. Where the sense went to another card, that card's `cf.` is also how the learner
  finds the sense they already knew.
- **No audio** is added by us — the user runs a HyperTTS batch later.
- **HyperTTS text processing is version-controlled in `scripts/hypertts_text_processing.py`.**
  Add-ons don't sync, so it has to be applied once per laptop, **with Anki closed** — HyperTTS
  caches the config at startup (`hypertts.py:59`) and rewrites the whole dict on any save, so a
  live edit is clobbered. It backs `meta.json` up to `scratch/hypertts-config-backups/` first.
  **`anki_doctor.py` watches this** — its `hypertts` row compares the installed preset against
  the repo. *Checking* never needs Anki closed (it reads `meta.json`, which is the last state
  written); only applying does, so the doctor applies the change itself when it finds Anki
  closed and otherwise tells you to quit and run the script. It also warns when the rules were
  written *after* the running Anki loaded them — the same trap as the add-on's `stale`, keyed
  on the `last-applied` marker rather than `meta.json`'s mtime, since HyperTTS rewrites that
  itself whenever a preset is saved.
  `scripts/hypertts_preview.py` runs HyperTTS's own `process_text` over the whole collection
  and reports anomalies; `--proposed` diffs pending rule edits before they're written, `--grep`
  shows what a pattern really matches. Use it instead of reasoning about the rule list.
  **The two durations are settled — don't retune them.** 100 ms on `/` (aspect partners, which
  belong together) against 250 ms on `<br>` (separate lines) is the contrast Alex confirmed
  works, 2026-09-09. Sense-number labels are silent; the line break carries their pause.
  What the rules have to respect (all three were got wrong first time, 2026-09-09):
  - **Pipeline order is `strip_sound_tag → strip_brackets → SSML-escape → replacement rules`**
    (`text_utils.py:74-98`, with `run_replace_rules_after` on). `strip_brackets` deletes
    `<…>` as well as `(…)`, so a rule keyed on `<br>` **never fires** — that is why every
    multi-line Back was spoken as one run-on line until now. Bracket-stripping is therefore
    off and done by a replacement rule instead, and the `<br>` rule matches the escaped
    `&lt;br&gt;`.
  - **The `/` rule must stay first.** Every SSML insertion contains a `/`, so a later `/`
    rule chews it into `<break time="150ms"<break time="100ms"/>>`.
  - `strip_brackets` is `\([^\)]*\)` — per-bracket, so it cannot swallow the whole Back. But
    it *does* silence the third-line `(сходи́ть = …)` perfective on the motion cards.

## Merge conventions (consolidating variant forms onto one card)
- Aspect pair / adj-adv / m-f → slash: `<impf> / <pf>`, `<adj> / <adv>`, `<masc> / <fem>`; single combined gloss; both POS tags. Impf first. Only pair genuine aspect partners (not bi-aspectual, not impf-only, not inceptive pseudo-pairs).
- **The numbered (now Cloze) form is for two distinct WORDS.** One verb with two perfectives is not that —
  it is the ходи́ть shape, and the second perfective belongs on a third line
  (`(отпеча́тать = print off a batch)`), not as sense 2. печа́тать was numbered
  `1: печа́тать / напеча́тать  2: печа́тать / отпеча́тать`, which reads as two verbs and forces a
  sense split out of what is really an aspect fact (fixed 2026-09-05).
- Near-synonyms (distinct words, same headword) → **one Cloze note, one card per sense**, tag
  `numbered` (since 2026-10-06; the old numbered Basic form is gone). Text: the English headword in
  bold, then a left-aligned table `N: | <i>distinguishing gloss</i> | {{cN::word (+gov)}}`; Back
  Extra = the Example. Each card hides one word with the other senses visible as cues — a numbered
  Basic card asked for every word at once and failed if any slipped, which is why the big
  near-synonym groups were the painful ones. **Do not repeat the headword** in the sense glosses
  (diet → "1: weight-loss regimen / 2: daily food intake"), and **a gloss must not contain its own
  answer**: no Cyrillic or accented-transliteration parenthetical like «sadly (гру́стно)» or
  «(negrámotny)» — harmless on an English-only Basic Front, a giveaway on a visible cloze row.
  All 368 numbered 10K notes were converted on 2026-10-06 (799 cards; review history not kept;
  new ones kept their queue position, studied ones went to the front of the 10K new queue,
  suspended ones stayed suspended; recordings dropped, Alex's call — cheap to redo). Backup:
  `tutoring/retired/numbered-to-cloze-*.json`. The converter is `scripts/numbered_to_cloze.py`.
  **Tooling gap:** the gloss index and `_headwords()` in `promote_new_cards.py`,
  `build_drill_vocab.py` and `export_learning_vocab.py` all read Basic Front/Back and do not see
  Cloze notes (the export's per-sense tables for near-synonym groups relied on the numbered
  form). Cloze audio is generated differently — see the Audio rule section.
**Verbs → "Cloze Aspect" notes (2026-10-08, all ~1,630 Basic verb notes in Vocab).** Impf/pf pairs get
  impf + pf + Russian→English cards; single-aspect and bi-aspectual verbs (tag `aspect-single`) get one
  conjugation row (label impf / pf / i/p) + Russian→English. Forms: the Wiktionary "3000 Verbs" deck, else
  pymorphy3 drafts hand-checked and stressed (`tutoring/retired/aspect-batchB-forms-*.json`); 3rd-person-only
  verbs show «(3rd person) хо́чется», defective ones «(1sg not used)». History: impf and pf cards both took
  the old EN→RU card's scheduling, the RU→EN card the old reverse card's. Converters:
  `scripts/aspect_convert_batch.py` / `_b.py`. **Lesson (2026-10-13):** giving the pf card a copy of the old EN→RU history was a mistake — that card never tested the perfective's forms, so inherited pf cards failed at 39% on review (63% in relearning). The 159 not yet reached were reset to new (`tutoring/retired/pf-inherited-reset-*.json`). Future conversions: pf card starts new. **Card 3 audio plays on the FRONT** (Alex, 2026-10-09): the
  pair's recording is named in `<div class="ru-pair" data-audio="…">` and a template script plays it when the
  Russian appears, with a ▶ below the English; in the Audio field its `[sound:]` sits **outside** any cloze, so
  Check Media keeps the file but the answer side doesn't replay it. `generateClozeAudio` writes this layout. Inceptive (за-) and delimitative (по-) "perfectives" are not
  partners — such verbs are single-impf. Workflow for a type change: tag → snapshot → Alex changes note type
  in the browser → converter rebuilds fields from the snapshot → Tools → Empty Cards for singles.
  **Rules vs tricky verbs (2026-10-20, Alex: "I have no sense even for whether the verb is 1st or 2nd
  conjugation").** `scripts/conj_classify.py` checks every conjugation row against the rules in the
  Obsidian note `grammar/Verbs/Conjugation/Conjugation — from the infinitive.md` (2,320 rows predicted,
  332 needing a choice — -еть, -ать after ж/ш/ч/щ — 523 not predicted). Every row carries a hidden
  `<td class="rl">` rule label, outside the cloze so it is never spoken, shown by the template's
  **"show rule"** link (next to "other aspect"). **Tricky rows were cut to the infinitive** (+ government):
  that card now asks only English → infinitive, and the forms live in `Vocab::Verb forms` (label
  «forms: Verb forms deck · like брать»). Each row's label says what it asks — «impf · inf. only» or
  «impf · inf., я, ты» (`<span class="ask">`, `scripts/aspect_ask_labels.py`; Alex needed to know
  which answer a card wants). A regular partner of a tricky verb keeps its full row — Alex
  wants a miss there to send him to the rules. Applied by `scripts/verb_forms_apply.py` (idempotent);
  backup `tutoring/retired/verb-forms-before-*.json`. **All studied impf/pf production cards were reset
  to new** the same day (`scripts/aspect_reset_production.py`, 426 cards; Alex: their history "measured
  the wrong thing"); card 3 kept its history. Don't restore that history.
- **Function words → "Cloze Sentence" notes** (adopted 2026-10-08 after a trial Alex liked: "a very
  helpful format"). One note per word, 2–3 sentences covering its uses, each `<div class="sent">` with
  one `{{cN::word}}` and the English in `<span class="en">`; the note type's CSS shows only the
  sentence holding the active cloze (`.sent:has(.cloze)`), so the other sentences never give the word
  away. **One-way by design** — producing во́все from a bare "at all" isn't a useful skill; producing it
  in context is. Back Extra = a one-line usage note. Audio: `generateClozeAudio` speaks the whole
  sentence with the word filled in. Capitalise the cloze when it starts the sentence. 34 words so far
  (во́все, вро́де, ра́зве, столь, вообще́, …, при, ра́ди, всего́), tags `sentence-trial` / `sentence-batch2`.
- **Verbs of motion → one note carrying all four forms** (Alex's call, 2026-09-05; he knows the
  abstract/concrete distinction and wants the terms used, not paraphrased as "habitually or in
  various directions"):
  Front `<i>Verb of motion</i><br>to go (on foot)`, Back
  `(Abs) ходи́ть / походи́ть<br>(Conc) идти́ / пойти́`. Where the
  abstract verb has a **second perfective with its own sense**, it goes on a third line —
  `(сходи́ть = make one trip there and back)` — because с- forms are commoner than по- ones and
  showing only one teaches the wrong one. Forms that lead independent lives stay on their own
  cards (походи́ть на +a = resemble; сбега́ть = run away; носи́ть = wear; везти́ +d = be lucky).
  **The labels are bracketed and the header is italic for specific reasons** (Alex, 2026-09-08):
  HyperTTS elides bracketed text, so `(Abs)`/`(Conc)` keep the English labels out of the
  recording — the earlier `Abs:`/`Conc:` form was read aloud, and those nine recordings were
  deleted and re-tagged `needs-audio`. The header exists because an English-only Front gives no
  hint that the answer is a four-form set. **Note the elision is indiscriminate**: it will also
  swallow the third-line `(сходи́ть = …)` perfective, so those go unvoiced.
  Two consumers strip the header rather than treat it as gloss —
  `promote_new_cards.py:_content_words()` (else all nine notes share the rare word "motion" and
  report against each other) and `build_drill_vocab.py:clean_front()` (else it prefixes nine
  ru→en lookups). `_headwords()` strips `(Abs)`/`(Conc)` **before** its `startswith("(")`
  annotation test, or all four forms drop out of the duplicate-headword index.
- **History follows the gloss, not the word.** On a merge that widens or changes the sense, keep
  the history only where the survivor asks the question that history answered; otherwise delete
  and let the card start fresh. (Alex's call on переводи́ть, 2026-09-05.)
- **In a marked/unmarked pair, only the marked member states the contrast.** води́ть carries
  "habitually or in various directions" for the pair, so adding "one trip, under way" to вести́
  restates the default and buys nothing.
- **If a merge involves a `Vocab::10000 words` card, the result must end up in `Vocab::10000 words`** (edit that card as the base, or `changeDeck` the survivor into 10K; delete the others).

## Audio rule
Before an edit that would invalidate a card's `[sound:]` recording (changing/correcting the Russian word or its stress), **ask the user whether to delete the recording** — don't silently keep a now-wrong one or delete on your own. If deleting, remove only the `[sound:…]` reference; the orphaned media clears via Tools→Check Media.
- **Whenever a recording is dropped, tag the note `needs-audio` in the same operation.** A list
  of affected cards printed to the terminal is not a record — it was lost within the hour on
  2026-08-31, and the count was wrong (11 reported, 14 actually). The tag is what survives, and
  it is what the HyperTTS batch selects on.
- Audit with `"note:Basic (and reversed card)" -Back:*[sound:* -tag:needs-audio` — should be
  empty. Note the query is **not** a replacement for the tag: it cannot see a *partially*
  recorded numbered multi-sense card (one `[sound:]` present, other senses silent), which is
  why some notes are tagged despite having audio.
- An annotation-only Back edit — `(pf. X)` → `/ X`, a case marker, a Cyrillic/Latin homoglyph
  inside `(+a)` — leaves the word and its stress untouched, so it does **not** invalidate the
  recording. Don't drop audio for those.
- **Cloze notes have their own audio mechanism** (set up 2026-10-06). The Cloze note type has an
  `Audio` field holding one recording per cloze number, each wrapped in its own cloze —
  `{{c1::[sound:a.mp3]}} {{c2::[sound:b.mp3]}}` — and the answer template ends with
  `{{cloze-only:Audio}}`, which renders only the current card's deletion, so exactly one
  recording plays on Show Answer, on every client (ordinary synced media). Generate with the
  add-on action **`generateClozeAudio(noteIds, force=False, dryRun=False)`**
  (`anki_addon/russian_promote/cloze_audio.py`): it speaks each card's hidden text minus the
  prefix cell, through HyperTTS's own objects with the **Back** preset's voice and text
  processing (so it matches the Basic audio), and skips notes that already have audio. It blocks
  Anki's GUI thread while fetching (~2.5 s/note), so call it in batches of ~10 with a client-side
  timeout, and **not while syncing**. Audit: `note:Cloze Audio:` should be empty — a new root or
  near-synonym note needs a `generateClozeAudio` call, not a `needs-audio` tag. Changing a cloze
  word or its stress → clear that note's Audio and regenerate (same ask-first rule as above).

**Cloze cards carry no leech baggage** (Alex, 2026-10-08): they were built as the way to learn
leeched words, so no Cloze / Cloze Aspect / Cloze Sentence note keeps the `leech` tag, a
suspension or an inherited lapse count. When copying scheduling onto a cloze card, set
`lapses` to 0 — a copied 8+ would make Anki re-tag and suspend it on its next lapse.
(2026-10-08: 9 notes untagged, 81 cards unsuspended, 108 lapse counts zeroed; lists in
`tutoring/retired/`.)

**Leech list and release** (Alex, 2026-10-08: many leeches are "words I pretty much know now with
the occasional fail" — treat them as such, don't restructure them). `tutoring/leeches.md` lists
every `tag:leech` note with per-direction state, lapses, pass streak and last fail;
`tutoring/leeches.json` is the same list for the script. **Alex untags the words he knows in the
browser**, then `scripts/leech_release.py` (`--dry-run` first) releases every snapshot note that
lost the tag: Forget all its cards, zero reps/lapses, unsuspend, front of the deck's new queue
(EN→RU cards ahead of RU→EN), so they return as new words over the following weeks at the deck's
rate. It then rewrites the snapshot. **Any untag we do ourselves (recovery rule, restructuring)
must be followed by `--snapshot`**, or the next release run will Forget those words too.
**Standing arrangement (Alex, 2026-10-08):** the 25 leeches left after the restructuring stay
parked for now — enough released words are re-entering the queue over the coming weeks. From time
to time Alex will name some to "unleech": remove the tag, then run `leech_release.py` (it zeroes the
lapses and puts them at the front of the queue). Don't release the rest in bulk unprompted.

## Recovered leeches (FSRS "difficulty hell")
The collection schedules with **FSRS** (revlog `factor` 100–1000 = difficulty ×100; the 1300–2500
`factor` on cards is a pre-FSRS leftover and means nothing now). A card with many old lapses sits at
FSRS difficulty ≈10, and Good answers lower that only slightly — so a word Alex now knows can pass
15+ reviews in a row and still get short intervals. Found 2026-10-08: of 71 unsuspended leech notes,
**41 had every card on ≥6 consecutive passes with no lapse in ≥30 days** (median difficulty 9.7).
Treatment, both together: **remove the `leech` tag** (the tag never clears itself) and **lower FSRS
difficulty to 5** with the add-on action `setFsrsDifficulty(cardIds, difficulty, dryRun)`, which keeps
stability. Only lower cards currently *above* the target — some were already at 1. Save the dry-run
output first (old values); a lapse pushes difficulty back up on its own if a card was misjudged.
Lists: `tutoring/retired/leech-untag-recovered-*.json`, `fsrs-difficulty-reset-*.json`.
**The cause is structural** (found 2026-10-08): the Shared preset's optimised FSRS-6 parameters
have **w7 (mean reversion) = 0.001**, so **Good leaves difficulty unchanged, Again/Hard raise it,
and only Easy lowers it** — difficulty only ratchets up. Same day, 990 non-leech review cards with
D ≥ 8 and ≥ 4 straight passes (no fail in 30 d) were lowered to 5
(`tutoring/retired/fsrs-difficulty-reset-20261008-160735.json`). Alex was advised to press **Easy**
on effortless cards; don't hand-edit w7 (re-optimising overwrites it). Re-run the same query
occasionally — the pile rebuilds itself.
**Judge health, not the lapse total** (Alex, 2026-10-08, prompted by и́ли: 13 lapses, then 11
straight passes to 43d, then suspended by the 2026-08-31 sweep anyway). Applying the same test to
*suspended* cards, as of their last review, found **113 of 248 leech notes healthy** — 106 of them
with a production card the sweep had parked. All 113 were untagged, the 106 unsuspended with
`setDueDate "1-14"` (no `!`, intervals kept) so they don't land as one overdue pile, and FSRS
difficulty lowered to 5 on 180 cards. Before/after: `tutoring/retired/leech-healthy-at-suspension-*.json`.

## Promoting words into today's learning queue
Tag notes `promote` in the Anki browser, then `scripts/promote_new_cards.py` (`--dry-run` /
`--clear-limit` / `--clear-tag` / `--restore <snapshot>` / `--skip-index`).
0. **Pre-promotion gloss index.** Each Front is indexed when written, but nothing checked it
   against what is *in flight* until 2026-09-05, when печа́тать (10K) and распеча́тывать (B1.2)
   were promoted the same day from different decks with both Fronts naming a printer. The run
   now reports promoted Fronts sharing a **rare** English word (document frequency ≤ `MAX_DF`,
   default 8) with another promoted note or a card in circulation, plus Backs repeating a
   Russian headword; same-headword and same-batch hits sort first. It is **advisory** — it
   prints and never blocks. Two things make the output readable rather than a wall of "make"
   and "take": the df cut-off (no stoplist to maintain), and indexing the **bare gloss only** —
   `(…)` and `(cf. …)` are dropped, because on these cards the parentheses hold what *resolves*
   a clash, so навеща́ть "to visit (a person)" still reports against посеща́ть "to visit (a place)". It finds `tag:promote` across **all**
decks and, per deck, does both halves of the job:
1. **Positions.** Per note, the lowest-ord available new card → position **0**, its remaining new
   siblings → position **1**. Untagged new cards start at ≥2 (asserted at runtime; the deck is
   skipped if not), so a limit of *one per note* gathers one card per promoted note and no two
   gathered cards are siblings. **That only keeps untagged words out if the limit is no bigger
   than the number of promoted cards Anki can actually gather** — spare room is filled from
   position 2 downwards. See the gather-time burying rule below. The
   position-1 siblings come up a following day. Old positions snapshot to `scratch/`
   (**`setSpecificValueOfCard` writes with `skip_undo_entry=True` — Anki's undo will not
   bring them back**; `--restore` is the only way back).
2. **Limit.** Sets a **today-only** per-deck limit (`Deck.Normal.new_limit_today`), which
   self-clears at rollover — nothing to reset, no options preset touched.

3. **Tag reaping.** A note loses the `promote` tag once it has **no `is:new` *and* no `is:learn`
   cards left** — i.e. both directions are through the learning steps and into plain review.
   Testing `is:new` alone would strip the tag the moment it was applied to anything already being
   learned; `is:learn` is type-based, so it also covers relearning and suspended-mid-learning
   cards. Both `scripts/promote_new_cards.py:97` and the add-on's `reap_tag` use this rule.
   `is:new` includes buried/suspended cards, so a note whose remaining sibling is merely buried
   keeps its tag. (`--keep-finished-tags` disables; `--clear-tag` is the blunt version — strips the
   tag from *all* matched notes, finished or not.)
   **Never strip the tag by hand from words that haven't been studied yet.** It does two kinds of
   damage: `auto_limit()` then has nothing to count, so those repositioned cards never surface;
   and they become *untagged* new cards at positions 0–1, which trips the leak guard and makes
   the add-on skip that deck for every future batch until they're studied or repositioned.

The limit needs the companion add-on **`anki_addon/russian_promote/`** (symlinked into
`~/Library/Application Support/Anki2/addons21/`; restart Anki after changing it). It attaches
`setNewLimitToday` / `clearNewLimitToday` / `getDeckLimits` / `autoLimitNow` / `peekQueue` onto AnkiConnect's
class on the `profile_did_open` hook — AnkiConnect finds actions by walking its methods for an
`api` attribute, so this needs no fork and survives its updates. Writes go through
`decks.update_dict` (absolute + idempotent), falling back to `extend_limits` (a delta — Custom
Study's mechanism). Without the add-on the script still repositions and just prints the number
to enter by hand.

**Add-ons do not sync — AnkiWeb syncs the collection only.** Each desktop machine needs the
symlink separately (clone this repo, `ln -s <repo>/anki_addon/russian_promote
~/Library/Application\ Support/Anki2/addons21/russian_promote`, restart Anki); `git pull` then
updates both. **iOS/Android cannot run it at all** — AnkiMobile and AnkiDroid have no Python
add-on support. The phone still *honours* a limit stamped by a laptop and synced across (it is
deck data), but it cannot stamp one: on a day no laptop has opened, the phone's deck falls back
to the preset (0/day) and no promoted words appear. Worse, a phone holding a stale deck copy is
the classic way the stamp gets clobbered — see the sync note below.

**The same hooks also set the limits without a command being run**, so a normal day needs none:
`profile_did_open` at startup, **`day_did_change` at the 4am rollover** (Anki's own timer
reschedules itself for each cutoff, so an instance left running for weeks still re-sizes daily),
`state_did_change` → deck list as a catch-up for a rollover the timer slept through (Qt's
monotonic clock doesn't advance while the machine is asleep), and **`sync_did_finish`** (see the
clobbered-limit note below). The pass only counts promoted cards
*already repositioned* to positions 0/1 (tagging alone never raises a limit), **skips a deck
entirely if any untagged new card shares those positions** (the leak guard — tested), and is a
no-op when the same limit is already stamped for `sched.today`. Toggles at the top of the add-on:
`AUTO_LIMIT_ON_STARTUP`, `AUTO_LIMIT_ON_DAY_CHANGE`, `AUTO_LIMIT_ON_SYNC`,
`AUTO_UNTAG_FINISHED`. `autoLimitNow`
triggers the pass on demand; `peekQueue` dumps what the scheduler would hand the reviewer right
now (same `col.sched.get_queued_cards` call `aqt.reviewer` makes — the way to see the real batch,
as opposed to what the positions imply).
- **Every pass appends its reasoning to `scratch/russian_promote.log`** (gitignored; rotates to
  `.log.1` at 512 KB). Anki launched from Finder discards stdout, so this is the only way to
  answer *"why didn't the word I promoted appear today?"* without revlog archaeology. Each pass
  logs a `--- pass (why) day=N` header, then per deck a `basis` line:
  `promoted_at_front / unavailable / blocked / introduced_today / stamped`. **`introduced_today`
  is usually the answer** — the limit is a whole-day allowance and Anki spends it on whatever it
  gathers, including **position-1 siblings of earlier batches**, which are untagged by then and
  so invisible to the sizing. Hit 2026-08-31: экра́н, любова́ться, знако́мство and поздравля́ть
  (all second-direction cards of words promoted 21–29 Aug) took the day's three slots at 08:14,
  so каза́ться — promoted at 16:03 — had nowhere to go. Nothing was mis-sorted; the allowance
  was simply already spent.
- **A promoted card whose sibling is in today's queue will not be gathered, and the limit must not
  count it** (found 2026-08-30). With "bury new siblings" on, Anki drops a new card whose sibling
  is already queued **when it builds the queue** — not when the sibling is answered — and the
  dropped card is left at `queue == 0` in the database, indistinguishable from a gatherable one by
  card state. So a note whose other direction is a **review due today** or **in learning** cannot
  contribute a new card today, whatever its position, and counting it puts the limit above what
  the deck can deliver: Anki fills the gap from the next untagged cards down the list. Both
  `auto_limit()` (`_blocked_notes`) and the script (`blocked_notes`) subtract them, gated on the
  preset's `new.bury`, using one shared search string `BLOCKING_SEARCH` — keep the two copies
  identical. Symptom that led to it: `тесный` (position 15, untagged) appearing in a batch of 10;
  the queue held 3 promoted + 4 untagged.
- Sizing therefore **errs low on purpose**: the batch can come up short (a card buried or
  suspended by hand after the pass runs isn't foreseen), but it does not admit unchosen words.
- **Never call AnkiConnect's `removeDeckConfigId`.** `decks.remove_config()` is the only function in
  `anki/decks.py` that calls `mod_schema(check=True)`; it raises a full-sync confirmation modal, and
  since AnkiConnect serves requests on Anki's GUI thread that **deadlocks Anki** until the dialog is
  dismissed by hand. (`add_config`/`save`/`update_config` are all prompt-free.)
- Don't raise the **Shared** preset's new/day: every deck uses it, so it would open all 80 decks.
  Per-deck rates go in the "This deck" limit. **A promotion stamp is promoted cards + the deck's own
  rate** (`_base_rate()`), since the today-only stamp replaces the deck limit for the day.
- `newCardsIgnoreReviewLimit` is **not** a way around a 0 limit: it is collection-wide and only
  decides whether the *review* limit caps new cards.
- Don't use `setDueDate 0`: it converts new → *review*, skipping the learning steps.
- Cards already buried/suspended won't appear today whatever their position (burying clears at
  rollover); the script reports them rather than pretending otherwise.
- **The today-limit does not survive a sync from a device holding an older copy of that deck**
  (hit 2026-08-29). It lives in the **deck object**, not on the cards, so AnkiWeb's
  last-writer-wins merge can replace `{limit: 22, today: 1681}` with a phone's stale
  `{limit: 0, today: 1678}` — and with no valid stamp the deck falls back to its preset (0/day),
  so the promoted cards silently vanish from the front screen. **Card positions are per-card and
  survive intact**, which is the diagnostic: promoted cards still at 0/1 but nothing showing =
  clobbered limit, not lost work. No "out of sync" warning appears; nothing is corrupted.
  **Sync before promoting.** Repair is now automatic: the add-on's `sync_did_finish` hook
  re-stamps decks whose stamp didn't survive, and leaves alone any deck still stamped for today
  (a live stamp is an allowance partly spent — recomputing it would shrink it below what has
  already been used and retire the day's remaining words). `autoLimitNow` still does it by hand.
  The **first** sync of a session is treated differently, and deliberately: it is the auto-sync at
  profile open, which lands *after* the startup pass (`gui_hooks.profile_did_open()` then
  `maybe_auto_sync_on_open_close`, aqt/main.py:568-569), so on a laptop unused for a day the
  startup pass sized the limit from a pre-merge collection. That one re-runs in full.
- **The limit is an allowance, and it is recomputed from scratch every run.** It does not tick
  down as cards are studied — Anki shows `limit − introduced_today`, so a deck reads 0 new once
  today's introductions reach the number. Meanwhile each fresh `auto_limit()` / script run sizes
  the limit from promoted cards *still in the new queue*, so the figure shrinks as words are
  learnt (10K went 22 → 5 within one session on 2026-08-29). Both together mean a mid-day re-run
  can leave a deck showing 0 even though the morning's limit had headroom. Nothing is lost —
  the cards are repositioned and return at rollover.
- **The promoted queue is finite and self-draining**, which is the point: once the tagged words
  are learnt the recomputed limit is 0, `auto_limit()` writes no limit at all, and the deck's
  preset (0/day) takes over again. It cannot produce an open-ended stream of new cards, so it is
  not the thing to switch off if a review backlog is growing — that lever is on the review side.
- **A limit can also be consumed by cards the script never chose.** Anki counts *all* new cards
  introduced in that deck today against the limit, including any the other device let through, so
  the batch can under-deliver by that many. Check `introduced:1` against `tag:promote` before
  concluding the script mis-sorted something.
  **But `introduced:` over-reports here and cannot be trusted alone** (found 2026-09-05): it keys
  off the earliest **non-manual** revlog row, and a bulk operation on **2024-12-29 13:44** replaced
  the real history of **93 cards** with `manual` (type 4) entries. Those cards report as
  "introduced" the first time they come up for an ordinary review, though they are long-interval
  review cards that never entered the new queue — four did exactly that on 2026-09-05, at
  intervals of 293–332 days, which read as a promoted batch losing four slots to cards nobody
  chose. Tell them apart by `reps` exceeding the revlog row count, or just read
  **`getDeckStats` → `new_count`**, which reports the real remaining allowance.

## Build workflow (per level / lesson)
1. Build the known/filter set: `a.build_known([...decks to exclude...])`. For B2.1 the user chose 10K + B1.1 + B1.2 + RLC (RLC has since been folded into 10K).
2. Extract lesson text with `a.page_text(pdf, start, end)` (both textbook + workbook page ranges from the СОДЕРЖАНИЕ/TOC). Tokenise, lemmatise, drop proper nouns (Name/Surn/Patr/Geox), non-dictionary words (`morph().word_is_known`), grammar meta-terms (case names, деепричастие, приставка…), and anything in the known set.
3. Dedup across lessons (assign each word to its earliest lesson).
4. Curate the survivors (real thematic vocab + idioms; drop grammar-drill items like prefixed motion verbs, and brand names). Author correct spelling/stress/gloss/example from knowledge.
5. `a.add_notes(deck, rows)` — one-by-one, skips Front-duplicate collisions.
   **The guard is on Front only, so it does not catch a word already carded under a different
   English gloss** — and the known-set filter in step 1 only sees decks you pass it. Found
   2026-09-05: of 12 notes in `Vocab::Recent::Nouns`/`::Verbs`, **11 duplicated notes the Точка
   Ру build had added independently** (руга́ть, забира́ть, изгота́вливать, лечи́ть, предпочита́ть,
   эконо́мить, зага́дывать, распеча́тывать, навеща́ть, хро́ника, and подчёркивать on *three*
   notes). None had been studied, so nothing was learned twice, but the collisions were all
   sitting there waiting. **After any build run, check for duplicate Russian headwords, not just
   duplicate Fronts** — destress and compare the first token of Back.

## Drill / tutoring workflow (using the decks, not building them)
This repo is also used to **tutor Alex through Точка Ру grammar** with English→Russian
translation drills. Drill examples should draw **mainly from vocabulary Alex already knows**;
when a sentence must reach beyond it, **gloss the unfamiliar word inline** (English). Drills
**never create or modify Anki cards** — gloss only (distinct from the card-building workflow above).
- **Known set = studied vocab**, i.e. cards that have left the 'new' queue: `deck:Vocab::* -is:new`
  (~3.3k words). Note this differs from `a.build_known()` (which unions *all* notes to filter
  already-carded words); here we want words Alex can *recall*.
- `scripts/build_drill_vocab.py` → regenerates `known_lemmas.txt` (membership set) + `known_vocab.tsv`
  (ru→en, for gloss lookup) at the repo root. **Run at session start** — the studied set grows.
  Also **offer to re-run it occasionally mid-session** (Alex's request, 2026-08-29) — he'd rather be
  nudged than have the caches quietly go stale. Natural moments: after cards get promoted or
  studied, when `check_vocab.py` flags a word he clearly knows, or on a long session. The files are
  gitignored, so a fresh machine always needs a run.
- `scripts/check_vocab.py "…russian…"` → prints content lemmas NOT in the known set (pymorphy3
  lemmatisation + a function-word stoplist). Run the expected Russian answer through it; gloss or
  swap whatever it flags. Aspect pairs can over-gloss (a sentence's сошлись lemmatises to сойтись
  while the card stores сходиться) — harmless; it never hides a genuine unknown.
- **Drill format:** English sentences one at a time → Alex translates → corrections in Russian,
  explanations in English. «ещё N таких» = mini-drill on the last error pattern. Track as
  "Sentence N of 20". Correct-or-typos-only → next sentence immediately.
- **Reference pane** — Alex runs `tail -F scratch/drill-pane.md` in an adjacent tmux pane to
  re-check things without scrolling. During a drill, **append** (`>>`, append-only so `tail -F`
  stays stable; never rewrite the file) the *look-up-able* material to `scratch/drill-pane.md`:
  the grammar-point **summary** when a point/drill begins (Alex usually asks for this first),
  **vocab glosses** (esp. words `check_vocab.py` flags), and standalone **grammar-rule
  explanations**. Keep the interactive exchange — prompts, Alex's answers, corrections — **in the
  session**, not the pane. Use short markdown headers per entry; `scratch/` is gitignored.
- Per-lesson grammar notes live in `grammar/tochka ru/<level>/<lesson>.md` (symlinked into the Obsidian vault; they link to the vault's topic notes, indexed in the vault's folder note `grammar/grammar.md`, rather than repeating them). Evolving tutoring
  state is version-controlled here: `tutoring/progress.md` (unit progress + TODO drills) and
  `tutoring/error-patterns.md` (Alex's recurring mistakes — turn into «ещё N таких» mini-drills).
  Read and update both when tutoring. `tutoring/suspended-backlog.md` lists cards Alex suspended
  as too painful to learn, to be unsuspended **gradually** — don't bulk-unsuspend them.
- **Drills isolate one variable (set 2026-08-22):** keep the non-target part of the sentence
  trivial (vary it — don't reuse an identical clause, that becomes copying); carrier vocab from the studied set
  (`check_vocab.py` the expected answer *before* sending); no incidental adjective agreement,
  case-governed prepositions or aspect choices unless that's the point; **score the target
  separately** from incidental slips. Free-writing tasks are the separate place where everything
  is live at once. **General drills are level-gated:** 5 sentences at one level, 4+ correct moves up
  (A2 → B1 → B2), otherwise repeat the level with fresh sentences; typos alone don't fail a
  sentence. Level definitions in `tutoring/progress.md`.
- **Weekly homework goal (set 2026-08-23):** each week's written task should be reproducible
  **flawlessly by week's end**, drilled by back-translation (English → Russian, repeat until
  correct). The Obsidian homework note holds the final text, an English/Russian table for
  back-translation, and a «Повторение» table of review dates (+1/+3/+7) with first-attempt scores.
  **Open a session with the delayed re-run** before new material — same-session repetition mostly
  tests working memory, and the 2026-08-22 corrections were gone within a day.
- **Level (set 2026-08-22): write at A2, read/study at B2.** Alex's reliable production is short
  declarative sentences; his reach is B1–B2 and that's where errors cluster. Score **corrections per
  sentence, not ambition**; push for shorter sentences (Rule 0); and when assessing, **don't count
  echoes of the prompt as production**. Pre-send checklists in `tutoring/self-check.md`; the working
  approach is spelled out at the top of `tutoring/progress.md`.
- `scripts/export_learning_vocab.py` refreshes the Obsidian folder `Anki learning vocab/` — **automatically after every sync on a laptop** (add-on toggle `AUTO_EXPORT_ON_SYNC`; started as a detached process because it calls AnkiConnect, which runs on the GUI thread; output in `scratch/export_learning_vocab.log`). It lists the **weakest words per group by FSRS stability — 20 verbs, 5 of each other group** (Alex, 2026-11-10: verbs fail ~3× as often; it used to list first-pass learning cards, which with 20 min / 1 h steps was only the day's new words — `--query` still does that), a Roots table of the weakest family rows, and conjugation lines for verbs
  (one note per POS, near-synonym groups given fuller sense-by-sense tables).
- `known_lemmas.txt` / `known_vocab.tsv` are generated caches (gitignored); the `books` symlink
  (→ Proton Drive PDFs) is also gitignored.

## Gotchas
- Interactive shell aliases `gs` → `git status`; use `/opt/homebrew/bin/gs` for Ghostscript.
- **Don't compress the B2.1 PDFs with Ghostscript's `-dPDFSETTINGS` presets.** They convert
  colour, which can't be applied to a page-level CMYK transparency group, so Ghostscript drops
  that page's content and keeps only the watermark. That blanked 50 of the 128 textbook pages
  on 1 Jul 2026, and the B2.1 build read the damaged copy. The source PDFs in
  `Точка Ру/Originals/` were intact (moved to `~/tmp/book-originals/` on 2026-12-24). The 3 Oct replacement used
  `-sColorConversionStrategy=LeaveColorUnchanged -dPassThroughJPEGImages=false` with 150 dpi
  downsampling, followed by a PyMuPDF `save(garbage=4, deflate=True)`, because Ghostscript
  writes mesh shadings uncompressed. After compressing any PDF, compare it with the original
  page by page, both text and a low-dpi render; a blanked page is still a page, so the page
  count stays the same.
- This system's `pdftotext` is the xpdf build and won't display Cyrillic from text layers — verify extraction with PyMuPDF, not pdftotext.
- **`add_notes(deck, rows)` takes rows as TUPLES in `(back, front, example, tags)` order — Back
  first.** Passing dicts does not raise: iterating a dict yields its keys, so the note is created
  with the *field names* as its values (`Front: "Front"`, `Back: "Back"`) and the helper still
  prints `added 1`. Bit us 2026-09-05. It appends the trailing `<br><br>` to Back itself.
- **AnkiConnect 26.x refuses `due` (and `queue`, `type`, `ivl`…) in `setSpecificValueOfCard`**
  ("Use native scheduling commands for protected state"); only factor / reps / lapses / custom data
  remain. New-card positions go through the add-on's **`setNewPositions([[cardId, pos], …])`**
  (helper `a.set_new_positions`), which `promote_new_cards.py`, `leech_release.py` and
  `aspect_reset_production.py` now use. Found 2026-10-20.
- **AnkiConnect card-id arguments must be ints, not strings.** `getReviewsOfCards` given string
  ids returns an empty list per card instead of erroring — indistinguishable from a card with no
  review history, which is exactly the wrong answer when you are investigating history.
- `addNotes` (plural) is atomic and errors if ANY note is a duplicate — always add one-by-one (`add_notes` does this).
- **`is:learn` matches a card's TYPE, not its queue.** A card suspended part-way through its
  learning steps keeps `type=learn` for ever and goes on matching `is:learn`, though it can never
  appear. Any "what am I currently learning" query needs **`-is:suspended`** (and `-is:review`
  to drop relearning cards). Bit us once: the list silently filled with the `needs-audio` batch.
- Normalise Cyrillic by stripping ONLY the stress accent (keep й/ё); NFD-dropping all combining marks corrupts them.

Global background lives in the user memory files `anki_setup.md` and `anki_audio_recordings.md`.
