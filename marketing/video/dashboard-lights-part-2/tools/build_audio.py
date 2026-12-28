"""Soundtrack for Part 2, "Five more lights". Same instruments, chimes and recordings as Part 1; free, local tools only (owner's rule: no paid services).
- Score: the 100 bpm pulse of Part 1, lighter, building sign by sign and relaxing into F major at the summary.
- Sound design: real public-domain recordings (assets/sfx, see CREDITS.md) for the car, rain and wind; the rest is synthesised here.
- Voice: assets/vo, cut from the recorded narration by tools/cut_vo.py. The mix is -14 LUFS."""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from timing import SCHED, TOTAL, S, L as LN, E, shots, FLASH  # noqa: E402

SR = 44100
N = int(round(TOTAL * SR)) + SR // 2
OUT = os.path.join(ROOT, "assets", "audio")
SFXLIB = "/root/.claude/skills/media-use/audio/assets/sfx"
rng = np.random.default_rng(11)
os.makedirs(OUT, exist_ok=True)


def t_arr(d):
    return np.arange(int(d * SR)) / SR


def fast(n):   # next length an FFT likes; odd lengths can be a hundred times slower
    from scipy.fft import next_fast_len
    return next_fast_len(n, True)


def lowpass(x, fc):
    m = fast(x.shape[-1]); f = np.fft.rfftfreq(m, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x, m, axis=-1) / np.sqrt(1 + (f / fc) ** 4), m, axis=-1)[..., : x.shape[-1]]


def bandpass(x, lo, hi):
    m = fast(x.shape[-1]); f = np.fft.rfftfreq(m, 1 / SR)
    g = (1 / np.sqrt(1 + (f / hi) ** 4)) * (1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4))
    return np.fft.irfft(np.fft.rfft(x, m, axis=-1) * g, m, axis=-1)[..., : x.shape[-1]]


