# Playtest coverage, build 0.1.0
Headless PPSSPP, no sound, fresh boots. Translation coverage is in `coverage.md`. Nothing was tested on a real PSP.

| Area | Result | How it was reached |
|---|---|---|
| Boot, title, New Game, first scenes | pass | normal play |
| Dialogue, backlog, auto play, skip prompt, controls panel | pass | normal play |
| Suspend save, fresh boot, Continue | pass | normal play |
| Save, fresh boot, Load Game, intermission | pass | the save was made after a stage won with weakened enemies |
| All 26 stages (25 plus the developers' test map): first line, objectives, battle map | pass | stage jump |
| Deployment, commands, moving, attack, forecast, battle scene, stage clear, results, new ability | pass | stage jump, weakened enemies |
| Game over, Continue prompt | pass | stage jump |
| Intermission: Status, Train, Talk, Buy, Sell, Options, Title Screen, Save | pass | after stages 2 and 3 |
| Talk scenes and two of the nine choice windows | pass | stage number changed in memory |
| Glossary links in dialogue | pass | stage jump |
| Gallery: movies, characters, machines, glossary, timer, Linebarrel Theater (5 of 26) | pass | Theater unlocked in memory |
| Tutorial | pass | normal play |
| Data Install: full install, copies compared with the disc, boot with install | pass | normal play |
| Subtitle of clip 002 | in sync, ends on time, gone after skipping, right again on replay | gallery and story |
| Staff credits, whole roll, then the save prompt | pass | test map cleared |

## Not tested
- Real hardware (see `hardware_notes.md`).
- A complete playthrough with ordinary play. Stages were entered directly, so the text inside most battles and the ending scenes were checked only by data comparison and width checks.
- Seven of the nine choice windows, 21 of the 26 Theater skits, most Talk scenes, the Hayase Corps items and abilities of a late save, machine upgrades beyond the first pages.
- Saves made with the Japanese version.

## Build 0.1.1
Stages 1 to 3 were played in order from New Game with weakened enemies, with all menus of the first three intermissions. Five defects were fixed and seen working in 0.1.1. Report, menu checklist and pictures: `work/playtests/linebarrels-20261231/`. The table above was not repeated on 0.1.1 beyond what that report lists.

## Build 0.1.2
Small lettering (B06) checked after a cold boot: pilot, machine, Train and Equip pages, shop, options, gallery, tutorial, timer, deployment, battle menu, weapon list, forecast and battle status page. Stage 2 was started, lost and continued. No HNM attack was learned yet, so names in that list were not seen. No real PSP was used.

## Release 0.8.0
Checked on the release image after a cold boot: all 25 stages opened through the stage shortcut, first line and battle map; the save after stage 3 (made with 0.1.0) loads; status pages; all five tutorial pages; the test map cleared up to the staff credits. The Data Install run of 0.1.0 was not repeated.
