#!/usr/bin/env python3
"""Build a Russian-English StarDict dictionary for the Boox from kaikki.org's
Wiktionary extract (https://kaikki.org/dictionary/Russian/).

Each article: stressed headword + gender / aspect (and aspect partners), the
senses (raw_glosses, which keep labels and government), and a compact set of
forms (noun case lines, verb present/future, past, imperative, participles;
adjective nominatives, short forms, comparative).

Lookup: every inflected form is indexed stressed, unstressed, with ё → е and
capitalised, since the Boox dictionary matches exactly and book text has no
stress marks. Form-of stub entries (фотографиями = "instrumental plural of …")
become aliases of their lemma rather than articles of their own.

  scripts/build_boox_dict.py <kaikki.jsonl> <out_dir> [--name "RU-EN Wikt+"] [--only w1,w2,…]

Writes <out_dir>/<name>/<name>.{ifo,idx,dict,syn}; .dict is uncompressed (no
dictzip here, and a plain gzip .dict.dz is not dictzip).
"""
import argparse, html, json, os, re, struct, sys
from collections import defaultdict

ACC = ('́', '̀')
PRE_REFORM = re.compile(r'[ѣіѳѵІѢѲѴ̈]|ъ(?=$|[ \-])')
SKIP_TAGS = {'dated', 'romanization', 'table-tags', 'inflection-template', 'class',
             'alternative', 'error-unknown-tag', 'obsolete', 'archaic', 'pre-reform'}
INFL = {'nominative', 'genitive', 'dative', 'accusative', 'instrumental', 'prepositional',
        'locative', 'vocative', 'partitive', 'present', 'past', 'future', 'imperative',
        'infinitive', 'participle', 'short-form', 'comparative', 'superlative', 'canonical'}
CASES = [('nominative', 'N'), ('accusative', 'A'), ('genitive', 'G'), ('dative', 'D'),
         ('instrumental', 'I'), ('prepositional', 'P')]   # English-grammar order (Alex)
PERSONS = [('first-person', 'singular'), ('second-person', 'singular'), ('third-person', 'singular'),
           ('first-person', 'plural'), ('second-person', 'plural'), ('third-person', 'plural')]


def unstress(s):
    for a in ACC:
        s = s.replace(a, '')
    return s


def mono(s):
    """Drop the stress mark from single-syllable words (дру́г -> друг)."""
    words = s.split(' ')
    return ' '.join(unstress(w) if len(re.findall('[аеёиоуыэюяАЕЁИОУЫЭЮЯ]', w)) <= 1 else w for w in words)


def variants(s):
    v = {s, unstress(s)}
    v |= {x.replace('ё', 'е').replace('Ё', 'Е') for x in v}
    v |= {x[:1].upper() + x[1:] for x in v}
    return {x for x in v if x}


def good_forms(e):
    out = []
    for f in e.get('forms', []):
        form, tags = f.get('form', ''), set(f.get('tags') or [])
        if not form or form in ('-', '—') or tags & SKIP_TAGS:
            continue
        if re.search(r'[ъѣіѳѵ]$|[ѣіѳѵ]', form):          # pre-reform spelling
            continue
        if re.search(r'[A-Za-z]', unstress(form)):        # untagged romanisation
            continue
        form = re.sub(r'\s*[¹²³⁴⁵⁶⁷⁸⁹⁰]+$', '', form)          # него́ ² -> него́
        out.append((mono(form), tags))
    return out


def pick(forms, need, avoid=()):
    seen = []
    for form, tags in forms:
        if need <= tags and not (tags & set(avoid)) and form not in seen:
            seen.append(form)
    return ', '.join(seen)


def head_info(e):
    """'соба́ка • (sobáka) f anim (genitive …)' -> ('соба́ка', 'f anim')."""
    for h in e.get('head_templates', []):
        exp = h.get('expansion') or ''
        m = re.match(r'(.+?) • \([^)]*\)\s*(.*)$', exp)
        if m:
            rest = m.group(2)
            depth, cut = 0, len(rest)
            for i, ch in enumerate(rest):           # stop at the first top-level '('
                if ch == '(' and depth == 0:
                    cut = i
                    break
            return m.group(1).strip(), rest[:cut].strip()
    canon = next((f['form'] for f in e.get('forms', []) if 'canonical' in (f.get('tags') or [])), e['word'])
    return canon, ''