def smooth(x, k):   # running average
    c = np.cumsum(np.concatenate([np.zeros(k // 2 + 1), x, np.zeros(k - k // 2)])); return ((c[k:] - c[:-k]) / k)[: len(x)]


def env(n, a, r, shape=4.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-shape * np.maximum(0, t - a) / max(r, 1e-4))
    return e


def place(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= buf.shape[0] or i + len(sig) <= 0:
        return
    if i < 0:
        sig, i = sig[-i:], 0
    sig = sig[: buf.shape[0] - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(sig), 0] += sig * gain * l * 1.414
    buf[i:i + len(sig), 1] += sig * gain * r * 1.414


def load(name):
    p = os.path.join(SFXLIB, name + ".mp3")
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def hz(n):  # midi note to Hz
    return 440.0 * 2 ** ((n - 69) / 12)


# ================================================================ score
music = np.zeros((N, 2)); END = TOTAL


def pad_note(f, d):
    t = t_arr(d)
    s = np.zeros_like(t)
    for det in (-0.12, 0.0, 0.12):
        for k, a in ((1, 1.0), (2, 0.35), (3, 0.18), (4, 0.08)):
            s += a * np.sin(2 * np.pi * (f * k + det * k) * t + rng.uniform(0, 6.28))
    a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.5)
    return s * np.clip(a, 0, 1) / 6


def felt(f, d=3.2):
    t = t_arr(d); s = np.zeros_like(t)
    for k, a in ((1, 1), (2, .42), (3, .16), (4, .07), (5, .03)):
        s += a * np.sin(2 * np.pi * f * k * (1 + .0003 * k * k) * t) * np.exp(-t * (1.1 + .75 * k))
    n = lowpass(rng.standard_normal(len(t)), 700) * np.exp(-t * 60) * .25
    return (s + n) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .3)


SH_ = {n: (a, b) for n, _, a, b in shots()}
BEAT = .6; BAR = 4 * BEAT
def onset(n, a=.003): t = np.arange(n) / SR; return np.minimum(1, t / a)
def synth(f, d, bright, drive=1.0):          # muted synth note: a saw whose top closes quickly
    t = t_arr(d); s = np.zeros_like(t)
    for k in range(1, 15):
        if f * k > 9000: break
        s += np.sin(2 * np.pi * f * k * t + k * .7) / k * np.exp(-t * (3 + k * (9 - 7 * bright)))
    return np.tanh(s * drive) * onset(len(t)) * np.minimum(1, (d - t) / .03)
def kick():
    t = t_arr(.42); f = 44 + 95 * np.exp(-t * 32); return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 9) + lowpass(rng.standard_normal(len(t)), 3000) * np.exp(-t * 180) * .25
def snare():
    t = t_arr(.4); return bandpass(rng.standard_normal(len(t)), 900, 7500) * np.exp(-t * 14) * .7 + np.sin(2 * np.pi * 178 * t) * np.exp(-t * 26) * .6
def tick(o=0):
    t = t_arr(.07); return bandpass(rng.standard_normal(len(t)), 6500 - 2500 * o, 13000) * np.exp(-t * (95 - 45 * o))
def sub(f, d):
    t = t_arr(d); return np.tanh(1.3 * (np.sin(2 * np.pi * f * t) + .22 * np.sin(4 * np.pi * f * t))) * onset(len(t), .02) * np.minimum(1, (d - t) / .12)
def braam(f, d):                              # low, wide warning swell
    t = t_arr(d); s = sum(np.sin(2 * np.pi * f * k * (1 + de) * t + k * de * 900) / k for k in range(1, 22) for de in (-.004, 0, .005)); e = np.minimum(1, t / .05) * np.exp(-t * 1.5)
    o = np.exp(-t * 2.2); return np.tanh((lowpass(s, 260) * (1 - o * .5) + lowpass(s, 1500) * o * .7) * .8) * e
def rise(d):                                  # filtered noise and a climbing tone
    t = t_arr(d); u = t / d; n = rng.standard_normal(len(t)); return (bandpass(n, 500, 2500) * (1 - u) * .5 + bandpass(n, 2500, 9000) * u) * u ** 2.2 + .25 * np.sin(2 * np.pi * np.cumsum(110 * 2 ** (u * 2.2)) / SR) * u ** 2
# section: start, end, sub, pulse, brightness, ticks, drums, pad   (0 to 1)
z = lambda n: SH_[n][0]
SEC = [(0, z("t_road"), .5, .22, .15, .35, 0, .6), (z("t_road"), z("d_tpms"), .6, .2, .15, .3, 0, .6), (z("d_tpms"), z("a_road"), .65, .32, .2, .4, .22, .4), (z("a_road"), z("dinner"), .7, .36, .24, .45, .26, .4), (z("dinner"), z("bends"), .65, .32, .22, .42, .22, .45),
       (z("bends"), z("home_rd"), .75, .42, .28, .5, .32, .4), (z("home_rd"), z("board"), .65, .3, .2, .4, .2, .5), (z("board"), z("tag"), .6, .35, .25, .4, .2, .5)]
PROG = [(38, [62, 65, 69]), (38, [62, 65, 69]), (34, [62, 65, 70]), (36, [60, 64, 67])]; HOME = [(41, [57, 60, 65]), (34, [58, 62, 65]), (41, [57, 60, 67])]
G0 = 0; side = np.ones(N)
for n_, (a, b, sb, pu, br, ti, dr, pd) in enumerate(SEC):
    j0 = int(np.ceil((a - G0) / (BEAT / 4) - 1e-6)); j = j0
    while G0 + j * BEAT / 4 < b - .02:
        q = G0 + j * BEAT / 4; bar = (j // 16) % 4; s16 = j % 16; bass, ch = (HOME if n_ == len(SEC) - 1 else PROG)[bar % (3 if n_ == len(SEC) - 1 else 4)]
        if s16 % 8 == 0 or j == j0:
            d = min((8 - s16 % 8) * BEAT / 4, b - q)
            if d > .15 and sb: place(music, sub(hz(bass), d + .05), q, .34 * sb)
        if (s16 == 0 or j == j0) and pd:
            d = min((16 - s16) * BEAT / 4, b - q)
            if d > .3: [place(music, pad_note(hz(m), d + .55), q - .05, .20 * pd, p_) for m, p_ in zip(ch, (-.5, .1, .5))]
        if pu:
            acc = (1, .45, .62, .45, .85, .45, .62, .72)[j % 8]; note = bass + 12 + (12 if j % 8 in (3, 7) else 0); place(music, synth(hz(note), .19, br, 1.6), q, .19 * pu * acc, .18 * (-1) ** j)
            if br > .4 and j % 2 == 0: place(music, synth(hz(ch[(j // 2) % 3] + 12), .3, .35), q, .055 * pu, .55 * (-1) ** (j // 2))
        if ti and j % 2 == 0: place(music, tick(1 if j % 8 == 4 else 0), q, .075 * ti * (1 if j % 4 == 0 else .6), .35 * (-1) ** (j // 2))
        if dr:
            if s16 in ((0, 6, 10) if dr > .7 else (0, 10)): place(music, kick(), q, .5 * dr); i = int(q * SR); m = int(.26 * SR); side[i:i + m] = np.minimum(side[i:i + m], np.linspace(.35, 1, len(side[i:i + m])))
            if s16 == 8: place(music, snare(), q, .2 * dr, .05)
        j += 1
place(music, braam(hz(38), 3), .1, .34); place(music, braam(hz(39), 2.6), z("hook3"), .28)      # the two low warning swells of Part 1
g = z("tag"); LOCK = LN("tag", 0) - .02; place(music, rise(.9), LOCK - .9, .05); BT = LN("tag", 2)
for q, d, ch, lev in ((g, LOCK - g + .4, [53, 60, 65], .16), (LOCK, BT - LOCK + .4, [53, 57, 60, 67], .22), (BT, END - BT, [41, 53, 60, 65, 69], .3)): [place(music, pad_note(hz(m), d), q, lev, -.5 + i / max(1, len(ch) - 1)) for i, m in enumerate(ch)]
place(music, sub(hz(41), 2.4), LOCK, .34); place(music, sub(hz(41), min(3, END - BT)), BT, .34); place(music, kick(), LOCK, .5); place(music, kick(), BT, .55)
def glass(f, d=2.2): t = t_arr(d); return (np.sin(2 * np.pi * f * t + 1.1 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 9)) * np.exp(-t * 3.2) + .3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 5)) * onset(len(t))
for i, m in enumerate((65, 72, 77)): place(music, glass(hz(m)), LOCK + .15 * i, .13, -.3 + .3 * i)      # the MotorPal sound: three notes up
for i, m in enumerate((77, 84)): place(music, glass(hz(m), 2.6), BT + .09 * i, .12, .3 - .6 * i)
# room around the piano
ir = rng.standard_normal((int(2.2 * SR), 2)) * np.exp(-np.arange(int(2.2 * SR)) / SR * 3.2)[:, None]
for c_ in (0, 1):
    m_ = np.fft.irfft(np.fft.rfft(music[:, c_], fast(N + len(ir))) * np.fft.rfft(lowpass(ir[:, c_], 3500), fast(N + len(ir))), fast(N + len(ir)))[:N]
    music[:, c_] += m_ / (np.abs(m_).max() + 1e-9) * np.abs(music[:, c_]).max() * .22
music[:, 0] *= side; music[:, 1] *= side
music = lowpass(music.T, 13000).T

# ================================================================ voice
vo = np.zeros((N, 2))
for sid, s in SCHED.items():
    x, sr = sf.read(os.path.join(ROOT, "assets", "vo", f"{sid}.wav"))
    x = bandpass(x, 75, 15000) + .12 * bandpass(x, 110, 260)          # a little chest warmth
    place(vo, x, s["vo"], .7071)

# ================================================================ sound design
fx = np.zeros((N, 2))
L = {n: load(n) for n in ["whoosh", "whoosh-short", "whoosh-cinematic", "impact-bass-1", "impact-bass-2", "click", "click-soft", "sparkle", "ping", "chime"]}


def whoosh_syn(d=0.7, lo=300, hi=3000):
    t = t_arr(d)
    n = bandpass(rng.standard_normal(len(t)), lo, hi)
    return n * np.sin(np.pi * t / d) ** 2


def clunk():
    t = t_arr(0.25)
    s = np.sin(2 * np.pi * 120 * t) * env(len(t), 0.002, 0.12, 6) + bandpass(rng.standard_normal(len(t)), 800, 4000) * env(len(t), 0.001, 0.03, 8) * 0.6
    return s


def drip():
    t = t_arr(0.3)
    f = 900 + 1400 * np.exp(-t * 25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.12, 6)


def hiss(d=0.9):
    t = t_arr(d)
    return bandpass(rng.standard_normal(len(t)), 3000, 9000) * np.minimum(1, t / 0.05) * np.exp(-t * 3)


def zap(d=0.35):
    t = t_arr(d)
    s = np.sign(np.sin(2 * np.pi * 60 * t)) * 0.3 + bandpass(rng.standard_normal(len(t)), 2000, 8000)
    return s * env(len(t), 0.003, d, 5) * (0.6 + 0.4 * (np.sin(2 * np.pi * 37 * t) > 0))


def beep(f=1800, d=0.12):
    t = t_arr(d)
    return np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.005) * np.minimum(1, (d - t) / 0.02)


def gurgle(d=1.0):
    t = t_arr(d)
    s = np.zeros_like(t)
    for k in range(9):
        st = rng.uniform(0, d - 0.2)
        b = drip()[: int(0.2 * SR)] * rng.uniform(0.3, 1)
        i = int(st * SR)
        s[i:i + len(b)] += b * 0.5
    return lowpass(s, 2500) + lowpass(rng.standard_normal(len(t)), 300) * 0.15 * np.sin(np.pi * t / d)


def rumble(d):
    t = t_arr(d)
    return lowpass(rng.standard_normal(len(t)), 160) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t)) * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.4)


def thump():
    t = t_arr(0.6)
    f = 55 * (1 + 2 * np.exp(-t * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.5, 5) + lowpass(rng.standard_normal(len(t)), 400) * env(len(t), 0.001, 0.08, 6) * 0.8


def hum(d, f=100):
    t = t_arr(d)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3)


def screech(d=0.9):
    t = t_arr(d)
    f = 2600 - 900 * t / d
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t))
    return bandpass(s + 0.3 * rng.standard_normal(len(t)), 1500, 5000) * np.sin(np.pi * t / d) ** 1.5


cues = []


def C(t, sig, g, pan=0.0):
    cues.append((t, sig, g, pan))


def putter(d):  # a three-wheeler idling
    t = t_arr(d)
    pulses = (np.sin(2 * np.pi * 22 * t) > 0.55).astype(float)
    s = lowpass(pulses * rng.standard_normal(len(t)), 900) + 0.4 * lowpass(pulses, 200)
    return s * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3)


def horn(f=420, d=0.35):
    t = t_arr(d)
    s = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.26 * t))
    return lowpass(s, 2500) * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.04)


