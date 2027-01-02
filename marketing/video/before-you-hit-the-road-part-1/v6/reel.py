"""The whole second version, picture only: clay scenes (story.py) tell the story, the realistic shots of ../v5 show where things are, and the ending is the warning light reels' own.
python3 reel.py <clay frames> <v5 frames> <out.mp4> [first last]    or    reel.py <clay> <v5> stills <dir> t t t       SUBS=1 writes the narrator's lines underneath"""
import sys, os, glob, functools; HERE = os.path.dirname(os.path.abspath(__file__)); B = sys.argv[1:]; sys.argv = ["x", B[1]]; sys.path.insert(0, HERE + "/../v5")
import film as V5; import clock as C5; sys.path.insert(0, HERE); import timeline as TL
from film import *; from timeline import span, NAMES, KIND, X, SAY
r = C5.r; CL = B[0]; TOT = TL.TOTAL; NF = round(TOT * 30); SUBS = os.environ.get("SUBS"); ED6 = {n: span(n) for n in NAMES}
REAL = {"pillar_spot", "sticker", "tread", "bulge", "bay", "pull", "cool"}; O = V5.ED; L = lambda n: TL.warp(n, ED6[n][1] - ED6[n][0])      # the shot's length in scene time
KN = {n: [(0, O[n][0]), (L(n), O[n][1] - .03)] for n in REAL}                                     # time in the new shot -> time in the old film
KN["tread"] = [(0, O["tread"][0]), (L("tread"), r(27.6))]; KN["bay"] = [(0, r(40.15)), (1.5, r(41.55)), (2.1, r(43.3)), (L("bay"), r(46.3))]; KN["cool"] = [(a_, r(b_)) for a_, b_ in TL.COOL]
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
        for _ in range(160): LG.append(cv2.imencode(".png", c.read()[1])[1])
    return cv2.imdecode(LG[min(i, 159)], 1)
def clay(n, u):
    v = u; u = TL.warp(n, u); v = u if os.environ.get("OLD") else v      # OLD=1: a rough cut with frames rendered before the voice
    F_ = sorted(glob.glob(f"{CL}/{n}/*.jpg")); real = n in ("nye", "heat", "grooves", "wipe"); x = v * 30
    if real: f = rd(F_[min(round(x), len(F_) - 1)])
    else: j = round(x); m = f"{CL}/{n}_mid/{j:04d}.jpg"; q = lambda i: rd(F_[min(i, len(F_) - 1)]); f = q(j // 2) if j % 2 == 0 else rd(m) if os.path.exists(m) else between(q(j // 2), q(j // 2 + 1))
    f = cv2.resize(f, (W, HH), interpolation=cv2.INTER_CUBIC); f = cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.5), -.3, 0)
    if n == "wipe": f = cv2.warpAffine(f, np.float32([[1, 0, 0], [0, 1, 84]]), (W, HH), borderMode=cv2.BORDER_REFLECT)      # the handle stays clear of the words
    if n == "nye": f = night(f, u)
    if n == "heat" and u > 5.0: f = smoke(f.astype(np.float32), u, STEAM, 40, (250, 250, 250), .62)      # it boils over
    return f
