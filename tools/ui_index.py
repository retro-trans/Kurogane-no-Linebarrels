"""Lists the redrawn picture labels with their coordinates:  python tools/ui_index.py
work/ui/labels.json {id, archive entry, text, x, y, width, height, program offsets of the sprite rectangle} and work/ui/labelled/sheet_<entry>.png (new sheet, every label framed and numbered as in labels.json).
Runs tools/images.py with logging, so the pictures are rebuilt too."""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import images as M
from PIL import Image,ImageDraw
OUT=os.path.join(M.R,'work/ui/labelled');os.makedirs(OUT,exist_ok=True);L=[];cur={}
_label,_put,_save,_tile=M.label,M.Sheet.put,M.Sheet.save,M.tile
def label(t,*a,**k): im=_label(t,*a,**k);im.info['text']=t;return im
def put(s,im,x,y): cur.setdefault(s.i,[]).append((im.info.get('text',''),x,y,im.width,im.height));return _put(s,im,x,y)
def tile(s,x,y,t,icon): cur.setdefault(s.i,[]).append((t,x,y+76,170,20));return _tile(s,x,y,t,icon)
def save(s):
    _save(s);im=Image.open(M.R+'/work/cache/img/new_%d.png'%s.i).convert('RGB');z=3 if im.width<=512 else 2;im=im.resize((im.width*z,im.height*z),0);d=ImageDraw.Draw(im)
    for k,(t,x,y,w,h) in enumerate(cur.get(s.i,[])):
        off=['0x%x'%o for o,q in M.RECT.items() if q==[x,y,w,h]];L.append(dict(id='%d#%d'%(s.i,k),entry=s.i,text=t,x=x,y=y,width=w,height=h,rect=off));d.rectangle((x*z,y*z,(x+w)*z-1,(y+h)*z-1),outline=(255,0,0));b=d.textbbox((x*z+2,y*z+1),str(k));d.rectangle(b,fill=(0,0,0));d.text((x*z+2,y*z+1),str(k),fill=(255,255,0))
    if s.i<270 or s.i>317 or s.i==270: im.save(OUT+'/sheet_%d.png'%s.i)
M.label,M.Sheet.put,M.Sheet.save,M.tile=label,put,save,tile
for f in (M.s598,M.s607,M.s49,M.s595,M.s596,M.s597,M.s208,M.names,M.tiles,M.misc,M.blurb): f()
json.dump(L,open(os.path.join(M.R,'work/ui/labels.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=0);json.dump({str(k):v for k,v in M.RECT.items()},open(M.R+'/work/cache/rects.json','w'))
print(len(L),'labels on',len({l['entry'] for l in L}),'pictures')
