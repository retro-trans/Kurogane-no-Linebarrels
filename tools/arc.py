"""DATA0/1/2 archive reader/writer.
header: u32 count, u32 table_offset(0x14), 3*u32 0; entry: u32 size, u32 offset, u32 flag
usage: python tools/arc.py list <arc> | unpack <arc> <outdir>"""
import sys,os,struct
def read(p):
    d=open(p,'rb').read();n,t=struct.unpack_from('<II',d,0)
    return d,[struct.unpack_from('<III',d,t+i*12) for i in range(n)]
if __name__=='__main__':
    d,e=read(sys.argv[2])
    if sys.argv[1]=='unpack':
        os.makedirs(sys.argv[3],exist_ok=True)
        for i,(s,o,f) in enumerate(e): open('%s/%04d.bin'%(sys.argv[3],i),'wb').write(d[o:o+s])
    else:
        for i,(s,o,f) in enumerate(e): print(i,s,hex(o),f,d[o:o+16].hex(),ascii(d[o:o+8]))
