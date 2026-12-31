"""Run input steps against this project's headless PPSSPP (muted: no audio device).
python tools/play.py [--boot ISO] step...   steps: cross circle start up ... | x5:cross | w1.5 (seconds) | s:name (work/ui/shots/name.png)
| save:name / load:name (state) | hold:button:frames | settle (wait for a still picture) | sheet:name (contact sheet of all shots of this call)
| stage:N (test only, at the title menu: New Game starts at stage N, 0-25) | inter:N (same, but New Game opens the intermission menu after stage N) | weak:HP or weak:HP:FIRST (test only: sets the HP of all enemies, of the first one separately) | advance:SECONDS (skip scenes until the stage is over) | poke:vaddr:value, poke8:vaddr:value (hex, program address)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emu, ppsspp_ctl as P
from PIL import Image
SH = os.path.join(emu.ROOT, 'work', 'ui', 'shots')
def run(ws, steps):
    shots = []
    for s in steps:
        if s[0] == 'w' and s[1:].replace('.', '').isdigit(): time.sleep(float(s[1:]))
        elif s.startswith('s:'):
            p = os.path.join(SH, s[2:] + '.png'); P.headless_shot(ws, p); shots.append(p)
        elif s.startswith('save:') or s.startswith('load:'):
            f = os.path.join(emu.ROOT, 'work', 'emulator', 'states', s[5:] + '.ppst'); print(s, {k: v for k, v in ws.call('game.state.' + s[:4], path=f).items() if k != 'ticket'})
        elif s == 'settle':                                     # wait until the picture is lit and stands still (fades, loading)
            p = os.path.join(SH, '_settle_%s.png' % emu.INST); last = None; ok = 0; t = time.time()
            while ok < 2 and time.time() - t < 12:
                P.headless_shot(ws, p); im = Image.open(p).convert('L').resize((60, 34)); b = im.tobytes()
                ok = ok + 1 if last and max(b) > 60 and sum(abs(x - y) for x, y in zip(b, last)) < 1.5 * len(b) else 0; last = b; time.sleep(.12)
        elif s.startswith(('stage:', 'inter:')):                # patches the New Game code in emulator memory only
            n = int(s[6:]); ws.call('memory.write_u32', address=0x08804000 + 0x2988, value=0x24040000 | n)
            if s[0] == 'i': ws.call('memory.write_u32', address=0x08804000 + 0x2978, value=0x24020007)
        elif s.startswith('weak:'):                             # unit k = stage structure + k * 0x3ec, current HP = u16 at +0x492; 0-9 player, 10+ enemies
            f = [int(x) for x in s[5:].split(':')]; g = ws.call('memory.read_u32', address=0x08804000 + 0x11a7ac)['value']; n = 0
            for k in range(10, 30):
                a = g + 0x492 + k * 0x3ec; h = ws.call('memory.read_u16', address=a)['value']
                if h: ws.call('memory.write_u16', address=a, value=f[1] if len(f) > 1 and n == 0 else f[0]); n += 1; print('unit', k, 'HP', h)
        elif s.startswith('advance:'):                          # fast-forward, page, and skip scenes until the stage structure is gone (save prompt / intermission) or N seconds pass
            t = time.time()
            while time.time() - t < float(s[8:]) and ws.call('memory.read_u32', address=0x08804000 + 0x11a7ac)['value']:
                P.press(ws, ['cross'], 120); P.press(ws, ['circle'], 5); time.sleep(.3); P.press(ws, ['ltrigger'], 5); time.sleep(.5); P.press(ws, ['circle'], 5); time.sleep(.6)
            print('advance', round(time.time() - t, 1), 's')
        elif s.startswith('poke8:'):
            _, x, v = s.split(':'); ws.call('memory.write_u8', address=0x08804000 + int(x, 16), value=int(v, 16))
        elif s.startswith('poke:'):
            _, x, v = s.split(':'); ws.call('memory.write_u32', address=0x08804000 + int(x, 16), value=int(v, 16))
        elif s.startswith('hold:'):
            _, b, f = s.split(':'); P.press(ws, [b], int(f))
        elif s.startswith('sheet:'):
            im = [Image.open(p).convert('RGB').crop((0, 0, 480, 272)) for p in shots]; c = min(3, len(im)); r = -(-len(im) // c)
            o = Image.new('RGB', (c * 484, r * 276), (255, 0, 255))
            for k, i in enumerate(im): o.paste(i, (k % c * 484, k // c * 276))
            o.save(os.path.join(SH, s[6:] + '.png'))
        else:
            n, b = (int(s[1:s.index(':')]), s[s.index(':') + 1:]) if s[0] == 'x' and ':' in s else (1, s)
            for _ in range(n): P.press(ws, [b], 5); time.sleep(.12)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--boot']: emu.start(a[1]); a = a[2:]; time.sleep(2)
    M = {}
    a = [y for x in a for y in M.get(x, x).split()]
    ws = P.connect(20); run(ws, a); ws.close()
