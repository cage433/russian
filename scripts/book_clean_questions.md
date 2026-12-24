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
- **Short documents (≤ 30 pages) no longer need a TOC or page labels** (pamphlets, single chapters, Ed George's
  *Notes on Capital* per chapter — 108 files renamed `Notes on Capital Vol N Ch NN - George.pdf`). Say if you disagree.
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


- **history/middle east/Hamas - Terrorism, Governance… (Jefferis).pdf** has a corrupt data stream: OCR fails. Fresh copy?
- **history: 3 broken files** (same in Dropbox): *Civilization and Capitalism I* (Braudel) and *Settler Colonialism in the
  Twentieth Century* (Elkins) open with zero pages; *November 1918* (Gerwarth) EPUB isn't a valid zip. Need fresh copies.
- theory/activism/*Non-Violence* (Losurdo) was an EPUB named `.pdf` — extension corrected.
- **economics duplicates?** Mankiw's *Macroeconomics* and *Principles of Microeconomics* are in both `economics/other/` and
  `economics/theory/` (the theory copy of *Principles* renamed "… (theory copy) - Mankiw.pdf" to avoid confusion). Keep one?
- economics: *Monthly Review* issues renamed `Monthly Review YYYY-MM.pdf` (name rule exempted). Hilferding's *Finance
  Capital* had author "Iolanda", *Cambridge Companion to Keynes* "ngooch", Marx's *1844 Manuscripts* "1844" — corrected.

## Not clean yet, by folder (each line says what fails)

Most need a TOC that auto_toc could not build confidently (no parsable contents page, or entries that do not verify);
"labels" = no consistent printed page numbers found. Run /book-toc on these, or exempt them.


### theory (110 clean, 26 not clean yet)
- class/The Professional-Managerial Class - Ehrenreich.pdf: toc; labels
- colonialism/Handbook of Revolutionary Warfare - Nkrumah.pdf: labels
- colonialism/Neo-Colonialism - The Last Stage of Imperialism - Nkrumah.pdf: toc; labels
- colonialism/Nkrumah and the Ghana Revolution - James.pdf: toc; labels
- draper/Karl Marx's Theory of Revolution 1 - The State and Bureaucracy - Draper.pdf: toc
- draper/Karl Marx's Theory of Revolution 2 - The Politics of Social Classes - Draper.pdf: toc
- draper/Karl Marx's Theory of Revolution 3 - The Dictatorship of the Proletariat - Draper.pdf: toc
- draper/Karl Marx's Theory of Revolution 4 - Critique of Other Socialisms - Draper.pdf: toc
- draper/Karl Marx's Theory of Revolution 5 - War and Revolution - Draper.pdf: toc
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

### history (337 clean, 72 not clean yet)
- africa/rodney/How Europe Underdeveloped Africa - Rodney.pdf: labels
- africa/rodney/The Russian Revolution - A View From The Third World.pdf: labels
- ali/The Idea of Communism - Ali.pdf: labels
- capitalism/Capitalism A Global History - Beckert.pdf: labels
- capitalism/Civilization and Capitalism I - The Structure of Everyday Life - Braudel.pdf: meta: no title; meta: no author; text (no OCR layer)
- capitalism/Civilization and Capitalism III - The Perspective of the World - Braudel.pdf: toc
- capitalism/The Brenner Debate - Agrarian Class Structure - Aston.pdf: toc
- colonialism/Settler Colonialism in the Twentieth Century - Elkins.pdf: meta: no title; meta: no author; text (no OCR layer)
- communism/Anton Pannekoek and the Socialism of Workers Self Emancipation - Gerber.pdf: toc
- communism/Who Paid the Piper - Saunders.pdf: toc
- france/A Short History of the French Revolution 1789-1799 - Soboul.pdf: toc
- france/French Revolution, 1787-99 - Soboul.pdf: toc
- france/Strange Defeat - Bloch.pdf: toc
- france/The French Revolution - Mathiez.pdf: toc
- germany/Hitler's Shadow - Nazi War Criminals, U.S. Intelligence, and the Cold War - Breitman.pdf: toc
- germany/November 1918, The German Revolution - Gerwarth.epub: unreadable (FileDataError)
- horne/Class Struggle in Hollywood, 1930-1950 - Horne.pdf: toc; labels
- horne/Cold War in a Hot Zone - Horne.pdf: toc
- horne/Race War! White Supremacy and the Japanese Attack on the British Empire - Horne.pdf: toc
- korea/Everyday Life in the North Korean Revolution, 1945–1950 - Kim.pdf: toc
- marx/Condition of the working class in England - Engels.pdf: labels
- marx/Critique of the Gotha Programme - Marx.pdf: toc
- marx/The Civil War in France, The Paris Commune - Marx.pdf: toc; labels (0% match the printed numbers)
- middle east/Defeat Why They Lost Iraq - Steele.pdf: toc
- middle east/Hamas -Terrorism, Governance, and Its Future in Middle East Politics - Jefferis.pdf: text (no OCR layer)
- other/The Snipers Massacre on the Maidan in Ukraine - Katchanowski.pdf: toc
- slavery/The Making of New World Slavery 1492-1800 - Blackburn.pdf: toc
- slavery/The Many-Headed Hydra - Linebaugh.pdf: labels
- sumption/Vol 1 - Trial by battle.pdf: toc
- sumption/Vol 4 - Cursed Kings.pdf: toc; labels
- uk/anglo-saxon/Britain after Rome - 400-1070 - Fleming.pdf: toc; labels
- uk/anglo-saxon/Gildas - Giles.pdf: toc
- uk/labour party/A History of the British Labour Party - Thorpe.pdf: toc
- uk/labour party/The Labour Party - A Marxist History - Cliff.pdf: toc
- uk/other/English Reformations - Haigh.pdf: labels
- uk/peasants revolt/The Peasants Revolt - Mbeki.pdf: toc; labels
- usa/indigenous/1493 - Uncovering the New World Columbus Created - Mann.pdf: toc; labels
- usa/race/Black Women in White America - Lerner.pdf: toc
- usa/race/The Wages of Whiteness - Roediger.pdf: toc
- ussr/carr/Foundations of a Planned Economy 1926–29 1-1 - Carr.pdf: toc
- ussr/carr/Foundations of a Planned Economy 1926–29 1-2 - Carr.pdf: toc; labels
- ussr/carr/Foundations of a Planned Economy 1926–29 3-2 - Carr, Davies.pdf: toc; labels (0% match the printed numbers)
- ussr/carr/Foundations of a Planned Economy 1926–29 3-3 - Carr.pdf: toc; labels
- ussr/carr/Socialism in One Country 1924–26 1 - Carr.pdf: toc
- ussr/carr/Socialism in One Country 1924–26 2 - Carr.pdf: toc; labels (76% match the printed numbers)
- ussr/carr/Socialism in One Country 1924–26 3-1 - Carr.pdf: toc
- ussr/carr/Socialism in One Country 1924–26 3-2 - Carr.pdf: toc; labels (20% match the printed numbers)
- ussr/carr/The Industrialisation of Soviet Russia 1 1929-30 - Carr.pdf: toc; labels (0% match the printed numbers)
- ussr/carr/The Industrialisation of Soviet Russia 2 - Carr.pdf: toc; labels (0% match the printed numbers)
- ussr/carr/The Industrialisation of Soviet Russia 3 - Carr.pdf: labels (79% match the printed numbers)
- ussr/economics/The Soviets Monetary Experience - Nenovsky.pdf: toc
- ussr/furr/Evidence of Leon Trotsky's Collaboration - Furr.pdf: toc
- ussr/furr/The Fraud of the Dewey Commission - Furr.pdf: toc
- ussr/furr/The Mystery of the Katyn Massacre - Furr.pdf: toc
- ussr/furr/Trotsky's Amalgams - Bessler.pdf: toc; labels
- ussr/lenin/Lenin Rediscovered  - What Is to Be Done In Context - Lih.pdf: toc
- ussr/lenin/Lenin's Political Thought - Harding.pdf: toc
- ussr/other/Is the Red Flag Flying - Szymanski.pdf: toc; labels
- ussr/other/Outline History of the CPSU - Popov.pdf: toc
- ussr/other/Soviet Communism, A New Civilization - Webb.pdf: toc
- ussr/other/The Bolsheviks and the World War - Gankin.pdf: toc
- ussr/other/The Great Conspiracy Against Russia - Sayers.pdf: labels
- ussr/other/The Soviet Union since Stalin - Cohen.pdf: labels (77% match the printed numbers)
- ussr/other/War with Russia - From Putin and Ukraine To Trump and Russiagate - Cohen.pdf: labels
- ussr/revolution/My Reminiscences of the Russian Revolution - Price.pdf: toc
- ussr/revolution/The Russian Revolution 2 - Chamberlin.pdf: labels (0% match the printed numbers)
- ussr/stalin/Another View of Stalin - Martens.pdf: labels
- ussr/stalin/Stalinist Terror - New Perspectives - Getty.pdf: toc
- ussr/stalin/Terror and Democracy in the Age of Stalin - Goldman.pdf: toc; labels (75% match the printed numbers)
- ussr/trials/Report of Court Proceedings 1936 - Trotskyite-Zinovievite Terrorist Centre - USSR.pdf: toc; labels (74% match the printed numbers)
- ussr/trials/Report of Court Proceedings 1937 - Anti-Soviet Trotskyite Centre - USSR.pdf: toc; labels
- ussr/trials/Report of Court Proceedings 1938 - Bloc of Rights and Trotskyites - USSR.pdf: toc

### economics (265 clean, 33 not clean yet)
- Keynes/Keynesianism, Monetarism & the Crisis of the State - Clarke.pdf: toc; labels
- Keynes/Where Keynes Went Wrong - Lewis.pdf: toc; labels
- Marx/The Economic and Philosophical Manuscripts of 1844 - Marx.pdf: labels
- Marx/Theories of Surplus Value 1 - Marx.pdf: toc
- Marx/Theories of Surplus Value 2 - Marx.pdf: toc
- Marx/Theories of Surplus Value 3 - Marx.pdf: toc
- Marx/Wage-Labour and Capital & Value, Price, and Profit - Marx.pdf: labels
- Marx/capital notes/Notes on Capital Vol 2 Ch 21 - George.pdf: toc
- Robinson/The Accumulation of Capital - Robinson.pdf: labels (0% match the printed numbers)
- Sraffa/Production of Commodities by Means of Commodities - Sraffa.pdf: toc; labels
- Sraffa/Sraffa and Leontief Revisited - Emmenegger.pdf: toc
- global south/Imperialism and Unequal Development - Amin.pdf: toc; labels
- global south/The Law of Worldwide Value - Amin.pdf: labels (3% match the printed numbers)
- marxist/Beyond Capital - Meszaros.pdf: toc
- marxist/Capitalist Crises - Britton.pdf: toc
- marxist/Marx's Theory of Crisis - Clarke.pdf: labels
- marxist/Political Economy - A Beginner's Course - Leontiev.pdf: toc
- marxist/Selected Essays on the Dynamics of the Capitalist Economy 1933-1970 - Kalecki.pdf: toc
- marxist/The Capitalist Cycle - Maksakovsky.pdf: labels (60% match the printed numbers)
- marxist/The Economics of Global Turbulence - Brenner.pdf: toc
- marxist/The Economics of Kalecki - Sawyer.pdf: toc; labels
- marxist/The Theory of Capitalist Development - Sweezy.pdf: toc; labels
- marxist/transformation problem/Understanding the Marxian Notion of Exploitation - Samuelson.pdf: toc; labels
- monopoly capital/Dynamics of U.S.Capitalism - Sweezy, Magdoff.pdf: toc
- monopoly capital/Imperialism Without Colonies - Magdoff, Foster.pdf: toc
- monopoly capital/Monopoly Capital - Baran, Sweezy.pdf: toc
- other/Capitalism Hits the Fan - Wolff.pdf: labels
- other/Capitalist Realism - Fisher.pdf: toc; labels
- other/Economic interpretation of the US constitution - Beard.pdf: toc; labels
- other/Empire of Capital - Wood.pdf: toc
- other/Occupy the Economy - Wolff.pdf: labels
- other/Petrodollar Recycling and International Markets - Spiro.pdf: labels (54% match the printed numbers)
- theory/Macroeconomics - Mitchell, Wray.pdf: labels
