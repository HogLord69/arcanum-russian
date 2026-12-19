"""The pictures with words on them, in Russian: python tools/pictures.py "F:\\GOG Games\\Arcanum"

The Multiverse Edition has Russian versions of the game's pictures that carry words. Those that differ
from its own English version and fit the installed game are copied into the build, to lie loose over the
game's archives:

  build/rus/data/art/interface   the character sheet and six town maps. From its high resolution
                                 language archive where the game has the patch's ArcanumZHighResBorders.dat
                                 (the same 40 pictures, the same sizes), else from its language archive
                                 (the plain ones, the sizes of the game's own).
  build/rus/modules/worldmap     the world map's tiles with place names (28 of 65)
  build/rus/modules/slide        the two ending slides with words painted in

A picture goes in only if it is the size of the game's own; a world-map tile or a slide only if the
game's own is byte for byte the Multiverse Edition's English one (so the Russian is that picture, relettered).
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcart, arcdat, paths as P

AME = os.path.join(P.ROOT, 'source', 'ame')


def table(p):
    return {k.lower(): v for k, v in arcdat.table(p)[1].items() if not v[0] & 0x400}


def art_size(b):
    _, fr = arcart.frames(b)
    return (len(fr),) + tuple(fr[0][:2]) if fr else None


def bmp_size(b):
    return struct.unpack_from('<ii', b, 18)


def put(folder, name, data):
    d = os.path.join(P.OUT, *folder.split('/'))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name), 'wb') as f:
        f.write(data)


def main():
    game = sys.argv[1]
    # interface pictures
    borders = os.path.join(game, 'ArcanumZHighResBorders.dat')
    if os.path.exists(borders):
        rus = os.path.join(AME, 'HighRes', 'Files', 'ArcanumD_HighResLanguageRUS.dat')
        eng = os.path.join(AME, 'HighRes', 'Files', 'ArcanumD_HighResLanguageENG.dat')
        own = borders
    else:
        rus = os.path.join(AME, 'GPS_SYSTEM', 'RusLang', 'ArcanumA_Language.dat')
        eng = os.path.join(AME, 'GPS_SYSTEM', 'EngLang', 'ArcanumA_Language.dat')
        own = os.path.join(game, 'Arcanum1.dat')
    tr, te, tg = table(rus), table(eng), table(own)
    n = 0
    for k in sorted(tr):
        if not k.endswith('.art') or 'font' in k or k not in te or k not in tg:
            continue
        b = arcdat.read(rus, tr[k])
        if b == arcdat.read(eng, te[k]):
            continue
        if art_size(b) != art_size(arcdat.read(own, tg[k])):
            print('  not the game\'s size, left out:', k); continue
        put('data/art/interface', os.path.basename(k.replace('\\', '/')), b); n += 1
    print('%d interface pictures (%s)' % (n, 'high resolution' if own == borders else 'plain'))
    # the module's world map and slides
    rus = os.path.join(AME, 'GPS_SYSTEM', 'RusLang', 'Modules', 'Arcanum.patch0')
    eng = os.path.join(AME, 'GPS_SYSTEM', 'EngLang', 'Modules', 'Arcanum.patch0')
    tr, te = table(rus), table(eng)
    layers = [os.path.join(game, 'modules', 'Arcanum.dat')] + [os.path.join(game, 'modules', 'Arcanum.PATCH%d' % i) for i in range(10)]
    layers = [(p, table(p)) for p in layers if os.path.exists(p)]
    count = {'worldmap': 0, 'slide': 0}
    for k in sorted(tr):
        folder = k.split('\\')[0]
        if not k.endswith('.bmp') or folder not in count or k not in te:
            continue
        b, e = arcdat.read(rus, tr[k]), arcdat.read(eng, te[k])
        if b == e:
            continue
        own = [(p, t[k]) for p, t in layers if k in t]
        if not own or arcdat.read(*own[-1]) != e or bmp_size(b) != bmp_size(e):
            print('  the game\'s own is another picture, left out:', k); continue
        put('modules/' + folder, os.path.basename(k.replace('\\', '/')), b); count[folder] += 1
    print('%d world map tiles, %d slides' % (count['worldmap'], count['slide']))


if __name__ == '__main__':
    main()
