"""Copies of the translation without Japanese script text, for version control.
python tools/strip_jp.py             work/translation/en/*.txt -> work/translation/en/json/<name>.en.json {record: English}; a row that still holds Japanese stops the run
python tools/strip_jp.py --restore   the other way round, for a new clone; existing .txt files are kept unless --force is given
The Japanese source text lives only in work/source/, made from your own disc by tools/extract.py."""
import json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent;T=R/'work/translation/en';O=T/'json';JA=re.compile('[\u3041-\u3096\u30a1-\u30fa\u4e00-\u9fff]')
def strip():
    O.mkdir(exist_ok=True);n=0;bad=[]
    for p in sorted(T.glob('*.txt')):
        d=dict(l.split('|',1) for l in p.read_text('utf-8').splitlines() if '|' in l and l[0]!='#');n+=len(d);bad+=['%s.%s'%(p.stem,k) for k,v in d.items() if JA.search(v)]
        (O/(p.stem+'.en.json')).write_text(json.dumps(d,ensure_ascii=False,indent=0),'utf-8',newline='\n')
    print(n,'rows written,',len(bad),'with Japanese',bad[:10]);return bool(bad)
def restore(force):
    n=k=0
    for p in sorted(O.glob('*.en.json')):
        t=T/(p.name[:-8]+'.txt')
        if t.exists() and not force: k+=1;continue
        t.write_text(''.join('%s|%s\n'%x for x in json.loads(p.read_text('utf-8')).items()),'utf-8',newline='\n');n+=1
    print(n,'files restored,',k,'existing files kept')
if __name__=='__main__': sys.exit(restore('--force' in sys.argv) if '--restore' in sys.argv else strip())
