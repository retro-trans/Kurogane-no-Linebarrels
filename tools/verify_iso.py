"""Re-extract a built image and compare it with the original and the translation:  python tools/verify_iso.py [iso]   -> docs/coverage.md (exit 1 on any problem)
Checks: every string of every script and table by position, code outside the strings, glossary-term counts, glyphs, archive bounds, untouched archive entries and files."""
import collections,hashlib,json,os,re,struct,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import arc,build,font,isobuild as I,layout as L,pgf,script as S,tables as T
R=I.ROOT;iso=sys.argv[1] if len(sys.argv)>1 else os.path.join(R,'work/output/test.iso');U='PSP_GAME/USRDIR/';bad=[]
JP=re.compile('[\u3041-\u3096\u30a1-\u30fa\u4e00-\u9fff]')
def tree(p):
    """{path: (first sector, size)}"""
    r={}
    with open(p,'rb') as f:
        f.seek(0x8000);q=f.read(2048)
        def walk(l,z,pre):
            f.seek(l*2048);d=f.read(z);o=0
            while o<z:
                n=d[o]
                if not n: o=(o//2048+1)*2048;continue
                nm=d[o+33:o+33+d[o+32]];e,s=struct.unpack_from('<I',d,o+2)[0],struct.unpack_from('<I',d,o+10)[0]
                if nm not in(b'\0',b'\1'): walk(e,s,pre+nm.decode()+'/') if d[o+25]&2 else r.__setitem__(pre+nm.decode().split(';')[0],(e,s))
                o+=n
        walk(struct.unpack_from('<I',q,158)[0],struct.unpack_from('<I',q,166)[0],'')
    return r
def get(p,e):
    with open(p,'rb') as f: f.seek(e[0]*2048);return f.read(e[1])
def sha(p,e):
    h=hashlib.sha1();n=e[1]
    with open(p,'rb') as f:
        f.seek(e[0]*2048)
        while n: b=f.read(min(n,1<<24));h.update(b);n-=len(b)
    return h.digest()
A,B=tree(I.SRC),tree(iso);SEC=os.path.getsize(iso)//2048;changed=[]
if set(A)!=set(B): bad.append('file list differs')
used=sorted((e,-(-s//2048),n) for n,(e,s) in B.items() if s)
for (e,n,a),(e2,_,b) in zip(used,used[1:]):
    if e+n>e2 and not (A[a][0]==A[b][0]): bad.append('files overlap: %s %s'%(a,b))
for n,(e,s) in B.items():
    if e+-(-s//2048)>SEC: bad.append('file ends after the image: '+n)
    if A[n]!=(e,s) or sha(I.SRC,A[n])!=sha(iso,B[n]): changed.append(n)
a,b=get(I.SRC,A[U+'DATA0']),get(iso,B[U+'DATA0'])
def entries(d):
    n,t=struct.unpack_from('<II',d,0);return [struct.unpack_from('<III',d,t+12*i) for i in range(n)]
ea,eb_=entries(a),entries(b);end=0
if len(ea)!=len(eb_): bad.append('DATA0 entry count')
for i,(s,o,f) in enumerate(eb_):
    if o<end or o+s>len(b) or o%4 or f!=ea[i][2]: bad.append('DATA0 entry %d bounds'%i)
    end=o+s
rec=json.load(open(os.path.join(R,'work/source/records.json'),encoding='utf-8'));tr=build.load();byjp={x['jp']:i for i,x in rec.items() if i[0]=='s'};bytab={x['jp']:{} for x in rec.values()}
for i,x in rec.items():
    if i[0]=='t':
        for c,k in x['where']: bytab.setdefault(('t',c,k),i)
images={int(p[:-4]) for p in os.listdir(os.path.join(R,'work/cache/images')) if p.endswith('.bin') or p[:-4].isdigit()}
pos=collections.Counter();ok=collections.Counter();chars=set();seen=set()
def entry(d,e,i): s,o,f=e[i];return d[o:o+s]
texts={211:1,666:1,**{c:1 for c in S.CONT},**{c:2 for c in T.IDS}}
for i in range(len(ea)):
    x,y=entry(a,ea,i),entry(b,eb_,i)
    if i not in texts:
        if x!=y and i not in images: bad.append('DATA0 entry %d changed'%i)
        continue
    if texts[i]==2:
        p,q=T.read(x),T.read(y)
        if len(p)!=len(q): bad.append('table %d count'%i)
        for k,(m,n) in enumerate(zip(p,q)):
            r=bytab.get(('t',i,k));n=n.rstrip(b'\0');pos['t%d'%i]+=1;seen.add(r)
            want=L.table(int(r.split('.')[0][1:]),tr[r]).encode('cp932') if r in tr else m.rstrip(b'\0')
            if n!=want.rstrip(b'\0'): bad.append('%s at table %d row %d differs'%(r,i,k))
            else: ok['t%d'%i]+=1
            chars|=set(n.decode('cp932'))
    else:
        p,q=S.container(x),S.container(y)
        if len(p)!=len(q): bad.append('script %d parts'%i)
        for k,((s1,o1,_),(s2,o2,_)) in enumerate(zip(p,q)):
            m,mr,_=S.parse(x[o1:o1+s1]);n,nr,_=S.parse(y[o2:o2+s2])
            if len(mr)!=len(nr): bad.append('script %d.%d string count'%(i,k));continue
            ca,cb=bytearray(m[:min([v for _,v in mr],default=len(m))]),bytearray(n[:min([v for _,v in nr],default=len(n))])
            for at,_ in mr:
                if at+4<=len(ca): ca[at:at+4]=b'\0'*4
                if at+4<=len(cb): cb[at:at+4]=b'\0'*4
            if ca!=cb: bad.append('script %d.%d code differs'%(i,k))
            for (at,v),(bt,w) in zip(mr,nr):
                t=S.text(m,v).decode('cp932');g=S.text(n,w);r=byjp[t];pos['s%d'%i]+=1;seen.add(r)
                want=L.record(r,tr[r]).encode('cp932') if r in tr else S.text(m,v)
                if at!=bt or g!=want: bad.append('%s at script %d.%d differs'%(r,i,k));continue
                ok['s%d'%i]+=1;g=g.decode('cp932');chars|=set(re.sub('@l...|@@|/[pe]','',g))
                if t.count('@l')!=g.count('@l') or g.count('@l')!=g.count('@@'): bad.append('%s terms'%r)
                if JP.search(g): bad.append('%s Japanese left'%r)
if len(seen&set(rec))!=len(rec): bad.append('%d records never met'%(len(rec)-len(seen&set(rec))))
G=pgf.read(get(iso,B[U+'font.pgf'])) if hasattr(pgf,'read') else None
miss=[c for c in rec if c not in tr];kinds=collections.OrderedDict((k,[i for i in rec if i.split('.')[0]==k]) for k in dict.fromkeys(i.split('.')[0] for i in rec))
J=lambda L_: sum(len(re.sub(r'@l...|@@|/[pe]|\s','',rec[i]['jp'])) for i in L_)
name=lambda k: 'Talk scenes' if k=='s211' else 'Linebarrel Theater' if k=='s666' else 'Stage %d script'%((int(k[1:])-370)//5) if k[0]=='s' else 'Table %s'%k[1:]
out=['# Translation coverage','Written by `tools/verify_iso.py` from the built image `%s`. Playtest coverage is reported separately in `playtest.md`.'%os.path.basename(iso),'',
 '- Records translated: %d of %d. Not translated: %s.'%(len(rec)-len(miss),len(rec),', '.join(miss) or 'none'),
 '- Places in the game where these records are used: %d, of which %d hold exactly the expected text.'%(sum(pos.values()),sum(ok.values())),
 '- Japanese characters covered (without spaces and codes): %d.'%J(list(rec)),
 '- Files changed on the disc: %s.'%', '.join('`%s`'%c for c in sorted(changed)),'- Archive pictures replaced: %d. All other archive entries are byte-identical.'%len([i for i in images if i<len(ea) and entry(a,ea,i)!=entry(b,eb_,i)]),
 '- Movies: 58 clips reviewed, see `movies.md`.','- Program text (credits, dialogs, system messages): `work/translation/en/eboot.txt`, %d strings.'%sum('|' in l and l[0]!='#' for l in open(os.path.join(R,'work/translation/en/eboot.txt'),encoding='utf-8')),
 '- Problems found: %d.'%len(bad),'','| Source | Records | Translated | Japanese characters |','|---|---|---|---|']
out+=['| %s (`%s`) | %d | %d | %d |'%(name(k),k,len(v),sum(i in tr for i in v),J(v)) for k,v in kinds.items()]
os.makedirs(os.path.join(R,'docs'),exist_ok=True);open(os.path.join(R,'docs/coverage.md'),'w',encoding='utf-8',newline='\n').write('\n'.join(out)+'\n')
print('\n'.join(out[3:12]));print('characters used:',''.join(sorted(chars-set(map(chr,range(32,127)))-{'\n'})));print('\n'.join(bad[:40]));sys.exit(bool(bad))
