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
| `source/rus` | a Russian translation (the owner's `arcanum_rus.zip`), CP1251, made for another version of the game: it has ten dialogues the patch has not (up to 03152; the patch ends at 03100), its dialogue logic differs from the patch's in thousands of lines, and it splits many player replies by the player's sex, for Russian grammar. Whose it is, is not known. |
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
2. `source/rus` : the Russian line of the same file and number, where it is the same kind of line (an NPC's
   line, or a player's reply) and is in Russian.
3. The English, left as it is and counted as not done.

A reused line is **proved** where the unpatched English at that number equals the patch's English: the
Russian then translates this very line. Where the patch reworded or added the line it is **changed**: the
Russian at that number translates something else and has to be read.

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
python tools/build.py      # -> build/rus (laid out as the skeleton) and build/report/*.json
python tools/verify.py     # built files against the patch's: same entries, same logic, nothing else moved
python tools/audit.py      # what is still English, by file (a regex narrows it)
```

`build/report/todo.json` lists every line to translate with its English; `review.json` every reused line
to read over, with its class and why (the patch changed it; a question mark, the numbers or the length
do not match; its logic differs).

## Where it stands (2026-12-18)

On the installed game's text: 80,658 texts, 845,665 English words. 75,609 reused and proved. 2,049 reused
where the patch changed or added the line: to be read, and retranslated where they no longer fit. 3,000
left in English (30,365 words); the most: the Race Mod's four `gd_rce_*` files and `spell.mes` with 286
each, Virgil's debug menu with 241 (a developer's tool: perhaps to be left). `verify.py`: 0 problems.

## Not done, not decided

* **The game's fonts have no Cyrillic** (looked at: `tools/arcart.py` reads them). Each of the 33 fonts
  (`art\interface\*font.art` in `Arcanum1.dat`) holds 225 letters, characters 31 to 255, and 192 to 255
  are Western accented letters. CP1251 text shows as those until the fonts carry Cyrillic there (and the
  two letters at 168 and 184). Nothing is deployed until that is settled.
* **Where loose files go**: `data\dlg`, `data\mes` and `modules\Arcanum\mes` under the game folder. Read
  off the patch's own high resolution script, which puts a loose `.mes` under `data\sound` and loose maps
  under `modules\Arcanum\maps` to be read over the archives. Not tried in the game.
* **Archive order** is taken to be by name, the later over the earlier (the patch names its optional
  archives `ArcanumX...` and the high resolution one `ArcanumZ...`). Not read in the engine.
* **Text outside these folders** that the game has (`rules`, `oemes`, `semes`, `portrait`, the art
  folders' `.mes`, the other modules' archives) is in neither set and not looked at.
* **Replies by sex.** In 1,224 player replies the Russian set has a form for one sex where the patch has one
  reply for both; the build takes the line at the patch's number, which may be the masculine form. Not decided.
* The build follows the owner's own choice of the patch's optional parts; another choice has other files.
* The voices, the films and the slides stay English.

## Rules

* The owner installs, patches and tests the game. Installers are not run from here.
* Commit every finished change; never push unless asked.
* Report what was found, including what was not checked.
