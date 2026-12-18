# Arcanum in Russian, on the English game with the Unofficial Patch

Read this first in a new session. Project root: `F:\ArcanumRus`, made on 2026-12-18.

## What the owner asked for

* "I want to do some russian translations work for English version of Arcanum + the unofficial patch. We have
  done translation work into russian before with Fallout LAst Hope. It was good" (2026-12-18). Offered the Last
  Hope method on the patch's files, in a project of its own at `F:\ArcanumRus`: "Yes, set it up".

The Last Hope project is `C:\last-hope-russian` (its README says how it was built).

## What there is

| | |
|---|---|
| the game | `F:\GOG Games\Arcanum`, GOG 1.0.7.4. Read only from here. The owner installs and patches it. |
| the patch | Unofficial Arcanum Patch 2.0.2 (Drog Black Tooth), `UAP2.0.2.exe` in the owner's Downloads. Its text is in `Arcanum5.dat` and `modules\Arcanum.PATCH1`; copies in `source/uap`. |
| `source/eng` | the English text of the game with the patch (the owner's `arcanum_eng.zip`): 712 dialogue files, 94 message files. Every text file the patch ships is byte for byte in it. |
| `source/rus` | the owner's `arcanum_rus.zip`: the Multiverse Edition's Russian text (812 of its 813 files are byte for byte `source/ame_rus`). Not read by the build now. |
| `source/ame` | archives out of **Arcanum Multiverse Edition** (a Russian fan build of the game; the owner's `Arcanum Multiverse Edition.rar`, 2 GB, in Downloads): its two languages (`GPS_SYSTEM\EngLang`, `RusLang`: `ArcanumA_Language.dat`, `Modules\Arcanum.patch0`), `ArcanumA_Rules.dat`, its high resolution language archives, its optional modpack's. |
| `source/ame_eng`, `source/ame_rus` | its English and its Russian text laid out as `source/eng` is (`tools/ame.py`), and in `source/ame_rus/art/interface` the Russian archive's 33 **Cyrillic fonts** and seven pictures with words on them. The two languages line up file by file and number by number (90,961 English entries, 935 more in Russian: replies split by the player's sex, for Russian grammar). Its English is its own: 734 of its files differ from the installed game's, and it has ten dialogues the patch has not (up to 03152; the patch ends at 03100). CP1251; the letter yo is not used. |
| `source/vanilla` | the game's English text before the patch, read out of the game's archives by `tools/vanilla.py`. |
| `source/game` | the English text the installed, patched game reads, every archive of it (`tools/vanilla.py GAME --installed`; `layers.json` says which archives hold each file). **This is the build's skeleton.** The owner installed the patch on 2026-12-18 with optional parts that change text: the Race Mod (`ArcanumXRaces.dat`: 5 dialogues, 6 message files, among them the four `gd_rce_*` and `mainmenu.mes`), the riddlers (3 dialogues), Virgil's debug menu (`60000debug.dlg`) and the Isle of Despair portal (1 dialogue). 15 files differ from `source/eng` and one is new. The high resolution patch (`HighRes\_install.bat`) had not been applied then. |

`source/` and `build/` are git-ignored: none of that text is ours.

## The method

The English files the installed game reads (`source/game`; without it `source/eng`) are the skeleton. Entry numbers, dialogue logic and every byte outside the text
fields stay the patch's; only text fields are replaced. A text comes from, in order of trust:

1. `overrides/` : translation written by hand. One JSON per file, UTF-8, beside the file's place:
   `overrides/data/dlg/01000.json` (a dialogue by its five-digit number), `overrides/data/mes/spell.json`,
   `overrides/modules/mes/gamebook.json`. `{"12": "text"}`, or `{"12": ["to a man", "to a woman"]}` for an
   NPC's line.
2. The Multiverse Edition's Russian, found through its own English, only where that English is this very
   text (spaces apart) and the line is the same kind (an NPC's line, or a player's reply) and in Russian:
   **proved** the same file and number; **moved** the same file, another number; **elsewhere** another
   file, where every place that English stands has one and the same Russian.
3. **changed**: the Russian of the same file and number although its English is another text (the patch
   reworded the line). Used, and listed to be read (`review.json` has both English texts).
4. The English, left as it is and counted as not done.

The unpatched English (`source/vanilla`) was the proof before the Multiverse Edition was at hand and is
not read by the build now.

## The formats (`tools/arctext.py`)

* `.mes`: brace groups two at a time, `{number}{text}`. A text may run over several lines.
* `.dlg`: seven at a time, `{number}{text}{female text, or the sex a reply is for}{intelligence}{test}{response}{result}`.
  A line with no intelligence field is an NPC's (its second text is said to a woman); one with it is a
  player's reply. Texts such as `G:`, `B:`, `T:9`, `E:` are engine codes and never translated.
* The engine finds a dialogue by its number, not its name: the two sets name some differently, and the
  English set has two files each for 01853 and 02899 (both are built).
* The four stone dialogues (03042 to 03045) have lines of six groups in both sets; they are read as the
  engine reads them, in sequence.
* `.dat` archives (`tools/arcdat.py`): a table at the end (the last 28 bytes say where), entries zlib-packed.

## Commands

```bash
python tools/vanilla.py "F:\GOG Games\Arcanum"   # the unpatched English -> source/vanilla (reads the game only)
python tools/vanilla.py "F:\GOG Games\Arcanum" --installed   # what the patched game reads -> source/game, the skeleton
python tools/ame.py        # the Multiverse Edition's two languages and fonts out of source/ame
python tools/build.py      # -> build/rus (laid out as the skeleton) and build/report/*.json
python tools/fonts.py      # the Cyrillic fonts -> build/rus/data/art/interface; do they cover the text
python tools/verify.py     # built files against the patch's: same entries, same logic, nothing else moved
python tools/audit.py      # what is still English, by file (a regex narrows it)
python tools/deploy.py "F:\GOG Games\Arcanum" --dry-run   # loose files into the game; --remove takes them out
```

`build/report/todo.json` lists every line to translate with its English; `review.json` every reused line
to read over, with its class and why (the patch changed it; a question mark, the numbers or the length
do not match; the Russian reply is for one sex).

## Where it stands (2026-12-18)

On the installed game's text: 80,658 texts, 845,665 English words. 75,363 proved, 3,155 moved, 97
elsewhere. 455 changed (10,765 words): to be read, and retranslated where they no longer fit. 1,588 left
in English (13,272 words); the most: `spell.mes` 280, Virgil's debug menu 216 (a developer's tool: perhaps
to be left), the Race Mod's four `gd_rce_*` files 168 each. `verify.py`: 0 problems. `fonts.py`: all 33
fonts have a picture for each of the 66 characters above 127 the text uses.

