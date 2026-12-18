"""Drop hand work the Russian edition's own text now covers: python tools/prune.py

After the pairing of the two languages gets better: an override whose line now has a proved, moved or
elsewhere Russian is taken out (the edition's own words fit the rest of the dialogue); a _read mark or an
_edits entry on a line that is no longer "changed" is reported (an edit) or removed (a mark).
"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arctext as T, paths as P, build as B


def main():
    src = B.Source(); skel = P.files(P.skeleton()); c = collections.Counter()
    rp, ep = os.path.join(P.OVERRIDES, '_read.json'), os.path.join(P.OVERRIDES, '_edits.json')
    read = json.load(open(rp, encoding='utf-8')); edits = json.load(open(ep, encoding='utf-8'))
    for key, path in sorted(skel.items()):
        dlg = key.endswith('.dlg'); mk = P.match_key(key)
        ents = T.index(T.parse(open(path, 'rb').read(), dlg)[0])
        cls_of = lambda n: src.find(mk, ents[n], dlg, dlg and ents[n].npc and T.wordy(ents[n].fields[1]))[0]
        p = P.override_path(key)
        if os.path.exists(p):
            ov = json.load(open(p, encoding='utf-8'))
            keep = {n: v for n, v in ov.items() if cls_of(int(n)) not in ('proved', 'moved', 'elsewhere')}
            c['overrides dropped'] += len(ov) - len(keep); c['overrides kept'] += len(keep)
            if keep != ov:
                if keep:
                    json.dump(keep, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
                else:
                    os.remove(p)
        if key in read:
            keep = [n for n in read[key] if cls_of(n) == 'changed']
            c['read marks removed'] += len(read[key]) - len(keep); read[key] = keep
        for n in list(edits.get(key, {})):
            if cls_of(int(n)) != 'changed':
                c['edits on a line no longer changed'] += 1; print('  edit on', key, n, 'now', cls_of(int(n)))
    json.dump({k: v for k, v in read.items() if v}, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    for k, v in sorted(c.items()):
        print('%-36s %d' % (k, v))


if __name__ == '__main__':
    main()
