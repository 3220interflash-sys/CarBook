"""Soundtrack for "Ten more minutes". Free, local tools only (owner's rule: no paid services).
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
from timing import SCHED, TOTAL, S, L as LN, E, shots  # noqa: E402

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


# scene: chords (bass, notes), piano density in beats, pad level
DM, BB, F, CM, GM, AM = (38, [57, 62, 65]), (34, [58, 62, 65]), (41, [57, 60, 65]), (36, [55, 60, 64]), (43, [58, 62, 67]), (45, [57, 60, 64])
SCORE = {"hook": ([DM], 4, .14), "road": ([BB, F, GM, AM], 2, .2), "five": ([DM, CM], 2, .16), "eng": ([BB, F, CM], 2, .16), "batt": ([GM, DM, BB, F], 2, .16), "brake": ([GM, DM, BB, GM], 4, .15),
         "temp": ([BB, GM, DM, AM], 2, .17), "oil": ([DM, GM, BB, AM], 4, .16), "home": ([BB, F], 2, .26), "next": ([GM, BB, DM, CM], 2, .17), "tag": ([F, F], 1, .28)}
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
    m_ = np.fft.irfft(np.fft.rfft(music[:, c_], fast(N + len(ir))) * np.fft.rfft(lowpass(ir[:, c_], 3500), fast(N + len(ir))), fast(N + len(ir)))[:N]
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


SH_ = {n: (a, b) for n, _, a, b in shots()}
light = lambda t: C(t - .12, whoosh_syn(.8, 160, 1300), .13)            # the shadow sliding off each new set
def lamp(t, n=1): C(t, L["click"], .13); C(t + .06, dash(n), .1)         # relay click and the car's own chime
def stone(t, g=.2): C(t, lowpass(clunk(), 1400), g)
def drive(n, f0=30, f1=30, g=.09, stop=None):                             # engine and tyres for a road shot
    a, b = SH_[n]; e = min(b, stop) if stop else b
    C(a - .1, motor(e - a + .15, f0, f1), g); C(a - .1, bandpass(rng.standard_normal(int((e - a + .2) * SR)), 200, 1400) * np.interp(np.linspace(0, 1, int((e - a + .2) * SR)), [0, .1, .8, 1], [0, 1, 1, 0]), g * .32)
def night(a, b, g=.012):                                                   # crickets at dusk
    d = b - a; q = t_arr(d); C(a, np.sin(2 * np.pi * 4300 * q) * (np.sin(2 * np.pi * 17 * q) > .2) * (np.sin(2 * np.pi * .9 * q) > -.3) * np.minimum(1, q / .6) * np.minimum(1, (d - q) / .5), g, .5)
for n, (a, b) in SH_.items():
    if n != "hook": light(a)
# hook
C(.1, dash(2), .15); C(.1, L["click"], .16); C(.05, thump(), .3); C(0, hum(3.8, 55), .05)
drive("road1", 30, 32); lamp(LN("road", 1, 1), 2); drive("road2", 32, 36)
for i in range(5): C(LN("five", 0, 2) + .2 * i, L["click"], .12, -.5 + .25 * i); C(LN("five", 0, 2) + .2 * i, beep([523, 587, 698, 784, 1047][i], .18), .022, -.5 + .25 * i)
for n in ("d_eng", "d_batt", "d_brake"): lamp(SH_[n][0] + .15)
f = LN("eng", 2, 3) - .1
while f < SH_["eng"][1] - .3: C(f, L["click-soft"], .17); C(f + .37, L["click-soft"], .12); f += .74
# battery drains
d0 = LN("batt", 2, 3)
for i in range(4): C(d0 + .5 * i, beep(520 - 60 * i, .14), .035); C(d0 + .5 * i, L["click-soft"], .12)
C(LN("batt", 3, 2), L["click"], .15); st = E("batt", 4) - .25; drive("garage", 34, 16, .09, st); C(st - .05, clunk(), .1)
# brakes
h = LN("brake", 0, 5) - .05
for i in range(7): C(h + .06 * i, L["click-soft"], .14, .3)
C(h + .5, clunk(), .22, .3); C(LN("brake", 2) - .05, dash(1), .1)
a, x = SH_["disc"][0], LN("brake", 3, 1) + .1; C(a, whoosh_syn(max(.5, x - a + .5), 500, 2600), .1); C(x - .02, screech(.7), .03, .2); C(x + .68, thump(), .32)
C(SH_["family"][0], motor(SH_["family"][1] - SH_["family"][0], 22), .04)
# the climb
a, b = SH_["climb"]; drive("climb", 24, 28, .1); C(a + .2, putter(b - a - .2), .05, -.6); C(a, motor(b - a, 15, 17), .09, .5); C(a + 1.5, horn(380, .2), .02, .6); C(a + 1.85, horn(380, .32), .02, .6)
lamp(LN("temp", 1, 3), 2); C(SH_["temp"][0] + .1, rumble(2.4), .15); stone(LN("temp", 3) + .1, .22)
q = LN("temp", 4, 3) - .3; n = int((SH_["cap"][1] - q) * SR); C(q, bandpass(rng.standard_normal(n), 2500, 8500) * np.interp(np.linspace(0, 1, n), [0, .12, .8, 1], [0, 1, .8, 0]), .05)
for i in range(9): C(q + .25 + .17 * i, clunk() * .6, .05, .2 * (-1) ** i)
# oil
lamp(LN("oil", 0, 3), 2); a, b = SH_["oil"]; C(a + .25, drip(), .2); C(a + .3, motor(b - a - .3, 30, 21), .08); C(b - 1.2, screech(.5), .012)
st = LN("oil", 3) + 1.0; drive("pull", 30, 12, .1, st + .1); f = st - .7
while f < SH_["pull"][1] - .2: C(f, L["click"], .1); C(f + .37, L["click-soft"], .1); f += .74
C(LN("oil", 3, 4) + .3, motor(.8, 14, 4), .08)
# home, part two
st = LN("home", 0) + 1.3; drive("home", 28, 14, .07, st); night(*SH_["home"]); C(st + .5, clunk(), .07); C(LN("home", 1, 3), L["chime"], .08)
for i in (1, 2, 3): lamp(LN("next", i) - .05)
for i in range(3): C(LN("next", 4, 4) + .22 * i, L["click"], .1, -.3 + .3 * i)
# logo
g0 = S("tag")
for i in range(4): stone(g0 + .42 + .12 * i, .24)
C(g0 + 1.2, whoosh_syn(.8, 500, 4000), .1); nm = LN("tag", 0)
C(nm - .06, L["impact-bass-2"], .35); C(LN("tag", 1, 3) + .3, L["chime"], .13)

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
