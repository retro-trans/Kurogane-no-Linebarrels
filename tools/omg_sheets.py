"""Contact sheets of the textures nested inside models/effects (every MIG. block that is not a file of its own): work/cache/sheets/n<k>.png"""
import os,sys,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import arc,gim,struct
from PIL import Image,ImageDraw
seen=set();ims=[]
for n in (0,1,2):
    d,e=arc.read(gim.U+'DATA%d'%n)
    for i,(s,o,f) in enumerate(e):
        b=bytes(d[o:o+s])
        if b[:4]==b'MIG.': continue
        k=b.find(b'MIG.')
        while k>=0:
            nx=b.find(b'MIG.',k+4);c=b[k:nx if nx>0 else len(b)];h=hashlib.md5(c).digest()
            if h not in seen:
                seen.add(h)
                try:
                    g=gim.Gim(c)
                    if g.ok: ims.append((n,i,g.image()))
                except Exception as x: print(n,i,hex(k),x)
            k=nx
print(len(ims),'different textures')
C=int(sys.argv[1]) if len(sys.argv)>1 else 120;W=H=1500;x=y=r=k=0;sh=Image.new('RGB',(W,H),(70,90,110))
for n,i,im in ims:
    im.thumbnail((C,C))
    if x+im.width>W: x=0;y+=r+10;r=0
    if y+im.height+10>H: sh.save(gim.R+'/work/cache/sheets/n%d.png'%k);k+=1;sh=Image.new('RGB',(W,H),(70,90,110));x=y=r=0
    sh.paste(im.convert('RGB'),(x,y));ImageDraw.Draw(sh).text((x,y+im.height-1),'%d.%d'%(n,i),fill=(255,255,0));x+=max(im.width,34)+3;r=max(r,im.height)
sh.save(gim.R+'/work/cache/sheets/n%d.png'%k);print(k+1,'sheets')