def dash(n=2):   # the car's own warning chime: two soft notes
    d = np.zeros(int(1.3 * SR))
    for i in range(n):
        t = t_arr(.8); x = (np.sin(2 * np.pi * 988 * t) + .35 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 7) * np.minimum(1, t / .004)
        k = int(i * .3 * SR); d[k:k + len(x)] += x
    return d


def motor(d, f0=26, f1=None):   # an engine idling, optionally spinning down
    t = t_arr(d); f = np.full_like(t, f0) if f1 is None else np.interp(t, [0, d], [f0, f1])
    ph = np.cumsum(f) / SR; s = sum(a * np.sin(2 * np.pi * ph * k) for k, a in ((1, 1), (2, .7), (3, .4), (4, .3), (6, .15)))
    return (s + lowpass(rng.standard_normal(len(t)), 500) * (.4 + .4 * np.sin(2 * np.pi * ph))) * np.minimum(1, t / .15) * np.minimum(1, (d - t) / .2)


REC = {}
def rec(n, d, at=0, rate=1.0, fi=.12, fo=.2):   # a real recording: cut, looped if needed, pitched, levelled
    if n not in REC: x, r = sf.read(f"{ROOT}/assets/sfx/{n}.wav"); x = np.trim_zeros(x); REC[n] = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * .16
    x = REC[n]; m = int(d * SR); idx = at * SR + (np.arange(m) * rate if np.isscalar(rate) else np.cumsum(np.interp(np.arange(m), np.linspace(0, m, len(rate)), rate))); L_ = len(x) - 1; xf = int(.25 * SR)
    pos = np.mod(idx, L_ - xf); y = np.interp(pos, np.arange(L_ + 1), x); w = np.clip((pos - 0) / xf, 0, 1); y = np.where((idx >= L_ - xf) & (w < 1), y * np.sqrt(w) + np.interp(np.minimum(pos + L_ - xf, L_), np.arange(L_ + 1), x) * np.sqrt(1 - w), y)
    q = np.arange(m) / SR; return y * np.minimum(1, q / max(fi, .002)) * np.minimum(1, (d - q) / max(fo, .002))
