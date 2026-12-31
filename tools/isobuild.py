"""Write files into a copy of the original image. EBOOT.BIN and small files stay in place; DATA0 is moved to the end of the image so it may grow.
The first run copies the whole image; later runs only rewrite the changed files."""
import os,struct,shutil,glob
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=glob.glob(os.path.join(ROOT,'*(Japan)*.iso'))[0]
SIZE=os.path.getsize(SRC);SEC=2048
def find(f,path):
    f.seek(0x8000);p=f.read(SEC);l,s=struct.unpack_from('<I',p,158)[0],struct.unpack_from('<I',p,166)[0]
    for part in path.split('/'):
        f.seek(l*SEC);d=f.read(s);o=0;hit=None
        while o<s:
            n=d[o]
            if n==0: o=(o//SEC+1)*SEC;continue
            if d[o+33:o+33+d[o+32]].split(b';')[0].decode('latin1')==part: hit=l*SEC+o;l,s=struct.unpack_from('<I',d,o+2)[0],struct.unpack_from('<I',d,o+10)[0];break
            o+=n
        if hit is None: raise KeyError(path)
    return l,s,hit
def both(v): return struct.pack('<I',v)+struct.pack('>I',v)
def build(out,inplace,tail):
    """inplace: {path: bytes no longer than the sectors of the original}; tail: {path: bytes} placed after the original end"""
    if not os.path.exists(out) or os.path.getsize(out)<SIZE: shutil.copyfile(SRC,out)
    with open(out,'r+b') as f,open(SRC,'rb') as s:
        f.truncate(SIZE)
        for p,b in inplace.items():
            l,n,h=find(s,p);room=-(-n//SEC)*SEC
            assert len(b)<=room,(p,len(b),room)
            f.seek(l*SEC);f.write(b+b'\0'*(room-len(b)));f.seek(h+10);f.write(both(len(b)))
        end=SIZE//SEC
        for p,b in tail.items():
            l,n,h=find(s,p);f.seek(end*SEC);f.write(b+b'\0'*(-len(b)%SEC))
            f.seek(h+2);f.write(both(end)+both(len(b)));end+=-(-len(b)//SEC)
        f.seek(0x8000+80);f.write(both(end))
    return end*SEC
