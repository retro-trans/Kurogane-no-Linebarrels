"""Event script containers and their compiled scripts (DATA0 211 = story, 370..495 step 5 = stages, 666 = side events).
container = same table as DATAn (tools/arc.py). script = u32 size of the body, body (0x100 header, code, string pool), zero padding.
A string operand is byte 4F + u32 offset into the body; the call before it is 42 <int> 42 <speaker>.
A script is rebuilt by writing a completely new pool after the code, so strings have no length limit."""
import struct,re
CONT=[211]+list(range(370,496,5))+[666]
REF=re.compile(rb'\x4f(?=(.{4}))',re.S)
def container(d):
    n,t=struct.unpack_from('<II',d,0)
    return [struct.unpack_from('<III',d,t+i*12) for i in range(n)]
def pack(files,flags,align=4):
    """container from file contents, same layout as the original (table, then 4-aligned files)"""
    n=len(files);o=0x14+12*n;t=b'';b=b''
    for f,g in zip(files,flags):
        t+=struct.pack('<III',len(f),o+len(b),g);b+=f+b'\0'*(-len(f)%align)
    return struct.pack('<5I',n,0x14,0,0,0)+t+b
def parse(f):
    """-> (body, [(operand position, string offset)], pool start) ; positions are relative to the body"""
    n=struct.unpack_from('<I',f,0)[0];b=f[4:5+n];cand=[]
    for m in REF.finditer(b,0x100):
        v=struct.unpack('<I',m.group(1))[0]
        if 0x100<v<n and b[v-1]==0 and b[v]!=0: cand.append((m.start(),v))
    # the pool is the tail: drop candidates that point before the last operand
    while cand:
        pool=min(v for _,v in cand);bad=[c for c in cand if c[0]>=pool]
        if not bad: break
        cand=[c for c in cand if c[0]<pool]
    return b,cand,(min(v for _,v in cand) if cand else n)
def text(b,v): return b[v:b.index(b'\0',v)] if b.find(b'\0',v)>=0 else b[v:]
def speaker(b,p): return struct.unpack_from('<i',b,p-4)[0] if b[p-5]==0x42 else None
def rebuild(f,new):
    """new: {old string offset: bytes}"""
    b,refs,pool=parse(f)
    if not refs or not any(v in new and new[v]!=text(b,v) for _,v in refs): return f
    out=bytearray(b[:pool]);at={}
    for v in sorted({v for _,v in refs}):
        s=new.get(v,text(b,v))
        out+=b'\0'*(-len(out)%4);at[v]=len(out);out+=s+b'\0'
    for p,v in refs: struct.pack_into('<I',out,p+1,at[v])
    out+=b'\0'*(-len(out)%4)
    return struct.pack('<I',len(out))+bytes(out)
