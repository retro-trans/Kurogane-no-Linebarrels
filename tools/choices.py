"""Finds the choice windows (script byte C7, 47 <int>, 42 <number of options>, 4F <string>) and writes work/source/choices.json {record id: options}.
Options are separated by line breaks and must never be re-wrapped.  python tools/choices.py"""
import sys,json,struct;sys.path.insert(0,'tools');sys.stdout.reconfigure(encoding='utf8')
import arc,script as S
d,e=arc.read('work/source/disc/PSP_GAME/USRDIR/DATA0');rec=json.load(open('work/source/records.json',encoding='utf8'))
by={(c,k,v):i for i,x in rec.items() if i[0]=='s' for c,k,v in x['where']}
o={}
for c in S.CONT:
    s,of,f=e[c];C=d[of:of+s]
    for k,(s2,o2,f2) in enumerate(S.container(C)):
        F=C[o2:o2+s2]
        if len(F)<0x104: continue
        b,refs,pool=S.parse(F)
        for p,v in refs:
            if b[p-10]==0x47 and b[p-15]==0xc7 and b[p-5]==0x42:
                i=by.get((c,k,v)); n=struct.unpack_from('<i',b,p-4)[0]; o[i]=n
for i,n in o.items(): print(i,n,ascii(rec[i]['jp'].count('\n')+1),rec[i]['jp'].replace('\n','|'), [len(l) for l in rec[i]['jp'].split('\n')])
json.dump(o,open('work/source/choices.json','w'))
