# File formats
- **DATA0, DATA1, DATA2:** u32 count, u32 0x14, 12 zero bytes, then (size, offset, flag) per entry. Not compressed. Only DATA0 holds text and redrawn pictures.
- **String tables** (DATA0 11-25, 660-664): offset table and zero-terminated CP932 strings (`tools/tables.py`).
- **Event scripts** (DATA0 370-495 step 5 = stages, 211 = Talk, 666 = Theater): a container of scripts; a string operand is `4F` + u32 offset, preceded by `42` + speaker number (`tools/script.py`). Codes in the text: `/p` new page, `/e` end, `@lBLU...@@` glossary term.
- **Pictures:** GIM; sprite rectangles are in EBOOT.BIN (`tools/images.py`).
- **Fonts:** PGF (`tools/pgf.py`, `tools/font.py`). Latin glyphs are drawn from Roboto Condensed (SIL Open Font License, `tools/fonts/OFL.txt`); small labels use Fusion Pixel 10px (`tools/fonts/fusion10`). Japanese glyphs stay.
- **EBOOT.BIN:** see the headers of `tools/eboot.py` and `tools/subs.py` for every program change.
- **Install data:** DATA0-2 combined with a repeating key; made by the game from the disc files, so it needs no change.
- **Image:** changed files that grew are placed behind the original end (`tools/isobuild.py`).

## Small text (P6, `tools/smalltext.py`)
- The game has one 14-pixel text size. C6088, C6488 and C6620 draw a text object {pixels, texture width, text width, height} with a scale in f12: 1.0, 0.8 (button prompts, status headings) or 0.7 (status lists), with nearest-pixel sampling. The Japanese original has the same loss of pixels.
- A text texture is 4-bit, 32 rows high, and text uses rows 4-16. The builder (C5B0C) now also draws the string with 11-pixel letters into rows 18-30 and stores their width in the last halfword of the texture (0 = none, for strings with other characters or too wide).
- With a scale below 1 the draw routines show rows 18-30 without scaling, and right-aligned or centred text uses the small width. Ordinary text shows 18 rows instead of 32.
- Button prompts are laid out with the small widths (`smallwidth` in `tools/build.py`), and the factor 0.8 at 177D0 and 17C34 is 1.
