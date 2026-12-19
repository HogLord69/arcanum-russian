"""Build the Russian text: python tools/build.py

Every file of the skeleton (source/game, the text the installed game reads; without it source/eng) is
kept: its entry numbers, its dialogue logic and every byte outside the text fields stay the patch's. A
text field gets, in this order of trust:

  1. overrides/      translation written by hand (JSON: {"number": "text"} or {"number": ["male", "female"]})
  2. the Multiverse Edition's Russian, found through its own English (source/ame_eng and source/ame_rus
     line up file by file and number by number), only where that English is this very text:
       proved     the same file and number
       moved      the same file, another number (the patch and the Multiverse Edition number some lines apart)
       elsewhere  another file, where every place that English stands has one and the same Russian
       variant    that English stands in several places with different Russian (often the speaker's or
                  the player's sex): the commonest in this file, else the commonest anywhere
       near       the same English but for capitals and punctuation
  3. changed         the Russian of the same file and number although its English is another text: the
                     patch reworded the line. Used, and listed to be read.
     Two files in overrides/ say what a reading of the changed lines came to:
       _read.json   {file key: [numbers]}: the Russian was read against the new English and stands
       _edits.json  {file key: {number: [[old, new], ...]}}: the Russian with these pieces replaced
                    (so the Russian edition's own text is not copied into this repository)
       _seen.json   {file key: [numbers]}: a line found by its text and flagged (a question mark, a
                    number, the length differs) was read and is right: no longer on the review list
     Replies by the player's sex: where the Russian files give a reply one wording for a man and another
     for a woman (Russian verbs and adjectives agree with the speaker) and the patch has one reply for
     both, the build does what those files do: the reply becomes the man's (its sex field 1) and a copy
     of it with the woman's words (sex field 0) is put on the next number, the replies after it in that
     block moved up as far as needed. Nothing else of a line changes, no NPC line is renumbered (other
     lines lead to those), and a block with no room before the next NPC line is left as it was.
     build/report/splits.json says what was added and renumbered; --no-split turns it off.
  4. kept            the Multiverse Edition's own Russian files have this very English, untranslated
                     (labels of the game's innards, a developer's words): left in English as there
  5. the English text, left as it is and counted as not done (todo)

Only a line of the same kind is taken (an NPC's line for an NPC's, a reply for a reply), and only one that
is in Russian. build/report says what each file got; `audit.py` reads the built files themselves.
"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arctext as T, paths as P


def squash(b):
    return re.sub(rb'\s+', b' ', b).strip()


def suspect(eng, rus):
    """Cheap signs that a Russian line is not this English line's translation."""
    e, r = squash(eng), squash(rus)
    why = []
    if (b'?' in e) != (b'?' in r):
        why.append('question')
    if sorted(re.findall(rb'\d+', e)) != sorted(re.findall(rb'\d+', r)):
        why.append('numbers')
    if len(e) >= 25 and not (0.4 <= len(r) / len(e) <= 2.2):
        why.append('length')
    return why


def load_overrides(key):
    """Hand translation for a file: build/generated (drafts a tool made from existing Russian, e.g.
    racedraft.py) under overrides/ (written by hand), which wins."""
    out = {}
    for root in (P.GENERATED, P.OVERRIDES):
        p = P.override_path(key, root)
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                out.update({int(k): v for k, v in json.load(f).items()})
    return out


def encode(s, where, like=b''):
    """An override's text as the file's bytes: line ends as the game's files have them, and the spaces
    the English text has round it kept where the override brings none of its own."""
    s = s.replace('\r\n', '\n').replace('\n', '\r\n')
    try:
        b = s.encode('cp1251')
    except UnicodeEncodeError as e:
        sys.exit('%s: not in CP1251: %r' % (where, s[e.start:e.end]))
    if b'{' in b or b'}' in b:
        sys.exit('%s: a brace in the text' % where)
    if b == b.strip():
        b = re.match(rb'\s*', like).group() + b + re.search(rb'\s*$', like).group()
    return b


