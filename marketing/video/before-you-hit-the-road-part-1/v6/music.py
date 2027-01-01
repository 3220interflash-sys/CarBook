"""The road trip tune: plucked ukulele, claps, hand drum, upright bass and a whistle. All made here, nothing bought. Imported by preview.py (and later the film)."""
import os, sys, types, subprocess, numpy as np, soundfile as sf
from scipy.signal import lfilter
H = os.path.dirname(os.path.abspath(__file__)); SRC = H + "/../../dashboard-lights-part-2/tools/build_audio.py"; src = open(SRC).read()
def kit(total):   # the instruments and recordings of the warning light reels
    tm = types.ModuleType("timing"); tm.SCHED = {}; tm.TOTAL = total; tm.S = tm.L = tm.E = tm.FLASH = None; tm.shots = lambda: []; sys.modules["timing"] = tm
    G = {"__file__": SRC}; exec(src[:src.index("# section: start")], G); exec(src[src.index("def whoosh_syn"):src.index("light = lambda")], G); exec("def glass" + src.split("def glass")[1].split("\n")[0], G); exec(src[src.index("def loudnorm"):src.index("m = loudnorm(")], G); G["L_"] = {n: G["load"](n) for n in ("impact-bass-1", "click", "ping")}; return G
G = kit(95); globals().update({k: G[k] for k in ("SR", "rng", "t_arr", "lowpass", "bandpass", "smooth", "place", "hz", "sub", "rec", "whoosh_syn", "relay", "tone", "thump", "clunk", "gurgle", "chime", "glass", "loudnorm")})
def pluck(m, d=1.1, bright=.5, damp=.994):   # a nylon string: a burst of noise going round and round, losing its top
    f = hz(m); N = SR / f; n = int(N - .5); fr = N - .5 - n; x = np.zeros(int(d * SR)); b = rng.uniform(-1, 1, n); b = smooth(b, 2 + int((1 - bright) * 9)); x[:n] = b / (np.abs(b).max() + 1e-9); a = np.zeros(n + 3); a[0] = 1; g = damp; a[n] -= g * .5 * (1 - fr); a[n + 1] -= g * .5; a[n + 2] -= g * .5 * fr
    y = lfilter([1], a, x); t = np.arange(len(y)) / SR; body = bandpass(y, 180, 700) * .7 + y; return body * np.minimum(1, t / .001) * np.minimum(1, (d - t) / .06) * .5
def strum(ch, up=0, v=1, d=.9): L = int((d + .06) * SR); o = np.zeros(L); [o.__setitem__(slice(k, k + len(p)), o[k:k + len(p)] + p * (1 - .1 * i) * v) for i, m in enumerate(ch[::-1] if up else ch) for k, p in ((int((.011 if not up else .008) * i * SR), pluck(m, d, .75 if up else .55)),)]; return o
def clap():
    t = t_arr(.22); o = np.zeros_like(t)
    for q, a in ((0, .6), (.011, .7), (.023, 1)): u = t - q; o += np.where(u >= 0, np.exp(-np.maximum(u, 0) * (55 if a == 1 else 260)) * a, 0) * rng.standard_normal(len(t))
    return bandpass(o, 750, 3800)
def shaker(v=1): t = t_arr(.09); return bandpass(rng.standard_normal(len(t)), 5200, 12000) * np.sin(np.pi * np.minimum(1, t / .09)) ** 1.6 * v
def drum(hi=0): t = t_arr(.34); f = (105 if not hi else 210) * (1 + .55 * np.exp(-t * 55)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (11 if not hi else 19)) + bandpass(rng.standard_normal(len(t)), 500, 3200) * np.exp(-t * 110) * .28
def bass(m, d): t = t_arr(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 5) + .2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 9)) * np.exp(-t * 2.1) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .05)
def whistle(m, d, m0=None):
    t = t_arr(d); f = hz(m) * 2 ** ((((m0 or m - .6) - m) / 12) * np.exp(-t * 38)); f = f * (1 + .006 * np.sin(2 * np.pi * 5.4 * t) * np.minimum(1, t / .25)); ph = 2 * np.pi * np.cumsum(f) / SR; br = bandpass(rng.standard_normal(len(t)), hz(m) * .8, hz(m) * 1.3) * .22; return (np.sin(ph) + .05 * np.sin(2 * ph) + br) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .07)
