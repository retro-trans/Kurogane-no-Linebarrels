"""Sony PGF font reader/writer (revision 2, 4 bpp).
usage: python tools/pgf.py info <font.pgf> | sheet <font.pgf> <out.png>"""
import struct,sys
class Bits:
    def __init__(s,d): s.v=int.from_bytes(d,'little')
    def get(s,p,n): return s.v>>p&((1<<n)-1)
class PGF:
    def __init__(s,path):
        d=s.d=open(path,'rb').read();s.head=bytearray(d[:0x188])
        s.nmap,s.nptr,s.bmap,s.bptr=struct.unpack_from('<4i',d,16)
        s.first,s.last=struct.unpack_from('<HH',d,0xb6)
        s.nt=d[0x102],d[0x103],d[0x104],d[0x105]        # dimension, x, y, advance table lengths
        s.nsh,s.bsh=struct.unpack_from('<ii',d,0x16c)
        o=0x188;s.tab=[]
        for n in s.nt:
            s.tab.append([struct.unpack_from('<ii',d,o+8*0+4*i*2) if 0 else (struct.unpack_from('<i',d,o+8*i)[0],struct.unpack_from('<i',d,o+8*i+4)[0]) for i in range(n)]);o+=8*n
        n=(s.nsh*s.bsh+31)//32*4;s.shadow=d[o:o+n];o+=n
        n=(s.nmap*s.bmap+31)//32*4;b=Bits(b'');raw=d[o:o+n];o+=n
        s.map=unpack(raw,s.nmap,s.bmap)
        n=(s.nptr*s.bptr+31)//32*4;s.ptr=unpack(d[o:o+n],s.nptr,s.bptr);o+=n
        s.data=d[o:];s.odata=o
    def glyph(s,g):
        p=s.ptr[g]*4;b=Bits(s.data[p:p+0x400]);q=0
        def r(n,sg=0):
            nonlocal q
            v=b.get(q,n);q+=n
            return v-(1<<n) if sg and v>>(n-1) else v
        x=dict(size=r(14),w=r(7),h=r(7),left=r(7,1),top=r(7,1),flags=r(6))
        x['sf']=r(7);x['sid']=r(9)
        for k,(nm,fl) in enumerate((('dim',4),('bx',8),('by',16),('adv',32))):
            if x['flags']&fl: x[nm]=s.tab[k][r(8)]
            else: x[nm]=(r(32,1),r(32,1))
        x['hbits']=q
        n=x['w']*x['h'];px=[]
        while len(px)<n:
            c=r(4)
            if c<8: px+=[r(4)]*(c+1)
            else: px+=[r(4) for _ in range(16-c)]
        px=px[:n];x['ebits']=q
        if x['flags']&3==2: px=[px[c*x['h']+y] for y in range(x['h']) for c in range(x['w'])]
        x['px']=px;return x
    def index(s,c):
        i=c-s.first
        if not 0<=i<s.nmap: return None
        g=s.map[i];return g if g<s.nptr else None
def unpack(d,n,bpe):
    out=[];acc=0;k=0;i=0;m=(1<<bpe)-1
    for _ in range(n):
        while k<bpe: acc|=struct.unpack_from('<I',d,i)[0]<<k;k+=32;i+=4
        out.append(acc&m);acc>>=bpe;k-=bpe
    return out
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');f=PGF(sys.argv[2])
    print(f.nmap,f.nptr,f.bmap,f.bptr,hex(f.first),hex(f.last),f.nt,f.nsh,f.bsh,'data',len(f.data),'maxptr',max(f.ptr)*4)
    print('advance',f.tab[3]);print('ascii missing:',''.join(chr(c) for c in range(32,127) if f.index(c) is None or f.index(c)==0))
    print('glyph0',{k:v for k,v in f.glyph(0).items() if k!='px'})
    for c in 'AiW,早':
        x=f.glyph(f.index(ord(c)));print(c,{k:v for k,v in x.items() if k!='px'})
    print('latin1:',''.join(chr(c) for c in range(0xa0,0x250) if f.index(c)));print('punct',''.join(chr(c) for c in range(0x2000,0x2700) if f.index(c)))
    if sys.argv[1]=='sheet':
        from PIL import Image
        im=Image.new('L',(16*20,16*20),40)
        for k,c in enumerate(range(32,32+256)):
            g=f.index(c)
            if not g: continue
            x=f.glyph(g)
            for i,v in enumerate(x['px']):
                X=k%16*20+x['left']+i%x['w'];Y=k//16*20+13-x['top']+i//x['w']
                if 0<=X<320 and 0<=Y<320: im.putpixel((X,Y),max(im.getpixel((X,Y)),v*17))
        im.resize((960,960),0).save(sys.argv[3])
