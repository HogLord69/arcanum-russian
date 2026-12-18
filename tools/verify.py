"""Check the built files against the patch's English: python tools/verify.py

For every file: the same entries in the same order; every field that is not text byte for byte the
patch's; putting the English text back gives the English file exactly (so nothing outside the text
fields moved); no brace or stray control character in a text; a dialogue text on one line.

Where the build split replies by the player's sex (build/report/splits.json) the built file has more
lines, and it is checked that they are only those: each added line a copy of the reply before it but for
its number, its words and its sex field (0, the reply's own now 1); replies renumbered only within their
block, numbers still rising, no NPC line renumbered; and that with the added lines taken out and the
numbers, sex fields and English put back the file is the patch's, byte for byte.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arctext as T, paths as P


def main():
    bad, n, entries_n, added = [], 0, 0, 0
    built = P.files(P.OUT)
    sp = os.path.join(P.REPORT, 'splits.json')
    splits = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else {}
    for key, path in sorted(P.files(P.skeleton()).items()):
        dlg = key.endswith('.dlg')
        if key not in built:
            bad.append((key, 'not built')); continue
        eng = open(path, 'rb').read(); out = open(built[key], 'rb').read()
        a, ja = T.parse(eng, dlg); b, jb = T.parse(out, dlg)
        n += 1; entries_n += len(a)
        split = splits.get(key, {'twins': {}, 'renumber': {}})
        twins = {int(k): v for k, v in split['twins'].items()}
        renum = {int(k): v for k, v in split['renumber'].items()}
        back = []
        by_num = {e.num: e for e in b}
        for her, his in twins.items():
            x, y = by_num.get(his), by_num.get(her)
            if x is None or y is None or x.npc or y.npc:
                bad.append((key, '{%d}: an added line or its reply is missing' % her)); continue
            if y.fields[2:6] != x.fields[2:6] or y.fields[1].strip() != b'0' or x.fields[1].strip() != b'1' or not T.CYR.search(y.text):
                bad.append((key, '{%d}: an added line is not a copy of its reply for the other sex' % her))
            line = T.line_of(out, y)
            if line is None or b.index(y) != b.index(x) + 1:
                bad.append((key, '{%d}: an added line is not on the line after its reply' % her)); continue
            back.append((line, b''))
        added += len(twins)
        b = [e for e in b if e.num not in twins]
        if [renum.get(e.num, e.num) for e in a] != [e.num for e in b] or len(ja) != len(jb):
            bad.append((key, 'entries differ')); continue
        nums = [e.num for e in T.parse(out, dlg)[0]]
        if twins and (nums != sorted(nums) or len(set(nums)) != len(nums)):
            bad.append((key, 'numbers no longer rise'))
        for x, y in zip(a, b):
            if x.num != y.num:
                if x.npc:
                    bad.append((key, '{%d}: an NPC line renumbered' % x.num))
                back.append((y.nspan, str(x.num).encode()))
            his = dlg and not x.npc and y.num in twins.values()
            fixed = slice(2, 6) if dlg and (x.npc or his) else slice(1, 6) if dlg else slice(1, 1)
            if x.fields[fixed] != y.fields[fixed]:
                bad.append((key, '{%d}: logic changed' % x.num))
            if his:
                if x.fields[1].strip():
                    bad.append((key, '{%d}: a reply that had a sex was split' % x.num))
                back.append((y.spans[1], x.fields[1]))
            texts = (0, 1) if dlg and x.npc else (0,)
            for i in texts:
                t = y.fields[i]
                if dlg and (b'\n' in t or b'\r' in t) and b'\n' not in x.fields[i]:
                    bad.append((key, '{%d}: a line break in the text' % x.num))
                if any(ch < 32 and ch not in (9, 10, 13) for ch in t) or b'\x98' in t:
                    bad.append((key, '{%d}: a character CP1251 has not' % x.num))
                if T.wordy(x.fields[i]) != bool(T.wordy(t) or T.CYR.search(t)):
                    bad.append((key, '{%d}: text became a code or a code text' % x.num))
                back.append((y.spans[i], x.fields[i]))
        if T.rebuild(out, back) != eng:
            bad.append((key, 'bytes outside the text fields changed'))
    for x in bad[:60]:
        print('BAD', *x)
    print('%d files, %d entries checked, %d lines added for the other sex in %d files, %d problems' % (
        n, entries_n, added, len(splits), len(bad)))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