def brass(m, d): t = t_arr(d); s = sum(np.sin(2 * np.pi * hz(m) * k * (1 + de) * t + k) / k for k in range(1, 12) for de in (-.003, .003)); return lowpass(s, 2200) * np.minimum(1, t / .025) * np.exp(-t * 2.5) * np.minimum(1, (d - t) / .04) * .4
CH = [([60, 64, 67, 72], 36), ([60, 64, 69, 72], 33), ([60, 65, 69, 72], 41), ([59, 62, 67, 74], 43)]      # C, Am, F, G
TUNE = [[(0, 79, .75), (1, 76, .5), (1.5, 79, .5), (2, 81, 1), (3, 79, .8)], [(0, 76, .75), (1, 72, .5), (1.5, 76, .5), (2, 74, 1.6)], [(0, 77, .75), (1, 81, .5), (1.5, 84, .5), (2, 81, 1), (3, 77, .8)], [(0, 79, .75), (1, 74, .5), (1.5, 76, .5), (2, 74, 1.6)]]
def groove(buf, a, b, beat=.54, uke=1, perc=1, tune=1, low=1, start=0):   # fills a..b, bar by bar from a
    bar = start; q0 = a
    while q0 < b - .05:
        ch, bs = CH[bar % 4]; P = lambda s, x, g, p=0: place(buf, s, q0 + x * beat, g, p) if q0 + x * beat < b - .04 else None
        for x, u, v in ((0, 0, 1), (1, 0, .8), (1.58, 1, .6), (2.58, 1, .7), (3, 0, .85), (3.58, 1, .55)): P(strum(ch, u, v), x, .34 * uke, -.25)
        for x, m, d in ((0, bs, 1.2), (1.58, bs + 7 if bs < 38 else bs - 5, .5), (2, bs, 1.0), (3.58, bs + 2 if bar % 4 != 3 else bs - 7, .35)): P(bass(m, d * beat + .1), x, .17 * low)
        if perc:
            [P(clap(), x, .30 * perc, .2) for x in (1, 3)]; [P(shaker(1 if i % 2 == 0 else .6), i * .5 + (.08 if i % 2 else 0), .11 * perc, .45) for i in range(8)]; P(drum(), 0, .15 * perc, -.05); P(drum(), 1.58, .09 * perc, -.05); P(drum(), 2.58, .13 * perc, -.05); P(drum(1), 3.58, .16 * perc, -.15)
        if tune: [P(whistle(m, d * beat), x, .12 * tune, .12) for x, m, d in TUNE[bar % 4]]
        q0 += 4 * beat; bar += 1
def room(x, wet=.16):
    n = len(x); ir = rng.standard_normal((int(1.1 * SR), 2)) * np.exp(-np.arange(int(1.1 * SR)) / SR * 6)[:, None]; o = x.copy(); m = G["fast"](n + len(ir))
    for c in (0, 1): w = np.fft.irfft(np.fft.rfft(x[:, c], m) * np.fft.rfft(lowpass(ir[:, c], 4500), m), m)[:n]; o[:, c] += w / (np.abs(w).max() + 1e-9) * np.abs(x[:, c]).max() * wet
    return o
def party_band(d, stop):   # the party next door, which runs out of steam like a record being stopped
    n = int((d + 1) * SR); b = np.zeros((n, 2)); bt = .43; q0 = 0; k = 0
    while q0 < d:
        ch, bs = CH[k % 4]
        for x in (0, .67, 1, 1.67, 2, 2.67, 3, 3.67): [place(b, brass(m, .2), q0 + x * bt, .13 if x % 1 else .09, .3) for m in ch[1:]]
        [place(b, bass(bs, .3), q0 + x * bt, .16) for x in (0, 1, 2, 3)]; [place(b, drum(), q0 + x * bt, .22) for x in (0, 1, 2, 3)]; [place(b, clap(), q0 + x * bt, .3) for x in (1, 3)]; [place(b, shaker(), q0 + x * bt, .2) for x in (.67, 1.67, 2.67, 3.67)]; [place(b, brass(m, dd * bt), q0 + x * bt, .30, -.2) for x, m, dd in TUNE[k % 4]]; q0 += 4 * bt; k += 1
    t = np.arange(int(d * SR)) / SR; rate = np.clip(1 - (t - stop) / (d - stop), 0, 1); rate = np.where(t < stop, 1, rate ** .8); pos = np.cumsum(rate); return np.stack([np.interp(pos, np.arange(n), b[:, c]) for c in (0, 1)], 1) * np.where(t < stop, 1, rate ** .5)[:, None]
def popper(far=1): t = t_arr(1.0); x = rng.standard_normal(len(t)); return lowpass(x, 420) * np.exp(-t * 9) * 1.5 + bandpass(x * (rng.random(len(t)) < .012), 1500, 7000) * np.exp(-np.maximum(0, t - .12) * 5) * (t > .12) * 2.2
def blower(d=.9): t = t_arr(d); f = np.interp(t / d, [0, .15, .5, 1], [330, 392, 350, 190]) * (1 + .03 * np.sin(2 * np.pi * 27 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; return bandpass(np.sign(np.sin(ph)) * .6 + .5 * np.sin(2 * ph), 250, 2600) * np.interp(t / d, [0, .04, .6, 1], [0, 1, .7, 0])      # a party blower giving up
def waves(d): n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); e = .35 + .65 * np.sin(np.pi * ((t / 3.1) % 1)) ** 2; return (lowpass(x, 700) * .9 + bandpass(x, 900, 5000) * .35 * e) * e * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .5)
def bird(f=2900): t = t_arr(.5); o = np.zeros_like(t); [o.__setitem__(slice(int(q * SR), int(q * SR) + int(.09 * SR)), np.sin(2 * np.pi * np.cumsum(f * (1 + .28 * np.sin(np.pi * np.linspace(0, 1, int(.09 * SR))))) / SR) * np.sin(np.pi * np.linspace(0, 1, int(.09 * SR)))) for q in (0, .13, .26)]; return o
def marker(d=.62): t = t_arr(d); u = t / d; x = bandpass(rng.standard_normal(len(t)), 1400, 5200) * (.6 + .4 * np.sin(2 * np.pi * 9 * t)); sq = np.sin(2 * np.pi * np.cumsum(1750 + 350 * np.sin(2 * np.pi * u * 1.2)) / SR) * .10 * np.sin(np.pi * u) ** 3; return (x * .5 + sq) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05)
def bag(hard=1): return lowpass(thump(), 260) * hard + np.pad(bandpass(rng.standard_normal(int(.12 * SR)), 300, 2200) * np.exp(-t_arr(.12) * 40) * .5, (0, int(.6 * SR) - int(.12 * SR)))
