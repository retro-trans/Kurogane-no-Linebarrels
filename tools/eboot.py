"""EBOOT patches.  File offset = vaddr + 0x60, one PT_LOAD segment linked at 0 and relocated by the kernel.
Image.extend: the segment's file image is grown over the bss (zeros) and new data/code is appended behind it (vaddr NEW...).
New relocations go to the (empty) section .rel.sceStub.text.
P1 proportional text   0C5E24        the per-mode cell width is skipped, every glyph uses its own advance
P1b 0C6BC0             no centring of ! and ?
P2 coloured spans      0F930, 11004  start/end are 2-pixel units (unsigned) instead of 14-pixel cells; B8FD0/B90B4 measure them"""
import struct,sys,os,functools
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eb
SEG=0x60;FILESZ,MEMSZ=0x10d3c0,0x11e580;NEW=MEMSZ
def lohi(v): return (v+0x8000)>>16&0xffff,v&0xffff
@functools.lru_cache(None)
def pairs():
    """string/data vaddr -> [(lui address, lo address)], and lui address -> number of lo uses; plus words"""
    r={};use={};hi={};words={}
    for a,t,_ in eb.relocs():
        w=eb.u32(a)
        if t==2: words.setdefault(w,[]).append(a)
        elif t==5: hi[w>>16&31]=a
        elif t==6:
            b=w>>21&31
            if b in hi:
                h=hi[b];v=((eb.u32(h)&0xffff)<<16)+((w&0xffff)^0x8000)-0x8000
                r.setdefault(v&0xffffffff,[]).append((h,a));use[h]=use.get(h,0)+1
    return r,use,words
class Image:
    def __init__(s):
        s.d=bytearray(eb.D);s.ext=bytearray();s.rel=[];s.log=[]
    def w(s,v,x): struct.pack_into('<I',s.d,v+SEG,x)
    def r(s,v): return struct.unpack_from('<I',s.d,v+SEG)[0]
    def add(s,b,align=4):
        s.ext+=b'\0'*(-len(s.ext)%align);v=NEW+len(s.ext);s.ext+=b;return v
    def jal(s,at,target): s.w(at,0x0C000000|target>>2);s.rel.append((at,4))
    def room(s,v):
        """bytes from v to the next used byte (string slot)"""
        e=v+SEG
        while s0(e): e+=1
        while eb.D[e]==0: e+=1
        return e-(v+SEG)
    def string(s,v,b):
        """replace the NUL-terminated string at v; moved behind the image when it does not fit"""
        e=eb.D.index(b'\0',v+SEG)-(v+SEG);slot=(e+4)//4*4
        if len(b)+1<=slot: s.d[v+SEG:v+SEG+slot]=b+b'\0'*(slot-len(b));return
        n=s.add(b+b'\0');p,use,words=pairs();h,l=lohi(n)
        if v not in p and v not in words: raise KeyError('no reference to %x'%v)
        for a in words.get(v,[]): s.w(a,n)
        for hi,lo in p.get(v,[]):
            old=s.r(hi)&0xffff
            if use[hi]>1 and old!=h: raise ValueError('shared lui %x for %x'%(hi,v))
            s.w(hi,s.r(hi)&0xffff0000|h);s.w(lo,s.r(lo)&0xffff0000|l)
    def save(s):
        d=s.d;ext=bytes(s.ext)+b'\0'*(-len(s.ext)%16);cut=SEG+FILESZ
        img=bytes(d[:cut])+b'\0'*(MEMSZ-FILESZ)+ext;delta=len(img)-cut
        tail=bytearray(d[cut:]);o=bytearray(img+tail)
        sh=struct.unpack_from('<I',d,32)[0];n=struct.unpack_from('<H',d,48)[0];struct.pack_into('<I',o,32,sh+delta)
        struct.pack_into('<II',o,0x34+16,MEMSZ+len(ext),MEMSZ+len(ext))
        rel=b''.join(struct.pack('<II',a,t) for a,t in sorted(s.rel));o+=b'\0'*(-len(o)%4);ro=len(o);o+=rel
        for i in range(n):
            q=sh+delta+40*i;ty,_,_,off,sz=struct.unpack_from('<5I',o,q+4)
            if ty==0x700000a0 and sz==0: struct.pack_into('<II',o,q+16,ro,len(rel));rel=None
            elif off>=cut: struct.pack_into('<I',o,q+16,off+delta)
        assert rel is None;return bytes(o)