def _td(x, extra=''):
    return f'<td{extra} style="padding:2px 6px">&nbsp;{x or "—"}&nbsp;</td>'


def _th(x, extra=''):
    return f'<td{extra} style="padding:2px 6px">&nbsp;<b>{x}</b>&nbsp;</td>'


def _table(rows):
    return '<table border="1" cellpadding="4" style="border-collapse:collapse">' + ''.join(rows) + '</table>'


def personal_column(e, forms):
    """Personal-pronoun entries (я, он, себя…) each carry the whole table, every
    person, in a fixed order per case.  Return this pronoun's own (label, forms)
    per case, or None.  Slots = runs of consecutive forms with the same tags
    (его́ / него́ share one slot); the entry's slot is found in the nominative,
    себя by its 'reflexive' tag (its nominative is '-', dropped)."""
    pf = [(f, t) for f, t in forms if 'personal' in t]
    if not pf:
        return None
    bycase = defaultdict(list)
    for f, t in pf:
        case = next((c for c, _ in CASES if c in t), None)
        if not case:
            continue
        lst = bycase[case]
        if lst and lst[-1][0] == t:
            lst[-1][1].append(f)
        else:
            lst.append((t, [f]))
    w = e['word']
    GEN = {'masculine', 'neuter', 'feminine'}
    sig = lambda t, case: frozenset(t - {case, 'personal', 'pronoun'})
    if w == 'себя':
        S, k = frozenset({'reflexive'}), 0
    else:
        nom = bycase.get('nominative', [])
        i = next((i for i, (t, fs) in enumerate(nom) if any(unstress(x) == w for x in fs)), None)
        if i is None:
            return None
        S = sig(nom[i][0], 'nominative')
        k = sum(1 for t, _ in nom[:i] if sig(t, 'nominative') == S)   # я before мы
    def matches(x):          # oblique его́ is tagged masculine+neuter: superset by gender only
        return x == S or (S & GEN and x >= S and x - S <= GEN)
    def pick_slot(lst, case):
        cand = [fs for t, fs in lst if matches(sig(t, case))]
        return cand[k] if k < len(cand) else None
    col = []
    for case, c in CASES:
        fs = pick_slot(bycase.get(case, []), case)
        if fs:
            col.append((c, ', '.join(dict.fromkeys(fs))))
    return col or None


def adj_table(tab):
    """m | n | f | pl by case, like Wiktionary's ru-decl-adj (N A G D I P order)."""
    G = (('masculine', 'm'), ('neuter', 'n'), ('feminine', 'f'), ('plural', 'pl'))
    rows = [ '<tr><td></td>' + ''.join(_th(lab) for _, lab in G) + '</tr>' ]
    def cells(case, avoid=()):
        return [pick(tab, {case, g}, avoid) for g, _ in G]
    nom = cells('nominative', ('accusative',))
    rows.append('<tr>' + _th('N') + ''.join(_td(x) for x in nom) + '</tr>')
    anim = [pick(tab, {'accusative', 'animate', 'masculine'}), pick(tab, {'accusative', 'neuter'}),
            pick(tab, {'accusative', 'feminine'}), pick(tab, {'accusative', 'animate', 'plural'})]
    inan = [pick(tab, {'accusative', 'inanimate', 'masculine'}), pick(tab, {'accusative', 'inanimate', 'plural'})]
    if any(inan):
        rows.append('<tr>' + _th('A anim') + _td(anim[0]) + _td(anim[1], ' rowspan="2"')
                    + _td(anim[2], ' rowspan="2"') + _td(anim[3]) + '</tr>')
        rows.append('<tr>' + _th('A inan') + _td(inan[0]) + _td(inan[1]) + '</tr>')
    else:
        rows.append('<tr>' + _th('A') + ''.join(_td(x) for x in cells('accusative')) + '</tr>')
    for case, c in CASES[2:]:
        rows.append('<tr>' + _th(c) + ''.join(_td(x) for x in cells(case)) + '</tr>')
    short = [pick(tab, {'short-form', g}) for g, _ in G]
    if any(short):
        rows.append('<tr>' + _th('short') + ''.join(_td(x) for x in short) + '</tr>')
    out = _table(rows)
    extra = []
    for tag in ('comparative', 'superlative'):
        w = pick(tab, {tag})
        if w:
            extra.append(f'<b>{tag}</b> {w}')
    return out + ('<br>' + '<br>'.join(extra) if extra else '')


