"""Bilingual review sheets (local only, contain the source text): work/cache/rev/<name>.txt  one record per line: id speaker> JP <TAB> EN
python tools/bilingual.py"""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build
R=build.R
rec=json.load(open(R+'/work/source/records.json',encoding='utf-8'));tr=build.load();o={}
NM=[l.rstrip('\n').split('|',1)[1] for l in open(R+'/work/translation/en/t23.txt',encoding='utf-8') if '|' in l]
for k,v in rec.items():
    f,i=k.split('.',1);o.setdefault(f,[]).append((float(i) if i.replace('.','').isdigit() else 0,i,v,tr.get(k,'<none>')))
for f,l in o.items():
    os.makedirs(R+'/work/cache/rev',exist_ok=True)
    with open(R+'/work/cache/rev/%s.txt'%f,'w',encoding='utf-8',newline='\n') as h:
        for _,i,v,t in l:
            h.write('%s%s %s\t%s\n'%(i,'<%s>'%v['sp'] if v.get('sp') is not None else '',v['jp'].replace('\n','').replace('\\n','').replace('/e','').replace('@@','}').replace('@lBLU','{'),t.replace('//','/')))
