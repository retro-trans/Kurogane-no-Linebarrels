"""Extract every text of the game.  python tools/extract.py
work/source/jp/s<container>.txt   event scripts, one record per distinct string:   id<TAB>speaker<TAB>text
work/source/jp/t<table>.txt       string tables:                                    id<TAB><TAB>text
In these files "|" = line break, "//" = new page, {..} = glossary term (coloured, @lBLU..@@).  Identical script strings share the first ID.
work/source/records.json          {id: {jp, where:[[container,sub,offset]], sp}}"""
import json,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import script as S,tables as T,arc
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D0=os.path.join(R,'work/source/disc/PSP_GAME/USRDIR/DATA0')
def show(s): return re.sub(r'@l(...)(.*?)@@',lambda m:('{%s}' if m[1]=='BLU' else '{'+m[1]+':%s}')%m[2],s).replace('/e','').replace('/p\n','//').replace('/p','//').replace('\n','|')
def main():
    d,e=arc.read(D0);get=lambda i:d[e[i][1]:e[i][1]+e[i][0]]
    rec={};first={};o=os.path.join(R,'work/source/jp');os.makedirs(o,exist_ok=True)
    order=S.CONT[1:]+[211]
    for c in order:
        b=get(c);L=[];k0=0
        for k,(s,p,f) in enumerate(S.container(b)):
            body,refs,_=S.parse(b[p:p+s]);head=False;seen=set()
            for at,v in refs:
                t=S.text(body,v).decode('cp932');sp=S.speaker(body,at)
                if t in first:
                    r=rec[first[t]];w=[c,k,v]
                    if w not in r['where']: r['where'].append(w)
                    if v in seen: continue
                    seen.add(v)
                    if not head: L.append('#%d'%k);head=True
                    L.append('=%s'%first[t]);continue
                seen.add(v);k0+=1;i='s%d.%d'%(c,k0);first[t]=i;rec[i]=dict(jp=t,sp=sp,where=[[c,k,v]])
                if not head: L.append('#%d'%k);head=True
                L.append('%s\t%s\t%s'%(k0,sp,show(t)))
        open(o+'/s%d.txt'%c,'w',encoding='utf-8',newline='\n').write('\n'.join(L)+'\n')
    for c in T.IDS:
        L=[];ft={}
        for k,s in enumerate(T.read(get(c))):
            t=s.rstrip(b'\0').decode('cp932')
            if t in ft: rec[ft[t]]['where'].append([c,k]);continue
            i='t%d.%d'%(c,k);ft[t]=i;rec[i]=dict(jp=t,where=[[c,k]]);L.append('%d\t\t%s'%(k,show(t)))
        open(o+'/t%d.txt'%c,'w',encoding='utf-8',newline='\n').write('\n'.join(L)+'\n')
    json.dump(rec,open(os.path.join(R,'work/source/records.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    return rec
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');r=main();print(len(r),'records',sum(len(x['jp']) for x in r.values()),'characters')
