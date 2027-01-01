"""Generates the 1-bit scene, fonts, launcher icon and preview.png. Run: python3 tools/make_art.py
Text positions here (preview) must match source/MountainView.mc."""
import math, os, random
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
N, C, B, W = 176, 88, 0, 1
BAYER = [[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def dith(x, y, black): return B if BAYER[y%4][x%4] < black*16 else W

def icon(im, x, y, rows, ink):
    for j,r in enumerate(rows):
        for i,c in enumerate(r):
            if c == '#': im.putpixel((x+i,y+j), ink)
SUN = """
........#........
........#........
..#.....#.....#..
...#.........#...
....#.......#....
.......###.......
.....#######.....
....#########....
....#########....
###.#########.###""".split()

ICONS = {'J':SUN}

# ---------- fonts (blocky segment digits) ----------
SEG = {'0':'ABCDEF','1':'','2':'ABGED','3':'ABGCD','4':'FGBC','5':'AFGCD','6':'AFGECD','7':'ABC','8':'ABCDEFG','9':'ABCDFG','-':'G'}
def glyph(ch, w, h, t):
    if ch == ':':
        im = Image.new('1', (t, h)); d = ImageDraw.Draw(im)
        for cy in (h*0.3, h*0.7):
            y = round(cy - t/2); d.rectangle([0, y, t-1, y+t-1], fill=1)
        return im
    im = Image.new('1', (w, h)); d = ImageDraw.Draw(im); m = (h-t)//2
    if ch == '1':
        x = (w-t)//2; d.rectangle([x,0,x+t-1,h-1], fill=1)
        d.rectangle([max(0,x-t+1),t//2,x,t//2+t-1], fill=1); return im
    r = {'A':(0,0,w,t),'D':(0,h-t,w,h),'G':(0,m,w,m+t),'F':(0,0,t,m+t),'B':(w-t,0,w,m+t),'E':(0,m,t,h),'C':(w-t,m,w,h)}
    for s in SEG[ch]:
        a,b,c,e = r[s]; d.rectangle([a,b,c-1,e-1], fill=1)
    if ch != '-':
        for x,y in ((0,0),(w-1,0),(0,h-1),(w-1,h-1)): im.putpixel((x,y),0)
    return im
def font(name, w, h, t, gap, gl=None):
    gl = gl or {c: glyph(c,w,h,t) for c in '0123456789:-'}
    sheet = Image.new('L', (256, 32)); x = 1; rows = []
    for c,g in gl.items():
        sheet.paste(g.convert('L'), (x,1))
        rows.append(f"char id={ord(c)} x={x} y=1 width={g.width} height={h} xoffset=0 yoffset=0 xadvance={g.width+gap} page=0 chnl=15"); x += g.width+2
    assert x < 256
    sheet.save(f"{R}/resources-mono/fonts/{name}.png")
    open(f"{R}/resources-mono/fonts/{name}.fnt","w").write("\n".join([
        f'info face="{name}" size={h} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=1,1 outline=0',
        f'common lineHeight={h} base={h} scaleW=256 scaleH=32 pages=1 packed=0 alphaChnl=0 redChnl=0 greenChnl=0 blueChnl=0',
        f'page id=0 file="{name}.png"', f'chars count={len(rows)}', *rows])+"\n")
    return gl, gap
TIME = font('time', 17, 22, 5, 4); BOLD = {
'0':".####.|######|##..##|##..##|##..##|##..##|##..##|##..##|##..##|######|.####.",
'1':"...##|.####|#####|...##|...##|...##|...##|...##|...##|...##|...##",
'2':".####.|######|##..##|##..##|....##|...###|..###.|.###..|###...|######|######",
'3':".####.|######|##..##|....##|..####|..###.|..####|....##|##..##|######|.####.",
'4':"...###|...###|..####|..####|.##.##|.##.##|##..##|######|######|....##|....##",
'5':"######|######|##....|##....|#####.|######|....##|....##|##..##|######|.####.",
'6':"..###.|.####.|###...|##....|#####.|######|##..##|##..##|##..##|######|.####.",
'7':"######|######|....##|....##|...##.|...##.|..##..|..##..|..##..|.##...|.##...",
'8':".####.|######|##..##|##..##|.####.|######|##..##|##..##|##..##|######|.####.",
'9':".####.|######|##..##|##..##|##..##|######|.#####|....##|...###|.####.|.###..",
':':"..|..|##|##|..|..|..|##|##|..|..",
'-':"....|....|....|....|####|####|....|....|....|....|....",
'.':"..|..|..|..|..|..|..|..|..|##|##",
'%':"##....#|##...##|....##.|...##..|...##..|..##...|..##...|.##....|.##....|##...##|#....##",
"'":"##|##|##|.#|#.|..|..|..|..|..|..",
' ':"...|...|...|...|...|...|...|...|...|...|...",
'A':".####.|######|##..##|##..##|##..##|######|######|##..##|##..##|##..##|##..##",
'D':"#####.|######|##..##|##..##|##..##|##..##|##..##|##..##|##..##|######|#####.",
'E':"######|######|##....|##....|#####.|#####.|##....|##....|##....|######|######",
'F':"######|######|##....|##....|#####.|#####.|##....|##....|##....|##....|##....",
'H':"##..##|##..##|##..##|##..##|######|######|##..##|##..##|##..##|##..##|##..##",
'I':"##|##|##|##|##|##|##|##|##|##|##",
'M':"##...##|###.###|#######|#######|##.#.##|##.#.##|##...##|##...##|##...##|##...##|##...##",
'N':"##..##|##..##|###.##|###.##|######|######|##.###|##.###|##..##|##..##|##..##",
'O':".####.|######|##..##|##..##|##..##|##..##|##..##|##..##|##..##|######|.####.",
'R':"#####.|######|##..##|##..##|######|#####.|####..|##.##.|##.##.|##..##|##..##",
'S':".####.|######|##..##|##....|#####.|.#####|....##|....##|##..##|######|.####.",
'T':"######|######|..##..|..##..|..##..|..##..|..##..|..##..|..##..|..##..|..##..",
'U':"##..##|##..##|##..##|##..##|##..##|##..##|##..##|##..##|##..##|######|.####.",
'W':"##...##|##...##|##...##|##...##|##...##|##.#.##|##.#.##|#######|#######|###.###|##...##"}
def from_rows(rows):
    g = Image.new('1', (len(rows[0]), len(rows))); icon(g, 0, 0, rows, 1); return g

def width(f, s): return sum(f[0][c].width+f[1] for c in s)
def text(im, x, y, f, s, ink):
    for c in s:
        g = f[0][c]; im.paste(ink, (x,y), g); x += g.width+f[1]

MED = font('medium', 0, 11, 0, 1, {c: from_rows(r.split('|')) for c,r in BOLD.items()})

def cell(rows, h=14):
    top = (h-len(rows))//2; blank = "."*len(rows[0])
    return from_rows([blank]*top + rows + [blank]*(h-len(rows)-top))
ICON = font('icons', 0, 14, 0, 0, {c: cell(r) for c,r in ICONS.items()})

# ---------- scene ----------
TIME_CURVE, FOOTER_CURVE = 14, 20      # rise in pixels at the edge of the dial; same in MountainView.mc
def bandtop(x): return 112 - TIME_CURVE*((x-C)/86)**2
def bandbot(x): return 145 - FOOTER_CURVE*((x-C)/86)**2
def inside(x, y): return math.hypot(x-87.5, y-87.5) < 85
def ground(p, f, ink=0):
    """Fill from the profile f(x) down to the time band."""
    for x in range(N):
        for y in range(int(f(x)), int(bandtop(x))+1):
            if inside(x,y): p[x,y] = ink(x,y) if callable(ink) else ink

def bog(d, p, mode=0, swing=0, drift=0):
    def treeline(top, base, dark, seed):                      # spiky forest fading downward into mist
        for x in range(N):
            k = (x*seed) % 11
            t = top + 2.5*math.sin(x/13+seed) + abs((x+seed) % 7 - 3)*1.6 + (k % 3)
            for y in range(int(t), base):
                f = dark*(1-(y-t)/(base-t))
                if inside(x,y) and dith(x,y,f) == 0: p[x,y] = 0
    treeline(64, 82, .5, 5); treeline(72, 92, 1.0, 3)
    for y,l,r in ((79,8,60),(82,96,168),(85,30,88),(88,110,170)):   # drifting mist
        for x in range(l,r):
            if inside(x,y) and (x+y) % 9 < 7: p[x,y] = 1; p[x,y+1] = 1
    ground(p, lambda x: 92 + 1.5*math.sin(x/9) + (x*5 % 3)*.6)      # moss
    for box in ((8,95,44,101),(112,94,150,100),(132,101,164,105)):   # pools
        for y in range(box[1],box[3]+1):
            for x in range(box[0],box[2]+1):
                u = (x-(box[0]+box[2])/2)/((box[2]-box[0])/2); w = (y-(box[1]+box[3])/2)/((box[3]-box[1])/2)
                if u*u+w*w <= 1 and inside(x,y) and y < bandtop(x)-1: p[x,y] = 0 if (y % 3 == 1 and (x+y*5+(drift if y % 2 else -drift)) % 9 < 4) else 1
    def pine(x, base, h, lean=0):                             # stunted bog pine: bare trunk, tufted crown
        at = lambda k: x + round(lean*k/h)
        for k in range(h): p[at(k), base-k] = 0
        for k,w,side in ((h,2,0),(h-3,4,1),(h-6,5,-1),(h-10,4,1),(h-14,3,-1)):
            if k < h*.4: continue
            c = at(k)+side*2
            d.line([c-w,base-k+1,c+w,base-k+1], fill=0); d.line([c-w+1,base-k,c+w-1,base-k], fill=0)
            for q in (-w+1,0,w-2): p[c+q,base-k-1] = 0
    pine(22,96,38,3); pine(35,95,20,-2); pine(134,94,17,-1)
    pine(150,97,22,-2)
    for y in range(70,92):                                    # clear mist so the hammock stands out
        for x in range(52,116):
            if ((x-84)/32)**2 + ((y-84)/16)**2 < 1: p[x,y] = 1
    def small_pine(x, base, grow, ink):                       # two near pines, with a halo of mist
        def bar(l, t, r, b): d.rectangle([l-grow,t-grow,r+grow,b+grow*(b<base)], fill=ink)
        bar(x, base-32, x+1, base if ink == 0 else base-5)
        for dy,l,r in ((33,0,1),(31,-2,3),(30,-3,4),(27,-3,5),(26,-5,7),(23,-6,4),(22,-8,6),(19,-3,7),(18,-5,9)):
            bar(x+l, base-dy, x+r, base-dy)
    for x in (62,105):
        small_pine(x, 91, (2,1,1)[mode], 1); small_pine(x, 91, 0, 0)
    for x in range(46,123):                                   # low moss bank under the hammock
        for y in range(round(91 + 3*((x-84)/38)**2), 96): p[x,y] = 0
    for x,y in ((56,98),(68,101),(77,97),(88,103),(94,98),(103,102),(72,106),(97,107)):   # moss tufts
        for dx,dy in ((-2,-1),(-1,0),(0,-2),(0,-1),(1,0),(2,-1)): p[x+dx,y+dy] = 1
    for x in range(64,105):                                   # hammock: ropes, then sagging cloth
        u = (x-84)/20.5; u -= swing/20.5*(1-u*u)              # ropes stay tied, the middle moves most
        y = round(84 - 9*u*u - abs(swing)/3)
        thick = 5 if abs(u) < .5 else 4 if abs(u) < .62 else 3 if abs(u) < .72 else 1
        for k in range(thick): p[x,y-k] = 0
        if thick == 5 and x % 4 == 0: p[x,y-2] = 1

def forest(d, p, mode=0, flicker=0):
    fx, fy = 88, 103                                          # bonfire position
    for x in range(N):                                        # distant wooded ridge that the sun and moon go down behind
        for y in range(int(ridge(x)), 100):
            if y < bandtop(x) and inside(x,y): p[x,y] = dith(x, y, (.62,.85,1)[mode])
    def spruce(x, base, h, w, far=False):
        """Black spruce with snow on every bough; far ones are dim."""
        tiers = max(4, h//8)
        for y in range(base-h, base+1):
            t = (y-(base-h))/h; tier = (t*tiers) % 1
            hw = w*(.12+.88*t)*(.55+.45*tier)
            for q in range(round(x-hw)-1, round(x+hw)+2):
                if not inside(q,y) or y >= bandtop(q)-1: continue
                e = abs(q-x)
                snow = e >= hw-1.6 or (tier > .62 and (q*3+y*5) % 7 < 3 and e > hw*.35)
                p[q,y] = (1 if (not far or (q+y) % 2) else 0) if snow and e <= hw+.5 else 0
    for x,h in ((8,40),(24,52),(40,46),(57,54),(74,44),(90,50),(106,42),(122,36),(138,30),(154,34),(170,32)): spruce(x, 92, h, 9, True)
    # snowy ground, brightest around the fire
    ground(p, lambda x: 95 + 1.5*math.sin(x/10), lambda x,y: dith(x, y, min((.25,.5,.62)[mode], max(0, (math.hypot(x-fx,(y-fy)*2)-26)/70))))
    for x,b,h,w in ((12,103,50,11),(33,102,66,13),(56,99,48,10),(121,99,34,10),(147,101,48,12),(163,102,36,11)): spruce(x, b, h, w)
    # dark hollow behind the flames, then the fire
    d.ellipse([fx-13,fy-29,fx+13,fy-1], fill=0)
    fl = ["......#......","......##.....","..#...##.....","..#..####....","..##.####..#.",".###.#####.#.",".##########..",
          ".####.#####..","#####..#####.","####....#####","####.#..#####","###..##..####","###.####.####",".##.####.###.","..#######.#.."]
    phase = flicker*math.pi/3; tall = (15,17,14,16,13,16)[flicker]
    for h in range(tall):                                     # h = height above the logs; tips lean and stretch
        row = fl[14 - h*15//tall]; lean = round(1.7*(h/tall)*math.sin(phase + h*.45)) if flicker else 0
        for i,c in enumerate(row):
            if c == '#': p[fx-6+i+lean, fy-3-h] = 1
    for i,(x,o) in enumerate(((-3,11),(4,14),(-9,3),(8,6),(10,0))):   # sparks climb 18 px per loop
        up = (o + 3*flicker) % 18; p[fx+x+(up//4+i) % 2, fy-9-up] = 1
    for l in ((fx-10,fy+1,fx+9,fy-3),(fx-9,fy-3,fx+10,fy+1)): d.line(l, fill=0, width=3)

# Falling snow, drawn live by the watch: start positions go to resources/data/flakes.json, motion mirrors drawSnow in MountainView.mc.
SNOW_TOP, SNOW_SPAN = 5, 90
def make_flakes():
    rnd = random.Random(11); out = []
    for _ in range(6000):                                     # evenly scattered, also across the vertical wrap
        x, y = rnd.randrange(6,170), rnd.randrange(SNOW_SPAN)
        if all((x-a)**2 + min(abs(y-b), SNOW_SPAN-abs(y-b))**2 >= 72 for a,b in out): out.append((x,y))
    return out
FLAKES = make_flakes()
def snow(im, frame, mode=2, bodies=()):
    d = ImageDraw.Draw(im)
    for i,(x,y) in enumerate(FLAKES):
        kind = i % 5
        y = SNOW_TOP + (y + frame*(1 if kind < 3 else 2)) % SNOW_SPAN
        x += (0,1,2,1)[(y//8 + i) % 4]
        if y > 88 - max(0, 6-abs(x-88)//8) or (x-87)**2+(y-87)**2 > 6400 or (x-88)**2+(y-93)**2 < 289: continue
        if any((x-a)**2+(y-b)**2 < 200 for a,b in bodies): continue
        if mode == 0:                                         # by day plain white, dark rims would look like rings
            d.rectangle([x,y,x+(1 if kind < 3 else 2),y+(1 if kind < 3 else 2)], fill=1); continue
        if kind < 3: d.rectangle([x-1,y-1,x+1,y+1], fill=0); d.point((x,y), fill=1)
        elif kind == 3: d.rectangle([x-1,y-1,x+2,y+2], fill=0); d.rectangle([x,y,x+1,y+1], fill=1)
        else: d.rectangle([x-2,y-2,x+2,y+2], fill=0); d.line([x-1,y,x+1,y], fill=1); d.line([x,y-1,x,y+1], fill=1)

SCENES = [("bog", bog), ("forest", forest)]
MODES = ("day", "dusk", "night")
def ridge(x): return 73 + 3*math.sin(x/12) + 1.5*math.sin(x/5) + abs(x % 6 - 3)*.8
def horizon(name, x): return ridge(x) if name == "forest" else 72
STARS = [(24,52),(31,40),(38,58),(45,30),(52,20),(58,42),(66,14),(74,32),(80,50),(86,12),(92,26),(97,44),(101,14),(20,64),(70,60),(126,14),(150,20),(162,40),(128,50),(158,56)]
def sky_dark(name, mode, x, y):
    r = math.hypot(x-87.5, y-87.5)
    if name == "bog": return (max(0, min(.6, (r-52)/45)), min(.95, max(.05, (72-y)/62)), min(1, max(.3, 1-(y-46)/42)))[mode]
    return (max(.25, min(.6, (r-40)/70)), min(.95, max(.35, .35+(74-y)/75)), 1)[mode]

def scene(name, mode, flat=None, **kw):
    """The whole dial with an empty sky. flat=0 or 1 paints the sky one colour, to find out what is in front of it."""
    im = Image.new('1', (N,N), 0); p = im.load(); d = ImageDraw.Draw(im)
    for y in range(N):
        for x in range(N):
            r = math.hypot(x-87.5, y-87.5)
            if y < bandtop(x):
                if r < 82: p[x,y] = flat if flat is not None else dith(x, y, sky_dark(name, mode, x, y))
            elif bandtop(x)+2 <= y <= bandbot(x) and r < 87:
                p[x,y] = dith(x, y, max(0, min(.55, (abs(x-C)-50)/55)))
    if mode == 2 and name == "bog" and flat is None:
        for x,y in STARS: p[x,y] = 1
    dict(SCENES)[name](d, p, mode, **kw)
    # frame ring, broken by the band
    for y in range(N):
        for x in range(N):
            r = math.hypot(x-87.5,y-87.5)
            if 85.6 <= r < 87.7 and (y < bandtop(x)-3 or y > bandbot(x)+5): p[x,y] = 1
    return im

FRONT = (0, 40, N, 62)                                        # x, y, w, h of the part drawn again over the sun and moon
def front(name, mode):
    """Everything that hides the sun and moon; the open sky is transparent."""
    full, a, b = scene(name, mode), scene(name, mode, 0), scene(name, mode, 1)
    x0,y0,w,h = FRONT; out = Image.new('RGBA', (w,h), (0,0,0,0))
    for y in range(h):
        for x in range(w):
            q = (x0+x, y0+y)
            if a.getpixel(q) == b.getpixel(q) or q[1] >= horizon(name, q[0]):
                v = 255 if full.getpixel(q) else 0; out.putpixel((x,y), (v,v,v,255))
    return out

# Moving parts: box x, y, w, h, the drawing options of every frame, and frame order. Mirrored in MountainView.mc.
SWING = [round(3*math.sin(k*math.pi/9)) for k in range(18)]
WATER = [dict(drift=k) for k in range(9)]
MOVING = {"bog": [("hammock", (64,72,41,14), [dict(swing=k) for k in range(-3,4)], lambda f: SWING[f % 18]+3),
                  ("pool_left", (8,95,37,7), WATER, lambda f: f//2 % 9),
                  ("pool_right", (112,94,53,12), WATER, lambda f: f//2 % 9)],
          "forest": [("fire", (75,74,27,28), [dict(flicker=k) for k in range(6)], lambda f: f % 6)]}
def strips(name, mode, base):
    """{part: all its frames stacked top to bottom}"""
    out = {}; boxes = [q[1] for q in MOVING[name]]
    for part, (x,y,w,h), frames, _ in MOVING[name]:
        out[part] = Image.new('1', (w, h*len(frames)))
        for k,kw in enumerate(frames):
            im = scene(name, mode, **kw); out[part].paste(im.crop((x,y,x+w,y+h)), (0,h*k)); check = base.copy()
            for a,b,c,e in boxes: check.paste(im.crop((a,b,a+c,b+e)), (a,b))
            assert check.tobytes() == im.tobytes(), (part, k, "moves outside its box")
    return out

# ---------- sun and moon, mirrored in source/Sky.mc ----------
def heavens(unix, lat, lon):
    """-> sun and moon as 0..1 of their way across the sky (None = down), moon phase in degrees (0 new, 180 full), sun height in degrees"""
    d = (unix-946728000)/86400; s = lambda a: math.sin(math.radians(a)); c = lambda a: math.cos(math.radians(a))
    g = 357.529+.98560028*d; sun = 280.459+.98564736*d+1.915*s(g)+.02*s(2*g)
    M = 134.963+13.06499295*d; F = 93.272+13.22935024*d; L = 218.316+13.17639648*d; D = L-sun
    l = L+6.289*s(M)-1.274*s(M-2*D)+.658*s(2*D)-.186*s(g)+.214*s(2*M)-.114*s(2*F)
    b = 5.128*s(F)+.281*s(M+F)-.278*s(F-M)-.173*s(F-2*D)
    def across(l, b, h0):
        e = 23.439; ra = math.degrees(math.atan2(s(l)*c(e)-s(b)/c(b)*s(e), c(l))); sd = s(b)*c(e)+c(b)*s(e)*s(l); cd = math.sqrt(1-sd*sd)
        H = (280.46062+360.98564737*d+lon-ra+180) % 360-180
        k = (s(h0)-s(lat)*sd)/(c(lat)*cd); height = math.degrees(math.asin(s(lat)*sd+c(lat)*cd*c(H)))
        half = 0 if k >= 1 else 180 if k <= -1 else math.degrees(math.acos(k))
        return ((H+half)/(2*half) if abs(H) < half else None), height
    (sf, height), (mf, _) = across(sun, 0, -.833), across(l, b, .125)
    return sf, mf, (l-sun) % 360, height
def path(f): return round(18+84*f), round(76-46*math.sin(math.pi*f))
def draw_sky(im, sf, mf, phase, mode):
    d = ImageDraw.Draw(im); lit = (1-math.cos(math.radians(phase)))/2
    if sf is None and mf is not None and lit > .03:           # the moon waits until the sun is down
        x,y = path(mf)
        R_ = 10; k = math.cos(math.radians(phase))
        for dy in range(-R_, R_+1):
            w = math.sqrt(R_*R_+6-dy*dy); a,b = (w*k, w) if phase < 180 else (-w, -w*k)
            a,b = round(a),round(b)
            if mode == 2:                                 # the dark side hides the stars, but not the mist from row 50 down
                if y+dy < 50: o = max(b,-a)+1; d.line([x-o,y+dy,x+o,y+dy], fill=0)
                elif b > a: d.line([x+a-1,y+dy,x+b+1,y+dy], fill=0)
            if b > a:
                d.line([x+a,y+dy,x+b,y+dy], fill=1)
                if mode < 2: d.point([(x+a,y+dy),(x+b,y+dy)], fill=0)
        for u,v in ((-4,-3),(-3,-3),(-4,-2),(-3,-2),(2,-5),(3,-5),(3,-4),(4,2),(5,2),(4,3),(5,3),(3,3),(-2,4),(-1,4),(-2,5),(0,-1)):
            w = math.sqrt(R_*R_+6-v*v); a,b = (w*k, w) if phase < 180 else (-w, -w*k)
            if a+1 < u < b-1: d.point((x+u,y+v), fill=0)
    if sf is not None:
        x,y = path(sf); d.ellipse([x-12,y-12,x+12,y+12], fill=1, outline=0)

ART = {}
def art(name, mode):
    if (name,mode) not in ART:
        base = scene(name, mode); ART[name,mode] = base, front(name, mode), strips(name, mode, base)
    return ART[name,mode]
def at_frame(name, frame, sky):
    sf, mf, phase, height = sky; mode = 0 if height > 3 else 1 if height > -6 else 2
    base, fore, parts = art(name, mode); im = base.copy()
    draw_sky(im, sf, mf, phase, mode)
    im.paste(fore.convert('L').point(lambda v: v > 127 and 255).convert('1'), FRONT[:2], fore.getchannel('A'))
    for part, (x,y,w,h), _, order in MOVING[name]:
        k = order(frame); im.paste(parts[part].crop((0,h*k,w,h*k+h)), (x,y))
    if name == "forest": snow(im, frame, mode, [path(f) for f in (sf, mf) if f is not None])
    return im

# ---------- layout, mirrored in source/MountainView.mc ----------
def curved(v, curve, ink, draw):
    """Runs draw(image, ink) on a flat layer, then lifts each column to follow the band."""
    flat = Image.new('1', v.size); draw(flat, 1)
    for x in range(N):
        col = flat.crop((x,0,x+1,N)); v.paste(ink, (x, -((curve*(x-88)**2 + 3698)//7396)), col)
def row_width(row): return sum(width(MED,s)+9 for s in row) - 2
def wrap(texts):
    """As few rows as the round window has room for."""
    if not texts: return []
    ways = [[texts]] + ([[texts[:1], texts[1:]], [texts[:2], texts[2:]]] if len(texts) == 3 else [])
    for rows in ways:
        if all(row_width(r) <= (59 if len(rows) == 1 else 57) for r in rows): return rows
    return [[s] for s in texts]
def preview(base, values, footer, t, sec=""):
    """values=up to three texts for the round window, footer=value or (rise,set)"""
    v = base.copy(); d = ImageDraw.Draw(v)
    def clock(im, k):
        w = width(TIME,t); text(im, 90-w//2, 118, TIME, t, k); text(im, 90-w//2+w, 129, MED, sec, k)
    if sec:                                           # clear the shading behind the seconds
        left = 90 - width(TIME,t)//2 + width(TIME,t)
        curved(v, TIME_CURVE, 1, lambda im,k: ImageDraw.Draw(im).rectangle([left-2,127,left+width(MED,sec),141], fill=k))
    curved(v, TIME_CURVE, 0, clock)
    rows = wrap([s for s in values if s])
    for i,row in enumerate(rows):
        x = 144 - row_width(row)//2; y = 25 - (len(rows)-1)*9 + i*18
        for s in row:
            w = width(MED,s) + 7
            d.rounded_rectangle([x,y-3,x+w-1,y+13], 4, fill=1); text(v, x+4, y, MED, s, 0); x += w+2
    if isinstance(footer, str): curved(v, FOOTER_CURVE, 1, lambda im,k: text(im, 88-width(MED,footer)//2, 154, MED, footer, k))
    elif footer:
        def sun(im, k):
            text(im, 80, 153, ICON, 'J', k)
            text(im, 78-width(MED,footer[0]), 154, MED, footer[0], k); text(im, 100, 154, MED, footer[1], k)
        curved(v, FOOTER_CURVE, 1, sun)
    for y in range(N):                                # physical bezel around the round window
        for x in range(N):
            if 31 < math.hypot(x-143.5, y-30.5) < 38: v.putpixel((x,y), 0)
    return v

def save_all():
    folder = f"{R}/resources-mono/drawables"; ids = [("LauncherIcon", "launcher_icon")]
    def save(im, ident, name): im.save(f"{folder}/{name}.png"); ids.append((ident, name))
    for name,_ in SCENES:
        for mode,label in enumerate(MODES):
            base, fore, parts = art(name, mode)
            save(base, f"{name.title()}{mode}", f"{name}_{label}"); save(fore, f"{name.title()}Front{mode}", f"{name}_front_{label}")
            for part,im in parts.items(): save(im, part.title().replace("_","") + str(mode), f"{part}_{label}")
    art("bog", 0)[0].crop((48,32,120,104)).resize((62,62), 0).save(f"{folder}/launcher_icon.png")
    save(at_frame("forest", 5, heavens(1798223400, 59.4, 24.7)).crop((57,44,119,106)), "ForestIcon", "forest_icon")
    open(f"{folder}/drawables.xml","w").write("<resources>\n    <drawables>\n" + "".join(
        f'        <bitmap id="{i}" filename="{n}.png" dithering="none"/>\n' for i,n in ids) + "    </drawables>\n</resources>\n")
    os.makedirs(f"{R}/resources-mono/data", exist_ok=True)
    open(f"{R}/resources-mono/data/flakes.json","w").write(str([v for f in FLAKES for v in f]))

def cell(name, when, body, frame=5, steps=8432, minutes=95, awake=False):
    """One finished face at a moment in time, for Tallinn."""
    sky = heavens(when.timestamp(), 59.4, 24.7)
    return preview(at_frame(name, frame, sky), (str(steps), f"{body}%", f"{minutes}'"), ("9:18","15:21"), when.strftime("%H:%M"), when.strftime("%S") if awake else "")

if __name__ == "__main__":
    import datetime as dt, sys
    save_all()
    zone = dt.timezone(dt.timedelta(hours=2)); start = dt.datetime(2026,12,25,6,0,tzinfo=zone)
    if "wake" in sys.argv:                                    # real speed: ten seconds awake, then asleep
        movie = []; evening = start + dt.timedelta(hours=14, seconds=52)
        for f in range(51):
            both = Image.new('L', (N*6+30, N*3+20), 90)
            for i,(n,_) in enumerate(SCENES):
                both.paste(cell(n, evening+dt.timedelta(seconds=min(f,49)/5), 76, min(f,49), awake=f<50).convert('L').resize((N*3,N*3),0), (10+i*(N*3+10), 10))
            movie.append(both)
        movie[0].save(f"{R}/preview-seconds.gif", save_all=True, append_images=movie[1:], duration=[200]*50+[4000], loop=0)
    elif "movie" in sys.argv:                                   # a whole day: 20 minutes a frame, body battery draining from 100
        movie = []
        for f in range(72):
            awake = max(0, (f+18)%72 - 21)                    # steps and minutes start again at midnight, as on a Monday
            both = Image.new('L', (N*6+30, N*3+20), 90)
            for i,(n,_) in enumerate(SCENES):
                both.paste(cell(n, start+dt.timedelta(minutes=20*f), max(5, 100-f*4//3), f, awake*247, awake*16//5).convert('L').resize((N*3,N*3),0), (10+i*(N*3+10), 10))
            movie.append(both)
        movie[0].save(f"{R}/preview.gif", save_all=True, append_images=movie[1:], duration=300, loop=0)
    else:
        moments = [(0,96),(3.5,85),(6.2,66),(9.67,40),(13,22),(17.5,8)]
        sheet = Image.new('L', (N*2*6+70, N*4+30), 90)
        for i,(h,b) in enumerate(moments):
            for j,(n,_) in enumerate(SCENES): sheet.paste(cell(n, start+dt.timedelta(hours=h), b).convert('L').resize((N*2,N*2),0), (10+i*362, 10+j*362))
        sheet.save(f"{R}/preview-options.png")
