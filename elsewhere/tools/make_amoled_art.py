"""Draws the pictures, fonts and icons of the AMOLED look, for round screens 360 to 466 pixels wide.
It is the drawing of make_color_art.py with smooth shades instead of dots, enlarged to fill each screen.
Run: python3 tools/make_amoled_art.py (needs Pillow)
Positions here must match source-amoled/MountainView.mc."""
import json, math, os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
import make_color_art as art
SIZES=(360,390,416,454,466)
R=art.R.replace("resources-color","resources-amoled")
MARGIN=10                                               # drawn beyond the 260 grid, so that the rim of the screen is filled
H=art.H; warm=lambda c:c[0]-c[2]>40
DIM=(1,.88,.72)                                         # white parts by day, dusk and night: this screen glows in the dark

def mix(x,y,stops,t):
    t=max(0,min(.9999,t))*(len(stops)-1); k=int(t); return tuple(round(a+(b-a)*(t-k)) for a,b in zip(H(stops[k]),H(stops[k+1])))
gray=lambda c:(round(art.lum(c)),)*3
LIT={}; EXTRA=dict(art.EXTRA)
def glow(p,x,y,color,k):
    if k<=0: return
    c=LIT[x,y]=tuple(round(a+(b-a)*k) for a,b in zip(gray(p[x,y]),H(color))); p[x,y]=c
def calm(im,name,mode):
    """Turns everything gray except the fire, its light and the hammock."""
    p=art.Pixels(im)
    for y in art.span():
        for x in art.span():
            c=p[x,y]; sky=y<art.bandtop(x)
            if name=="forest" and sky and (c==LIT.get((x,y)) or abs(x-130)<20 and 90<y<150 and c in art.WARM[:4] or mode==2 and c==H("FFAA55") and abs(x-130)<75): continue
            if name=="bog" and 99<x<162 and 100<y<124 and (c in art.WARM[:4] or mode!=1 and c in art.WARM[4:]): continue
            p[x,y]=gray(c) if sky else tuple(round(v*DIM[mode]) for v in gray(c))
    LIT.clear(); return im
def smooth():
    art.mix,art.glow,art.calm,art.EDGE,art.STEPS=mix,glow,calm,MARGIN,lambda v:v

def enlarge(im,size,k=8):
    """Every pixel becomes an even square; where its edge falls inside a screen pixel, that pixel is blended."""
    return im.resize((im.width*k,im.height*k),0).resize(size,Image.BOX)
