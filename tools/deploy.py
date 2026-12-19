"""Put the built Russian files into the game as loose files, or take them out again.

    python tools/deploy.py "F:\\GOG Games\\Arcanum" --dry-run    what would be written, nothing written
    python tools/deploy.py "F:\\GOG Games\\Arcanum"              write them
    python tools/deploy.py "F:\\GOG Games\\Arcanum" --remove     delete exactly what was written

Loose files under the game's data\\ and modules\\Arcanum\\ are read over its archives, so no archive is
touched and removing the files puts the game back as it was:

    build/rus/data/dlg            ->  data\\dlg
    build/rus/data/mes            ->  data\\mes
    build/rus/modules/mes         ->  modules\\Arcanum\\mes
    build/rus/data/art/interface  ->  data\\art\\interface      (the Cyrillic fonts, pictures with words)
    build/rus/modules/worldmap    ->  modules\\Arcanum\\worldmap
    build/rus/modules/slide       ->  modules\\Arcanum\\slide

Every file written is listed in build/deployed.json. A file that is already there and is not in that list
is someone else's: it is not overwritten, and the deploy stops before writing anything. Refuses while the
game runs.
"""
import json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths as P

MAP = (('data/dlg', 'data/dlg'), ('data/mes', 'data/mes'), ('modules/mes', 'modules/Arcanum/mes'),
       ('data/art/interface', 'data/art/interface'), ('modules/worldmap', 'modules/Arcanum/worldmap'),
       ('modules/slide', 'modules/Arcanum/slide'))
MANIFEST = os.path.join(P.ROOT, 'build', 'deployed.json')


def built():
    """Every built file and where it goes under the game folder: the main game's, each extra module's
    (tools/modules.py) and the patch's documents in Russian (documents/, beside the English ones)."""
    where = [(os.path.join(P.OUT, *s.split('/')), d) for s, d in MAP]
    mods = os.path.join(P.ROOT, 'build', 'mod')
    for m in sorted(os.listdir(mods)) if os.path.isdir(mods) else ():
        where += [(os.path.join(mods, m, *s.split('/')), 'modules/%s/%s' % (m, d))
                  for s, d in (('data/dlg', 'dlg'), ('modules/mes', 'mes'), ('modules/slide', 'slide'))]
    where.append((os.path.join(P.ROOT, 'documents'), 'Documents'))
    return [(os.path.join(d, f), dest + '/' + f) for d, dest in where if os.path.isdir(d) for f in sorted(os.listdir(d))]


def running():
    try:
        out = subprocess.run(['tasklist'], capture_output=True, text=True).stdout.lower()
    except OSError:
        return False
    return 'arcanum.exe' in out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    game = os.path.abspath(args[0])
    if not os.path.exists(os.path.join(game, 'Arcanum.exe')):
        sys.exit('no Arcanum.exe in ' + game)
    if running():
        sys.exit('the game is running')
    old = json.load(open(MANIFEST, encoding='utf-8')) if os.path.exists(MANIFEST) else {'game': game, 'files': []}
    if old['files'] and os.path.normcase(old['game']) != os.path.normcase(game):
        sys.exit('the last deploy went to %s: remove that one first' % old['game'])
    ours = {os.path.normcase(f) for f in old['files']}
    if '--remove' in sys.argv:
        n = 0
        for rel in old['files']:
            p = os.path.join(game, rel)
            if os.path.exists(p):
                os.remove(p); n += 1
        for rel in sorted({os.path.dirname(f) for f in old['files']}, key=len, reverse=True):  # folders left empty
            d = os.path.join(game, rel)
            while os.path.normcase(d) != os.path.normcase(game) and os.path.isdir(d) and not os.listdir(d):
                os.rmdir(d); d = os.path.dirname(d)
        if os.path.exists(MANIFEST):
            os.remove(MANIFEST)
        print('%d files removed from %s' % (n, game)); return
    plan, foreign = [], []
    for path, dest in built():
        rel = os.path.join(*dest.split('/'))
        if os.path.exists(os.path.join(game, rel)) and os.path.normcase(rel) not in ours:
            foreign.append(rel)
        plan.append((path, rel))
    if foreign:
        for rel in foreign[:20]:
            print('already there, not ours:', rel)
        sys.exit('%d files in the way: nothing written' % len(foreign))
    size = sum(os.path.getsize(s) for s, _ in plan)
    if '--dry-run' in sys.argv:
        print('%d files, %.1f MB would be written under %s; nothing in the way' % (len(plan), size / 1e6, game)); return
    for s, rel in plan:
        p = os.path.join(game, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copyfile(s, p)
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    with open(MANIFEST, 'w', encoding='utf-8') as f:
        json.dump({'game': game, 'files': [rel for _, rel in plan]}, f, indent=1)
    print('%d files, %.1f MB written under %s' % (len(plan), size / 1e6, game))


if __name__ == '__main__':
    main()
