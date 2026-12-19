"""The built files as one zip in the game's own layout: python tools/pack.py [NAME.zip] -> build/NAME.zip

What deploy.py would write, with the same paths under the game folder (data\\dlg, data\\mes,
data\\art\\interface, modules\\Arcanum\\mes, worldmap, slide), and a short note on putting it in and taking
it out. Unzipped over a game with the same patch and optional parts, it is the deploy. The zip holds the
game's text in Russian and the Russian edition's fonts and pictures: it is for the owner's own keeping,
not for publishing.
"""
import os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths as P, deploy

NOTE = """Arcanum: Russian text, fonts and pictures for the English game (GOG 1.0.7.4) with the
Unofficial Arcanum Patch 2.0.2, its Race Mod, riddlers, Virgil's debug menu and Isle of Despair portal,
and its high resolution patch with borders.

To put it in: unzip into the game folder, so that "data" and "modules" land on the game's own.
No archive of the game is replaced: these are loose files the game reads ahead of its archives.

To take it out: delete the files listed in RUSSIAN-FILES.txt.

Built for that exact set of patch options. With other options some dialogue files will not match.
Not yet played: checked by the project's tools only.
"""


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else 'arcanum-russian-pack.zip'
    out = os.path.join(P.ROOT, 'build', name)
    files = []
    for src, dest in deploy.MAP:
        d = os.path.join(P.OUT, *src.split('/'))
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else ():
            files.append((os.path.join(d, f), dest + '/' + f))
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path, arc in files:
            z.write(path, arc)
        z.writestr('RUSSIAN-README.txt', NOTE.replace('\n', '\r\n'))
        z.writestr('RUSSIAN-FILES.txt', '\r\n'.join(arc.replace('/', '\\') for _, arc in files) + '\r\n')
    print('%d files -> %s (%.1f MB)' % (len(files), out, os.path.getsize(out) / 1e6))


if __name__ == '__main__':
    main()