rg = np.random.default_rng(4); PUFF = [(rg.uniform(.35, 2.9), rg.uniform(-60, 60), rg.uniform(.6, 1.3), rg.uniform(-40, 50)) for _ in range(26)]; yy, xx = np.mgrid[:480, :270].astype(np.float32)
NS = sum(w_ * cv2.GaussianBlur(cv2.resize(rg.random((600 // c_, 272 // c_)).astype(np.float32), (270, 600), interpolation=cv2.INTER_CUBIC), (0, 0), c_ / 4) for c_, w_ in ((60, .5), (26, .32), (11, .18))); NS = (NS - NS.min()) / np.ptp(NS)
def night(f, u):   # fireworks glow, and the smoke a string of crackers leaves behind
    s = cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32); h = np.clip(s - 130, 0, 255) * (1 - .8 * np.clip((s[..., 2:] - s[..., 1:2]) / 90, 0, 1) * np.clip((s[..., :1] - s[..., 1:2]) / 60, 0, 1)); g = cv2.GaussianBlur(h, (0, 0), 5) * .9 + cv2.GaussianBlur(h, (0, 0), 20) * .9; f = f.astype(np.float32); f += cv2.resize(g, (W, HH), interpolation=cv2.INTER_LINEAR)
    return smoke(f, u, [(q, 835 + dx, 1450 - 800 * (q - .25) / 2.65, z, dr) for q, dx, z, dr in PUFF], 16, (170, 160, 158), .40)
STEAM = [(5.0 + 2.4 * i / 20, 300 + rg.uniform(-120, 120), 930, rg.uniform(.5, 1.0), rg.uniform(-60, 90)) for i in range(20)]
def smoke(f, u, P, rise, col, most):
    d = np.zeros((480, 270), np.float32)
    for q, x0, y0, z, dr in P:
        e = u - q
        if e > 0: R_ = (22 + 26 * e) * z; d += .22 * min(1, e / .3) * np.exp(-e * .55) * np.exp(-(((xx - (x0 + dr * e) / 4) ** 2 + (yy - y0 / 4 + rise * e) ** 2) / (R_ * R_)))
    d = most * (1 - np.exp(-.55 * (1 if rise < 20 else 2.2) * d * (.25 + 1.6 * np.clip(NS[np.clip(np.arange(480) + int(u * rise * .9), 0, 599)], .1, 1)))); d = cv2.resize(d, (W, HH), interpolation=cv2.INTER_CUBIC)[..., None]; return np.clip(f * (1 - d) + np.float32(col) * d, 0, 255).astype(np.uint8)
INK, G2, AMB, RED, WHT, MNT, GLD = "#1F1B18", "#00623B", "#944900", "#8E150E", "#FFFFFF", "#39E59B", "#FFC24A"
hx = lambda c, a: tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)) + (int(255 * a),)
# shot, small line in, big line in, out, small line, big line, check number, colours, shade behind (realistic shots only)
T = [("nye", .3, .9, 4.0, "TIRED AFTER ALL THE", "CELEBRATIONS?", 0, WHT, GLD, 0), ("beach", .4, 1.2, 3.4, "SOUNDS LIKE YOU NEED", "A CALM GETAWAY.", 0, INK, G2, 0), ("cal", .4, 1.3, 3.75, "JANUARY HAS", "TWO LONG WEEKENDS.", 0, INK, G2, 0),
     ("bootpack", 2.3, 2.45, 3.25, "DATES MARKED.", "BAGS PACKED.", 0, INK, G2, 0), ("bootpack", 3.55, 4.15, 5.8, "BUT DID ANYONE", "CHECK THE CAR?", 0, INK, RED, 0), ("go", .45, 1.6, 3.75, "FOUR QUICK CHECKS", "BEFORE YOU GO.", 0, INK, G2, 0),
     ("press", .3, .5, 1.6, "FIRST", "TYRE PRESSURE.", 1, INK, G2, 0), ("press", 1.9, 2.5, 3.75, "TOO LOW?", "IT CAN BURST.", 1, INK, RED, 0), ("press", 4.15, 4.6, 7.4, "CHECK THEM COLD.", "BEFORE YOU DRIVE.", 1, INK, G2, 0), ("pillar_spot", .4, .9, 3.4, "YOUR NUMBER IS BY", "THE DRIVER’S DOOR.", 1, WHT, WHT, 150), ("sticker", .45, 1.5, 3.2, "FULL CAR?", "USE FULL LOAD.", 1, WHT, WHT, 120), ("sticker", 3.5, 3.85, 5.5, "DON’T FORGET", "THE SPARE.", 1, WHT, WHT, 190),
     ("tread", .35, .55, 2.25, "NOW LOOK AT", "THE TYRES.", 2, WHT, WHT, 190), ("grooves", .45, 1.7, 3.55, "GROOVES CLEAR THE WATER.", "GRIP IN THE RAIN.", 2, INK, G2, 0), ("grooves", 3.95, 5.4, 7.1, "WORN DOWN TO THE BARS?", "TIME FOR NEW TYRES.", 2, INK, AMB, 0), ("bulge", .45, 1.4, 4.7, "A BULGE?", "DON’T START THE TRIP.", 2, WHT, WHT, 110),
     ("engine", .4, .6, 1.5, "NEXT", "ENGINE OIL.", 3, WHT, MNT, 0), ("engine", 1.8, 2.4, 3.5, "IT KEEPS THE PARTS", "SLIDING SMOOTHLY.", 3, WHT, MNT, 0), ("engine", 3.85, 4.9, 6.8, "RUNNING TOO LOW", "DAMAGES THE ENGINE.", 3, WHT, GLD, 0),
     ("hood", 1.05, 1.5, 3.2, "ENGINE OFF AND COLD.", "ON LEVEL GROUND.", 3, WHT, WHT, 0), ("bay", .45, .75, 4.0, "FIND", "THE DIPSTICK.", 3, WHT, WHT, 175), ("pull", .25, .35, 1.85, "STEP 1", "REMOVE THE DIPSTICK.", 3, WHT, WHT, 175),
     ("wipe", .35, .45, 2.1, "STEP 2", "CLEAN IT WITH A CLOTH.", 3, INK, G2, 0), ("wipe", 2.35, 2.45, 3.7, "STEP 3", "RETURN IT TO ITS PLACE.", 3, INK, G2, 0), ("wipe", 3.95, 4.05, 5.8, "STEP 4", "TAKE YOUR READING.", 3, INK, G2, 0),
     ("oil", .5, 1.5, 3.85, "YOUR OIL SHOULD SIT", "BETWEEN THE MARKS.", 3, INK, G2, 0), ("oil", 4.2, 4.9, 7.2, "BELOW THE LOWER MARK?", "TOP UP BEFORE YOU GO.", 3, INK, AMB, 0), ("hue", .45, 1.7, 4.45, "THE COLOUR TELLS YOU TOO.", "VIDEO COMING SOON.", 3, INK, G2, 0),
     ("heat", .4, .6, 1.5, "LAST ONE", "COOLANT.", 4, INK, G2, 0), ("heat", 1.8, 2.2, 3.6, "IT CARRIES", "THE HEAT AWAY.", 4, INK, G2, 0), ("heat", 3.9, 4.8, 7.0, "RUNNING LOW?", "IT CAN OVERHEAT.", 4, INK, RED, 0),
     ("cool", .5, .9, 2.95, "ENGINE COLD.", "CAP CLOSED.", 4, WHT, WHT, 175), ("cool", 3.3, 3.65, 6.1, "LOOK FOR A", "SEE-THROUGH TANK.", 4, WHT, WHT, 175), ("cool", 6.75, 7.3, 10.9, "LEVEL BETWEEN", "MIN AND MAX.", 4, WHT, WHT, 90), ("cool", 11.3, 13.2, 15.2, "KEEPS DROPPING?", "GET IT CHECKED.", 4, WHT, WHT, 90),
     ("away", .55, 1.1, 5.0, "FOUR CHECKS.", "DONE.", 0, INK, G2, 0)]
T = [(ED6[n][0] + TL.inv(n, a), ED6[n][0] + TL.inv(n, a2), ED6[n][0] + TL.inv(n, b), *q) for n, a, a2, b, *q in T]
SHD = [(c[0] - .3, (T[k + 1][0] + .1 if k + 1 < len(T) and T[k + 1][0] - c[2] < 1.3 and T[k + 1][8] else c[2]), c[8]) for k, c in enumerate(T) if c[8]]
def card(im, l, h, ch, c1, c2, a, a2):
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for i in range(4 if ch else 0): x = 342 + i * 100; d.rectangle((x, 290, x + 92, 295), fill=hx("#00A86B" if c1 == INK else "#00C47F", a) if i < ch else hx(c1, (.25 if c1 == INK else .37) * a))
    spaced(d, 540, 330 + 18 * (1 - a), l, fo("Regular", 50), hx(c1, a), 7); s = 84
    while width(h, fo("ExtraBold", s), s * .05) > 900: s -= 1
    spaced(d, 540, 392 + 24 * (1 - a2), h, fo("ExtraBold", s), hx(c2, a2), s * .05); im.paste(o, (0, 0), o)
def save(i, u):   # four names, one line about what comes next, and room around them
    o = Image.new("RGBA", i.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = pop((u - .2) / .4); spaced(d, 540, 330 + 18 * (1 - k), "BEFORE YOU GO", fo("Regular", 50), hx(INK, k), 7); k = pop((u - .35) / .4); spaced(d, 540, 392 + 24 * (1 - k), "SAVE THIS.", fo("ExtraBold", 84), hx(G2, k), 4.2)
    for j, h in enumerate(("Tyre pressure", "Tyre condition", "Engine oil", "Coolant")): v = pop((u - .5 - .28 * j) / .4); d.text((420, 718 + 226 * j + 20 * (1 - v)), h, font=fo("Bold", 62), fill=hx(INK, v), anchor="lm")
    v = pop((u - 2.1) / .45); d.text((540, 1590 + 20 * (1 - v)), "Part 2 is next.", font=fo("SemiBold", 46), fill=hx(G2, v), anchor="ma"); i.paste(o, (0, 0), o); return i
def note(f, L_, v, x=770, y=1500):
    if v < .01: return f
    i = im_(f); o = Image.new("RGBA", i.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); [d.text((x, y + 44 * j), q, font=fo("Medium", 33), fill=hx(INK, v), anchor="ma") for j, q in enumerate(L_)]; i.paste(o, (0, 0), o); return cv_(i)
def shot6(n, t):
    u = t - ED6[n][0]
    if n == "tag": return logo(round(u * 30))
    if n in REAL: return V5.shot(n, old(n, min(TL.warp(n, u), L(n))))
    f = clay(n, u); u = TL.warp(n, u)
    if n == "oil": f = note(note(f, ("Marks differ between cars.", "Check your owner’s manual."), show(u, 1.9, 4.0)), ("Use the oil your", "owner’s manual says."), pop((u - 4.5) / .4))
    if n == "go": f = note(f, ("Basic checks only. Not sure? Ask a mechanic.",), pop((u - 1.9) / .4), 540, 1560)
    if n == "save":
        f = cv_(save(im_(f), u)); e = ED6["tag"][0] - t
        if e < .3: f = (f * max(.05, e / .3)).astype(np.uint8)      # the lights go down before the logo, as in the warning light reels
    return f
def subs(f, t):
    for a, b, s in SAY:
        if a <= t < b:
            i = im_(f); o = Image.new("RGBA", i.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); ft = fo("SemiBold", 36); Ls = [""]
            for w in s.split(): Ls.append(w) if ft.getlength(Ls[-1] + " " + w) > 800 else Ls.__setitem__(-1, (Ls[-1] + " " + w).strip())
            if len(Ls) == 2: ws = s.split(); k = min(range(1, len(ws)), key=lambda q: abs(ft.getlength(" ".join(ws[:q])) - ft.getlength(" ".join(ws[q:])))); Ls = [" ".join(ws[:k]), " ".join(ws[k:])]      # two even lines
            w = max(ft.getlength(q) for q in Ls); y = 1770; d.rounded_rectangle((540 - w / 2 - 28, y - 14, 540 + w / 2 + 28, y + 46 * len(Ls) + 10), 16, fill=(10, 10, 10, 190)); [d.text((540, y + 46 * j), q, font=ft, fill=(255, 255, 255, 255), anchor="ma") for j, q in enumerate(Ls)]; i.paste(o, (0, 0), o); return cv_(i)
    return f
def composed6(t):
    j = max(k for k, n in enumerate(NAMES) if t >= ED6[n][0] - 1e-6); n = NAMES[j]; a = ED6[n][0]; f = shot6(n, t); kind = KIND[n]; x = X[kind]
    if j and x and t - a < x:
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