def loose(b):
    return re.sub(rb'[^a-z0-9]+', b' ', b.lower()).strip()


def load_notes():
    out = []
    for name in ('_read.json', '_edits.json', '_seen.json'):
        p = os.path.join(P.OVERRIDES, name)
        out.append(json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {})
    return ({k: set(v) for k, v in out[0].items()}, {k: {int(n): e for n, e in v.items()} for k, v in out[1].items()},
            {k: set(v) for k, v in out[2].items()})


def edited(text, edits, used):
    """A Russian field with the pieces replaced; `used` collects the edits that found their piece."""
    t = text.decode('cp1251')
    for i, (old, new) in enumerate(edits):
        if old in t:
            t = t.replace(old, new); used.add(i)
    b = re.sub(rb'  +$', b'', t.encode('cp1251').strip(b' '))
    return re.match(rb'\s*', text).group() + b.lstrip() if text[:1].isspace() else b.lstrip()


def split_replies(data, entries, twins, changes):
    """Add a woman's copy after each reply in `twins` ({number: her Russian}) and renumber the replies
    after it. Returns {'twins': {her number: his new number}, 'renumber': {old: new}} and the numbers left
    unsplit for want of room; adds to `changes`."""
    done = {'twins': {}, 'renumber': {}}; skipped = []
    i = 0
    while i < len(entries):
        j = i + 1
        while j < len(entries) and not entries[j].npc:
            j += 1
        block = entries[i + 1:j] if entries[i].npc else []
        want = [e for e in block if e.num in twins and T.line_of(data, e)]
        if want:
            limit = entries[j].num if j < len(entries) else None
            taken = {e.num for e in entries} - {e.num for e in block}
            while want:  # as many as there is room for, the block's first replies first
                plan, prev = [], entries[i].num
                for e in block:
                    new = max(e.num, prev + 1); prev = new
                    her = None
                    if e in want:
                        her = prev = new + 1
                    plan.append((e, new, her))
                if (limit is None or prev < limit) and not any(n in taken for _, a, b in plan for n in (a, b) if n):
                    break
                skipped.append(want.pop().num)
            if want:
                for e, new, her in plan:
                    if new != e.num:
                        changes.append((e.nspan, str(new).encode())); done['renumber'][e.num] = new
                    if her:
                        a, z = T.line_of(data, e)
                        line = T.rebuild(data[a:z], [((e.nspan[0] - a, e.nspan[1] - a), str(her).encode()),
                                                     ((e.spans[0][0] - a, e.spans[0][1] - a), twins[e.num]),
                                                     ((e.spans[1][0] - a, e.spans[1][1] - a), b'0')])
                        if not line.endswith(b'\n'):
                            line = b'\r\n' + line
                        changes.append((e.spans[1], b'1')); changes.append(((z, z), line))
                        done['twins'][her] = new
        i = j
    return done, skipped


def kind(e, dlg):
    return ('npc' if e.npc else 'pc') if dlg else 'mes'


class Rus:
    """A Russian line of the Multiverse Edition: `m` the entry, `f` its twin said by a woman where the
    Russian files split a reply by the player's sex (else None), `sure` whether the two files' logic put
    it beside its English (else only the number did)."""
    __slots__ = ('m', 'f', 'sure')

    def __init__(self, m, f=None, sure=True):
        self.m, self.f, self.sure = m, f, sure

    text = property(lambda self: self.m.text)
    fields = property(lambda self: self.m.fields)
    num = property(lambda self: self.m.num)
    npc = property(lambda self: self.m.npc)


def units(entries):
    """Entries in file order, a reply for a man and the same reply for a woman after it taken as one:
    [(logic signature, [entries])]. The Russian files split many replies so, for Russian grammar, giving
    the second a number of its own and moving later replies up; their English files do not."""
    out = []
    for e in entries:
        sig = (e.npc, T.norm_logic(e.fields[2:6]))
        if (out and not e.npc and e.fields[1].strip() == b'0' and len(out[-1][1]) == 1
                and out[-1][0] == sig and out[-1][1][0].fields[1].strip() == b'1'):
            out[-1][1].append(e)
        else:
            out.append((sig, [e]))
    return out


