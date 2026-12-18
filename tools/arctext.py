"""Arcanum's two text formats, read as the engine reads them and written back in place.

A .mes file is a run of brace groups taken two at a time: {number}{text}. A .dlg file is a run taken
seven at a time: {number}{text}{female text or gender}{intelligence}{test}{response}{result}. Whatever
lies outside braces is a comment. A group may run over several lines.

`parse(data, dlg)` gives the entries in file order, each with the byte span of every field, so `rebuild`
can put new text into a file and leave every other byte of it as it was.
"""
import re

GROUP = re.compile(rb'\{([^{}]*)\}', re.S)
CYR = re.compile(rb'[\xc0-\xff\xa8\xb8]')
LATIN = re.compile(rb'[A-Za-z]{2}')
# a dialogue text that is an engine code and not words: "G:", "B:", "T:9", "R:$10,1000", "E:" ...
CODE = re.compile(rb'^\s*[A-Z]:[^a-z]*$')


class Entry:
    __slots__ = ('num', 'fields', 'spans', 'nspan')

    def __init__(self, num, fields, spans, nspan=None):
        self.num, self.fields, self.spans, self.nspan = num, fields, spans, nspan

    @property
    def text(self):
        return self.fields[0]

    # dialogue only
    @property
    def npc(self):
        """An NPC's line has no intelligence field; a player's reply has one."""
        return self.fields[2].strip() == b''

    @property
    def logic(self):
        return tuple(self.fields[2:6]) if self.npc else tuple(self.fields[1:6])


def parse(data, dlg):
    """Entries in file order, and the brace groups that did not make a whole entry (junk)."""
    per = 7 if dlg else 2
    groups = [(m.group(1), m.span(1)) for m in GROUP.finditer(data)]
    out, junk, i = [], [], 0
    while i < len(groups):
        head = groups[i][0].strip()
        if not (head.lstrip(b'-').isdigit()) or i + per > len(groups):
            junk.append(groups[i]); i += 1; continue
        chunk = groups[i + 1:i + per]
        out.append(Entry(int(head), [g[0] for g in chunk], [g[1] for g in chunk], groups[i][1]))
        i += per
    return out, junk


def index(entries):
    """number -> entry; the engine keeps the last of a repeated number."""
    return {e.num: e for e in entries}


def rebuild(data, changes):
    """`changes`: (span, new bytes) pairs. The file with those spans replaced."""
    out, at = [], 0
    for (a, b), new in sorted(changes):
        assert a >= at, 'overlapping spans'
        out.append(data[at:a]); out.append(new); at = b
    out.append(data[at:])
    return b''.join(out)


def line_of(data, e):
    """(start, end) of the line an entry stands on, its line end included, or None where the entry does
    not have the line to itself."""
    a = data.rfind(b'\n', 0, e.nspan[0]) + 1
    z = data.find(b'\n', e.spans[-1][1])
    z = len(data) if z < 0 else z + 1
    return (a, z) if len(GROUP.findall(data[a:z])) == len(e.fields) + 1 else None


def wordy(text):
    """Is this something to translate: words, and not an engine code."""
    return bool(LATIN.search(text)) and not CODE.match(text)


def norm_logic(fields):
    return tuple(re.sub(rb'\s+', b'', f).lower() for f in fields)