def forms_html(e, forms):
    pos, lines = e['pos'], []
    tab = [(f, t) for f, t in forms if 'canonical' not in t]
    col = personal_column(e, tab)
    if col:
        return _table('<tr>' + _th(c) + _td(x) + '</tr>' for c, x in col)
    adj_like = pos not in ('noun', 'name', 'verb') and any(
        {'feminine', case} <= t for _, t in tab for case in ('nominative', 'genitive'))
    if adj_like:
        return adj_table(tab)
    if pos != 'verb' and any('instrumental' in t for _, t in tab):
        if not any(t & {'singular', 'plural'} for _, t in tab):     # кто, сорок: no number tags
            tab = [(f, t | {'singular'}) for f, t in tab]
        rows = []
        for case, c in CASES:
            sg = pick(tab, {case, 'singular'}, ('vocative',))
            pl = pick(tab, {case, 'plural'}, ('vocative',))
            if sg or pl:
                rows.append((c, sg, pl))
        if rows:
            has_sg = any(r[1] for r in rows); has_pl = any(r[2] for r in rows)
            pad = lambda x: f'<td style="padding:2px 6px">&nbsp;{x}&nbsp;</td>'   # Boox ignores cellpadding
            if pos not in ('noun', 'name') and not has_pl:     # кто, сорок: no sg/pl header
                return _table('<tr>' + _th(c) + _td(sg) + '</tr>' for c, sg, _ in rows)
            head = '<tr><td></td>' + (pad('<b>sg</b>') if has_sg else '') + (pad('<b>pl</b>') if has_pl else '') + '</tr>'
            body = ''.join('<tr>' + pad(f'<b>{c}</b>') + (pad(sg) if has_sg else '')
                           + (pad(pl) if has_pl else '') + '</tr>' for c, sg, pl in rows)
            return f'<table border="1" cellpadding="4" style="border-collapse:collapse">{head}{body}</table>'
    elif pos == 'verb':
        # Laid out like Wiktionary's ru-conj table.
        td = lambda x, extra='': f'<td{extra} style="padding:2px 6px">&nbsp;{x or "—"}&nbsp;</td>'
        th = lambda x, extra='': f'<td{extra} style="padding:2px 6px">&nbsp;<b>{x}</b>&nbsp;</td>'
        tr = lambda *cells: '<tr>' + ''.join(cells) + '</tr>'
        # An empty thin row between sections: with border=1 it draws as a double line,
        # which survives a renderer that ignores CSS borders.
        gap = '<tr><td colspan="3" style="height:3px;padding:0;font-size:2px"></td></tr>'
        pres = [pick(tab, {p, n, 'present'}) for p, n in PERSONS]
        fut = [pick(tab, {p, n, 'future'}) for p, n in PERSONS]
        if not any(pres) and not any(fut):
            return ''
        cols = [(lab, f) for lab, f in (('present', pres), ('future', fut)) if any(f)]
        span = f' colspan="{len(cols)}"' if len(cols) > 1 else ''
        rows = [tr(th('infinitive'), td(pick(tab, {'infinitive'}), span))]
        rows.append(gap)
        rows.append(tr(th('participles'), th('present'), th('past')))
        for kind in ('active', 'passive', 'adverbial'):
            rows.append(tr(th(kind), td(pick(tab, {kind, 'present', 'participle'})),
                           td(pick(tab, {kind, 'past', 'participle'}))))
        rows.append(gap)
        rows.append(tr(th(''), *[th(lab) for lab, _ in cols]))
        for i, who in enumerate(('я', 'ты', 'он / она́ / оно́', 'мы', 'вы', 'они́')):
            rows.append(tr(th(who), *[td(f[i]) for _, f in cols]))
        rows.append(gap)
        rows.append(tr(th('imperative'), th('singular'), th('plural')))
        rows.append(tr(th(''), td(pick(tab, {'imperative', 'singular'})),
                       td(pick(tab, {'imperative', 'plural'}))))
        rows.append(gap)
        rows.append(tr(th('past'), th('singular'), th('plural')))
        pl = pick(tab, {'past', 'plural'})
        for j, (g, lab) in enumerate((('masculine', 'm (я, ты, он)'), ('feminine', 'f (я, ты, она́)'),
                                      ('neuter', 'n (оно́)'))):
            cells = [th(lab), td(pick(tab, {g, 'past', 'singular'}))]
            if j == 0:
                cells.append(td(pl, ' rowspan="3"'))
            rows.append(tr(*cells))
        return f'<table border="1" cellpadding="4" style="border-collapse:collapse">{"".join(rows)}</table>'
    return '<br>'.join(lines)


