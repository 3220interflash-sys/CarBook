"""Soundtrack of the second version, without the narrator (only the recorded logo line). python3 sound.py <out.wav>"""
from music import *; from timeline import ST, TOTAL, KIND, NAMES, SHOTS, COOL, span
import math
OUT = sys.argv[1]; n = int(round(TOTAL * SR)); mu = np.zeros((n + 3 * SR, 2)); fx = np.zeros((n + 3 * SR, 2)); C = lambda t, s, g, p=0: place(fx, s, t, g, p); L = {k: b - a for k in NAMES for a, b in (span(k),)}
def wav(f, a=0, d=None, fi=.02, fo=.3):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ss", str(a), *(["-t", str(d)] if d else []), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float).copy(); m = len(x); t = np.arange(m) / SR; return x * (np.minimum(1, t / fi) * np.minimum(1, (m / SR - t) / fo))[:, None]
def put2(buf, x, t, g): i = int(t * SR); j = max(0, -i); i = max(0, i); k = min(len(x) - j, len(buf) - i); buf[i:i + k] += x[j:j + k] * g
SF = H + "/../assets/sfx/"; rnd = lambda i, q=1: (math.sin(i * 12.9898 * q + 4.1) * 43758.5453) % 1
# ---- New Year's Eve: each cracker in the picture is heard; the same times as nye() in story.py
last, BT, t_ = 2.9, [], .25
for k in range(22): BT.append(t_); t_ += (last - .25) / 22 * (.35 + 1.3 * rnd(k, 6))
BT = [.25 + (b - .25) * (last - .25) / (BT[-1] - .25) for b in BT]
def crack(k): t = t_arr(.32); x = rng.standard_normal(len(t)); return (bandpass(x, 900, 9000) * np.exp(-t * 95) * 1.3 + bandpass(x, 250, 1400) * np.exp(-t * 32) * .8 + np.sin(2 * np.pi * 95 * t) * np.exp(-t * 45) * .8) * (.7 + .5 * rnd(k, 3))
for k, b in enumerate(BT): C(b, crack(k), .34, .45); C(b + .07, lowpass(crack(k), 1800), .08, -.6)
put2(fx, wav(SF + "fireworks-near.ogg", .3, 3.7, .01, 1.2), 0, .30)
for q, p in ((-.28, -.5), (.45, .2), (1.05, -.6), (1.60, 0), (2.20, -.5), (2.60, .1)): C(max(0, q), lowpass(popper(), 900), .34, p); (C(q - .55, np.sin(2 * np.pi * np.cumsum(np.linspace(700, 1900, int(.5 * SR))) / SR) * np.sin(np.pi * np.linspace(0, 1, int(.5 * SR))) ** 2, .022, p) if q > .5 else 0)
b = party_band(3.6, 2.5); put2(mu, np.stack([lowpass(b[:, c], 2200) for c in (0, 1)], 1), 0, .42); C(3.45, blower(.75), .07, .2)
# ---- the getaway: a real sea, real birds, four slow notes
a = ST["beach"]; put2(fx, wav(SF + "sea.ogg", 0, L["beach"] + .2, .5, .7), a, .42); put2(fx, wav(SF + "birds.ogg", 0, 3.3, .3, .8), a + .4, .07)
for i, (q, m) in enumerate(((.25, 60), (.52, 64), (.79, 67), (1.06, 72), (1.75, 65), (2.02, 69), (2.29, 72), (2.56, 77))): place(mu, pluck(m, 1.8, .4), a + q, .32, -.2 + .1 * (i % 4))
place(mu, bass(36, 1.4), a + .25, .2); place(mu, bass(41, 1.2), a + 1.75, .2)
# ---- dates and bags: the tune starts, and stops dead when the boot will not shut
a, z_ = ST["cal"], ST["bootpack"]; stop = z_ + 2.75 + .34; bars = round((stop - a) / 2.16); groove(mu, a, stop, (stop - a) / bars / 4, tune=1)
C(a + .9, marker(), .22, .2); C(a + 1.9, marker(), .22, .2)
for i, q in enumerate((.15, .55, .95, 1.35, 1.75)): C(z_ + q + .33, bag(1 if i < 2 else .6), .28, -.3 + .15 * i)
C(z_ + 2.75, whoosh_syn(.36, 250, 1500), .12); C(stop - .02, lowpass(clunk(), 900), .8); C(stop, lowpass(thump(), 200), .25); C(stop + .28, relay(0), .3)
for q, m in ((3.75, 55), (4.02, 55), (4.35, 54)): place(mu, pluck(m, .6, .3, .97), z_ + q, .42)
C(z_ + 4.95, bird(2200), .03, .7)
# ---- from here one steady pulse that lands exactly on the logo
a, e = ST["go"], ST["tag"]; NB = 47; bar = (e - a) / NB; at = lambda t: [k for k in NAMES if t >= ST[k] - .6][-1]
MO = {"go": (1, 1, 1), "press": (.9, .8, .0), "pillar_spot": (.9, .8, .6), "sticker": (.9, .8, 0), "tread": (.85, .7, .5), "bulge": (.6, 0, 0), "hood": (1, 1, .8), "bay": (.9, .8, .5), "pull": (.9, .8, 0), "grooves": (.85, .7, .5), "engine": (1, .9, 0), "wipe": (.9, .9, .7), "oil": (.85, .8, 0), "hue": (.9, .6, .6), "heat": (.9, .8, 0), "cool": (.85, .7, 0), "away": (1, 1, 1), "save": (.9, .9, .7)}
for k in range(NB):
    t = a + k * bar; s = at(t); u, pc, tu = MO[s]; low = .8
    if s == "cool": q = t - ST["cool"]; tu = .5 if 5 < q < 10 else 0; pc = .25 if q > 10.8 else pc
    groove(mu, t, t + bar, bar / 4, u, pc, tu, low, 1 if s == "bulge" else k + 1)
