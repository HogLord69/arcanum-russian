"""Build the Russian text: python tools/build.py

Every file of the skeleton (source/game, the text the installed game reads; without it source/eng) is kept: its entry numbers, its dialogue logic and every byte outside the
text fields stay the patch's. A text field gets, in this order of trust:

  1. overrides/      translation written by hand (JSON: {"number": "text"} or {"number": ["male", "female"]})
  2. source/rus      the Russian line of the same file and number, where it is the same kind of line
                     (an NPC's line or a player's reply) and is in Russian
  3. the English text, left as it is and counted as not done

How far a reused line can be trusted is written to build/report (classes below); `audit.py` reads it.

  proved      the unpatched English equals the patch's English, so the Russian translates this very line
  changed     the patch reworded or added the line: the Russian at that number translates something else
  unchecked   source/vanilla is not there yet (python tools/vanilla.py GAME_FOLDER)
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
    p = P.override_path(key)
    if not os.path.exists(p):
        return {}
    with open(p, encoding='utf-8') as f:
        return {int(k): v for k, v in json.load(f).items()}


def encode(s, where):
    try:
        b = s.encode('cp1251')
    except UnicodeEncodeError as e:
        sys.exit('%s: not in CP1251: %r' % (where, s[e.start:e.end]))
    if b'{' in b or b'}' in b:
        sys.exit('%s: a brace in the text' % where)
    return b


def main():
    eng_files, rus_files = P.files(P.skeleton()), P.by_match(P.RUS)
    van_files = P.by_match(P.VANILLA) if os.path.isdir(P.VANILLA) else None
    total = collections.Counter()
    per_file, todo, review = {}, {}, {}
    for key, path in sorted(eng_files.items()):
        dlg = key.endswith('.dlg')
        data = open(path, 'rb').read()
        entries, _ = T.parse(data, dlg)
        mk = P.match_key(key)
        rus = T.index(T.parse(open(rus_files[mk], 'rb').read(), dlg)[0]) if mk in rus_files else {}
        van = None
        if van_files is not None:
            van = T.index(T.parse(open(van_files[mk], 'rb').read(), dlg)[0]) if mk in van_files else {}
        over = load_overrides(key)
        c = collections.Counter()
        changes = []
        for e in entries:
            if not T.wordy(e.text):
                c['code'] += 1
                continue
            c['text'] += 1
            c['words'] += len(e.text.split())
            female = dlg and e.npc and T.wordy(e.fields[1])
            where = '%s {%d}' % (key, e.num)
            if e.num in over:
                o = over[e.num]
                male, fem = (o, o) if isinstance(o, str) else (o[0], o[1])
                changes.append((e.spans[0], encode(male, where)))
                if female:
                    changes.append((e.spans[1], encode(fem, where)))
                c['override'] += 1
                continue
            r = rus.get(e.num)
            if r is None or not T.CYR.search(r.text) or (dlg and r.npc != e.npc):
                c['todo'] += 1
                c['todo words'] += len(e.text.split())
                why = 'no russian line' if r is None else 'not russian' if not T.CYR.search(r.text) else 'other kind of line'
                todo.setdefault(key, []).append({'n': e.num, 'why': why, 'eng': e.text.decode('cp1252', 'replace')})
                continue
            if van is None:
                cls = 'unchecked'
            elif e.num in van and squash(van[e.num].text) == squash(e.text):
                cls = 'proved'
            else:
                cls = 'changed'
            c[cls] += 1
            why = suspect(e.text, r.text)
            if dlg and T.norm_logic(r.logic) != T.norm_logic(e.logic):
                c['logic differs in rus'] += 1
                if cls != 'proved':
                    why.append('logic')
            if dlg and not e.npc and r.fields[1].strip() and not e.fields[1].strip():
                c['reply gendered in rus only'] += 1
            if cls == 'changed' or why:
                c['review'] += 1
                review.setdefault(key, []).append({
                    'n': e.num, 'class': cls, 'why': why, 'eng': e.text.decode('cp1252', 'replace'),
                    'rus': r.text.decode('cp1251', 'replace'),
                    'vanilla': van[e.num].text.decode('cp1252', 'replace') if van and e.num in van and cls == 'changed' else None})
            changes.append((e.spans[0], r.text))
            if female:
                rf = r.fields[1] if T.CYR.search(r.fields[1]) else r.text
                changes.append((e.spans[1], rf))
        out = os.path.join(P.OUT, *key.split('/')[:-1], os.path.basename(path))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'wb') as f:
            f.write(T.rebuild(data, changes))
        per_file[key] = dict(c)
        total.update(c)
        total['files'] += 1
        if mk not in rus_files:
            total['files with no russian'] += 1
    os.makedirs(P.REPORT, exist_ok=True)
    for name, obj in (('files', per_file), ('todo', todo), ('review', review), ('total', dict(total))):
        with open(os.path.join(P.REPORT, name + '.json'), 'w', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
    order = ('files', 'files with no russian', 'text', 'words', 'override', 'proved', 'changed', 'unchecked',
             'todo', 'todo words', 'review', 'logic differs in rus', 'reply gendered in rus only', 'code')
    for k in order:
        if total[k]:
            print('%-28s %d' % (k, total[k]))


if __name__ == '__main__':
    main()