def tone(fs, d, dec, a=.004): q = t_arr(d); return sum(am * np.sin(2 * np.pi * f * q) for f, am in fs) * np.exp(-q * dec) * np.minimum(1, q / a) * np.minimum(1, (d - q) / .01)
def metal(f, d=.5, dec=12, amt=1): q = t_arr(d); s = sum(np.sin(2 * np.pi * f * r * q + r) * np.exp(-q * dec * (.6 + .3 * r)) / (1 + .4 * r) for r in (1, 1.51, 2.32, 2.93, 4.07, 5.43)); return s * .4 + bandpass(rng.standard_normal(len(q)), 1500, 9000) * np.exp(-q * 90) * .6 * amt
def alarm(): return tone(((1046, 1), (2093, .35), (3139, .18), (1318, .5)), .15, 4)                       # the urgent one
def chime(n=3, gap=.34):                                                                                   # the usual one: a rounded double-tone, repeated
    o = np.zeros(int((n * gap + .7) * SR))
    for i in range(n): x = tone(((784, 1), (988, .55), (1568, .2)), .7, 7); k = int(i * gap * SR); o[k:k + len(x)] += x
    return o
def relay(up=1): q = t_arr(.05); return bandpass(rng.standard_normal(len(q)), 1800 if up else 1100, 6500 if up else 4200) * np.exp(-q * 150) + .5 * np.sin(2 * np.pi * (2300 if up else 1500) * q) * np.exp(-q * 170)
def heart(): q = t_arr(.7); y = np.zeros_like(q); [y.__setitem__(slice(int(o * SR), None), y[int(o * SR):] + g_ * np.sin(2 * np.pi * np.cumsum(48 + 40 * np.exp(-q[:len(q) - int(o * SR)] * 40)) / SR) * np.exp(-q[:len(q) - int(o * SR)] * 13)) for o, g_ in ((0, 1), (.24, .7))]; return np.tanh(y * 1.5)
def skid(d):                                                                                               # rubber on tar: a rough, wandering howl with grit
    q = t_arr(d); w = smooth(rng.standard_normal(len(q)), 500) * 22; s = np.zeros_like(q)
    for f0, am in ((890, 1), (1175, .8), (1420, .6), (1890, .35)): ph = 2 * np.pi * np.cumsum(f0 * (1 + .05 * w + .012 * smooth(rng.standard_normal(len(q)), 90) * 9) * (1.05 - .16 * q / d)) / SR; s += am * np.tanh(2.2 * np.sin(ph))
    return (bandpass(s, 700, 5200) * (.7 + .3 * np.abs(smooth(rng.standard_normal(len(q)), 700)) * 26).clip(0, 1.2) + .5 * bandpass(rng.standard_normal(len(q)), 900, 5000)) * np.interp(q, [0, .05, d * .7, d], [0, 1, .8, 0])
