"""Where things are. Everything under source/ and build/ is git-ignored: the game's text is not ours."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(ROOT, 'source', 'eng')          # English text of the game with the Unofficial Patch 2.0.2
RUS = os.path.join(ROOT, 'source', 'rus')          # the Russian translation taken as a source (another version's)
VANILLA = os.path.join(ROOT, 'source', 'vanilla')  # English text of the game before the patch (tools/vanilla.py)
GAME = os.path.join(ROOT, 'source', 'game')        # the English text the installed, patched game reads (tools/vanilla.py --installed)
AME_ENG = os.path.join(ROOT, 'source', 'ame_eng')  # the Multiverse Edition's English text (tools/ame.py)
AME_RUS = os.path.join(ROOT, 'source', 'ame_rus')  # its Russian text, line for line with its English, and its Cyrillic fonts
OVERRIDES = os.path.join(ROOT, 'overrides')        # translation written by hand, UTF-8 JSON
GENERATED = os.path.join(ROOT, 'build', 'generated')  # drafts made by tools from existing Russian; overrides/ wins
OUT = os.path.join(ROOT, 'build', 'rus')           # the built Russian files, laid out as source/eng is
REPORT = os.path.join(ROOT, 'build', 'report')
FOLDERS = ('data/dlg', 'data/mes', 'modules/mes')


def skeleton():
    """The English files the build is laid on: what the installed game reads, where that has been read
    (the owner's choice of the patch's optional parts changes some files), else the plain patch's set."""
    return GAME if os.path.isdir(GAME) else ENG


def files(root):
    """key -> path. A dialogue's key is its folder and five-digit number plus any name (the engine finds a
    dialogue by its number; two sets may name the same one differently); a message file's is its name."""
    out = {}
    for folder in FOLDERS:
        d = os.path.join(root, *folder.split('/'))
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            low = f.lower()
            if low.endswith('.dlg') or low.endswith('.mes'):
                out[folder + '/' + low] = os.path.join(d, f)
    return out


def match_key(key):
    """What two sets' files are matched by: a dialogue by its number, a message file by its name."""
    folder, name = key.rsplit('/', 1)
    return folder + '/' + name[:5] if name.endswith('.dlg') else key


def by_match(root):
    out = {}
    for key, path in files(root).items():
        out.setdefault(match_key(key), path)
    return out


def override_path(key, root=None):
    folder, name = key.rsplit('/', 1)
    stem = name[:5] if name.endswith('.dlg') else name[:-4]
    return os.path.join(root or OVERRIDES, *folder.split('/'), stem + '.json')