def article(e):
    forms = good_forms(e)
    head, info = head_info(e)
    partners = [f for f, t in forms if t & {'perfective', 'imperfective'} and 'canonical' not in t
                and not t & INFL]
    head = mono(head)
    hdr = f'<b>{html.escape(head)}</b> <i>{e["pos"]}{(" · " + html.escape(info)) if info else ""}</i>'
    if partners and e['pos'] == 'verb':
        other = 'pf' if 'impf' in info.split() else 'impf'
        # bword:// is the StarDict convention for a link to another headword.
        hdr += f' · {other} ' + ', '.join(f'<a href="bword://{html.escape(unstress(p))}">{html.escape(p)}</a>'
                                          for p in dict.fromkeys(partners))
    senses = []
    for s in e.get('senses', []):
        g = (s.get('raw_glosses') or s.get('glosses') or [''])[0]
        if g and g not in senses:
            senses.append(g)
    if not senses:
        return None
    body = hdr + '<ol>' + ''.join(f'<li>{html.escape(g)}</li>' for g in senses) + '</ol>'
    fh = forms_html(e, forms)
    if fh.startswith('<table'):
        fh = '<br>' + fh                  # blank line before the declension table
    return body + fh if fh else body


def is_stub(e):
    ss = e.get('senses') or []
    return bool(ss) and all(s.get('form_of') or 'form-of' in (s.get('tags') or []) for s in ss)


# ' (delítʹ)' after a Russian word: Wiktionary's transliteration, clutter on the Boox.
TRANSLIT = re.compile("(?<=[А-Яа-яЁё\u0301\u0300]) \\([A-Za-z\u00C0-\u024Fʹʺ' -]+\\)")
CYR_WORD = re.compile('[А-Яа-яЁё][А-Яа-яЁё\u0301\u0300-]*')


def linkify(piece, self_word, heads):
    """Link Russian words in the definitions (<ol>) and 'also:' lines to their
    own entries, e.g. 'passive of дели́ть'. Header and forms tables untouched."""
    def words(text):
        def sub(m):
            t = m.group(0); key = unstress(t)
            if key != self_word and key in heads:
                return f'<a href="bword://{key}">{t}</a>'
            return t
        return CYR_WORD.sub(sub, text)

    def region(m):
        parts = re.split(r'(<[^>]+>)', m.group(0))
        return ''.join(x if x.startswith('<') else words(x) for x in parts)

    if piece.startswith('<i>also:</i>'):
        return region(re.match(r'.*', piece, re.S))
    return re.sub(r'<ol>.*?</ol>', region, piece, flags=re.S)


