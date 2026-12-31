"""PSMF movies: audio extraction and frame sheets.   python tools/pmf.py  -> work/movies/<n>.wav, work/movies/sheet_<n>.png, work/movies/info.json"""
import json,os,struct,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));M=os.path.join(R,'work/source/disc/PSP_GAME/USRDIR/movie/');O=os.path.join(R,'work/movies/')
def audio(d):
    """ATRAC3plus frames of the first private stream -> OMA file bytes"""
    p=struct.unpack_from('>I',d,8)[0];raw=bytearray()
    while p+4<=len(d):
        if d[p:p+3]!=b'\0\0\1': p+=1;continue
        c=d[p+3]
        if c==0xba: p+=14+(d[p+13]&7);continue
        if c==0xb9: break
        n=struct.unpack_from('>H',d,p+4)[0]
        if c==0xbd: h=9+d[p+8];raw+=d[p+h+4:p+6+n]
        p+=6+n
    k=raw.find(b'\x0f\xd0');out=bytearray();par=None
    while 0<=k<len(raw)-8:
        if raw[k:k+2]!=b'\x0f\xd0': k=raw.find(b'\x0f\xd0',k+1);continue
        par=struct.unpack_from('>H',raw,k+2)[0];n=(par&0x3ff)*8+8;out+=raw[k+8:k+8+n];k+=8+n
    if par is None: return b''
    h=bytearray(96);h[0:8]=b'EA3\x01\x00\x60\xff\xff';h[32]=1;h[33:36]=struct.pack('>I',par)[1:];return bytes(h+out)
def one(f):
    n=f[3:6];d=open(M+f,'rb').read();a=audio(d);w=O+n+'.wav'
    if a: open(O+n+'.oma','wb').write(a);subprocess.run(['ffmpeg','-v','error','-y','-i',O+n+'.oma','-ac','1','-ar','16000',w]);os.remove(O+n+'.oma')
    import cv2
    from PIL import Image,ImageDraw
    v=cv2.VideoCapture(M+f);fr=[]
    while 1:
        ok,i=v.read()
        if not ok: break
        fr.append(cv2.resize(i,(240,136),interpolation=cv2.INTER_AREA))
    s=max(10,len(fr)//60 if n!='000' and n!='037' else 45);k=list(range(0,len(fr),s));sh=Image.new('RGB',(6*242,138*-(-len(k)//6)))
    for j,q in enumerate(k): i=Image.fromarray(fr[q][:,:,::-1]);ImageDraw.Draw(i).text((2,2),'%.1f'%(q/29.97),fill=(255,255,0));sh.paste(i,(j%6*242,j//6*138))
    sh.save(O+'sheet_%s.png'%n);return n,len(fr),round(len(fr)/29.97,2),os.path.getsize(w) if os.path.exists(w) else 0
if __name__=='__main__':
    os.makedirs(O,exist_ok=True)
    with ThreadPoolExecutor(6) as x: r=list(x.map(one,sorted(os.listdir(M))))
    json.dump(r,open(O+'info.json','w'));print(' '.join('%s:%.1fs/%.1fs'%(n,t,(b-44)/32000) for n,_,t,b in r))
