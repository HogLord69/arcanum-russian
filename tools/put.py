"""Add hand translations to overrides/: python tools/put.py FILE.json

FILE.json: {"data/dlg/01009": {"90": "text" | ["to a man", "to a woman"], ...}, "data/mes/spell": {...}}.
Each is merged into that file's overrides JSON (a number given again replaces the old text).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths as P


def main():
    data = json.load(open(sys.argv[1], encoding='utf-8'))
    n = 0
    for stem, items in data.items():
        p = os.path.join(P.OVERRIDES, *stem.split('/')) + '.json'
        old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
        old.update({str(int(k)): v for k, v in items.items()})
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(dict(sorted(old.items(), key=lambda kv: int(kv[0]))), f, ensure_ascii=False, indent=1)
        n += len(items)
    print('%d lines into %d files' % (n, len(data)))


if __name__ == '__main__':
    main()
