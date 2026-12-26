"""Both faces going through one day, side by side, as a loop for the portfolio site.
python3 tools/make_video.py <output folder> [contact sheet]   (needs ffmpeg)"""
import datetime as dt, math, os, subprocess, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
import make_art as art

TICKS, HOLD, FPS, FIRST, APART = 180, 6, 30, 29, 90                    # the face moves 5 times a second. All motion repeats within 180 ticks. The forest runs APART ticks ahead: night there while it is day in the bog.
START = dt.datetime(2026, 11, 19, 4, 0, tzinfo=dt.timezone(dt.timedelta(hours=2)))   # a three-quarter moon; sun and moon are both down at 4:00: no jump there
PLACE = (59.4, 24.7)
W, H, SCALE = 1564, 978, 4
SIZE = art.N*SCALE; GAP = (W-2*SIZE)//3
BACK, INK, LIGHT = (10, 15, 13), (0, 0, 0), (238, 243, 239)

# minutes of the day per tick: slower while the sun is up and during the evening run
SPEED = [(0, 24, 11), (24, 102, 6), (102, 119, 12), (119, 149, 4), (149, 180, 12)]

def ease(a, b, x): x = min(1, max(0, (x-a)/(b-a))); return x*x*(3-2*x)
def clock():
    """Minutes since START at each tick, with the changes of speed smoothed out."""
    v = [next(s for a, b, s in SPEED if a <= i < b) for i in range(TICKS)]
    for _ in range(2): v = [sum(v[(i+k) % TICKS] for k in range(-3, 4))/7 for i in range(TICKS)]
    total = sum(v); out = [0]
    for s in v[:-1]: out.append(out[-1] + s*1440/total)
    return out
CLOCK = clock()

def values(hour):
    """Steps, body battery and minutes at an hour counted from midnight; past 24 is the next day."""
    day = hour if hour < 24 else 0
    awake = min(1, max(0, (day-6.8)/16.2))                    # up from 6:48 to 23:00
    steps = 7000*awake + 1500*ease(7, 9.5, day) + 3900*ease(20, 22, day)
    minutes = 15*ease(7, 9.5, day) + 25*ease(11, 17, day) + 50*ease(20, 22, day)
    body = 100 - 75*awake if 6.8 <= hour < 23 else 25 + 75*min(1, ((hour-23) % 24)/7.5)
    return str(round(steps)), f"{round(body)}%", f"{round(minutes)}'"

def sun_times():
    up = [m for m in range(1440) if art.heavens(START.timestamp() + m*60, *PLACE)[0] is not None]
    return tuple((lambda t: f"{t.hour}:{t.minute:02d}")(START + dt.timedelta(minutes=m)) for m in (up[0], up[-1]))
def shape():
    s = SCALE; k = 4; big = Image.new('L', (art.N*s*k,)*2); d = ImageDraw.Draw(big)
    for x, y, r in ((88, 88, 87.5), (143.5, 31, 31.5)): d.ellipse([(x-r)*s*k, (y-r)*s*k, (x+r)*s*k, (y+r)*s*k], fill=255)
    return big.resize((art.N*s,)*2, Image.LANCZOS)

SHARED = {}
def render(i):
    """The picture of one tick."""
    if not SHARED: SHARED.update(mask=shape(), sun=sun_times())
    frame = Image.new('RGB', (W, H), BACK)
    for j, (name, _) in enumerate(art.SCENES):
        t = CLOCK[(i + j*APART) % TICKS]; now = START + dt.timedelta(minutes=round(t)); sky = art.heavens(START.timestamp() + t*60, *PLACE)
        face = art.preview(art.at_frame(name, i, sky), values(4 + t/60), SHARED["sun"], now.strftime("%H:%M")).convert('L').resize((SIZE, SIZE), 0)
        frame.paste(Image.composite(Image.new('RGB', face.size, LIGHT), Image.new('RGB', face.size, INK), face), (GAP+j*(SIZE+GAP), (H-SIZE)//2), SHARED["mask"])
    return frame

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); look = {}
    enc = subprocess.Popen(f"ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset slow -crf 21 -tune animation -profile:v high -level 4.0 -refs 4 -g 600 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart {out}/day.mp4".split(), stdin=subprocess.PIPE)
    with Pool(5) as pool:
        for i, frame in enumerate(pool.imap(render, [(FIRST+i) % TICKS for i in range(TICKS)])):
            enc.stdin.write(frame.tobytes()*HOLD)
            if i % 15 == 0 or (FIRST+i) % TICKS == 66: look[i] = frame
    enc.stdin.close(); assert enc.wait() == 0
    still = look.pop((66-FIRST) % TICKS); still.save(f"{out}/day-still.webp", quality=88, method=6)
    if len(sys.argv) > 2:
        sheet = Image.new('RGB', (3*640, 4*400))
        for n, im in enumerate(look.values()): sheet.paste(im.resize((640, 400)), (n%3*640, n//3*400))
        sheet.save(sys.argv[2])
