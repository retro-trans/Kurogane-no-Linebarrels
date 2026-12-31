"""Plays a movie from the gallery and photographs it.  python tools/movietest.py N t0-t1 [ISO]   (gallery entry 1 is redirected to movie N in memory only)
Result: work/ui/shots/movie_<N>.png, one picture per ~0.15 s between t0 and t1, plus one picture after the end and one of a second, skipped playback"""
import os,struct,sys,time,base64
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('KL_EMU','headless_7');os.environ.setdefault('KL_FRESH','1');os.environ.setdefault('KL_SPEED','300')
import emu,ppsspp_ctl as P
from PIL import Image,ImageDraw
B=0x08804000;PL=B+0x11c404
def u32(ws,a): return ws.call('memory.read_u32',address=a)['value']
def main(n,t0,t1,iso):
    emu.start(iso);time.sleep(1.5);ws=P.connect(20)
    ws.call('game.state.load',path=os.path.join(emu.ROOT,'work/emulator/states/title.ppst'));time.sleep(.8)
    print('movie name code',hex(u32(ws,B+0xc7d80)));ws.call('memory.write_u32',address=B+0xc7d80,value=0x24060000|n)
    def press(b,w): P.press(ws,[b],5);time.sleep(w)
    for _ in range(4): press('down',.25)
    press('circle',1.8);press('circle',1.8);press('circle',.1)
    im=[];last=None;t=time.time()
    def pts():
        p=u32(ws,PL)
        if not 0x08800000<=p<0x0c000000: return -1
        if u32(ws,p)!=3: return -1
        return max(u32(ws,p+0x58),u32(ws,p+0x64))/90000
    base=None;f=os.path.join(emu.ROOT,'work/ui/shots/_movie.png')
    while time.time()-t<45:
        x=pts()
        if x<=0 or x>400: time.sleep(.01);continue
        if base is None:
            if x>3: time.sleep(.01);continue
            base=0;print('first time stamp %.3f'%x)
        if x-base>=t0-.1:
            P.headless_shot(ws,f);q=Image.open(f).convert('RGB').crop((0,0,480,272));y=pts()
            if y-base>t1 or y<x-1: break
            ImageDraw.Draw(q).text((4,4),'%.2f'%(y-base),fill=(255,255,0));im.append(q)
        else: time.sleep(.01)
    time.sleep(3);P.headless_shot(ws,f);im.append(Image.open(f).convert('RGB').crop((0,0,480,272)))
    c=5;o=Image.new('RGB',(c*484//2,-(-len(im)//c)*138))
    for k,i in enumerate(im): o.paste(i.resize((240,136)),(k%c*242,k//c*138))
    o.save(os.path.join(emu.ROOT,'work/ui/shots/movie_%03d.png'%n));print(len(im),'pictures');ws.close();emu.stop()
if __name__=='__main__': a,b=map(float,sys.argv[2].split('-'));main(int(sys.argv[1]),a,b,sys.argv[3] if len(sys.argv)>3 else 'work/output/test.iso')