def padsqueal(d): q = t_arr(d); f = 2750 * (1 + .012 * np.sin(2 * np.pi * 5.3 * q) - .05 * q / d); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .4 * np.sin(1.507 * ph) + .22 * np.sin(2.01 * ph)) * (.75 + .25 * np.sin(2 * np.pi * 31 * q)) * np.interp(q, [0, .1, d * .8, d], [0, 1, .9, 0])
def drainbar(i): q = t_arr(.55); f = [330, 294, 247, 196][i] * 2 ** (-.35 * (q / .55)); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .3 * np.sin(2 * ph) * np.exp(-q * 18) + .8 * np.sin(2 * np.pi * np.cumsum(62 + 60 * np.exp(-q * 45)) / SR) * np.exp(-q * 11)) * np.exp(-q * 6.5) * onset(len(q), .006)
def powerdown(d): q = t_arr(d); f = 150 * 2 ** (-1.7 * q / d); ph = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(ph * k * (1 + de)) / k for k in range(1, 12) for de in (0, .004)); u = (q / d); return (lowpass(s, 1400) * (1 - u) + lowpass(s, 220) * u) * np.minimum(1, q / .25) * np.minimum(1, (d - q) / .35)
light = lambda t: C(t - .12, whoosh_syn(.7, 160, 1300), .07)
def lamp(t, n=3): C(t, relay(), .3); C(t + .03, chime(n), .17)
def road_(n, d, at=0, rate=1.0, fi=.12, fo=.2): q = t_arr(d); m = int(d * SR); x = bandpass(rng.standard_normal(m), 90, 900) * .16 / .5; return x * (.8 + .2 * smooth(rng.standard_normal(m), 2500) * 40).clip(.4, 1.2) * np.minimum(1, q[:m] / max(fi, .002)) * np.minimum(1, (d - q[:m]) / max(fo, .002))      # tyres on a dry road
def cabin(n, g=.05, wet=False):
    a, b = SH_[n]
    if not wet: C(a - .1, rec("car-idle", b - a + .2, .3, 1.0, fi=.15), g * 1.6); return
    C(a - .1, rec("rain-roof", b - a + .2, 1, fi=.15), g * 1.3); C(a - .1, lowpass(road_("rain-drive", b - a + .2, .5, fi=.15), 700), g)
