"""Worksheets for the hand work: python tools/worksheet.py -> build/work/*.json

similar.json  every line still English that has a near twin in the Multiverse Edition's English (same
              file, same kind of line, at least 0.75 alike): the patch's English, the twin's English, the
              twin's Russian (to a man and, for an NPC's line, to a woman).
new.json      every line still English with nothing near: only its English.
Both keyed by file, each item with its number. What comes of them is written into overrides/.
"""
import difflib, json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arctext as T, paths as P, build as B


def main():
    src = B.Source()
    todo = json.load(open(os.path.join(P.REPORT, 'todo.json'), encoding='utf-8'))
    skel = P.files(P.skeleton())
    similar, new = {}, {}
    for key, items in sorted(todo.items()):
        dlg = key.endswith('.dlg'); mk = P.match_key(key)
        ents = T.index(T.parse(open(skel[key], 'rb').read(), dlg)[0])
        cands = [(x, y) for x, y in src.files.get(mk, {}).values() if y is not None and T.wordy(x.text)]
        for it in items:
            e = ents[it['n']]; s = B.squash(e.text); best = (0.0, None)
            sm = difflib.SequenceMatcher(None, b=s)
            for x, y in cands:
                if B.kind(x, dlg) != B.kind(e, dlg):
                    continue
                sm.set_seq1(B.squash(x.text))
                if sm.real_quick_ratio() > best[0] and sm.quick_ratio() > best[0]:
                    r = sm.ratio()
                    if r > best[0]:
                        best = (r, (x, y))
            female = dlg and e.npc and T.wordy(e.fields[1])
            row = {'n': e.num, 'eng': s.decode('cp1252', 'replace')}
            if female and B.squash(e.fields[1]) != s:
                row['eng_f'] = B.squash(e.fields[1]).decode('cp1252', 'replace')
            if dlg:
                row['kind'] = 'npc' if e.npc else 'pc'
            if best[0] >= 0.75:
                x, y = best[1]
                row.update(was=B.squash(x.text).decode('cp1252', 'replace'), rus=B.squash(y.text).decode('cp1251', 'replace'),
                           ratio=round(best[0], 3))
                if female and T.CYR.search(y.fields[1]) and B.squash(y.fields[1]) != B.squash(y.text):
                    row['rus_f'] = B.squash(y.fields[1]).decode('cp1251', 'replace')
                similar.setdefault(key, []).append(row)
            else:
                new.setdefault(key, []).append(row)
    out = os.path.join(P.ROOT, 'build', 'work')
    os.makedirs(out, exist_ok=True)
    for name, obj in (('similar', similar), ('new', new)):
        with open(os.path.join(out, name + '.json'), 'w', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
        print('%-8s %5d lines in %d files, %d words' % (name, sum(len(v) for v in obj.values()), len(obj),
                                                         sum(len(r['eng'].split()) for v in obj.values() for r in v)))


if __name__ == '__main__':
    main()
