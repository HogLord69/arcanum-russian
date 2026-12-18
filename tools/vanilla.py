"""The game's English text before the Unofficial Patch: python tools/vanilla.py "F:\\GOG Games\\Arcanum"

Read out of the game's own archives where they stand (nothing in the game folder is written): arcanum1 to
4.dat for data, modules\\Arcanum.dat and Arcanum.PATCH0 for the module, a later archive over an earlier
one, as the game reads them. The patch's own archives (Arcanum5.dat, Arcanum.PATCH1 and up) are left out,
so this works on a patched game too. Only dlg\\*.dlg and mes\\*.mes are taken, into source/vanilla, laid
out as source/eng is.

With --installed: the text the installed game reads, every archive of it, the patch's and its optional
parts' included -> source/game, and source/game/layers.json (which archives hold each file, last wins).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcdat, paths as P

LAYERS = (('arcanum1.dat', 'data'), ('arcanum2.dat', 'data'), ('arcanum3.dat', 'data'), ('Arcanum4.dat', 'data'),
          (os.path.join('modules', 'Arcanum.dat'), 'modules'), (os.path.join('modules', 'Arcanum.PATCH0'), 'modules'))


def installed_layers(game):
    """Every archive the game reads, in its order: the data archives by name (the patch's are named
    ArcanumX... to come after Arcanum5), then the module's archive and its patches 0 to 9."""
    data = sorted((f for f in os.listdir(game) if f.lower().startswith('arcanum') and f.lower().endswith('.dat')),
                  key=str.lower)
    mods = ['Arcanum.dat'] + ['Arcanum.PATCH%d' % i for i in range(10)]
    return [(f, 'data') for f in data] + [(os.path.join('modules', m), 'modules') for m in mods
                                           if os.path.exists(os.path.join(game, 'modules', m))]


def main():
    game = sys.argv[1]
    whole = '--installed' in sys.argv
    layers = installed_layers(game) if whole else LAYERS
    dest = P.GAME if whole else P.VANILLA
    got, where = {}, {}
    for name, root in layers:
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
                where.setdefault(root + '/' + low, []).append(name)
                got[root + '/' + low] = (k, arcdat.read(p, ent)); n += 1
        if n:
            print('%-28s %d text files' % (name, n))
    # the patch's layout keeps every dialogue under data/dlg, wherever the game keeps it
    for key, (orig, data) in got.items():
        folder, fname = key.rsplit('/', 1)
        if fname.endswith('.dlg'):
            folder = 'data/dlg'
        out = os.path.join(dest, *folder.split('/'), os.path.basename(orig.replace('\\', '/')))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'wb') as f:
            f.write(data)
    if whole:
        import json
        with open(os.path.join(dest, 'layers.json'), 'w', encoding='utf-8') as f:
            json.dump(where, f, indent=1)
    print('%d files -> %s' % (len(got), dest))


if __name__ == '__main__':
    main()