def align(eng, rus):
    """English number -> Rus. The two files of a dialogue are laid side by side by their logic (who
    speaks, the test, where it leads, what it does), not by their numbers, which the Russian files
    changed where they split replies. What logic does not place is paired by number, and marked unsure."""
    import difflib
    ue, ur = units(eng), units(rus)
    sm = difflib.SequenceMatcher(None, [u[0] for u in ue], [u[0] for u in ur], autojunk=False)
    out, used = {}, set()
    def pair(xs, ys):
        used.update(id(y) for y in ys)
        if len(xs) == len(ys):
            for x, y in zip(xs, ys):
                out[x.num] = Rus(y)
        elif len(xs) == 1:
            out[xs[0].num] = Rus(ys[0], ys[1])
        else:  # English for each sex, one Russian
            for x in xs:
                out[x.num] = Rus(ys[0])

    marks = lambda b: (sorted(re.findall(rb'@\w+@|\d+|\[', b)), b'?' in b)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            for k in range(i2 - i1):
                pair(ue[i1 + k][1], ur[j1 + k][1])
        elif op == 'replace' and i2 - i1 == j2 - j1:
            # a stretch where the two files' logic differs, as long on one side as on the other: taken
            # in order where the same speakers follow one another and each pair agrees on the names
            # and numbers it holds, its bracketed asides and whether it asks
            if all(ue[i1 + k][0][0] == ur[j1 + k][0][0] for k in range(i2 - i1)):
                for k in range(i2 - i1):
                    xs, ys = ue[i1 + k][1], ur[j1 + k][1]
                    if not T.wordy(xs[0].text) or marks(xs[0].text) == marks(ys[0].text):
                        pair(xs, ys)
    by_num = {y.num: y for y in rus}
    for x in eng:
        y = by_num.get(x.num)
        if x.num not in out and y is not None and id(y) not in used and y.npc == x.npc:
            out[x.num] = Rus(y, sure=False)
    return out


