"""The Cyrillic fonts into the build, and whether they cover the text: python tools/fonts.py

The game's fonts (art\\interface\\*font.art, 225 letters each: characters 31 to 255) have Western accented
letters where CP1251 has Cyrillic. The Multiverse Edition's Russian archive has the same 33 fonts with
Cyrillic there (source/ame_rus/art/interface, tools/ame.py). They are copied to
build/rus/data/art/interface, to lie loose over the game's own.

Then every character above 127 that the built text uses is looked up in every font: a font that has no
picture for one is listed with the characters it lacks.
"""
import os, shutil, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcart, arctext as T, paths as P

SRC = os.path.join(P.AME_RUS, 'art', 'interface')
DEST = os.path.join(P.OUT, 'data', 'art', 'interface')


def main():
    used = collections.Counter()
    for key, path in P.files(P.OUT).items():
        dlg = key.endswith('.dlg')
        for e in T.parse(open(path, 'rb').read(), dlg)[0]:
            for t in (e.fields[:2] if dlg and e.npc else e.fields[:1]):
                if T.CYR.search(t):
                    used.update(b for b in t if b > 127)
    print('characters above 127 in the built Russian text: %d kinds' % len(used))
    os.makedirs(DEST, exist_ok=True)
    n = 0
    for f in sorted(os.listdir(SRC)):
        if 'font' not in f.lower():
            continue
        data = open(os.path.join(SRC, f), 'rb').read()
        _, glyphs = arcart.frames(data)
        if len(glyphs) != 225:
            print('  %s: %d letters, not 225: left out' % (f, len(glyphs))); continue
        shutil.copyfile(os.path.join(SRC, f), os.path.join(DEST, f)); n += 1
        lack = [b for b in sorted(used) if not any(glyphs[b - 31][2])]
        if lack:
            print('  %-30s lacks %s' % (f, ' '.join('%s(%d uses)' % (bytes([b]).decode('cp1251', 'replace'), used[b]) for b in lack)))
    print('%d fonts -> %s' % (n, DEST))


if __name__ == '__main__':
    main()
