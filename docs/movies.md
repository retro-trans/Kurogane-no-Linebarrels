# Movies

58 clips in `PSP_GAME/USRDIR/movie/`. Audio of the ten clips that have a track was transcribed (faster-whisper large-v3) and checked against the loudness curve; three frames per second of every clip were looked at for on-screen text.

- **Songs (000, 037):** the lyrics are not subtitled. The recognition of the sung words is not reliable enough to translate from, and song lyrics are third-party copyrighted text. The game itself shows no lyrics.
- **Subtitles** are drawn over the original video at run time (`tools/subs.py`, cues in `work/translation/en/movies.txt`), so the movies are not re-encoded and the patch stays small.
- **Checked in the emulator:** cue visible in sync, gone at its end, gone after skipping with Cross, in sync again on replay (`tools/movietest.py`). Start and Circle do not skip a gallery movie. In the story (stage 1, clip 002) the cue also appears in sync and ends on time (`tools/movie_story.py`).

| Clip | Seconds | Sound track | Review |
|---|---|---|---|
| 000 | 105.1 | yes | Opening. Sung theme song and title logo only; the lyrics are deliberately not subtitled (see above). |
| 001 | 3.0 | yes | Reviewed, nothing to translate. |
| 002 | 44.8 | yes | One shouted name at 16.9 s: subtitled "Linebarrel!". |
| 003 | 24.0 | no | Reviewed, nothing to translate. |
| 004 | 16.5 | no | Reviewed, nothing to translate. |
| 005 | 13.0 | no | Reviewed, nothing to translate. |
| 006 | 8.7 | no | Reviewed, nothing to translate. |
| 007 | 2.0 | no | Reviewed, nothing to translate. |
| 008 | 8.5 | no | Reviewed, nothing to translate. |
| 009 | 19.0 | no | Reviewed, nothing to translate. |
| 010 | 4.5 | yes | Reviewed, nothing to translate. |
| 011 | 3.0 | no | Reviewed, nothing to translate. |
| 012 | 6.0 | no | Reviewed, nothing to translate. |
| 013 | 9.5 | no | Reviewed, nothing to translate. |
| 014 | 5.5 | yes | Reviewed, nothing to translate. |
| 015 | 15.2 | no | Reviewed, nothing to translate. |
| 016 | 1.4 | no | Reviewed, nothing to translate. |
| 017 | 4.5 | no | Reviewed, nothing to translate. |
| 018 | 2.0 | no | Reviewed, nothing to translate. |
| 019 | 3.6 | yes | Reviewed, nothing to translate. |
| 020 | 5.2 | no | Reviewed, nothing to translate. |
| 021 | 3.8 | no | Reviewed, nothing to translate. |
| 022 | 2.0 | yes | Reviewed, nothing to translate. |
| 023 | 8.0 | no | Reviewed, nothing to translate. |
| 024 | 1.9 | no | Reviewed, nothing to translate. |
| 025 | 4.5 | no | Reviewed, nothing to translate. |
| 026 | 3.0 | no | Reviewed, nothing to translate. |
| 027 | 17.0 | no | Reviewed, nothing to translate. |
| 028 | 15.0 | no | Reviewed, nothing to translate. |
| 029 | 6.0 | no | Map display with decorative lettering, too small to read at the native size. |
| 030 | 4.0 | yes | Reviewed, nothing to translate. |
| 031 | 8.0 | no | Reviewed, nothing to translate. |
| 032 | 3.5 | no | Reviewed, nothing to translate. |
| 033 | 3.0 | no | Reviewed, nothing to translate. |
| 034 | 3.0 | no | Reviewed, nothing to translate. |
| 035 | 7.0 | yes | Reviewed, nothing to translate. |
| 036 | 8.5 | no | Reviewed, nothing to translate. |
| 037 | 276.5 | yes | Ending. Sung song, title logo and copyright line; the staff credits are drawn by the game and are translated as text. |
| 100 | 6.0 | no | Reviewed, nothing to translate. |
| 101 | 3.0 | no | Reviewed, nothing to translate. |
| 102 | 7.5 | no | Reviewed, nothing to translate. |
| 103 | 5.0 | no | Reviewed, nothing to translate. |
| 104 | 9.0 | no | Reviewed, nothing to translate. |
| 105 | 3.7 | no | Reviewed, nothing to translate. |
| 106 | 4.1 | no | Reviewed, nothing to translate. |
| 107 | 4.0 | no | Reviewed, nothing to translate. |
| 108 | 3.0 | no | Reviewed, nothing to translate. |
| 109 | 3.4 | no | Reviewed, nothing to translate. |
| 110 | 4.5 | no | Reviewed, nothing to translate. |
| 112 | 2.5 | no | Reviewed, nothing to translate. |
| 113 | 3.2 | no | Reviewed, nothing to translate. |
| 114 | 5.0 | no | Reviewed, nothing to translate. |
| 115 | 3.2 | no | Reviewed, nothing to translate. |
| 116 | 3.3 | no | Reviewed, nothing to translate. |
| 117 | 3.4 | no | Reviewed, nothing to translate. |
| 118 | 2.0 | no | Reviewed, nothing to translate. |
| 119 | 2.0 | no | Reviewed, nothing to translate. |
| 120 | 3.0 | no | Reviewed, nothing to translate. |
