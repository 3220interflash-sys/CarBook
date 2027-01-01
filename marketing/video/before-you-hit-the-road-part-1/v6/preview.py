"""A silent-voice preview of the new opening and the oil scene. python3 preview.py <frames> <out.mp4>"""
import sys; FR, OUT = sys.argv[1:3]; sys.path.insert(0, __file__.rsplit("/", 1)[0] + "/../v5" if "/" in __file__ else "../v5"); sys.argv = ["x"]
from music import *; import cv2, glob
from PIL import Image, ImageDraw; from flow import between
import importlib.util as iu, builtins
from PIL import ImageFont
FD = H + "/../../dashboard-lights-part-2/assets/fonts/plus-jakarta-sans/PlusJakartaSans-"; fo = lambda w, s: ImageFont.truetype(FD + w + ".ttf", s)
SC = [("party", 0, 4.4), ("beach", 4.0, 3.6), ("cal", 7.2, 4.4), ("bootpack", 11.2, 5.0), ("oil", 15.8, 5.0)]; TOT = 20.8; X = .4
K, GR, AM = "#1F1B18", "#00623B", "#944900"
W = [(.25, .95, 3.8, "TIRED AFTER ALL THE", "CELEBRATIONS?", K, AM), (4.4, 5.1, 7.0, "ALL YOU WANT IS", "ONE CALM GETAWAY.", K, GR), (7.6, 8.5, 11.0, "JANUARY HAS", "TWO LONG WEEKENDS.", K, GR), (12.68, 12.85, 13.8, "DATES MARKED.", "BAGS PACKED.", K, GR), (14.05, 14.5, 15.75, "BUT DID ANYONE", "CHECK THE CAR?", K, "#8E150E"), (16.1, 17.7, 20.7, "YOUR OIL SHOULD SIT", "BETWEEN THE MARKS.", K, GR)]
def tx(d, y, s, f, c, tr, a):
    w = sum(f.getlength(q) + tr for q in s) - tr; x = 540 - w / 2; c = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (int(255 * a),)
    for q in s: d.text((x, y), q, font=f, fill=c); x += f.getlength(q) + tr
pop = lambda u: 1 - (1 - min(1, max(0, u))) ** 3; raw = {}
def fr(n, t):
    L = raw.setdefault(n, sorted(glob.glob(f"{FR}/{n}/*.jpg"))); j = round(t * 30); rd = lambda i: cv2.imread(L[min(i, len(L) - 1)]); m = f"{FR}/{n}_mid/{j:04d}.jpg"
    if j % 2 and os.path.exists(m): return cv2.imread(m)      # quick movements get real in-between frames
    return rd(j // 2) if j % 2 == 0 else between(rd(j // 2), rd(j // 2 + 1))
def frame(t):
    k = max(i for i, s in enumerate(SC) if t >= s[1] - 1e-6); n, a, d = SC[k]; f = fr(n, t - a)
    if k and t - a < X: u = (t - a) / X; u = u * u * (3 - 2 * u); f = cv2.addWeighted(f, u, fr(SC[k - 1][0], t - SC[k - 1][1]), 1 - u, 0)
    im = Image.fromarray(cv2.resize(f, (1080, 1920), interpolation=cv2.INTER_CUBIC)[..., ::-1]); o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for a, a2, b, l, h, c1, c2 in W:
        if a < t < b + .25:
            z = 1 - pop((t - b) / .25); v, v2 = pop((t - a) / .35), pop((t - a2) / .35); tx(d, 330 + 20 * (1 - v), l, fo("Regular", 50), c1, 7, v * z); s = 84
            while sum(fo("ExtraBold", s).getlength(q) + s * .05 for q in h) > 900: s -= 1
            tx(d, 392 + 26 * (1 - v2), h, fo("ExtraBold", s), c2, s * .05, v2 * z)
    im.paste(o, (0, 0), o); return np.array(im)[..., ::-1]
def sound(p):
    n = int(TOT * SR); mu = np.zeros((n, 2)); fx = np.zeros((n, 2)); C = lambda t, s, g, p=0: place(fx, s, t, g, p)
    b = party_band(3.5, 2.0); b = np.stack([lowpass(b[:, c], 2600) for c in (0, 1)], 1); mu[:len(b)] += b * .8
    for q, g, p_ in ((.05, .30, -.5), (.55, .22, .6), (1.15, .26, .1), (1.75, .12, -.3)): C(q, popper(), g, p_)
    C(2.25, whoosh_syn(.5, 500, 2500), .06); C(2.95, blower(), .10, .2)
    C(4.0, waves(3.8), .26); C(4.7, bird(), .035, .6); C(6.0, bird(3300), .03, -.5)
    for i, (q, m) in enumerate(((4.3, 60), (4.57, 64), (4.84, 67), (5.11, 72), (5.9, 65), (6.17, 69), (6.44, 72), (6.71, 77))): place(mu, pluck(m, 1.8, .4), q, .30, -.2 + .1 * (i % 4))
    place(mu, bass(36, 1.5), 4.3, .22); place(mu, bass(41, 1.3), 5.9, .22)
    bt = .54; stop = 11.2 + 1.75 + .34; groove(mu, 7.2, stop, bt, tune=1)
    C(7.2 + .9, marker(), .20, .2); C(7.2 + 1.9, marker(), .20, .2)
    for i, q in enumerate((.1, .38, .66, .94, 1.2)): C(11.2 + q + .33, bag(1 if i < 2 else .6), .26, -.3 + .15 * i)
    C(11.2 + 1.75, whoosh_syn(.36, 250, 1500), .12); C(stop - .02, lowpass(clunk(), 900), .75); C(stop, lowpass(thump(), 200), .25); C(stop + .30, relay(0), .3)
    for q, m in ((13.75, 55), (14.02, 55), (14.35, 54)): place(mu, pluck(m, .5, .3, .97), q, .42)                                    # nobody answers
    C(14.9, bird(2200), .03, .7); groove(mu, 15.8, TOT + .5, bt, tune=.9, start=2)
    C(16.6, gurgle(1.5), .16); C(15.8, whoosh_syn(.5, 300, 2400), .08); C(17.95, tone(((1047, 1), (2093, .3)), .7, 6), .13); C(18.05, tone(((1568, 1), (3136, .2)), .8, 6), .10)
    mu = room(mu); x = (mu * .55 + fx * 1.0); x *= np.minimum(1, (TOT - np.arange(n) / SR) / .8)[:, None]; sf.write(p + ".raw.wav", x / max(1, np.abs(x).max()), SR); print(loudnorm(p + ".raw.wav", p)); os.remove(p + ".raw.wav")
if __name__ == "__main__":
    sound(OUT + ".wav")
    if glob.glob(FR + "/oil/*.jpg"):
        q = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-", "-i", OUT + ".wav", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
        for i in range(round(TOT * 30)): q.stdin.write(frame(i / 30).astype(np.uint8).tobytes())
        q.stdin.close(); q.wait(); os.remove(OUT + ".wav")
