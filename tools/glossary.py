"""How the Russian renders a name or a term: python tools/glossary.py TERM [TERM ...] [-n 2]

For each term (a regex, capitals ignored) the shortest English lines of the Multiverse Edition that have it,
with their Russian. To keep hand translation in the words the rest of the text uses.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arctext as T, paths as P, build as B


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    args = sys.argv[1:]; n = 2
    if '-n' in args:
        n = int(args[args.index('-n') + 1]); del args[args.index('-n'):args.index('-n') + 2]
    src = B.Source()
    rows = []
    for mk, pairs in src.files.items():
        for num, (x, y) in pairs.items():
            if y is not None:
                rows.append((B.squash(x.text).decode('cp1252', 'replace'), B.squash(y.text).decode('cp1251', 'replace')))
    rows.sort(key=lambda r: len(r[0]))
    for term in args:
        pat = re.compile(term, re.I); seen = set(); k = 0
        print('== ' + term)
        for e, r in rows:
            if pat.search(e) and r not in seen:
                seen.add(r); print('   %s\n     -> %s' % (e[:150], r[:170])); k += 1
                if k >= n:
                    break


if __name__ == '__main__':
    main()
