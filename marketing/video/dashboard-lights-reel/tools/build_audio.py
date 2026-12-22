"""Soundtrack for the "Five lights" reel. Free, local tools only (owner's rule: no paid services).
- Score: felt piano and warm pads composed here in numpy, one harmony per scene, D minor turning to F major at the end.
- Sound design: every visible action has a sound, synthesised here or from the media-use skill's royalty-free set.
- Voice: assets/vo (Kokoro, af_bella, directed line by line in build_vo.py).
Writes assets/audio/{music,sfx,vo,mix}.wav; the mix is -14 LUFS, true peak -1.5 dBTP."""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from timing import SCHED, TOTAL, S, L as LN, E  # noqa: E402

SR = 44100
N = int(round(TOTAL * SR)) + SR // 2
OUT = os.path.join(ROOT, "assets", "audio")
SFXLIB = "/root/.claude/skills/media-use/audio/assets/sfx"
rng = np.random.default_rng(11)
os.makedirs(OUT, exist_ok=True)


def t_arr(d):
    return np.arange(int(d * SR)) / SR


def lowpass(x, fc):
    X = np.fft.rfft(x, axis=-1)
    f = np.fft.rfftfreq(x.shape[-1], 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X, x.shape[-1], axis=-1)


def bandpass(x, lo, hi):
    X = np.fft.rfft(x, axis=-1)
    f = np.fft.rfftfreq(x.shape[-1], 1 / SR)
    X *= (1 / np.sqrt(1 + (f / hi) ** 4)) * (1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4))
    return np.fft.irfft(X, x.shape[-1], axis=-1)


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


# scene: chords (bass, notes), piano density in beats, pad level
DM, BB, F, CM, GM, AM = (38, [57, 62, 65]), (34, [58, 62, 65]), (41, [57, 60, 65]), (36, [55, 60, 64]), (43, [58, 62, 67]), (45, [57, 60, 64])
SCORE = {"hook": ([DM, BB], 4, .16), "oil": ([DM, GM, BB, AM], 2, .17), "temp": ([BB, F, DM, AM], 2, .17), "brake": ([GM, DM, BB, F], 4, .15),
         "batt": ([DM, BB, GM, AM], 2, .17), "eng": ([BB, F, CM], 2, .16), "close": ([BB, CM], 1, .24), "tag": ([F, F], 1, .28)}