def s0(e): return eb.D[e]!=0
def patch_text(I,width):
    """P1 + P2; width: function byte value -> pixels (0 for the second byte of a pair never asked)"""
    assert I.r(0xc5e24)==0x56e00003 and I.r(0xc5e2c)>>26==4
    I.w(0xc5e24,0);I.w(0xc5e28,0)
    # P1b: '!' and '?' are no longer centred in a 14-pixel cell (function returns 0)
    I.w(0xc6bc0,0x03e00008);I.w(0xc6bc4,0x00001021)
    # P2 drawing: x*14 -> x*2, signed -> unsigned
    for a in (0xf9b0,0xf9cc,0xfa14,0xfa4c,0xfac8,0xfb04,0x11084,0x11098):
        w=I.r(a);assert w>>26==0 and w&0x3f==0 and w>>6&31==3,hex(a);I.w(a,w&~(31<<6)|1<<6)
    for a in (0xf9a0,0xf9a8,0xfa04,0xfa08,0xfa40,0xfa88,0xfabc,0xfaf0,0x1106c,0x11074):
        w=I.r(a);assert w>>26==0x20,hex(a);I.w(a,w&0x03ffffff|0x24<<26)
    tab=I.add(bytes(width(c) for c in range(256)),4)
    Z,AT,V0,T0,T1,T2,T3,T4,T5,S3,S5,RA=0,1,2,8,9,10,11,12,13,19,21,31
    i=lambda op,rs,rt,im:op<<26|rs<<21|rt<<16|im&0xffff
    r=lambda rs,rt,rd,fn,sa=0:rs<<21|rt<<16|rd<<11|sa<<6|fn
    h,l=lohi(tab)
    code=[i(4,0,0,2),i(9,0,T5,1),                      # end:   b body ; li t5,1 (round up)
          i(9,0,T5,0),                                 # start: li t5,0
          i(15,0,T0,h),i(9,T0,T0,l),i(9,S5,T1,0x5d),r(T1,S3,T2,0x21),r(0,0,V0,0x21),
          r(T1,T2,AT,0x2b),i(4,AT,0,10),0,             # loop: t1<t2 ?
          i(0x24,T1,T3,0),i(9,T1,T1,1),r(T3,T0,T4,0x21),i(0x24,T4,T4,0),
          i(10,T3,AT,0x80),i(5,AT,0,1),0,i(9,T1,T1,1),   # two-byte character
          i(4,0,0,-12),r(V0,T4,V0,0x21)]
    # branch layout is resolved below
    L=[];
    def pos(k): return k
    loop,done=8,21
    code[0]=i(4,0,0,3-1);code[9]=i(4,AT,0,done-10);code[16]=i(5,AT,0,19-17);code[17]=0;code[19]=i(4,0,0,loop-20)
    code+=[r(V0,T5,V0,0x21),r(RA,0,0,8),r(0,V0,V0,2,1)]   # done: v0+=t5 ; jr ra ; srl v0,v0,1
    v=I.add(b''.join(struct.pack('<I',c) for c in code),4)
    I.rel+=[(v+12,5),(v+16,6)]
    end,start=v,v+8
    for at,t in ((0xb8fd0,end),(0xb90b4,start)):
        assert I.r(at)>>16==0x0661,hex(at);I.jal(at,t)
        for k in (4,8,12): I.w(at+k,0)
def patch_prompts(I,width):
    """P3 button prompts (175EC, 17AA0): the per-prompt byte holds the pixel width of the text instead of its cell count"""
    tab=I.add(bytes(width(c) for c in range(256)),4);h,l=lohi(tab)
    i=lambda op,rs,rt,im:op<<26|rs<<21|rt<<16|im&0xffff
    r=lambda rs,rt,rd,fn,sa=0:rs<<21|rt<<16|rd<<11|sa<<6|fn
    V0,V1,A0,A1,A2,T0,T1,T3,T4,AT=2,3,4,5,6,8,9,11,12,1
    code=[i(15,0,T0,h),i(9,T0,T0,l),r(0,0,V0,0x21),
          i(0x24,A0,T3,0),i(4,T3,0,9),i(9,A0,A0,1),           # loop: c=*s++ ; end of string
          r(T3,T0,T4,0x21),i(0x24,T4,T4,0),i(10,T3,AT,0x80),i(5,AT,0,2),0,i(9,A0,A0,1),
          i(4,0,0,-10),r(V0,T4,V0,0x21),
          r(31,0,0,8),0]
    v=I.add(b''.join(struct.pack('<I',c) for c in code),4);I.rel+=[(v,5),(v+4,6)]
    # the replaced jal keeps its own relocation entry
    assert I.r(0x17bf0)>>26==3 and I.r(0x17bfc)==r(0,V0,A0,2,1)
    I.w(0x17bf0,0x0C000000|v>>2);I.w(0x17bfc,r(V0,0,A0,0x21))
    for a in (0x17778,0x177b8,0x1781c,0x17c88): w=I.r(a);assert w>>26==0x20,hex(a);I.w(a,w&0x03ffffff|0x24<<26)   # lb -> lbu
    for a,src in ((0x17798,V1),(0x177c4,A0),(0x17820,A0),(0x17c94,A2)):                                          # n*7*2 -> n
        x=I.r(a+8) if a!=0x177c4 else I.r(0x177cc);assert x>>6&31==1,hex(a)
        I.w(a,0);I.w(a+4,0);I.w(a+8,r(src,0,x>>11&31,0x21))
FRAME=0x90
def patch_frames(I):
    """P4 help texts are split into lines in a 64- (40-)byte stack buffer; longer lines overwrote the return address (crash).
    The frames grow to 0x90: 128 (120) bytes per line. Saved registers sit below the buffer, so nothing else moves."""
    for f,old,end in ((0x912c,0x50,0x9260),(0x1bf5c,0x50,0x1c08c),(0x1dfc0,0x50,0x1e0f0),(0x255d4,0x40,0x25714),(0x2e294,0x40,0x2e3d4)):
        assert I.r(f)==0x27bd0000|(-old&0xffff) and I.r(end)==0x27bd0000|old,hex(f)
        I.w(f,0x27bd0000|(-FRAME&0xffff));I.w(end,0x27bd0000|FRAME)
def patch_windows(I):
    """P5 the pilot Train list window (table 1011E4, entry = 6 shorts, last one the width) grows from 58 to 66 pixels: "Accuracy" touched its edge."""
    a=0x1011ec;assert I.r(a)==58<<16,hex(I.r(a));I.w(a,66<<16)
if __name__=='__main__':
    import font;sys.stdout.reconfigure(encoding='utf-8')
    I=Image();patch_text(I,lambda c:font.WIDTH.get(chr(c),14) if c<128 else 14);b=I.save();open(os.path.join(eb.ROOT,'work/cache/EBOOT.BIN'),'wb').write(b)
    import capstone;v=NEW+256
    for x in eb.md.disasm(bytes(I.ext[256:]),v): print(hex(x.address),x.mnemonic,x.op_str)
    print(len(b))
