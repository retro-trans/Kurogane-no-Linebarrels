# Kurogane no Linebarrels — translation project

An English translation of **Kurogane no Linebarrels** (鉄のラインバレル; PSP, Hudson, 2009), also known as *Linebarrels of Iron*, and the
tools it is built with. It supports the Japanese disc **ULJM-05495, version 1.01**. Other editions and versions have not been checked.

## Contribute

The whole script is translated, but no human has proofread it yet, and only the first three stages have been played through in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a reader or a player are listed under [Status](#status).

## Play it

The latest release is **[v0.8.0](https://github.com/retro-trans/Kurogane-no-Linebarrels/releases/tag/v0.8.0)**, the first public one. It covers:

- The scripts of all 25 stages, the Talk scenes between stages, and the Linebarrel Theater skits.
- Battle lines, menus, tutorial, weapons, items, abilities, gallery, glossary, save messages and staff credits.
- 89 pictures with text, such as menu titles, status pages and episode titles.
- A proportional English font, and separate small letters for button prompts and status pages.

Voices stay in Japanese. So do the title logo, the copyright line and a few shop signs in the backgrounds. The opening and ending songs have
no subtitles.

### Apply

The easiest way is [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest). Open **Automatic**, click
**Refresh catalog**, select your Japanese `.iso`, choose **Latest** and click **Patch**. Or patch it yourself:

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PSP | Japanese, ULJM-05495, version 1.01 | plain `.iso` image (unpack a CSO first) | `Kurogane-no-Linebarrels-English-v0.8.0.xdelta` |

Your image must match these values:

| | |
| --- | --- |
| Size | 1,369,473,024 bytes |
| SHA-1 | `568509d35f2524ca5b41cbefe49ab9dd633e5bbc` |
| MD5 | `08291b425283323e6250dc7a0a062352` |
| SHA-256 | `bb68a284da2f2af46d36cd27719cd7de720c33c230e33e5ce3b89dd42ff2db89` |

Use Delta Patcher, or xdelta3 on the command line:

    xdelta3 -d -s "Kurogane no Linebarrels (Japan).iso" Kurogane-no-Linebarrels-English-v0.8.0.xdelta "Kurogane no Linebarrels (English v0.8.0).iso"

The result must have the SHA-1 `b31bcff1833915c604b2e088c64d976a5da91ba7`.

- **Start the patched game from a cold boot.** Emulator save states keep the old program in memory.
- **Old Data Install files keep the Japanese text.** Delete `PSP/SAVEDATA/ULJM05495DAT`, or install again. Your saves are in other folders.
- Saves from the Japanese version have not been tested.
- Tested in PPSSPP only. A real PSP needs custom firmware; see the [hardware notes](docs/hardware_notes.md).

## Check the translation

After the setup below, this writes the Japanese from your own disc beside our English, with the speaker, into `work/cache/rev/`:

```sh
python tools/bilingual.py
```

The English is stored by record number. The Japanese script is not in this repository.

## Translate it

To fix a line, or to take the game into another language, start with **[docs/translating.md](docs/translating.md)**.

You need two files from your own copy of the game:

1. The disc image as a plain `.iso` (unpack a CSO first). Put it in this folder. Its name must contain `(Japan)`, for example
   `Kurogane no Linebarrels (Japan).iso`.
2. The decrypted program file. PPSSPP writes it when `DumpDecryptedEboots = True` is set in `ppsspp.ini` and the game is started once:
   `PSP/SYSTEM/DUMP/ULJM05495_EBOOT.BIN` in its memory stick folder. Copy it to `work/source/eboot/EBOOT.dec.bin`.

The disc image must match the checksums [above](#apply).

Set up once:

```sh
python tools/iso_extract.py "Kurogane no Linebarrels (Japan).iso" work/source/disc
python tools/extract.py                # Japanese text, for your eyes only
python tools/choices.py                # find the choice windows
python tools/strip_jp.py --restore     # English text files, ready to edit
python tools/font.py                   # English font
python tools/images.py                 # redraw the pictures
python tools/tutorial.py               # redraw the tutorial pages
```

Then edit `work/translation/en/*.txt`, and:

```sh
python tools/check.py                  # widths, line counts, glossary links
python tools/build.py                  # build work/output/test.iso
python tools/verify_iso.py             # read the image back and compare it
```

Without edits, a build of the tag `v0.8.0` gives the released image. Other library versions may draw a few pixels differently, so trust
`verify_iso.py`, which must report 0 problems.

## What is here

| Path | Contents |
| --- | --- |
| [docs/translating.md](docs/translating.md) | **start here**: which file holds what, and the rules for editing a line |
| [docs/translation_notes.md](docs/translation_notes.md) | wording decisions, doubtful readings, toned-down lines |
| [docs/debug_tools.md](docs/debug_tools.md) | every tool, shortcuts for testing scenes, addresses |
| [docs/formats.md](docs/formats.md) | how the archives, scripts, fonts and small text work |
| [docs/coverage.md](docs/coverage.md) | translated records, file by file |
| [docs/playtest.md](docs/playtest.md) | what has been tested, and how |
| [docs/movies.md](docs/movies.md) | review of all 58 movies |
| [docs/hardware_notes.md](docs/hardware_notes.md) | what to check first on a real PSP |
| [tools/](tools) | extraction, build, checking, patch and playtest tools |
| [work/translation/en/json/](work/translation/en/json) | the English translation |
| [work/glossary/glossary.json](work/glossary/glossary.json) | names, terms and character voices |
| [work/ui/labels.json](work/ui/labels.json) | position and size of the labels in redrawn pictures |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

You need Python 3.11 or newer:

```sh
pip install pillow numpy capstone fonttools opencv-python
```

The tools read your disc image and never change it. The English copy goes to `work/output`. To make an xdelta patch with
`tools/package.py`, put [xdelta3](https://github.com/jmacd/xdelta) at `tools/xdelta3.exe`. The playtest tools (`emu.py`, `play.py`, `par.py`)
also need a headless PPSSPP in `work/emulator/headless`. You do not need them to build.

## Do not sell this

This translation is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game that belongs to its owners. This repository has no disc image and no Japanese script.
You need your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The translation is machine-produced
and then edited by machine passes.

Fonts: Roboto Condensed and Roboto SemiCondensed by The Roboto Project Authors ([license](tools/fonts/OFL.txt)) and
[Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font) by TakWolf ([license](tools/fonts/fusion10/OFL.txt)).

## Status

| | |
| --- | --- |
| Translation | 10,711 of 10,712 records (the last one is empty in the Japanese game), 287 program strings, 89 pictures |
| Human proofreading | not started. The script has had three machine passes: accuracy, editing, proofreading |
| Playtesting | partial, in PPSSPP only |

**Played in English:** stages 1 to 3 in order, with every menu of the first three intermissions, the gallery and the tutorial. Enemies were
weakened to save time. Every other stage was opened through a debug shortcut and checked up to its battle map.

**Not played yet:** stages 4 to 25 in normal play, the ending scenes, seven of the nine choice windows, 21 of the 26 Linebarrel Theater
skits, most Talk scenes, and anything on a real PSP.

**Doubtful:** many staff names in the credits are readings of kanji that we could not confirm. See the
[translation notes](docs/translation_notes.md).

[CHANGELOG.md](CHANGELOG.md) lists every version.
