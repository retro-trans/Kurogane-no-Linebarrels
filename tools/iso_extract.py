"""Extract every file of a PSP ISO (ISO9660) to a folder and write a manifest.
usage: python tools/iso_extract.py <iso> <outdir>"""
import sys,os,struct,json
def main(iso,out):
    f=open(iso,'rb');f.seek(0x8000);p=f.read(2048)
    u=lambda b,o:struct.unpack_from('<I',b,o)[0]
    man=[]
    def walk(l,s,pa):
        f.seek(l*2048);d=f.read(s);o=0
        while o<s:
            n=d[o]
            if n==0:
                o=(o//2048+1)*2048;continue
            e=d[o:o+n];lba,sz=u(e,2),u(e,10);nm=e[33:33+e[32]]
            if nm not in(b'\0',b'\1'):
                q=(pa+'/' if pa else '')+nm.decode('latin1')
                if e[25]&2: walk(lba,sz,q)
                else:
                    man.append(dict(path=q,lba=lba,size=sz,dirent=l*2048+o))
                    dst=os.path.join(out,q);os.makedirs(os.path.dirname(dst),exist_ok=True)
                    f.seek(lba*2048);left=sz
                    with open(dst,'wb') as g:
                        while left:
                            b=f.read(min(left,1<<24));g.write(b);left-=len(b)
            o+=n
    walk(u(p,158),u(p,166),'')
    json.dump(man,open(os.path.join(out,'manifest.json'),'w'),indent=1)
    print(len(man),'files')
main(*sys.argv[1:3])
