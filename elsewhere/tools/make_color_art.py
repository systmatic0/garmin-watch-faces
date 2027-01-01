"""Draws the pictures, fonts and icons of the color look, 260 or 280 pixels wide, in the watch's 64 colors.
Everything is placed on a 260 grid; the larger dial shows EDGE more pixels of the same place on every side.
Mostly grays; only the fire and the hammock keep their color. Run: python3 tools/make_color_art.py (needs Pillow)
Positions here must match source-color/MountainView.mc."""
import json, math, os, random
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","resources-color")
C=130; EDGE=0
def span(): return range(-EDGE,260+EDGE)
def blank(): return Image.new('RGB',(260+2*EDGE,)*2)
class Pixels:
    """Pixels of a picture, by their place on the 260 grid."""
    def __init__(s,im): s.p=im.load()
    def __getitem__(s,q): return s.p[q[0]+EDGE,q[1]+EDGE]
    def __setitem__(s,q,c): s.p[q[0]+EDGE,q[1]+EDGE]=c
BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
H=lambda s: tuple(int(s[i:i+2],16) for i in (0,2,4))
def mix(x,y,stops,t):
    """dithered ramp between palette colours"""
    t=max(0,min(.9999,t))*(len(stops)-1); k=int(t); return H(stops[k+1] if (BAY[y%4][x%4]+.5)/16 < t-k else stops[k])
def glow(p,x,y,color,k):
    """light of strength k, 0 to 1, falling on a pixel"""
    if BAY[y%4][x%4]/16<k: p[x,y]=H(color)
def inside(x,y): return math.hypot(x-129.5,y-129.5)<130+EDGE
def bandtop(x): return 152-20*((x-C)/128)**2
def bandbot(x): return 201-28*((x-C)/128)**2

SKY={"bog":[["55AAFF","AAFFFF","FFFFFF","FFFFAA"],["000055","5555AA","FF5555","FFAA55","FFFFAA"],["000000","000000","000055","0055AA"]],
 "forest":[["55AAFF","AAAAFF","AAFFFF","FFFFFF"],["000055","5555AA","AA55AA","FFAAAA","FFAA55"],["000000","000000","000055","000055","5555AA"]]}
STARS=[(random.Random(5+i).randrange(10,250),random.Random(900+i).randrange(8,100)) for i in range(60)]
MORE_STARS=[(30,24),(52,10),(80,-3),(118,-6),(160,-2),(206,12),(238,34),(262,78),(-4,84),(4,60)]
def sky(im,name,mode,flat=None):
    """flat paints the sky one colour, to find out what is in front of it."""
    p=Pixels(im); hz=128
    if flat: im.paste(flat,(0,0)+im.size); return
    for y in span():
        for x in span(): p[x,y]=mix(x,y,SKY[name][mode],(y+EDGE)/(hz+EDGE))
    if mode==2:
        for i,(x,y) in enumerate(STARS+MORE_STARS*(EDGE>0)):
            if y<40 and 66<x<194: continue
            c=H("FFFFFF" if i%3 else "AAAAFF"); p[x,y]=c
            if i%6==0:
                for a,b in((1,0),(-1,0),(0,1),(0,-1)): p[x+a,y+b]=H("AAAAFF") if i%12 else c


