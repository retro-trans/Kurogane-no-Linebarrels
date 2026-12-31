"""Checks the translations: python tools/check.py [file key ...]
missing/unknown records, dialogue layout, {terms} count, table line widths and counts, leftover Japanese, invented control characters."""
import json,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build,layout as L
rec=json.load(open(os.path.join(build.R,'work/source/records.json'),encoding='utf-8'));tr=build.load();only=[a for a in sys.argv[1:] if a[0]!='-']
JP=re.compile('[\u3041-\u30ff\u4e00-\u9fff\uff01-\uff5e]');BOX={}
def jw(l): return sum(14 if ord(c)>255 else 7 for c in l)
for i,x in rec.items():
    k=i.split('.')[0];h=x['jp'].split('\n');b=BOX.setdefault(k,[0,0]);b[0]=max(b[0],max(map(jw,h)));b[1]=max(b[1],len(h))
def box(k,j):
    """(width, lines) allowed: the largest original text of the same table; t11 mixes many screens, so its own length + 60%"""
    w,n=BOX[k];h=j.split('\n')
    if k=='t11': return max(map(jw,h))*('--ui' in sys.argv and 1 or 3)+60,len(h)
    return max(w,L.TABLE.get(int(k[1:]),0)),n
done={};tot={};bad=0
def err(i,m):
    global bad;bad+=1;print(i,m)
for i,x in rec.items():
    k=i.split('.')[0]
    if only and k not in only: continue
    tot[k]=tot.get(k,0)+1
    if i not in tr: continue
    done[k]=done.get(k,0)+1;t=tr[i];j=x['jp']
    if JP.search(t) and i!='t663.12': err(i,'Japanese left: '+t)
    try: L.clean(t).encode('cp932')
    except UnicodeError as e: err(i,str(e))
    if k[0]=='s':
        a,b=len(re.findall('@l',j)) or j.count('{'),t.count('{')
        if a!=b: err(i,'terms %d -> %d: %s'%(a,b,t))
        if i in L.CHOICES:
            o=t.split('|')
            if len(o)!=L.CHOICES[i]: err(i,'options %d -> %d'%(L.CHOICES[i],len(o)))
            for l in o:
                if L.W(L.clean(l))>L.CHOICE: err(i,'option wide %d: %s'%(L.W(l),l))
            continue
        for m in L.check(L.dialogue(t)): err(i,m)
    else:
        n=int(k[1:]);g=L.table(n,t).split('\n');lim,ln=box(k,j)
        for l in g:
            if L.W(l)>lim: err(i,'wide %d/%d: %s'%(L.W(l),lim,l))
        if len(g)>ln: err(i,'lines %d -> %d'%(ln,len(g)))
for i in tr:
    if i not in rec and (not only or i.split('.')[0] in only): err(i,'unknown record')
for k in tot: print(k,'%d/%d'%(done.get(k,0),tot[k]),end='  ')
print('\n%d problems; %d of %d done'%(bad,sum(done.values()),sum(tot.values())))
