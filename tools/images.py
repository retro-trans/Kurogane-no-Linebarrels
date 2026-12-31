"""Redraws every picture that contains Japanese text (DATA0) and writes
  work/cache/images/<index>.gim   new images, picked up by tools/build.py
  work/cache/rects.json           {EBOOT file offset of a sprite rectangle: [x,y,w,h]}
Sprite sheets are repacked: the rectangle tables live in the EBOOT, so a label may be wider than the original.
python tools/images.py            build all     previews: work/cache/img/new_<index>.png"""
import json,os,struct,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import gim
R=gim.R;F=os.path.join(R,'tools/fonts/');OUT=os.path.join(R,'work/cache/images/');[os.makedirs(os.path.join(R,'work/cache',x),exist_ok=True) for x in ('images','img')];EB=open(os.path.join(R,'work/source/eboot/EBOOT.dec.bin'),'rb').read()
RC=F+'Roboto_Condensed-Bold.ttf';RS=F+'Roboto_SemiCondensed-Bold.ttf';PX=F+'fusion10/fusion-pixel-10px-proportional-latin.otf'
RECT={};SRC=dict(gim.items(0))
def rect(o): return struct.unpack_from('<4H',EB,o)
def mask(t,font,size,squeeze=1.0,mono=False):
    """text -> L mask, cropped left/right; arrows are drawn as shapes. Row 0 = font ascent"""
    f=ImageFont.truetype(font,size);asc,desc=f.getmetrics();H=asc+desc;x=0;S=1 if mono else 4
    if not mono: f=ImageFont.truetype(font,size*S)
    im=Image.new('L',(int(size*S*len(t)*1.2)+60,H*S),0);d=ImageDraw.Draw(im)
    if mono: d.fontmode='1'
    x=4*S;cap=f.getbbox('H',anchor='ls');ch=-cap[1]
    for part in __import__('re').findall('[↑↓]|[^↑↓]+',t):
        if part in '↑↓':
            w=max(5*S,int(ch*.62));y0=asc*S-ch;y1=asc*S;m=w//2;h=(y1-y0)//2+S//2;st=max(S,w//3)
            tri=[(x,y0+h),(x+m,y0),(x+w,y0+h)] if part=='↑' else [(x,y1-h),(x+m,y1),(x+w,y1-h)]
            x+=S;tri=[(a+S,b) for a,b in tri];d.polygon(tri,fill=255);d.rectangle((x+m-st//2,y0+(h-S if part=='↑' else 0),x+m+st//2,y1-(0 if part=='↑' else h-S)),fill=255);x+=w+S
        else: d.text((x,asc*S),part,font=f,fill=255,anchor='ls');x+=d.textlength(part,font=f)
    b=im.getbbox() or (0,0,1,1);im=im.crop((b[0],0,b[2],im.height))
    if S>1 or squeeze!=1: im=im.resize((max(1,round(im.width/S*squeeze)),H),Image.LANCZOS)
    return im
def pad(m,w,h,x,y): o=Image.new('L',(w,h),0);o.paste(m,(x,y));return o
def grow(m,r):
    """outline of radius r (round)"""
    a=np.pad(np.asarray(m).astype(int),r);o=a.copy()
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            if dx*dx+dy*dy<=r*r+r*.6: o=np.maximum(o,np.roll(np.roll(a,dy,0),dx,1))
    return Image.fromarray((o[r:-r,r:-r] if r else o).astype(np.uint8))
def grad(w,h,stops,top=0,bot=None):
    bot=h if bot is None else bot;a=np.zeros((h,w,4),np.uint8);ys=np.clip((np.arange(h)-top)/max(1,bot-top-1),0,1)
    for c in range(3): a[...,c]=np.interp(ys,[s[0] for s in stops],[s[1][c] for s in stops])[:,None]
    a[...,3]=255;return Image.fromarray(a,'RGBA')
def layer(base,m,color):
    c=color if isinstance(color,Image.Image) else Image.new('RGBA',base.size,tuple(color)+((255,) if len(color)==3 else ()));c=c.copy();c.putalpha(Image.fromarray((np.asarray(m).astype(int)*np.asarray(c.getchannel('A'))//255).astype(np.uint8)));return Image.alpha_composite(base,c)
def label(t,h,size,fill,lines,font=RC,dy=0,side=None,squeeze=1.0,mono=False,minw=0):
    """one label of height h. fill: colour or gradient stops; lines: [(radius, colour)...] outermost first"""
    m=mask(t,font,size,squeeze,mono);side=max([r for r,_ in lines]+[0]) if side is None else side;w=max(minw,m.width+2*side)
    a=np.asarray(m);f=ImageFont.truetype(font,size);asc=f.getmetrics()[0];cap=-f.getbbox('H',anchor='ls')[1];y=(h-cap)//2-(asc-cap)+dy
    m=pad(m,w,h,(w-m.width)//2,y);o=Image.new('RGBA',(w,h),(0,0,0,0))
    for r,c in lines: o=layer(o,grow(m,r),c)
    return layer(o,m,grad(w,h,fill,(h-cap)//2+dy,(h-cap)//2+dy+cap) if isinstance(fill,list) else fill)
class Sheet:
    def __init__(s,i): s.i=i;s.g=gim.Gim(SRC[i]);s.im=s.g.image();s.old=s.im.copy()
    def clear(s,x,y,w,h,c=(0,0,0,0)): s.im.paste(c,(x,y,x+w,y+h))
    def put(s,im,x,y): s.im.paste(im,(x,y))
    def pack(s,labels,area,used=None):
        """labels: [(image, [rect offsets])]; area: (x0,y0,x1,y1) free rectangle; rows of equal height"""
        x,y,x1,y1=area;x0=x;h=max(l.height for l,_ in labels)
        for l,offs in sorted(labels,key=lambda q:-q[0].width) if used=='sort' else labels:
            if x+l.width>x1: x=x0;y+=h
            if y+h>y1 or x+l.width>x1: raise ValueError('sheet %d full (%s)'%(s.i,offs))
            s.put(l,x,y)
            for o in offs: RECT[o]=[x,y,l.width,l.height]
            x+=l.width
        return y+h
    def fit(s,labels,area):
        """best-fit rows (widest first)"""
        x0,y0,x1,y1=area;h=max(l.height for l,_ in labels);rows=[]
        for l,offs in sorted(labels,key=lambda q:-q[0].width):
            c=[r for r in rows if x1-r[0]>=l.width];r=min(c,key=lambda r:x1-r[0]-l.width) if c else None
            if r is None:
                r=[x0,y0+h*len(rows)];rows.append(r)
                if r[1]+h>y1: raise ValueError('sheet %d full: %d rows of %d'%(s.i,len(rows),h))
            s.put(l,r[0],r[1])
            for o in offs: RECT[o]=[r[0],r[1],l.width,l.height]
            r[0]+=l.width
        return y0+h*len(rows)
    def save(s):
        b=s.g.set(s.im);os.makedirs(OUT,exist_ok=True);open(OUT+'%d.gim'%s.i,'wb').write(b);n=gim.Gim(b).image()
        bg=Image.new('RGBA',n.size,(70,90,110,255));bg.alpha_composite(n);bg.convert('RGB').save(R+'/work/cache/img/new_%d.png'%s.i)
def table(start,n): return [(start+8*k,rect(start+8*k)) for k in range(n)]
def bypos(tab,names):
    """{(x,y): text} -> {text: [offsets]} for every table entry at that position"""
    r={}
    for o,(x,y,w,h) in tab:
        if (x,y) in names: r.setdefault(names[(x,y)],[]).append(o)
    miss=set(names)-{(q[0],q[1]) for _,q in tab};return r,miss
T=table(0x1089c0,239)+table(0x109138,199)       # 596, 597, 598, 595 (in this order)
B597=next(o for o,q in T if q==(0,0,48,10));B598=next(o for o,q in T if q==(0,0,12,13))
def cut(a,b): return [t for t in T if a<=t[0]<b]
# ---- 598: small orange battle texts, 14 px rows
def s598():
    N={(193,0):'Hit',(230,0):'Critical',(302,0):'Miss',(410,0):'Rampage',(0,13):'Funds',(26,13):'Vigor↑',(74,13):'EM Camo',(124,13):'NP Heal',(171,13):'Vigor↑',(219,13):'Vigor↑',(267,13):'Reversal',(293,13):'Counter',(319,13):'Combo',(369,13):'Defense↑',(417,13):'Focus↑',(465,13):'Speed↑',
    (0,27):'EX Turn',(58,27):'Focus↑',(106,27):'Wrath',(132,27):"Hair's Breadth",(180,27):'Guts',(218,27):'Hayase Corps',(268,27):'Imagine',(318,27):'Factor Eye',(402,27):'D-SOIL',(451,27):'D-SOIL',(0,41):'D-SOIL',(49,41):'Binder Guard',(147,41):'Plasma Barrier',(232,41):'Beam Reduced',(317,41):'Afterimage',(343,41):'EM Camo',(393,41):'Override',
    (0,55):'Fireproof Armor',(50,55):'Speed↑',(86,55):'Armor↑',(122,55):'Mobility↑',(170,55):'Mobility↑',(218,55):'Speed↑',(254,55):'Armor↑',(290,55):'Mobility↑',(338,55):'Mobility↑',(386,55):'EM Camo',(293,111):'Laser Reduced',(0,69):'Focus↓',(48,69):'Focus↓',(96,69):'Mobility↓',(144,69):'Armor↓',(180,69):'Attack↓',(216,69):'Speed↓',(252,69):'Resist↓',(288,69):"Can't Move",(338,69):"Can't Attack",(388,69):'No HNM',
    (0,83):'No Items',(74,83):'Stopped',(100,83):'Burning',(126,83):'Speed↑',(162,83):'Speed↑',(198,83):'HP Heal',(245,83):'EN Heal',(291,83):'NP Heal',(338,83):'Vigor↑',(386,83):'Status Cured',(460,83):'Vigor↑',(33,97):'NP Heal',(80,97):'Vigor↑',(128,97):'Vigor↑',(176,97):'HP Heal',(223,97):'HP Heal',(270,97):'HP Heal',(317,97):'HP Heal',(364,97):'HP Heal',(411,97):'HP Heal',(458,97):'Vigor↓',
    (0,111):'Stalled',(26,111):'Gravity Recoil',(76,111):'EN Leak',(122,111):'Fear',(148,111):'EN Drain',(194,111):'HP Drain',(241,111):'KO',(267,111):'Supply',(366,111):'Speed↑',(413,111):'Speed↓',(460,111):'Power Counter',(447,69):'Do or Die',(0,125):'Full Heal'}
    s=Sheet(598);tab=cut(B598,0x109140+8*92);names,miss=bypos(tab,N);assert not miss,miss
    # kept: digits (0..193 of row 0), LevelUP!, SEARCH..., SP+
    keep=[(s.old.crop((436,55,511,69)),[o for o,q in tab if q[:2]==(436,55)]),(s.old.crop((0,97,33,111)),[o for o,q in tab if q[:2]==(0,97)]),(pic(s.old.crop((327,0,410,13)),14),[o for o,q in tab if q[:2]==(327,0)])]
    s.clear(193,0,319,14);s.clear(0,13,512,126)
    st=[(0,(255,240,40)),(.5,(255,190,20)),(1,(235,100,0))]
    L=[(label(t,14,12,st,[(1,(90,8,0))]),o) for t,o in names.items()]+keep
    print(598,s.fit(L,(0,13,512,139)));s.save()
def pic(im,h): o=Image.new('RGBA',(im.width,h),(0,0,0,0));o.paste(im,(0,0));return o
# ---- 607: battle scene texts
B607=0x1013b0
def s607():
    s=Sheet(607);tab=table(B607,35);
    red=[(1,(255,20,40)),];P=[(2,(200,0,130,255)),(1,(235,0,40,255))];BL=[(2,(20,20,190,255)),(1,(20,90,240,255))];GR=[(2,(0,70,10,255)),(1,(10,150,20,255))]
    N={(274,159):('Binder Guard','G'),(389,159):('Plasma Barrier','G'),(0,177):('Beam Reduced','G'),(294,177):('Fireproof Armor','G'),(180,285):('Laser Reduced','G'),(101,177):('Afterimage','B'),(133,177):('EM Camo','B'),(193,177):('Override','B'),(258,141):("Hair's Breadth",'B'),(379,285):('Do or Die','P'),(0,213):('Focus↓','P'),(56,213):('Mobility↓','P'),(112,213):('Armor↓','P'),(154,213):('Attack↓','P'),(323,285):('Speed↓','P'),(238,213):('Resist↓','P'),(280,213):("Can't Move",'P'),(340,213):("Can't Attack",'P'),(400,213):('No HNM','P'),(0,231):('No Items','P'),(87,231):('Stopped','P'),(119,231):('Burning','P'),(292,267):('Stalled','P'),(324,267):('Gravity Recoil','P'),(383,267):('EN Leak','P'),(441,267):('Fear','P'),(0,285):('EN Drain','P'),(58,285):('HP Drain','P'),(117,285):('KO','P'),(149,285):('Supply','B')}
    names,miss=bypos(tab,N);assert not miss,miss
    s.clear(0,123,512,180);L=[(label(t[0],18,14,(255,255,255),dict(G=GR,B=BL,P=P)[t[1]]),o) for t,o in names.items()];print(607,s.fit(L,(0,123,512,303)))
    s.clear(0,68,512,37);x=0
    for k,(t,f,ln) in enumerate((('CRITICAL',[(0,(255,120,10)),(.45,(255,225,120)),(.55,(255,150,30)),(1,(255,110,0))],[(4,(0,0,0)),(2,(255,255,255))]),('POWER COUNTER',[(0,(255,30,60)),(1,(170,30,170))],[(4,(0,0,0)),(2,(255,255,255))]),('MISS',[(0,(20,160,255)),(1,(30,60,200))],[(4,(0,0,0)),(2,(255,255,255))]))):
        im=label(t,37,28,f,ln,squeeze=.92 if k==1 else 1);o=B607+8*[0,1,3][k];s.put(im,x,68);RECT[o]=[x,68,im.width,37]
        if k==1: o2=B607+16
        x+=im.width
        if k==1: pw=(x-im.width,im.width,im)
    # entry 2 of the table is the plain "counter" = the right part of "power counter"
    im=label('COUNTER',37,28,[(0,(255,30,60)),(1,(170,30,170))],[(4,(0,0,0)),(2,(255,255,255))],squeeze=.92);x0,w,_=pw;RECT[B607+16]=[x0+w-im.width+0,68,im.width,37]
    s.save()
# ---- 49: system sheet
S49=0x100cf8
def s49():
    s=Sheet(49);tab=table(S49,58)
    def big(t,w,h=19,size=16): return label(t,h,size,(58,52,50),[(1,(140,132,128))])
    y=169;s.clear(0,169,390,19);s.clear(0,281,283,19)
    row=[('Options',(0,169)),('Gallery',(88,169)),('Buy Items',(180,169)),('Sell Items',(285,169))];x=0
    for t,p in row:
        im=big(t,0);s.put(im,x,169);[RECT.__setitem__(o,[x,169,im.width,19]) for o,q in tab if q[:2]==p];x+=im.width+1
    x=0
    for t,p in (('Data Install',(0,281)),('Tutorial',(159,281))):
        im=big(t,0);s.put(im,x,281);[RECT.__setitem__(o,[x,281,im.width,19]) for o,q in tab if q[:2]==p];x+=im.width+1
    s.clear(82,267,61,14);im=label('Help',14,12,(0,0,0),[(1,(255,255,255))]);s.put(im,82,267);[RECT.__setitem__(o,[82,267,im.width,14]) for o,q in tab if q[:2]==(82,267)]
    # 42x14 status icons, 12 per row from (0,211)
    I=['Analyze','Panic','Focus↓','Mobil↓','Armor↓','Attack↓','Speed↓','Resist↓',None,'No Move','No Atk','No HNM','No Item',None,'Stop',None,'Burning','Allow.','Burn P.','Spirit','Inspire','Accel.','Boost','Advance','Illusion','Refrain','Endeav.','Fortune','Concen.','Squad','Iron B','Iron W','Create','Respond','Snipe','Provoke','Stalled','Gravity','EN Leak','Fear','EN Drn','HP Drn','KO','Supply']
    for k,t in enumerate(I):
        if not t: continue
        x,y=k%12*42,211+k//12*14
        cell=s.old.crop((x,y,x+42,y+14));a=np.asarray(cell).copy();bgc=a[2:12,1:3].reshape(-1,4).mean(0)
        a[1:13,1:41]=np.where(np.ones((12,40,1),bool),np.asarray(grad(40,12,[(0,(255,255,255)),(1,(236,236,236))])),0);cell=Image.fromarray(a.astype(np.uint8),'RGBA')
        l=label(t.replace('×','x'),14,10,(235,60,0),[(1,(255,228,120))],font=PX,mono=True)
        if l.width>41: l=label(t,14,10,(235,60,0),[(0,(255,228,120))],font=PX,mono=True,side=0)
        assert l.width<=42,(t,l.width);cell.alpha_composite(l,((42-l.width)//2,0));s.put(cell,x,y)
    # 14x14 range/target icons
    G={'A':'.#.#.##.####.##.#','L':'#..#..#..#..#..###'}
    for (x,y),t in {(494,123):'USE',(494,137):'EQP',(494,151):'SLF',(494,165):'ALY',(494,179):'FOE',(494,193):'ALL',(480,170):'ONE'}.items():
        c=np.asarray(s.old.crop((x,y,x+14,y+14))).copy();edge=c[1,1:13];col=np.median(c[1:13,1:3].reshape(-1,4),0).astype(np.uint8);c[1:13,1:13]=col
        im=Image.fromarray(c,'RGBA');d=ImageDraw.Draw(im)
        for k,ch in enumerate(t):
            for r,bits in enumerate(TINY[ch]):
                for b in range(3):
                    if bits>>(2-b)&1: d.point((2+k*4+b-(0 if len(t)==3 else 0),4+r),(255,255,255,255))
        s.put(im,x,y)
    s.save()
TINY={'A':(2,5,5,7,5,5),'L':(4,4,4,4,4,7),'U':(5,5,5,5,5,7),'S':(3,4,2,1,1,6),'E':(7,4,6,4,4,7),'Q':(2,5,5,5,6,3),'P':(6,5,5,6,4,4),'F':(7,4,6,4,4,4),'Y':(5,5,5,2,2,2),'O':(2,5,5,5,5,2),'N':(5,7,7,7,5,5)}
# ---- 595: stage start / clear / game over, 52x52 cells
def strip(t,cells,fill,ln,size=46):
    W=cells*52
    for sq in (1,.95,.9,.85,.8,.75,.7,.65,.6):
        im=label(t,52,size,fill,ln,squeeze=sq)
        if im.width<=W: break
    o=Image.new('RGBA',(W,52),(0,0,0,0));o.paste(im,((W-im.width)//2,0));return o
def s595():
    s=Sheet(595);s.clear(0,110,468,104)
    fill=[(0,(255,255,110)),(.5,(255,250,240)),(.55,(250,235,220)),(1,(200,150,105))];ln=[(4,(170,0,0)),]
    a=strip('STAGE',4,fill,ln);b=strip('START',4,fill,ln);c=strip('CLEAR',3,fill,ln)
    fo=[(0,(235,235,245)),(.5,(255,255,255)),(.55,(190,190,200)),(1,(245,245,245))];g=strip('GAME OVER',7,fo,[(4,(140,60,130)),(2,(0,0,0))])
    s.put(a,0,110);s.put(b,208,110);s.put(c.crop((0,0,52,52)),416,110);s.put(c.crop((52,0,156,52)),364,162);s.put(g,0,162)
    # Anim On/Off
    s.clear(480,33,32,18);tab=table(0x109140+8*101,60)
    for t,p,xy in (('Anime',(480,33),(480,33)),('Off',(480,42),(494,42)),('On',(495,42),(480,42))): pass
    im=label('Anim',9,10,(255,255,255),[(1,(60,20,20))],font=PX,mono=True);s.put(im.crop((0,0,min(32,im.width),9)),480,33)
    hits={p:[o for o,q in T if q==p] for p in ((480,33,22,9),(480,42,15,9),(495,42,14,9))};assert all(hits.values()),hits
    for o in hits[(480,33,22,9)]: RECT[o]=[480,33,min(32,im.width),9]
    x=480
    for t,p in (('On',(480,42,15,9)),('Off',(495,42,14,9))):
        im=label(t,9,10,(255,255,255),[(1,(60,20,20))],font=PX,mono=True);s.put(im,x,42)
        for o in hits[p]: RECT[o]=[x,42,im.width,9]
        x+=im.width
    assert x<=512;s.save()
# ---- 596: 10 px names (white on black), 597: battle HUD names (green)
def s596():
    s=Sheet(596);tab=cut(0x1089c0,B597)
    N={(0,0):'Linebarrel',(45,0):'Vardant',(87,0):'Hind-Kind',(147,0):'Painkiller',(192,0):'Apparition',(235,0):'HFX-19 Jinrai',(290,0):'Talisman',(323,0):'Takeminakata',(362,0):'Tsubaki-hime',(401,0):'Kagutsuchi',(433,0):'Deceive',(479,0):'Idaten',(0,10):'Armas',(24,10):'Glein-Neidr',(113,10):'Yaoyorozu',(122,30):'Mirror Satellite',(184,10):'Satellite',(218,10):'Helios',(245,10):'Pretender',(288,10):'Jinrai',(307,10):'M-P Machina',(355,10):'Adamant',(391,10):'Central',(463,20):'UNKNOWN',(430,10):'Naked',(463,10):'Stray Machina',
    (0,20):'Hayase',(34,20):'Moritsugu',(71,20):'Yamashita',(109,20):'Miu Kujo',(144,20):'Yajima',(177,20):'Domyouji',(213,20):'Nakajima',(246,20):'Jack',(274,20):'Sawatari',(311,20):'Yurianne',(346,20):'Demitry',(378,20):'Shizuna/Izuna',(426,20):'Emi Kizaki',(0,30):'Katou Soldier',(57,30):'Masaki',(95,30):'Ousei',(191,30):'Helios',(218,30):'Kiriyama',(253,30):'Kiriyama Pilot',(350,30):'Central',(471,30):'???'}
    names,miss=bypos(tab,N);assert not miss,miss
    left={q for o,q in tab if (q[0],q[1]) not in N};print('596 other',sorted(left))
    s.clear(0,0,512,40);print(596,s.fit([(label(t,10,10,(255,255,255),[(1,(0,0,0))],font=PX,mono=True),o) for t,o in names.items()],(0,0,512,40)))
    s.clear(291,40,44,12)
    for t,x in (('Own',291),('Cost',313)):
        im=label(t,12,10,(255,255,255),[(1,(60,60,60))],font=RC)
        if im.width>22: im=im.crop((0,0,22,12))
        s.put(im,x+(22-im.width)//2,40)
    s.save()
def s597():
    s=Sheet(597);tab=cut(B597,B598);base=[t for t in tab if t[1][1]<=100 and t[1][3]==10]
    N={(0,20):'GLEIN-NEIDR',(130,30):'GLEIN-NEIDR',(394,20):'JINRAI',(253,80):'JINRAI',(367,30):'STRAY MACHINA',(426,90):'STRAY MACHINA',(198,50):'Miu Kujo',(386,90):'Miu Kujo',(298,50):'Makoto Domyouji',(298,80):'Makoto Domyouji',(74,60):'Yurianne Faithful',(320,60):'ARMAS PILOT',(367,60):'ARMAS PILOT',(414,60):'ARMAS PILOT',(94,70):'Takurou Sawatari',(168,70):'Yurianne Faithful',(42,80):'UNMANNED ARMAS',(186,20):'UNMANNED ARMAS',(68,10):'ARMAS',(110,10):'ARMAS',(159,10):'ARMAS'}
    names,miss=bypos(base,N);print('597 missing',miss);col=(120,240,140);k=0
    G=tuple(int(v) for v in np.median(np.asarray(s.old.crop((0,0,300,10)))[np.asarray(s.old.crop((0,0,300,10)))[...,1]>150],0)[:3])
    old={}
    for o,q in base: old.setdefault(q,[]).append(o)
    L=[]
    for q,offs in old.items():
        if (q[0],q[1]) in N: continue
        x,y,w,h=q;L.append((s.old.crop((x,y,x+w,y+h)),offs))
    L+=[(label(t,10,10,G,[(1,(0,0,0))],font=PX,mono=True),o) for t,o in names.items()]
    s.clear(0,0,512,110);print(597,s.fit(L,(0,0,512,110)));s.save()
# ---- 208: chapter titles
def s208():
    s=Sheet(208);tab=table(0x10064c,32)
    N=['The Price of Justice','Signpost to Tomorrow','World Domination','Black Chamber','Oni at Play','The Man of Destiny','OVERDRIVE','SUPERNOVA','UNKNOWN','The Black Executor','The God That Man Made','A Wonderful Miscalculation','Their Own Holy Nights','Those Who Protect, Those Protected','From the South Seas with Love','Bonds Being Spun','Signs of Change','Undying Feelings','Memories from Space','Memento Mori','Red Eyes, Blue Moon','Beyond the Wailing of Oni','The Way You Die Decides How You Live','Final Episode: Flowers of Steel']
    assert tab[4][1]==(0,64,124,29) and tab[27][1]==(244,296,187,29);s.clear(0,64,512,261)
    L=[(label(t,29,19,(225,255,255),[(3,(60,150,160,70)),(2,(80,190,200,120)),(1,(130,230,235,255))]),[tab[4+k][0]]) for k,t in enumerate(N)]
    print(208,s.fit(L,(0,64,512,325)))
    s.clear(0,40,39,10);x=0
    for t,p in (('$',(0,40)),('SP',(21,40))):
        im=label('Funds' if t=='$' else t,10,10,(255,255,255),[(1,(0,0,0))],font=PX,mono=True)
        if x+im.width>39: im=im.crop((0,0,39-x,10))
        s.put(im,x,40);[RECT.__setitem__(o,[x,40,im.width,im.height]) for o,q in tab if q[:2]==p];x+=im.width
    s.save()
# ---- unit pictures: pilot / machine names under the picture
def names():
    J=json.load(open(os.path.join(R,'work/source/records.json'),encoding='utf-8'));U={270:('Kouichi Hayase','Linebarrel'),271:('Reiji Moritsugu','Vardant'),272:('Satoru Yamashita','Hind-Kind'),273:('Miu Kujo','Painkiller'),274:('Hideaki Yajima','Apparition'),275:('Makoto Domyouji','HFX-19 Jinrai'),276:('Soubi Nakajima','Talisman'),277:('Jack Smith','Takeminakata'),278:('Takurou Sawatari','Idaten'),279:('Yurianne Faithful','Tsubaki-hime'),280:('Demitry Magarov','Kagutsuchi'),281:('Shizuna & Izuna Endo','Deceive'),282:('Emi Kizaki','Linebarrel'),283:('Katou Organization Soldier','Armas'),286:('Katou Organization Soldier','Idaten'),287:('Katou Organization Soldier','Tsubaki-hime'),288:('Katou Organization Soldier','Kagutsuchi'),292:('Masaki Sugawara','Glein-Neidr'),295:('Riku Ousei','Yaoyorozu'),296:('---','Mirror Satellite'),297:('---','Satellite Weapon'),298:('---','Helios'),299:('Eiji Kiriyama','Pretender'),300:('Kiriyama Heavy Industries Soldier','Jinrai'),302:('---','Mass-Produced Machina'),303:('---','Adamant'),304:('---','Central'),306:('Masaki Sugawara','Naked'),307:('Masaki Sugawara','Central'),311:('???','Stray Machina'),316:('---','Jinrai')}
    for a,b in ((284,283),(285,283),(289,278),(290,279),(291,280),(293,276),(294,277),(301,275),(308,271),(309,272),(310,273),(312,274),(313,271),(314,276),(315,299),(317,270)): U[a]=U[b]
    for i,(p,u) in sorted(U.items()):
        s=Sheet(i);s.clear(48,272,432,38)
        for t,y in ((p,272),(u,291)): s.put(label(t,19,16,(58,52,50),[(1,(140,132,128))]),48,y)
        s.save()
    print('names',len(U))
# ---- intermission menu tiles
GLOW=[(4,(20,130,70,70)),(3,(30,170,90,130)),(2,(40,200,110,200)),(1,(60,220,130,255))]
def band(im,x0,y0,x1,y1):
    """remove the text of the dark band: every row gets the colours beside/above the text, smoothed"""
    a=np.asarray(im.convert('RGB')).astype(float);top=a[y0:y0+3,x0:x1].mean(0);k=np.ones(81)/81
    row=np.stack([np.convolve(np.pad(top[:,c],40,'edge'),k,'valid') for c in range(3)],1);o=np.repeat(row[None],y1-y0,0);r=im.copy();r.paste(Image.fromarray(o.clip(0,255).astype(np.uint8)),(x0,y0));return r
def tiles():
    s=Sheet(210)
    for x,y,t,icon in ((4,13,'Status',20),(182,13,'Talk',26),(4,136,'Buy Items',26),(182,136,'Sell Items',26),(4,259,'Options',22),(182,259,'Title Screen',18),(4,382,'Save',22),(182,382,'Next Stage',32)): tile(s,x,y,t,icon)
    s.save()
    for i in list(range(218,243)): s=Sheet(i);tile(s,4,13,'Next Stage',32);s.save()
    s=Sheet(243);tile(s,0,0,'Next Stage',32);s.save()
def tile(s,x,y,t,icon):
    """x,y = top left of the 170x96 picture; the band is its last 20 rows"""
    keep=s.im.crop((x+170-icon,y+76,x+170,y+96));s.im=band(s.im,x,y+76,x+170-icon,y+96)
    l=label(t,20,16,(255,255,255),GLOW,side=5);b=s.im.crop((x,y+76,x+170,y+96));b.alpha_composite(l,(170-icon-l.width+3,0));b.paste(keep,(170-icon,0));s.im.paste(b,(x,y+76))
def misc():
    s=Sheet(498);b=s.old.getbbox();s.clear(0,0,480,19);l=label('Chubu-Nippon Broadcasting',19,16,(255,255,255),[]);s.put(l,240-l.width//2,0);s.save()
    s=Sheet(1746);a=np.asarray(s.im.convert('RGB')).astype(float);y0,y1,x0,x1=14,41,140,340
    src=s.old.crop((x1+4,y0,x1+4+100,y1));s.im.paste(src,(x0,y0));s.im.paste(src.transpose(Image.FLIP_LEFT_RIGHT),(x0+100,y0));m=mask('Linebarrel Theater',RC,24);p=Image.new('L',s.im.size,0);p.paste(m,(240-m.width//2,13))
    s.im=layer(s.im,Image.fromarray(np.roll(np.roll(np.asarray(p),1,0),1,1)),(250,247,247));s.im=layer(s.im,p,(205,200,201));s.save()
def blurb():
    """save-data picture 63 and PIC0.PNG"""
    im=Image.new('RGBA',(310,180),(0,0,0,0));L=[('He gained a giant robot, and a beautiful girl.',13,(235,0,0),4)]
    T=['Having gained Linebarrel and its overwhelming power,','Kouichi Hayase meets Emi Kizaki, and his fate','begins to move. An active-time simulation part where','your choices shape the next battle, dynamic full-3D','battles between giant robots, and a wealth of animated','cut-ins. Enjoy "Kurogane no Linebarrels", a dramatic','simulation RPG with newly drawn characters','and full voice acting!']
    sh=Image.new('L',im.size,0);tx=[]
    def add(t,size,c,x,y):
        l=label(t,size+6,size,c,[(1,(0,0,0))]);tx.append((l,x,y));sh.paste(255,(x+2,y+2),l.getchannel('A'))
    add(L[0][0],15,L[0][2],8,2)
    for k,t in enumerate(T): add(t,13,(255,255,255),8,32+k*18)
    im=layer(im,sh.filter(ImageFilter.GaussianBlur(2)),(0,0,0))
    for l,x,y in tx: assert x+l.width<=310,l.width;im.alpha_composite(l,(x,y))
    p=OUT+'63.png';a=np.asarray(im).copy();a[...,3]=(a[...,3].astype(int)+25)//51*51;a[a[...,3]==0]=0;im=Image.fromarray(a,'RGBA');al=im.getchannel('A');rgb=im.convert('RGB').quantize(24,dither=0).convert('RGB');rgb.putalpha(al);im=rgb;im.save(p,optimize=True);print('blurb',os.path.getsize(p),'orig',len(SRC[63]));im2=Image.new('RGBA',im.size,(120,30,30,255));im2.alpha_composite(im);im2.convert('RGB').save(R+'/work/cache/img/new_63.png')
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for f in (s598,s607,s49,s595,s596,s597,s208,names,tiles,misc,blurb): f()
    json.dump({str(k):v for k,v in RECT.items()},open(R+'/work/cache/rects.json','w'));print(len(RECT),'rectangles')
