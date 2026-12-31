"""Watches movie 002 with its subtitle during story playback (needs state title from tools/par.py --title); frames -> work/ui/shots/_all.png.  python tools/movie_story.py"""
import sys,time,os
sys.path.insert(0,'tools')
import emu,ppsspp_ctl as P,play,build,font,layout,eboot,subs,smalltext
I=eboot.Image();eboot.patch_text(I,build.width);eboot.patch_prompts(I,build.smallwidth);eboot.patch_frames(I);eboot.patch_windows(I);smalltext.patch(I)
for l in open(build.TR+'eboot.txt',encoding='utf-8'):
    if '|' in l and l[0]!='#': a,t=l.rstrip('\n').split('|',1);I.string(int(a,16)-eboot.SEG,layout.clean(t).replace('|','\n').encode('cp932'))
D=subs.patch(I)+0x08804000
emu.start('work/output/test.iso');time.sleep(2);ws=P.connect(20)
play.run(ws,'w.5 load:title w.6 stage:0 circle w2'.split());t=time.time();shots=[];last=None
while time.time()-t<75:
    m=ws.call('memory.read_u32',address=D)['value'];
    if m==2 and last!=2: t2=time.time()
    if m!=last: print(round(time.time()-t,1),'movie',m,flush=True);last=m
    pl=ws.call('memory.read_u32',address=0x08804000+0x11c404)['value']
    if m==2 and time.time()-t2<4.5: time.sleep(.05)
    elif m==2 and time.time()-t2>12: break
    elif m==2:
        p='work/ui/shots/mw%02d.png'%len(shots);P.headless_shot(ws,p);shots.append(p);time.sleep(.05)
        if len(shots)>120: break
    elif not m: P.press(ws,['cross'],60);P.press(ws,['circle'],5)
    else: P.press(ws,['circle'],3);time.sleep(.06)
print(len(shots))
from PIL import Image
im=[Image.open(p).convert('RGB').crop((0,0,480,272)).resize((240,136)) for p in shots][:78]
if im:
    o=Image.new('RGB',(6*242,-(-len(im)//6)*138))
    for k,i in enumerate(im): o.paste(i,(k%6*242,k//6*138))
    o.save('work/ui/shots/_all.png')
ws.close();emu.stop()
