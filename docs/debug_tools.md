# Debug tools
Python 3.11 with Pillow, numpy, capstone, fontTools, OpenCV; run from the project folder. The emulator is the project's own headless, muted PPSSPP (`work/emulator/headless`). Confirm = circle.

| Task | Command |
|---|---|
| Extract disc, archives, text (new clone) | `python tools/iso_extract.py`, `python tools/extract.py`, `python tools/choices.py` |
| Redraw the pictures, list labels with coordinates | `python tools/ui_index.py` -> `work/ui/labels.json`, `work/ui/labelled/` |
| Build the test image | `python tools/build.py [out.iso]` (2 s) |
| Check rows (width, terms, glyphs) | `python tools/check.py [s370 t11 ...]` |
| Compare a built image with source and translation | `python tools/verify_iso.py [iso]` (5 s) -> `docs/coverage.md` |
| Preview text without the game | `python tools/preview.py samples` / `show s370.3` / `pair SHOT.png s370.3` |
| Preview the small lettering | `python tools/smalltext.py` -> `work/ui/preview/smalltext.png` |
| Make and verify the patch | `python tools/package.py 0.1.1 [iso] [scratch file]` |
| Copies for version control | `python tools/strip_jp.py` -> `work/translation/en/json/` |
| Send buttons, take pictures | `python tools/play.py --boot ISO steps...` (steps in the file header) |
| Several tests at once | `python tools/par.py [--title] [--state NAME] "steps" "steps"` -> `work/ui/shots/p<k>.png`. After a rebuild start with `--title` (old states no longer fit) |
| Stop the emulator | `python tools/emu.py stop` (`KL_EMU=headless_2` picks another instance, `KL_MS` a memory stick folder, `KL_FRESH=1` an empty one) |
| Source next to translation | `python tools/bilingual.py` |
| Disassemble | `python tools/eb.py dis 0x2978 20`, `xref`, `func` |
| Movies | `python tools/subs.py` (cue preview), `tools/movietest.py` (gallery), `tools/movie_story.py` (story) |

## Test-only steps (emulator memory, never in the build)
- `stage:N` at the title menu, then New Game: starts stage N (0-24, 25 = developers' test map). Example: `python tools/par.py --state title "stage:6 circle w2 settle s:a"`.
- `weak:0` on a battle map, then act once: ends the stage. `weak:0:1`: the first enemy keeps 1 HP, so a real attack ends it.
- `advance:60`: skips scenes until the stage is over.
- `poke8:10ed35:N` at the save prompt after a stage: the intermission of stage N (Talk partners change with it).
- `poke:110864:ffffffff` at the title: Gallery shows Linebarrel Theater with all skits.

## Addresses (program address; memory = address + 0x08804000; file = address + 0x60)
| Address | Meaning |
|---|---|
| 0x2978, 0x2988 | New Game: next scene type (8 story, 7 intermission), stage number |
| 0x11a3a0, 0x11a3a2 | stage, event |
| 0x11a7ac | pointer to the stage structure; units 0x3ec bytes each, HP u16 at +0x492, 0-9 player, 10+ enemies |
| 0x10ece0, 0x10ed35 | save slot, stage of the save (slots 0x1b60 apart) |
| 0x110844 | seen flags; bit 0x101 + n = Theater skit n |
| 0xC5AF0, 0xF930, 0x11004 | text renderer, coloured terms, glossary cursor |
| 0xC7D7C, 0x11C404 | movie by number, movie player |

Finding the source of a line: search the English in `work/translation/en/`; the number before `|` is the record. `work/source/records.json` lists where it sits in the archive.
