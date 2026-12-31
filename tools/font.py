"""Build the English fonts: every ASCII glyph (and some punctuation) of font.pgf / fontSub.pgf is replaced by a proportional glyph
drawn from tools/fonts/Roboto_SemiCondensed-Bold.ttf at 13 px; all Japanese glyphs stay.  Advances are whole pixels.
WIDTH[ch] = advance in pixels (used by the checker, the simulator and the span patch of the EBOOT)."""
import os,struct,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
import pgf
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TTF=os.path.join(R,'tools/fonts/Roboto_SemiCondensed-Bold.ttf');SIZE=13
USR=os.path.join(R,'work/source/disc/PSP_GAME/USRDIR/')
CHARS=[chr(c) for c in range(32,127)]+list('‘’“”…—×')
F=ImageFont.truetype(TTF,SIZE)
def draw(ch):
    """-> advance, left, top, w, h, pixels 0..15 (row order); origin on the baseline, whole-pixel advance"""
    adv=max(3,round(F.getlength(ch)));P=8
    m=Image.new('L',(48,40));ImageDraw.Draw(m).text((P,24),ch,font=F,fill=255,anchor='ls')
    b=m.getbbox()
    if not b: return adv,0,0,0,0,[]
    c=m.crop(b);px=[min(15,(v*15+127)//255) for v in c.tobytes()]
    return adv,b[0]-P,24-b[1],c.width,c.height,px
GLYPH={ch:draw(ch) for ch in CHARS}
WIDTH={ch:g[0] for ch,g in GLYPH.items()}
def width(s): return sum(WIDTH.get(c,14) for c in s)
class Out:
    def __init__(s): s.v=0;s.n=0
    def put(s,v,n): s.v|=(v&((1<<n)-1))<<s.n;s.n+=n
    def bytes(s): return s.v.to_bytes((s.n+7)//8,'little')
def rle(px):
    """nibble runs: n<8 -> next value n+1 times; n>=8 -> 16-n literal values"""
    o=[];i=0
    while i<len(px):
        j=i
        while j<len(px) and px[j]==px[i] and j-i<8: j+=1
        if j-i>=3 or (j-i==2 and j==len(px)): o+=[j-i-1,px[i]];i=j;continue
        k=i
        while k<len(px) and k-i<8 and not(k+2<len(px) and px[k]==px[k+1]==px[k+2]): k+=1
        o+=[16-(k-i)]+px[i:k];i=k
    return o
def encode(g):
    adv,left,top,w,h,px=g;b=Out();nib=rle(px)
    size=(14+7*4+6+7+9+32*8+4*len(nib)+7)//8
    for v,n in ((size,14),(w,7),(h,7),(left,7),(top,7),(1,6),(0x15,7),(0,9)): b.put(v,n)    # flags 1: rows, all metrics explicit
    c=lambda x:b.put(x*64,32)
    c(w);c(h)                                            # dimensions
    c(left);b.put(-(adv*64)//2+left*64,32)               # bearing x: horizontal, vertical
    c(top);c(1)                                          # bearing y
    c(adv);b.put(896,32)                                 # advance
    for v in nib: b.put(v,4)
    r=b.bytes();return r+b'\0'*(-len(r)%4)
def pack(vals,bpe):
    b=0
    B=bytearray((len(vals)*bpe+31)//32*4);acc=k=i=0
    for v in vals:
        acc|=v<<k;k+=bpe
        while k>=8: B[i]=acc&255;acc>>=8;k-=8;i+=1
    if k: B[i]=acc&255
    return bytes(B)
def build(name):
    f=pgf.PGF(USR+name);ptr=list(f.ptr);mp=list(f.map);data=bytearray(f.data);missing=(1<<f.bmap)-1
    marks={g for g in mp if g>=f.nptr};assert not any(f.nptr<=m<f.nptr+len(CHARS) for m in marks),marks
    for ch in CHARS:
        i=ord(ch)-f.first;g=mp[i]
        if g>=f.nptr or g==0 or mp.count(g)>1: g=len(ptr);ptr.append(0);mp[i]=g
        data+=b'\0'*(-len(data)%4);ptr[g]=len(data)//4;data+=encode(GLYPH[ch])
    assert max(ptr)<1<<f.bptr and len(ptr)<missing
    d=f.d;mapo=f.odata-(f.nptr*f.bptr+31)//32*4-(f.nmap*f.bmap+31)//32*4
    head=bytearray(d[:mapo]);struct.pack_into('<i',head,0x14,len(ptr))
    return bytes(head)+pack(mp,f.bmap)+pack(ptr,f.bptr)+bytes(data)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');o=os.path.join(R,'work/cache');os.makedirs(o,exist_ok=True)
    for n in ('font.pgf','fontSub.pgf'):
        b=build(n);p=os.path.join(o,n);open(p,'wb').write(b)
        a,c=pgf.PGF(USR+n),pgf.PGF(p);bad=0
        for ch in CHARS:
            x=c.glyph(c.index(ord(ch)));g=GLYPH[ch]
            bad+=(x['w'],x['h'],x['left'],x['top'],x['px'],x['adv'][0])!=(g[3],g[4],g[1],g[2],g[5],g[0]*64)
        keep=all(a.index(k)==c.index(k) and a.ptr[a.index(k)]==c.ptr[c.index(k)] for k in range(0x3000,0xa000,7) if a.index(k))
        print(n,len(a.d),'->',len(b),'bad glyphs',bad,'japanese kept',keep,'markers',sorted({g for g in a.map if g>=a.nptr})[:3])
    print('digits',{WIDTH[c] for c in '0123456789'},'avg',sum(WIDTH[c] for c in 'the quick brown fox')/19)