# ---- changes of shot, and what you see you hear
for nme, _, kd in SHOTS[1:-1]:
    t = ST[nme]; C(t - .1, whoosh_syn(.6, 300, 3600), .13) if kd in ("whip", "whipup") else C(t - .1, whoosh_syn(.75, 180, 1700), .11) if kd in ("push", "iris") else None
pin = lambda t, p=0: (C(t, relay(), .28, p), C(t + .01, tone(((784, 1), (1568, .25)), .45, 8), .10, p)); up = lambda t: [C(t + .09 * i, tone(((f, 1), (2 * f, .25)), .7, 6), .11, .2 * i) for i, f in enumerate((1047, 1319, 1568))]; no = lambda t: [C(t + .16 * i, tone(((f, 1), (f * 1.5, .3)), .55, 6), .13) for i, f in enumerate((392, 330))]
T = lambda k, d: ST[k] + d
def horn(d=.11): t = t_arr(d); return lowpass(np.sign(np.sin(2 * np.pi * 415 * t)) + np.sign(np.sin(2 * np.pi * 523 * t)), 2600) * np.minimum(1, t / .008) * np.minimum(1, (d - t) / .02)
C(T("go", .5), horn(), .09); C(T("go", .70), horn(.2), .09); C(T("go", .5), lowpass(thump(), 220), .2)
hiss = lambda d: bandpass(rng.standard_normal(int(d * SR)), 2500, 9000) * np.exp(-t_arr(d)[:int(d * SR)] * 7)
C(T("press", .35), lowpass(clunk(), 1400), .4); no(T("press", 1.95)); C(T("press", 3.9), hiss(.9), .11); [C(T("press", 3.95 + .055 * i * (1 + .05 * i)), relay(), .10 + .01 * i) for i in range(10)]; up(T("press", 4.8))
C(T("pillar_spot", .3), relay(0), .4, .2); C(T("pillar_spot", .37), lowpass(clunk(), 900), .4, .2); pin(T("pillar_spot", .95)); pin(T("sticker", 1.9)); pin(T("sticker", 3.8)); pin(T("tread", .4))
C(ST["grooves"] + .1, rec("rain", 3.6, 1, fi=.3, fo=.9), .30); [C(T("grooves", .5 + .31 * i), tone(((900 + 220 * (i % 3), 1),), .12, 26), .05, -.3 + .3 * (i % 3)) for i in range(9)]; C(T("grooves", 4.2), whoosh_syn(1.2, 900, 200), .06); no(T("grooves", 5.3)); C(T("bulge", .75), lowpass(thump(), 200), .4); no(T("bulge", .8))
C(ST["engine"], rec("car-idle", 4.0, .3, 1.15, fi=.3, fo=.9), .16); C(ST["engine"] + 3.5, rec("engine-down", 2.6, 0, fo=.8), .14); no(T("engine", 4.7)); C(T("engine", 5.2), hiss(1.4), .05)
C(T("hood", .25), relay(0), .45); C(T("hood", .33), lowpass(clunk(), 800), .45); C(T("hood", .4), whoosh_syn(.9, 200, 900), .10); C(T("hood", 1.33), lowpass(clunk(), 1000), .32); pin(T("bay", 2.1)); C(T("pull", .25), whoosh_syn(.5, 900, 5000), .08); pin(T("pull", .3))
rub = lambda d: bandpass(rng.standard_normal(int(d * SR)), 700, 3200) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** .6 * (.7 + .3 * np.sin(2 * np.pi * 5 * np.arange(int(d * SR)) / SR))
pin(T("wipe", .4)); C(T("wipe", .6), rub(1.1), .13); pin(T("wipe", 2.1)); C(T("wipe", 2.05), whoosh_syn(.85, 2400, 500), .09); C(T("wipe", 2.92), lowpass(clunk(), 1200), .42); pin(T("wipe", 3.55)); C(T("wipe", 3.5), whoosh_syn(.9, 500, 2600), .09)
C(T("oil", .5), gurgle(1.3), .17); up(T("oil", 1.75)); C(T("oil", 4.1), gurgle(.8), .11); no(T("oil", 4.75)); [C(T("hue", .4 + .87 * i), glass(hz(84 - 3 * i)), .10, -.2 + .2 * i) for i in range(3)]
[C(T("heat", .3 + .95 * i), lowpass(gurgle(.9), 2400), .15) for i in range(4)]; no(T("heat", 4.6)); C(T("heat", 5.0), bandpass(rng.standard_normal(int(2.3 * SR)), 2200, 9000) * np.sin(np.pi * np.linspace(0, 1, int(2.3 * SR))) ** .7, .05)
def nc(v):   # a moment in the first version's recording -> now
    for (a_, p_), (b_, q_) in zip(COOL, COOL[1:]):
        if v <= q_: return ST["cool"] + a_ + (b_ - a_) * (v - p_) / (q_ - p_)
