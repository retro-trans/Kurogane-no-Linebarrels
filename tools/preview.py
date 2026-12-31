"""Text simulator: draws translations with the glyphs and advances of the CONVERTED font (work/cache/font.pgf), as the patched game does.
python tools/preview.py samples                     longest/shortest dialogue, choices, tables, punctuation -> work/ui/preview/samples_*.png
python tools/preview.py show ID [ID...]             the pages of these records -> work/ui/preview/show.png
python tools/preview.py pair SHOT.png ID [page]     simulation above the real screenshot + pixel agreement -> work/ui/preview/pair_<ID>.png"""
import json,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw
import build,font,layout as L,pgf
R=font.R;O=os.path.join(R,'work/ui/preview/');os.makedirs(O,exist_ok=True);F=pgf.PGF(R+'/work/cache/font.pgf');_c={}
def glyph(ch):
    """advance, left, top, w, h, pixels 0..15 as stored in the built font"""
    if ch not in _c:
        i=F.index(ord(ch));x=F.glyph(i) if i else F.glyph(F.index(0x3013));_c[ch]=(x['adv'][0]//64,x['left'],x['top'],x['w'],x['h'],x['px'])
    return _c[ch]
def text(im,x,y,s,col,shadow=None):
    """baseline y; returns the end x"""
    for dx,c in (((1,shadow),) if shadow else ())+((0,col),):
        X=x+dx
        for ch in s:
            adv,l,t,w,h,px=glyph(ch)
            if w: im.paste(c,(X+l,y+dx-t),Image.frombytes('L',(w,h),bytes(v*17 for v in px)))
            X+=adv
    return X
def spans(line):
    r=[];b=0
    for m in re.finditer(r'@l(...)(.*?)@@',line): r+=[(line[b:m.start()],0),(m[2],1)];b=m.end()
    return r+[(line[b:],0)]
def box(lines,name='',bg=None):
    im=bg.copy() if bg else Image.new('RGB',(480,77),(176,178,176));d=ImageDraw.Draw(im)
    if not bg: d.rectangle((0,0,479,6),fill=(52,52,52));d.rectangle((0,72,479,76),fill=(52,52,52));d.rectangle((8,10,82,71),fill=(140,136,136));d.line((82,31,470,31),fill=(140,136,136));d.line((460,33,460,71),fill=(200,60,60))
    text(im,90,25,name,(0,0,0),(255,255,255))
    for k,l in enumerate(lines):
        x=90
        for s,c in spans(l): x=text(im,x,49+15*k,s,(0,0,255) if c else (0,0,0),(200,200,200))
    return im
def pages(i,t):
    g=L.record(i,t);return [p.split('\n') for p in g.replace('/e','').split('/p\n')]
def sheet(ims,name,cols=2):
    w=max(i.width for i in ims)+4;h=max(i.height for i in ims)+4;o=Image.new('RGB',(w*cols,h*-(-len(ims)//cols)),(90,0,90))
    for k,i in enumerate(ims): o.paste(i,(k%cols*w,k//cols*h))
    o.save(O+name);print(O+name,o.size)
def window(lines,w,col=(255,255,255),pitch=16):
    im=Image.new('RGB',(w+16,pitch*len(lines)+8),(60,60,60))
    ImageDraw.Draw(im).line((8+w,0,8+w,im.height),fill=(200,60,60))
    for k,l in enumerate(lines): text(im,8,16+pitch*k,l,col,(0,0,0))
    return im
if __name__=='__main__':
    tr=build.load();rec=json.load(open(R+'/work/source/records.json',encoding='utf-8'));a=sys.argv[1:]
    if a[0]=='samples':
        S=[(max(L.W(re.sub('@l...|@@','',l)) for p in pages(i,t) for l in p),i,t) for i,t in tr.items() if i[0]=='s' and i not in L.CHOICES];S.sort()
        T=[q for q in S if '{' in q[2]]
        sheet([box(p,i) for w,i,t in S[-8:]+S[:4]+T[-6:] for p in pages(i,t)[:1]],'samples_dialogue.png')
        sheet([box(["ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789 !?.,:;'\"()","abcdefghijklmnopqrstuvwxyz -~+*/&%#$<>[]=_^|"],'Glyph test'),box(['AVAWA To Ty. "Quotes" it\'s... Ill 1I!','ffi fl WM mw @ 100% (x2) A-B'],'Punctuation')],'samples_glyphs.png')
        sheet([window(L.record(i,tr[i]).split('\n'),L.CHOICE) for i in L.CHOICES if i in tr],'samples_choices.png')
        for t in (12,14,16,18,20,22):
            q=sorted((max(map(L.W,L.table(t,tr[i]).split('\n'))),i) for i in tr if i.startswith('t%d.'%t))[-6:];sheet([window(L.table(t,tr[i]).split('\n'),L.TABLE[t]) for _,i in q],'samples_t%d.png'%t)
        for t in (13,15,17,19,21,23,24,25,664):
            q=sorted((L.W(tr[i]),i) for i in tr if i.startswith('t%d.'%t))[-12:];sheet([window([tr[i]],max(b for b,_ in q)) for _,i in q],'samples_t%d.png'%t,3)
        for t in (661,662,663):
            q=sorted((len(L.table(t,tr[i]).split('\n')),i) for i in tr if i.startswith('t%d.'%t))[-4:];sheet([window(L.table(t,tr[i]).split('\n'),L.TABLE[t]) for _,i in q],'samples_t%d.png'%t)
    elif a[0]=='show': sheet([box(p,i) for i in a[1:] for p in pages(i,tr[i])],'show.png')
    else:
        g=Image.open(a[1]).convert('RGB').crop((0,195,480,272));p=pages(a[2],tr[a[2]])[int(a[3]) if len(a)>3 else 0];s=box(p)
        o=Image.new('RGB',(960,312));o.paste(s.resize((960,154),0),(0,0));o.paste(g.resize((960,154),0),(0,158));o.save(O+'pair_%s.png'%a[2])
        A=np.asarray(s.crop((88,36,458,70)).convert('L')).astype(int)<70;B=np.asarray(g.crop((88,36,458,70)).convert('L')).astype(int)<70
        print(a[2],'dark pixels simulated %d, game %d, common %d'%(A.sum(),B.sum(),(A&B).sum()))
