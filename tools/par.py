"""Several emulators at once (each its own memory stick, muted).
python tools/par.py [--iso ISO] [--state NAME] "steps..." "steps..." ...   job k -> sheet work/ui/shots/p<k>.png ; --title makes state 'title' (title menu open)"""
import os,subprocess,sys,time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PY=sys.executable
def job(k,steps,iso,state,sheet=None,inst=None):
    e=dict(os.environ,KL_EMU='headless_%d'%(inst or k+1),KL_FRESH=os.environ.get('KL_FRESH','1'))
    if e['KL_FRESH']=='0': e.pop('KL_FRESH')
    if state: steps='w.5 load:%s w.6 '%state+steps
    out=open(os.path.join(R,'work/cache/par%d.log'%k),'w')
    return subprocess.Popen('"%s" tools/play.py --boot "%s" %s sheet:%s & "%s" tools/emu.py stop'%(PY,iso,steps,sheet or 'p%d'%k,PY),shell=True,cwd=R,env=e,stdout=out,stderr=out)
if __name__=='__main__':
    a=sys.argv[1:];iso='work/output/test.iso';state=None
    while a and a[0].startswith('--'):
        if a[0]=='--iso': iso=a[1];a=a[2:]
        elif a[0]=='--state': state=a[1];a=a[2:]
        elif a[0]=='--title': job(0,'w3.5 start w1 settle start w1.2 start w1.2 s:title save:title',iso,None,'title',9).wait();state='title';a=a[1:];print(open(R+'/work/cache/par0.log').read())
    J=[job(k+1,s,iso,state) for k,s in enumerate(a)]
    for k,j in enumerate(J): j.wait();t=open(R+'/work/cache/par%d.log'%(k+1)).read();print(k+1,j.returncode,t.strip().splitlines()[-1] if t.strip() else '')