class Source:
    """The Multiverse Edition's two languages: for a file, English number -> (English entry, Rus or
    None); and for an English text, the Russian lines it has, in a file and anywhere."""

    def __init__(self):
        self.files = {}      # match key -> {num: (eng entry, Rus or None)}
        self.in_file = {}    # match key -> {(kind, squashed English): [Rus]}
        self.anywhere = collections.defaultdict(list)
        self.loose_file = {}  # the same two, by the English without capitals and punctuation
        self.loose_any = collections.defaultdict(list)
        self.kept = {}       # match key -> English texts the Russian files themselves leave in English
        eng, rus = P.by_match(P.AME_ENG), P.by_match(P.AME_RUS)
        for mk in eng:
            dlg = '/dlg/' in mk
            el = T.parse(open(eng[mk], 'rb').read(), dlg)[0]
            rl = T.parse(open(rus[mk], 'rb').read(), dlg)[0] if mk in rus else []
            self.kept[mk] = {squash(y.text) for y in rl if T.wordy(y.text) and not T.CYR.search(y.text)}
            if dlg:
                side = align(el, rl)
            else:
                ri = T.index(rl)
                side = {x.num: Rus(ri[x.num]) for x in el if x.num in ri}
            pairs, local, lloc = {}, collections.defaultdict(list), collections.defaultdict(list)
            for x in el:
                y = side.get(x.num)
                if y is not None and not T.CYR.search(y.text):
                    y = None
                pairs[x.num] = (x, y)
                if y is not None and y.sure and T.wordy(x.text):
                    k = (kind(x, dlg), squash(x.text))
                    local[k].append(y); self.anywhere[k].append(y)
                    kl = (k[0], loose(x.text))
                    lloc[kl].append(y); self.loose_any[kl].append(y)
            self.files[mk] = pairs; self.in_file[mk] = local; self.loose_file[mk] = lloc

    @staticmethod
    def one(entries, female):
        """The entry, if all of them say the same Russian (to a man, and to a woman where that is asked)."""
        if not entries:
            return None
        key = lambda y: (squash(y.text), squash(y.fields[1]) if female else b'', squash(y.f.text) if y.f else b'')
        return entries[0] if len({key(y) for y in entries}) == 1 else None

    @staticmethod
    def commonest(entries, female):
        if not entries:
            return None
        key = lambda y: (squash(y.text), squash(y.fields[1]) if female else b'', squash(y.f.text) if y.f else b'')
        best = collections.Counter(key(y) for y in entries).most_common(1)[0][0]
        return next(y for y in entries if key(y) == best)

    def nearest(self, mk, e, dlg, least=0.75):
        """(likeness, English entry, Russian entry) of the line of this file most like e, or None."""
        import difflib
        s = squash(e.text); best = (least, None, None)
        sm = difflib.SequenceMatcher(None, b=s)
        for x, y in self.files.get(mk, {}).values():
            if y is None or not y.sure or not T.wordy(x.text) or kind(x, dlg) != kind(e, dlg):
                continue
            sm.set_seq1(squash(x.text))
            if sm.real_quick_ratio() >= best[0] and sm.quick_ratio() >= best[0]:
                r = sm.ratio()
                if r > best[0] or (r == best[0] and best[1] is None):
                    best = (r, x, y)
        return best if best[1] is not None else None

    def find(self, mk, e, dlg, female):
        """(class, Russian entry) for a skeleton entry, or (None, None)."""
        text = squash(e.text); k = (kind(e, dlg), text)
        pair = self.files.get(mk, {}).get(e.num)
        if pair and pair[1] is not None and pair[1].sure and squash(pair[0].text) == text and kind(pair[0], dlg) == k[0]:
            return 'proved', pair[1]
        y = self.one(self.in_file.get(mk, {}).get(k), female)
        if y is not None:
            return 'moved', y
        y = self.one(self.anywhere.get(k), female)
        if y is not None:
            return 'elsewhere', y
        y = self.commonest(self.in_file.get(mk, {}).get(k), female) or self.commonest(self.anywhere.get(k), female)
        if y is not None:
            return 'variant', y
        kl = (k[0], loose(e.text))
        if kl[1]:
            y = self.commonest(self.loose_file.get(mk, {}).get(kl), female) or self.commonest(self.loose_any.get(kl), female)
            if y is not None:
                return 'near', y
        if pair and pair[1] is not None and kind(pair[0], dlg) == k[0] and T.wordy(pair[0].text):
            return 'changed', pair[1]
        return None, None


