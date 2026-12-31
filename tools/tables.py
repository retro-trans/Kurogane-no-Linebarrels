"""Indexed string tables in DATA0: u32 1, u32 count, u32 0x18, 3*u32 0, (u32 0, u32 0x20), count*(u32 size incl. NUL, u32 offset), strings (4-aligned)."""
import struct
IDS=list(range(11,26))+list(range(660,665))
def read(d):
    n=struct.unpack_from('<I',d,4)[0];o=[]
    for i in range(n):
        s,p=struct.unpack_from('<II',d,0x20+8*i);o.append(d[p:p+s])
    return o
def write(strs):
    n=len(strs);t=struct.pack('<8I',1,n,0x18,0,0,0,0,0x20);p=0x20+8*n;b=b''
    for s in strs:
        t+=struct.pack('<II',len(s),p+len(b));b+=s+b'\0'*(-len(s)%4)
    return t+b
