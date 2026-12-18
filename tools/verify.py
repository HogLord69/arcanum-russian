"""Check the built files against the patch's English: python tools/verify.py

For every file: the same entries in the same order; every field that is not text byte for byte the
patch's; putting the English text back gives the English file exactly (so nothing outside the text
fields moved); no brace or stray control character in a text; a dialogue text on one line.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arctext as T, paths as P


def main():
    bad, n, entries_n = [], 0, 0
    built = P.files(P.OUT)
    for key, path in sorted(P.files(P.skeleton()).items()):
        dlg = key.endswith('.dlg')
        if key not in built:
            bad.append((key, 'not built')); continue
        eng = open(path, 'rb').read(); out = open(built[key], 'rb').read()
        a, ja = T.parse(eng, dlg); b, jb = T.parse(out, dlg)
        n += 1; entries_n += len(a)
        if [e.num for e in a] != [e.num for e in b] or len(ja) != len(jb):
            bad.append((key, 'entries differ')); continue
        back = []
        for x, y in zip(a, b):
            fixed = slice(2, 6) if dlg and x.npc else slice(1, 6) if dlg else slice(1, 1)
            if x.fields[fixed] != y.fields[fixed]:
                bad.append((key, '{%d}: logic changed' % x.num))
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
    for b in bad[:60]:
        print('BAD', *b)
    print('%d files, %d entries checked, %d problems' % (n, entries_n, len(bad)))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
