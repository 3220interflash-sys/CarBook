"""Soundtrack for "Ten more minutes". Free, local tools only (owner's rule: no paid services).
- Score: a tense 100 bpm pulse composed here (sub, muted synth sixteenths, ticks, half-time drums). It builds sign by sign, stops dead when the engine
  seizes, and only relaxes into F major when the car is home.
- Sound design: real public-domain recordings (assets/sfx, see CREDITS.md) for engines, rain, thunder and horns; the rest is synthesised here.
- Voice: assets/vo (Kokoro, af_bella, directed line by line in build_vo.py).
Writes assets/audio/{music,sfx,vo,mix}.wav; the mix is -14 LUFS, true peak -1.5 dBTP."""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from timing import SCHED, TOTAL, S, L as LN, E, shots, BEEP, TURN  # noqa: E402

SR = 44100
N = int(round(TOTAL * SR)) + SR // 2
OUT = os.path.join(ROOT, "assets", "audio")
SFXLIB = "/root/.claude/skills/media-use/audio/assets/sfx"
rng = np.random.default_rng(11); rng2 = np.random.default_rng(12)   # the second one feeds the opening's fade, so the rest of the film keeps its exact noise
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


SH_ = {n: (a, b) for n, _, a, b in shots()}; H0, H1 = BEEP()
BEAT = .6; BAR = 4 * BEAT; SEIZE = E("oil", 4) - .02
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
def rise_out(d, tail):                        # the same climb, but it crests and washes out like a wave instead of stopping
    b = rise(d); k = int(tail * SR); q = np.arange(k) / SR; n = rng2.standard_normal(k); a = np.minimum(1, q / .05)
    f = 110 * 2 ** 2.2 * 2 ** (-.25 * q / tail); w = bandpass(n, 2500, 9000) * np.exp(-q * 5.5) + a * (bandpass(n, 900, 3500) * .55 * np.exp(-q * 3.2) + bandpass(n, 250, 1200) * .5 * np.exp(-q * 2.2))
    ph = 2 * np.pi * np.sum(110 * 2 ** (np.arange(len(b)) / len(b) * 2.2)) / SR + 2 * np.pi * np.cumsum(f) / SR; o = np.concatenate([b, (w + .25 * np.sin(ph) * np.exp(-q * 3)) * np.minimum(1, (tail - q) / .4)])
    t = np.arange(len(o)) / SR; return o * (1 - .3 * np.exp(-((t - d) / .16) ** 2))   # rounds the peak
# section: start, end, sub, pulse, brightness, ticks, drums, pad   (0 to 1)
z = lambda n: SH_[n][0]
SEC = [(z("road1") - .1, z("lamp"), .45, 0, 0, 0, 0, .7), (z("lamp"), z("five"), .6, 0, 0, .25, 0, .7), (z("five"), z("d_eng"), .7, .25, .15, .4, 0, .5), (z("d_eng"), z("d_batt"), .65, .32, .2, .4, .22, .4), (z("d_batt"), z("d_brake"), .65, .36, .22, .45, .25, .4),
       (z("d_brake"), z("d_temp"), .7, .36, .25, .45, .28, .4), (z("d_temp"), z("d_oil"), .75, .42, .28, .5, .3, .4),
       (z("d_oil"), z("engine"), .8, 0, 0, .3, 0, .6), (z("engine"), SEIZE, .95, .7, .55, .8, .6, .3), (z("bill"), z("pull"), .7, 0, 0, .25, 0, .6), (z("pull"), z("home"), .6, .25, .15, .35, 0, .6), (z("home"), z("tag"), .6, .35, .25, .4, .2, .5)]