def spruce(im,x,base,h,w,col,snow,warm=None,fire=None,thin=1.0):
    p=Pixels(im); tiers=max(4,h//11)
    for y in range(base-h,base+1):
        t=(y-(base-h))/h; tier=(t*tiers)%1; hw=w*(.06+.94*t)*(.5+.5*tier)
        for q in range(round(x-hw)-1,round(x+hw)+2):
            if q not in span() or y>=bandtop(q)+2: continue
            e=abs(q-x)
            if e>(hw+.5 if t>.09 else .5): continue
            on= e>=hw-(2.2*thin) and tier>.35 or (tier>.7 and (q*3+y*5)%7<3 and e>hw*.3)
            c=col[1] if (q-x)>hw*.15 and (q+y)%2 else col[0]
            if (on or t<.05) and snow:
                c=snow[1] if q>x else snow[0]
                if warm and math.hypot(q-fire[0],y-fire[1])<78 and (q-x)*(fire[0]-x)>0: c=warm
            p[q,y]=H(c)
def ridge(im,f,col,dcol=None):
    p=Pixels(im)
    for x in span():
        t=int(f(x))
        for y in range(t,160): p[x,y]=mix(x,y,col,(y-t)/34)

def forest(im,mode,fr):
    p=Pixels(im); fx,fy=130,142
    ridge(im,lambda x:92+7*math.sin(x/31+1)+3*math.sin(x/9)+abs(x%6-3)*.8,[["AAAAFF","AAFFFF","FFFFFF"],["5555AA","AA55AA","FFAAAA"],["0055AA","000055","000055"]][mode])
    far=[(("55AAAA","5555AA"),("FFFFFF","AAFFFF")),(("5555AA","555555"),("FFAAAA","AA55AA")),(("000055","000055"),("5555AA","0055AA"))][mode]
    for x,h in((14,64),(38,78),(62,62),(86,74),(108,58),(131,66),(154,56),(176,68),(200,54),(224,72),(248,58))+((-8,70),(270,66))*(EDGE>0): spruce(im,x,134,h,13,*far,thin=.7)
    gc=[["FFFFFF","FFFFFF","AAFFFF","AAAAFF"],["FFFFAA","FFAAAA","AAAAFF","5555AA"],["FFFFAA","AAAAFF","5555AA","0055AA"]][mode]
    for x in span():
        for y in range(int(132+2.5*math.sin(x/15)),160):
            p[x,y]=mix(x,y,gc,(math.hypot(x-fx,(y-fy)*2)-14)/105)
    near=[(("005500","00AA55"),("FFFFFF","AAFFFF")),(("000000","005555"),("FFAAAA","AAAAFF")),(("000000","000000"),("AAAAFF","5555AA"))][mode]
    warm=[None,"FFAA55","FFAA55"][mode]
    for x,b,h,w in((18,150,72,17),(50,148,100,20),(84,143,70,15),(178,143,54,15),(214,147,76,18),(243,146,58,16))+((-9,147,60,15),(269,145,70,16))*(EDGE>0): spruce(im,x,b,h,w,*near,warm=warm,fire=(fx,fy))
    d=ImageDraw.Draw(im)
    if mode: # firelight
        for y in range(fy-34,fy+10):
            for x in range(fx-40,fx+41):
                r=math.hypot(x-fx,(y-fy+8)*1.25)
                if y<bandtop(x): glow(p,x,y,"FFAA55" if y>132 else ("AA5500" if r<20 else "550000"),(1-r/36)*.8)
    tall=(30,33,28,32,27,31)[fr%6]
    for cols,s in((("FF5500"),1),(("FFAA00"),.68),(("FFFF55"),.38)):
        for cx,k,o in((0,1,0),(-7,.62,2),(7,.68,4)):
            hh=tall*s*k
            for v in range(int(hh)):
                t=v/hh; w=8.5*s**.7*(math.sin(math.pi*min(1,t*.72+.28))**.9)*(1-t*.45)*(1 if cx==0 else .72)
                lean=2.2*t*math.sin(fr*math.pi/3+t*4+o)
                for x in range(round(fx+cx+lean-w),round(fx+cx+lean+w)+1): p[x,fy-3-v]=H(cols)
    for l,c in(((fx-15,fy+2,fx+14,fy-4),"550000"),((fx-14,fy-4,fx+15,fy+2),"AA5500")): d.line([v+EDGE for v in l],fill=H(c),width=4)
    for i,(x,o) in enumerate(((-5,16),(6,22),(-12,8),(11,3),(2,27))):
        up=(o+5*fr)%30; q=(fx+x+(up//5+i)%2,fy-20-up); p[q]=H("FFAA00"); 


# Falling snow, drawn live by the watch: only the start positions are saved.
SNOW_SPAN=132
def flakes():
    r=random.Random(11); out=[]
    for _ in range(9000):
        x,y=r.randrange(5-EDGE,255+EDGE),r.randrange(SNOW_SPAN)
        if all((x-a)**2+min(abs(y-b),SNOW_SPAN-abs(y-b))**2>=150 for a,b in out): out.append((x,y))
    return [v for x,y in out for v in(x+EDGE,y)]

def bog(im,mode,fr):
    p=Pixels(im); d=ImageDraw.Draw(im)
    for top,base,cols,seed in((90,126,[["AAAAFF","FFFFFF"],["AA55AA","FFAA55"],["0055AA","000055"]][mode],5),(103,136,[["55AAAA","AAFFFF"],["5555AA","AA5555"],["005555","000055"]][mode],3)):
        for x in span():
            t=int(top+3.5*math.sin(x/19+seed)+abs((x+seed)%9-4)*1.8+((x*seed)%11%3))
            for y in range(t,base+6): p[x,y]=mix(x,y,cols,(y-t)/(base-t))
    mist=[("FFFFFF","FFFFFF"),("FFFFAA","FFAAAA"),("5555AA","55AAFF")][mode]
    for i,(y,l,r_) in enumerate(((112,6,84),(118,146,252),(123,44,132),(128,160,254))):
        for x in range(l,r_):
            for q in range(3):
                if (x+y+q*3)%11<9-q and x-l>q*3 and r_-x>q*3: p[x,y+q]=H(mist[q%2])
    moss=[["AA5500","AA5500","555500"],["AA5500","550000","550000"],["005555","000055","000000"]][mode]
    for x in span():
        t=int(134+2*math.sin(x/12)+(x*5%3)*.7)
        for y in range(t,160): p[x,y]=mix(x,y,moss,(y-t)/22)
        if mode<2: p[x,t]=H(["AAAA00","FFAA55"][mode])
    pool=[("55AAFF","FFFFFF"),("FF5555","FFFFAA"),("0055AA","AAAAFF")][mode]
    for a,b,c_,e in((8,137,72,147),(172,136,232,145),(196,146,238,151)):
        for y in range(b,e+1):
            for x in range(a,c_+1):
                u=(x-(a+c_)/2)/((c_-a)/2); w=(y-(b+e)/2)/((e-b)/2)
                if u*u+w*w<=1 and y<bandtop(x)+1:
                    s=(x+y*5+(fr if y%2 else -fr))%13<5 and y%3==1; p[x,y]=H(pool[s])
    trunk=["550000","000000","000000"][mode]; leaf=[("005500","55AA00"),("000000","AA5500"),("000000","005555")][mode]
    def pine(x,base,h,s=1.0,lean=0):
        at=lambda k:x+round(lean*k/h)
        for k in range(h): p[at(k),base-k]=H(trunk); 
        if s>1:
            for k in range(h): p[at(k)+1,base-k]=H(["AA5500","AA5500","005555"][mode] if k%3 else trunk)
        for k,w,side in((h+3,1.5,0),(h,4,0),(h-5,7,1),(h-10,9,-1),(h-16,7,1),(h-22,5,-1),(h-28,7,1)):
            if k<h*.42: continue
            c=at(k)+round(side*3*s); w=round(w*s)
            for q in range(-w,w+1):
                hgt=2 if abs(q)<w-1 else 1
                for z in range(-hgt+1,hgt): p[c+q,base-k+z]=H(leaf[0])
                if (q*3+k)%5<2 or q%3==0: p[c+q,base-k-hgt]=H(leaf[1])
    pine(30,140,58,1,4); pine(52,138,32,.7,-2); pine(204,137,28,.7); pine(228,141,40,.9,-3)
    if EDGE: pine(-1,138,44,.8,2); pine(256,137,50,.9,-2)
    for x in range(66,194):
        for y in range(round(134+5*((x-130)/64)**2),142): p[x,y]=mix(x,y,moss,(y-133)/14)
    if mode<2:
        for x in range(66,194): p[x,round(134+5*((x-130)/64)**2)]=H(["AAAA00","FFAA55"][mode])
    pine(97,136,52,1.15); pine(162,136,52,1.15)
    sw=1.6*math.sin(fr/18*2*math.pi)
    for x in range(100,162):
        u=(x-130.5)/31; u-=sw/31*(1-u*u); y=round(121-15*u*u-abs(sw)/3)
        th=8 if abs(u)<.5 else 6 if abs(u)<.62 else 4 if abs(u)<.74 else 1
        for k in range(th):
            c="FFFFFF" if th==1 and mode==2 else ["550000","000000","AAAAAA"][mode] if th==1 else ("FFAA00" if k==th-1 else ("AA0000" if k<2 else ("FFAA55" if x%7<2 else "FF5500")))
            if mode==2 and th>1: c={"FFAA00":"FFAA55","FF5500":"AA5500","AA0000":"550000","FFAA55":"FFAA55"}[c]
            p[x,y-k]=H(c)
    for i,(x,y) in enumerate(((86,143),(104,147),(120,142),(134,148),(148,143),(166,146),(112,151),(150,150))):
        for a,b in((-3,-1),(-2,0),(0,-3),(0,-2),(0,-1),(2,0),(3,-1)): p[x+a,y+b]=H([("FFAA55","FFFF55"),("FFAA55","FF5555"),("55AAAA","55AAAA")][mode][i%2])
    for x,y in ((92,146),(127,146),(158,149),(176,140)): # cranberries
        for a,b in ((0,0),(1,0),(0,1),(1,1)): p[x+a,y+b]=H(["FF0000","FF0055","AA0055"][mode])


def rows(r):
    m=Image.new('L',(len(r[0]),len(r)))
    for y,l in enumerate(r):
        for x,c in enumerate(l): m.putpixel((x,y),255 if c=='#' else 0)
    return m
def sign(w,boxes):
    m=Image.new('L',(w,15)); d=ImageDraw.Draw(m)
    for b in boxes: d.rectangle(b,fill=255)
    return m
STEPS=lambda v:(v+42)//85*85                            # 4 levels, as the watch does
def percent(w=13,h=15):
    m=Image.new('L',(13*8,15*8)); d=ImageDraw.Draw(m)
    d.line([20,112,84,8],fill=255,width=18); d.ellipse([0,4,42,50],outline=255,width=15); d.ellipse([61,70,103,116],outline=255,width=15)
    return m.resize((w,h),Image.BOX).point(STEPS)
EXTRA={}
# ---- stroke font: letters on a 0..4 x 0..6 grid, any size ----
G={'0':["1,0 3,0 4,1 4,5 3,6 1,6 0,5 0,1 1,0"],'1':["0.6,1.2 2,0 2,6"],'2':["0,1 1,0 3,0 4,1 4,2.2 0,6 4,6"],'3':["0,1 1,0 3,0 4,1 4,2 3,3 1.6,3","3,3 4,4 4,5 3,6 1,6 0,5"],
'4':["3,6 3,0 0,4 4,4"],'5':["4,0 0,0 0,2.6 3,2.6 4,3.6 4,5 3,6 1,6 0,5"],'6':["4,1 3,0 1,0 0,1 0,5 1,6 3,6 4,5 4,3.6 3,2.7 0,2.7"],'7':["0,0 4,0 1.5,6"],
'8':["1,0 3,0 4,1 4,2 3,3 1,3 0,2 0,1 1,0","1,3 0,4 0,5 1,6 3,6 4,5 4,4 3,3"],'9':["0,5 1,6 3,6 4,5 4,1 3,0 1,0 0,1 0,2.4 1,3.3 4,3.3"],
'A':["0,6 0,1 1,0 3,0 4,1 4,6","0,3.6 4,3.6"],'B':["0,0 3,0 4,1 4,2 3,3 0,3 0,0","0,3 3,3 4,4 4,5 3,6 0,6 0,3"],'C':["4,1 3,0 1,0 0,1 0,5 1,6 3,6 4,5"],'D':["0,0 2.6,0 4,1.4 4,4.6 2.6,6 0,6 0,0"],
'E':["4,0 0,0 0,6 4,6","0,3 3,3"],'F':["4,0 0,0 0,6","0,3 3,3"],'G':["4,1 3,0 1,0 0,1 0,5 1,6 3,6 4,5 4,3.4 2.4,3.4"],'H':["0,0 0,6","4,0 4,6","0,3 4,3"],'I':["2,0 2,6"],'J':["4,0 4,5 3,6 1,6 0,5"],
'L':["0,0 0,6 4,6"],'M':["0,6 0,0 2.2,3.2 4.4,0 4.4,6"],'N':["0,6 0,0 4,6 4,0"],'O':["1,0 3,0 4,1 4,5 3,6 1,6 0,5 0,1 1,0"],'P':["0,6 0,0 3,0 4,1 4,2.4 3,3.4 0,3.4"],'R':["0,6 0,0 3,0 4,1 4,2.2 3,3.2 0,3.2","2,3.2 4,6"],
'S':["4,1 3,0 1,0 0,1 0,2 1,3 3,3 4,4 4,5 3,6 1,6 0,5"],'T':["0,0 4,0","2,0 2,6"],'U':["0,0 0,5 1,6 3,6 4,5 4,0"],'V':["0,0 2,6 4,0"],'W':["0,0 1,6 2.2,2.6 3.4,6 4.4,0"],'Y':["0,0 2,3 4,0","2,3 2,6"],' ':[]}
def glyph(ch,w,h,t,S=8):
    if ch in EXTRA: return EXTRA[ch]
    if ch==':':
        im=Image.new('L',(t,h)); d=ImageDraw.Draw(im)
        for cy in(.3,.72): y=round(h*cy-t/2); d.rectangle([0,y,t-1,y+t-1],fill=255)
        return im
    ww=w
    if ch=='1': ww=round(w*.7)
    if ch=='I': ww=t
    if ch in 'MW': ww=round(w*1.2)
    if ch==' ': return Image.new('L',(round(w*.55),h))
    im=Image.new('L',(ww*S,h*S)); d=ImageDraw.Draw(im); T=t*S
    mx=4.4 if ch in 'MW' else 4
    for line in G[ch]:
        P=[tuple(map(float,q.split(','))) for q in line.split()]
        if ch=='1': P=[((a-.6)/1.4*4,b) for a,b in P]
        if ch=='I': P=[(0,b) for a,b in P]
        P=[(T/2+a/mx*(ww*S-T),T/2+b/6*(h*S-T)) for a,b in P]
        d.line(P,fill=255,width=T)
        for a,b in P: d.ellipse([a-T/2,b-T/2,a+T/2,b+T/2],fill=255)
    return im.resize((ww,h),Image.BOX).point(STEPS)
EXTRA.update({'%':percent(),'.':sign(3,[(0,12,2,14)]),'-':sign(7,[(0,6,6,8)]),"'":sign(3,[(0,0,2,4)])})
STEP=rows(""".........###..
........#####.
........#####.
..###...#####.
.#####..#####.
.#####...###..
.#####...###..
.#####........
..###...###...
..###..#####..
........###...
..###.........
.#####........
..###.........""".split())
FLAME=rows(""".....#.....
.....##....
....###....
...####.#..
..#####.##.
.######.##.
.#########.
####.######
###...#####
###...#####
###...####.
.###.#####.
..#######..
...#####...""".split())
SUN=rows(""".........#.........
.........#.........
..#......#......#..
...#...........#...
....#..#####..#....
......#######......
.....#########.....
....###########....
....###########....
###.###########.###
...................
###################""".split())

GRAYS=[H(c) for c in("000000","555555","AAAAAA","FFFFFF")]
WARM=[H(c) for c in("FF5500","FFAA00","FFFF55","AA0000","FFAA55","AA5500")]
lum=lambda c:.3*c[0]+.59*c[1]+.11*c[2]
def calm(im,name,mode):
    """Turns everything gray except the fire, its light and the hammock."""
    p=Pixels(im); amber,brown=H("FFAA55"),H("AA5500")
    for y in span():
        for x in span():
            c=p[x,y]
            if not inside(x,y): p[x,y]=(0,0,0); continue
            if y<bandtop(x):
                if name=="forest" and abs(x-130)<20 and 90<y<150 and c in WARM[:4]: continue
                if name=="forest" and mode==2 and c==amber and abs(x-130)<75: continue
                if name=="bog" and 99<x<162 and 100<y<124 and (c in WARM[:4] or (mode!=1 and c in(amber,brown))): continue
            p[x,y]=GRAYS[round(lum(c)/85)]
    return im

def scene(name,mode,fr=0,flat=None):
    """The dial without sun, moon, snow and text."""
    im=blank(); sky(im,name,mode,flat); (bog if name=="bog" else forest)(im,mode,fr); p=Pixels(im)
    band=([["FFFFFF","FFFFFF","AAFFFF"],["FFFFFF","FFFFAA","FFAAAA"],["FFFFFF","AAAAFF","5555AA"]] if name=="forest"
        else [["FFFFFF","FFFFAA","FFAA55"],["FFFFFF","FFFFAA","FFAA55"],["FFFFFF","AAFFFF","55AAAA"]])[mode]
    for x in span():
        a,b=bandtop(x),bandbot(x)
        for y in range(int(a),260+EDGE): p[x,y]=(0,0,0) if y<a+2 or y>b else mix(x,y,band,(abs(x-C)-66)/62)
    return calm(im,name,mode)

FRONT_TOP,FRONT_HEIGHT=46,92                            # rows drawn again over the sun and moon
def front(name,mode):
    full,a,b=scene(name,mode),scene(name,mode,flat=(0,0,0)),scene(name,mode,flat=(255,255,255)); y0,h=FRONT_TOP,FRONT_HEIGHT
    out=Image.new('RGBA',(full.width,h),(0,0,0,0)); full,a,b=map(Pixels,(full,a,b))
    for y in span():
        for x in span():
            if inside(x,y) and a[x,y]==b[x,y] and y<y0+h:
                assert y>=y0,(name,mode,x,y,"in front of the sky, but above FRONT_TOP"); out.putpixel((x+EDGE,y-y0),full[x,y]+(255,))
    return out

SWING=[4,5,6,7,8,8,7,6,5,4,3,2,1,0,0,1,2,3]             # hammock pictures from far left to far right, in the order shown
MOVING={"bog":[("hammock",(99,102,64,21),[SWING.index(k) for k in range(9)],lambda f:SWING[f%18]),
               ("pool_left",(8,137,65,11),range(13),lambda f:f%13),("pool_right",(172,136,67,16),range(13),lambda f:f%13)],
        "forest":[("fire",(108,90,44,58),range(6),lambda f:f%6)]}
def strips(name,mode,base):
    """{part: all its frames stacked top to bottom}"""
    out={q[0]:Image.new('RGB',(q[1][2],q[1][3]*len(q[2]))) for q in MOVING[name]}
    frames={0:base}; get=lambda f:frames.setdefault(f,None) or frames.__setitem__(f,scene(name,mode,f)) or frames[f]
    for part,(x,y,w,h),order,_ in MOVING[name]:
        for k,f in enumerate(order): out[part].paste(get(f).crop((x+EDGE,y+EDGE,x+EDGE+w,y+EDGE+h)),(0,k*h))
    for f in range(0,40,3):                             # what the watch puts together must equal the drawing
        im,check=get(f),base.copy()
        for part,(x,y,w,h),_,order in MOVING[name]: check.paste(out[part].crop((0,h*order(f),w,h*order(f)+h)),(x+EDGE,y+EDGE))
        assert check.tobytes()==im.tobytes(),(name,mode,f,"moves outside its box")
    return out

def font(name,glyphs,h,gap,wide=256,high=128):
    sheet=Image.new('L',(wide,high)); x=y=1; lines=[]; tall=max(g.height for g in glyphs.values())
    for c,g in glyphs.items():
        if x+g.width+1>wide: x=1; y+=tall+2
        sheet.paste(g,(x,y)); lines.append(f"char id={ord(c)} x={x} y={y} width={g.width} height={g.height} xoffset=0 yoffset=0 xadvance={g.width+gap} page=0 chnl=15"); x+=g.width+2
    assert y+tall<high
    sheet.save(f"{R}/fonts/{name}.png")
    open(f"{R}/fonts/{name}.fnt","w").write("\n".join([f'info face="{name}" size={h} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=1 aa=1 padding=0,0,0,0 spacing=1,1 outline=0',
        f'common lineHeight={h} base={h} scaleW={wide} scaleH={high} pages=1 packed=0 alphaChnl=0 redChnl=0 greenChnl=0 blueChnl=0',
        f'page id=0 file="{name}.png"',f'chars count={len(lines)}',*lines])+"\n")

# One icon for each metric, in the order of Metrics.mc; its letter is 'a' plus that number.
HEART=rows("""..............
..............
.####....####.
######..######
##############
##############
##############
.############.
..##########..
...########...
....######....
.....####.....
......##......
..............""".split())
BATTERY=rows("""..............
..............
..............
############..
#..........#..
#.#######..###
#.#######..###
#.#######..###
#.#######..###
#..........#..
############..
..............
..............
..............""".split())
BOLT=rows(""".......##.
......##..
.....###..
....###...
...####...
..########
.########.
....####..
....###...
...###....
...##.....
..##......
..#.......
..........""".split())
PIN=rows("""...####...
..######..
.########.
.###..###.
.##....##.
.##....##.
.###..###.
.########.
..######..
..######..
...####...
...####...
....##....
....##....""".split())
STAIRS=rows("""..............
..............
..........####
..........####
..........####
.......#######
.......#######
....##########
....##########
.#############
.#############
##############
##############
..............""".split())
PEAK=rows("""..............
..............
.....##.......
.....###......
....####......
....#####..#..
...######.###.
...##########.
..############
..############
.#############
.#############
##############
..............""".split())
MAIL=rows("""..............
..............
..............
##############
#.##......##.#
#..##....##..#
#...##..##...#
#....####....#
#.....##.....#
#............#
##############
..............
..............
..............""".split())
WATCH=rows("""....####....
.....##.....
...######.#.
..##....##..
.##......##.
##...##...##
##...##...##
##...##...##
##...####.##
##........##
.##......##.
..##....##..
...######...
............""".split())
SMALL_SUN=rows("""..............
......##......
......##......
.#....##....#.
..#........#..
.....####.....
....######....
...########...
...########...
##.########.##
..............
##############
..............
..............""".split())
ICONS={'b':STEP,'c':BOLT,'d':HEART,'e':BATTERY,'g':FLAME,'h':PIN,'i':STAIRS,'j':PEAK,'k':SMALL_SUN,'l':MAIL,'m':WATCH,'S':SUN}

def draw(job):
    global EDGE
    EDGE,name,mode=job; base=scene(name,mode); return base,front(name,mode),strips(name,mode,base)

class Folder:
    """A resource folder and the pictures saved in it."""
    def __init__(s,name):
        s.path=f"{R}{name}"; s.lines=[]
        for f in("drawables","data"): os.makedirs(f"{s.path}/{f}",exist_ok=True)
    def save(s,im,ident,name):
        im.save(f"{s.path}/drawables/{name}.png"); clear=im.mode=='RGBA'
        used=sorted({c[:3] for _,c in im.getcolors(99999) if not clear or c[3]}); assert set(used)<=set(GRAYS+WARM) and len(used)<16,used
        s.lines.append(f'        <bitmap id="{ident}" filename="{name}.png" dithering="none">\n            <palette disableTransparency="{"false" if clear else "true"}">'
            +"".join("<color>%02X%02X%02X</color>"%c for c in used)+"</palette>\n        </bitmap>\n")
    def close(s):
        open(f"{s.path}/drawables/drawables.xml","w").write("<resources>\n    <drawables>\n"+"".join(s.lines)+"    </drawables>\n</resources>\n")

def save_all():
    global EDGE
    jobs=[(edge,name,mode) for edge in(0,10) for name in("bog","forest") for mode in range(3)]
    with ProcessPoolExecutor(6) as pool: done=dict(zip(jobs,pool.map(draw,jobs)))
    for edge in(0,10):
        EDGE=edge; out=Folder(f"-{260+2*edge}")
        for (_,name,mode),(base,fore,parts) in [q for q in done.items() if q[0][0]==edge]:
            label=("day","dusk","night")[mode]
            out.save(base,f"{name.title()}{mode}",f"{name}_{label}"); out.save(fore,f"{name.title()}Front{mode}",f"{name}_front_{label}")
            for part,im in parts.items(): out.save(im,part.title().replace("_","")+str(mode),f"{part}_{label}")
        out.close()
        open(f"{out.path}/data/flakes.json","w").write(json.dumps(flakes()))
        open(f"{out.path}/data/data.xml","w").write('<resources>\n    <jsonData id="Flakes" filename="flakes.json"/>\n</resources>\n')
    out=Folder("")                                      # icons and fonts are the same for both sizes
    out.save(done[0,"bog",0][0].crop((90,82,170,162)).resize((40,40),0),"LauncherIcon","launcher_icon")
    out.save(done[0,"forest",2][0].crop((100,86,160,146)).resize((40,40),0),"ForestIcon","forest_icon"); out.close(); os.rmdir(f"{out.path}/data")
    font("time",{c:glyph(c,28,36,7) for c in "0123456789:"},36,5)
    font("medium",{c:glyph(c,10,15,3) for c in "0123456789:%.-' ABCDEFGHIJLMNOPRSTUVWY"},15,2)
    font("icons",ICONS,14,0)
    list_fonts()

def list_fonts():
    open(f"{R}/fonts/fonts.xml","w").write("<fonts>\n"+"".join(f'    <font id="{i}" filename="{i.lower()}.fnt" antialias="true"/>\n' for i in("Time","Medium","Icons"))+"</fonts>\n")

if __name__=="__main__": save_all()