def dial(im,n): return enlarge(im.crop((MARGIN,MARGIN,MARGIN+260,MARGIN+260)),(n,n))
def box(b,n):
    """Screen pixels touched by a box x, y, w, h of the 260 grid: left, top, right, bottom"""
    return (b[0]*n//260,b[1]*n//260,-(-(b[0]+b[2])*n//260),-(-(b[1]+b[3])*n//260))

def frames(job):
    """The dial at every moment, on the 260 grid, and which pixels stand in front of the sky."""
    smooth(); name,mode=job
    moments=range(18) if name=="bog" else range(6)
    a,b=(art.scene(name,mode,flat=(v,)*3) for v in(0,255))
    mask=Image.new('L',a.size); m,a,b=map(art.Pixels,(mask,a,b))
    for y in range(-MARGIN,art.FRONT_TOP+art.FRONT_HEIGHT):
        for x in art.span():
            if a[x,y]==b[x,y] and art.inside(x,y): assert y>=art.FRONT_TOP; m[x,y]=255
    return [art.scene(name,mode,f) for f in moments],mask

def shades(pictures):
    """Rounds the colors so that these pictures share at most 240 of them."""
    count={}
    for im in pictures:
        for n,c in im.getcolors(1<<24): count[c]=count.get(c,0)+n
    hot=[c for c in count if warm(c)]
    row=Image.new('RGB',(max(1,len(hot)),1)); row.putdata(hot or [(0,0,0)]); q=row.quantize(110,Image.MEDIANCUT,dither=0).convert('RGB')
    to=dict(zip(hot,q.getdata())); to.update({c:c for c in hot if c in art.WARM}); to.update({c:(min(255,round(art.lum(c)/2)*2),)*3 for c in count if c not in to})
    out=[]
    for im in pictures: new=Image.new('RGB',im.size); new.putdata([to[c] for c in im.getdata()]); out.append(new)
    return out

def screen(job):
    """Saves all pictures of one scenery and light, for one screen size. Returns their lines for drawables.xml."""
    n,name,mode,(moments,mask)=job; label=("Day","Dusk","Night")[mode]
    full=shades([dial(im,n) for im in moments]); base=full[0]; out={f"{name.title()}{mode}":base}
    y0,y1=art.FRONT_TOP*n//260,-(-(art.FRONT_TOP+art.FRONT_HEIGHT)*n//260)
    fore=base.convert('RGBA'); fore.putalpha(dial(mask,n).point(lambda v:255*(v>127)))
    fore=Image.composite(fore,Image.new('RGBA',(n,n)),fore.getchannel('A')); out[f"{name.title()}Front{mode}"]=fore.crop((0,y0,n,y1))
    for part,b,order,at in art.MOVING[name]:
        l,t,r,d=box(b,n); strip=Image.new('RGB',(r-l,(d-t)*len(order)))
        if name=="forest" or part=="hammock":
            for k,f in enumerate(order): strip.paste(full[f].crop((l,t,r,d)),(0,k*(d-t)))
        else:
            for k in order: strip.paste(full[k].crop((l,t,r,d)),(0,k*(d-t)))
        out[part.title().replace("_","")+str(mode)]=strip
    for f,im in enumerate(full):                        # what the watch puts together must equal the drawing
        check=base.copy()
        for part,b,_,at in art.MOVING[name]:
            l,t,r,d=box(b,n); check.paste(out[part.title().replace("_","")+str(mode)].crop((0,at(f)*(d-t),r-l,(at(f)+1)*(d-t))),(l,t))
        assert check.tobytes()==im.tobytes(),(n,name,mode,f,"moves outside its box")
    if mode==0:                                         # what stays lit on the always-on screen: only the fire or the hammock
        part,b=art.MOVING[name][0][:2]; still=moments[0].copy(); p=art.Pixels(still)
        for y in art.span():
            for x in art.span():
                if not warm(p[x,y]): p[x,y]=(0,0,0)
        out[f"{name.title()}Still"]=shades([dial(still,n).crop(box(b,n))])[0]
    return save(f"{R}-{n}",out)

def save(folder,pictures):
    os.makedirs(f"{folder}/drawables",exist_ok=True); lines=[]
    for ident,im in pictures.items():
        name=ident.lower(); im.save(f"{folder}/drawables/{name}.png",optimize=True); clear=im.mode=='RGBA'
        used=sorted({c[:3] for _,c in im.getcolors(1<<24) if not clear or c[3]}); assert len(used)<=240,(ident,len(used))
        lines.append(f'        <bitmap id="{ident}" filename="{name}.png" dithering="none">\n            <palette disableTransparency="{"false" if clear else "true"}">'
            +"".join("<color>%02X%02X%02X</color>"%c for c in used)+"</palette>\n        </bitmap>\n")
    return lines
def listing(folder,lines):
    open(f"{folder}/drawables/drawables.xml","w").write("<resources>\n    <drawables>\n"+"".join(lines)+"    </drawables>\n</resources>\n")

def fonts(n):
    smooth(); art.R=f"{R}-{n}"; os.makedirs(f"{art.R}/fonts",exist_ok=True); s=lambda v:round(v*n/260)
    big=lambda im:enlarge(im,(s(im.width),s(im.height)))
    art.EXTRA={c:big(im) for c,im in EXTRA.items()}; art.EXTRA['%']=art.percent(s(13),s(15))
    art.font("time",{c:art.glyph(c,s(28),s(36),s(7)) for c in "0123456789:"},s(36),s(5),512,256)
    art.font("medium",{c:art.glyph(c,s(10),s(15),s(3)) for c in "0123456789:%.-' ABCDEFGHIJLMNOPRSTUVWY"},s(15),s(2),512,256)
    art.font("icons",{c:big(im) for c,im in art.ICONS.items()},s(14),0,512,256)
    art.list_fonts()

def save_all():
    scenes=[(name,mode) for name in("bog","forest") for mode in range(3)]
    with ProcessPoolExecutor(6) as pool:
        drawn=dict(zip(scenes,pool.map(frames,scenes))); jobs=[(n,*q,drawn[q]) for n in SIZES for q in scenes]
        done=list(zip(jobs,pool.map(screen,jobs)))
    with ProcessPoolExecutor(5) as pool: list(pool.map(fonts,SIZES))
    for n in SIZES: listing(f"{R}-{n}",[v for job,lines in done if job[0]==n for v in lines])
    icon=lambda q,b:shades([enlarge(drawn[q][0][0].crop([v+MARGIN for v in b]),(60,60))])[0]
    listing(R,save(R,{"LauncherIcon":icon(("bog",0),(90,82,170,162)),"ForestIcon":icon(("forest",2),(100,86,160,146))}))
    os.makedirs(f"{R}/data",exist_ok=True); art.EDGE=0
    open(f"{R}/data/flakes.json","w").write(json.dumps(art.flakes()))
    open(f"{R}/data/data.xml","w").write('<resources>\n    <jsonData id="Flakes" filename="flakes.json"/>\n</resources>\n')

if __name__=="__main__": save_all()
