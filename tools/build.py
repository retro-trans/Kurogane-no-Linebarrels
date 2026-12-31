"""Build the English image.  python tools/build.py [out.iso]
Translations: work/translation/en/s<container>.txt and t<table>.txt, one record per line: id|English  (see tools/layout.py for the markup)."""
import glob,json,os,struct,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import arc,script as S,tables as T,isobuild,font,layout,eboot,eb,subs,smalltext
R=isobuild.ROOT;U='PSP_GAME/USRDIR/';D=os.path.join(R,'work/source/disc/');TR=os.path.join(R,'work/translation/en/');[os.makedirs(os.path.join(R,'work',x),exist_ok=True) for x in ('cache','output')]
def load():
    """{record id: English}; later duplicates win"""
    r={}
    for p in sorted(glob.glob(TR+'[st]*.txt')):
        k=os.path.basename(p)[:-4]
        for l in open(p,encoding='utf-8'):
            l=l.rstrip('\r\n')
            if not l.strip() or l[0]=='#': continue
            i,t=l.split('|',1);r['%s.%s'%(k,i.strip())]=t if k[0]=='t' else t.strip()
    return r
def data0(tr,rec,over={}):
    d,e=arc.read(D+U+'DATA0');fs=[d[o:o+s] for s,o,f in e];sub={};tab={};n=0
    for i,t in tr.items():
        if i not in rec: print('unknown record',i);continue
        x=rec[i];n+=1
        if i[0]=='s':
            g=layout.record(i,t).encode('cp932')
            for c,k,v in x['where']: sub.setdefault(c,{}).setdefault(k,{})[v]=g
        else:
            g=layout.table(int(i.split('.')[0][1:]),t).encode('cp932')+b'\0'
            for c,k in x['where']: tab.setdefault(c,{})[k]=g
    for c,ks in sub.items():
        ce=S.container(fs[c]);p=[fs[c][o:o+s] for s,o,f in ce]
        for k,new in ks.items(): p[k]=S.rebuild(p[k],new)
        fs[c]=S.pack(p,[x[2] for x in ce])
    for c,ks in tab.items():
        l=T.read(fs[c])
        for k,g in ks.items(): l[k]=g
        fs[c]=T.write(l)
    for i,b in over.items(): fs[i]=b
    m=len(fs);t=struct.pack('<5I',m,0x14,0,0,0);pos=e[0][1];parts=[]
    for (s,o,f),x in zip(e,fs):
        q=-pos%4;parts.append(b'\0'*q);pos+=q;t+=struct.pack('<III',len(x),pos,f);parts.append(x);pos+=len(x)
    return t+b'\0'*(e[0][1]-len(t))+b''.join(parts),n
def width(c): return font.WIDTH.get(chr(c),14) if c<128 else 14
def smallwidth(c): return smalltext.WIDTH.get(chr(c),14)
def program():
    I=eboot.Image();eboot.patch_text(I,width);eboot.patch_prompts(I,smallwidth);eboot.patch_frames(I);eboot.patch_windows(I);smalltext.patch(I)
    p=TR+'eboot.txt'
    if os.path.exists(p):
        for l in open(p,encoding='utf-8'):
            if '|' in l and l[0]!='#': a,t=l.rstrip('\n').split('|',1);I.string(int(a,16)-eboot.SEG,layout.clean(t).replace('|','\n').encode('cp932'))
    subs.patch(I)
    r=os.path.join(R,'work/cache/rects.json')
    if os.path.exists(r):                                # sprite rectangles of the redrawn sheets (tools/images.py)
        for a,q in json.load(open(r)).items(): struct.pack_into('<4H',I.d,int(a),*q)
    return I.save()
def sfo():
    d=bytearray(open(D+'PSP_GAME/PARAM.SFO','rb').read());old='鉄のラインバレル'.encode();new=b'Kurogane no Linebarrels';assert d.count(old)==1
    k,v,n=struct.unpack_from('<III',d,8)
    for i in range(n):
        ko,f,l,m,o=struct.unpack_from('<HHIII',d,20+16*i)
        if d[k+ko:k+ko+6]==b'TITLE\0': assert len(new)<m;d[v+o:v+o+m]=new+b'\0'*(m-len(new));struct.pack_into('<I',d,20+16*i+4,len(new)+1)
    return bytes(d)
def main(out):
    rec=json.load(open(os.path.join(R,'work/source/records.json'),encoding='utf-8'));tr=load();over={}
    for p in glob.glob(os.path.join(R,'work/cache/images/*.*')): over[int(os.path.basename(p)[:-4])]=open(p,'rb').read()
    d0,n=data0(tr,rec,over);tail={U+'DATA0':d0,'PSP_GAME/SYSDIR/EBOOT.BIN':program()}
    for f in ('font.pgf','fontSub.pgf'): tail[U+f]=font.build(f)
    p=os.path.join(R,'work/cache/images/63.png')
    if os.path.exists(p): tail['PSP_GAME/PIC0.PNG']=open(p,'rb').read()
    size=isobuild.build(out,{'PSP_GAME/PARAM.SFO':sfo()},tail);print('%d of %d records translated, %d images, %d bytes'%(n,len(rec),len(over),size))
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else os.path.join(R,'work/output/test.iso'))
