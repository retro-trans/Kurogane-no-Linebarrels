# Changelog
## 0.8.0 (2026-12-31, first public release)
- Same translation and program as test build 0.1.2, built from a clean copy of the disc: unused leftovers of earlier test builds are gone, and four tutorial pictures are redrawn with the final version of their script (a few pixels in the turn list).
- The repository builds this image from a new clone.
- Data Install files made with the Japanese version or with 0.1.0 keep the old text: delete `PSP/SAVEDATA/ULJM05495DAT` or install again.
- Patch: `Kurogane-no-Linebarrels-English-v0.8.0.xdelta`, for the original Japanese image.
  Source image SHA-1 `568509d35f2524ca5b41cbefe49ab9dd633e5bbc`, patched image SHA-1 `b31bcff1833915c604b2e088c64d976a5da91ba7`.

## 0.1.2 (2026-12-31, test build, not released)
- Small lettering: button prompts, status page labels, "Not learned", weapon, item and ability names on status pages, shop headers, "Cost" and "Anim" are clean now. The game shrinks its normal letters to 0.8 or 0.7 for these and drops pixel rows and columns. They now use their own 11-pixel letters, shown without scaling (`tools/smalltext.py`).
- Saves from 0.1.0 and 0.1.1 are not affected. Data Install files made with 0.1.1 can stay: only the program changed. Emulator states from older builds do not fit.
- Patch: `work/output/Kurogane no Linebarrels EN v0.1.2.xdelta` (2,872,189 bytes), for the original Japanese image.
  Source image SHA-1 `568509d35f2524ca5b41cbefe49ab9dd633e5bbc`, patched image SHA-1 `7abfefe5c73984d1929352a1475848bfe988d549`.

## 0.1.1 (2026-12-31, test build, not released)
Fixes from a playtest of stages 1 to 3 (`work/playtests/linebarrels-20261231/report.md`).
- Dialogue: a line break directly behind a blue glossary link was lost and both lines ran together (stages 1, 22, 23). In stage 23 the text left the screen and was longer than the game's line buffer. `tools/check.py` now reports this case.
- Gallery: profiles and glossary entries no longer end in a single word on its own line; the glossary prompt says "Change Page".
- Status: the Train window is 8 pixels wider so that "Accuracy" fits.
- Stage 1: one garbled broken-off line rewritten.
- Saves made with 0.1.0 load. Data Install files made with 0.1.0 or the Japanese version keep the old text: delete `PSP/SAVEDATA/ULJM05495DAT` or install again. Emulator states from 0.1.0 do not fit this build.
- Patch: `work/output/Kurogane no Linebarrels EN v0.1.1.xdelta` (2,868,963 bytes), for the original Japanese image.
  Source image SHA-1 `568509d35f2524ca5b41cbefe49ab9dd633e5bbc`, patched image SHA-1 `2a9388e3311461f5e69bcbb79cda7e1a89db81bd`.

## 0.1.0 (2026-12-31, test build, not released)
First complete English translation of Kurogane no Linebarrels (PSP, ULJM-05495, disc version 1.01).
- Text: all 26 stage scripts, 1,908 talk lines, Linebarrel Theater, battle lines, items, abilities, glossary, gallery, tutorial, menus, system messages, staff credits. 10,711 records plus 287 program strings.
- Pictures: 89 redrawn (menus, battle texts, status pages, episode titles, tutorial, save picture and XMB picture).
- Movies: 58 clips reviewed. Clip 002 has a timed subtitle drawn over the original video.
- Font: proportional English glyphs; coloured glossary terms and button prompts follow the real text width.
- Program: help windows accept longer lines (the original buffer overflowed and crashed with English text).
- Review: accuracy pass against the source, editorial pass, proofreading.
- Fixed during the playtest: "Left" hidden by the machine counter on the deployment screen, "Equip"/"Owned" overlapping in the shop, cut-off names in the gallery timer, one name spelled two ways on a status page, two broken-up battle lines.
- Patch: `work/output/Kurogane no Linebarrels EN v0.1.0.xdelta` (2,868,956 bytes).
  Source image SHA-1 `568509d35f2524ca5b41cbefe49ab9dd633e5bbc`, patched image SHA-1 `15c1a0ee1769241e564fa5f50bc07274b5e56956`.