**In the game since 2026-12-18**: `deploy.py` wrote 840 loose files (9.7 MB: 713 dialogues, 70 and 24
message files, 33 fonts) under `F:\GOG Games\Arcanum`; `build/deployed.json` lists them, and
`deploy.py GAME --remove` takes exactly those out. The patch was whole again then (the owner ran it a
second time after a second run of the game's installer had put the stock `Arcanum.exe` back: the patch's
is 2,048,000 bytes, the stock one 2,011,136), with the high resolution patch applied at 1280 x 720
(`ArcanumZHighRes.dat`, `ArcanumZHighResBorders.dat`: no fonts and no text in either). The installed
text was read again and had not changed. **Not seen in the game by anyone yet.**

## Not done, not decided

* **Where loose files go**: `data\dlg`, `data\mes`, `data\art\interface` and `modules\Arcanum\mes` under
  the game folder. Read off the patch's own high resolution script, which puts a loose `.mes` under
  `data\sound` and loose maps under `modules\Arcanum\maps` to be read over the archives. Not tried in the game.
* **Archive order** is taken to be by name, the later over the earlier (the patch names its optional
  archives `ArcanumX...` and the high resolution one `ArcanumZ...`). Not read in the engine.
* **Replies by sex.** For 872 player replies the Russian found is a form for one sex where the patch has
  one reply for both (`review.json`, why "sex"). Not decided: leave, reword neutrally, or split the reply.
* **Text outside these folders**: the game has `rules`, `oemes`, `semes`, `portrait` and the art folders'
  `.mes`, and the other modules' archives. The Multiverse Edition keeps `rules` and `oemes` in one
  `ArcanumA_Rules.dat` for both languages and `semes` and the world map's in its language `patch0`. Not
  looked at: which of it the player sees.
* **Pictures with words** (the Russian archive's seven: town maps, the character sheet) and its high
  resolution language art are made for the Multiverse Edition's interface: not in the build.
* **The start-up font** in `tig.dat` (`art\morph15font.art`) is the game's own.
* The build follows the owner's own choice of the patch's optional parts; another choice has other files.
* The voices, the films and the slides stay English.

## Rules

* The owner installs, patches and tests the game. Installers are not run from here.
* Commit every finished change; never push unless asked.
* Report what was found, including what was not checked.