PROG = [(38, [62, 65, 69]), (38, [62, 65, 69]), (34, [62, 65, 70]), (36, [60, 64, 67])]; HOME = [(41, [57, 60, 65]), (34, [58, 62, 65]), (41, [57, 60, 67])]
G0 = z("five"); side = np.ones(N)
for n_, (a, b, sb, pu, br, ti, dr, pd) in enumerate(SEC):
    j0 = int(np.ceil((a - G0) / (BEAT / 4) - 1e-6)); j = j0
    while G0 + j * BEAT / 4 < b - .02:
        q = G0 + j * BEAT / 4; bar = (j // 16) % 4; s16 = j % 16; bass, ch = (HOME if n_ == 11 else PROG)[bar % (3 if n_ == 11 else 4)]
        if s16 % 8 == 0 or j == j0:
            d = min((8 - s16 % 8) * BEAT / 4, b - q)
            if d > .15 and sb: x_ = sub(hz(bass), d + .05); place(music, x_ * np.minimum(1, t_arr(len(x_) / SR + .001)[:len(x_)] / .9) if n_ == 0 and j == j0 else x_, q, .34 * sb)   # the first note swells in under the fading beep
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
for n in ("d_temp", "d_oil"): q = z(n); place(music, braam(hz(38), 2.6), q, .10 if n != "d_oil" else .2)
# opening: a swell that never resolves; then the chord the whole film has been waiting for
place(music, braam(hz(38), 3), .1, .34); place(music, braam(hz(39), 2.6), SH_["hook3"][0], .3); place(music, rise_out(H1 - H0, 2.4), H0, .24); [place(music, pad_note(hz(m), 2.6) * np.minimum(1, t_arr(2.6) / .9), H1 - .35, .13, p_) for m, p_ in zip([62, 65, 69], (-.5, .1, .5))]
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
i0, i1 = int(SEIZE * SR), int((SH_['bill'][0] - .05) * SR); music[i0:i1] *= np.linspace(1, 0, 900)[-1] if False else .06   # silence after the engine dies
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
def room(x, d, g):   # rings on in a small space, so nothing ends on a hard edge
    n = int(d * SR); i_ = lowpass(np.random.default_rng(5).standard_normal(n), 3800) * np.exp(-np.arange(n) / n * 6.5); m_ = fast(len(x) + n); y = np.concatenate([x, np.zeros(n)]); w = np.fft.irfft(np.fft.rfft(x, m_) * np.fft.rfft(i_, m_), m_)[:len(y)]
    return y + w / (np.abs(w).max() + 1e-9) * np.abs(x).max() * g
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
def cabin(n, g=.05): a, b = SH_[n]; C(a - .1, rec("rain-roof", b - a + .2, 1, fi=.15), g * 1.3); C(a - .1, lowpass(rec("rain-drive", b - a + .2, .5, fi=.15), 700), g)
def drive(n, r0=1.0, r1=1.0, g=.16, stop=None):   # real engine, tyres on a wet road, rain and hill wind
    a, b = SH_[n]; e = min(b, stop + .4) if stop else b; C(a - .1, rec("car-idle", e - a + .15, .3, np.linspace(r0, r1, 20), fo=.4), g); C(a - .1, rec("rain", b - a + .2, .4), .10); C(a - .1, rec("wind", b - a + .2, 1.5, fi=.3), .045)
    m = int((e - a + .2) * SR); C(a - .1, bandpass(rng.standard_normal(m), 500, 4500) * np.interp(np.linspace(0, 1, m), [0, .1, .7, 1], [0, 1, 1, 0 if stop else 1]), .022)
for n, (a, b) in SH_.items():
    if not n.startswith("hook"): light(a)
# --- the opening: alarm, relays, heartbeat, engine labouring, rain
a, b = 0, SH_["hook3"][1]; C(.0, L["impact-bass-1"], .5); q = 0.0; i = 0
while q < H0 - .05: loud = max(.26, .62 ** (q / .4)); C(q, room(tone(((1046, 1), (2093, .3), (3139, .12), (1318, .5)), .36, 9, .006), .7, .22), .3 * loud); C(q, relay(), .3 * (.4 + .6 * loud)); C(q + .2, relay(0), .22); q += .4
C(0, rec("rain-roof", b, 0, fi=.01, fo=.01), .1); C(0, rec("rain-drive", b, 0, fi=.01, fo=.01), .12); C(0, rec("accel", 3.0, 2.0, np.linspace(1.15, .6, 12), fi=.01, fo=.8), .3); C(.05, skid(.8), .05); C(.0, rec("thunder", 4, .95, fi=.01, fo=1.5), .16)
for q in np.concatenate([[1.0], np.arange(LN("hook", 1) - .05, H0, .78)]): C(q, heart(), .42)
# the long beep: the alarm stops pulsing and holds, climbing and swelling as if something is about to blow. Then nothing.
TL = 2.1; m = int((H1 - H0 + TL) * SR); q = np.arange(m) / SR; u = np.minimum(1, q / (H1 - H0)); r = np.clip((q - (H1 - H0 - .12)) / TL, 0, 1)      # u: the build; r: the letting go
f = 1046 * (1 + .10 * u ** 3) * 2 ** (-.16 * r ** 1.2); ph = 2 * np.pi * np.cumsum(f) / SR; soft = np.exp(-r * 5)
bp = np.sin(ph) + .5 * np.sin(ph * 1.26) * np.exp(-r * 3) + (.35 * np.sin(ph * 2) + .2 * np.sin(ph * 3) * u) * soft; bp = np.tanh(bp * (1 + 1.9 * u ** 2 * soft)) * np.minimum(1, q / .02) * np.exp(-r * 5.2) * (1 - r)
beep = bp * (.42 + .42 * u ** 1.5); mb = int((H1 - H0) * SR); ub = np.arange(mb) / mb
C(H0, lowpass(rng.standard_normal(mb), 120) * ub ** 2 * np.minimum(1, (1 - ub) * 8), .0); [C(H0 + x_, heart(), .5) for x_ in np.cumsum([.1, .62, .55]) if H0 + x_ < H1 - .3]
# it does not stop dead: everything in the car sinks away, as if a door closed on it, and the rain is already there underneath
RS = S("road")
def sink(t_, s_, g_, p_):
    n = len(s_); q = t_ + np.arange(n) / SR; w = np.interp(q, [H1 - .02, RS + .35], [1, 0]); m = np.interp(q, [H1 - .05, H1 + .3], [0, 1]); s2 = s_ * (1 - m) + lowpass(s_, 500) * m if q[-1] > H1 else s_
    return t_, (s2 * w ** 2 if n > 1 else s2), g_, p_
cues[:] = [sink(*c) for c in cues]
mt = mb + int(1.8 * SR); ut = np.arange(mt) / mb; C(H0, lowpass(rng2.standard_normal(mt), 120) * np.minimum(ut, 1) ** 2 * np.exp(-np.maximum(0, ut - 1) * mb / SR * 2.6) * np.minimum(1, (mt - np.arange(mt)) / SR / .4), .9)   # the rumble rolls away too
C(H0, room(beep, 1.6, .16), .5)      # one tone from start to finish: it climbs, then falls away and dulls into the rain
C(H1 - .7, rec("rain", RS - H1 + 2.2, .4, fi=.9, fo=1.3), .26); C(H1 - .3, rec("car-idle", RS - H1 + 1.8, .3, 1.05, fi=.8, fo=1.2), .22); C(H1 - .4, rec("wind", RS - H1 + 2.4, 1.5, fi=.8, fo=1.4), .12)
# --- the Kandy road
drive("road1", 1.05, 1.15); C(SH_["road1"][0] + .7, rec("thunder2", 3.6, .3, .8, fo=2), .14, .4); cabin("lamp"); lamp(LN("road", 2, 2)); drive("road2", 1.15, 1.35)
cabin("five"); c0 = LN("road", 4, 3) - .05
for i in range(5): C(c0 + .02 * i, relay(), .2, -.5 + .25 * i); C(c0, tone(((587 + 98 * i, 1), (1174 + 196 * i, .3)), .5, 7), .07, -.5 + .25 * i)
for n in ("d_eng", "d_batt", "d_brake"): cabin(n); lamp(TURN(n[2:])) if n == "d_eng" else (C(SH_[n][0] + .33, relay(0), .3), lamp(TURN(n[2:])))
# flashing engine sign: every flash is heard, relay on, chime, relay off
f = LN("eng", 2, 2) - .05; C(LN("eng", 0) , rec("car-idle", .5, 0), .0)
f0 = f
while f < SH_["eng"][1] - .3: g_ = 1 if f < f0 + 3 else .4; C(f, relay(), .42 * g_); C(f + .01, tone(((988, 1), (1319, .5), (1976, .2)), .3, 9), .15 * g_); C(f + .37, relay(0), .34 * g_); f += .74
# battery: power draining away, one soft drop for each bar
d0 = LN("batt", 2, 5); C(d0 - .1, powerdown(1.9), .05)
for i in range(4): C(d0 + .38 * i, drainbar(i), .3)
C(LN("batt", 3, 2), relay(0), .4); C(LN("batt", 3, 2) - .5, lowpass(rng.standard_normal(int(.62 * SR)), 1800) * np.linspace(.3, 1, int(.62 * SR)) ** .2 * np.interp(np.arange(int(.62 * SR)), [0, .5 * SR, .62 * SR], [.6, 1, 0]), .05)   # the AC fan, switched off
st = E("batt", 3) - .1; drive("garage", 1.15, .8, .16, st); C(st + .1, metal(210, .5, 14), .06)
# handbrake: thumb button, ratchet, the arm landing; then the lamp comes back
h = LN("brake", 1, 3) + .1; C(h - .22, relay(), .4, -.3)
for i in range(8): C(h + .12 + .042 * i, metal(1150 + 60 * (i % 3), .09, 60, 1.6), .26, -.2)
C(h + .56, thump(), .4, -.1); C(h + .56, metal(240, .3, 24), .16, -.1); C(h + .6, relay(0), .35, .3); f = LN("brake", 3, 4) - .05
while f < SH_["lever"][1] - .15: C(f, relay(), .4, .3); C(f, tone(((988, 1), (1319, .5)), .2, 9), .15, .3); f += .4
# a car braking to a stop: the pedal, tyres rolling on a wet road (a real recording) slowing down, pads rubbing, a soft settle. No squeal, no skid
a, x = SH_["disc"][0] - .22, E("brake", 4) - .08; e = x + .62; D_ = e - a; m = int(D_ * SR); u = np.arange(m) / SR; sp = np.interp(u, [0, max(.1, x - a - .75), D_], [1, 1, .04]); sp = smooth(sp, int(.12 * SR)); on = np.interp(u, [max(0, x - a - .78), max(.05, x - a - .5), D_ - .12, D_], [0, 1, .9, 0])
C(a, rec("rain-drive", D_, 1.0, np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, m), .3 + .8 * sp), fi=.32, fo=.12) * sp ** .8, .34)
C(a, rec("car-idle", D_, .3, np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, m), .62 + .5 * sp), fi=.32, fo=.15), .16)
ph = np.cumsum(9 * sp) / SR; nz = rng.standard_normal(m); C(a, (bandpass(nz, 260, 900) * 1.0 + bandpass(nz, 900, 2600) * .35 * sp) * on * (.78 + .22 * np.sin(2 * np.pi * ph)), .34)      # pads on the disc, once a turn
C(x - .8, thump(), .16); C(e - .06, thump(), .26); C(e - .02, lowpass(rng.standard_normal(int(.35 * SR)), 260) * np.exp(-t_arr(.35) * 11), .5)      # the car rocks back and settles
cabin("d_temp"); C(SH_["d_temp"][0] + .33, relay(0), .3); lamp(TURN("temp"), 2); C(SH_["temp"][0] + .1, rec("car-idle", 2.6, .5, np.linspace(1.3, 1.5, 9), fo=.1), .16); k = SH_["temp"][0] + 1.0; C(k, thump(), .4); C(LN("temp", 3, 3) + .1, relay(0), .4); C(LN("temp", 3, 3) + .1, rec("engine-down", 1.6, .8, .8, .01, .7), .10)
q = LN("temp", 4, 3) - .3; n = int((SH_["cap"][1] - q) * SR); C(q, bandpass(rng.standard_normal(n), 2200, 11000) * np.interp(np.linspace(0, 1, n), [0, .1, .8, 1], [0, 1, .8, 0]), .085)
for i in range(11): C(q + .25 + .14 * i, metal(620 + 90 * (i % 3), .12, 45), .10, .2 * (-1) ** i)
# oil: the engine runs dry
cabin("d_oil"); C(SH_["d_oil"][0] + .33, relay(0), .3); lamp(TURN("oil"), 1); a, b = SH_["oil"]; C(a + .2, drip(), .25); C(a + .75, drip(), .2)
a, b = SH_["engine"]; g0 = LN("oil", 3, 1); u = np.linspace(0, 1, 30); C(a - .1, rec("car-idle", SEIZE - a + .1, .3, np.where(u < (g0 - a) / (SEIZE - a), 1.35, 1.35 - .8 * (u - (g0 - a) / (SEIZE - a))), fo=.03), .3)
q = a; per = .4833
while q < SEIZE - .1:
    v = min(1, max(0, (q - g0) / 2)); C(q, metal(330 - 90 * v, .3, 26, 1), .05 + .24 * v); C(q + per / 2, metal(410, .2, 34), .03 + .12 * v); q += per * (1 + .5 * v)