ks = list(SCHED)
for n_, k in enumerate(ks):
    a = S(k); b = S(ks[n_ + 1]) if n_ + 1 < len(ks) else END
    ch, dens, lev = SCORE[k]; d = (b - a) / len(ch)
    for i, (bass, notes) in enumerate(ch):
        t0 = a + i * d
        for q in notes: place(music, pad_note(hz(q), d + .7), t0 - .15, lev, rng.uniform(-.5, .5))
        place(music, pad_note(hz(bass), d + .5), t0 - .1, lev * 1.1)
        beats = max(2, round(d / .833)); bt = d / beats; arp = [notes[0], notes[2], notes[1] + 12, notes[2], notes[0] + 12, notes[1]]
        for j in range(0, beats * 2, dens):
            if t0 + j * bt / 2 < END - 1.2: place(music, felt(hz(arp[(j // dens) % 6])), t0 + j * bt / 2, .15 if j else .2, .25 * (-1) ** j)
# room around the piano
ir = rng.standard_normal((int(2.2 * SR), 2)) * np.exp(-np.arange(int(2.2 * SR)) / SR * 3.2)[:, None]
for c_ in (0, 1):
    m_ = np.fft.irfft(np.fft.rfft(music[:, c_], N + len(ir)) * np.fft.rfft(lowpass(ir[:, c_], 3500), N + len(ir)))[:N]
    music[:, c_] += m_ / (np.abs(m_).max() + 1e-9) * np.abs(music[:, c_]).max() * .35
music = lowpass(music.T, 6500).T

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


truckw = lambda t: C(t + .1, whoosh_syn(.95, 180, 1600), .2)
sign_on = lambda t, n=2: (C(t, L["click"], .14), C(t + .08, dash(n), .1))
# hook
C(.07, dash(2), .13); C(.05, thump(), .4); C(0, hum(4.2, 55), .06)
h = LN("hook", 2) - .35
C(h, L["whoosh-cinematic"], .16); C(h + .3, rumble(S("oil") - h), .3)
# oil
o = S("oil"); C(o + .62, drip(), .22); r1 = LN("oil", 4)
C(o + .3, motor(r1 - o - .3), .1); C(r1, motor(1.4, 26, 4) * np.linspace(1, .2, int(1.4 * SR)), .11)
g = LN("oil", 1, 3)
for i in range(5): C(g + .1 + .62 * i, screech(.45), .018, .3 * (-1) ** i)
C(r1 + 1.35, clunk(), .16)
# temperature
t = S("temp"); truckw(t); C(t + .5, rumble(LN("temp", 6) - t - .5), .2); C(t + .6, putter(4.5), .06, -.4); C(LN("temp", 2) + .2, horn(400, .18), .018, .6)
sign_on(LN("temp", 3, 3))
for q in range(4): C(LN("temp", 5, 1) + .62 * q, L["click-soft"], .12); C(LN("temp", 5, 1) + .62 * q + .31, L["click-soft"], .08)
C(LN("temp", 6) + .15, whoosh_syn(.6), .1); st = LN("temp", 6, 2)
C(st - .1, bandpass(rng.standard_normal(int(3.4 * SR)), 2500, 8000) * np.interp(np.arange(int(3.4 * SR)) / SR, [0, .4, 2.6, 3.4], [0, 1, .8, 0]), .05)
# brakes
t = S("brake"); truckw(t); sign_on(LN("brake", 0) - .1, 1); a = LN("brake", 1, 3) + .05
for i in range(7): C(a + .07 * i, L["click-soft"], .13, .2)
C(a + .55, clunk(), .2); C(LN("brake", 3) - .1, dash(1), .08); C(LN("brake", 5) - .2, gurgle(1.5), .07); C(LN("brake", 6), whoosh_syn(.8, 150, 1200), .1)
# battery
t = S("batt"); truckw(t); sign_on(LN("batt", 0, 1), 1); sp_ = LN("batt", 2, 4)
C(t + .4, motor(sp_ - t - .4, 58), .035); C(sp_, motor(1.2, 58, 8) * np.linspace(1, .1, int(1.2 * SR)), .045)
for n in range(4): C(sp_ + .55 + .62 * n, beep(520 - 60 * n, .12), .035)
C(LN("batt", 4, 3), L["click"], .14)
# check engine
t = S("eng"); truckw(t); sign_on(LN("eng", 0, 2), 1); C(LN("eng", 2, 2) - .1, L["click-soft"], .14)
for f in json.load(open(os.path.join(ROOT, "assets", "vo", "cues.json")))["flash"]: C(f, L["click-soft"], .13); C(f + .36, L["click-soft"], .17)
# close and logo
t = S("close"); C(t, L["whoosh-cinematic"], .14)
for i in range(5): C(LN("close", 2) + .16 * i, beep([523, 587, 698, 784, 1047][i], .16), .02, -.6 + .3 * i)
g0 = S("tag") + .1; C(g0, whoosh_syn(.9, 300, 3500), .14)
for i in range(5): C(g0 + .6 + .06 * i, L["click-soft"], .12, -.4 + .2 * i)
C(g0 + 1.38, whoosh_syn(.5, 500, 4000), .1); nm = LN("tag", 0)
C(nm - .06, L["impact-bass-2"], .4); C(nm + 1.0, beep(1320, .08), .03); C(LN("tag", 1, 3) + .45, thump(), .45); C(LN("tag", 1, 3) + .3, L["chime"], .12)

for t0, sig, g, p in cues:
    place(fx, sig, t0, g, p)

# ================================================================ mix
def rms_env(x, win=0.08):
    k = int(win * SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, mode="same"))
    return e


v_env = rms_env(vo.mean(axis=1))
active = (v_env > 0.01).astype(float)
k = int(0.25 * SR)
active = np.convolve(active, np.ones(k) / k, mode="same")  # smooth attack/release
duck = 1 - 0.72 * np.clip(active * 1.6, 0, 1)                # about -11 dB under speech
music_d = music * duck[:, None]
fx_d = fx * (1 - 0.5 * np.clip(active, 0, 1))[:, None]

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