def sd_key(b):
    return (b.lower(), b)          # g_ascii_strcasecmp, then strcmp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('jsonl'); ap.add_argument('out_dir')
    ap.add_argument('--name', default='RU-EN Wikt+')
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    only = set(a.only.split(',')) if a.only else None

    articles = defaultdict(list)          # headword -> [html]
    aliases = defaultdict(set)            # alias form -> {headword}
    stubs = []                            # (form, [lemma words])
    with open(a.jsonl, encoding='utf-8') as fh:
        for line in fh:
            try:
                e = json.loads(line)
            except ValueError:
                continue                  # partial last line while downloading
            if e.get('lang_code') != 'ru':
                continue
            w = e.get('word', '')
            if PRE_REFORM.search(w):
                continue
            if is_stub(e):
                lem = [unstress(fo['word']) for s in e['senses'] for fo in (s.get('form_of') or []) if fo.get('word')]
                glosses = [(s.get('raw_glosses') or s.get('glosses') or [''])[0] for s in e['senses']]
                # a participle / superlative entry has its own declension: изображены, важнейшего
                sforms = [f for f, t in good_forms(e) if t & INFL and ' ' not in f]
                stubs.append((w, head_info(e)[0], lem, glosses, sforms))
                continue
            if only is not None and w not in only:
                continue
            art = article(e)
            if not art:
                continue
            articles[w].append(art)
            gf = good_forms(e)
            col = personal_column(e, gf)
            if col:                        # not the other persons' forms
                for _, x in col:
                    for form in x.split(', '):
                        aliases[form].add(w)
                continue
            for form, tags in gf:
                if tags & INFL and ' ' not in form:
                    aliases[form].add(w)

    also = defaultdict(list)
    for w, stressed, lems, glosses, sforms in stubs:
        for lem in lems:
            if lem in articles:
                aliases[w].add(lem); aliases[stressed].add(lem)
                for f in sforms:
                    aliases[f].add(lem)
        if w in articles:                 # сорока (magpie) is also gen. of сорок
            for g in glosses:
                if g and g not in also[w]:
                    also[w].append(g)
    for w, gs in also.items():
        articles[w].append('<i>also:</i> ' + '; '.join(html.escape(g) for g in gs))

    heads = sorted(articles, key=lambda w: sd_key(w.encode()))
    pos = {w: i for i, w in enumerate(heads)}
    d = os.path.join(a.out_dir, a.name); os.makedirs(d, exist_ok=True)
    base = os.path.join(d, a.name)
    idx = bytearray()
    with open(base + '.dict', 'wb') as df:
        off = 0
        for w in heads:
            data = '<hr>'.join(linkify(TRANSLIT.sub('', x), w, pos) for x in articles[w]).encode()
            df.write(data)
            idx += w.encode() + b'\0' + struct.pack('>II', off, len(data))
            off += len(data)
    open(base + '.idx', 'wb').write(idx)

    syn = set()
    for form, ws in aliases.items():
        for v in variants(form):
            for w in ws:
                if v != w:
                    syn.add((v.encode(), pos[w]))
    for w in heads:                       # capitalised / ё→е headwords
        for v in variants(w):
            if v != w and v not in pos:
                syn.add((v.encode(), pos[w]))
    syn = sorted(syn, key=lambda e: (sd_key(e[0]), e[1]))
    with open(base + '.syn', 'wb') as sf:
        for v, i in syn:
            sf.write(v + b'\0' + struct.pack('>I', i))
    open(base + '.ifo', 'w', encoding='utf-8').write(
        "StarDict's dict ifo file\nversion=3.0.0\n"
        f"bookname={a.name}\nwordcount={len(heads)}\nsynwordcount={len(syn)}\n"
        f"idxfilesize={len(idx)}\nsametypesequence=h\n"
        "author=Wiktionary contributors (via kaikki.org)\n"
        "description=CC BY-SA. Built by scripts/build_boox_dict.py\n")
    print(f'{len(heads)} headwords, {len(syn)} lookup forms -> {d}')


if __name__ == '__main__':
    main()
