"""The game's English text before the Unofficial Patch: python tools/vanilla.py "F:\\GOG Games\\Arcanum"

Read out of the game's own archives where they stand (nothing in the game folder is written): arcanum1 to
4.dat for data, modules\\Arcanum.dat and Arcanum.PATCH0 for the module, a later archive over an earlier
one, as the game reads them. The patch's own archives (Arcanum5.dat, Arcanum.PATCH1 and up) are left out,
so this works on a patched game too. Only dlg\\*.dlg and mes\\*.mes are taken, into source/vanilla, laid
out as source/eng is.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcdat, paths as P

LAYERS = (('arcanum1.dat', 'data'), ('arcanum2.dat', 'data'), ('arcanum3.dat', 'data'), ('Arcanum4.dat', 'data'),
          (os.path.join('modules', 'Arcanum.dat'), 'modules'), (os.path.join('modules', 'Arcanum.PATCH0'), 'modules'))


def main():
    game = sys.argv[1]
    got, where = {}, {}
    for name, root in LAYERS:
        p = os.path.join(game, name)
        if not os.path.exists(p):
            print('not there:', p); continue
        _, table = arcdat.table(p)
        n = 0
        for k, ent in table.items():
            low = k.lower().replace('\\', '/')
            if ent[0] & 0x400:
                continue
            if (low.startswith('dlg/') and low.endswith('.dlg')) or (low.startswith('mes/') and low.endswith('.mes')):
                if low.count('/') != 1:
                    continue
                got[root + '/' + low] = (k, arcdat.read(p, ent)); where[root + '/' + low] = name; n += 1
        print('%-28s %d text files' % (name, n))
    # the patch's layout keeps every dialogue under data/dlg, wherever the game keeps it
    for key, (orig, data) in got.items():
        folder, fname = key.rsplit('/', 1)
        if fname.endswith('.dlg'):
            folder = 'data/dlg'
        out = os.path.join(P.VANILLA, *folder.split('/'), os.path.basename(orig.replace('\\', '/')))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'wb') as f:
            f.write(data)
    print('%d files -> %s' % (len(got), P.VANILLA))


if __name__ == '__main__':
    main()
