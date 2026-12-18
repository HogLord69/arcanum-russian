"""What is left: python tools/audit.py [--files N] [FILE-REGEX]

Read from the built files themselves: every text of the patch's English and whether the built file has
Russian there. Then the build's own report: lines to translate, lines to look over.
"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arctext as T, paths as P


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    top = int(sys.argv[sys.argv.index('--files') + 1]) if '--files' in sys.argv else 15
    if '--files' in sys.argv:
        args = [a for a in args if a != str(top)]
    want = re.compile(args[0], re.I) if args else None
    built = P.files(P.OUT)
    tot = collections.Counter(); left = collections.Counter()
    for key, path in sorted(P.files(P.skeleton()).items()):
        if want and not want.search(key):
            continue
        dlg = key.endswith('.dlg'); kind = 'dialogue' if dlg else 'messages'
        a = T.parse(open(path, 'rb').read(), dlg)[0]
        b = T.index(T.parse(open(built[key], 'rb').read(), dlg)[0]) if key in built else {}
        for e in a:
            if not T.wordy(e.text):
                continue
            tot[kind] += 1
            if e.num in b and T.CYR.search(b[e.num].text):
                tot[kind + ' russian'] += 1
            else:
                left[key] += 1
    for kind in ('dialogue', 'messages'):
        if tot[kind]:
            print('%-9s %6d of %6d lines in Russian (%.1f%%), %d left' % (
                kind, tot[kind + ' russian'], tot[kind], 100.0 * tot[kind + ' russian'] / tot[kind],
                tot[kind] - tot[kind + ' russian']))
    print('files with lines left: %d; the most:' % len(left))
    for key, n in left.most_common(top):
        print('  %5d  %s' % (n, key))
    rp = os.path.join(P.REPORT, 'total.json')
    if os.path.exists(rp) and not want:
        t = json.load(open(rp, encoding='utf-8'))
        print('build report:', ', '.join('%s %s' % (k, t[k]) for k in (
            'override', 'proved', 'moved', 'elsewhere', 'variant', 'near', 'changed', 'todo', 'review') if t.get(k)))


if __name__ == '__main__':
    main()
