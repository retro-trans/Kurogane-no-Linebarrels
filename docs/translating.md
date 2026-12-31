# Editing the translation

## Files
After the setup in the [README](../README.md#translate-it) the English is in `work/translation/en/`, one record per line: `number|English`.

| File | Text |
| --- | --- |
| `s370.txt` to `s495.txt` | stage scripts, in steps of 5: `s370` is stage 0, `s495` is stage 25 (the developers' test map) |
| `s211.txt` | Talk scenes between stages |
| `s666.txt` | Linebarrel Theater |
| `t11.txt` to `t25.txt` | menus, battle lines, abilities, weapons, items, names |
| `t660.txt` to `t664.txt` | topics ("About ..."), machine profiles, character profiles, glossary, movie titles |
| `eboot.txt` | text in the program: save messages, staff credits |
| `movies.txt` | timed movie subtitles |

Text inside pictures is in `tools/images.py` and `tools/tutorial.py`. `work/source/jp/`, made from your own disc, holds the Japanese under
the same numbers, with the speaker. `python tools/bilingual.py` puts both side by side in `work/cache/rev/`.

## Rules
- `|` is a line break and `//` starts a new page. In dialogue leave both out unless you need them: lines wrap by themselves, two to a page.
- `{term}` is a blue glossary link. Keep as many as the Japanese line has.
- Choices: one option between each `|`, in the original order, at most 300 pixels wide.
- Keep codes such as `%d` as they are.
- A dialogue line holds 356 pixels and 62 characters. `python tools/check.py` measures every line with the real letter widths.
- Names, terms and character voices are in the [glossary](../work/glossary/glossary.json). Decisions and doubtful readings are in the
  [translation notes](translation_notes.md).

## After editing
```sh
python tools/check.py s370        # one file, or all without a name
python tools/build.py             # build work/output/test.iso
python tools/verify_iso.py        # read the image back and compare
python tools/strip_jp.py          # copy the English to work/translation/en/json/ for git
```
Only the copies in `json/` are committed. Never commit the Japanese script, `work/source/` or a disc image.

`check.py` currently reports three credits names (`t23.3`, `t23.9`, `t23.23`) that are 2 or 3 pixels over a cautious limit. They fit in the game.
