"""Text layout: turns a translation (plain English, | = forced line break, // = new page, {..} = glossary term) into game text.
Everything is measured with the real glyph widths (tools/font.py)."""
import re,font,json,os
CHOICES=json.load(open(os.path.join(font.R,'work/source/choices.json')))   # tools/choices.py
CHOICE=300       # widest option allowed
W=font.width
BOX=356          # dialogue line in pixels: text starts at x=90, the page marker needs the last pixels before x=460
BYTES=62         # the game copies a line into a 64-byte buffer
SUB={'•':'*','’':"'",'‘':"'",'“':'"','”':'"','…':'...','—':'--','–':'-','é':'e','ō':'o','ū':'u','\u3000':' '}
def clean(s):
    for a,b in SUB.items(): s=s.replace(a,b)
    return s
def plain(s): return s.replace('{','').replace('}','')
def words(s):
    """words; a {term} and what is glued to it stays in one piece"""
    return re.findall(r'(?:\{[^}]*\}|[^\s{}])+',s)
def wrap(s,px,nbytes=BYTES):
    out=[]
    for part in s.split('|'):
        line=''
        for w in words(part):
            t=(line+' '+w) if line else w
            if line and (W(plain(t))>px or len(plain(t))>nbytes): out.append(line);line=w
            else: line=t
        out.append(line)
    return out
def balance(s,px,lines):
    """fewest lines, then the narrowest width that keeps that number: avoids one-word last lines"""
    a=wrap(s,px);n=len(a)
    if n<2 or '|' in s: return a
    lo,hi=px//2,px
    while hi-lo>4:
        m=(lo+hi)//2
        if len(wrap(s,m))<=n: hi=m
        else: lo=m
    return wrap(s,hi) if n<=lines else a
def tag(s):
    """{term} -> link codes.  The game copies the character behind the end code @@ without looking at it, so a line break there is
    lost and both lines run together (past the 64-byte line buffer); a space in between keeps the break."""
    return re.sub(r'\{(?:(...):)?([^}]*)\}',lambda m:'@l%s%s@@'%(m[1] or 'BLU',m[2]),s).replace('@@\n','@@ \n')
def dialogue(s,px=BOX):
    """-> game text with /p and /e, two lines per page"""
    pages=[]
    for pg in clean(s).split('//'):
        l=balance(pg.strip(),px,2)
        if len(l)>2:                        # more than one page: break at a sentence end when possible
            l=[]
            for q in split_pages(pg.strip(),px): pages.append('\n'.join(q))
            continue
        pages.append('\n'.join(l))
    return tag('/p\n'.join(pages))+'/e'
def record(i,t):
    """game text of a script record; the options of a choice window stay exactly as written"""
    return clean(t).replace('|','\n') if i in CHOICES else dialogue(t)
def split_pages(s,px):
    sent=re.findall(r'.+?(?:[.!?]+["\')]*(?=\s|$)|$)\s*',s);out=[];cur=''
    for t in sent:
        if cur and len(wrap((cur+t).strip(),px))>2: out.append(cur.strip());cur=t
        else: cur+=t
    if cur.strip(): out.append(cur.strip())
    r=[]
    for t in out:
        l=balance(t,px,2)
        if len(l)<=2: r.append(l)
        else:
            l=wrap(t,px);r+=[l[i:i+2] for i in range(0,len(l),2)]
    return r
def check(game,px=BOX):
    e=['line break behind a link: '+game] if '@@\n' in game else []
    for pg in game.replace('/e','').split('/p\n'):
        for l in pg.split('\n'):
            p=re.sub(r'@l...|@@','',l)
            if W(p)>px: e.append('wide %d: %s'%(W(p),p))
            if len(l.encode('cp932'))>120 or len(p.encode('cp932'))>BYTES: e.append('bytes: '+p)
            if l.count('@l')>4: e.append('terms: '+p)
            if '/' in p: e.append('slash: '+p)
        if pg.count('\n')>1: e.append('lines: '+pg)
    return e

def tidy(s,px):
    """wrap for running text; a last line of one or two words pulls the paragraph narrower"""
    a=wrap(s,px,63)
    if len(a)>1 and W(a[-1])<px*.25:                    # the 63-byte line limit is often reached before px, so go down to half the width
        for q in range(px-6,px//2,-6):
            b=wrap(s,q,63)
            if len(b)>len(a): break
            if W(b[-1])>=px*.25: return b
    return a
TABLE={11:0,12:310,14:240,16:250,18:240,20:240,22:240,661:430,662:430,663:430}   # wrap width of table text; 0 = never wrap
def table(t,s):
    """663 (glossary, 1DFC0) keeps its lines in 32 slots of 64 bytes.  table text: | = line break; long lines are wrapped for the tables listed above"""
    s=clean(s);w=TABLE.get(t,0)
    if not w: return s.replace('|','\n')
    if t==12: return '\n'.join(balance(s,w,2))
    return '\n'.join(x for p in s.split('|') for x in (tidy(p,w) if p.strip() else ['']))
