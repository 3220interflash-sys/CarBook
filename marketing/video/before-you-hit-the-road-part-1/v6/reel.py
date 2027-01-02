"""The whole second version, picture only: clay scenes (story.py) tell the story, the realistic shots of ../v5 show where things are, and the ending is the warning light reels' own.
python3 reel.py <clay frames> <v5 frames> <out.mp4> [first last]    or    reel.py <clay> <v5> stills <dir> t t t       SUBS=1 writes the narrator's lines underneath"""
import sys, os, glob, functools; HERE = os.path.dirname(os.path.abspath(__file__)); B = sys.argv[1:]; sys.argv = ["x", B[1]]; sys.path.insert(0, HERE + "/../v5")
import film as V5; import clock as C5; sys.path.insert(0, HERE); import timeline as TL
from film import *; from timeline import span, NAMES, KIND, X, SAY
r = C5.r; CL = B[0]; TOT = TL.TOTAL; NF = round(TOT * 30); SUBS = os.environ.get("SUBS"); ED6 = {n: span(n) for n in NAMES}
REAL = {"pillar_spot", "sticker", "tread", "bulge", "bay", "pull", "cool"}; O = V5.ED; L = lambda n: ED6[n][1] - ED6[n][0]
KN = {n: [(0, O[n][0]), (L(n), O[n][1] - .03)] for n in REAL}                                     # time in the new shot -> time in the old film
KN["tread"] = [(0, O["tread"][0]), (1.1, r(27.7)), (2.6, r(29.3)), (L("tread"), O["tread"][1])]; KN["bay"] = [(0, r(40.15)), (1.5, r(41.55)), (2.1, r(43.3)), (L("bay"), r(46.3))]; KN["cool"] = [(0, r(56.5)), (L("cool"), r(56.5) + L("cool"))]
SP = KN["sticker"]
def old(n, u):
    for (a, p), (b, q) in zip(KN[n], KN[n][1:]):
        if u <= b or b == KN[n][-1][0]: return p + (q - p) * (u - a) / (b - a)
