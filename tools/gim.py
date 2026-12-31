"""PSP GIM images: decode to RGBA, write new pixels back into the same container (size, format, swizzle and palette size unchanged).
python tools/gim.py sheets          contact sheets of every image in DATA0/1/2 -> work/cache/sheets/d<n>_<k>.png
python tools/gim.py png <n> <index> work/cache/img/d<n>_<index>.png"""
import os,struct,sys
import numpy as np
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));U=os.path.join(R,'work/source/disc/PSP_GAME/USRDIR/')
BPP={0:16,1:16,2:16,3:32,4:4,5:8}
def blocks(d,o=0x10,end=None):
    end=end or len(d)
    while o+16<=end:
        t,_,n,nx,h=struct.unpack_from('<HHIII',d,o)
        if n==0: return
        yield t,o,n,h
        if t in (2,3): yield from blocks(d,o+h,o+n)
        o+=nx if nx else n
class Gim:
    def __init__(s,d):
        s.d=bytearray(d);s.pal=None;s.img=None
        for t,o,n,h in blocks(s.d):
            if t in (4,5):
                p=o+h;f,order,w,ht,bpp,pa,ha=struct.unpack_from('<7H',s.d,p+4);off,=struct.unpack_from('<I',s.d,p+0x1c)
                x=dict(fmt=f,order=order,w=w,h=ht,bpp=BPP.get(f,0),pa=pa,ha=ha,off=p+off)
                if t==5: s.pal=s.pal or x
                else: s.img=s.img or x
        i=s.img;s.ok=bool(i and i['bpp'])
        if s.ok:
            i['row']=(i['w']*i['bpp']+7)//8;i['row']=-(-i['row']//i['pa'])*i['pa'];i['rows']=-(-i['h']//i['ha'])*i['ha'];i['n']=i['row']*i['rows']
    @staticmethod
    def colors(b,f):
        if f==3: return np.frombuffer(b,np.uint8).reshape(-1,4).copy()
        v=np.frombuffer(b,'<u2').astype(np.uint32)
        if f==0: c=[(v&31)*255//31,(v>>5&63)*255//63,(v>>11)*255//31,v*0+255]
        elif f==1: c=[(v&31)*255//31,(v>>5&31)*255//31,(v>>10&31)*255//31,(v>>15)*255]
        else: c=[(v>>k&15)*17 for k in (0,4,8,12)]
        return np.stack(c,1).astype(np.uint8)
    def palette(s):
        p=s.pal;n=p['w']*p['h'];b=bytes(s.d[p['off']:p['off']+n*BPP[p['fmt']]//8]);return s.colors(b,p['fmt'])
    def unswizzle(s,b,back=False):
        i=s.img;a=np.frombuffer(b,np.uint8);r,h=i['row'],i['rows']
        if back: return a.reshape(h//8,8,r//16,16).transpose(0,2,1,3).tobytes()
        return a.reshape(h//8,r//16,8,16).transpose(0,2,1,3).tobytes()
    def raw(s):
        i=s.img;b=bytes(s.d[i['off']:i['off']+i['n']]);b+=b'\0'*(i['n']-len(b));return s.unswizzle(b) if i['order'] else b
    def index(s):
        i=s.img;a=np.frombuffer(s.raw(),np.uint8).reshape(i['rows'],i['row'])
        if i['bpp']==4: a=np.stack([a&15,a>>4],2).reshape(i['rows'],-1)
        return a[:i['h'],:i['w']]
    def rgba(s):
        i=s.img
        if i['fmt'] in (4,5):
            p=s.palette();p=np.vstack([p,np.zeros((256-len(p),4),np.uint8)]) if len(p)<256 else p;return p[s.index()]
        c=s.colors(s.raw(),i['fmt']);return c.reshape(i['rows'],-1,4)[:i['h'],:i['w']]
    def image(s): return Image.fromarray(s.rgba(),'RGBA')
    def set(s,im):
        """write an RGBA picture of the same size; indexed images keep their palette (nearest colour, alpha weighted)"""
        i=s.img;a=np.asarray(im.convert('RGBA'));assert a.shape[:2]==(i['h'],i['w'])
        old=s.rgba();ch=(a!=old).any(2);base=np.frombuffer(s.raw(),np.uint8).reshape(i['rows'],i['row']).copy()
        if i['fmt'] in (4,5):
            idx=s.index().copy();pal=s.palette()[:16 if i['fmt']==4 else 256].astype(int)
            q,inv=np.unique(a[ch],axis=0,return_inverse=True);q=q.astype(int)
            if len(q):
                pm=np.concatenate([pal[:,:3]*pal[:,3:]//255,pal[:,3:]*2],1);qm=np.concatenate([q[:,:3]*q[:,3:]//255,q[:,3:]*2],1)
                near=np.concatenate([((qm[k:k+512,None]-pm[None])**2).sum(2).argmin(1) for k in range(0,len(qm),512)]);idx[ch]=near[inv.reshape(-1)]
            if i['fmt']==5: base[:i['h'],:i['w']]=idx
            else:
                w=i['w'];x=np.zeros((i['h'],-(-w//2)*2),np.uint8);x[:,:w]=idx;base[:i['h'],:x.shape[1]//2]=x[:,::2]|x[:,1::2]<<4
        else:
            v=a.astype(np.uint32);f=i['fmt']
            if f==3: o=a.reshape(i['h'],-1)
            else:
                e={0:lambda:(v[...,0]>>3)|(v[...,1]>>2)<<5|(v[...,2]>>3)<<11,1:lambda:(v[...,0]>>3)|(v[...,1]>>3)<<5|(v[...,2]>>3)<<10|(v[...,3]>>7)<<15,2:lambda:(v[...,0]>>4)|(v[...,1]>>4)<<4|(v[...,2]>>4)<<8|(v[...,3]>>4)<<12}[f]()
                o=e.astype('<u2').view(np.uint8).reshape(i['h'],-1)
            m=np.repeat(ch,i['bpp']//8,1);base[:i['h'],:o.shape[1]][m]=o[m]
        b=base.tobytes();b=s.unswizzle(b,True) if i['order'] else b
        s.d[i['off']:i['off']+i['n']]=b;return bytes(s.d)
def items(n):
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import arc
    d,e=arc.read(U+'DATA%d'%n);return [(i,d[o:o+s]) for i,(s,o,f) in enumerate(e) if d[o:o+4]==b'MIG.' or d[o:o+4]==b'\x89PNG']
def load(b):
    if b[:4]==b'MIG.': g=Gim(b);return g.image() if g.ok else None
    import io;return Image.open(io.BytesIO(b)).convert('RGBA')
if __name__=='__main__':
    from PIL import ImageDraw
    if sys.argv[1]=='png':
        n,i=int(sys.argv[2]),int(sys.argv[3]);os.makedirs(R+'/work/cache/img',exist_ok=True);load(dict(items(n))[i]).save(R+'/work/cache/img/d%d_%d.png'%(n,i))
    else:
        O=R+'/work/cache/sheets/';os.makedirs(O,exist_ok=True);C=int(sys.argv[2]) if len(sys.argv)>2 else 240
        for n in (0,1,2):
            sh=None;k=0;x=y=row=0
            def flush():
                global sh,k
                if sh: sh.save(O+'d%d_%02d.png'%(n,k));k+=1
                sh=None
            for i,b in items(n):
                im=load(b)
                if im is None: print(n,i,'format',Gim(b).img);continue
                z='%d %dx%d'%(i,im.width,im.height);im.thumbnail((C,C));
                if sh is None: sh=Image.new('RGB',(1500,1000),(70,90,110));x=y=row=0
                w=max(im.width,70)+4
                if x+w>1500: x=0;y+=row;row=0
                if y+im.height+14>1000: flush();sh=Image.new('RGB',(1500,1000),(70,90,110));x=y=row=0
                sh.paste(im,(x,y+12),im);ImageDraw.Draw(sh).text((x,y),z,fill=(255,255,0));x+=w;row=max(row,im.height+14)
            flush();print(n,k,'sheets')
