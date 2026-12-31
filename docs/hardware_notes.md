# Real hardware: what the patch changes and what could go wrong
Only tested in PPSSPP. Points to check first on a PSP:
- **EBOOT.BIN is an unsigned program file.** It needs custom firmware that starts unsigned images.
- **The program is larger.** New strings, tables, code and one subtitle picture are appended behind the original memory area: 11,856 bytes more memory (0.1.2). If memory runs out in a large battle, check this first.
- **DATA0, the fonts, EBOOT.BIN and PIC0.PNG are at the end of the image** because they grew. The image is 1,498,279,936 bytes, below the 1.8 GB of a UMD. Loading times may differ slightly.
- **Help windows** use a larger stack frame in five functions (144 instead of 64 or 80 bytes).
- **Movie subtitle:** three calls of the movie player are redirected. The subtitle is written through the uncached address of the video frame. On hardware, a data cache line still waiting to be written could show as short streaks inside the subtitle. This affects clip 002 only.
- **Old install data:** the game reads DATA0-2 from the Memory Stick when Data Install is on. Install data made with the Japanese version keeps the game in Japanese, and data from an older build keeps the older text. Delete `PSP/SAVEDATA/ULJM05495DAT` or install again.
- **0.1.1, line buffer:** build 0.1.0 could write a dialogue line longer than the 64-byte buffer (stage 23). It did not crash in the emulator; real hardware was not tested. Use 0.1.1.
- **0.1.1, window width:** one constant in the program's window table changed (58 to 66 pixels). No extra memory.
- **0.1.2, small lettering:** six calls of the text code are redirected. Each new text is drawn a second time into the unused lower half of its own texture, before the game's own cache write-back (`sceKernelDcacheWritebackAll`), so the pixels should reach the graphics chip. No extra memory per text. Creating a text takes slightly longer; drawing costs the same.
