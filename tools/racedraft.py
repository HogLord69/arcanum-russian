"""The Race Mod's greetings: python tools/racedraft.py -> build/generated/data/mes/gd_rce_*.json

The Race Mod adds orcs and ogres as player races. Their lines in the four gd_rce_* files (what people say
to a player of a race: m2m a man to a man, m2f a man to a woman, f2m, f2f) are the game's lines to
half-orcs, half-ogres and other races with the race's name changed. For each such line that has no Russian
of its own:

  * HAND, below, where the Russian had to be written: lines new in the Race Mod, and lines whose twin's
    Russian does not name the race ("half-breed", a paraphrase). [a|b] is said to a man | to a woman,
    <a|b> by a man | by a woman.
  * else the twin line's Russian (the line of the same file most like it) with the race's word changed
    the same way, its stem only, so the ending the sentence gave it stays.

All of it was read (2026-12-18). Run before build.py; build.py reads build/generated under overrides/.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arctext as T, paths as P, build as B

FILES = ('gd_rce_m2m', 'gd_rce_m2f', 'gd_rce_f2m', 'gd_rce_f2f')
# Russian stems by race: the man's word, the woman's word, the adjective's
STEM = {'orc': ('орк', 'орчих', 'оркск'), 'ogre': ('огр', 'огрих', 'огрск')}
FROM = {
    'half-orc': ('полуорк', 'полуорчих', 'полуоркск'), 'half-ogre': ('полуогр', 'полуогрих', 'полуогрск'),
    'gnome': ('гном', 'гномих', 'гномск'), 'dwarf': ('дворф', 'дворфк', 'дворфск'),
    'elf': ('эльф', 'эльфийк', 'эльфийск'), 'ogre': ('огр', 'огрих', 'огрск'),
}
HAND = {
    1501: 'Проклятье! Все вы, [огры|огрихи], тупые, как кирпич!',
    1508: 'Ты - примитивная огрская шестерка!',
    1512: 'Где твое племя, [болван|дура]?',
    1513: 'Фэх! Ты - всего лишь [варвар|варварка].',
    1550: '[Орк|Орчиха]? Что-то от тебя странно пахнет!',
    1553: 'Прочь, [орк|орчиха]! Твоя воровская морда мне омерзительна!',
    2558: 'У меня нет времени на твою болтовню, [орк|орчиха].',
    3500: 'Еще [один примитивный огр|одна примитивная огриха]. Чего тебе надо?',
    3503: 'Ты - [самый безмозглый огр|самая безмозглая огриха] из всех, кого я когда-либо <видел|видела>...',
    3504: 'Огры! Вас всех стоило бы забить камнями...',
    3505: 'Еще [один неграмотный огр|одна неграмотная огриха]. Чего тебе надо?',
    3506: 'Терпеть не могу огров.',
    3511: 'Огры омерзительны. Прочь отсюда.',
    3550: 'Еще [один незаконнорожденный орк|одна незаконнорожденная орчиха]. Чего тебе надо?',
    3553: 'Ты - [самый безмозглый орк|самая безмозглая орчиха] из всех, кого я когда-либо <видел|видела>...',
    3554: 'Орки! Вас всех стоило бы освежевать...',
    3555: 'Еще [один вздорный орк|одна вздорная орчиха]. Чего тебе надо?',
    3556: 'Я <думал|думала>, что [орки|орчихи] омерзительны, но ты...',
    3557: 'Терпеть не могу орков.',
    3562: 'Орки омерзительны. Прочь отсюда.',
    4562: 'Говори, чего ты там хочешь, и оставь меня, [орк|орчиха].',
    4564: 'Чего тебе надо от меня, [орк|орчиха]?',
    4565: 'Почему такие, как ты, постоянно обращаются ко мне с вопросами, а, [орк|орчиха]?',
    4566: 'Мне не очень хочется разговаривать с тобой, [орк|орчиха].',
    4568: 'У меня нет времени на таких, как ты, [орк|орчиха].',
    4569: 'Что тебя заставило вылезти из твоей спокойной и безопасной пещеры, а, [орк|орчиха]?',
    5507: 'Чего ты все время мне докучаешь, [вшивый огр|вшивая огриха]?',
    5512: 'Разве я неясно <выразился|выразилась>, что мне не нравятся [огры|огрихи]? Или ты [тупица|дура]?',
    5557: 'Чего ты все время мне докучаешь, [вшивый орк|вшивая орчиха]?',
    5562: 'Разве я неясно <выразился|выразилась>, что мне не нравятся [орки|орчихи]? Или ты [тупица|дура]?',
    6502: 'Ты - самое странное создание, которое я только <видел|видела>! Для [огра|огрихи] ты слишком '
          '[мал|мала], но [уродлив|уродлива] в самый раз.',
}


def by_sex(text, speaker, listener):
    text = re.sub(r'\[([^|\]]*)\|([^\]]*)\]', lambda m: m.group(1 if listener == 'm' else 2), text)
    return re.sub(r'<([^|>]*)\|([^>]*)>', lambda m: m.group(1 if speaker == 'm' else 2), text)


def races(text):
    t = text.lower(); found = []
    for name, pat in (('half-orc', r'half-orcs?'), ('half-ogre', r'half-ogres?'), ('gnome', r'gnomes?'),
                      ('dwarf', r'dwar(f|ves)'), ('orc', r'orcs?'), ('ogre', r'ogres?'), ('elf', r'el(f|ves)')):
        if re.search(r'(?<![a-z-])' + pat + r'(?![a-z])', t):
            found.append(name); t = re.sub(pat, ' ', t)
    return found


def adapt(eng, was, rus):
    """The twin's Russian with the race's word changed as the English changed it, or None."""
    new, old = races(eng), races(was)
    target = [r for r in new if r in STEM and r not in old]
    source = [r for r in old if r not in new]
    if len(target) != 1 or len(source) != 1 or source[0] not in FROM:
        return None
    n = 0
    for i in (1, 2, 0):  # the woman's word and the adjective first: the man's stem starts both
        frm, to = FROM[source[0]][i], STEM[target[0]][i]
        rus, k = re.subn('(?i)' + frm, lambda m: to.capitalize() if m.group(0)[:1].isupper() else to, rus); n += k
    return rus if n else None


def main():
    src = B.Source(); skel = P.files(P.skeleton()); total = [0, 0, 0]
    for name in FILES:
        key = 'data/mes/%s.mes' % name; speaker, listener = name[-3], name[-1]
        out = {}
        for e in T.parse(open(skel[key], 'rb').read(), False)[0]:
            if not T.wordy(e.text) or src.find(key, e, False, False)[0] not in (None, 'changed'):
                continue
            if e.num in HAND:
                out[str(e.num)] = by_sex(HAND[e.num], speaker, listener); total[0] += 1; continue
            near = src.nearest(key, e, False)
            d = near and adapt(B.squash(e.text).decode('cp1252'), B.squash(near[1].text).decode('cp1252'),
                               B.squash(near[2].text).decode('cp1251'))
            if d:
                out[str(e.num)] = d; total[1] += 1
            else:
                total[2] += 1; print('  not done: %s {%d}' % (name, e.num))
        p = P.override_path(key, P.GENERATED)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
    print('written by hand %d, adapted %d, not done %d' % tuple(total))


if __name__ == '__main__':
    main()
