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

The English files the installed game reads (`source/game`; without it `source/eng`) are the skeleton. Entry
numbers of NPC lines, dialogue logic and every byte outside the text fields stay the patch's. A text comes
from, in order of trust (`tools/build.py`, whose top says more):

1. `overrides/` : translation written by hand. One JSON per file, UTF-8, beside the file's place:
   `overrides/data/dlg/01000.json` (a dialogue by its five-digit number), `overrides/data/mes/spell.json`,
   `overrides/modules/mes/gamebook.json`. `{"12": "text"}`, or `{"12": ["to a man", "to a woman"]}` for an
   NPC's line. `tools/put.py FILE.json` merges a batch in. Under them `build/generated` (git-ignored):
   drafts a tool makes from existing Russian (`tools/racedraft.py`, the Race Mod's greetings).
2. The Multiverse Edition's Russian, found through its own English, only where that English is this very
   text (spaces apart), the line is the same kind (an NPC's line, or a player's reply) and in Russian:
   **proved** the same file and number; **moved** the same file, another number; **elsewhere** another
   file, one and the same Russian wherever that English stands; **variant** several Russians for that
   English, the commonest; **near** the same English but for capitals and punctuation.
3. **changed**: the Russian of the same number although its English is another text. Each was read:
   `overrides/_read.json` lists those whose Russian stands (**read**), `overrides/_edits.json` pieces
   replaced in the Russian (**edited**: so the edition's own text is not copied into this repository),
   and the rest were written anew as overrides.
4. **kept**: the Multiverse Edition's own Russian files have this very English, untranslated. Read one by
   one (2026-12-18): 35 were sentences and are translated as overrides; the 303 left are not text a
   player reads and must stay as they are: the words typed to followers (`broadcast.mes`), the language
   code (`language.mes`), the stat names the game uses as keys (`stat.mes` 0 to 27; the names shown are
   further down the file, in Russian), the sleep-talk filter, engine codes in three dialogue lines, and
   developers' labels (`spell.mes` 80 to 222 and 815 to 918: "MI:", "Tech:", "UNUSED").

Two more notes files say what a reading came to: `overrides/_seen.json` (a line found by its text and
flagged for a question mark, a number or its length was read and is right).

**The two languages of the Multiverse Edition are paired by logic, not by number** (`build.py` units,
align). Its Russian dialogue files give a woman's version of a reply a number of its own, right after
the man's, and move the later replies of that block up; its English files do not. Paired by number, 314
lines of the first build had another line's Russian. A dialogue's two files are laid side by side by
each line's speaker, test, response and result; a stretch where those differ, as long on one side as on
the other, is taken in order where each pair agrees on the names, numbers and bracketed asides it holds
and on whether it asks. What is left (a hundred or so entries, most in 01718 and 01979, which the two
files have in different versions) is paired by number, marked unsure and never counted as proved.

**Replies by the player's sex** (`build.py` split_replies; `--no-split` turns it off). Where the Russian
files have a man's and a woman's wording of a reply and the patch has one reply for both, the build does
what those files do: the reply becomes the man's (sex field 1) and a copy with the woman's words (sex
field 0) goes on the next number, the replies after it in that block moved up as needed, as many of a
block's replies as there is room for before the next NPC line. No NPC line is renumbered (other lines and
scripts lead to those). 586 replies split in 164 files. The 210 with no room, and a dozen whose Russian
was for one sex with no twin, are reworded by hand to fit either sex (overrides; no past tense or
adjective of the speaker). `build/report/splits.json` says what was added and renumbered, and `verify.py`
checks that the added lines are only that.

**How the engine takes replies** (read in the open rebuild of the game's code, github.com/alexbatalov/
arcanum-ce `src/game/dialog.c`, and its file layer `tig`): a dialogue's entries are sorted by number
after loading; an NPC line's replies are the entries after it up to the next NPC line; a reply is offered
if its sex field is empty or equals the player's sex, its intelligence and test pass, the first five so.
So an added reply for the other sex is never offered beside its twin and file order does not matter. In
the file layer the archive or folder added last is searched first, and a folder is searched like an
archive: loose files under `data` and `modules\Arcanum` are read over the archives.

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
python tools/vanilla.py "F:\GOG Games\Arcanum" --installed   # what the patched game reads -> source/game, the skeleton
python tools/ame.py        # the Multiverse Edition's two languages and fonts out of source/ame
python tools/racedraft.py  # the Race Mod's greetings from their twins -> build/generated (before build.py)
python tools/build.py      # -> build/rus (laid out as the skeleton) and build/report/*.json
python tools/fonts.py      # the Cyrillic fonts -> build/rus/data/art/interface; do they cover the text
python tools/pictures.py "F:\GOG Games\Arcanum"   # the pictures with words, in Russian, where they fit the game
python tools/verify.py     # built files against the patch's: same entries, same logic, nothing else moved
python tools/audit.py      # what is still English, by file (a regex narrows it)
python tools/deploy.py "F:\GOG Games\Arcanum"   # loose files into the game (--dry-run, --remove)

python tools/worksheet.py  # what is still to translate -> build/work/new.json, similar.json
python tools/glossary.py "Black Root" "Expert"   # how the existing Russian renders a name or a term
python tools/put.py build/work/batch.json        # hand translations into overrides/
python tools/prune.py      # after the pairing gets better: drop hand work the edition's own text now covers
```

python tools/modules.py GAME (the extra modules) and `tools/pack.py NAME.zip` (the deploy as one zip) are the other two.
The whole chain: `racedraft.py`, `build.py`, `fonts.py`, `pictures.py GAME`, `modules.py GAME`, `verify.py`, `deploy.py GAME`.
`build/report/todo.json` lists every line to translate with its English; `review.json` every reused line
worth a look, with why (both empty now).

## Where it stands (2026-12-18)

80,658 texts on the installed game's files; none to do and none on the review list. 75,368 proved, 3,093
moved, 84 elsewhere, 126 variant, 162 near; 1,377 written by hand (672 of them the Race Mod's greetings:
548 adapted, 124 written; 221 replies reworded to fit either sex); 86 read and left, 59 edited; 303 kept
in English (above). `verify.py`: 0 problems (807 files, 91,727 entries, 586 lines added for the other
sex). `fonts.py`: all 33 fonts cover the text.

**Pictures** (`tools/pictures.py`): the Multiverse Edition's Russian character sheet and six town maps
(its high resolution set is the patch's `ArcanumZHighResBorders.dat` picture for picture and size for
size), 28 world map tiles with place names and two ending slides (the game's own are byte for byte that
edition's English ones).

**In the game**: `deploy.py` wrote this build, 877 loose files (14.5 MB: 713 dialogues, 70 and 24 message
files, 33 fonts, 7 interface pictures, 28 world map tiles, 2 slides), under `F:\GOG Games\Arcanum`;
`build/deployed.json` lists them and `deploy.py GAME --remove` takes exactly those out. The game is the
GOG 1.0.7.4 with the patch whole (its `Arcanum.exe` is 2,048,000 bytes; the stock one 2,011,136: the
owner once ran the game's installer over the patch and then the patch again) and the high resolution
patch at 1280 x 720. **Not seen in the game by anyone yet.**

**The extra modules** (2026-12-19; the owner: "I need the patch itself to be in russian"): Vormantown and the
seven small ones the patch installs, 5,370 texts, built by the same `build.py` and `verify.py` through
`tools/modules.py` into `build/mod/<module>` (hand lines in `overrides/mod/<module>`, the Multiverse
Edition's languages of each, then the main game's): none to do, 0 problems, and 13 ending slides. They go
loose under `modules\<module>`. `documents/` is the patch's readme, keys, cheat mode, command line, credits
and an account of `HighRes\config.ini` in Russian (our own translation), laid beside the English ones as
"... (RUS).txt". `config.ini` itself is read as code by the patch's script and is left alone. The patch's
installer is English and is not rebuilt.

**GitHub**: HogLord69/arcanum-russian, release v0.9.0 with the pack of 877 files. It was private when the pack
was attached on 2026-12-18 and was made public from the owner's account at 2026-12-19 00:06 UTC. The pack
holds the game's text and the Multiverse Edition's work: check the visibility before every upload.

## Not done, not decided

* **Nothing else in the game is text a player reads** (looked through every `.mes` and `.txt` of the
  installed archives outside `mes` and `dlg`): the art folders' `.mes` are file lists, `rules` numbers
  and keys (`maplist.mes`, `townmap.mes` name map folders), `oemes` and `semes` the editors' own notes,
  `sound` file names.
* **The splash pictures** and **the start-up font** in `tig.dat` are the game's own.
* The build follows the owner's own choice of the patch's optional parts and of the high resolution
  patch; another choice has other files (run `vanilla.py --installed` and the chain again).
* The voices and the films stay English: there is no Russian recording in anything at hand.

## Rules

* The owner installs, patches and tests the game. Installers are not run from here.
* Commit every finished change; never push unless asked.
* Report what was found, including what was not checked.
