"""Arcanum Multiverse Edition's two languages, out of its archives: python tools/ame.py

The Multiverse Edition (a Russian fan build of the game) carries its text twice, line for line: English
in GPS_SYSTEM\\EngLang and Russian in GPS_SYSTEM\\RusLang (ArcanumA_Language.dat for data,
Modules\\Arcanum.patch0 for the module). source/ame holds those archives as they came out of the
owner's download. This lays their text out as source/eng is: source/ame_eng and source/ame_rus
(data/dlg, data/mes, modules/mes), and the Russian archive's interface art (the Cyrillic fonts and the
pictures with words on them) in source/ame_rus/art/interface.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcdat, paths as P

AME = os.path.join(P.ROOT, 'source', 'ame')


def main():
    for lang, dest in (('EngLang', P.AME_ENG), ('RusLang', P.AME_RUS)):
        n = 0
        for arc, root in ((os.path.join('GPS_SYSTEM', lang, 'ArcanumA_Language.dat'), 'data'),
                          (os.path.join('GPS_SYSTEM', lang, 'Modules', 'Arcanum.patch0'), 'modules')):
            p = os.path.join(AME, arc)
            for k, ent in arcdat.table(p)[1].items():
                low = k.lower().replace('\\', '/')
                if ent[0] & 0x400 or low.count('/') < 1:
                    continue
                folder, name = low.rsplit('/', 1)
                if (folder == 'dlg' and name.endswith('.dlg')) or (folder == 'mes' and name.endswith('.mes')):
                    out = os.path.join(dest, root, folder, os.path.basename(k.replace('\\', '/')))
                elif folder == 'art/interface' and name.endswith('.art') and lang == 'RusLang':
                    out = os.path.join(dest, 'art', 'interface', name)
                else:
                    continue
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with open(out, 'wb') as f:
                    f.write(arcdat.read(p, ent))
                n += 1
        print('%s: %d files -> %s' % (lang, n, dest))


if __name__ == '__main__':
    main()
