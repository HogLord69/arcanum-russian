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

`source/` and `build/` are git-ignored: none of that text is ours.

## The method

The patch's English files are the skeleton. Entry numbers, dialogue logic and every byte outside the text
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
python tools/build.py      # -> build/rus (laid out as source/eng) and build/report/*.json
python tools/verify.py     # built files against the patch's: same entries, same logic, nothing else moved
python tools/audit.py      # what is still English, by file (a regex narrows it)
```

`build/report/todo.json` lists every line to translate with its English; `review.json` every reused line
to read over, with its class and why (the patch changed it; a question mark, the numbers or the length
do not match; its logic differs).

## Where it stands (2026-12-18)

79,158 texts, 832,761 English words. 75,643 reused and proved. 2,027 reused where the patch changed or
added the line (1,546 reworded, 481 new): to be read, and retranslated where they no longer fit. 1,488
left in English (17,229 words): 215 with no Russian line, 560 where the Russian at that number is the other
kind of line, 713 where the Russian file has Latin text (some of it names). `verify.py`: 0 problems.

## Not done, not decided

* **Not in the game yet.** Nothing is deployed. Where loose files go so the game reads them over its
  archives (`data\dlg`, `data\mes`, `modules\Arcanum\mes`) is not verified.
* **Fonts.** Not checked whether the English game's fonts have Cyrillic. If not, nothing here shows until
  a Cyrillic font is in.
* **Text outside these folders** that the patch ships (rules, `oemes`, the art folders' `.mes`, the
  optional modules' archives) is in neither set.
* **Replies by sex.** In 1,224 player replies the Russian set has a form for one sex where the patch has one
  reply for both; the build takes the line at the patch's number, which may be the masculine form. Not decided.
* The voices, the films and the slides stay English.

## Rules

* The owner installs, patches and tests the game. Installers are not run from here.
* Commit every finished change; never push unless asked.
* Report what was found, including what was not checked.