pin(nc(62.7), .2); C(nc(63.6), tone(((392, 1), (784, .2)), .4, 8), .10, -.2); C(nc(65.5), gurgle(1.1), .13); up(nc(66.3)); pin(nc(67.35)); u = t_arr(2.4); C(nc(69.26), np.sin(2 * np.pi * np.cumsum(520 * 2 ** (-.9 * u / 2.4)) / SR) * np.sin(np.pi * u / 2.4) ** 1.2, .06); no(nc(70.6))
w = L["away"]; C(ST["away"], rec("car-idle", w, .3, np.linspace(1.0, 1.55, 20), fi=.3, fo=1.4), .17); C(ST["away"], rec("wind", w, 1.5, fi=.3, fo=1), .05); C(T("away", 1.1), horn(), .07, .2); C(T("away", 1.28), horn(.16), .07, .2); put2(fx, wav(SF + "birds.ogg", 0, 4.5, .3, .8), T("away", .3), .05)
for i in range(4): pin(T("save", .45 + .28 * i), -.3 + .2 * i)
up(T("save", 2.1)); C(T("save", 4.25), whoosh_syn(.4, 1500, 200), .10)
mu = room(mu); x = mu[:n] * .55 + fx[:n]; i0 = int(ST["tag"] * SR); f = 1 + .55 * np.clip((ST["beach"] + .2 - np.arange(n) / SR) / .5, 0, 1); k = int(.35 * SR); f[i0 - int(.1 * SR):i0 - int(.1 * SR) + k] = np.linspace(1, 0, k); f[i0 - int(.1 * SR) + k:] = 0; x = x[:i0 + int(.3 * SR)] * f[:i0 + int(.3 * SR), None]; sf.write(OUT + ".raw.wav", x / max(1, np.abs(x).max()), SR); print("in", loudnorm(OUT + ".raw.wav", OUT + ".a.wav")["input_i"])
x, _ = sf.read(OUT + ".a.wav"); y = np.zeros((n, 2)); y[:min(n, len(x))] += x[:n]; put2(y, wav(H + "/../../dashboard-lights-part-2/out/motorpal-dashboard-lights-part-2-reel.mp4", 2540 / 30, None, .12, .25), ST["tag"] - 4 / 30, 1); sf.write(OUT, np.clip(y, -.98, .98), SR); [os.remove(OUT + q) for q in (".raw.wav", ".a.wav")]