def drive(n, r0=1.0, r1=1.0, g=.16, stop=None, wet=False):   # real engine, tyres on a wet road, rain and hill wind
    a, b = SH_[n]; e = min(b, stop + .4) if stop else b; C(a - .1, rec("car-idle", e - a + .15, .3, np.linspace(r0, r1, 20), fo=.4), g); wet and C(a - .1, rec("rain", b - a + .2, .4), .10); C(a - .1, rec("wind", b - a + .2, 1.5, fi=.3), .045)
    m = int((e - a + .2) * SR); C(a - .1, bandpass(rng.standard_normal(m), 500, 4500) * np.interp(np.linspace(0, 1, m), [0, .1, .7, 1], [0, 1, 1, 0 if stop else 1]), .022)
for n, (a, b) in SH_.items():
    if not n.startswith("hook"): light(a)
# --- opening: the five old lights click off, the five new ones click on
cabin("hook", .05); C(.0, L["impact-bass-1"], .5); h2, h3 = SH_["hook2"][0], SH_["hook3"][0]; q = 0.0
while q < h3 - .1: loud = 1 if q < LN("hook", 0) - .1 else .16; C(q, alarm(), .3 * loud); C(q, relay(), .3 * (.4 + .6 * loud)); C(q + .2, relay(0), .22); q += .4      # the same alarm as Part 1
for q in np.arange(LN("hook", 0, 4), h3 - .4, .78): C(q, heart(), .24)
hit = LN("hook", 0, 12) + .1; C(h2 - .05, whoosh_syn(.6, 160, 1300), .10); C(hit - .75, rise(.75) * np.minimum(1, (.75 - t_arr(.75)) / .05), .14); C(hit, thump(), .5); C(hit, L["impact-bass-2"], .24)
for i, q in enumerate((0, .2, .4, .6, .8, 1.02, 1.26, 1.52)): C(h3 + .1 + q, relay(), .26, -.5 + .25 * (0, 1, 2, 3, 4, 3, 2, 1)[i]); C(h3 + .1 + q, tone(((587, 1), (1174, .3)), .16, 14), .07)
C(h3 + 1.62, chime(1), .17); C(h3 + 1.62, relay(), .3)
# --- tyres
drive("t_road", 1.1, 1.25); cabin("d_tpms"); lamp(SH_["d_tpms"][0] + .45)
q = LN("tpms", 2, 4) - .1; n = int(1.7 * SR); C(q, bandpass(rng.standard_normal(n), 1400, 7000) * np.interp(np.linspace(0, 1, n), [0, .06, .6, 1], [0, 1, .55, 0]), .06); C(q + 1.2, lowpass(thump(), 160), .3)      # air leaking out, the rim settling
a = SH_["sticker"][0]; C(a + .05, relay(0), .45, .2); C(a + .1, lowpass(clunk(), 900), .4, .2); C(a + .12, whoosh_syn(.8, 140, 900), .10, .3)      # the door handle, the door swinging
for i in range(4): q = a + 1.05 + .3 * i; C(q, relay(), .26, -.3 + .2 * i); C(q, tone(((587 + 98 * i, 1), (1174 + 196 * i, .3)), .4, 8), .08, -.3 + .2 * i)
a = SH_["pump"][0] + .35
for i in range(3): n = int(.5 * SR); C(a + .5 * i, bandpass(rng.standard_normal(n), 1100, 6000) * np.sin(np.pi * np.linspace(0, 1, n)) ** .7, .075, .1)      # three pushes of air
C(a + 1.72, relay(0), .4, -.3); C(a + 1.74, tone(((784, 1), (1568, .25)), .5, 7), .10, -.3)
# --- ABS: slow traffic, the lamp, two cars braking, then an ordinary stop
drive("a_road", .85, .95); u = SH_["a_road"][1] - SH_["a_road"][0] + .2; C(SH_["a_road"][0] - .05, rec("truck", u, .5, .9, fi=.2, fo=.3), .07, .5); C(SH_["a_road"][0], rec("tuk", u, .3, 1, fi=.2, fo=.3), .06, -.6); C(SH_["a_road"][0] + .35, rec("horn", .4, 0, 1, fi=.01, fo=.1), .05, .6); cabin("d_abs"); lamp(SH_["d_abs"][0] + .45)
q = LN("abs", 1, 5) - .1; d = 1.7; m = int(d * SR); w = np.linspace(1, 0, m); C(q - .9, road_("rain-drive", .95, 1.0, 1.1, fi=.3, fo=.05), .2); C(q, bandpass(rng.standard_normal(m), 350, 1900) * w ** .7 * np.minimum(1, np.arange(m) / SR / .06), .13); C(q, road_("rain-drive", d, 1.6, np.linspace(1.1, .4, 20), fi=.02, fo=.5), .2); C(q + 1.25, lowpass(clunk(), 700), .3, -.3)      # rubber dragging on tar, no squeal
a, x = SH_["disc"][0] - .22, LN("abs", 2, 6) - .25 + .1; e = x + .62; D_ = e - a; m = int(D_ * SR); u = np.arange(m) / SR; sp = np.interp(u, [0, max(.1, x - a - .75), D_], [1, 1, .04]); sp = smooth(sp, int(.12 * SR)); on = np.interp(u, [max(0, x - a - .78), max(.05, x - a - .5), D_ - .12, D_], [0, 1, .9, 0])
C(a, road_("rain-drive", D_, 1.0, np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, m), .3 + .8 * sp), fi=.32, fo=.12) * sp ** .8, .34)
C(a, rec("car-idle", D_, .3, np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, m), .62 + .5 * sp), fi=.32, fo=.15), .16)
ph = np.cumsum(9 * sp) / SR; nz = rng.standard_normal(m); C(a, (bandpass(nz, 260, 900) * 1.0 + bandpass(nz, 900, 2600) * .35 * sp) * on * (.78 + .22 * np.sin(2 * np.pi * ph)), .34)      # pads on the disc, once a turn
C(x - .8, thump(), .16); C(e - .06, thump(), .26); C(e - .02, lowpass(rng.standard_normal(int(.35 * SR)), 260) * np.exp(-t_arr(.35) * 11), .5)      # the car rocks back and settles
drive("gap", .9, 1.0); C(SH_["gap"][0], rec("truck", SH_["gap"][1] - SH_["gap"][0], .5, .9, fi=.3, fo=.3), .06, .5)
# --- airbag: parked outside the kottu shop, the car starts, every light checks itself, one stays
st = LN("srs", 0, 3) + .3; drive("dinner", 1.1, .7, .15, st); a = SH_["d_airbag"][0]; C(a - .05, rec("car-idle", SH_["d_airbag"][1] - a + .1, .2, np.concatenate([[.35, 1.5, 1.25], np.full(9, 1.0)]), fi=.08), .16)
C(a + .3, relay(), .34); C(a + .33, chime(1), .12); C(a + 1.35, relay(0), .34); C(a + 1.6, chime(2), .15)
q = LN("srs", 2, 3) - .1; C(q, rise(.7) * np.minimum(1, (0.7 - t_arr(.7)) / .1), .05); C(q + .7, tone(((294, 1), (440, .4)), .9, 4, .03), .12)
drive("garage", 1.1, .8, .14, LN("srs", 3, 6) + .1)
# --- stability control: every flash is heard, softer once the voice is explaining it
drive("bends", 1.25, 1.35); cabin("d_esc"); C(SH_["d_esc"][0] + .45, relay(), .3); f = FLASH()
while f < SH_["esc"][1] - .25: C(f, relay(), .4); C(f + .01, tone(((988, 1), (1319, .5), (1976, .2)), .3, 9), .13); C(f + .37, relay(0), .32); f += .74
drive("hold", 1.3, 1.0, .15); q = LN("esc", 1, 3) + .35; C(q, bandpass(rng.standard_normal(int(.9 * SR)), 300, 1500) * np.sin(np.pi * t_arr(.9) / .9) ** 1.5, .09)
C(LN("esc", 3) - .1, chime(1), .12); q = LN("esc", 3, 8) - .1; C(q + .08, clunk(), .22); C(q + .32, relay(0), .3)
# --- steering
drive("home_rd", 1.05, 1.1); cabin("d_steer"); lamp(SH_["d_steer"][0] + .45)
for i, q in enumerate((0, .8, 1.65)): d = .62; u = t_arr(d); C(SH_["wheel"][0] + .35 + q, (lowpass(rng.standard_normal(len(u)), 260) * 2.2 + .5 * np.sin(2 * np.pi * np.cumsum(70 + 12 * u / d) / SR)) * np.sin(np.pi * u / d) ** 1.4, .16 + .03 * i, .15 * (-1) ** i)      # the effort of each pull
st = LN("eps", 3, 1) + 1.0; drive("pull", 1.05, .7, .14, st); f = st - .7
while f < SH_["pull"][1] - .3: C(f, relay(), .16); C(f + .37, relay(0), .13); f += .74
# the summary: each sign clicks on, then the logo
for i in range(5): q = z("board") + .46 + .22 * i; C(q, relay(), .3, -.35); C(q + .01, tone(((587 + 98 * i, 1), (1174 + 196 * i, .3)), .4, 9), .09, -.3)
g0 = S("tag")
for i in range(4): C(g0 + .06 + .05 * i, relay(), .26, -.3 + .2 * i)
q = t_arr(1.0); C(g0 + .15, bandpass(rng.standard_normal(len(q)), 400, 3000) * np.sin(np.pi * q) ** 2, .07); C(LN("tag", 0) - .5, whoosh_syn(.75, 300, 5000), .16)

