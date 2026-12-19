"""The extra modules' text laid out for comparison: python tools/modules.py "F:\\GOG Games\\Arcanum"

For each module but Arcanum itself: source/mod/<module>/game (what the installed game reads: its .dat,
then its .PATCHn), ame_eng and ame_rus (the Multiverse Edition's two languages), laid out as source/eng
is (data/dlg, modules/mes). Then each is built and verified by build.py and verify.py themselves, with the
module's own folders: build/mod/<module>, hand translation in overrides/mod/<module>. A line the module's
own Russian has not is looked for in the main game's (class elsewhere, variant or near).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcdat, build as B, paths as P, verify

# the installed module's file name -> the Multiverse Edition's
NAMES = {'BuriedSecrets': 'Buried Secrets', 'Deathmatch': 'Deathmatch', 'Dusty Dunes': 'Dusty Dunes',
         'Hellgate': 'Hellgate', 'LostDungeonofSouls': 'Lost Dungeon of Souls', 'Time': 'Time',
         'Vormantown': 'Vormantown', 'Woodmir Race': 'Woodmir Race'}
MOD = os.path.join(P.ROOT, 'source', 'mod')


def texts(paths):
    out = {}
    for p in paths:
        if not os.path.exists(p):
            continue
        for k, ent in arcdat.table(p)[1].items():
            low = k.lower().replace('\\', '/')
            if not ent[0] & 0x400 and low.count('/') == 1 and low.split('/')[0] in ('mes', 'dlg') and low.endswith(('.mes', '.dlg')):
                out[low] = arcdat.read(p, ent)
    return out


def main():
    game = os.path.join(sys.argv[1], 'modules'); ame = os.path.join(P.ROOT, 'source', 'ame', 'GPS_SYSTEM')
    for mod, other in NAMES.items():
        sets = {'game': texts([os.path.join(game, mod + '.dat')] + [os.path.join(game, '%s.PATCH%d' % (mod, i)) for i in range(10)]),
                'ame_eng': texts([os.path.join(ame, 'EngLang', 'Modules', other + '.patch0')]),
                'ame_rus': texts([os.path.join(ame, 'RusLang', 'Modules', other + '.patch0')])}
        for name, files in sets.items():
            for k, data in files.items():
                out = os.path.join(MOD, mod, name, 'data' if k.startswith('dlg/') else 'modules', *k.split('/'))
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with open(out, 'wb') as f:
                    f.write(data)
        # ending slides with words painted in, where the game's own is the Multiverse Edition's English one
        low = lambda p: {k.lower(): v for k, v in arcdat.table(p)[1].items() if not v[0] & 0x400}
        r, e = (os.path.join(ame, l, 'Modules', other + '.patch0') for l in ('RusLang', 'EngLang'))
        own = [p for p in [os.path.join(game, mod + '.dat')] + [os.path.join(game, '%s.PATCH%d' % (mod, i)) for i in range(10)] if os.path.exists(p)]
        tr, te = low(r), low(e); towns = [(p, low(p)) for p in own]; n = 0
        for k in tr:
            if not (k.startswith('slide\\') and k.endswith('.bmp')) or k not in te:
                continue
            b, x = arcdat.read(r, tr[k]), arcdat.read(e, te[k])
            mine = [(p, t[k]) for p, t in towns if k in t]
            if b != x and mine and arcdat.read(*mine[-1]) == x:
                d = os.path.join(P.ROOT, 'build', 'mod', mod, 'modules', 'slide'); os.makedirs(d, exist_ok=True)
                with open(os.path.join(d, k.split('\\')[-1]), 'wb') as f:
                    f.write(b)
                n += 1
        if n:
            print('%s: %d slides' % (mod, n))
    main_src = B.Source()
    keep = {n: getattr(P, n) for n in ('GAME', 'AME_ENG', 'AME_RUS', 'OVERRIDES', 'GENERATED', 'OUT', 'REPORT')}
    plain = B.Source

    class Source(plain):
        def __init__(self):
            plain.__init__(self)
            for mine, theirs in ((self.anywhere, main_src.anywhere), (self.loose_any, main_src.loose_any)):
                for k, v in theirs.items():
                    if k not in mine:
                        mine[k] = v

    B.Source = Source
    bad = 0
    for mod in NAMES:
        P.GAME, P.AME_ENG, P.AME_RUS = (os.path.join(MOD, mod, n) for n in ('game', 'ame_eng', 'ame_rus'))
        P.OVERRIDES = os.path.join(P.ROOT, 'overrides', 'mod', mod)
        P.GENERATED = os.path.join(P.ROOT, 'build', 'generated', 'mod', mod)
        P.OUT = os.path.join(P.ROOT, 'build', 'mod', mod)
        P.REPORT = os.path.join(P.ROOT, 'build', 'report', 'mod', mod)
        print('== ' + mod)
        B.main()
        try:
            verify.main()
        except SystemExit as e:
            bad += bool(e.code)
    for n, v in keep.items():
        setattr(P, n, v)
    B.Source = plain
    print('modules with problems: %d' % bad)


if __name__ == '__main__':
    main()