def cg(n, t):   # as v5, but any moment in time, so a shot can run slower without repeating a frame
    F_ = sorted(glob.glob(f"{B[1]}/{n}/*.jpg")); mid = os.path.isdir(f"{B[1]}/{n}_mid"); k = 30 if mid else 15; x = max(0, (t - O[n][0]) * k); i = int(x); f = x - i
    def g(j): return rd(f"{B[1]}/{n}_mid/{j:04d}.jpg") if mid and j % 2 else rd(F_[min(j // 2 if mid else j, len(F_) - 1)])
    return crisp(g(i) if f < .02 else between(g(i), g(i + 1), f))
@functools.lru_cache(8)
def rd(p): return cv2.imread(p)
V5.cg = cg
LOGO = HERE + "/../../dashboard-lights-part-2/out/motorpal-dashboard-lights-part-2-reel.mp4"; LG = []
def logo(i):
    if not LG:
        c = cv2.VideoCapture(LOGO); c.set(cv2.CAP_PROP_POS_FRAMES, 2544)
        for _ in range(160): LG.append(cv2.imencode(".png", c.read()[1], [1, 1])[1])
    return cv2.imdecode(LG[min(i, 159)], 1)
def clay(n, u):
    F_ = sorted(glob.glob(f"{CL}/{n}/*.jpg")); real = n in ("nye", "cut"); x = u * 30
    if real: f = rd(F_[min(round(x), len(F_) - 1)])
    else: j = round(x); m = f"{CL}/{n}_mid/{j:04d}.jpg"; q = lambda i: rd(F_[min(i, len(F_) - 1)]); f = q(j // 2) if j % 2 == 0 else rd(m) if os.path.exists(m) else between(q(j // 2), q(j // 2 + 1))
    f = cv2.resize(f, (W, HH), interpolation=cv2.INTER_CUBIC); f = cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.5), -.3, 0)
    if n == "nye": f = night(f, u)
    return f
rg = np.random.default_rng(4); PUFF = [(rg.uniform(.35, 2.9), rg.uniform(-60, 60), rg.uniform(.6, 1.3), rg.uniform(-40, 50)) for _ in range(26)]; yy, xx = np.mgrid[:480, :270].astype(np.float32)
NS = sum(w_ * cv2.GaussianBlur(cv2.resize(rg.random((600 // c_, 272 // c_)).astype(np.float32), (270, 600), interpolation=cv2.INTER_CUBIC), (0, 0), c_ / 4) for c_, w_ in ((60, .5), (26, .32), (11, .18))); NS = (NS - NS.min()) / np.ptp(NS)
def night(f, u):   # fireworks glow, and the smoke a string of crackers leaves behind
    s = cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32); h = np.clip(s - 130, 0, 255); g = cv2.GaussianBlur(h, (0, 0), 5) * .9 + cv2.GaussianBlur(h, (0, 0), 20) * .9; f = f.astype(np.float32); f += cv2.resize(g, (W, HH), interpolation=cv2.INTER_LINEAR)
    d = np.zeros((480, 270), np.float32)
    for q, dx, z, dr in PUFF:
        e = u - q
        if e > 0: y0 = (1450 - 800 * (q - .25) / 2.65) / 4; R_ = (22 + 26 * e) * z; d += .22 * min(1, e / .3) * np.exp(-e * .55) * np.exp(-(((xx - (835 + dx + dr * e) / 4) ** 2 + (yy - y0 + 16 * e) ** 2) / (R_ * R_)))
    d = .40 * (1 - np.exp(-.55 * d * (.25 + 1.6 * np.clip(NS[np.clip(np.arange(480) + int(u * 14), 0, 599)], .1, 1)))); d = cv2.resize(d, (W, HH), interpolation=cv2.INTER_CUBIC)[..., None]; return np.clip(f * (1 - d) + np.float32([170, 160, 158]) * d, 0, 255).astype(np.uint8)
INK, G2, AMB, RED, WHT, MNT, GLD = "#1F1B18", "#00623B", "#944900", "#8E150E", "#FFFFFF", "#39E59B", "#FFC24A"
hx = lambda c, a: tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)) + (int(255 * a),)
# shot, small line in, big line in, out, small line, big line, check number, colours, shade behind (realistic shots only)
T = [("nye", .3, .9, 4.0, "TIRED AFTER ALL THE", "CELEBRATIONS?", 0, WHT, GLD, 0), ("beach", .4, 1.2, 3.4, "ALL YOU WANT IS", "ONE CALM GETAWAY.", 0, INK, G2, 0), ("cal", .4, 1.3, 3.75, "JANUARY HAS", "TWO LONG WEEKENDS.", 0, INK, G2, 0),
     ("bootpack", 2.3, 2.45, 3.25, "DATES MARKED.", "BAGS PACKED.", 0, INK, G2, 0), ("bootpack", 3.55, 4.15, 5.8, "BUT DID ANYONE", "CHECK THE CAR?", 0, INK, RED, 0), ("go", .45, 1.6, 3.75, "FOUR QUICK CHECKS", "BEFORE YOU GO.", 0, INK, G2, 0),
     ("press", .3, .55, 1.9, "FIRST", "TYRE PRESSURE.", 1, INK, G2, 0), ("press", 2.15, 2.6, 4.4, "CHECK THEM COLD.", "BEFORE YOU DRIVE.", 1, INK, G2, 0), ("pillar_spot", .4, .9, 3.4, "YOUR NUMBER IS BY", "THE DRIVER’S DOOR.", 1, WHT, WHT, 150), ("sticker", 1.0, 2.4, 4.3, "FULL CAR?", "USE FULL LOAD.", 1, WHT, WHT, 120), ("sticker", 4.6, 4.95, 6.9, "DON’T FORGET", "THE SPARE.", 1, WHT, WHT, 190),
     ("tread", .35, .6, 2.45, "NOW LOOK AT", "THE TYRES.", 2, WHT, WHT, 190), ("tread", 2.75, 3.5, 5.1, "CUT, CRACKED OR NAILED?", "GET IT CHECKED.", 2, WHT, WHT, 190), ("bulge", .45, 1.4, 4.9, "A BULGE?", "DON’T START THE TRIP.", 2, WHT, WHT, 110),
     ("hood", 1.05, 1.2, 2.62, "NEXT", "ENGINE OIL.", 3, WHT, WHT, 0), ("bay", .45, .75, 3.9, "FIND", "THE DIPSTICK.", 3, WHT, WHT, 175), ("pull", .3, .5, 2.02, "THIS IS", "YOUR DIPSTICK.", 3, WHT, WHT, 175), ("oil", .4, 1.5, 3.3, "YOUR OIL SHOULD SIT", "BETWEEN THE MARKS.", 3, INK, G2, 0), ("oil", 3.65, 4.3, 6.5, "BELOW THE LOWER MARK?", "SORT IT BEFORE YOU GO.", 3, INK, AMB, 0),
     ("cut", .4, 1.5, 3.9, "HOW TO CHECK IT?", "FULL VIDEO COMING.", 3, WHT, MNT, 0), ("cool", .4, .65, 2.1, "LAST ONE", "COOLANT.", 4, WHT, WHT, 175), ("cool", 2.45, 2.9, 4.95, "ENGINE COLD.", "CAP CLOSED.", 4, WHT, WHT, 175), ("cool", 5.5, 5.85, 8.6, "LOOK FOR A", "SEE-THROUGH TANK.", 4, WHT, WHT, 175), ("cool", 9.2, 9.75, 12.5, "LEVEL BETWEEN", "MIN AND MAX.", 4, WHT, WHT, 90), ("cool", 12.85, 13.9, 15.75, "KEEPS DROPPING?", "GET IT CHECKED.", 4, WHT, WHT, 90),
     ("away", .55, 1.1, 5.0, "FOUR CHECKS.", "DONE.", 0, INK, G2, 0)]
T = [(ED6[n][0] + a, ED6[n][0] + a2, ED6[n][0] + b, *q) for n, a, a2, b, *q in T]
SHD = [(c[0] - .3, (T[k + 1][0] + .1 if k + 1 < len(T) and T[k + 1][0] - c[2] < 1.3 and T[k + 1][8] else c[2]), c[8]) for k, c in enumerate(T) if c[8]]
def card(im, l, h, ch, c1, c2, a, a2):
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for i in range(4 if ch else 0): x = 342 + i * 100; d.rectangle((x, 290, x + 92, 295), fill=hx("#00A86B" if c1 == INK else "#00C47F", a) if i < ch else hx(c1, (.25 if c1 == INK else .37) * a))
    spaced(d, 540, 330 + 18 * (1 - a), l, fo("Regular", 50), hx(c1, a), 7); s = 84
    while width(h, fo("ExtraBold", s), s * .05) > 900: s -= 1
    spaced(d, 540, 392 + 24 * (1 - a2), h, fo("ExtraBold", s), hx(c2, a2), s * .05); im.paste(o, (0, 0), o)
ROWS = [("TYRE PRESSURE", "Cold tyres. Number by the door."), ("TYRE CONDITION", "Look for wear, cuts and bulges."), ("ENGINE OIL", "Between the two marks."), ("COOLANT", "Engine cold. Between MIN and MAX.")]
def save(i, u):
    o = Image.new("RGBA", i.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = pop((u - .2) / .4); spaced(d, 540, 330 + 18 * (1 - k), "BEFORE YOU GO", fo("Regular", 50), hx(INK, k), 7); k = pop((u - .35) / .4); spaced(d, 540, 392 + 24 * (1 - k), "SAVE THIS.", fo("ExtraBold", 84), hx(G2, k), 4.2)
    for j, (h, l) in enumerate(ROWS): v = pop((u - .5 - .22 * j) / .4); y = 640 + 215 * j + 20 * (1 - v); d.text((392, y), h, font=fo("ExtraBold", 50), fill=hx(G2, v)); d.text((392, y + 62), l, font=fo("Medium", 36), fill=hx(INK, v))
    v = pop((u - 2.6) / .45); y = 1455 + 24 * (1 - v)
    if v > .01: d.rounded_rectangle((112, y, 968, y + 160), 28, fill=hx("#006E47", v)); d.text((540, y + 22), "NEXT: PART 2", font=fo("ExtraBold", 50), fill=hx(WHT, v), anchor="ma"); d.text((540, y + 94), "Wipers · Lights · Battery · Leaks", font=fo("SemiBold", 36), fill=hx(WHT, v), anchor="ma")
    v = pop((u - 1.5) / .4); [d.text((540, 1650 + 42 * j), q, font=fo("Medium", 31), fill=hx(INK, .85 * v), anchor="ma") for j, q in enumerate(("Basic checks only. Not sure?", "See a professional before you travel."))]; i.paste(o, (0, 0), o); return i
def shot6(n, t):
    u = t - ED6[n][0]
    if n == "tag": return logo(round(u * 30))
    if n in REAL: return V5.shot(n, old(n, min(u, L(n))))
    f = clay(n, u)
    if n == "oil":
        i = im_(f); o = Image.new("RGBA", i.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); v = pop((u - 1.9) / .4); [d.text((770, 1500 + 44 * j), q, font=fo("Medium", 33), fill=hx(INK, v), anchor="ma") for j, q in enumerate(("Marks differ between cars.", "Check your owner’s manual."))]; i.paste(o, (0, 0), o); f = cv_(i)
    if n == "save":
        f = cv_(save(im_(f), u)); e = ED6["tag"][0] - t
        if e < .3: f = (f * max(.05, e / .3)).astype(np.uint8)      # the lights go down before the logo, as in the warning light reels
    return f
def subs(f, t):
    for n, a, b, s in SAY:
        a += ED6[n][0]; b += ED6[n][0]
        if a <= t < b:
            i = im_(f); o = Image.new("RGBA", i.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); ft = fo("SemiBold", 36); Ls = [""]
            for w in s.split(): Ls.append(w) if ft.getlength(Ls[-1] + " " + w) > 800 else Ls.__setitem__(-1, (Ls[-1] + " " + w).strip())
            if len(Ls) == 2: ws = s.split(); k = min(range(1, len(ws)), key=lambda q: abs(ft.getlength(" ".join(ws[:q])) - ft.getlength(" ".join(ws[q:])))); Ls = [" ".join(ws[:k]), " ".join(ws[k:])]      # two even lines
            w = max(ft.getlength(q) for q in Ls); y = 1770; d.rounded_rectangle((540 - w / 2 - 28, y - 14, 540 + w / 2 + 28, y + 46 * len(Ls) + 10), 16, fill=(10, 10, 10, 190)); [d.text((540, y + 46 * j), q, font=ft, fill=(255, 255, 255, 255), anchor="ma") for j, q in enumerate(Ls)]; i.paste(o, (0, 0), o); return cv_(i)
    return f
def composed6(t):
    j = max(k for k, n in enumerate(NAMES) if t >= ED6[n][0] - 1e-6); n = NAMES[j]; a = ED6[n][0]; f = shot6(n, t); kind = KIND[n]; x = X[kind]
    if j and t - a < x:
        k = (t - a) / x; p = shot6(NAMES[j - 1], t)
        if kind == "soft": e = sm(k); f = (zoom(p, 1 + .05 * e) * (1 - e) + f * e).astype(np.uint8)
        else: f = mixin(p, f, k, kind)
    Lc = [c for c in T if c[0] < t < c[2] + .25]; k = max(v * sm(min(1, max(0, (t - a_) / .5))) * (1 - sm(min(1, max(0, (t - b_) / .6)))) for a_, b_, v in SHD)
    if Lc or k > .5:
        i = im_(f); shade(i, k) if k > .5 else 0
        for a_, a2, b_, l, h, ch, c1, c2, _ in Lc: z = 1 - pop((t - b_) / .25); card(i, l, h, ch, c1, c2, pop((t - a_) / .4) * z, pop((t - a2) / .4) * z)
        f = cv_(i)
    return subs(f, t) if SUBS else f
if __name__ == "__main__":
    if B[2] == "stills": os.makedirs(B[3], exist_ok=True); [cv2.imwrite(f"{B[3]}/f_{float(t):06.2f}.jpg", composed6(float(t))) for t in B[4:]]; sys.exit()
    a, b = (int(B[3]), min(int(B[4]), NF)) if len(B) > 3 else (0, NF); p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{HH}", "-r", "30", "-i", "-", "-threads", "1", "-c:v", "libx264", "-crf", "12", "-preset", "ultrafast", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p", B[2]], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(composed6(i / 30).tobytes())
    p.stdin.close(); p.wait(); print("ok", a, b)