for t0, sig, g, p in cues:
    place(fx, sig, t0, g, p)

# ================================================================ mix
def rms_env(x, win=0.08):
    k = int(win * SR)
    e = np.sqrt(np.maximum(0, smooth(x ** 2, k)))
    return e


v_env = rms_env(vo.mean(axis=1))
active = (v_env > 0.01).astype(float)
k = int(0.25 * SR)
active = smooth(active, k)  # smooth attack/release
duck = 1 - 0.6 * np.clip(active * 1.6, 0, 1)                # about -10 dB under speech
music_d = music * duck[:, None]
fx_d = fx * (1 - 0.72 * np.clip(active, 0, 1))[:, None]

mix = vo * 1.0 + music_d * 0.4 + fx_d * 0.55
for name, arr in (("music", music * 0.4), ("sfx", fx * 0.55), ("vo", vo)):
    sf.write(os.path.join(OUT, f"{name}-raw.wav"), np.clip(arr, -1, 1), SR, subtype="PCM_24")
mix = mix[: int(round(TOTAL * SR))]
sf.write(os.path.join(OUT, "mix-raw.wav"), mix / max(1.0, np.abs(mix).max()), SR, subtype="PCM_24")


def loudnorm(src, dst, target=-14.0):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", src, "-af",
                        f"loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    j = r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1]
    m = json.loads(j)
    af = (f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-af", af, "-ar", str(SR), "-c:a", "pcm_s24le", dst], check=True)
    return m


m = loudnorm(os.path.join(OUT, "mix-raw.wav"), os.path.join(OUT, "mix.wav"))
loudnorm(os.path.join(OUT, "vo-raw.wav"), os.path.join(OUT, "vo.wav"))
loudnorm(os.path.join(OUT, "music-raw.wav"), os.path.join(OUT, "music.wav"), -20.0)
for n in ("mix-raw", "vo-raw", "music-raw", "sfx-raw"):
    os.remove(os.path.join(OUT, n + ".wav"))
sf.write(os.path.join(OUT, "sfx.wav"), np.clip(fx * 0.55, -1, 1), SR, subtype="PCM_24")
print("mix input loudness", m["input_i"], "LUFS; cues:", len(cues))

# balance report: level of each stem while the voice speaks, and in the gaps
sp = active > 0.5
def db(x, m):
    return 20 * np.log10(np.sqrt(np.mean(x[: len(m)][m] ** 2)) + 1e-9)
mm = sp[: int(round(TOTAL * SR))]
print("while speaking  vo %.1f  music %.1f  sfx %.1f dBFS" % (db(vo.mean(1), mm), db((music_d * 0.4).mean(1), mm), db((fx_d * 0.55).mean(1), mm)))
print("in the gaps     music %.1f  sfx %.1f dBFS" % (db((music_d * 0.4).mean(1), ~mm), db((fx_d * 0.55).mean(1), ~mm)))
