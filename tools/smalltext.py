"""P6 small text.  The game has one 14-pixel text size; status pages, lists and button prompts show it shrunk to 0.8 or 0.7 by leaving out
pixel rows and columns, which ruins Latin letters.  Every text is a 4-bit texture of 32 rows and uses only rows 4-16, so:
  BLIT   (C5F00, end of the text builder) draws the same string once more with an 11-pixel font into rows 18-30 and keeps its width in the
         last halfword of the texture (0 = no small version, e.g. Japanese characters)
  SIZE / PLACE / PART  (C6088, C6488, C6620: the three draw routines) show rows 18-30 without scaling when a scale below 1 is asked for and a
         small version exists; ordinary text now shows 18 rows, so the lower part never appears
No extra memory per text; the glyphs take about 5 KB behind the program.
python tools/smalltext.py   preview -> work/ui/preview/smalltext.png"""
import os,struct,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
import font,subs
SIZE=11;TOP=18;ROWS=13;BASE=11                 # BASE: rows above the baseline, same height as the shrunk text had
F=ImageFont.truetype(font.TTF,SIZE)
def glyph(ch):
    """-> advance, width, rows of 0..15 (ROWS x width); the cell starts at the pen position"""
    adv=max(3,round(F.getlength(ch)));m=Image.new('L',(32,ROWS+8),0);ImageDraw.Draw(m).text((8,BASE),ch,font=F,fill=255,anchor='ls');b=m.getbbox()
    if not b: return adv,1,[0]*ROWS
    assert b[1]>=0 and b[3]<=ROWS,(ch,b);x=min(8,b[0]);w=b[2]-x;p=m.crop((x,0,x+w,ROWS)).tobytes()
    return adv,w,[min(15,(v*15+127)//255) for v in p]
G=[glyph(chr(c)) for c in range(32,127)]
WIDTH={chr(32+k):g[0] for k,g in enumerate(G)}
def width(s): return sum(WIDTH[c] for c in s)
def table():
    """u16 offsets of 95 glyphs, then {advance, width, rows of packed nibbles (low nibble = left pixel)}"""
    o=[];d=b''
    for adv,w,p in G:
        o.append(190+len(d));d+=bytes((adv,w))
        for r in range(ROWS):
            q=p[r*w:r*w+w]+[0]*(w&1);d+=bytes(q[i]|q[i+1]<<4 for i in range(0,len(q),2))
    assert o[-1]<65536;return struct.pack('<95H',*o)+d
# f0 = small integer in REG * scale (f20) -> OUT
def fmul(reg,out):
    n=subs.REG;return '\n'.join(('.word 0x%x'%(0x44800000|n[reg]<<16),'.word 0x46800020','.word 0x46140002','.word 0x4600000d','.word 0x%x'%(0x44000000|n[out]<<16)))
def test(obj,no):
    """t0 = small width of the text object, jumps to NO unless scale < 1 and a small version exists"""
    return '''lw t0,0(%s)
lw t1,4(%s)
sll t1,t1,4
addu t0,t0,t1
lhu t0,-2(t0)
.word 0x4409a000
lui t2,0x3f80
sltu t2,t1,t2
beq t2,zero,%s
nop
beq t0,zero,%s
nop
'''%(obj,obj,no,no)
HOOK='''
size5:
j size
addu t3,s5,zero
size4:
addu t3,s4,zero
size:
'''+test('t3','plain')+'''
addiu a1,zero,%d
addu a2,a0,zero
j 0xe57cc
addiu a3,zero,%d
plain:
addiu t1,zero,18
'''%(ROWS,ROWS)+fmul('t1','a3')+'''
j 0xe57cc
addiu a1,zero,18
place:
'''+test('s4','asis')+'''
lw t1,8(s4)
'''+fmul('t1','t4')+'''
subu t4,t4,t0
andi t1,s0,2
bne t1,zero,move
nop
sra t4,t4,1
andi t1,s0,0x10
bne t1,zero,move
nop
addu t4,zero,zero
move:
addu a0,a0,t4
addu a3,zero,zero
lui t3,hi(0x11be90)
lw t1,lo(0x11be90)(t3)
lui t3,hi(0x11be8c)
lw t2,lo(0x11be8c)(t3)
j 0xe57e8
addiu t0,zero,%d
asis:
j 0xc6050
nop
part:
addu t3,t1,zero
addu t4,t2,zero
'''%TOP+test('s5','partas')+'''
addu t1,t3,zero
addu t2,t4,zero
j 0xe57e8
addiu t0,zero,%d
partas:
addu t1,t3,zero
addu t2,t4,zero
j 0xe57e8
addu t0,zero,zero
blit:
lw a0,0x38(sp)
lw a1,0(s3)
beq a0,zero,out
lw a2,4(s3)
beq a1,zero,out
srl a3,a2,1
sll t9,a2,4
addu t9,t9,a1
sll v1,a2,3
addu v1,v1,a2
addu v1,v1,a1
addu t0,zero,zero
char:
lhu t1,0(a0)
beq t1,zero,done
addiu a0,a0,2
addiu t1,t1,-32
sltiu at,t1,95
beq at,zero,out
sll t1,t1,1
lui t2,hi(TABLE)
addiu t2,t2,lo(TABLE)
addu t1,t1,t2
lhu t1,0(t1)
addu t2,t2,t1
lbu t3,0(t2)
lbu t4,1(t2)
addiu t2,t2,2
addu at,t0,t4
sltu at,a2,at
bne at,zero,out
addiu t5,zero,%d
addu t7,v1,zero
row:
addu t8,t0,zero
addu t6,zero,zero
col:
srl at,t6,1
addu at,t2,at
lbu at,0(at)
andi v0,t6,1
beq v0,zero,left
nop
srl at,at,4
left:
andi at,at,15
beq at,zero,next
srl v0,t8,1
addu v0,t7,v0
andi t1,t8,1
beq t1,zero,put
nop
sll at,at,4
put:
lbu t1,0(v0)
or t1,t1,at
sb t1,0(v0)
next:
addiu t6,t6,1
bne t6,t4,col
addiu t8,t8,1
addiu at,t4,1
srl at,at,1
addu t2,t2,at
addiu t5,t5,-1
bne t5,zero,row
addu t7,t7,a3
beq zero,zero,char
addu t0,t0,t3
done:
sh t0,-2(t9)
out:
j 0xfb0b4
nop
'''%(TOP,ROWS)
def patch(I):
    t=I.add(table(),4);org=I.add(b'',4);b,rel,lab=subs.asm(HOOK.replace('TABLE','0x%x'%t),org);assert I.add(b,4)==org;I.rel+=rel
    for at,old,n in ((0xc6168,0xe57cc,'size4'),(0xc64f8,0xe57cc,'plain'),(0xc6698,0xe57cc,'size5'),(0xc645c,0xc6050,'place'),(0xc67a8,0xe57e8,'part'),(0xc5f00,0xfb0b4,'blit')):
        assert I.r(at)==0x0c000000|old>>2,hex(at);I.w(at,0x0c000000|lab[n]>>2)      # these calls already have relocations
    # button prompts: their layout now counts small pixels, so the 0.8 in it becomes 1
    for a,o,reg in ((0x177d0,0x177dc,3),(0x17c34,0x17c40,5)):
        assert I.r(a)==15<<26|reg<<16|0x3f4c and I.r(o)==13<<26|reg<<21|reg<<16|0xcccd;I.w(a,15<<26|reg<<16|0x3f80);I.w(o,13<<26|reg<<21|reg<<16)
if __name__=='__main__':
    L=['Select   Change Character   To Machine   Details   Confirm   Back','Attack   Defense   Evasion   Accuracy   Luck   Not learned','ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz','0123456789 .,:;!?\'"()[]+-*/=%&#@<>']
    o=Image.new('RGB',(400,len(L)*16+4),(60,62,70))
    for j,s in enumerate(L):
        m=Image.new('L',(400,ROWS));x=2
        for c in s:
            a,w,p=G[ord(c)-32]
            for k,v in enumerate(p):
                if v: m.putpixel((x+k%w,k//w),v*17)
            x+=a
        for dx,dy in((1,1),(-1,1),(1,-1),(-1,-1)): o.paste((0,0,0),(2+dx,2+j*16+dy),m)
        o.paste((255,255,255),(2,2+j*16),m)
    p=os.path.join(font.R,'work/ui/preview');os.makedirs(p,exist_ok=True);o.resize((1600,o.height*4),0).save(p+'/smalltext.png');print(len(table()),'bytes of glyphs')