def main():
    skel = P.files(P.skeleton())
    src = Source()
    total = collections.Counter()
    read, edits, seen = load_notes()
    per_file, todo, review, splits = {}, {}, {}, {}
    do_split = '--no-split' not in sys.argv
    for key, path in sorted(skel.items()):
        dlg = key.endswith('.dlg')
        data = open(path, 'rb').read()
        entries, _ = T.parse(data, dlg)
        mk = P.match_key(key)
        over = load_overrides(key)
        c = collections.Counter()
        changes = []
        twins = {}
        for e in entries:
            if not T.wordy(e.text):
                c['code'] += 1
                continue
            words = len(e.text.split())
            c['text'] += 1; c['words'] += words
            female = dlg and e.npc and T.wordy(e.fields[1])
            where = '%s {%d}' % (key, e.num)
            if e.num in over:
                o = over[e.num]
                male, fem = (o, o) if isinstance(o, str) else (o[0], o[1])
                changes.append((e.spans[0], encode(male, where, e.text)))
                if female:
                    changes.append((e.spans[1], encode(fem, where, e.fields[1])))
                c['override'] += 1
                continue
            cls, r = src.find(mk, e, dlg, female)
            if cls is None and squash(e.text) in src.kept.get(mk, ()):
                c['kept'] += 1
                continue
            if cls is None:
                c['todo'] += 1; c['todo words'] += words
                todo.setdefault(key, []).append({'n': e.num, 'eng': e.text.decode('cp1252', 'replace')})
                continue
            rtext, rfem = r.text, (r.fields[1] if female and T.CYR.search(r.fields[1]) else r.text)
            if e.num in edits.get(key, ()):
                used = set()
                rtext = edited(rtext, edits[key][e.num], used); rfem = edited(rfem, edits[key][e.num], used)
                if len(used) != len(edits[key][e.num]):
                    sys.exit('%s {%d}: an edit did not find its piece' % (key, e.num))
                cls = 'edited'
            elif cls == 'changed' and e.num in read.get(key, ()):
                cls = 'read'
            c[cls] += 1
            why = suspect(e.text, r.text) if cls not in ('proved', 'read', 'edited') else []
            if e.num in seen.get(key, ()):
                why = []
            elif not r.sure:
                why.append('paired by number only')
            if dlg and not e.npc and not e.fields[1].strip() and (r.f is not None or r.fields[1].strip()):
                c['reply for one sex in the russian'] += 1
                if e.num not in seen.get(key, ()):
                    why.append('sex')
            if cls == 'changed':
                c['changed words'] += words
                pair = src.files[mk][e.num]
                review.setdefault(key, []).append({
                    'n': e.num, 'class': cls, 'why': why, 'eng': e.text.decode('cp1252', 'replace'),
                    'was': pair[0].text.decode('cp1252', 'replace'), 'rus': r.text.decode('cp1251', 'replace')})
            elif why:
                review.setdefault(key, []).append({
                    'n': e.num, 'class': cls, 'why': why, 'eng': e.text.decode('cp1252', 'replace'),
                    'rus': r.text.decode('cp1251', 'replace')})
            changes.append((e.spans[0], rtext))
            if female:
                changes.append((e.spans[1], rfem))
            if (do_split and dlg and not e.npc and not e.fields[1].strip() and r.f is not None
                    and r.m.fields[1].strip() == b'1' and squash(r.f.text) != squash(r.text)):
                twins[e.num] = edited(r.f.text, edits[key][e.num], set()) if e.num in edits.get(key, ()) else r.f.text
        if twins:
            done, skipped = split_replies(data, entries, twins, changes)
            c['replies split by sex'] += len(done['twins']); c['replies not split: no room'] += len(skipped)
            if done['twins']:
                splits[key] = done
                back = {v: k for k, v in done['renumber'].items()}
                his = {back.get(n, n) for n in done['twins'].values()}
                for row in review.get(key, []):  # a split reply is no longer one to look at for its sex
                    if row['n'] in his and 'sex' in row['why']:
                        row['why'].remove('sex')
                review[key] = [row for row in review.get(key, []) if row['why'] or row['class'] == 'changed']
                if not review[key]:
                    del review[key]
        out = os.path.join(P.OUT, *key.split('/')[:-1], os.path.basename(path))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'wb') as f:
            f.write(T.rebuild(data, changes))
        per_file[key] = dict(c)
        total.update(c)
        total['files'] += 1
    total['review'] = sum(len(v) for v in review.values())
    os.makedirs(P.REPORT, exist_ok=True)
    for name, obj in (('files', per_file), ('todo', todo), ('review', review), ('splits', splits), ('total', dict(total))):
        with open(os.path.join(P.REPORT, name + '.json'), 'w', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
    order = ('files', 'text', 'words', 'override', 'proved', 'moved', 'elsewhere', 'variant', 'near', 'read', 'edited', 'changed', 'changed words',
             'kept', 'todo', 'todo words', 'review', 'reply for one sex in the russian', 'replies split by sex', 'replies not split: no room', 'code')
    for k in order:
        if total[k]:
            print('%-34s %d' % (k, total[k]))


if __name__ == '__main__':
    main()
