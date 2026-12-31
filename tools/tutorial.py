"""English versions of the five tutorial pictures (DATA0 203-207): Japanese is removed from the panels, the turn list, menus and prompts and redrawn.
python tools/tutorial.py  -> work/cache/images/203.gim ... ; previews work/cache/img/new_203.png"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2
from PIL import Image,ImageFilter
import gim
from images import label,PX,RC,RS,OUT,R,SRC
class Pic:
    def __init__(s,i): s.i=i;s.g=gim.Gim(SRC[i]);f=s.g.image().convert('RGB');s.im=f
    def put(s,l,x,y,clip=None):
        a=s.im.convert('RGBA');o=Image.new('RGBA',a.size,(0,0,0,0));o.paste(l,(x,y))
        if clip: m=Image.new('L',a.size,0);m.paste(255,clip);o.putalpha(Image.composite(o.getchannel('A'),Image.new('L',a.size,0),m))
        a.alpha_composite(o);s.im=a.convert('RGB')
    def inpaint(s,x0,y0,x1,y1,r=4,blur=1.2):
        a=np.asarray(s.im).copy();m=np.zeros(a.shape[:2],np.uint8);m[y0:y1,x0:x1]=255
        b=cv2.inpaint(a,m,r,cv2.INPAINT_TELEA);b2=cv2.GaussianBlur(b,(0,0),blur);b[y0:y1,x0:x1]=b2[y0:y1,x0:x1];s.im=Image.fromarray(b)
    def rows(s,x0,y0,x1,y1,sx0,sx1):
        """every row gets the median colour of the columns sx0..sx1"""
        a=np.asarray(s.im).copy();a[y0:y1,x0:x1]=np.median(a[y0:y1,sx0:sx1],1)[:,None];s.im=Image.fromarray(a)
    def bar(s,y,name,x=448,x1=478,h=11):
        """turn list bar: rows keep the bar colour (the saturated pixels)"""
        a=np.asarray(s.im).copy()
        for v in range(y,y+h):
            q=a[v,x:x1].astype(int);sat=q.max(1)-q.min(1);lim=min(110,np.sort(sat)[-4]*.8);k=q[sat>=lim]
            if k is not None: a[v,x:x1]=np.median(k,0)
        s.im=Image.fromarray(a);s.put(label(name,11,10,(255,255,255),[(1,(0,0,0))],font=PX,mono=True),x,y,(x,0,x1,y+h))
    def panel(s,x0,y0,x1,y1,lines,size=14,step=None):
        a=np.asarray(s.im).copy();c=a[y0:y1,x0:x1];m=(c.min(2)>105).astype(np.uint8)*255;m=cv2.dilate(m,np.ones((5,5)))
        c=cv2.inpaint(c,m,5,cv2.INPAINT_TELEA);c=cv2.GaussianBlur(c,(0,0),5)*.86;a[y0:y1,x0:x1]=c;s.im=Image.fromarray(a)
        step=step or (y1-y0-6)/len(lines)
        for k,t in enumerate(lines):
            l=label(t,20,size+(k==0),(255,255,255) if k else (255,235,130),[(1,(0,40,50))],font=RS);x=x0+(4 if k==0 else 16)
            assert x+l.width<=x1,(s.i,t,x+l.width,x1);s.put(l,x,round(y0+3+k*step+(step-20)/2))
    def save(s):
        """new 256-colour palette for the whole picture"""
        q=s.im.quantize(256,dither=Image.Dither.FLOYDSTEINBERG);p=np.array(q.getpalette()+[0]*768)[:768].reshape(256,3).astype(np.uint8)
        g=s.g;P=g.pal;assert P['fmt']==3 and P['w']*P['h']==256;b=np.full((256,4),255,np.uint8);b[:,:3]=p;g.d[P['off']:P['off']+1024]=b.tobytes()
        i=g.img;base=np.frombuffer(g.raw(),np.uint8).reshape(i['rows'],i['row']).copy();base[:i['h'],:i['w']]=np.asarray(q);raw=base.tobytes();raw=g.unswizzle(raw,True) if i['order'] else raw
        g.d[i['off']:i['off']+i['n']]=raw[:len(g.d[i['off']:i['off']+i['n']])];b=bytes(g.d);assert len(b)==len(SRC[s.i]);open(OUT+'%d.gim'%s.i,'wb').write(b);gim.Gim(b).image().convert('RGB').save(R+'/work/cache/img/new_%d.png'%s.i)
    def back(s): s.rows(341,252,433,266,338,341);l=label('X Button: Back',14,12,(255,255,255),[(1,(190,50,70))]);s.put(l,387-l.width//2,252)
    def unit(s,x,y,t,x1=286): s.inpaint(x,y,x1,y+11);l=label(t,11,10,(255,255,255),[(1,(0,0,0))],font=PX,mono=True);s.put(l,x1-l.width,y)
    def menu(s,rows):
        for y,t,c in rows: s.rows(10,y,72,y+16,72,76);s.put(label(t,16,13,(c,c,c),[],font=RS),13,y)
    def head(s,t,w): s.inpaint(4,2,w,17,3,2);s.put(label(t,14,13,(255,255,255),[(1,(0,0,0))],font=RS),4,4)
L,P,I,D,A,H,K,V='Linebarrel','Painkiller','Idaten','Deceive','Armas','Hind-Kind','Kagutsuchi','Vardant'
def turn(s,names,first=L):
    s.bar(3,first,419,478)
    for k,n in enumerate(names):
        if n: s.bar(19+16*k,n)
def main():
    s=Pic(203);turn(s,[P,I,D,A,A,A,A,A,H,K,V]);s.bar(195,L,448,476,6);s.bar(259,A,448,476);s.unit(236,117,L)
    s.menu([(98,'Item',90),(111,'Stats',255),(132,'Wait',255)])
    for x0,x1,t in ((30,98,'Grid On/Off'),(116,173,'Camera'),(191,249,'View Map')): s.inpaint(x0,256,x1,270);s.put(label(t,14,12,(255,255,255),[(1,(0,0,0))]),x0,256)
    s.panel(5,5,389,97,['Turn Order','The unit at the top can act right now.','Turns come around from top to bottom.','You control the units with blue bars.','Bars of any other color are run by the CPU.'])
    s.panel(45,160,365,241,['Active Time','The actions a unit takes can change','the turn order.','Always keep an eye on the list!']);s.back();s.save()
    s=Pic(204);turn(s,[P,I,D,A,A,A,A,A,H,K,V]);s.bar(259,A,448,478);s.bar(195,L,448,478,6);s.unit(236,117,L);s.head('Choose where to move.',178)
    s.panel(5,152,369,243,['Moving Units','Choose the "Move" command to show how far','a unit can move (blue panels).','You can move anywhere within that range.','* Units cannot share the same space.']);s.back();s.save()
    s=Pic(205);turn(s,[P,D,K,I,H,A,A,A]);s.bar(259,A,448,478);s.unit(236,125,L)
    s.menu([(27,'Move',50),(48,'Attack',125),(90,'Item',50),(111,'Stats',125),(132,'Wait',125)])
    s.rows(86,60,245,77,250,290);s.put(label('Justice Blade',16,13,(255,255,255),[(1,(0,0,0))],font=RS),87,60);s.rows(86,81,203,97,86,88);s.put(label('Executor',16,13,(255,255,255),[(1,(0,0,0))],font=RS),87,81)
    s.inpaint(262,43,310,53,3);s.rows(262,53,310,57,250,260);l=label('EN Cost',14,12,(255,255,255),[(1,(0,0,0))]);s.put(l,308-l.width,42)
    s.panel(5,150,473,242,['Choosing Weapons','Choose "Attack" to list the weapons you can use.','Some weapons only reach adjacent units,','while others can hit distant enemies.','There are also weapons that hit several units at once.']);s.back();s.save()
    s=Pic(206);turn(s,[P,D,K,I,H,A,A,A,V,L,P]);s.bar(195,I,448,478,6);s.bar(259,A,448,478);s.unit(258,117,A);s.head('Choose a target.',190)
    s.panel(5,12,473,103,['Weapons (1)','Choosing a weapon shows where it can strike and the area it hits.','The weapon selected now works like this:','- Adjacent weapon (only reaches units next to yours)','- Area: 1 square (hits a single unit)']);s.back();s.save()
    s=Pic(207);turn(s,[P,D,K,I,H,A,A,A,V,L,P,I,D,H,K]);s.bar(259,A,448,478);s.head('Choose a target.',190)
    s.panel(6,12,385,72,['Weapons (2)','Ranged weapons can attack distant units.','The range differs from weapon to weapon.'])
    s.panel(6,147,455,242,['Wide-Area Weapons','Some weapons hit a wide area.',"With these, you don't have to target an enemy unit",'when choosing where to attack.','Use the area well and you can hit several units at once.']);s.back();s.save()
if __name__=='__main__': main()