m = int((SEIZE - g0) * SR); q = np.arange(m) / SR; sc = bandpass(rng.standard_normal(m), 1200, 5200) + .6 * np.sin(2 * np.pi * np.cumsum(1750 + 260 * np.sin(2 * np.pi * 2.0 * q) + 1200 * smooth(rng.standard_normal(m), 400)) / SR); C(g0, sc * (.35 + .65 * np.abs(np.sin(np.pi * 2.05 * q)) ** 3) * np.interp(q, [0, .4, q[-1]], [0, .6, 1]), .10)
C(SEIZE, L["impact-bass-1"], .7); C(SEIZE, metal(95, 1.4, 5, 1.6), .6); C(SEIZE + .06, metal(170, .9, 8), .3); C(SEIZE + .05, skid(.3), .06); C(SEIZE + .3, bandpass(rng.standard_normal(int(1.3 * SR)), 2500, 9000) * np.exp(-t_arr(1.3) * 2.2) * np.minimum(1, t_arr(1.3) / .15), .05)
# what it costs: three blocks land, each heavier
for i, q in enumerate((SH_["bill"][0] + .15, LN("oil", 5, 5) - .2, LN("oil", 5, 9) - .2)): C(q, rumble(.55), .3 + .2 * i); C(q + .38, lowpass(clunk(), 900 - 200 * i), .4 + .25 * i); C(q + .38, thump(), .2 + .28 * i)
C(E("oil", 6) + .02, L["impact-bass-2"], .55)
st = LN("oil", 7, 1) + 1.3; drive("pull", 1.1, .7, .11, st + .1); f = st - .7
while f < SH_["pull"][1] - .2: C(f, relay(), .15); C(f + .37, relay(0), .12); f += .74
C(LN("oil", 7, 4) + .25, rec("engine-down", 1.2, 1.0, .7, .01, .5), .08)
# the summary: each sign clicks on, then the logo
for i in range(5): q = z("home") + .46 + .22 * i; C(q, relay(), .3, -.35); C(q + .01, tone(((587 + 98 * i, 1), (1174 + 196 * i, .3)), .4, 9), .09, -.3)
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
