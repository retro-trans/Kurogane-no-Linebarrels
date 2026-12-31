"""Timed subtitles over the original movies (no re-encoding).  Cues: work/translation/en/movies.txt   movie|start-end|text (seconds)
Every cue is drawn into a 16-bit picture (0 = transparent) behind the program; the frame routine copies it into the decoded frame.
Hooks: C7D90 (sprintf of the movie name: remembers the movie number), C7BA4 (scePsmfPlayerGetVideoData: draws after every new frame), C81A8 (sceGuTexImage: draws again right before the frame is shown).
Time = display time stamp of the frame minus the one of the first frame, so skipping, pausing and replaying need no extra care.
python tools/subs.py   lists the cues, previews over the real frames -> work/movies/sub_<n>.png"""
import os,re,struct,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import font
CUES=os.path.join(font.R,'work/translation/en/movies.txt')
REG={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
def asm(src,org):
    """small MIPS assembler -> code bytes, relocations [(vaddr,type)]; hi()/lo() and jal/j targets are relocated"""
    L=[];lab={}
    for l in src.split('\n'):
        l=l.split('#')[0].strip()
        if not l: continue
        if l.endswith(':'): lab[l[:-1]]=org+4*len(L);continue
        L.append(l)
    out=[];rel=[]
    I=dict(addiu=9,slti=10,sltiu=11,andi=12,ori=13);M=dict(lw=0x23,sw=0x2b,lbu=0x24,lhu=0x25,sh=0x29,sb=0x28);Q=dict(addu=0x21,subu=0x23,sltu=0x2b);S=dict(sll=0,srl=2,sra=3)
    num=lambda x:lab[x] if x in lab else int(x,0)
    for k,l in enumerate(L):
        pc=org+4*k;op,_,a=l.partition(' ');a=[x.strip() for x in a.split(',')] if a else [];r=lambda x:REG[x]
        def imm(x):
            m=re.match(r'(hi|lo)\((\w+)\)$',x)
            if m: v=num(m[2]);rel.append((pc,5 if m[1]=='hi' else 6));return ((v+0x8000)>>16 if m[1]=='hi' else v)&0xffff
            return int(x,0)&0xffff
        if op=='nop': w=0
        elif op=='lui': w=15<<26|r(a[0])<<16|imm(a[1])
        elif op in I: w=I[op]<<26|r(a[1])<<21|r(a[0])<<16|imm(a[2])
        elif op in M: m=re.match(r'(.+)\((\w+)\)$',a[1]);w=M[op]<<26|r(m[2])<<21|r(a[0])<<16|imm(m[1])
        elif op in Q: w=r(a[1])<<21|r(a[2])<<16|r(a[0])<<11|Q[op]
        elif op=='or': w=r(a[1])<<21|r(a[2])<<16|r(a[0])<<11|0x25
        elif op in S: w=r(a[1])<<16|r(a[0])<<11|int(a[2])<<6|S[op]
        elif op=='.word': w=int(a[0],0)
        elif op=='jr': w=r(a[0])<<21|8
        elif op in('j','jal'): w=(2 if op=='j' else 3)<<26|num(a[0])>>2;rel.append((pc,4))
        elif op in('beq','bne'): w=(4 if op=='beq' else 5)<<26|r(a[0])<<21|r(a[1])<<16|(num(a[2])-pc-4>>2)&0xffff
        elif op=='bltz': w=1<<26|r(a[0])<<21|(num(a[1])-pc-4>>2)&0xffff
        else: raise ValueError(l)
        out.append(w)
    return struct.pack('<%dI'%len(out),*out),rel,lab
def cues():
    r=[]
    if os.path.exists(CUES):
        for l in open(CUES,encoding='utf-8'):
            if l.strip() and l[0]!='#': m,t,s=l.rstrip('\n').split('|',2);a,b=map(float,t.split('-'));r.append((int(m),a,b,s))
    return sorted(r)
def picture(s):
    """-> x,y,w,h, 16-bit pixels: white text, black rim, bottom centre"""
    from images import label,RS
    l=[label(p,20,16,(255,255,255),[(2,(0,0,0))],font=RS) for p in s.split('|')];w=max(i.width for i in l);w+=w&1;h=20*len(l);im=Image.new('RGBA',(w,h),(0,0,0,0))
    for k,i in enumerate(l): im.paste(i,((w-i.width)//2,20*k))
    a=np.asarray(im).astype(int);g=a[...,0]>>3;p=np.where(a[...,3]>=110,0x8000|g*0x421,0).astype('<u2');return (480-w)//2,262-h,w,h,p
HOOK='''
start:                      # replaces sprintf(buf,fmt,number)
lui t0,hi(DATA)
addiu t0,t0,lo(DATA)
sw a2,0(t0)
addiu t1,zero,-1
j 0xf4f60
sw t1,4(t0)
frame:                      # replaces scePsmfPlayerGetVideoData(player,data)
addiu sp,sp,-0x10
sw ra,0xc(sp)
sw s0,8(sp)
jal 0xfae7c
addu s0,a1,zero
bne v0,zero,done
addu t6,s0,zero
jal draw
nop
addu v0,zero,zero
done:
lw ra,0xc(sp)
lw s0,8(sp)
jr ra
addiu sp,sp,0x10
show:                       # replaces sceGuTexImage: the frame may be shown before the decoder thread got to "draw"
addiu sp,sp,-0x10
sw ra,0xc(sp)
sw t0,8(sp)
jal draw
addiu t6,v0,0x50
lw ra,0xc(sp)
lw t0,8(sp)
j 0xe5f30
addiu sp,sp,0x10
draw:                       # t6 -> width, buffer, time stamp; uses at, t0-t9, v1
lui t9,hi(DATA)
addiu t9,t9,lo(DATA)
lw t0,8(t6)                 # display time stamp, 90 kHz
lw v1,4(t6)
lw t1,4(t9)
addiu t2,zero,-1
bne t1,t2,known
nop
sw t0,4(t9)
addu t1,t0,zero
known:
subu t0,t0,t1
lw t1,0(t9)
addiu t8,t9,8
next:
lw t2,0(t8)                 # movie, start, end, byte offset, width, height, picture
bltz t2,out
nop
bne t2,t1,skip
lw t3,4(t8)
sltu at,t0,t3
bne at,zero,skip
lw t3,8(t8)
sltu at,t0,t3
beq at,zero,skip
lw t4,12(t8)
addu t4,t4,v1
lui t5,0x4000               # uncached: the picture is read by the graphics chip
or t4,t4,t5
lw t6,20(t8)
lw t7,24(t8)
row:
lw t5,16(t8)
addu t3,t4,zero
pixel:
lhu t2,0(t7)
beq t2,zero,clear
addiu t7,t7,2
sh t2,0(t3)
clear:
addiu t5,t5,-1
bne t5,zero,pixel
addiu t3,t3,2
addiu t6,t6,-1
bne t6,zero,row
addiu t4,t4,0x400
skip:
beq zero,zero,next
addiu t8,t8,28
out:
jr ra
nop
'''
def patch(I):
    C=cues()
    if not C: return
    ptr=[]
    for m,a,b,s in C: x,y,w,h,p=picture(s);ptr.append((x,y,w,h,I.add(p.tobytes(),4)))
    d=struct.pack('<Ii',0,-1)
    for (m,a,b,s),(x,y,w,h,v) in zip(C,ptr): d+=struct.pack('<7I',m,round(a*90000),round(b*90000),(y*512+x)*2,w,h,v)
    D=I.add(d+struct.pack('<i',-1),4);I.rel+=[(D+8+28*k+24,2) for k in range(len(C))]
    org=I.add(b'',4);b,rel,lab=asm(HOOK.replace('DATA','0x%x'%D),org);assert I.add(b,4)==org;I.rel+=rel
    for at,old,t in ((0xc7d90,0xf4f60,'start'),(0xc7ba4,0xfae7c,'frame'),(0xc81a8,0xe5f30,'show')):
        assert I.r(at)==0x0c000000|old>>2;I.w(at,0x0c000000|lab[t]>>2)      # these calls already have relocations
    return D
if __name__=='__main__':
    import cv2;sys.stdout.reconfigure(encoding='utf-8')
    for m,a,b,s in cues():
        v=cv2.VideoCapture(font.R+'/work/source/disc/PSP_GAME/USRDIR/movie/mov%03d.pmf'%m);v2=[]
        x,y,w,h,p=picture(s);k=0
        while 1:
            ok,i=v.read()
            if not ok: break
            if k==int((a+b)/2*29.97): q=i[y:y+h,x:x+w];t=p!=0;q[t]=((p[t]&31)*255//31)[:,None];cv2.imwrite(font.R+'/work/movies/sub_%03d.png'%m,i)
            k+=1
        print(m,a,b,s,(x,y,w,h))
